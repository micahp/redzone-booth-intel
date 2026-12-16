"""Test broadcast football principles against nflverse play-by-play + FTN charting (2025 and 2026 REG, 2026 through wk 14).
Each test names the booth line it comes from. FTN zeros for pass rushers / box mean "not charted" and are skipped.
Usage: python principles/test_principles.py E:/nfl_data/nflverse-2026-12-15
"""
import csv, gzip, sys, math, statistics as st
from collections import defaultdict

D = sys.argv[1].rstrip('/') + '/'
F = lambda v: float(v) if v not in ('', 'NA', None) else None
T = lambda v: str(v).upper() in ('1', '1.0', 'TRUE')


def load(season):
    ftn = {(r['nflverse_game_id'], r['nflverse_play_id'].split('.')[0]): r
           for r in csv.DictReader(open(f'{D}ftn_charting_{season}.csv', encoding='utf-8'))}
    out = []
    for r in csv.DictReader(gzip.open(f'{D}play_by_play_{season}.csv.gz', 'rt', encoding='utf-8')):
        if r['season_type'] != 'REG' or r['play_type'] not in ('pass', 'run'): continue
        f = ftn.get((r['game_id'], r['play_id'].split('.')[0]), {})
        rush = F(f.get('n_pass_rushers')); box = F(f.get('n_defense_box'))
        out.append(dict(season=season, game=r['game_id'], off=r['posteam'], de=r['defteam'], qtr=int(float(r['qtr'])),
            down=int(float(r['down'])) if r['down'] not in ('', 'NA') else 0, togo=F(r['ydstogo']) or 0, yl=F(r['yardline_100']),
            pas=r['play_type'] == 'pass', epa=F(r['epa']), success=T(r['success']), ay=F(r['air_yards']), yac=F(r['yards_after_catch']),
            complete=T(r['complete_pass']), sack=T(r['sack']), hit=T(r['qb_hit']), scramble=T(r['qb_scramble']),
            sd=F(r['score_differential']), first=T(r['first_down']), yards=F(r['yards_gained']), fc=bool(f),
            pa=T(f.get('is_play_action')), rushers=rush if rush else None, box=box if box else None,
            oop=T(f.get('is_qb_out_of_pocket')), throwaway=T(f.get('is_throw_away'))))
    return out


P = load(2025) + load(2026)
mean = lambda xs: st.mean(xs) if xs else float('nan')
def rate(rows, key): return mean([1.0 if r[key] else 0.0 for r in rows])
def corr(x, y):
    mx, my = mean(x), mean(y); sx = math.sqrt(sum((a - mx) ** 2 for a in x)); sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy)
def ci(p, n): return 1.96 * math.sqrt(p * (1 - p) / n) if n else float('nan')

print(f'# Broadcast principles vs play-by-play (nflverse PBP + FTN, 2025 + 2026 wk 1-14; {len(P):,} plays)\n')
dropbacks = [r for r in P if r['pas'] and r['fc'] and r['rushers']]

print('## 1. "When you blitz, the ball comes out quick" (Dec 13 16:36 "when you blitz Purdy, quick throw"; Nov 26 16:09)')
for lab, sel in [('4 or fewer rushers', lambda r: r['rushers'] <= 4), ('5 rushers', lambda r: r['rushers'] == 5), ('6+ rushers', lambda r: r['rushers'] >= 6)]:
    g = [r for r in dropbacks if sel(r)]; a = [r['ay'] for r in g if r['ay'] is not None]
    print(f'- {lab}: n={len(g):,}, mean air yards {mean(a):.2f}, sack rate {rate(g,"sack"):.3f}, QB hit rate {rate(g,"hit"):.3f}, EPA/play {mean([r["epa"] for r in g if r["epa"] is not None]):+.3f}')

