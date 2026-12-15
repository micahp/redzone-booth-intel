#!/usr/bin/env python3
"""Reproduce the bounded October 2026 NCAAF commentary drive study.

Reads only local historical archives. It does not fetch data or change production paths.
The four-game review sample is selected by fixed source line IDs; the annotations are
single-reviewer judgments stored below so the generated CSV is reproducible.
"""
from __future__ import annotations

import collections
import csv
import datetime as dt
import hashlib
import json
import math
import pathlib
import re
import sys
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[2]
ORDERFLOW = ROOT / "data" / "orderflow"
OUT = pathlib.Path(__file__).resolve().parent
COMMENTARY_FILES = [
    ORDERFLOW / "COMMENTARY_20261003.jsonl",
    ORDERFLOW / "COMMENTARY_20261004.jsonl",
]
CFBD_FILE = ORDERFLOW / "ncaaf_plays" / "plays_2026_regular_w05.jsonl"
DELAY_SECONDS = (0, 30, 60, 120, 300)
MAX_ANCHOR_AGE_SECONDS = 180
STUDY_CUTOFF_DATE = "20261027"


def archive_files(prefix: str) -> list[pathlib.Path]:
    """Return only files available at the October 27 study cutoff."""
    return sorted(path for path in ORDERFLOW.glob(f"{prefix}_202610*.jsonl")
                  if path.stem.removeprefix(prefix + "_") <= STUDY_CUTOFF_DATE)

# This is an explicit, audited label-to-CFBD crosswalk. Names in the transcript labels
# are abbreviated; the home/away validation below checks the resulting CFBD fixture.
GAMES = {
    "OSU @ IOWA": (401858473, "Iowa", "Ohio State"),
    "MD @ NEB": (401858475, "Nebraska", "Maryland"),
    "MRSH @ JMU": (401869962, "James Madison", "Marshall"),
    "TEM @ USF": (401862792, "South Florida", "Temple"),
    "FLA @ MIZ": (401856708, "Missouri", "Florida"),
    "CAL @ UNLV": (401858247, "UNLV", "California"),
    "WYO @ NDSU": (401864515, "North Dakota State", "Wyoming"),
    "BGSU @ M-OH": (401866477, "Miami (OH)", "Bowling Green"),
    "ODU @ GAST": (401869956, "Georgia State", "Old Dominion"),
    "GASO @ CCU": (401869942, "Coastal Carolina", "Georgia Southern"),
}

# Two keyword-retrieved rows per stratum (four strata x four high-volume games),
# plus two fixed-seed keyword-negative rows per game. The IDs are frozen so a later
# regex or Python-version change cannot silently change the reviewed sample.
SAMPLE_IDS = {
    "20261003": [19, 52, 57, 77, 176, 210, 304, 428, 759, 902,
                 99, 134, 146, 541, 653, 693, 758, 886, 1065, 1205,
                 217, 315, 343, 366, 393, 406, 492, 576, 640, 844,
                 1135, 1221, 1228],
    "20261004": [11, 75, 112, 139, 163, 440, 484],
}

CAT_PATTERNS = {
    "adjustment": re.compile(
        r"\b(adjust\w*|change the|switch to|need to|have to|got to|has to|must|"
        r"game plan|scheme|counter)\b", re.I),
    "pressure_coverage": re.compile(
        r"\b(pressure|blitz|pass rush|rusher|coverage|covered|covering|protection|"
        r"pocket|sack)\b", re.I),
    "condition": re.compile(
        r"\b(injur\w*|hurt|limp\w*|fatigu\w*|tired|hamstring|ankle|knee|"
        r"shoulder|concussion|cramp|limited|unavailable|banged up)\b", re.I),
    "matchup_pattern": re.compile(
        r"\b(matchup|mismatch|weakness|exploit\w*|tendency|struggl\w*|"
        r"having trouble|problem with|problem for|every time|all game|so far)\b", re.I),
}


def review(status: str, category: str, epistemic: str, temporal: str,
           causal: str, feature: str, subject: str, claim: str, note: str,
           episode: str = "") -> dict[str, str]:
    return {
        "review_status": status,
        "claim_category": category,
        "epistemic_status": epistemic,
        "time_scope": temporal,
        "causal_mechanism": causal,
        "feature_eligible": feature,
        "subject_as_supported": subject,
        "reviewed_claim": claim,
        "review_note": note,
        "episode_id": episode,
    }


