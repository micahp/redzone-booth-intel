"""Embed every transcript segment's voice with SpeechBrain ECAPA (speaker verification model).
Usage: python speaker_embed.py <day folder> [--from HH:MM] [--to HH:MM] [--limit N]
Writes <day>/speaker/embeddings.npy and <day>/speaker/segments.jsonl (same order).
CPU only, one thread by default so it stays light."""
import sys, json, argparse
from datetime import datetime
from pathlib import Path
import numpy as np, soundfile as sf, torch

ap = argparse.ArgumentParser()
ap.add_argument('day'); ap.add_argument('--from', dest='frm'); ap.add_argument('--to')
ap.add_argument('--limit', type=int); ap.add_argument('--date'); ap.add_argument('--threads', type=int, default=1)
ap.add_argument('--min-sec', type=float, default=1.0)
a = ap.parse_args()
torch.set_num_threads(a.threads)
from speechbrain.inference.speaker import EncoderClassifier
from speechbrain.utils.fetching import LocalStrategy
model = EncoderClassifier.from_hparams(source='speechbrain/spkrec-ecapa-voxceleb',
                                       savedir=str(Path(__file__).with_name('models') / 'ecapa'),
                                       run_opts={'device': 'cpu'}, local_strategy=LocalStrategy.COPY)
day = Path(a.day); out = day / 'speaker'; out.mkdir(exist_ok=True)
segs = [json.loads(l) for l in open(day / 'transcript.jsonl', encoding='utf-8')]
if a.date: segs = [s for s in segs if s['start'][:10] == a.date]
if a.frm: segs = [s for s in segs if s['start'][11:16] >= a.frm]
if a.to: segs = [s for s in segs if s['start'][11:16] <= a.to]
segs = [s for s in segs if (datetime.fromisoformat(s['end']) - datetime.fromisoformat(s['start'])).total_seconds() >= a.min_sec]
if a.limit: segs = segs[:a.limit]
cache = {}; embs = []; meta = []
for k, s in enumerate(segs):
    wav = day / 'audio' / s['chunk']
    if s['chunk'] not in cache:
        cache.clear()
        try: cache[s['chunk']] = sf.read(str(wav), dtype='float32')
        except Exception: continue
    x, sr = cache[s['chunk']]
    if x.ndim > 1: x = x.mean(1)
    c0 = datetime.strptime(s['chunk'][:19], '%Y-%m-%d_%H-%M-%S')
    i0 = int(max(0, (datetime.fromisoformat(s['start']) - c0).total_seconds()) * sr)
    i1 = int(max(0, (datetime.fromisoformat(s['end']) - c0).total_seconds()) * sr)
    seg = x[i0:i1]
    if len(seg) < sr * 0.8: continue
    with torch.no_grad():
        e = model.encode_batch(torch.from_numpy(seg).unsqueeze(0)).squeeze().numpy()
    embs.append(e / np.linalg.norm(e)); meta.append({'start': s['start'], 'end': s['end'], 'text': s['text'], 'chunk': s['chunk']})
    if k % 500 == 0: print(f'{k}/{len(segs)} {s["start"][11:19]}', flush=True)
np.save(out / 'embeddings.npy', np.array(embs, dtype=np.float32))
with open(out / 'segments.jsonl', 'w', encoding='utf-8') as f:
    for m in meta: f.write(json.dumps(m) + '\n')
print('done', len(embs), 'segments ->', out)
