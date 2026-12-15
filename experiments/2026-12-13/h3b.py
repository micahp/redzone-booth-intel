exec(open('h13.py',encoding='utf-8').read().split('# H1')[0].replace("print(f'{name","pass #"))
import random
SEASON=re.compile(r"\b(all (year|season)( long)?|this (year|season)|every week|known for|they like to|likes to|tend(s)? to|this is a (defense|offense|team) that|(doesn't|don't|do not) (blitz|run|throw|pressure)|(been|have been) doing|identity|historically|week in and week out|most in the (nfl|league)|in the (nfl|league) in)\b",re.I)
PLAY=re.compile(r"\b(blitz\w*|pressure|man coverage|zone|cover (zero|one|two|three)|play[- ]action|screen|formation|motion|tempo|no[- ]huddle)\b",re.I)
for name,ws in sets.items():
    L=[]
    for w in ws: L+=load(*w)
    clean=[re.sub(r'red ?zone|end zone','',s,flags=re.I) for _,s in L]
    words=sum(len(s.split()) for s in clean)
    # season claim AND a scheme word within the same 3-line window
    both=0
    for i in range(len(clean)):
        if SEASON.search(clean[i]) and PLAY.search(' '.join(clean[max(0,i-2):i+3])): both+=1
    s=sum(1 for x in clean if SEASON.search(x))
    print(f'{name:12s}: season-pattern lines {s} = {1000*s/words:.2f}/1k words; season-pattern + scheme word within 2 lines: {both} = {1000*both/words:.2f}/1k words')
