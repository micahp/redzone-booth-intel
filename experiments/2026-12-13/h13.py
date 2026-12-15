import re, json
from datetime import datetime
B='E:/redzone_transcripts/'
lre=re.compile(r'^\[(\S+ \S+)\] (.*)$')
def load(folder,a,b):
    out=[]
    for raw in open(B+folder+'/transcript.txt',encoding='utf-8',errors='replace'):
        m=lre.match(raw.strip())
        if m and a<=m.group(1)[:16]<=b: out.append((m.group(1),m.group(2)))
    return out
SCHEME=re.compile(r"\b(blitz\w*|man coverage|man to man|zone coverage|cover (zero|one|two|three|0|1|2|3)|play[- ]action|screen game|run game|ground game|scheme|tendenc\w*|they like to|likes to|identity|personnel|formation|motion|no[- ]huddle|tempo|in the box|box count|pressure|stunt|twist|coverage|coordinator|play ?caller|game plan|aggressive)\b",re.I)
sets={'RedZone':[('2026-11-22','2026-11-22 00:00','2026-11-22 19:15'),('2026-11-27','2026-11-29 11:00','2026-11-29 19:00'),('2026-12-06','2026-12-06 11:00','2026-12-06 19:10')],
 'Single game':[('2026-11-26','2026-11-26 00:00','2026-11-26 23:59'),('2026-11-29','2026-11-29 19:30','2026-11-29 23:59'),('2026-12-06','2026-12-06 19:15','2026-12-06 23:59'),('2026-12-07','2026-12-07 00:00','2026-12-07 23:59'),('2026-12-10','2026-12-10 20:00','2026-12-10 22:30')]}
for name,ws in sets.items():
    tot=0;hit=0;words=0;hrs=0
    for w in ws:
        L=load(*w); tot+=len(L); hit+=sum(1 for _,s in L if SCHEME.search(re.sub(r'red ?zone|end zone','',s,flags=re.I))); words+=sum(len(s.split()) for _,s in L)
        if L: hrs+=(datetime.fromisoformat(L[-1][0])-datetime.fromisoformat(L[0][0])).total_seconds()/3600
    print(f'{name:12s}: {tot} lines, {words} words, ~{hrs:.1f} h; scheme-term lines {hit} = {1000*hit/words:.1f} per 1,000 words, {hit/hrs:.0f} per hour')
# H1: coverage per game in RedZone windows
gt=json.load(open('gt.json'))
TEAM={'ARI':'Cardinals|Arizona','ATL':'Falcons|Atlanta','BAL':'Ravens|Baltimore','BUF':'Bills|Buffalo','CAR':'Panthers|Carolina','CHI':'Bears|Chicago','CIN':'Bengals|Cincinnati','CLE':'Browns|Cleveland','DAL':'Cowboys|Dallas','DEN':'Broncos|Denver','DET':'Lions|Detroit','GB':'Packers|Green Bay','HOU':'Texans|Houston','IND':'Colts|Indianapolis','JAX':'Jaguars|Jacksonville|Jags','KC':'Chiefs|Kansas City','LAC':'Chargers','LAR':'Rams','LV':'Raiders|Las Vegas','MIA':'Dolphins|Miami','MIN':'Vikings|Minnesota','NE':'Patriots|New England','NO':'Saints|New Orleans','NYG':'Giants','NYJ':'Jets','PHI':'Eagles|Philadelphia','PIT':'Steelers|Pittsburgh','SEA':'Seahawks|Seattle','SF':'49ers|Niners|San Francisco','TB':'Buccaneers|Bucs|Tampa','TEN':'Titans|Tennessee','WSH':'Commanders|Washington'}
L=[]
for w in sets['RedZone']: L+=load(*w)
txt=' '.join(s for _,s in L)
from datetime import timedelta
print('\nRedZone team-name mentions per game (both teams summed), only games inside the captured time span:')
start=min(t for t,_ in L); end=max(t for t,_ in L)
for g in gt['games']:
    k=g['date'][:10]
    gl=[s for t,s in L if t[:10]==(k if g['date'][11:13]!='01' else k)]
    n=sum(len(re.findall(r'\b('+TEAM[a]+r')\b',' '.join(gl),re.I)) for a in g['teams'])
    print(f"  {k} {'/'.join(g['teams']):8s} {n}")
