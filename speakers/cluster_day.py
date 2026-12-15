"""Cluster one day's RedZone-window voices into speakers; calibrate the threshold on the host (known speaker)."""
import json, sys, numpy as np
from datetime import datetime
from sklearn.cluster import AgglomerativeClustering
day, folder, a, b = sys.argv[1:5]          # e.g. 2026-12-06 2026-12-06 11:00 19:10
B = 'E:/redzone_transcripts/'
L = [json.loads(l) for l in open(B + folder + '/speaker/labels.jsonl', encoding='utf-8')]
E = np.load(B + folder + '/speaker/embeddings.npy')
dur = np.array([(datetime.fromisoformat(m['end']) - datetime.fromisoformat(m['start'])).total_seconds() for m in L])
win = np.array([m['start'][:10] == day and a <= m['start'][11:16] <= b for m in L])
use = win & (dur >= 2.0)
idx = np.where(use)[0]; X = E[idx]
host = np.array([L[i]['speaker'] == 'HOST' for i in idx])
print(day, 'segments >=2s:', len(idx), 'host:', host.sum())
for thr in (0.55, 0.6, 0.65, 0.7, 0.75):
    lab = AgglomerativeClustering(n_clusters=None, metric='cosine', linkage='average', distance_threshold=thr).fit_predict(X)
    hc = np.bincount(lab[host]).argmax()
    hrec = (lab[host] == hc).mean(); hpur = host[lab == hc].mean()
    sizes = np.bincount(lab); big = (sizes >= 20).sum()
    cover = sizes[sizes >= 20].sum() / len(lab)
    print(f'  thr {thr}: clusters {lab.max()+1}, with >=20 segs {big} (cover {cover:.0%}); host in one cluster {hrec:.0%}, that cluster is host {hpur:.0%}')
