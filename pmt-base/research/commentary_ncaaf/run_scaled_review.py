#!/usr/bin/env python3
"""Build an outcome-blinded NCAAF commentary candidate pool and review queue.

Reads only historical local commentary and the existing play archive crosswalks.
The keyword rules are high-recall retrieval aids, not semantic extraction or labels.
No game scores, future plays, or outcomes are used to select the review rows.
"""
from __future__ import annotations

import collections
import hashlib
import json
import pathlib
import re
from typing import Any

import run_experiment as cfbd
import run_kalshi_extension as kalshi

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORDERFLOW = ROOT / "data" / "orderflow"
OUT = HERE
SAMPLE_PER_GAME = 4
MAX_TRIGGER_POSITIVES_PER_GAME = 3
SEED = "ncaaf-commentary-review-20261027-v1"

PATTERNS = {
    "tactical_adjustment": re.compile(
        r"\b(adjust\w*|changed? (?:the )?(?:plan|approach|scheme|coverage|protection)|"
        r"switch(?:ed)? to|counter(?:ed|ing)?|game plan|scheme|exploit\w*|take away|"
        r"make an adjustment|need to (?:change|adjust|do)|have to (?:change|adjust))\b", re.I),
    "pressure_protection_coverage": re.compile(
        r"\b(pressure|blitz\w*|pass rush|rush(?:ing|er)?|protection|pocket|coverage|"
        r"cover(?:age|ed|ing)?|man to man|zone|free runner|four[- ]man rush|"
        r"win without blitz|getting home)\b", re.I),
    "injury_availability_condition": re.compile(
        r"\b(injur\w*|hurt|questionable|doubtful|unavailable|limited|out for|"
        r"miss(?:ed|ing) (?:the |his |her )?(?:game|season|practice)|banged up|"
        r"limp\w*|favoring|fatigu\w*|tired|winded|cramp\w*|hamstring|ankle|"
        r"knee|shoulder|concussion|return(?:ed|ing)? from)\b", re.I),
    "matchup_weakness": re.compile(
        r"\b(matchup|mismatch|weakness|vulnerab\w*|struggl\w*|having trouble|"
        r"problem with|problem for|can't handle|cannot handle|can't stop|cannot stop|"
        r"every time|all game|exploit\w*|tendency|neutraliz\w*|advantage)\b", re.I),
    "performance_pattern": re.compile(
        r"\b(continues? to|keep(?:s|ing)? (?:doing|struggling|getting)|again and again|"
        r"so far|all night|all afternoon|all game|consisten\w*|ineffect\w*|"
        r"can't get going|cannot get going|has not been able|haven't been able|"
        r"not been able|struggling to|finding (?:his|her|their) stride)\b", re.I),
    "mechanism_or_causality": re.compile(
        r"\b(because|due to|allows? them? to|forces? them? to|opens? up|"
        r"leads? to|results? in|that means|which means|as a result|"
        r"when .{0,100} (?:then|so|because)|the reason)\b", re.I),
}

REVIEW_FIELDS = [
    "review_status", "game_content", "claim_count", "observation_type",
    "subject_as_supported", "subject_confidence", "claim_as_supported",
    "epistemic_status", "time_scope", "causal_mechanism",
    "current_play_vs_pattern", "feature_eligible", "exact_evidence_span",
    "asr_ambiguity", "episode_id", "reviewer", "review_notes",
]


def stable_order(row: dict[str, Any]) -> str:
    return hashlib.sha256(f"{SEED}|{row['sample_id']}".encode()).hexdigest()


def matched_labels() -> set[str]:
    labels: set[str] = set(cfbd.GAMES)
    all_labels = set()
    for path in cfbd.archive_files("COMMENTARY"):
        for row in cfbd.load_jsonl(path):
            label = str(row.get("game") or "")
            if row.get("sport") == "ncaaf" and " @ " in label and "unidentified" not in label.lower():
                all_labels.add(label)
    tickers = set()
    for path in cfbd.archive_files("KALSHI_PLAYS"):
        for line in path.open(encoding="utf-8"):
            if not line.strip():
                continue
            obj = json.loads(line)
            if obj.get("sport") == "ncaaf" and obj.get("type") == "play":
                tickers.add(str(obj.get("market_event_ticker") or ""))
    labels.update(label for ticker in tickers if (label := kalshi.ticker_label(ticker, all_labels)))
    return labels