# One-pass manual annotations. Names are intentionally left uncertain where the ASR
# rendition is not enough to normalize them. `feature_eligible` is deliberately stricter
# than “interesting”: it requires a usable game-level observation, not just a quote.
REVIEWS: dict[tuple[str, int], dict[str, str]] = {
    ("20261003", 19): review("observation", "performance", "mixed", "pattern", "no", "no",
        "Ohio State quarterback; transcript name uncertain",
        "Commentators say the quarterback is showing more mobility than in earlier games.",
        "The row is a keyword-negative control; it demonstrates a meaningful observation missed by the trigger words.",
        "osu_qb_mobility"),
    ("20261003", 52): review("not_game_content", "none", "none", "off_game", "no", "no", "none", "",
        "Commercials and sponsor copy."),
    ("20261003", 57): review("context_only", "game_state", "reported_fact", "historical_context", "no", "no",
        "Ohio State and Iowa", "Halftime score and scoring recap.",
        "Useful context, but it restates structured score/results."),
    ("20261003", 77): review("not_game_content", "none", "none", "off_game", "no", "no", "none", "",
        "Energy sponsor advertisement."),
    ("20261003", 176): review("event_only", "play_event", "reported_fact", "current_play", "yes", "no",
        "Ohio State offense / Iowa defense", "Pressure contributed to an incompletion on the current play.",
        "A play-by-play description of the event; structured play data already records the pressure and incompletion."),
    ("20261003", 210): review("observation", "injury_availability", "reported_fact", "historical_context", "unclear", "no",
        "Iowa running back LJ Phillips (name from transcript)",
        "The commentator says Phillips had dealt with injuries during the season.",
        "Historical injury context; no current limitation or diagnosis is stated.", "iowa_phillips_health"),
    ("20261003", 304): review("not_game_content", "none", "none", "off_game", "no", "no", "none", "",
        "Automotive/sponsor advertisement."),
    ("20261003", 428): review("event_only", "play_event", "reported_fact", "current_play", "no", "no",
        "Ohio State", "A kickoff went out of bounds and Ohio State received field position.",
        "Current event, directly represented in play-by-play."),
    ("20261003", 759): review("observation", "performance", "analyst_opinion", "pattern", "no", "yes",
        "Iowa offense", "The broadcast says Iowa had struggled to get its offense going.",
        "A broad performance assessment; it may be redundant with prior drives and score state.",
        "iowa_offensive_struggle"),
    ("20261003", 902): review("postgame", "game_state", "reported_fact", "postgame", "no", "no",
        "Ohio State and Iowa", "The game is ending and Ohio State is running out the clock.",
        "No subsequent eligible drive remains; exclude from prediction alignment."),

    ("20261003", 99): review("context_only", "player_evaluation", "mixed", "current_play", "no", "no",
        "Maryland player Dara (surname uncertain)", "The commentator calls the player the offense’s fastest player and an impact acquisition.",
        "Player evaluation mixed with a touchdown recap; identity is not normalized."),
    ("20261003", 134): review("context_only", "rules", "analyst_opinion", "current_play", "no", "no",
        "Nebraska receiver (name unclear)", "A rules analyst discusses whether a blind-side block meets the targeting rule.",
        "Rules interpretation, not an injury or forward-looking physical assessment."),
    ("20261003", 146): review("observation", "tactics", "analyst_opinion", "forward_looking", "yes", "yes",
        "Maryland quarterback (ASR name uncertain)",
        "The analyst says the quarterback’s running ability makes the defense need to be careful and suggests a possible run.",
        "Tactical opinion and forecast; the name is not normalized.", "maryland_qb_mobility"),
    ("20261003", 541): review("observation", "tactical_adjustment", "analyst_opinion", "pattern", "yes", "yes",
        "Defense facing Maryland quarterback Malik Washington; team is role-inferred",
        "The analyst says the defense is playing more coverage to bait Washington into throws.",
        "Clear scheme interpretation; exact defensive team is not named in the excerpt.",
        "maryland_coverage_bait"),
    ("20261003", 653): review("observation", "performance", "mixed", "historical_context", "yes", "no",
        "Maryland and Nebraska", "At halftime the studio says Maryland dominated the half, while Nebraska capitalized on Maryland mistakes.",
        "Contains a statistic and opinion, but is a halftime summary and likely duplicates structured first-half state.",
        "maryland_nebraska_halftime"),
    ("20261003", 693): review("not_game_content", "other_game", "reported_fact", "off_game", "no", "no",
        "Alabama and Georgia", "The halftime break discusses a different game.",
        "Game identity in the source row does not mean all speech is about that game."),
    ("20261003", 758): review("not_game_content", "none", "none", "off_game", "no", "no", "none", "",
        "Dairy Queen advertisement."),
    ("20261003", 886): review("unreviewable_asr", "none", "uncertain", "unclear", "unclear", "no",
        "unclear", "The ASR output is too garbled to support a stable claim.",
        "Do not infer a tactical change from the word ‘change’ alone."),
    ("20261003", 1065): review("unreviewable_asr", "tactics", "uncertain", "forward_looking", "unclear", "no",
        "Maryland defense (role inferred)", "The text appears to anticipate defensive pressure, but the sentence is cut and ASR-damaged.",
        "Cannot reliably identify the intended claim or its timing."),
    ("20261003", 1205): review("not_game_content", "none", "none", "off_game", "no", "no", "none", "",
        "Promotional content and unrelated program copy."),

    ("20261003", 217): review("unreviewable_asr", "injury_availability", "uncertain", "current_play", "no", "no",
        "James Madison player J.T. Hooten (identity and sentence uncertain)",
        "The row may report Hooten down after a previous play, but the sentence is incomplete.",
        "Possible injury event; not enough evidence to assert a diagnosis or status."),
    ("20261003", 315): review("observation", "injury_availability", "mixed", "historical_context", "no", "no",
        "Marshall player Charles McCartherins (transcribed name uncertain)",
        "The commentator says the player has been battling injuries while playing and is ramping up.",
        "Condition report mixed with positive evaluation; no specific limitation is asserted.",
        "marshall_player_health"),
    ("20261003", 343): review("unreviewable_asr", "none", "uncertain", "unclear", "unclear", "no",
        "unclear", "The transcript is garbled and clipped.", "No reliable claim can be extracted."),
    ("20261003", 366): review("not_game_content", "none", "none", "off_game", "no", "no", "none", "",
        "Advertisement and unrelated promotional copy."),
    ("20261003", 393): review("context_only", "historical_context", "uncertain", "historical_context", "no", "no",
        "player unnamed", "A short anecdote about a player’s childhood nickname.",
        "No current condition, tactical mechanism, or outcome-relevant claim."),
    ("20261003", 406): review("observation", "injury_availability", "mixed", "current_play", "no", "no",
        "Marshall running back Williams (first name unknown)", "The commentator says it is good to have Williams back after a touchdown run.",
        "Possible return/availability signal, but the prior injury or absence is not specified.",
        "marshall_williams_return"),
    ("20261003", 492): review("not_game_content", "other_game", "reported_fact", "off_game", "no", "no",
        "Alabama and Georgia", "The row cuts to a different game’s studio discussion.",
        "Not commentary about Marshall–James Madison."),
    ("20261003", 576): review("observation", "tactical_pattern", "mixed", "pattern", "yes", "yes",
        "Marshall offense and defense", "The analyst says Marshall failed to score on its last four first-half possessions and must tackle and get off the field.",
        "A game-pattern assessment with a proposed defensive correction.", "marshall_first_half_pattern"),
    ("20261003", 640): review("unreviewable_asr", "tactics", "uncertain", "current_play", "unclear", "no",
        "James Madison protection (subject partly unclear)", "The text appears to discuss a blocker failing to sustain a block against pressure.",
        "ASR corruption prevents a reliable claim or subject assignment."),
    ("20261003", 844): review("observation", "injury_availability", "reported_fact", "current_play", "no", "no",
        "James Madison player (name/identity ambiguous)", "The broadcast reports an injury and says a cart is taking a player off.",
        "Clear physical event, but the player identity and injury details are not recoverable from this excerpt.",
        "jmu_carted_player"),

    ("20261004", 11): review("observation", "injury_availability", "mixed", "pattern", "yes", "no",
        "Temple offensive line (team attribution within the clip is not fully clear)",
        "The commentator says the line has been hampered and players have moved out of position.",
        "Potential availability/lineup mechanism; ASR and adjacent team references make team attribution uncertain.",
        "tem_usf_offensive_line_health"),
    ("20261004", 75): review("event_only", "performance", "analyst_opinion", "current_play", "no", "no",
        "Defensive backs generally", "The analyst criticizes shoulder tackling and calls tackling poor.",
        "A broad opinion attached to the current play, with no specific team pattern."),
    ("20261004", 112): review("not_game_content", "none", "none", "off_game", "no", "no", "none", "",
        "Insurance and cleaning-product advertisements."),
    ("20261004", 139): review("observation", "injury_availability", "mixed", "pattern", "yes", "no",
        "Offensive line and true freshman left tackle (team not safely identified)",
        "The commentator says injuries have left a third-string left tackle and the line is starting to improve.",
        "Reported roster constraint plus opinion; do not assign the player to a canonical roster from this excerpt.",
        "tem_usf_offensive_line_health"),
    ("20261004", 163): review("observation", "tactical_mechanism", "analyst_opinion", "pattern", "yes", "yes",
        "Temple offense", "The analyst explains that Temple’s frequent runs force the defense to react, creating a play-action opportunity.",
        "A clear proposed mechanism about run threat and passing opportunities.",
        "temple_run_play_action"),
    ("20261004", 440): review("context_only", "game_state", "mixed", "current_play", "no", "no",
        "South Florida", "The broadcast describes a late-game comeback situation, then switches into an advertisement.",
        "Mixed game context and commercial; no new tactical claim."),
    ("20261004", 484): review("postgame", "game_state", "reported_fact", "postgame", "no", "no",
        "Temple and South Florida", "The broadcast recaps the result after the game.",
        "Post-outcome commentary; excluded from prediction alignment."),
    ("20261003", 1135): review("observation", "player_evaluation", "analyst_opinion", "forward_looking", "yes", "no",
        "South Florida quarterback (name uncertain)",
        "The analyst prefers the quarterback moving outside the pocket and predicts more runs, bootlegs, and waggles.",
        "Tactical recommendation based on an opinion about passing ability; subject is not normalized.",
        "usf_qb_mobility"),
    ("20261003", 1221): review("observation", "tactical_matchup", "analyst_opinion", "forward_looking", "yes", "yes",
        "Temple defense versus opponent’s reshuffled offensive line",
        "The analyst says Temple may have an opportunity to pressure a reshuffled offensive line.",
        "Forward-looking matchup claim; the opponent/line identity is role-inferred, not named.",
        "tem_usf_offensive_line_health"),
    ("20261003", 1228): review("observation", "performance_pattern", "mixed", "pattern", "yes", "yes",
        "South Florida offense and Temple defense (role-level attribution)",
        "The analyst says South Florida has not consistently moved beyond third-and-five and Temple has just forced a stop.",
        "A team-level pattern with some ASR ambiguity; not a player-specific claim.",
        "temple_third_down_pattern"),
}


