#!/usr/bin/env python3
"""Reproducible, read-only joins for the July 2026 WC transcript study.

The script deliberately uses an explicit game/team/ticker crosswalk.  It never
matches a market from a display name, and it never writes to the captured data.

Examples:
    python3 wc_transcript_mining.py
    python3 wc_transcript_mining.py --events
    python3 wc_transcript_mining.py --candidates
"""

import argparse
import bisect
import glob
import json
import os
import re
import statistics
from collections import defaultdict
from datetime import datetime
from difflib import SequenceMatcher


HERE = os.path.dirname(os.path.abspath(__file__))
BROADCAST_DIR = os.path.join(HERE, "data", "broadcast")
ORDERFLOW_DIR = os.path.join(HERE, "data", "orderflow")


GAMES = {
    "20260707_WC_COLSUI": {
        "code": "SUICOL",
        "kickoff": "2026-07-07T20:00:00Z",
        "window": ("2026-07-07T19:45:00Z", "2026-07-07T23:30:00Z"),
        "teams": {
            "COL": "KXWCADVANCE-26JUL07SUICOL-COL",
            "SUI": "KXWCADVANCE-26JUL07SUICOL-SUI",
        },
        "advanced": "SUI",
    },
    "20260711_WC_NORvENG": {
        "code": "NORENG",
        "kickoff": "2026-07-11T21:00:00Z",
        "window": ("2026-07-11T21:20:00Z", "2026-07-11T23:55:00Z"),
        "teams": {
            "NOR": "KXWCADVANCE-26JUL11NORENG-NOR",
            "ENG": "KXWCADVANCE-26JUL11NORENG-ENG",
        },
        "advanced": "ENG",
    },
    "20260712_WC_ARGvSUI": {
        "code": "ARGSUI",
        "kickoff": "2026-07-12T01:00:00Z",
        "window": ("2026-07-12T01:45:00Z", "2026-07-12T04:00:00Z"),
        "teams": {
            "ARG": "KXWCADVANCE-26JUL11ARGSUI-ARG",
            "SUI": "KXWCADVANCE-26JUL11ARGSUI-SUI",
        },
        "advanced": "ARG",
    },
    "20260715_WC_ARGENG": {
        "code": "ENGARG",
        "kickoff": "2026-07-15T19:06:00Z",
        "window": ("2026-07-15T18:00:00Z", "2026-07-15T21:15:00Z"),
        "teams": {
            "ARG": "KXWCADVANCE-26JUL15ENGARG-ARG",
            "ENG": "KXWCADVANCE-26JUL15ENGARG-ENG",
        },
        "advanced": "ARG",
    },
}


# Curated source-subject -> canonical team IDs.  Unresolved subjects are
# excluded instead of being guessed from quote text.
SUBJECT_ALIASES = {
    "20260707_WC_COLSUI": {
        "COL": (
            "colombia", "columbia", "luis diaz", "lewis diaz", "campaz",
            "sanchez", "davinson sanchez", "quintero", "juan fernando quintero",
            "john lucumi", "john lakumi", "lecoumi", "daniel munoz",
            "james rodriguez", "hammers rodriguez", "hernandez", "suarez",
            "colombia left back", "colombia player (crosser)", "columbia bench",
        ),
        "SUI": (
            "switzerland", "manuel akanji", "granit xhaka", "granite shaka",
            "granite shaqah", "muheim", "lou haim", "fabian rida", "rida",
            "nikhil elvetti", "empolo", "zeki amdouni", "zeki amdooni",
            "dennis zacharier", "dennis sacheria", "down and doy",
            "switzerland players (hammers and contel)",
        ),
    },
    "20260711_WC_NORvENG": {
        "NOR": (
            "norway", "erling haaland", "martin odegaard", "martin otigar",
            "stylus oebach (norway)", "sonderberg", "norway right back",
            "norway player (the guy who made mistake)", "norway goalkeeper",
            "ostegar", "eerson", "nielon", "nilo", "hansa", "paulin",
            "sheldon roeth", "stella sobock",
        ),
        "ENG": (
            "england", "jude bellingham", "bellingham", "jute bellingham",
            "jute bellingham", "saka", "stones", "harry kane", "jet spence",
            "jet spends", "jet", "reese james", "reese james (england)",
            "marc guéhi", "jordan pickford", "thomas tuchel",
            "thomas tukal (england)", "england fans",
        ),
    },
    "20260712_WC_ARGvSUI": {
        "ARG": (
            "argentina", "messi", "paredes", "nikko gonzalez",
            "nicklaus ottoman", "kentle fernandez", "san romar team",
        ),
        "SUI": (
            "switzerland", "switzerland women's team", "switzerland players",
            "muheim", "angola (player)",
        ),
    },
    "20260715_WC_ARGENG": {
        "ARG": (
            "argentina", "messi", "simione", "juliano simeone",
        ),
        "ENG": (
            "england", "jude bellingham", "john stones", "harry kane",
            "telly anderson", "jett spence", "cen spence", "jed spence",
            "james", "rogers", "nico o'reilly", "thomas tuchel",
            "thomas tukal",
        ),
    },
}


