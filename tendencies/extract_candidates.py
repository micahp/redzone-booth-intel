"""Pull team-tendency candidate lines from the booth feed (RedZone days, host removed) and single-game broadcasts.
A candidate is a line with a habit/season pattern, or a scheme term said about "they/this offense/defense".
Each candidate is credited to teams named in the line or within 2 lines (team name, coach, or player from 2026 box scores).
Output: tendencies/candidates.jsonl"""
import json, re
from pathlib import Path
B = Path('E:/redzone_transcripts')
REF = json.load(open('reference/name_team_2026.json'))
TEAMS = json.load(open('reference/team_names.json'))
TRE = {k: re.compile(r'\b(' + v + r')\b', re.I) for k, v in TEAMS.items()}
FULL = {**REF['players_full'], **REF['coaches']}
FULL_RE = re.compile(r'\b(' + '|'.join(re.escape(n) for n in sorted(FULL, key=len, reverse=True)) + r')\b')
SUR = REF['surname_team']
SUR_RE = re.compile(r'\b(' + '|'.join(re.escape(s) for s in sorted(SUR, key=len, reverse=True)) + r')\b')

# RedZone windows (booth lines only) and single-game windows (all lines)
SOURCES = [
    ('2026-11-22', 'rz', '2026-11-22', '00:00', '19:15'),
    ('2026-11-25', 'single:GB@LAR', '2026-11-25', '00:00', '23:59'),
    ('2026-11-26', 'single:Thanksgiving', '2026-11-26', '00:00', '23:59'),
    ('2026-11-27', 'single:DEN@PIT', '2026-11-27', '00:00', '23:59'),
    ('2026-11-27', 'rz', '2026-11-29', '11:00', '19:00'),
    ('2026-11-29', 'single:LV@CLE', '2026-11-29', '19:00', '23:59'),
    ('2026-12-06', 'rz', '2026-12-06', '11:00', '19:10'),
    ('2026-12-06', 'single:HOU@PIT', '2026-12-06', '19:15', '23:59'),
    ('2026-12-07', 'single:DAL@SEA', '2026-12-07', '00:00', '23:59'),
    ('2026-12-10', 'single:MIN@NE', '2026-12-10', '20:00', '22:30'),
    ('2026-12-12-ufc', 'rz', '2026-12-13', '11:00', '18:45'),
    ('2026-12-12-ufc', 'single:BUF@GB', '2026-12-13', '19:00', '23:59'),
]
HABIT = re.compile(r"\b(all (year|season)( long)?|this (year|season)|every (week|game)|most of the (time|year|season)|tend(s)? to|likes? to|loves? to|known for|identity|staple|bread and butter|(they|he)('ve| have|'s| has)? been (doing|running|using|playing|calling|living)|week in and week out|as they (so )?often do|over and over|a lot of (zone|man|blitz|pressure|play action|motion|screens|runs|shotgun|empty|two[- ]high|single[- ]high)|(this|that|their) (offense|defense|team|unit|coach|staff) (is|has|does|likes|loves|wants|plays|runs|doesn't|won't|can't)|this is a (defense|offense|team) that|(doesn't|don't|does not|do not) (blitz|run|throw|pressure|huddle) (a lot|much|often))\b", re.I)
SCHEME = re.compile(r"\b(blitz\w*|pressure|man coverage|man to man|zone coverage|zone|cover (zero|one|two|three|four|0|1|2|3|4)|play[- ]action|screen\w*|rpo|motion|tempo|no[- ]huddle|personnel|formation|shotgun|under center|run game|ground game|running game|outside zone|inside zone|duo|stunt\w*|twist\w*|disguis\w*|in the box|aggressive|conservative|go for it|analytics|deep shots?|vertical|quick game|get the ball out|explosive)\b", re.I)
SUBJ = re.compile(r"\b(they|their|this (offense|defense)|that (offense|defense)|he)\b", re.I)
STRIP = re.compile(r'red ?zone|end zone|landing zone|time zone', re.I)

def teams_in(text):
    t = set(k for k, r in TRE.items() if r.search(text))
    t |= {FULL[m] for m in FULL_RE.findall(text)}
    t |= {SUR[m] for m in SUR_RE.findall(text)}
    return t

out = []
for folder, kind, date, a, b in SOURCES:
    lab = B / folder / 'speaker' / 'labels.jsonl'
    if kind == 'rz':
        if not lab.exists(): print('skip (not split yet):', folder, date); continue
        rows = [json.loads(l) for l in open(lab, encoding='utf-8')]
    else:
        rows = [json.loads(l) | {'speaker': 'BOOTH'} for l in open(B / folder / 'transcript.jsonl', encoding='utf-8')]
    rows = [r for r in rows if r['start'][:10] == date and a <= r['start'][11:16] <= b]
    n0 = len(out)
    for i, r in enumerate(rows):
        if r['speaker'] != 'BOOTH' or len(r['text'].split()) < 4: continue
        t = STRIP.sub(' ', r['text'])
        hit = HABIT.search(t) or (SCHEME.search(t) and SUBJ.search(t))
        if not hit: continue
        ctx_rows = [x for x in rows[max(0, i - 2): i + 3] if x.get('speaker', 'BOOTH') == 'BOOTH']
        ctx = ' '.join(x['text'] for x in ctx_rows)
        own = teams_in(r['text']); near = teams_in(ctx) - own
        out.append({'date': date, 'source': kind, 'start': r['start'][:19], 'text': r['text'], 'context': ctx,
                    'teams_line': sorted(own), 'teams_near': sorted(near), 'habit': bool(HABIT.search(t)),
                    'scheme': sorted({m.group(0).lower() for m in SCHEME.finditer(t)})})
    print(f'{folder} {kind} {date}: {len(rows)} lines -> {len(out) - n0} candidates')
with open('tendencies/candidates.jsonl', 'w', encoding='utf-8') as f:
    for o in out: f.write(json.dumps(o) + '\n')
att = [o for o in out if o['teams_line'] or o['teams_near']]
print('total', len(out), 'credited to a team', len(att))
