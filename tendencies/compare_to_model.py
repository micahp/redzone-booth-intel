"""Compare the tendency file's testable claims to team rates in play-by-play, the way SLC V1.5 sees them.

SLC V1.5 (legendarypicks, origin/exec-2026-11-08-sunday-smoke, scripts/nfl_sequence/season_layers.py) keeps weight
w = N0 / (N0 + g) on a team's history, with N0 = 4 and g = the team's current-season games, and puts the rest on the
current season. This script approximates that blend for each team and rate (history = the --hist seasons pooled; the
model smooths cell by cell, so treat these as approximations), then checks each claim's direction.

Inputs are nflverse files (CSV or CSV.GZ), the same sources the model ingests:
  --pbp   play_by_play_2026.csv[.gz]       required
  --ftn   ftn_charting_2026.csv            optional; adds play action, screens, out of pocket, blitzers, box, rushers
  --hist  play_by_play_2025.csv[.gz] ...   optional history seasons; without them the 2026 rate is shown alone
  --hist-ftn ftn_charting_2025.csv ...     optional history FTN
  --through-week 14

Usage (server):
  python3 compare_to_model.py --pbp pbp_2026.csv.gz --ftn ftn_charting_2026.csv \
      --hist pbp_2025.csv.gz pbp_2024.csv.gz --hist-ftn ftn_charting_2025.csv ftn_charting_2024.csv --through-week 14
"""
import argparse, csv, gzip, statistics as st
from collections import defaultdict

N0 = 4.0
ALIAS = {'LA': 'LAR', 'WSH': 'WAS'}

# Testable claims from TEAM-TENDENCIES-2026-12-15.md: (team, metric, direction, claim, evidence)
# direction: 'high' = team should rank in the top third, 'low' = bottom third.
CLAIMS = [
    ('SEA', 'blitz', 'low', 'SEA D: "not been a big blitzing team"', 'booth Dec 7 21:14:54'),
    ('SEA', 'box', 'low', 'SEA D: "nobody deploys less people in the box"', 'booth Dec 7 21:21:31'),
    ('MIN', 'blitz', 'high', 'MIN D (Flores): blitz is the base scheme', 'booth Dec 10; web'),
    ('MIN', 'box', 'high', 'MIN D: "walks up seven and eight"', 'booth Dec 10 21:13:05'),
    ('WAS', 'blitz', 'high', 'WAS D (D. Jones): 3rd in blitz rate, 42.1%', 'web Nov 13'),
    ('TB', 'blitz', 'high', 'TB D: blitz-heavy (pulled back later)', 'web'),
    ('PHI', 'blitz', 'high', 'PHI D: "Eagles come with the blitz" (single game)', 'booth Nov 26'),
    ('DAL', 'blitz', 'low', 'DAL D: four-man rush, playing more zone', 'booth Nov 26 16:35:10'),
    ('NE', 'blitz', 'low', 'NE D (Kuhr): "very selective when bringing pressure"', 'booth Dec 10 20:26:46'),
    ('GB', 'deep', 'high', 'GB O: deep shots "all year"', 'booth Dec 13 20:24:04'),
    ('GB', 'ed_pass', 'high', 'GB O: "the running game hasn\'t been there"', 'booth Dec 13 20:24:52'),
    ('NE', 'nohud', 'low', 'NE O: "only six no huddle plays all year, fewest"', 'booth Nov 29 15:11:40'),
    ('NE', 'ed_pass', 'low', 'NE O: run-first with Stevenson', 'booth Nov 29, Dec 10'),
    ('NE', 'deep', 'low', 'NE O: "not gotten the ball downfield at all" (DeVito)', 'booth Dec 10 20:57:56'),
    ('BUF', 'deep', 'low', 'BUF O: "don\'t seem to be able to get their deep passing going"', 'booth Dec 13 19:54:34'),
    ('BUF', 'qb_out', 'high', 'BUF O: Allen runs/extends in big moments', 'booth Nov 26 22:05:14'),
    ('KC', 'screen', 'high', 'KC O: "a lot of that has been in their screen game this year"', 'booth Nov 26 21:09:06'),
    ('KC', 'adot', 'low', 'KC O: short passing (web: no 20+ air-yard completion since Wk 4)', 'web ESPN'),
    ('LAR', 'gun', 'high', 'LAR O: more shotgun in 2026', 'web tracker'),
    ('LAR', 'pa', 'low', 'LAR O: play action down to 25.9%', 'web tracker'),
    ('SF', 'pa', 'low', 'SF O: "doing way less play action"', 'booth Dec 13 16:10:11'),
    ('MIN', 'pa', 'high', 'MIN O: play action is the main weapon', 'booth Dec 6, Dec 10'),
    ('SEA', 'ed_pass', 'low', 'SEA O: "leaned heavily on the run game"', 'booth Dec 7 20:15:31'),
    ('PIT', 'adot', 'high', 'PIT O: Rudolph\'s long ball "makes a world of difference"', 'web Post-Gazette'),
    ('HOU', 'deep', 'high', 'HOU O: deep shots "all year"', 'booth Dec 6 20:02:00'),
    ('DEN', 'qb_out', 'high', 'DEN O: gets Nix outside the pocket', 'booth Dec 6 16:54:47'),
    ('MIA', 'adot', 'low', 'MIA O: quick game', 'booth Dec 6 16:01'),
]
METRICS = ['blitz', 'box', 'ed_pass', 'deep', 'adot', 'nohud', 'gun', 'pa', 'screen', 'qb_out']