print('\n## 2. "If your four-man rush gets home, you don\'t have to call pressure" (Nov 22 17:02; Nov 26 16:09)')
print('Team-season level: sack rate with 4 or fewer rushers vs blitz rate (share of dropbacks with 5+).')
ts = defaultdict(list)
for r in dropbacks: ts[(r['season'], r['de'])].append(r)
x = [rate([r for r in g if r['rushers'] <= 4], 'sack') for g in ts.values()]
y = [mean([1.0 if r['rushers'] >= 5 else 0.0 for r in g]) for g in ts.values()]
print(f'- {len(ts)} team-seasons, correlation r = {corr(x, y):+.2f} (negative supports the principle)')

print('\n## 3. "When they\'re trailing you can pin your ears back and rush" (Nov 26 16:54)')
for lab, sel in [('offense leading by 9+', lambda r: r['sd'] >= 9), ('within 8', lambda r: abs(r['sd']) <= 8), ('offense trailing by 9+', lambda r: r['sd'] <= -9)]:
    g = [r for r in dropbacks if r['sd'] is not None and sel(r) and r['qtr'] >= 2]
    print(f'- {lab}: n={len(g):,}, sack {rate(g,"sack"):.3f}, QB hit {rate(g,"hit"):.3f}, blitz {mean([1.0 if r["rushers"]>=5 else 0.0 for r in g]):.3f}')

print('\n## 4. "Play action when you think it\'s going to be a run" (Nov 22 18:01, said of Payton)')
dbs = [r for r in P if r['pas'] and r['fc']]
for lab, sel in [('1st and 10', lambda r: r['down'] == 1 and r['togo'] == 10), ('2nd and 1-3', lambda r: r['down'] == 2 and r['togo'] <= 3),
                 ('2nd and 7+', lambda r: r['down'] == 2 and r['togo'] >= 7), ('3rd and 1-2', lambda r: r['down'] == 3 and r['togo'] <= 2),
                 ('3rd and 7+', lambda r: r['down'] == 3 and r['togo'] >= 7)]:
    g = [r for r in dbs if sel(r)]; p = rate(g, 'pa')
    print(f'- {lab}: n={len(g):,}, play-action share of passes {p:.3f}')

print('\n## 5. "Tough to get play action going when you can\'t establish the run" (Dec 10 20:52)')
print('Team-season level: play-action EPA advantage (PA minus non-PA EPA/dropback) vs rushing EPA/carry.')
tso = defaultdict(list)
for r in P: tso[(r['season'], r['off'])].append(r)
xr, yp = [], []
for g in tso.values():
    runs = [r['epa'] for r in g if not r['pas'] and r['epa'] is not None]
    pa = [r['epa'] for r in g if r['pas'] and r['fc'] and r['pa'] and r['epa'] is not None]
    npa = [r['epa'] for r in g if r['pas'] and r['fc'] and not r['pa'] and r['epa'] is not None]
    if runs and len(pa) > 30: xr.append(mean(runs)); yp.append(mean(pa) - mean(npa))
print(f'- {len(xr)} team-seasons, correlation r = {corr(xr, yp):+.2f} (positive supports the principle); league PA advantage {mean(yp):+.3f} EPA')
print('Game level: PA EPA in games where the team\'s run game worked (rush success >= 45%) vs failed (< 35%).')
gm = defaultdict(list)
for r in P: gm[(r['game'], r['off'])].append(r)
good, bad = [], []
for g in gm.values():
    runs = [r for r in g if not r['pas']]
    if len(runs) < 15: continue
    sr = rate(runs, 'success'); pa = [r['epa'] for r in g if r['pas'] and r['pa'] and r['epa'] is not None]
    (good if sr >= .45 else bad if sr < .35 else []).extend(pa)
print(f'- run game working: PA EPA/play {mean(good):+.3f} (n={len(good):,}); run game failing: {mean(bad):+.3f} (n={len(bad):,})')

