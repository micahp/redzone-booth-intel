import json, re, numpy as np
from datetime import datetime
B='E:/redzone_transcripts/'
DAYS=['2026-11-22','2026-11-27','2026-12-06']
RZ=[('2026-11-22 00:00','2026-11-22 19:15'),('2026-11-29 11:00','2026-11-29 19:00'),('2026-12-06 11:00','2026-12-06 19:10')]
M=[]
for d in DAYS: M+=[json.loads(l) for l in open(B+d+'/speaker/segments.jsonl',encoding='utf-8')]
s=np.load('host_sim.npy')
inrz=[any(a<=m['start'][:16].replace('T',' ')<=b for a,b in RZ) for m in M]
groups={'RedZone host':[],'RedZone booth':[],'Single-game booth':[]}
for m,x,r in zip(M,s,inrz):
    g='RedZone host' if (r and x>0.5) else ('RedZone booth' if r else 'Single-game booth')
    groups[g].append(m)
C={
 'scheme words':r"\b(blitz\w*|man coverage|man to man|zone coverage|cover (zero|one|two|three|0|1|2|3)|play[- ]action|screen|scheme|personnel|formation|motion|no[- ]huddle|tempo|in the box|pressure|stunt|coverage|coordinator|play ?caller|game plan)\b",
 'season pattern':r"\b(all (year|season)( long)?|this (year|season)|every week|known for|they like to|likes to|tend(s)? to|this is a (defense|offense|team) that|identity|week in and week out)\b",
 'standings/playoffs':r"\b(first place|playoff\w*|standings|division (lead|title|race)|seed\w*|wild card|(afc|nfc) (north|south|east|west)|clinch\w*|record (to|of)|\d+ and \d+ on the (year|season))\b",
 'scores/game state':r"\b(lead\w*|trail\w*|tie[ds]?|up \d+|down \d+|one[- ]score|two[- ]score|score is|\d+ to \d+)\b",
 'fourth down':r"\b(fourth|4th) (and|down)\b|\bgo(ing)? for it\b",
 'injury':r"\b(injur\w*|hurt|limp\w*|medical tent|questionable|ruled out|concussion|evaluated)\b",
 'switch/navigation':r"\b(triple box|double box|quad box|let'?s (go|head|dip)|dip(ped)? (back )?in|we('ll)? go (to|back)|bottom of the screen|top of the screen|live (to|in)|meanwhile|elsewhere)\b",
 'stats/records':r"\b(career[- ]high|franchise|history|record|most (in|since)|first time since|yards (on the day|today|this season)|touchdowns? (on the day|today|this season)|leads? the (nfl|league))\b",
 'play-by-play':r"\b(snap|hand(s|ed)? (it )?off|throws|fires|scrambl\w*|tackled|first down|incomplete|caught|picked off|sacked)\b",
 'opinion/analysis':r"\b(I think|you (have|got) to|you want|you see|watch (him|this|how)|look at|that's why|the key|you can't)\b",
}
print(f"{'':20s}" + ''.join(f'{g:>20s}' for g in groups))
W={}; D={}
for g,ms in groups.items():
    W[g]=sum(len(m['text'].split()) for m in ms)
    D[g]=sum((datetime.fromisoformat(m['end'])-datetime.fromisoformat(m['start'])).total_seconds() for m in ms)
print(f"{'segments':20s}"+''.join(f'{len(ms):>20d}' for ms in groups.values()))
print(f"{'words':20s}"+''.join(f'{W[g]:>20d}' for g in groups))
print(f"{'words per second':20s}"+''.join(f'{W[g]/D[g]:>20.2f}' for g in groups))
print('--- lines per 1,000 words ---')
for k,p in C.items():
    r=re.compile(p,re.I)
    print(f'{k:20s}'+''.join(f'{1000*sum(1 for m in ms if r.search(re.sub(r"red ?zone|end zone","",m["text"],flags=re.I)))/W[g]:>20.2f}' for g,ms in groups.items()))
# team names per 1k words
T=r"\b(Cardinals|Falcons|Ravens|Bills|Panthers|Bears|Bengals|Browns|Cowboys|Broncos|Lions|Packers|Texans|Colts|Jaguars|Jags|Chiefs|Chargers|Rams|Raiders|Dolphins|Vikings|Patriots|Saints|Giants|Jets|Eagles|Steelers|Seahawks|49ers|Niners|Buccaneers|Bucs|Titans|Commanders)\b"
print(f"{'team names':20s}"+''.join(f'{1000*sum(len(re.findall(T,m["text"])) for m in ms)/W[g]:>20.2f}' for g,ms in groups.items()))
json.dump({g:[m['start']+' | '+m['text'] for m in ms] for g,ms in groups.items()},open('groups.json','w'))