CLASS_ORDER = {
    "pre-game lineup/roster": 0,
    "injury/fitness": 1,
    "tactical shift": 2,
    "caster thesis": 3,
    "momentum/emotion": 4,
}

LINEUP_WORDS = re.compile(
    r"\b(lineup|start|starting|bring(?:ing)? on|comes? in|in for|formation|"
    r"midfielder|winger|wide|fresh legs|speed|right back|left back|changes?)\b",
    re.I,
)
THESIS_WORDS = re.compile(
    r"\b(always|history|experience|record|built for|made for|mentality|"
    r"world class|one of the best|special|find a way|shown|tournament|"
    r"favou?rs?|big moments?|resilien|never count|can win|will win)\b",
    re.I,
)
TOKEN_RE = re.compile(r"[a-z0-9]+")


CANDIDATES = (
    {
        "label": "SUI cohesion/spine while price stayed flat",
        "ticker": "KXWCADVANCE-26JUL07SUICOL-SUI",
        "signal_ts": "2026-07-07T20:30:29Z",
        "correction_ts": "2026-07-07T20:35:29Z",
    },
    {
        "label": "SUI-COL regulation draw/base-rate thesis",
        "ticker": "KXWCGAME-26JUL07SUICOL-TIE",
        "signal_ts": "2026-07-07T20:06:27Z",
        "correction_ts": "2026-07-07T21:44:04Z",
    },
    {
        "label": "ENG resilience after conceding",
        "ticker": "KXWCADVANCE-26JUL11NORENG-ENG",
        "signal_ts": "2026-07-11T21:41:55Z",
        "correction_ts": "2026-07-11T21:48:55Z",
    },
    {
        "label": "ARG prior resilience after SUI equalizer",
        "ticker": "KXWCADVANCE-26JUL11ARGSUI-ARG",
        "signal_ts": "2026-07-12T02:31:10Z",
        "correction_ts": "2026-07-12T02:33:13Z",
    },
    {
        "label": "ARG all-out attack vs ENG shell (advance)",
        "ticker": "KXWCADVANCE-26JUL15ENGARG-ARG",
        "signal_ts": "2026-07-15T20:42:38Z",
        "correction_ts": "2026-07-15T20:47:05Z",
    },
    {
        "label": "ARG all-out attack vs ENG shell (regulation win)",
        "ticker": "KXWCGAME-26JUL15ENGARG-ARG",
        "signal_ts": "2026-07-15T20:42:38Z",
        "correction_ts": "2026-07-15T20:47:05Z",
    },
)


