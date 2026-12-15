import re, random, json
B='E:/redzone_transcripts/'
lre=re.compile(r'^\[(\S+ \S+)\] (.*)$')
W=[('2026-11-22','2026-11-22 00:00','2026-11-22 19:15'),('2026-11-27','2026-11-29 11:00','2026-11-29 19:00'),('2026-12-06','2026-12-06 11:00','2026-12-06 19:10')]
L=[]
for f,a,b in W:
    for raw in open(B+f+'/transcript.txt',encoding='utf-8',errors='replace'):
        m=lre.match(raw.strip())
        if m and a<=m.group(1)[:16]<=b and len(m.group(2).split())>=3: L.append((m.group(1),m.group(2)))
json.dump(L,open('rz_lines.json','w'))
random.seed(42)
idx=sorted(random.sample(range(len(L)),100))
json.dump(idx,open('sample_idx.json','w'))
for n,i in enumerate(idx):
    print(f'#{n} [{L[i][0][5:]}]')
    for j in range(i-3,i+3):
        if 0<=j<len(L): print(('  >> ' if j==i else '     ')+L[j][1][:150])