def rows(path):
    op = gzip.open if path.endswith('.gz') else open
    with op(path, 'rt', encoding='utf-8', newline='') as f:
        yield from csv.DictReader(f)


def load(pbp_path, ftn_path, through_week):
    ftn = {}
    if ftn_path:
        for r in rows(ftn_path):
            ftn[(r.get('nflverse_game_id'), str(r.get('nflverse_play_id')).split('.')[0])] = r
    acc = defaultdict(lambda: defaultdict(list))
    games = defaultdict(set)
    tf = lambda v: 1.0 if str(v).upper() in ('1', '1.0', 'TRUE') else 0.0
    for r in rows(pbp_path):
        if r.get('season_type') != 'REG' or r.get('play_type') not in ('pass', 'run'):
            continue
        if through_week and int(float(r['week'])) > through_week:
            continue
        o, d = ALIAS.get(r['posteam'], r['posteam']), ALIAS.get(r['defteam'], r['defteam'])
        games[o].add(r['game_id']); games[d].add(r['game_id'])
        A, D = acc[o], acc[d]
        is_pass = r['play_type'] == 'pass'
        if r['down'] in ('1', '2', '1.0', '2.0'):
            A['ed_pass'].append(1.0 if is_pass else 0.0)
        A['nohud'].append(tf(r.get('no_huddle'))); A['gun'].append(tf(r.get('shotgun')))
        if is_pass:
            if r.get('air_yards') not in ('', 'NA', None):
                ay = float(r['air_yards']); A['adot'].append(ay); A['deep'].append(1.0 if ay >= 20 else 0.0)
        f = ftn.get((r['game_id'], str(r['play_id']).split('.')[0]))
        if f:
            if is_pass:
                A['pa'].append(tf(f.get('is_play_action'))); A['screen'].append(tf(f.get('is_screen_pass')))
                A['qb_out'].append(tf(f.get('is_qb_out_of_pocket')))
                if f.get('n_pass_rushers') not in ('', 'NA', None) and float(f['n_pass_rushers']) > 0:  # 0 = not charted
                    D['blitz'].append(1.0 if float(f['n_pass_rushers']) >= 5 else 0.0)
            if f.get('n_defense_box') not in ('', 'NA', None) and float(f['n_defense_box']) > 0:  # 0 = not charted
                D['box'].append(float(f['n_defense_box']))
    rates = {t: {m: (st.mean(v[m]) if v[m] else None) for m in METRICS} for t, v in acc.items()}
    return rates, {t: len(g) for t, g in games.items()}


def pooled(paths, ftns, through_week):
    out = defaultdict(lambda: defaultdict(list))
    for i, p in enumerate(paths):
        r, _ = load(p, ftns[i] if i < len(ftns) else None, None)
        for t, ms in r.items():
            for m, v in ms.items():
                if v is not None:
                    out[t][m].append(v)
    return {t: {m: st.mean(v) for m, v in ms.items()} for t, ms in out.items()}


def ranks(table, metric):
    vals = [(t, v[metric]) for t, v in table.items() if v.get(metric) is not None]
    return {t: i + 1 for i, (t, _) in enumerate(sorted(vals, key=lambda x: -x[1]))}, len(vals)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pbp', required=True); ap.add_argument('--ftn')
    ap.add_argument('--hist', nargs='*', default=[]); ap.add_argument('--hist-ftn', nargs='*', default=[])
    ap.add_argument('--through-week', type=int, default=14)
    a = ap.parse_args()
    cur, g = load(a.pbp, a.ftn, a.through_week)
    hist = pooled(a.hist, a.hist_ftn, None) if a.hist else {}
    model = {}
    for t in cur:
        w = N0 / (N0 + g.get(t, 0))
        model[t] = {}
        for m in METRICS:
            c, h = cur[t].get(m), hist.get(t, {}).get(m)
            model[t][m] = c if h is None else h if c is None else w * h + (1 - w) * c
    print(f'# Claims vs play-by-play through week {a.through_week} (rank of 32; 1 = highest)\n')
    print('| Claim | Metric | 2026 rate (rank) | History (rank) | Model blend (rank) | Verdict vs model |')
    print('|---|---|---|---|---|---|')
    agree = disagree = nodata = 0
    for team, m, direction, claim, ev in CLAIMS:
        cells = []
        verdict = 'no data'
        for tab in (cur, hist, model):
            if not tab or tab.get(team, {}).get(m) is None:
                cells.append('-'); continue
            rk, n = ranks(tab, m)
            cells.append(f'{tab[team][m]:.3f} ({rk[team]})')
        if model.get(team, {}).get(m) is not None:
            rk, n = ranks(model, m)
            top, bottom = rk[team] <= n / 3, rk[team] > 2 * n / 3
            ok = top if direction == 'high' else bottom
            mid = not top and not bottom
            verdict = 'agree' if ok else ('middle third' if mid else 'DISAGREE')
        agree += verdict == 'agree'; disagree += verdict == 'DISAGREE'; nodata += verdict == 'no data'
        print(f'| {claim} ({ev}) | {m} | {cells[0]} | {cells[1]} | {cells[2]} | {verdict} |')
    print(f'\nagree {agree}, disagree {disagree}, no data {nodata}, middle third {len(CLAIMS) - agree - disagree - nodata}')
    print('\nMetrics: blitz = 5+ pass rushers (FTN) on passes; box = FTN defenders in box; ed_pass = pass share on 1st/2nd down; '
          'deep = air yards >= 20 share; adot = mean air yards; nohud/gun = PBP flags; pa/screen/qb_out = FTN flags on passes.')


if __name__ == '__main__':
    main()
