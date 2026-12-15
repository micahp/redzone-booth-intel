import re, json
L=json.load(open('rz_lines.json'))
HOST=re.compile(r"(triple box|quad box|double box|(top|bottom) of (the|your) screen|upper (left|right)|lower (left|right)|let'?s (go|head|dip|pick up|check|show|bring you|take you)|we('ll)? (go|dip|head|swing|bounce)\b|go(ing)? there live|lives? to|dip(ped)? (back )?in|checking (in|out)|check(ing)? in on|(back|over) to (the )?[A-Z]|last time we (saw|dipped|were)|meanwhile|elsewhere|around the league|scoreboard|early window|late window|red ?zone channel|nfl red ?zone|seven hours|commercial[- ]free|going to (a )?commercial|is going to commercial|we('ve)? got (a )?(touchdown|game)|in the (afc|nfc) (north|south|east|west)|first place in the|playoff (picture|race|seed)|(loses|lose|win|wins) to [A-Z]|stay right here|keep it right here|(what a|wild) sequence there in)",re.I)
AD=re.compile(r"(brought to you by|presented by|sponsored by|insurance|wealth management|visit \w+\.com|terms apply|download the|app store|credit card|rates|financ|burger king|verizon|at&t|t-mobile|state farm|progressive|geico|tcl|chase,? make)",re.I)
def label(i, win=1):
    ctx=' '.join(L[j][1] for j in range(max(0,i-win),min(len(L),i+win+1)))
    if AD.search(L[i][1]): return 'X'
    if HOST.search(L[i][1]): return 'H'
    if HOST.search(ctx): return 'H'
    return 'G'
if __name__=='__main__':
    idx=json.load(open('sample_idx.json')); lab=json.load(open('labels.json'))
    for win in (0,1,2,3):
        conf={}
        for n,i in enumerate(idx):
            t=lab[str(n)]
            if t=='?': continue
            t='G' if t=='X' else t  # host vs not-host
            p=label(i,win); p='G' if p=='X' else p
            conf[(t,p)]=conf.get((t,p),0)+1
        tp=conf.get(('H','H'),0); fn=conf.get(('H','G'),0); fp=conf.get(('G','H'),0); tn=conf.get(('G','G'),0)
        print(f'window ±{win}: host recall {tp}/{tp+fn}, host precision {tp}/{tp+fp}, accuracy {(tp+tn)}/{tp+fn+fp+tn}')
