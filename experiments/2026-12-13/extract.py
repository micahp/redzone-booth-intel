"""Experiment: how many real 4th-down decisions does the RedZone transcript capture, and can it attribute them?
Ground truth = ESPN play-by-play wallclock (gt.json). Transcript = RedZone Sunday windows."""
import json, re, statistics
from datetime import datetime, timedelta
from collections import Counter, defaultdict

BASE = 'E:/redzone_transcripts/'
WINDOWS = [('2026-11-22', '2026-11-22 00:00', '2026-11-22 19:15'),
           ('2026-11-27', '2026-11-29 11:00', '2026-11-29 19:00'),
           ('2026-12-06', '2026-12-06 11:00', '2026-12-06 19:10')]
lre = re.compile(r'^\[(\S+ \S+)\] (.*)$')
lines = []
for folder, a, b in WINDOWS:
    for raw in open(BASE + folder + '/transcript.txt', encoding='utf-8', errors='replace'):
        m = lre.match(raw.strip())
        if m and a <= m.group(1)[:16] <= b:
            lines.append((datetime.fromisoformat(m.group(1)), m.group(2)))
lines.sort()
times = [t for t, _ in lines]

gt = json.load(open('gt.json'))
def P(s): return datetime.fromisoformat(s).replace(tzinfo=None)
for x in gt['fourth'] + gt['td']: x['tt'] = P(x['t'])

# --- Calibrate broadcast lag with touchdowns
lags = []
for td in gt['td']:
    c = [(t - td['tt']).total_seconds() for t, s in lines if re.search(r'touchdown', s, re.I) and -60 <= (t - td['tt']).total_seconds() <= 300]
    if c: lags.append(min(c, key=abs))
print(f'TD lag: {len(lags)}/{len(gt["td"])} TDs have a "touchdown" line within -60..+300s; median lag {statistics.median(lags):.0f}s, IQR {statistics.quantiles(lags,n=4)}')

# --- Coverage: was the transcriber producing text around this play at all?
import bisect
def covered(t, w=60):
    i = bisect.bisect_left(times, t - timedelta(seconds=w))
    return i < len(times) and times[i] <= t + timedelta(seconds=w + 60)

TEAM = {'ARI':'Cardinals|Arizona','ATL':'Falcons|Atlanta','BAL':'Ravens|Baltimore','BUF':'Bills|Buffalo','CAR':'Panthers|Carolina',
 'CHI':'Bears|Chicago','CIN':'Bengals|Cincinnati','CLE':'Browns|Cleveland','DAL':'Cowboys|Dallas','DEN':'Broncos|Denver','DET':'Lions|Detroit',
 'GB':'Packers|Green Bay','HOU':'Texans|Houston','IND':'Colts|Indianapolis|Indy','JAX':'Jaguars|Jacksonville|Jags','KC':'Chiefs|Kansas City',
 'LAC':'Chargers','LAR':'Rams','LV':'Raiders|Las Vegas','MIA':'Dolphins|Miami','MIN':'Vikings|Minnesota','NE':'Patriots|New England|Pats',
 'NO':'Saints|New Orleans','NYG':'Giants','NYJ':'Jets','PHI':'Eagles|Philadelphia|Philly','PIT':'Steelers|Pittsburgh','SEA':'Seahawks|Seattle',
 'SF':'49ers|Niners|San Francisco','TB':'Buccaneers|Bucs|Tampa','TEN':'Titans|Tennessee','WSH':'Commanders|Washington'}
TRE = {k: re.compile(r'\b(' + v + r')\b', re.I) for k, v in TEAM.items()}
FOURTH = re.compile(r'\b(fourth|4th)\s*(and|down|&|n)\b|\bgo(ing)? for it\b|\bfourth and (goal|inches|short|long)', re.I)

# --- Transcript-only extraction (no ground truth used)
mentions = []
for i, (t, s) in enumerate(lines):
    if not FOURTH.search(s): continue
    ctx = ' '.join(x for _, x in lines[max(0, i-3): i+4])
    after = ' '.join(x for _, x in lines[i: i+8]).lower()
    teams = [k for k, r in TRE.items() if r.search(ctx)]
    if re.search(r'\bpunt', after): dec = 'punt'
    elif re.search(r'field goal|the kick is|kick is good|attempt from', after): dec = 'fg'
    elif re.search(r'go for it|going for it|keep the offense|stay(ing)? on the field|convert|sneak|first down', after): dec = 'go'
    else: dec = '?'
    mentions.append({'t': t, 'text': s, 'teams': teams, 'dec': dec, 'i': i})

# collapse mentions within 45s of each other (same situation talked about over several lines)
events = []
for m in mentions:
    if events and (m['t'] - events[-1]['t2']).total_seconds() <= 45:
        e = events[-1]; e['t2'] = m['t']; e['teams'] = list(dict.fromkeys(e['teams'] + m['teams']))
        if e['dec'] == '?': e['dec'] = m['dec']
        e['texts'].append(m['text'])
    else:
        events.append({'t': m['t'], 't2': m['t'], 'teams': list(m['teams']), 'dec': m['dec'], 'texts': [m['text']]})

# --- Match transcript events to GT 4th-down plays (lag window from TD calibration)
LO, HI = -30, 120
def cands(e):
    return [g for g in gt['fourth'] if LO <= (e['t'] - g['tt']).total_seconds() <= HI]
matched_gt = set(); rows = []
for e in events:
    c = cands(e)
    # prefer GT plays whose teams appear in the transcript context
    tc = [g for g in c if set(e['teams']) & set(g['teams'])]
    best = min(tc or c, key=lambda g: abs((e['t'] - g['tt']).total_seconds()), default=None)
    e['gt'] = best
    if best: matched_gt.add(id(best))
    rows.append(e)

