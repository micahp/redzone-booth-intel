"""Blind sample of candidate 'explanation' lines from RedZone windows, stratified by speaker, shuffled, speaker hidden."""
import json, re, random
B='E:/redzone_transcripts/'
RZ=[('2026-11-22 00:00','2026-11-22 19:15'),('2026-11-29 11:00','2026-11-29 19:00'),('2026-12-06 11:00','2026-12-06 19:10')]
CAND=re.compile(r"\b(blitz\w*|coverage|man to man|zone|play[- ]action|scheme|formation|personnel|motion|tempo|pressure|in the box|all (year|season)|this (year|season)|they like to|likes to|tend(s)? to|known for|identity|that's why|the reason|because|when you|you have to|you want to|the key|what (they|he)'s doing|game plan|aggressive|conservative|go for it|fourth (and|down)|injur\w*|questionable|ruled out)\b",re.I)
rows={'HOST':[], 'BOOTH':[]}
for d in ['2026-11-22','2026-11-27','2026-12-06']:
    L=[json.loads(l) for l in open(B+d+'/speaker/labels.jsonl',encoding='utf-8')]
    for i,m in enumerate(L):
        t=m['start'][:16].replace('T',' ')
        if not any(a<=t<=b for a,b in RZ): continue
        txt=re.sub(r'red ?zone|end zone','',m['text'],flags=re.I)
        if len(m['text'].split())<5 or not CAND.search(txt): continue
        ctx=[L[j]['text'] for j in range(max(0,i-2),min(len(L),i+3))]
        rows[m['speaker']].append({'start':m['start'][:19],'speaker':m['speaker'],'text':m['text'],'ctx':ctx})
print({k:len(v) for k,v in rows.items()})
random.seed(7)
pick=random.sample(rows['HOST'],50)+random.sample(rows['BOOTH'],50)
random.shuffle(pick)
json.dump({'counts':{k:len(v) for k,v in rows.items()},'items':pick},open('data_split_sample.json','w'),indent=0)
with open('blind.txt','w',encoding='utf-8') as f:
    for n,p in enumerate(pick):
        f.write(f"#{n}\n"+'\n'.join(('  >> ' if c==p['text'] else '     ')+c[:160] for c in p['ctx'])+'\n')