def parse_ts(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()


def iso_minute(epoch):
    return datetime.utcfromtimestamp(epoch).strftime("%Y-%m-%dT%H:%M:%SZ")


def canonical_team(tag, subject):
    normalized = (subject or "").strip().lower()
    for team, aliases in SUBJECT_ALIASES[tag].items():
        if normalized in aliases:
            return team
    return None


def signal_class(signal, kickoff_epoch):
    quote = signal.get("quote") or ""
    signal_type = signal.get("type") or ""
    signal_epoch = parse_ts(signal["ts"])
    if signal_epoch < kickoff_epoch:
        if signal_type in ("tactical", "fatigue", "injury") or LINEUP_WORDS.search(quote):
            return "pre-game lineup/roster"
        return "caster thesis"
    if signal_type in ("injury", "fatigue"):
        return "injury/fitness"
    if signal_type == "tactical":
        return "tactical shift"
    if signal_type == "lockin" or THESIS_WORDS.search(quote):
        return "caster thesis"
    return "momentum/emotion"


def normalized_quote(value):
    return " ".join(TOKEN_RE.findall((value or "").lower()))


def quote_similarity(left, right):
    if not left or not right:
        return 0.0
    left_tokens = set(left.split())
    right_tokens = set(right.split())
    union = left_tokens | right_tokens
    jaccard = len(left_tokens & right_tokens) / len(union) if union else 0.0
    sequence = SequenceMatcher(None, left, right).ratio()
    containment = min(len(left_tokens), len(right_tokens))
    if containment:
        containment = len(left_tokens & right_tokens) / containment
    return max(jaccard, sequence, containment)


def load_signal_events():
    raw = []
    for tag, game in GAMES.items():
        path = os.path.join(BROADCAST_DIR, tag + "_signals.jsonl")
        kickoff_epoch = parse_ts(game["kickoff"])
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                signal = json.loads(line)
                team = canonical_team(tag, signal.get("subject"))
                direction = signal.get("direction")
                if team is None or direction not in ("bullish", "bearish"):
                    continue
                raw.append({
                    "tag": tag,
                    "team": team,
                    "ts": signal["ts"],
                    "epoch": parse_ts(signal["ts"]),
                    "direction": direction,
                    "class": signal_class(signal, kickoff_epoch),
                    "strength": signal.get("strength") or 0,
                    "subject": signal.get("subject") or "",
                    "quote": signal.get("quote") or "",
                    "normalized_quote": normalized_quote(signal.get("quote")),
                })
    raw.sort(key=lambda row: (row["tag"], row["epoch"], row["team"]))

    # The extractor processes overlapping audio windows.  Collapse near-identical
    # repeats first, retaining the most informative class and strongest version.
    deduped = []
    for row in raw:
        duplicate_index = None
        for index in range(len(deduped) - 1, -1, -1):
            prior = deduped[index]
            if prior["tag"] != row["tag"]:
                break
            if row["epoch"] - prior["epoch"] > 180:
                break
            if prior["team"] != row["team"] or prior["direction"] != row["direction"]:
                continue
            if quote_similarity(prior["normalized_quote"], row["normalized_quote"]) >= 0.72:
                duplicate_index = index
                break
        if duplicate_index is None:
            deduped.append(row)
            continue
        prior = deduped[duplicate_index]
        if CLASS_ORDER[row["class"]] < CLASS_ORDER[prior["class"]]:
            prior["class"] = row["class"]
        if row["strength"] > prior["strength"]:
            prior["strength"] = row["strength"]
            prior["subject"] = row["subject"]
            prior["quote"] = row["quote"]
            prior["normalized_quote"] = row["normalized_quote"]

    # Adjacent extractor calls about the same team/direction/class are one booth
    # episode, not independent samples.  Ninety seconds covers the source's
    # nominal one-minute cadence plus observed processing jitter.
    episodes = []
    for row in deduped:
        if episodes:
            prior = episodes[-1]
            same_episode = (
                prior["tag"] == row["tag"]
                and prior["team"] == row["team"]
                and prior["direction"] == row["direction"]
                and prior["class"] == row["class"]
                and row["epoch"] - prior["last_epoch"] <= 90
            )
            if same_episode:
                prior["last_epoch"] = row["epoch"]
                prior["rows"] += 1
                if row["strength"] > prior["strength"]:
                    prior["strength"] = row["strength"]
                    prior["subject"] = row["subject"]
                    prior["quote"] = row["quote"]
                continue
        episode = dict(row)
        episode["last_epoch"] = row["epoch"]
        episode["rows"] = 1
        episodes.append(episode)
    return raw, deduped, episodes


def all_required_tickers(include_candidates=False):
    tickers = set()
    for game in GAMES.values():
        tickers.update(game["teams"].values())
    if include_candidates:
        tickers.update(candidate["ticker"] for candidate in CANDIDATES)
    return tickers


def tape_windows(tickers):
    windows = {}
    for game in GAMES.values():
        start, end = (parse_ts(value) for value in game["window"])
        for ticker in tickers:
            if game["code"] in ticker:
                windows[ticker] = (start, end)
    return windows


def load_tapes(tickers):
    by_ticker = {ticker: [] for ticker in tickers}
    windows = tape_windows(tickers)
    ticker_markers = tuple('"ticker": "' + ticker + '"' for ticker in tickers)
    for path in glob.glob(os.path.join(ORDERFLOW_DIR, "KXWC*.jsonl")):
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                if not any(marker in line for marker in ticker_markers):
                    continue
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    continue
                ticker = row.get("ticker")
                if ticker not in by_ticker:
                    continue
                row_epoch = parse_ts(row["ts"])
                start_epoch, end_epoch = windows[ticker]
                if row_epoch < start_epoch or row_epoch > end_epoch:
                    continue
                by_ticker[ticker].append((
                    row_epoch, row.get("best_yes_bid"),
                    row.get("best_yes_ask"), row.get("last_price"),
                    row.get("result"), row.get("status"),
                ))
    for ticker in by_ticker:
        by_ticker[ticker].sort(key=lambda row: row[0])
    return by_ticker


def quoted_snapshot(series, target_epoch, max_delay=45):
    epochs = [row[0] for row in series]
    index = bisect.bisect_left(epochs, target_epoch)
    while index < len(series) and series[index][0] <= target_epoch + max_delay:
        row = series[index]
        if row[1] is not None and row[2] is not None:
            return row
        index += 1
    return None


def first_directional_move(series, start_epoch, start_mid, sign, cents=3, horizon=600):
    epochs = [row[0] for row in series]
    index = bisect.bisect_right(epochs, start_epoch)
    threshold = cents / 100.0
    while index < len(series) and series[index][0] <= start_epoch + horizon:
        row = series[index]
        index += 1
        if row[1] is None or row[2] is None:
            continue
        mid = (row[1] + row[2]) / 2
        directional = sign * (mid - start_mid)
        if directional >= threshold:
            return row[0] - start_epoch, True
        if directional <= -threshold:
            return row[0] - start_epoch, False
    return None, False


def join_events(events, tapes):
    joined = []
    for event in events:
        game = GAMES[event["tag"]]
        ticker = game["teams"][event["team"]]
        series = tapes[ticker]
        p0_row = quoted_snapshot(series, event["epoch"])
        p2_row = quoted_snapshot(series, event["epoch"] + 120)
        p5_row = quoted_snapshot(series, event["epoch"] + 300)
        if p0_row is None:
            continue
        p0 = (p0_row[1] + p0_row[2]) / 2
        sign = 1 if event["direction"] == "bullish" else -1
        joined_row = dict(event)
        joined_row.update({"ticker": ticker, "p0": p0, "p2_move": None, "p5_move": None})
        if p2_row is not None:
            p2 = (p2_row[1] + p2_row[2]) / 2
            joined_row["p2_move"] = sign * (p2 - p0)
        if p5_row is not None:
            p5 = (p5_row[1] + p5_row[2]) / 2
            joined_row["p5_move"] = sign * (p5 - p0)
        lead_seconds, led = first_directional_move(series, p0_row[0], p0, sign)
        joined_row["lead_seconds"] = lead_seconds
        joined_row["led_3c"] = led
        team_advanced = event["team"] == game["advanced"]
        joined_row["settlement_aligned"] = (
            team_advanced if event["direction"] == "bullish" else not team_advanced
        )
        joined.append(joined_row)
    return joined


def pct(numerator, denominator):
    return 100.0 * numerator / denominator if denominator else 0.0


def print_metrics(raw, deduped, episodes, quality_episodes, joined):
    print(
        "population raw=%d near_quote_deduped=%d booth_episodes=%d "
        "strength2plus=%d joined=%d"
        % (len(raw), len(deduped), len(episodes), len(quality_episodes), len(joined))
    )
    print("class\tn\t+2m>0\t+5m>0\t+5m>=2c\t3c_first_hit\tmedian_lead\tsettle_align")
    grouped = defaultdict(list)
    for row in joined:
        grouped[row["class"]].append(row)
    for class_name in CLASS_ORDER:
        rows = grouped[class_name]
        n2 = [row for row in rows if row["p2_move"] is not None]
        n5 = [row for row in rows if row["p5_move"] is not None]
        lead_times = [row["lead_seconds"] for row in rows if row["led_3c"]]
        median_lead = statistics.median(lead_times) if lead_times else None
        print(
            "%s\t%d\t%.1f%%\t%.1f%%\t%.1f%%\t%.1f%%\t%s\t%.1f%%"
            % (
                class_name,
                len(rows),
                pct(sum(row["p2_move"] > 0 for row in n2), len(n2)),
                pct(sum(row["p5_move"] > 0 for row in n5), len(n5)),
                pct(sum(row["p5_move"] >= 0.02 for row in n5), len(n5)),
                pct(sum(row["led_3c"] for row in rows), len(rows)),
                ("%.0fs" % median_lead) if median_lead is not None else "--",
                pct(sum(row["settlement_aligned"] for row in rows), len(rows)),
            )
        )
    n5 = [row for row in joined if row["p5_move"] is not None]
    print(
        "ALL\t%d\t--\t%.1f%%\t%.1f%%\t%.1f%%\t--\t%.1f%%"
        % (
            len(joined),
            pct(sum(row["p5_move"] > 0 for row in n5), len(n5)),
            pct(sum(row["p5_move"] >= 0.02 for row in n5), len(n5)),
            pct(sum(row["led_3c"] for row in joined), len(joined)),
            pct(sum(row["settlement_aligned"] for row in joined), len(joined)),
        )
    )


def print_events(joined):
    for row in joined:
        print(json.dumps({
            "tag": row["tag"], "ts": row["ts"], "team": row["team"],
            "direction": row["direction"], "class": row["class"],
            "strength": row["strength"], "p0_c": round(100 * row["p0"], 1),
            "d2_c": None if row["p2_move"] is None else round(100 * row["p2_move"], 1),
            "d5_c": None if row["p5_move"] is None else round(100 * row["p5_move"], 1),
            "lead_s": None if not row["led_3c"] else round(row["lead_seconds"], 1),
            "settlement_aligned": row["settlement_aligned"],
            "quote": row["quote"],
        }, ensure_ascii=False))


def settled_result(series):
    results = {row[4] for row in series if row[4] in ("yes", "no")}
    if len(results) != 1:
        return None
    return next(iter(results))


def print_candidates(tapes):
    print("candidate\tsignal\tentry_ask\tcorrection_bid\thold_R\tcorrection_R\tsettled")
    for candidate in CANDIDATES:
        series = tapes[candidate["ticker"]]
        entry = quoted_snapshot(
            series,
            parse_ts(candidate.get("entry_ts", candidate["signal_ts"])),
        )
        correction = quoted_snapshot(series, parse_ts(candidate["correction_ts"]))
        if entry is None or correction is None:
            continue
        entry_ask = entry[2]
        correction_bid = correction[1]
        result = settled_result(series)
        settle_value = 1.0 if result == "yes" else 0.0
        hold_r = (settle_value - entry_ask) / entry_ask
        correction_r = (correction_bid - entry_ask) / entry_ask
        print(
            "%s\t%s\t%.0fc\t%.0fc\t%+.2fR\t%+.2fR\t%s"
            % (
                candidate["label"], candidate["signal_ts"], 100 * entry_ask,
                100 * correction_bid, hold_r, correction_r, result,
            )
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", action="store_true", help="print every deduplicated joined episode")
    parser.add_argument("--candidates", action="store_true", help="print the manually audited game candidates")
    args = parser.parse_args()

    raw, deduped, episodes = load_signal_events()
    tickers = all_required_tickers(include_candidates=args.candidates)
    tapes = load_tapes(tickers)
    quality_episodes = [episode for episode in episodes if episode["strength"] >= 2]
    joined = join_events(quality_episodes, tapes)
    print_metrics(raw, deduped, episodes, quality_episodes, joined)
    if args.events:
        print_events(joined)
    if args.candidates:
        print_candidates(tapes)


if __name__ == "__main__":
    main()