n = len(events); m = sum(1 for e in events if e['gt'])
team_named = [e for e in events if e['gt'] and e['teams']]
team_right = [e for e in team_named if set(e['teams']) & set(e['gt']['teams'])]
off_right = [e for e in team_named if e['gt']['off'] in e['teams']]
dec_known = [e for e in events if e['gt'] and e['dec'] != '?']
dec_right = [e for e in dec_known if e['dec'] == e['gt']['dec']]
print(f'\nTranscript lines in RedZone windows: {len(lines)}')
print(f'Transcript 4th-down events: {n}; matched to a real 4th-down play within {LO}..+{HI}s: {m} ({m/n:.0%})')
print(f'  matched events naming any team nearby: {len(team_named)}/{m}; a team in the right game: {len(team_right)}/{len(team_named)}; offense named: {len(off_right)}/{len(team_named)}')
print(f'  decision inferred: {len(dec_known)}/{m}; correct: {len(dec_right)}/{len(dec_known)}')

span = (lines[0][0], lines[-1][0])
gtw = [g for g in gt['fourth'] if any(a <= g['t'][:16].replace('T', ' ') <= b for _, a, b in WINDOWS)]
gtc = [g for g in gtw if covered(g['tt'])]
print(f'\nReal 4th-down plays during the transcript windows: {len(gtw)}; with transcript text within ~1 min: {len(gtc)}')
for dec in ('go', 'punt', 'fg'):
    pool = [g for g in gtc if g['dec'] == dec]
    hit = [g for g in pool if id(g) in matched_gt]
    print(f'  {dec:5s}: {len(hit)}/{len(pool)} mentioned ({len(hit)/max(1,len(pool)):.0%})')
go = [g for g in gtc if g['dec'] == 'go']
print('\nGo-for-it plays and whether the transcript caught them:')
for g in sorted(go, key=lambda g: g['tt']):
    print(f"  {'HIT ' if id(g) in matched_gt else 'miss'} {g['t'][5:16]} {g['off']:>3} ({'/'.join(g['teams'])}) Q{g['q']} {g['clock']} 4th&{g['dist']}  {g['text'][:80]}")
json.dump([{**{k: v for k, v in e.items() if k != 'gt'}, 't': str(e['t']), 't2': str(e['t2']),
            'gt': (e['gt'] and {k: e['gt'][k] for k in ('off', 'teams', 'dec', 'q', 'clock', 'dist', 'text', 't')})} for e in rows],
          open('fourth_events.json', 'w'), indent=1)
# random baseline: how often does a random timestamp match a GT 4th down in the same window?
import random; random.seed(1)
rs = [lines[random.randrange(len(lines))][0] for _ in range(2000)]
base = sum(1 for t in rs if any(LO <= (t - g['tt']).total_seconds() <= HI for g in gt['fourth'])) / len(rs)
print(f'\nChance baseline: a random transcript time lands within the match window of some 4th-down play {base:.0%} of the time')

# ===== Strict matching + shifted-time control =====
gt['fourth'] = [g for g in gt['fourth'] if 'END QUARTER' not in g['text'] and 'END GAME' not in g['text']]
def strict(evts, shift=0):
    hits = []; used = set()
    for e in evts:
        t = e['t'] + timedelta(seconds=shift)
        c = [g for g in gt['fourth'] if LO <= (t - g['tt']).total_seconds() <= HI and set(e['teams']) & set(g['teams'])]
        if c:
            g = min(c, key=lambda g: abs((t - g['tt']).total_seconds())); hits.append((e, g)); used.add(id(g))
    return hits, used
named = [e for e in events if e['teams']]
hits, used = strict(named)
print(f'\n=== STRICT (time window AND a team from that game named within 3 lines) ===')
print(f'events naming a team: {len(named)}/{len(events)}; strict matches: {len(hits)} ({len(hits)/len(named):.0%})')
ctrl = []
for s in (-1800, -1200, -900, 900, 1200, 1800):
    h, _ = strict(named, s); ctrl.append(len(h)/len(named))
print(f'control (same events, times shifted +-15/20/30 min): {statistics.mean(ctrl):.0%} (range {min(ctrl):.0%}-{max(ctrl):.0%})')
offn = sum(1 for e, g in hits if g['off'] in e['teams'])
dk = [(e, g) for e, g in hits if e['dec'] != '?']
print(f'offense among named teams: {offn}/{len(hits)}; decision inferred {len(dk)}/{len(hits)}, correct {sum(1 for e,g in dk if e["dec"]==g["dec"])}/{len(dk)}')
for dec in ('go', 'punt', 'fg'):
    pool = [g for g in gtc if g['dec'] == dec]
    hit = [g for g in pool if id(g) in used]
    print(f'  recall {dec:5s}: {len(hit)}/{len(pool)} ({len(hit)/max(1,len(pool)):.0%})')
# per-team: how many real go-for-it decisions per team did RedZone capture with attribution?
per = Counter(g['off'] for g in gtc if g['dec']=='go' and id(g) in used)
allgo = Counter(g['off'] for g in gtc if g['dec']=='go')
print('go-for-it captured per offense (captured/real):', ', '.join(f'{k} {per[k]}/{v}' for k, v in allgo.most_common()))
# what does the decision text look like when wrong
print('\nwrong decision examples:')
for e, g in dk:
    if e['dec'] != g['dec']: print(f"  said {e['dec']:4s} real {g['dec']:4s} | {' / '.join(e['texts'])[:110]} || {g['text'][:70]}")
