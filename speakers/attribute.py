"""Cluster a day's voices (thr 0.65) and attribute each cluster to a game by (a) teams named and (b) ESPN plays happening while it speaks."""
import json, sys, re, glob, numpy as np
from datetime import datetime, timedelta, timezone
from collections import Counter
from sklearn.cluster import AgglomerativeClustering
day, folder, a, b = sys.argv[1:5]; THR = 0.65
B = 'E:/redzone_transcripts/'; CT = timezone(timedelta(hours=-6))
L = [json.loads(l) for l in open(B + folder + '/speaker/labels.jsonl', encoding='utf-8')]
E = np.load(B + folder + '/speaker/embeddings.npy')
T = lambda s: datetime.fromisoformat(s)
dur = np.array([(T(m['end']) - T(m['start'])).total_seconds() for m in L])
idx = np.where(np.array([m['start'][:10] == day and a <= m['start'][11:16] <= b for m in L]) & (dur >= 2.0))[0]
lab = AgglomerativeClustering(n_clusters=None, metric='cosine', linkage='average', distance_threshold=THR).fit_predict(E[idx])
TEAM = json.load(open('reference/team_names.json'))
TRE = {k: re.compile(r'\b(' + v + r')\b', re.I) for k, v in TEAM.items()}
games = [g for g in json.load(open('data/games.json')) if datetime.fromisoformat(g['date'].replace('Z', '+00:00')).astimezone(CT).strftime('%Y-%m-%d') == day]
crews = {frozenset((c['away'], c['home'])): c for c in json.load(open('reference/crews-2026-weeks-11-14.json')) if c['date'] == day}
plays = {}
for g in games:
    d = json.load(open(f"data/espn/g_{g['id']}.json", encoding='utf-8'))
    plays[g['id']] = sorted(datetime.fromisoformat(p['wallclock'].replace('Z', '+00:00')).astimezone(CT).replace(tzinfo=None)
                            for dr in d.get('drives', {}).get('previous', []) for p in dr.get('plays', []) if p.get('wallclock'))
gname = {g['id']: f"{g['away']}@{g['home']}" for g in games}
def live(gid, t):  # a play of this game within the last 90 s (broadcast lag ~40 s)
    import bisect
    ps = plays[gid]; i = bisect.bisect_right(ps, t)
    return i > 0 and (t - ps[i - 1]).total_seconds() <= 90
out = []
for c in range(lab.max() + 1):
    seg = [L[i] for i in idx[lab == c]]
    if len(seg) < 20: continue
    host = sum(s['speaker'] == 'HOST' for s in seg) / len(seg)
    tv = Counter()
    for s in seg:
        for g in games:
            if TRE[g['away']].search(s['text']) or TRE[g['home']].search(s['text']): tv[g['id']] += 1
    lv = Counter()
    for s in seg:
        for g in games:
            if live(g['id'], T(s['start'])): lv[g['id']] += 1
    # time-vote lift vs how often each game is "live" at random RedZone moments
    allt = [T(L[i]['start']) for i in idx]
    base = {g['id']: sum(live(g['id'], t) for t in allt) / len(allt) for g in games}
    lift = {gid: (lv[gid] / len(seg)) / max(base[gid], 1e-6) for gid in lv}
    tg = tv.most_common(1)[0] if tv else (None, 0)
    lg = max(lift, key=lift.get) if lift else None
    span = (seg[0]['start'][11:16], seg[-1]['start'][11:16])
    pbp = sum(bool(re.search(r'\b(snap|hand(s|ed)? off|throws|fires|tackled|incomplete|caught|first down|scrambl)', s['text'], re.I)) for s in seg) / len(seg)
    out.append({'cluster': c, 'n': len(seg), 'host': round(host, 2), 'span': span,
                'teams_game': gname.get(tg[0]), 'teams_votes': f"{tg[1]}/{sum(tv.values())}",
                'time_game': gname.get(lg), 'time_lift': round(lift.get(lg, 0), 1), 'pbp_share': round(pbp, 2),
                'agree': tg[0] == lg and tg[0] is not None})
for o in sorted(out, key=lambda o: -o['n']): print(o)
print('clusters:', len(out), 'teams and time agree:', sum(o['agree'] for o in out))
np.save(f'data/clusters_{day}.npy', np.c_[idx, lab])
json.dump(out, open(f'data/clusters_{day}.json', 'w'), indent=1)
