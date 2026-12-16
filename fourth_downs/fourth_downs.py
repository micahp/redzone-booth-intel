"""Fourth-down go-for-it: league baseline by situation, and each team's goes vs expected (REG season; 2026 file runs through week 14).
Expected = league go rate in the same (distance, field position) cell. Excludes the last 10 minutes of Q4, overtime, and
plays where the offense leads/trails by 17+ (desperation / garbage). A go = run or pass on 4th down (fakes included).
Only teams with |z| >= 2 are called strong; everyone else is "no signal yet" and should use the league baseline.
Usage: python fourth_downs/fourth_downs.py E:/nfl_data/nflverse-2026-12-15 [season]
"""
import csv, gzip, sys, math
from collections import defaultdict

D = sys.argv[1].rstrip('/') + '/'; season = sys.argv[2] if len(sys.argv) > 2 else '2026'
F = lambda v: float(v) if v not in ('', 'NA', None) else None

def dist(t): return '1' if t <= 1 else '2' if t <= 2 else '3-4' if t <= 4 else '5-7' if t <= 7 else '8+'
def field(y): return 'own 1-40' if y > 60 else 'midfield (own 40-opp 40)' if y > 40 else 'opp 40-30 (FG edge)' if y > 30 else 'opp 30-11' if y > 10 else 'opp 10-1'
DO = ['1', '2', '3-4', '5-7', '8+']; FO = ['own 1-40', 'midfield (own 40-opp 40)', 'opp 40-30 (FG edge)', 'opp 30-11', 'opp 10-1']

plays = []
for r in csv.DictReader(gzip.open(f'{D}play_by_play_{season}.csv.gz', 'rt', encoding='utf-8')):
    if r['season_type'] != 'REG' or r['down'] not in ('4', '4.0'): continue
    if r['play_type'] not in ('pass', 'run', 'punt', 'field_goal'): continue
    q = int(float(r['qtr'])); gsr = F(r['game_seconds_remaining']); sd = F(r['score_differential']) or 0
    if q == 5 or (q == 4 and gsr is not None and gsr < 600) or abs(sd) >= 17: continue
    go = r['play_type'] in ('pass', 'run')
    plays.append(dict(team=r['posteam'], go=go, cell=(dist(F(r['ydstogo'])), field(F(r['yardline_100']))),
                      conv=go and (r['fourth_down_converted'] in ('1', '1.0') or r['touchdown'] in ('1', '1.0'))))

cell = defaultdict(lambda: [0, 0])
for p in plays: cell[p['cell']][0] += p['go']; cell[p['cell']][1] += 1
base = {k: g / n for k, (g, n) in cell.items()}
print(f'# Fourth-down go-for-it, {season} regular season ({len(plays):,} fourth downs in neutral game state)\n')
print('## League baseline: go rate (n)\n')
print('| Distance | ' + ' | '.join(FO) + ' |'); print('|---' * (len(FO) + 1) + '|')
for d in DO:
    print(f'| {d} | ' + ' | '.join(f'{cell[(d,f)][0]/cell[(d,f)][1]:.0%} ({cell[(d,f)][1]})' if cell[(d, f)][1] else '-' for f in FO) + ' |')
gos = [p for p in plays if p['go']]
print(f'\nLeague: {len(gos)} goes, converted {sum(p["conv"] for p in gos)/len(gos):.0%}.\n')

tm = defaultdict(lambda: dict(n=0, go=0, exp=0.0, var=0.0, conv=0))
for p in plays:
    t = tm[p['team']]; e = base[p['cell']]
    t['n'] += 1; t['go'] += p['go']; t['exp'] += e; t['var'] += e * (1 - e); t['conv'] += p['conv']
rows = []
for k, t in tm.items():
    z = (t['go'] - t['exp']) / math.sqrt(t['var']) if t['var'] else 0
    rows.append((z, k, t))
rows.sort(reverse=True)
print('## Teams: goes vs expected (z = how far from the league baseline, in standard errors)\n')
print('| Team | 4th downs | Goes | Expected | Goes over expected | z | Converted | Call |'); print('|---|---|---|---|---|---|---|---|')
for z, k, t in rows:
    call = 'STRONG aggressive' if z >= 2 else 'STRONG conservative' if z <= -2 else 'leans aggressive' if z >= 1.5 else 'leans conservative' if z <= -1.5 else 'use league baseline'
    cr = f"{t['conv']}/{t['go']}" if t['go'] else '-'
    print(f"| {k} | {t['n']} | {t['go']} | {t['exp']:.1f} | {t['go']-t['exp']:+.1f} | {z:+.1f} | {cr} | {call} |")
