"""Label each embedded segment HOST or BOOTH by cosine similarity to the saved RedZone host centroid.
Usage: python label_host.py <day folder> [--threshold 0.5]
Reads <day>/speaker/embeddings.npy + segments.jsonl; writes <day>/speaker/labels.jsonl and transcript_speaker.txt.
Same rule as Nov 22 / Nov 29 / Dec 6 (host sims are bimodal: booth ~0.15, host ~0.7)."""
import sys, json, argparse
from pathlib import Path
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('day'); ap.add_argument('--threshold', type=float, default=0.5)
a = ap.parse_args()
sp = Path(a.day) / 'speaker'
E = np.load(sp / 'embeddings.npy')
segs = [json.loads(l) for l in open(sp / 'segments.jsonl', encoding='utf-8')]
c = np.load(Path(__file__).with_name('host_centroid.npy')); c = c / np.linalg.norm(c)
sims = (E / np.linalg.norm(E, axis=1, keepdims=True)) @ c
with open(sp / 'labels.jsonl', 'w', encoding='utf-8') as f, open(sp / 'transcript_speaker.txt', 'w', encoding='utf-8') as g:
    for s, v in zip(segs, sims):
        lab = 'HOST' if v > a.threshold else 'BOOTH'
        f.write(json.dumps({**s, 'speaker': lab, 'host_sim': round(float(v), 3)}) + '\n')
        g.write(f"[{s['start'][:19].replace('T', ' ')}] [{lab}] {s['text']}\n")
hist = np.histogram(sims, bins=[-1, .2, .3, .4, .5, .6, .7, 1])[0]
print(f'{len(segs)} segments, HOST {int((sims > a.threshold).sum())}, histogram by 0.2/.3/.4/.5/.6/.7: {hist.tolist()}')
