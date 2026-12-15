#!/usr/bin/env python3
"""Make a reproducible, marker-based content audit of unidentified source transcript rows."""
import argparse
import collections
import datetime as dt
import json
import pathlib
import random
import re

import commentary_quality
from commentary_ingest import COMMERCIAL_PATTERNS


ROOT = pathlib.Path(__file__).resolve().parent
DEFAULT_DATA = ROOT / "data" / "orderflow"
DEFAULT_OUTPUT = ROOT / "docs" / "TC2-SOURCE-QUALITY-AUDIT-2026-10-27.md"


def classify(text):
    if any(re.search(pattern, text, re.I) for pattern in COMMERCIAL_PATTERNS):
        return {"program_mode": "commercial", "mode_evidence": ["transcript_ad_language"],
                "mode_confidence": "medium"}
    return commentary_quality.classify_program(text)


def choose_sample(rows, count, rng, excluded_files=None):
    excluded_files = excluded_files or set()
    by_day = collections.defaultdict(list)
    for row in rows:
        if row["file"].name in excluded_files:
            continue
        day = str(row.get("ts") or row["file"].name)[:10]
        by_day[day].append(row)
    days = sorted(by_day)
    for values in by_day.values():
        rng.shuffle(values)
    chosen = []
    while len(chosen) < count and any(by_day.values()):
        for day in days:
            if by_day[day] and len(chosen) < count:
                chosen.append(by_day[day].pop())
    return sorted(chosen, key=lambda row: (str(row.get("ts") or ""),
                                           row["file"].name, row["line"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", type=pathlib.Path, default=DEFAULT_DATA)
    ap.add_argument("--source", default="TennisChannel2",
                    help="case-insensitive source substring; use empty string for all sources")
    ap.add_argument("--sample-per-category", type=int, default=4)
    ap.add_argument("--seed", type=int, default=20261027)
    ap.add_argument("--output", type=pathlib.Path, default=DEFAULT_OUTPUT)
    args = ap.parse_args()

    counts = collections.Counter()
    source_counts = collections.Counter()
    source_modes = collections.Counter()
    rows_by_mode = collections.defaultdict(list)
    malformed = 0
    seen_text = set()
    for path in sorted(args.data_dir.glob("UNIDENTIFIED_COMMENTARY_*.jsonl")):
        with path.open() as fh:
            for line_no, line in enumerate(fh, 1):
                try:
                    row = json.loads(line)
                except ValueError:
                    malformed += 1
                    continue
                if args.source.lower() not in str(row.get("source") or "").lower():
                    continue
                counts["rows"] += 1
                source_counts[str(row.get("source") or "unknown")] += 1
                text = str(row.get("text") or "").strip()
                mode = classify(text)
                counts["mode:" + mode["program_mode"]] += 1
                source_modes[(str(row.get("source") or "unknown"), mode["program_mode"])] += 1
                counts["day:" + str(row.get("ts") or "unknown")[:10]] += 1
                identity = text
                if text and identity not in seen_text:
                    seen_text.add(identity)
                    rows_by_mode[mode["program_mode"]].append({
                        **row, "file": path, "line": line_no,
                        "mode_evidence": mode["mode_evidence"],
                        "mode_confidence": mode.get("mode_confidence"),
                    })

    n = counts["rows"]
    modes = ("live_game", "studio", "replay", "interview", "promo", "commercial",
             "game_discussion", "unclassified")
    rng = random.Random(args.seed)
    report = [
        "# Unidentified source content audit — %s" % dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
        "",
        "This report measures literal transcript markers in unidentified rows from source `%s`. "
        "It does not claim that the heuristic categories are human-validated labels. "
        "Game identity and program type are separate: a `live_game` marker does not identify the "
        "specific match." % (args.source or "all sources"),
        "",
        "## Counts",
        "",
        "Rows scanned: **%d**; distinct transcript texts: **%d**; malformed JSON lines across scanned "
        "files: **%d**; source days: **%d**." % (n, len(seen_text), malformed,
                                                  len([key for key in counts if key.startswith("day:")])),
        "",
        "| Marker category | Rows | Share |",
        "|---|---:|---:|",
    ]
    for mode in modes:
        count = counts["mode:" + mode]
        report.append("| %s | %d | %s |" % (mode, count,
                                               ("%.1f%%" % (100 * count / n)) if n else "n/a"))
    report += ["", "Rows by source:", "", "| Source | Rows |", "|---|---:|"]
    for source, count in sorted(source_counts.items(), key=lambda item: (-item[1], item[0])):
        report.append("| %s | %d |" % (source.replace("|", "\\|"), count))
    report += ["", "Source by marker category:", "", "| Source | " + " | ".join(modes) + " |",
               "|---|" + "---:|" * len(modes)]
    for source in sorted(source_counts):
        values = [str(source_modes[(source, mode)]) for mode in modes]
        report.append("| %s | %s |" % (source.replace("|", "\\|"), " | ".join(values)))
    report += [
        "",
        "## Review sample",
        "",
        "The quotes below are a deterministic, day-stratified sample from the marker categories. "
        "They are review leads, not evidence that a category is correct. `file:line` points to the "
        "original JSONL record.",
    ]
    samples = {}
    used_files = set()
    # Rare categories get a chance at an example first; use at most one quote from each daily
    # source file so the evidence excerpt stays small and the days remain distinct.
    sample_order = ("studio", "replay", "interview", "promo", "commercial", "game_discussion",
                    "live_game", "unclassified")
    for mode in sample_order:
        sample = choose_sample(rows_by_mode[mode], args.sample_per_category, rng, used_files)
        samples[mode] = sample
        used_files.update(row["file"].name for row in sample)
    for mode in modes:
        sample = samples[mode]
        report += ["", "### %s (%d sampled)" % (mode, len(sample)), ""]
        if not sample:
            report.append("No sample rows.")
        for row in sample:
            quote = re.sub(r"\s+", " ", str(row.get("text") or "")).strip()
            quote = quote.replace("|", "\\|")
            words = quote.split()
            quote = " ".join(words[:22]) + (" …" if len(words) > 22 else "")
            report.append("- `%s:%d` — `%s` — %s" % (
                row["file"].name, row["line"], row.get("ts") or "no timestamp", quote))
    report += [
        "",
        "## Limits",
        "",
        "- Rule matches can miss studio or replay language that uses different wording.",
        "- Sport action phrases can also appear in studio summaries or replay narration.",
        "- `unclassified` means no configured marker matched; it does not mean unrelated programming.",
        "- Manual review is still required before treating these counts as source-content accuracy.",
        "",
    ]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(report))
    print("wrote %s" % args.output)
    for mode in modes:
        print("%s=%d" % (mode, counts["mode:" + mode]))
    print("rows=%d distinct_texts=%d" % (n, len(seen_text)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
