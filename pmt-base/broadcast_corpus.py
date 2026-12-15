#!/usr/bin/env python3
"""broadcast_corpus.py — join whisper signals to the Kalshi price tape into a labeled corpus,
to VALIDATE whether the broadcast leads the price (the only honest basis for a paid feed).

For each extracted signal we record the subject-team's advance-market mid at the signal time and
at +2min / +5min, then test whether the price moved in the signal's direction ('led'). Also tags
the final settled outcome so we can later ask "did bullish-X signals precede X advancing?".

Metric caveat: forward price move after a signal is a WEAK lead test (signal + price may both be
reacting to the same on-pitch event). It's a first cut; refine once N games accumulate.

Usage: broadcast_corpus.py <signals_tag> <match_code e.g. ARGSUI|NORENG> [outcome_abbrev]
Output: appends rows to data/broadcast/corpus.jsonl + prints a hit-rate summary by signal type.
"""
import json, glob, os, sys, bisect
from collections import defaultdict
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, "data", "broadcast")
OFDIR = os.path.join(HERE, "data", "orderflow")

# subject text (substring, lowercased) -> advance-market ticker abbrev. Teams + key players.
TEAM = {
    'england': 'ENG', 'norway': 'NOR', 'argentina': 'ARG', 'switzerland': 'SUI', 'swiss': 'SUI',
    'bellingham': 'ENG', 'saka': 'ENG', 'kane': 'ENG', 'pickford': 'ENG', 'rogers': 'ENG',
    'haaland': 'NOR', 'schjelderup': 'NOR', 'odegaard': 'NOR', 'nusa': 'NOR', 'nyland': 'NOR',
    'messi': 'ARG', 'mac allister': 'ARG', 'alvarez': 'ARG', 'martinez': 'ARG', 'paredes': 'ARG',
    'ndoye': 'SUI', 'embolo': 'SUI', 'xhaka': 'SUI', 'rodriguez': 'SUI', 'elvedi': 'SUI',
}


def team_of(subject):
    s = (subject or '').lower()
    for k, v in TEAM.items():
        if k in s:
            return v
    return None


def parse_ts(t):
    try:
        return datetime.fromisoformat(t.replace('Z', '+00:00')).timestamp()
    except Exception:
        return None


def load_prices(match_code):
    px = {}
    for f in glob.glob(os.path.join(OFDIR, "KXWCADVANCE_*.jsonl")):
        for l in open(f):
            try:
                d = json.loads(l)
            except Exception:
                continue
            tk = d.get('ticker', '')
            if match_code not in tk:
                continue
            b, a = d.get('best_yes_bid'), d.get('best_yes_ask')
            if not (b and a):
                continue
            ep = parse_ts(d.get('ts', ''))
            if ep is None:
                continue
            px.setdefault(tk.split('-')[-1], []).append((ep, (b + a) / 2))
    for ab in px:
        px[ab].sort()
    return px


def price_at(series, ep):
    eps = [x[0] for x in series]
    i = bisect.bisect_right(eps, ep) - 1
    if i < 0:
        return series[0][1] if series else None
    return series[i][1]


def main():
    tag, match = sys.argv[1], sys.argv[2]
    outcome = sys.argv[3] if len(sys.argv) > 3 else None
    px = load_prices(match)
    rows = []
    for l in open(os.path.join(OUTDIR, f"{tag}_signals.jsonl")):
        s = json.loads(l)
        ab = team_of(s.get('subject'))
        ep = parse_ts(s.get('ts', ''))
        if not ab or ab not in px or ep is None:
            continue
        p0 = price_at(px[ab], ep)
        if p0 is None:
            continue
        p2, p5 = price_at(px[ab], ep + 120), price_at(px[ab], ep + 300)
        bull = s.get('direction') == 'bullish'
        d2, d5 = (p2 - p0), (p5 - p0)
        rows.append({
            'game': match, 'ts': s['ts'], 'subject': s.get('subject'), 'team': ab,
            'type': s.get('type'), 'direction': s.get('direction'), 'strength': s.get('strength'),
            'p0': round(p0 * 100, 1), 'd2': round(d2 * 100, 1), 'd5': round(d5 * 100, 1),
            'led2': (d2 > 0) if bull else (d2 < 0), 'led5': (d5 > 0) if bull else (d5 < 0),
            'advanced': (outcome == ab) if outcome else None, 'quote': (s.get('quote') or '')[:80],
        })
    with open(os.path.join(OUTDIR, 'corpus.jsonl'), 'a') as fh:
        for r in rows:
            fh.write(json.dumps(r) + '\n')
    n = len(rows)
    print(f"[corpus] {tag} ({match}): {n} joined signals -> data/broadcast/corpus.jsonl"
          + (f" | outcome={outcome} advanced" if outcome else " | outcome=pending"))
    if not n:
        return
    agg = defaultdict(lambda: [0, 0, 0, 0.0, 0.0])
    for r in rows:
        a = agg[r['type']]
        a[0] += 1; a[1] += r['led2']; a[2] += r['led5']; a[3] += r['d2']; a[4] += r['d5']
    print(f"  {'type':10} {'n':>3} {'led2%':>6} {'led5%':>6} {'avgD2':>6} {'avgD5':>6}")
    for t, a in sorted(agg.items(), key=lambda kv: -kv[1][0]):
        c = a[0]
        print(f"  {t:10} {c:>3} {100*a[1]/c:>5.0f}% {100*a[2]/c:>5.0f}% {a[3]/c:>+5.1f} {a[4]/c:>+5.1f}")
    print(f"  {'ALL':10} {n:>3} {100*sum(r['led2'] for r in rows)/n:>5.0f}% "
          f"{100*sum(r['led5'] for r in rows)/n:>5.0f}% {sum(r['d2'] for r in rows)/n:>+5.1f} "
          f"{sum(r['d5'] for r in rows)/n:>+5.1f}")


if __name__ == '__main__':
    main()
