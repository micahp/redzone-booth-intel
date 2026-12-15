import json, re, numpy as np
B='E:/redzone_transcripts/'
DAYS=['2026-11-22','2026-11-27','2026-12-06']
RZ=[('2026-11-22 00:00','2026-11-22 19:15'),('2026-11-29 11:00','2026-11-29 19:00'),('2026-12-06 11:00','2026-12-06 19:10')]
E=[];M=[]
for d in DAYS:
    E.append(np.load(B+d+'/speaker/embeddings.npy'))
    M+= [json.loads(l) for l in open(B+d+'/speaker/segments.jsonl',encoding='utf-8')]
E=np.vstack(E)
inrz=np.array([any(a<=m['start'][:16].replace('T',' ')<=b for a,b in RZ) for m in M])
print('segments',len(M),'in RedZone windows',inrz.sum())
SEED=re.compile(r"triple box|double box|quad box|bottom of (the|your) screen|top of (the|your) screen|let'?s (go|head|dip)|last time we (saw|dipped)|dip back in|going there live|keep it right here|nfl red ?zone|early window|late window|you see the scoreboard",re.I)
seed=np.array([bool(SEED.search(m['text'])) for m in M])&inrz
print('seed segments',seed.sum())
c=E[seed].mean(0); c/=np.linalg.norm(c)
for it in range(5):
    s=E@c
    sel=(s>0.55)&inrz
    c=E[sel].mean(0); c/=np.linalg.norm(c)
s=E@c
np.save('host_centroid.npy',c); np.save('host_sim.npy',s)
print('seed sims: median %.2f, p10 %.2f'%(np.median(s[seed]),np.percentile(s[seed],10)))
h,edges=np.histogram(s[inrz],bins=20,range=(-0.2,0.8))
for k in range(20): print(f'{edges[k]:+.2f} {"#"*(h[k]//40)} {h[k]}')
print('single-game (outside RZ) segments above 0.5:',((s>0.5)&~inrz).sum(),'of',(~inrz).sum())
json.dump([m['start'] for m in M],open('seg_starts.json','w'))