def parse_ts(value: str | None) -> dt.datetime | None:
    if not value:
        return None
    try:
        return dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def load_jsonl(path: pathlib.Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as fh:
        for line_no, line in enumerate(fh, 1):
            if line.strip():
                row = json.loads(line)
                row["_line"] = line_no
                row["_file"] = str(path.relative_to(ROOT))
                rows.append(row)
    return rows


def sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_csv(path: pathlib.Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def clock_text(play: dict[str, Any] | None) -> str:
    if not play:
        return ""
    value = play.get("clock")
    if isinstance(value, dict):
        minutes = value.get("minutes")
        seconds = value.get("seconds")
        if minutes is not None and seconds is not None:
            return f"{int(minutes)}:{int(seconds):02d}"
    return str(value or "")


def score_pair(play: dict[str, Any]) -> tuple[int, int] | None:
    """Return (home, away) from the offense-relative CFBD score fields."""
    own, opp = play.get("offenseScore"), play.get("defenseScore")
    if own is None or opp is None:
        return None
    if play.get("offense") == play.get("home"):
        return int(own), int(opp)
    if play.get("offense") == play.get("away"):
        return int(opp), int(own)
    return None


def load_drives() -> tuple[dict[int, list[dict[str, Any]]], dict[int, list[dict[str, Any]]]]:
    by_game: dict[int, list[dict[str, Any]]] = collections.defaultdict(list)
    grouped: dict[tuple[int, str], list[dict[str, Any]]] = collections.defaultdict(list)
    for row in load_jsonl(CFBD_FILE):
        gid = int(row["gameId"])
        by_game[gid].append(row)
        grouped[(gid, str(row["driveId"]))].append(row)
    drives_by_game: dict[int, list[dict[str, Any]]] = collections.defaultdict(list)
    for (gid, drive_id), rows in grouped.items():
        rows.sort(key=lambda p: (p.get("playNumber") or 0, p.get("id") or ""))
        timed = [(parse_ts(p.get("wallclock")), p) for p in rows]
        timed = [(ts, p) for ts, p in timed if ts is not None]
        if not timed:
            start = None
        else:
            start = min(ts for ts, _ in timed)
        scrimmage = [p for p in rows if p.get("playType") not in ("Kickoff", "End Period", "End of Game", "End of Regulation")]
        first = scrimmage[0] if scrimmage else rows[0]
        last = rows[-1]
        drives_by_game[gid].append({
            "gameId": gid, "driveId": drive_id, "driveNumber": rows[0].get("driveNumber"),
            "rows": rows, "start_ts": start, "end_ts": max((t for t, _ in timed), default=None),
            "scoring": any(p.get("scoring") is True for p in rows),
            "scoring_complete": all(isinstance(p.get("scoring"), bool) for p in rows),
            "play_count": len(rows), "first_scrimmage": first,
            "last_play_type": last.get("playType"),
            "last_wallclock": parse_ts(last.get("wallclock")),
        })
    for gid in drives_by_game:
        drives_by_game[gid].sort(key=lambda d: (d["start_ts"] or dt.datetime.max.replace(tzinfo=dt.timezone.utc), d["driveNumber"] or 0))
    return by_game, drives_by_game


def anchor_for(plays: list[dict[str, Any]], cutoff: dt.datetime) -> tuple[dict[str, Any] | None, float | None]:
    prior = [(parse_ts(p.get("wallclock")), p) for p in plays]
    prior = [(ts, p) for ts, p in prior if ts is not None and ts <= cutoff]
    if not prior:
        return None, None
    ts, row = max(prior, key=lambda x: x[0])
    return row, (cutoff - ts).total_seconds()


def score_band(diff: int) -> str:
    if diff <= -8:
        return "down_8_plus"
    if diff < 0:
        return "down_1_7"
    if diff == 0:
        return "tied"
    if diff < 8:
        return "up_1_7"
    return "up_8_plus"


def field_band(yards_to_goal: Any) -> str:
    try:
        y = float(yards_to_goal)
    except (TypeError, ValueError):
        return "unknown"
    return "red_zone" if y <= 20 else ("opponent_half" if y <= 50 else "own_half")


def drive_state(drive: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    first = drive["first_scrimmage"]
    own, opp = first.get("offenseScore"), first.get("defenseScore")
    diff = int(own) - int(opp) if own is not None and opp is not None else None
    state = {
        "period": first.get("period"),
        "offense": first.get("offense"),
        "defense": first.get("defense"),
        "score_diff_for_offense": diff,
        "score_band": score_band(diff) if diff is not None else "unknown",
        "yards_to_goal": first.get("yardsToGoal"),
        "field_band": field_band(first.get("yardsToGoal")),
        "down": first.get("down"),
        "distance": first.get("distance"),
    }
    key = "|".join(str(state[k]) for k in ("period", "score_band", "field_band"))
    return key, state


def next_drive(drives: list[dict[str, Any]], cutoff: dt.datetime) -> dict[str, Any] | None:
    eligible = [d for d in drives if d["start_ts"] and d["start_ts"] > cutoff
                and d["scoring_complete"]]
    return min(eligible, key=lambda d: d["start_ts"]) if eligible else None


def wilson(successes: int, total: int) -> tuple[float | None, float | None]:
    if total == 0:
        return None, None
    z = 1.959963984540054
    p = successes / total
    den = 1 + z * z / total
    mid = (p + z * z / (2 * total)) / den
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / den
    return max(0.0, mid - half), min(1.0, mid + half)


def main() -> int:
    missing = [str(p) for p in COMMENTARY_FILES + [CFBD_FILE] if not p.exists()]
    if missing:
        print("Missing required local archives:\n" + "\n".join(missing), file=sys.stderr)
        return 2

    all_commentary: list[dict[str, Any]] = []
    sample_rows: dict[tuple[str, int], dict[str, Any]] = {}
    for path in archive_files("COMMENTARY"):
        for row in load_jsonl(path):
            if row.get("sport") == "ncaaf":
                all_commentary.append(row)
    for date, line_numbers in SAMPLE_IDS.items():
        path = ORDERFLOW / f"COMMENTARY_{date}.jsonl"
        for row in load_jsonl(path):
            if row["_line"] in line_numbers:
                sample_rows[(date, row["_line"])] = row

    commentary_by_game = collections.Counter(
        row.get("game") for row in all_commentary
        if row.get("game") and "unidentified" not in str(row.get("game")).lower()
    )
    unidentified_count = sum(
        not row.get("game") or "unidentified" in str(row.get("game")).lower()
        for row in all_commentary)
    plays_by_game, drives_by_game = load_drives()
    game_rows = []
    for label, (gid, expected_home, expected_away) in GAMES.items():
        plays = plays_by_game.get(gid, [])
        drives = drives_by_game.get(gid, [])
        counts = [r for r in plays if r.get("home") == expected_home and r.get("away") == expected_away]
        valid = bool(counts) and len(counts) == len(plays)
        timed = [parse_ts(p.get("wallclock")) for p in plays]
        timed = [t for t in timed if t is not None]
        comment_rows = [r for r in all_commentary if r.get("game") == label]
        starts = [d["start_ts"] for d in drives if d["start_ts"]]
        ends = [d["end_ts"] for d in drives if d["end_ts"]]
        in_interval = 0
        anchored_180 = 0
        for r in comment_rows:
            ts = parse_ts(r.get("ts"))
            if not ts or not timed or not (min(timed) <= ts <= max(timed)):
                continue
            in_interval += 1
            anchor, age = anchor_for(plays, ts)
            if anchor is not None and age is not None and age <= MAX_ANCHOR_AGE_SECONDS:
                anchored_180 += 1
        scored = sum(d["scoring"] for d in drives)
        game_rows.append({
            "commentary_game_label": label, "cfbd_game_id": gid,
            "cfbd_home": counts[0].get("home") if counts else "",
            "cfbd_away": counts[0].get("away") if counts else "",
            "crosswalk_validated": valid, "commentary_rows": len(comment_rows),
            "cfbd_plays": len(plays), "timestamped_plays": sum(bool(p.get("wallclock")) for p in plays),
            "drives": len(drives), "scoring_drives": scored,
            "complete_scoring_labels": sum(d["scoring_complete"] for d in drives),
            "commentary_rows_inside_cfbd_play_interval": in_interval,
            "rows_with_prior_play_within_180s": anchored_180,
            "cfbd_first_wallclock": min(timed).isoformat() if timed else "",
            "cfbd_last_wallclock": max(timed).isoformat() if timed else "",
        })
    write_csv(OUT / "game_overlap.csv", game_rows)

    # Preserve exact source lines, attach the one-pass review, and add only text-derived
    # retrieval strata. No target/outcome is used to select or annotate these rows.
    reviewed = []
    for key in sorted(sample_rows):
        date, line_no = key
        row = sample_rows[key]
        label = row.get("game", "")
        manual = REVIEWS.get(key)
        if manual is None:
            raise ValueError(f"No annotation for sample row {key}")
        text_value = str(row.get("text") or "")
        candidate_categories = [name for name, rx in CAT_PATTERNS.items() if rx.search(text_value)]
        ts = parse_ts(row.get("ts"))
        gid = GAMES.get(label, (None, "", ""))[0]
        reviewed.append({
            "sample_id": f"{date}:{line_no}", "source_file": row["_file"],
            "source_line": line_no, "sport": row.get("sport", "ncaaf"),
            "source_timestamp": row.get("ts", ""),
            "audio_start_timestamp": row.get("audio_start_ts", ""),
            "audio_end_timestamp": row.get("audio_end_ts", ""),
            "clip_id": row.get("clip_id", ""),
            "clip_seconds": row.get("seconds", ""), "source": row.get("source", ""),
            "game_label": label, "cfbd_game_id": gid or "",
            "retrieval_strata": ";".join(candidate_categories) if candidate_categories else "keyword_negative_control",
            "supporting_quote_exact": text_value,
            "transcript_text_exact": text_value,
            **manual,
        })
    write_csv(OUT / "reviewed_observations.csv", reviewed)

    # All NCAAF play/drive records have game-level IDs. For each reviewed observation,
    # use archive timestamp + sensitivity delay, then choose the first drive whose
    # first CFBD play occurs strictly after that cutoff. The current possession is
    # therefore excluded. `ts` is not asserted to be the utterance/audio timestamp.
    alignment_rows = []
    event_summaries = []
    signal_events_by_lag: dict[int, list[dict[str, Any]]] = {}
    control_events_by_lag: dict[int, list[dict[str, Any]]] = {}
    for lag in DELAY_SECONDS:
        signal_events = []
        control_events = []
        for item in reviewed:
            date, line_text = item["sample_id"].split(":", 1)
            key = (date, int(line_text))
            row = sample_rows[key]
            label = item["game_label"]
            gid = item["cfbd_game_id"]
            ts = parse_ts(item["source_timestamp"])
            cutoff = ts + dt.timedelta(seconds=lag) if ts else None
            plays = plays_by_game.get(int(gid), []) if gid else []
            drives = drives_by_game.get(int(gid), []) if gid else []
            anchor, anchor_age = anchor_for(plays, cutoff) if cutoff else (None, None)
            target = next_drive(drives, cutoff) if cutoff else None
            timeline = [parse_ts(p.get("wallclock")) for p in plays]
            timeline = [x for x in timeline if x]
            in_game = bool(cutoff and timeline and min(timeline) <= cutoff <= max(timeline))
            anchor_valid = bool(anchor and anchor_age is not None and anchor_age <= MAX_ANCHOR_AGE_SECONDS)
            alignment_status = "aligned"
            if not in_game:
                alignment_status = "outside_cfbd_game_interval"
            elif not anchor_valid:
                alignment_status = "stale_or_missing_prior_play_anchor"
            elif target is None:
                alignment_status = "no_later_complete_drive"
            state = drive_state(target)[1] if target else {}
            record = {
                "sample_id": item["sample_id"], "game_label": label, "cfbd_game_id": gid,
                "sport": item["sport"], "source_file": item["source_file"],
                "source_line": item["source_line"], "source_timestamp": item["source_timestamp"],
                "audio_start_timestamp": item["audio_start_timestamp"],
                "audio_end_timestamp": item["audio_end_timestamp"], "clip_id": item["clip_id"],
                "review_status": item["review_status"], "claim_category": item["claim_category"],
                "feature_eligible": item["feature_eligible"], "causal_mechanism": item["causal_mechanism"],
                "episode_id": item["episode_id"], "lag_seconds": lag,
                "cutoff_timestamp_proxy": cutoff.isoformat() if cutoff else "",
                "anchor_age_seconds": round(anchor_age, 3) if anchor_age is not None else "",
                "anchor_wallclock": anchor.get("wallclock", "") if anchor else "",
                "anchor_period": anchor.get("period", "") if anchor else "",
                "anchor_clock": clock_text(anchor),
                "anchor_offense": anchor.get("offense", "") if anchor else "",
                "anchor_score_home": score_pair(anchor)[0] if anchor and score_pair(anchor) else "",
                "anchor_score_away": score_pair(anchor)[1] if anchor and score_pair(anchor) else "",
                "anchor_down": anchor.get("down", "") if anchor else "",
                "anchor_distance": anchor.get("distance", "") if anchor else "",
                "anchor_yards_to_goal": anchor.get("yardsToGoal", "") if anchor else "",
                "anchor_play_text": anchor.get("playText", "") if anchor else "",
                "alignment_status": alignment_status,
                "target_drive_id": target["driveId"] if target else "",
                "target_drive_start": target["start_ts"].isoformat() if target and target["start_ts"] else "",
                "target_drive_scored": int(target["scoring"]) if target else "",
                "target_drive_scoring_label_complete": target["scoring_complete"] if target else "",
                "target_drive_offense": state.get("offense", ""),
                "target_drive_period": state.get("period", ""),
                "target_drive_score_band": state.get("score_band", ""),
                "target_drive_field_band": state.get("field_band", ""),
                "target_drive_down": state.get("down", ""),
                "target_drive_distance": state.get("distance", ""),
            }
            alignment_rows.append(record)
            if alignment_status != "aligned" or not target:
                continue
            event = {**record, "_state_key": drive_state(target)[0]}
            if item["feature_eligible"] == "yes":
                signal_events.append(event)
            elif item["retrieval_strata"] == "keyword_negative_control" and item["review_status"] in ("context_only", "event_only"):
                control_events.append(event)

        # Collapse repeated comments that point to the same possession. An episode is
        # still represented once even if several source lines say the same thing.
        def unique_drive(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
            seen_episodes = set()
            seen_drives = set()
            out = []
            for event in sorted(events, key=lambda e: (e["game_label"], e["target_drive_start"], e["sample_id"])):
                episode_key = (event["cfbd_game_id"], event["episode_id"] or event["sample_id"])
                drive_key = (event["cfbd_game_id"], event["target_drive_id"])
                if episode_key in seen_episodes or drive_key in seen_drives:
                    continue
                seen_episodes.add(episode_key)
                seen_drives.add(drive_key)
                out.append(event)
            return out

        signal_events = unique_drive(signal_events)
        control_events = unique_drive(control_events)
        signal_events_by_lag[lag] = signal_events
        control_events_by_lag[lag] = control_events

        signal_n = len(signal_events)
        signal_scored = sum(int(e["target_drive_scored"]) for e in signal_events)
        lo, hi = wilson(signal_scored, signal_n)
        comparisons = []
        controls_matched: set[tuple[str, str]] = set()
        for event in signal_events:
            gid = int(event["cfbd_game_id"])
            drive_set = drives_by_game[gid]
            target_id = event["target_drive_id"]
            target_drive = next(d for d in drive_set if d["driveId"] == target_id)
            target_key, _ = drive_state(target_drive)
            matches = [d for d in drive_set if d["driveId"] != target_id
                       and d["scoring_complete"] and drive_state(d)[0] == target_key]
            if matches:
                controls_matched.update((str(gid), d["driveId"]) for d in matches)
                comparisons.append(int(event["target_drive_scored"]) -
                                   sum(int(d["scoring"]) for d in matches) / len(matches))
        # The explicit matched-drive table below avoids relying on any model fit.
        matched_pairs = []
        for event in signal_events:
            gid = int(event["cfbd_game_id"])
            dset = drives_by_game[gid]
            target = next(d for d in dset if d["driveId"] == event["target_drive_id"])
            key_state, state = drive_state(target)
            peers = [d for d in dset if d["driveId"] != target["driveId"]
                     and d["scoring_complete"] and drive_state(d)[0] == key_state]
            matched_pairs.append({
                "event_sample_id": event["sample_id"], "episode_id": event["episode_id"],
                "game_label": event["game_label"], "lag_seconds": lag,
                "target_drive_id": target["driveId"], "target_drive_scored": int(target["scoring"]),
                "state_match_key": key_state, "matched_control_drive_count": len(peers),
                "matched_control_scored": sum(int(d["scoring"]) for d in peers),
                "matched_control_rate": (sum(int(d["scoring"]) for d in peers) / len(peers)) if peers else "",
                "event_minus_matched_rate": (int(target["scoring"]) -
                    sum(int(d["scoring"]) for d in peers) / len(peers)) if peers else "",
            })
        event_summaries.append({
            "lag_seconds": lag, "signal_unique_drives": signal_n,
            "signal_scored_drives": signal_scored,
            "signal_score_rate": signal_scored / signal_n if signal_n else "",
            "signal_wilson_95_low": lo if lo is not None else "",
            "signal_wilson_95_high": hi if hi is not None else "",
            "state_matched_event_count": sum(bool(x["matched_control_drive_count"]) for x in matched_pairs),
            "state_matched_control_drives_total": sum(int(x["matched_control_drive_count"]) for x in matched_pairs),
            "state_matched_control_scored_total": sum(int(x["matched_control_scored"]) for x in matched_pairs),
            "mean_event_minus_matched_score_rate": (sum(comparisons) / len(comparisons)) if comparisons else "",
            "games_with_signal_events": ";".join(sorted({e["game_label"] for e in signal_events})),
            "random_control_unique_drives": len(control_events),
            "random_control_scored_drives": sum(int(e["target_drive_scored"]) for e in control_events),
        })
    write_csv(OUT / "event_alignment.csv", alignment_rows)
    write_csv(OUT / "event_study_summary.csv", event_summaries)

    # Flatten matched event rows, one row per commentary episode and sensitivity lag.
    matched_output = []
    for lag in DELAY_SECONDS:
        for event in signal_events_by_lag[lag]:
            gid = int(event["cfbd_game_id"])
            target = next(d for d in drives_by_game[gid] if d["driveId"] == event["target_drive_id"])
            key_state, _ = drive_state(target)
            peers = [d for d in drives_by_game[gid] if d["driveId"] != target["driveId"]
                     and d["scoring_complete"] and drive_state(d)[0] == key_state]
            matched_output.append({
                "sample_id": event["sample_id"], "episode_id": event["episode_id"],
                "game_label": event["game_label"], "lag_seconds": lag,
                "cutoff_timestamp_proxy": event["cutoff_timestamp_proxy"],
                "target_drive_id": target["driveId"], "target_drive_start": event["target_drive_start"],
                "target_drive_scored": int(target["scoring"]), "state_match_key": key_state,
                "matched_control_drive_count": len(peers),
                "matched_control_scored": sum(int(d["scoring"]) for d in peers),
                "matched_control_rate": sum(int(d["scoring"]) for d in peers) / len(peers) if peers else "",
                "event_minus_matched_rate": (int(target["scoring"]) -
                    sum(int(d["scoring"]) for d in peers) / len(peers)) if peers else "",
            })
    write_csv(OUT / "matched_event_study.csv", matched_output)

    # MLB pitch archive existence and identity overlap, read-only. Transcript UTC date may
    # differ from MLB official date by one day, so both exact game-pair and ±1-day matches
    # are recorded; this is a coverage check, not a predictive experiment.
    pitch_files = sorted((ORDERFLOW / "mlb_pitches").glob("pitches_*.jsonl"))
    pitch_game_days: dict[tuple[str, str, str], dict[str, Any]] = {}
    pitch_rows = 0
    nonempty_days = set()
    pitch_rows_by_date = collections.Counter()
    for path in pitch_files:
        for line in path.open(encoding="utf-8"):
            if not line.strip():
                continue
            p = json.loads(line)
            pitch_rows += 1
            day = str(p.get("game_date") or "")
            if not day:
                continue
            pitch_rows_by_date[day] += 1
            nonempty_days.add(day)
            key = (day, str(p.get("away") or "").upper(), str(p.get("home") or "").upper())
            acc = pitch_game_days.setdefault(key, {"pitches": 0, "first_pitch": p.get("start_time"), "last_pitch": p.get("end_time")})
            acc["pitches"] += 1
            if p.get("start_time") and (not acc["first_pitch"] or p["start_time"] < acc["first_pitch"]):
                acc["first_pitch"] = p["start_time"]
            if p.get("end_time") and (not acc["last_pitch"] or p["end_time"] > acc["last_pitch"]):
                acc["last_pitch"] = p["end_time"]
    mlb_comments = []
    for path in archive_files("COMMENTARY"):
        date_token = path.stem.rsplit("_", 1)[-1]
        date = f"{date_token[:4]}-{date_token[4:6]}-{date_token[6:8]}"
        for row in load_jsonl(path):
            if row.get("sport") == "mlb" and row.get("game") and " @ " in row["game"]:
                away, home = [part.strip().upper() for part in row["game"].split(" @ ", 1)]
                ts = parse_ts(row.get("ts"))
                possible = []
                row_day = dt.date.fromisoformat(date)
                for day_offset in (-1, 0, 1):
                    d = (row_day + dt.timedelta(days=day_offset)).isoformat()
                    found = pitch_game_days.get((d, away, home))
                    if found:
                        possible.append((abs(day_offset), d, found))
                if possible:
                    _, matched_day, match = min(possible, key=lambda x: (x[0], x[1]))
                    status = "same_official_date" if matched_day == date else "one_day_utc_date_offset"
                    mlb_comments.append({
                        "commentary_date_utc": date, "game_label": row["game"],
                        "commentary_rows": 1, "pitch_match_status": status,
                        "pitch_game_date": matched_day, "pitch_away": away, "pitch_home": home,
                        "pitch_rows_for_game": match["pitches"],
                        "pitch_game_first_time": match["first_pitch"], "pitch_game_last_time": match["last_pitch"],
                        "commentary_timestamp": row.get("ts", ""),
                        "time_falls_in_pitch_interval_plus_6h": (
                            bool(ts and match["first_pitch"] and match["last_pitch"] and
                                 parse_ts(match["first_pitch"]) - dt.timedelta(hours=6) <= ts <=
                                 parse_ts(match["last_pitch"]) + dt.timedelta(hours=6))),
                    })
                else:
                    mlb_comments.append({
                        "commentary_date_utc": date, "game_label": row["game"],
                        "commentary_rows": 1, "pitch_match_status": "no_exact_team_pair_within_1_day",
                        "pitch_game_date": "", "pitch_away": "", "pitch_home": "",
                        "pitch_rows_for_game": 0, "pitch_game_first_time": "", "pitch_game_last_time": "",
                        "commentary_timestamp": row.get("ts", ""),
                        "time_falls_in_pitch_interval_plus_6h": False,
                    })
    mlb_csv_rows = mlb_comments
    write_csv(OUT / "mlb_pitch_overlap_rows.csv", mlb_csv_rows)
    mlb_status = collections.Counter(r["pitch_match_status"] for r in mlb_comments)
    mlb_summary = {
        "pitch_files": len(pitch_files), "pitch_rows": pitch_rows,
        "days_with_pitch_rows": len(nonempty_days),
        "first_pitch_archive_date": min(nonempty_days) if nonempty_days else None,
        "last_pitch_archive_date": max(nonempty_days) if nonempty_days else None,
        "pitch_rows_october_3_to_15": sum(n for d, n in pitch_rows_by_date.items() if "2026-10-03" <= d <= "2026-10-15"),
        "mlb_commentary_rows_with_game_label": len(mlb_comments),
        "team_pair_matches_same_or_adjacent_calendar_day": sum(v for k, v in mlb_status.items() if k != "no_exact_team_pair_within_1_day"),
        "rows_near_pitch_interval_plus_6h": sum(bool(r["time_falls_in_pitch_interval_plus_6h"]) for r in mlb_comments),
        "match_status_counts": dict(mlb_status),
        "scope_note": "Coverage-only audit; team-pair/date match does not establish causal availability or prediction value.",
    }

    input_commentary = archive_files("COMMENTARY")
    inputs = [*input_commentary, CFBD_FILE, *pitch_files]
    manifest = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source_hashes_sha256": {str(p.relative_to(ROOT)): sha256(p) for p in inputs},
        "source_files_hashed": [str(p.relative_to(ROOT)) for p in inputs],
        "ncaaf_commentary_rows_in_current_commentary_files": len(all_commentary),
        "ncaaf_game_labeled_rows_in_current_commentary_files": sum(commentary_by_game.values()),
        "ncaaf_unidentified_or_unlabeled_rows_in_current_commentary_files": unidentified_count,
        "ncaaf_game_labels_in_current_commentary_files": len(commentary_by_game),
        "crosswalked_games_in_week5_cfbd_archive": sum(r["crosswalk_validated"] for r in game_rows),
        "crosswalked_commentary_rows": sum(r["commentary_rows"] for r in game_rows),
        "reviewed_sample_rows": len(reviewed),
        "reviewed_sample_game_labels": sorted({r["game_label"] for r in reviewed}),
        "reviewed_status_counts": dict(collections.Counter(r["review_status"] for r in reviewed)),
        "reviewed_feature_eligible_rows": sum(r["feature_eligible"] == "yes" for r in reviewed),
        "evidence_quote_policy": "supporting_quote_exact is copied verbatim from the exact source transcript row; ASR text is not proof the underlying speech was transcribed correctly.",
        "delay_sensitivity_seconds": list(DELAY_SECONDS),
        "anchor_max_age_seconds": MAX_ANCHOR_AGE_SECONDS,
        "mlb_pitch_coverage": mlb_summary,
        "modeling_decision": "No fitted model: the reviewed sample is small and all overlap is one date; event study only.",
    }
    (OUT / "experiment_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({
        "game_overlap": game_rows,
        "review_counts": manifest["reviewed_status_counts"],
        "event_study": event_summaries,
        "mlb_pitch_coverage": mlb_summary,
        "manifest": manifest,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
