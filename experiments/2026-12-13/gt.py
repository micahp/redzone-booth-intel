"""Ground truth from ESPN play-by-play: every 4th-down play and every TD, with wallclock in Central time."""
import json, glob, re
from datetime import datetime, timedelta, timezone

CT = timezone(timedelta(hours=-6))
out = {'fourth': [], 'td': [], 'games': []}
for f in sorted(glob.glob('g_*.json')):
    d = json.load(open(f, encoding='utf-8'))
    comp = d['header']['competitions'][0]
    teams = {c['team']['id']: c['team']['abbreviation'] for c in comp['competitors']}
    gid = f[2:-5]
    out['games'].append({'id': gid, 'teams': sorted(teams.values()), 'date': comp['date']})
    for dr in d.get('drives', {}).get('previous', []):
        off = dr.get('team', {}).get('abbreviation')
        for p in dr.get('plays', []):
            wc = p.get('wallclock')
            if not wc: continue
            t = datetime.fromisoformat(wc.replace('Z', '+00:00')).astimezone(CT)
            typ = p.get('type', {}).get('text', '')
            txt = p.get('text', '')
            if p.get('scoringPlay') and 'Touchdown' in typ:
                out['td'].append({'game': gid, 'team': off, 't': t.isoformat(), 'text': txt[:120]})
            if p.get('start', {}).get('down') == 4:
                low = txt.lower()
                if 'punts' in low or typ.startswith('Punt'): dec = 'punt'
                elif 'field goal' in low or 'Field Goal' in typ: dec = 'fg'
                elif 'timeout' in low or typ == 'Timeout' or 'two-minute' in low or 'end of' in low: continue
                elif typ == 'Penalty' and 'no play' in low: dec = 'penalty'
                elif 'kneels' in low: dec = 'kneel'
                else: dec = 'go'
                out['fourth'].append({'game': gid, 'teams': sorted(teams.values()), 'off': off, 't': t.isoformat(),
                    'q': p['period']['number'], 'clock': p['clock']['displayValue'],
                    'dist': p['start'].get('distance'), 'yl': p['start'].get('yardsToEndzoneText') or p['start'].get('yardLine'),
                    'dec': dec, 'type': typ, 'text': txt[:160]})
json.dump(out, open('gt.json', 'w'), indent=0, default=str)
from collections import Counter
print(len(out['games']), 'games', len(out['fourth']), 'fourth-down plays', Counter(x['dec'] for x in out['fourth']), len(out['td']), 'TDs')
