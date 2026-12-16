"""Pull general football-principle candidates from booth lines (RedZone host removed) and single-game broadcasts.
A candidate uses generic/causal language ("when you", "if you", "that's why", "the key is", "you have to") about football.
Uses the same day windows as tendencies/extract_candidates.py. Output: principles/candidates.jsonl"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, 'tendencies')
B = Path('E:/redzone_transcripts')
SOURCES = [
    ('2026-11-22', 'rz', '2026-11-22', '00:00', '19:15'),
    ('2026-11-25', 'single:GB@LAR', '2026-11-25', '00:00', '23:59'),
    ('2026-11-26', 'single:Thanksgiving', '2026-11-26', '00:00', '23:59'),
    ('2026-11-27', 'rz', '2026-11-29', '11:00', '19:00'),
    ('2026-11-29', 'single:LV@CLE', '2026-11-29', '19:00', '23:59'),
    ('2026-12-06', 'rz', '2026-12-06', '11:00', '19:10'),
    ('2026-12-06', 'single:HOU@PIT', '2026-12-06', '19:15', '23:59'),
    ('2026-12-07', 'single:DAL@SEA', '2026-12-07', '00:00', '23:59'),
    ('2026-12-10', 'single:MIN@NE', '2026-12-10', '20:00', '22:30'),
    ('2026-12-12-ufc', 'rz', '2026-12-13', '11:00', '18:45'),
    ('2026-12-12-ufc', 'single:BUF@GB', '2026-12-13', '19:00', '23:59'),
]
GENERIC = re.compile(r"\b(when you|if you|anytime you|any time you|every time you|whenever you|you (have|got|need|want) to|you can't|you don't want|that's why|that's what happens|the reason (is|why)|the key (is|to)|the (thing|idea|goal) (is|with)|you're (going|gonna) to|that's how you|it's all about|the beauty of|the problem (is|with)|the difference (is|between)|in this league|nfl (offenses|defenses|teams)|offenses (like|want|have)|defenses (like|want|have)|that's the (trick|key|idea)|is designed to|the whole idea|that's what (you|they) want)\b", re.I)
FOOTBALL = re.compile(r"\b(blitz|pressure|coverage|zone|man|safety|safeties|corner|linebacker|rush|pocket|sack|quarterback|qb|throw|pass|route|receiver|run|block|tackle|guard|center|snap|formation|motion|play[- ]action|screen|shotgun|huddle|tempo|clock|timeout|fourth|third down|first down|field goal|punt|kick|two[- ]point|red zone|end zone|leverage|gap|box|edge|line of scrimmage|offense|defense|play ?call|scheme|personnel|substitut|penalty|flag|hold|challenge|spot)\b", re.I)

out = []
for folder, kind, date, a, b in SOURCES:
    if kind == 'rz':
        rows = [json.loads(l) for l in open(B / folder / 'speaker' / 'labels.jsonl', encoding='utf-8')]
    else:
        rows = [json.loads(l) | {'speaker': 'BOOTH'} for l in open(B / folder / 'transcript.jsonl', encoding='utf-8')]
    rows = [r for r in rows if r['start'][:10] == date and a <= r['start'][11:16] <= b]
    n0 = len(out)
    for i, r in enumerate(rows):
        if r.get('speaker') != 'BOOTH' or len(r['text'].split()) < 6: continue
        t = r['text']
        if not (GENERIC.search(t) and FOOTBALL.search(t)): continue
        ctx = ' '.join(x['text'] for x in rows[max(0, i - 1): i + 2] if x.get('speaker', 'BOOTH') == 'BOOTH')
        out.append({'id': len(out), 'date': date, 'source': kind, 'start': r['start'][:19], 'text': t, 'context': ctx})
    print(f'{folder} {kind} {date}: {len(out) - n0} candidates')
with open('principles/candidates.jsonl', 'w', encoding='utf-8') as f:
    for o in out: f.write(json.dumps(o) + '\n')
print('total', len(out))