def previous_sample_ids() -> set[str]:
    ids = set()
    for date, lines in cfbd.SAMPLE_IDS.items():
        ids.update(f"{date}:{line}" for line in lines)
    for date, lines in kalshi.SAMPLE_IDS.items():
        ids.update(f"{date}:{line}" for line in lines)
    return ids


def choose_game_sample(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    candidates = [row for row in rows if row["candidate_categories"]]
    negatives = [row for row in rows if not row["candidate_categories"]]
    candidates.sort(key=stable_order)
    negatives.sort(key=stable_order)

    # Greedily maximize new trigger-category coverage, with deterministic tie-breaking.
    picked: list[dict[str, Any]] = []
    covered: set[str] = set()
    while candidates and len(picked) < MAX_TRIGGER_POSITIVES_PER_GAME:
        candidates.sort(key=lambda row: (
            -len(set(row["candidate_categories"]) - covered), stable_order(row)))
        row = candidates.pop(0)
        picked.append(row)
        covered.update(row["candidate_categories"])

    while negatives and len(picked) < SAMPLE_PER_GAME:
        picked.append(negatives.pop(0))
    remainder = sorted(candidates + negatives, key=stable_order)
    while remainder and len(picked) < SAMPLE_PER_GAME:
        picked.append(remainder.pop(0))
    return sorted(picked, key=lambda row: row["sample_id"])


def main() -> int:
    labels = matched_labels()
    prior = previous_sample_ids()
    by_game: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    all_candidates: list[dict[str, Any]] = []
    matched_rows = 0

    for path in cfbd.archive_files("COMMENTARY"):
        for row in cfbd.load_jsonl(path):
            label = str(row.get("game") or "")
            if row.get("sport") != "ncaaf" or label not in labels:
                continue
            matched_rows += 1
            text = str(row.get("text") or "")
            categories = [name for name, pattern in PATTERNS.items() if pattern.search(text)]
            date = pathlib.Path(row["_file"]).stem.rsplit("_", 1)[-1]
            record = {
                "sample_id": f"{date}:{row['_line']}",
                "source_file": row["_file"], "source_line": row["_line"],
                "source_timestamp": row.get("ts", ""), "sport": "ncaaf",
                "game_label": label, "source": row.get("source", ""),
                "candidate_categories": categories,
                "causal_language_trigger": bool(PATTERNS["mechanism_or_causality"].search(text)),
                "text": text,
            }
            all_candidates.append(record)
            if record["sample_id"] not in prior:
                by_game[label].append(record)

    if len(by_game) != len(labels):
        missing = sorted(labels - set(by_game))
        raise RuntimeError(f"Expected every one of {len(labels)} matched games in review pool; missing {missing}")

    review_rows: list[dict[str, Any]] = []
    game_summaries: list[dict[str, Any]] = []
    for label in sorted(labels):
        game_rows = by_game[label]
        sample = choose_game_sample(game_rows)
        candidate_counts: collections.Counter[str] = collections.Counter()
        for row in game_rows:
            candidate_counts.update(row["candidate_categories"])
        for row in sample:
            review_rows.append({
                "sample_id": row["sample_id"], "source_file": row["source_file"],
                "source_line": row["source_line"], "source_timestamp": row["source_timestamp"],
                "sport": row["sport"], "game_label": row["game_label"],
                "source": row["source"], "transcript_text_exact": row["text"],
                **{field: "" for field in REVIEW_FIELDS},
            })
        game_summaries.append({
            "game_label": label, "matched_commentary_rows": sum(r["game_label"] == label for r in all_candidates),
            "rows_available_for_new_review": len(game_rows),
            "rows_with_any_candidate_trigger": sum(bool(r["candidate_categories"]) for r in game_rows),
            "rows_without_candidate_trigger": sum(not r["candidate_categories"] for r in game_rows),
            "candidate_trigger_counts_overlapping": json.dumps(dict(candidate_counts), sort_keys=True),
            "review_queue_rows": len(sample),
            "review_queue_trigger_positive": sum(bool(r["candidate_categories"]) for r in sample),
            "review_queue_trigger_negative": sum(not r["candidate_categories"] for r in sample),
            "sample_is_census_of_remaining_game_rows": len(game_rows) <= SAMPLE_PER_GAME,
        })

    # Exact source rows are retained for reproducibility; the reviewer-facing queue omits
    # all trigger flags and all play/outcome fields to keep judgments outcome-blind.
    candidate_rows = [{
        "sample_id": row["sample_id"], "source_file": row["source_file"],
        "source_line": row["source_line"], "source_timestamp": row["source_timestamp"],
        "sport": row["sport"], "game_label": row["game_label"], "source": row["source"],
        "candidate_categories": ";".join(row["candidate_categories"]),
        "causal_language_trigger": row["causal_language_trigger"],
        "has_candidate_trigger": bool(row["candidate_categories"]),
        "transcript_text_exact": row["text"],
    } for row in all_candidates]

    cfbd.write_csv(OUT / "ncaaf_candidate_discovery.csv", candidate_rows)
    cfbd.write_csv(OUT / "ncaaf_review_queue_blinded.csv", review_rows)
    cfbd.write_csv(OUT / "ncaaf_review_coverage_by_game.csv", game_summaries)

    # Keep CFBD's source drive IDs in a separate target table. These are not mixed
    # with Kalshi's reconstructed contiguous-possession segments.
    _, cfbd_drives = cfbd.load_drives()
    cfbd_drive_rows: list[dict[str, Any]] = []
    for game_label, (game_id, expected_home, expected_away) in cfbd.GAMES.items():
        for drive in cfbd_drives.get(game_id, []):
            state = cfbd.drive_state(drive)[1]
            first = drive["first_scrimmage"]
            cfbd_drive_rows.append({
                "archive_type": "cfbd_official_drive_id",
                "game_label": game_label, "game_id": game_id,
                "expected_home": expected_home, "expected_away": expected_away,
                "drive_id": drive["driveId"], "drive_number": drive["driveNumber"],
                "drive_start_timestamp": drive["start_ts"].isoformat() if drive["start_ts"] else "",
                "drive_end_timestamp": drive["end_ts"].isoformat() if drive["end_ts"] else "",
                "offense": state["offense"], "defense": state["defense"],
                "period": state["period"], "score_margin_for_offense": state["score_diff_for_offense"],
                "score_margin_bucket": state["score_band"], "field_position_bucket": state["field_band"],
                "down": state["down"], "distance": state["distance"],
                "yards_to_goal": state["yards_to_goal"],
                "drive_outcome_scored": drive["scoring"] if drive["scoring_complete"] else "",
                "outcome_complete": drive["scoring_complete"], "play_count": drive["play_count"],
                "first_play_id": first.get("id", ""), "first_play_text": first.get("playText", ""),
                "last_play_type": drive["last_play_type"],
            })
    cfbd.write_csv(OUT / "cfbd_official_drives.csv", cfbd_drive_rows)

    category_counts: collections.Counter[str] = collections.Counter()
    for row in all_candidates:
        category_counts.update(row["candidate_categories"])
    manifest = {
        "seed": SEED,
        "source": "Local October 2026 archives through 2026-10-27; exact 10-game CFBD plus 27-game Kalshi crosswalk.",
        "matched_games": len(labels), "matched_commentary_rows": matched_rows,
        "prior_review_rows_excluded_from_new_queue": len(prior),
        "candidate_rows_with_any_trigger": sum(bool(row["candidate_categories"]) for row in all_candidates),
        "candidate_rows_without_trigger": sum(not row["candidate_categories"] for row in all_candidates),
        "overlapping_trigger_counts": dict(category_counts),
        "review_queue_rows": len(review_rows), "review_queue_game_count": len({r["game_label"] for r in review_rows}),
        "cfbd_official_drive_rows_separate": len(cfbd_drive_rows),
        "cfbd_official_drive_game_count": len({r["game_label"] for r in cfbd_drive_rows}),
        "selection": f"Up to {MAX_TRIGGER_POSITIVES_PER_GAME} trigger-positive rows with greedy category diversity and at least one trigger-negative row per game where available; {SAMPLE_PER_GAME} rows/game maximum.",
        "blinding": "Reviewer CSV contains transcript metadata/text and blank annotation fields only. It excludes keyword flags, play state, scores, and outcomes. Do not join the reviewer CSV to ncaaf_candidate_discovery.csv until annotations are frozen.",
        "limitations": [
            "Regex candidate discovery is not semantic extraction and is not a claim label.",
            "No independent second reviewer is available in this execution; the CSV is a blinded review queue, not an independently reviewed gold set.",
            "Rows with no trigger can still contain meaningful claims; they are retained as negative retrieval controls.",
            "Existing 76 annotated source rows were excluded by sample ID from the new queue.",
        ],
        "commentary_input_sha256": {
            str(path.relative_to(ROOT)): cfbd.sha256(path)
            for path in cfbd.archive_files("COMMENTARY")
        },
        "regex_patterns": {name: pattern.pattern for name, pattern in PATTERNS.items()},
    }
    (OUT / "ncaaf_scaled_review_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