print('\n## 6. "On third down they play the sticks"; stick routes (Nov 29 17:12) and "drop deep, come up and tackle" (Nov 29 15:09)')
th = [r for r in P if r['pas'] and r['down'] == 3 and r['ay'] is not None and r['togo'] >= 3]
d = [r['ay'] - r['togo'] for r in th]
print(f'- 3rd-down throws (3+ to go), n={len(th):,}: share of targets within 2 yards of the sticks {mean([1.0 if abs(v)<=2 else 0.0 for v in d]):.3f}; short of the sticks by 3+ {mean([1.0 if v<=-3 else 0.0 for v in d]):.3f}')
short = [r for r in th if r['ay'] <= r['togo'] - 3 and r['complete'] and r['togo'] >= 7]
print(f'- 3rd and 7+, completions thrown 3+ yards short of the sticks: n={len(short):,}, converted {rate(short,"first"):.3f}')

print('\n## 7. "If you\'re going to run on first down, we\'re going to take a chance" [loading the box] (Dec 13 20:35)')
for dn in (1, 2, 3):
    g = [r for r in P if r['fc'] and r['box'] and r['down'] == dn]
    print(f'- down {dn}: mean box {mean([r["box"] for r in g]):.2f}, run share {mean([0.0 if r["pas"] else 1.0 for r in g]):.3f} (n={len(g):,})')

print('\n## 8. "Pound it on the ground and you wear the defensive line down" (Dec 13 21:53)')
lo, hi = defaultdict(list), defaultdict(list)
for g in gm.values():
    early = sum(1 for r in g if not r['pas'] and r['qtr'] <= 2)
    late = [r['epa'] for r in g if not r['pas'] and r['qtr'] == 4 and r['epa'] is not None and r['sd'] is not None and r['sd'] > 0]
    first = [r['epa'] for r in g if not r['pas'] and r['qtr'] == 1 and r['epa'] is not None]
    (hi if early >= 16 else lo if early <= 9 else {})  # noqa
    if early >= 16: hi['q1'] += first; hi['q4'] += late
    elif early <= 9: lo['q1'] += first; lo['q4'] += late
print(f'- teams with 16+ first-half runs: rush EPA/carry Q1 {mean(hi["q1"]):+.3f}, Q4 while leading {mean(hi["q4"]):+.3f}')
print(f'- teams with 9 or fewer first-half runs: Q1 {mean(lo["q1"]):+.3f}, Q4 while leading {mean(lo["q4"]):+.3f}')

print('\n## 9. "Throw it around the line of scrimmage, catch-and-run plays" (Dec 13 19:54)')
comp = [r for r in P if r['pas'] and r['complete'] and r['ay'] is not None and r['yac'] is not None]
for lab, sel in [('air yards <= 0', lambda r: r['ay'] <= 0), ('1-9', lambda r: 1 <= r['ay'] <= 9), ('10-19', lambda r: 10 <= r['ay'] <= 19), ('20+', lambda r: r['ay'] >= 20)]:
    g = [r for r in comp if sel(r)]
    print(f'- {lab}: mean YAC {mean([r["yac"] for r in g]):.2f} (n={len(g):,})')

print('\n## 10. "Outside the pocket, just throw it away instead of playing hero ball" (Dec 7 21:09)')
for lab, sel in [('in pocket', lambda r: not r['oop']), ('out of pocket', lambda r: r['oop'])]:
    g = [r for r in dbs if sel(r)]
    print(f'- {lab}: n={len(g):,}, throwaway {rate(g,"throwaway"):.3f}, sack {rate(g,"sack"):.3f}, EPA/play {mean([r["epa"] for r in g if r["epa"] is not None]):+.3f}')

print('\n## 11. "Any time you hit both A gaps, somebody runs free" (Dec 6 21:18) — proxy: QB hit rate by pass rushers')
for k in (3, 4, 5, 6, 7):
    g = [r for r in dropbacks if (r['rushers'] == k if k < 7 else r['rushers'] >= 7)]
    print(f'- {k}{"+" if k == 7 else ""} rushers: n={len(g):,}, QB hit or sack {mean([1.0 if (r["hit"] or r["sack"]) else 0.0 for r in g]):.3f}')
