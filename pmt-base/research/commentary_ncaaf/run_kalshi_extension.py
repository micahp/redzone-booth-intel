#!/usr/bin/env python3
"""Reproduce the October NCAAF possession-segment extension using local Kalshi PBP.

The local play archive has no official drive IDs. This script deduplicates by play_identity,
groups contiguous plays by possession_team_id, and classifies offense-specific scoring from
scoreboard changes plus play text and possession-side mapping. The resulting segments are
exploratory reconstructed possessions, not official drive labels.
No network access, backfill, or production changes are performed.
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
import sqlite3
import sys
import unicodedata
from typing import Any

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORDERFLOW = ROOT / "data" / "orderflow"
sys.path.insert(0, str(HERE))
import run_experiment as base  # noqa: E402

DELAY_SECONDS = (0, 30, 60, 120, 300)
MAX_ANCHOR_AGE_SECONDS = 180
PLAY_FILES = base.archive_files("KALSHI_PLAYS")
PICKS_DB = pathlib.Path("/root/legendarypicks/backend/data/picks.db")

# Six games across three weeks. Each contributed one candidate from each of four
# text-retrieval strata when available, plus two keyword-negative controls.
# The selected IDs stay frozen so later regex changes do not alter the sample.
SAMPLE_IDS = {
    "20261010": [874, 999, 1042, 1046, 1052, 1559],
    "20261011": [876, 897, 976, 1001, 1143, 1157],
    "20261017": [1144, 1194, 1303, 1415, 1550, 1578, 1596, 1618],
    "20261018": [90, 276, 308, 387],
    "20261022": [56],
    "20261023": [59, 74, 84, 105, 119],
    "20261024": [1251],
    "20261025": [71, 286, 293, 318, 384],
}


def r(status: str, category: str, epistemic: str, temporal: str,
      causal: str, eligible: str, subject: str, claim: str, note: str,
      episode: str = "") -> dict[str, str]:
    return {
        "review_status": status, "claim_category": category,
        "epistemic_status": epistemic, "time_scope": temporal,
        "causal_mechanism": causal, "feature_eligible": eligible,
        "subject_as_supported": subject, "reviewed_claim": claim,
        "review_note": note, "episode_id": episode,
    }


REVIEWS: dict[tuple[str, int], dict[str, str]] = {
    ("20261010", 874): r("unreviewable_asr", "player_evaluation", "uncertain", "mixed", "unclear", "no",
        "Ole Miss player name/role unclear", "The row appears to cite a missed-tackle statistic and then shifts to a coverage matchup.",
        "ASR makes the player and statistic attribution uncertain; do not normalize the name."),
    ("20261010", 999): r("observation", "player_condition", "analyst_opinion", "current_play", "no", "no",
        "Ole Miss player wearing number 5 (identity unclear)", "The analyst says the runner looks confident while running through contact.",
        "Subjective player evaluation, not an injury or confirmed physical limitation.", "miss_player_confidence"),
    ("20261010", 1042): r("not_game_content", "commercial", "none", "off_game", "no", "no", "none", "",
        "Phone advertisement."),
    ("20261010", 1046): r("observation", "tactical_adjustment", "coach_report", "pattern", "yes", "yes",
        "Defense discussed in the Ole Miss–Vanderbilt game; team side not named in the excerpt",
        "A coach says the defense must contest quick passes, stop giving receivers space, and clean up its response to tempo.",
        "A clear in-game tactical diagnosis and proposed correction; exact team attribution is unresolved.",
        "miss_tempo_coverage_adjustment"),
    ("20261010", 1052): r("observation", "tactical_pressure", "analyst_opinion", "pattern", "yes", "yes",
        "Defensive front in the Ole Miss–Vanderbilt game; team side not named",
        "The analyst says the front needs to win without blitzing to reach the quarterback.",
        "A causal pressure diagnosis; team attribution is role-level only.", "miss_four_man_pressure"),
    ("20261010", 1559): r("observation", "performance_pattern", "analyst_opinion", "pattern", "yes", "no",
        "Defense in the Ole Miss–Vanderbilt game; team side not named",
        "The analyst describes explosive pass plays allowed and an inconsistent defense that can be difficult to move when focused.",
        "A broad evaluation with unclear team attribution; not used as a feature.", "miss_defensive_consistency"),

    ("20261011", 876): r("observation", "performance_pattern", "mixed", "historical_context", "yes", "no",
        "Offense discussed in the Hawaii–Arizona State game; team not named in the excerpt",
        "The analyst links a weak running game to first-half scoring and red-zone problems.",
        "Combines season statistics with a causal tactical explanation, but the offense cannot be assigned safely.",
        "haw_offense_red_zone"),
    ("20261011", 897): r("context_only", "player_evaluation", "analyst_opinion", "historical_context", "no", "no",
        "Receiver Reid Harris", "The commentator describes Harris as an ideal wide receiver with size and hands.",
        "Player profile and evaluation, not a current condition or causal matchup claim."),
    ("20261011", 976): r("event_only", "play_event", "mixed", "current_play", "yes", "no",
        "Offense and defense in the Hawaii–Arizona State game", "A sack and red-zone sequence made a touchdown less likely than a field goal.",
        "Describes the current possession and is largely represented by play-by-play state."),
    ("20261011", 1001): r("observation", "injury_availability", "reported_fact", "current_play", "yes", "yes",
        "Safety Thompson (name ASR-uncertain) and his replacement Meyer",
        "The broadcast says Meyer is starting because Thompson is injured.",
        "Direct availability report with role-level team context; no diagnosis or canonical player ID is asserted.",
        "haw_safety_replacement"),
    ("20261011", 1143): r("event_only", "play_event", "reported_fact", "current_play", "no", "no",
        "Kiah McDonald", "The official review upholds an interception and the broadcast calls it a breakout play.",
        "Current result and player praise, not a forward-looking mechanism."),
    ("20261011", 1157): r("observation", "performance_pattern", "analyst_opinion", "pattern", "yes", "yes",
        "Quarterback in the Hawaii–Arizona State game (name ASR-uncertain)",
        "The analyst says the quarterback had been struggling but appears to be finding his stride after two completions.",
        "Current performance assessment; player identity remains unresolved.", "haw_qb_finding_stride"),

    ("20261017", 1596): r("observation", "tactical_matchup", "mixed", "pattern", "yes", "yes",
        "TCU zone offense versus Baylor defensive front",
        "The analyst contrasts TCU’s zone-run intention with Baylor’s attempt to penetrate into the backfield.",
        "A concrete matchup mechanism embedded in current-play narration.", "tcu_zone_vs_baylor_front"),
    ("20261017", 1618): r("event_only", "play_event", "reported_fact", "current_play", "no", "no",
        "TCU offense", "A dropped pass and third-down completion continue the current drive.",
        "Play-by-play description without a broader claim."),
    ("20261018", 90): r("event_only", "play_event", "mixed", "current_play", "yes", "no",
        "TCU offense and Baylor pass rush", "The analyst describes pressure arriving as the quarterback releases the ball.",
        "One-play description; no persistent pressure pattern is stated."),
    ("20261018", 276): r("observation", "performance_pattern", "analyst_opinion", "pattern", "yes", "yes",
        "Baylor offense and defense", "The analyst says Baylor’s offense is struggling and its defense must lift the team’s energy.",
        "A team-level performance assessment and proposed response; the defense’s best-unit status is opinion.",
        "baylor_offense_struggle"),
    ("20261018", 308): r("observation", "injury_availability", "reported_fact", "historical_context", "no", "yes",
        "TCU receiver Jordan Dwyer (name as transcribed)",
        "The broadcast says Dwyer missed the first three games with an injury and has exceeded 100 yards in two of three appearances.",
        "Reported availability history linked to current performance; no injury type is inferred.",
        "tcu_dwyer_return"),
    ("20261018", 387): r("event_only", "play_event", "analyst_opinion", "current_play", "yes", "no",
        "TCU pass protection", "The analyst attributes a holding penalty to a blocker grabbing the defender and suggests the quarterback could have released the ball sooner.",
        "A current-play explanation, not an ongoing pattern."),

    ("20261017", 1144): r("context_only", "rules", "reported_fact", "current_play", "no", "no",
        "Georgia State and James Madison kickoff teams", "The analysts explain the ten-yard rule on an onside kick.",
        "Rule explanation around a current play; no tactical tendency or future claim."),
    ("20261017", 1194): r("context_only", "general_commentary", "uncertain", "mixed", "no", "no",
        "Player/runner unnamed", "A football play is followed by a running analogy that is not clearly tied to a team or player claim.",
        "Low-information passage; no stable proposition to test."),
    ("20261017", 1303): r("observation", "player_condition", "analyst_opinion", "pattern", "yes", "no",
        "Quarterback Ken Brown (name/team attribution uncertain)",
        "The analyst says the quarterback looked uncomfortable earlier, then appeared more settled before a poor off-platform throw.",
        "Performance/comfort assessment, not evidence of an injury; game-side attribution is unresolved.",
        "gast_jmu_qb_comfort"),
    ("20261017", 1415): r("observation", "tactical_adjustment", "analyst_opinion", "pattern", "yes", "yes",
        "James Madison offense versus Georgia State pressure",
        "The analyst says Georgia State changed its pressure and James Madison responded by refusing it, taking fourth-down stops, and bleeding clock.",
        "A tactical response and intended game-management effect.", "jmu_pressure_response"),
    ("20261017", 1550): r("event_only", "officiating", "reported_fact", "current_play", "no", "no",
        "Georgia State player (identity unclear)", "The commentator describes a flag for a late hit away from the play.",
        "Current officiating event only."),
    ("20261017", 1578): r("context_only", "historical_context", "analyst_opinion", "forward_looking", "no", "no",
        "Sun Belt teams", "The broadcast discusses possible conference challengers later in the season.",
        "Broader league discussion, not about the current Georgia State–James Madison game."),

    ("20261022", 56): r("event_only", "play_event", "reported_fact", "current_play", "no", "no",
        "James Madison and Appalachian State", "The row describes a short punt and a personal-foul penalty.",
        "Current game-state event, not a semantic performance claim."),
    ("20261023", 59): r("unreviewable_asr", "tactics", "uncertain", "current_play", "unclear", "no",
        "Appalachian State blocker/receiver unclear", "The text appears to describe blocking on a wide screen and a subsequent play.",
        "ASR and sentence boundaries make the claimed cause unreliable."),
    ("20261023", 74): r("event_only", "performance", "analyst_opinion", "current_play", "no", "no",
        "Appalachian State receiver unnamed", "The analyst says a difficult catch was not an error but that such plays must be made against James Madison.",
        "Single-play evaluation; the catch attempt is already part of structured play-by-play."),
    ("20261023", 84): r("observation", "tactical_pressure", "mixed", "current_play", "yes", "yes",
        "James Madison pass rush and Appalachian State passing offense",
        "The analyst calls the sack a coverage sack, says the rush arrived, and notes no receiver was open.",
        "A one-play coverage/pressure mechanism; it may overlap with structured sack data.",
        "jmu_coverage_sack"),
    ("20261023", 105): r("not_game_content", "commercial", "none", "off_game", "no", "no", "none", "",
        "Team merchandise advertisement."),
    ("20261023", 119): r("observation", "game_management", "analyst_opinion", "forward_looking", "yes", "no",
        "Appalachian State offense and quarterback (name uncertain)",
        "The analyst recommends low-risk second- and third-down calls and smart quarterback decisions while the game is within one score.",
        "Situational recommendation, not a persistent tactical mismatch."),

    ("20261024", 1251): r("not_game_content", "commercial", "none", "off_game", "no", "no", "none", "",
        "Prescription-drug advertisement."),
    ("20261025", 71): r("observation", "performance_pattern", "reported_fact", "historical_context", "yes", "no",
        "Oklahoma State offense (role-level inference)",
        "The commentator says red-zone decisions hurt the team in earlier games against Tulsa and Houston.",
        "Historical pattern, not an injury; no current drive state is described.",
        "okst_red_zone_history"),
    ("20261025", 286): r("not_game_content", "commercial", "none", "off_game", "no", "no", "none", "",
        "Financial and restaurant advertisements."),
    ("20261025", 293): r("unreviewable_asr", "tactical_adjustment", "uncertain", "forward_looking", "unclear", "no",
        "Colorado offense/player Williams (attribution unclear)",
        "The text appears to recommend finding a hot hand and moving a receiver outside, but the sentence is damaged.",
        "Do not extract a team/player feature from the garbled clause."),
    ("20261025", 318): r("observation", "tactical_matchup", "mixed", "pattern", "yes", "yes",
        "Colorado defensive plan versus Oklahoma State pressure response",
        "The defensive coordinator planned to create early-down negative plays; Oklahoma State answered with pressure and perimeter throws against blitzes.",
        "Clear scheme/counter-mechanism with team roles named.", "colorado_okst_pressure_counter"),
    ("20261025", 384): r("context_only", "lineup", "reported_fact", "current_play", "no", "no",
        "Oklahoma State coach and Braden Nelson", "A coach facilities anecdote transitions into a player entering the game.",
        "No supported claim linking the anecdote to performance or availability."),
}


def observed_time(row: dict[str, Any]) -> dt.datetime | None:
    local = base.parse_ts(row.get("ts"))
    first_seen = base.parse_ts(row.get("publisher_ts")) if row.get("publisher_ts_source") == "first_seen" else None
    values = [x for x in (local, first_seen) if x is not None]
    return max(values) if values else None


def total_score(row: dict[str, Any]) -> int | None:
    score = row.get("score") or {}
    if score.get("away") is None or score.get("home") is None:
        return None
    return int(score["away"]) + int(score["home"])


def score_pair(row: dict[str, Any]) -> tuple[int, int] | None:
    score = row.get("score") or {}
    if score.get("away") is None or score.get("home") is None:
        return None
    return int(score["away"]), int(score["home"])


def classify_score_text(text: str) -> str:
    """Conservative play-text class; returns unknown instead of inferring a score source."""
    value = str(text or "").lower()
    if re.search(r"\b(extra[- ]point|point after touchdown|(?:2|two)[- ]point conversion|2\s*pt(?:\s+conversion)?|pat\s+(?:is\s+)?good|conversion (?:is )?good)\b", value):
        return "try"
    if "safety" in value:
        return "defense_or_special"
    if re.search(r"\b(field goal|fg)\b", value) and "good" in value:
        return "unknown" if "blocked" in value else "offense_field_goal"
    if "touchdown" in value:
        if re.search(r"\b(intercept\w*|pick[- ]?six|fumble|recover\w*|return\w*|kickoff|punt|blocked|safety|defensive)\b", value):
            return "defense_or_special"
        if re.search(r"\b(pass|rush|run|scrambl|sneak)\b", value):
            return "offense_touchdown"
        return "unknown"
    if re.search(r"\b(intercept\w*|pick[- ]?six|fumble.{0,80}recover\w*|recover\w*.{0,80}fumble|punt return|kickoff return|blocked.{0,80}return|returned for)\b", value):
        return "defense_or_special"
    return "unknown"


def annotate_score_changes(rows: list[dict[str, Any]]) -> None:
    previous: tuple[int, int] | None = None
    for row in rows:
        pair = score_pair(row)
        if pair is None:
            row["_score_delta_away"] = row["_score_delta_home"] = None
        elif previous is None:
            row["_score_delta_away"] = row["_score_delta_home"] = None
        else:
            row["_score_delta_away"] = pair[0] - previous[0]
            row["_score_delta_home"] = pair[1] - previous[1]
        row["_score_text_class"] = classify_score_text(row.get("text", ""))
        previous = pair or previous


def infer_team_sides(rows: list[dict[str, Any]]) -> tuple[dict[str, int], dict[str, Any]]:
    """Map possession UUIDs to away/home from explicit offensive score plays only."""
    ids = {((r.get("context") or {}).get("situation") or {}).get("possession_team_id") for r in rows}
    ids.discard(None)
    votes: dict[str, collections.Counter[int]] = collections.defaultdict(collections.Counter)
    for row in rows:
        if row.get("_score_text_class") not in ("offense_touchdown", "offense_field_goal"):
            continue
        away_delta, home_delta = row.get("_score_delta_away"), row.get("_score_delta_home")
        changed = [side for side, delta in ((0, away_delta), (1, home_delta)) if delta is not None and delta > 0]
        team_id = ((row.get("context") or {}).get("situation") or {}).get("possession_team_id")
        if team_id and len(changed) == 1:
            votes[team_id][changed[0]] += 1

    mapping: dict[str, int] = {}
    conflict_ids = []
    for team_id in ids:
        side_votes = votes.get(team_id, collections.Counter())
        if len(side_votes) == 1:
            mapping[team_id] = next(iter(side_votes))
        elif len(side_votes) > 1:
            conflict_ids.append(team_id)
    method = "observed"
    if len(ids) == 2 and len(mapping) == 1 and not conflict_ids:
        remaining = ids - set(mapping)
        mapping[next(iter(remaining))] = 1 - next(iter(mapping.values()))
        method = "one_side_inferred_by_elimination"
    diagnostics = {
        "non_null_possession_team_ids": len(ids),
        "team_ids_with_offensive_score_votes": len(votes),
        "conflicting_team_ids": len(conflict_ids),
        "team_side_map_method": method if len(mapping) == len(ids) else "unresolved",
        "team_side_map_resolved": len(mapping) == len(ids) and not conflict_ids,
        "team_side_votes": {team_id: dict(side_votes) for team_id, side_votes in votes.items()},
    }
    return mapping, diagnostics


def is_offensive_snap(row: dict[str, Any]) -> bool:
    text = str(row.get("text") or "").lower()
    if re.search(r"\b(intercepted|interception|pick[- ]?six|fumble.*recover|recover.*fumble|punt return|kickoff return|returned for)\b", text):
        return False
    return bool(re.search(r"\b(pass|rush|run|sack|kneel|spike|field goal|punt)\b", text))


def margin_bucket(diff_for_possession: int | None) -> str:
    if diff_for_possession is None:
        return "unknown"
    if diff_for_possession <= -8:
        return "trailing_8_plus"
    if diff_for_possession < 0:
        return "trailing_1_7"
    if diff_for_possession == 0:
        return "tied"
    if diff_for_possession < 8:
        return "leading_1_7"
    return "leading_8_plus"


def field_bucket(yardline: Any) -> str:
    try:
        yards = float(yardline)
    except (TypeError, ValueError):
        return "unknown"
    return "red_zone" if yards <= 20 else ("opponent_half" if yards <= 50 else "own_half")


def distance_bucket(distance: Any) -> str:
    try:
        yards = float(distance)
    except (TypeError, ValueError):
        return "unknown"
    if yards <= 3:
        return "1_3"
    if yards <= 6:
        return "4_6"
    if yards <= 10:
        return "7_10"
    return "11_plus"


def state_key_from_row(row: dict[str, Any], team_side_map: dict[str, int]) -> str:
    context = row.get("context") or {}
    situation = context.get("situation") or {}
    team_id = situation.get("possession_team_id")
    side = team_side_map.get(team_id)
    score = row.get("score") or {}
    offense_score = score.get("away") if side == 0 else score.get("home")
    defense_score = score.get("home") if side == 0 else score.get("away")
    diff = (int(offense_score) - int(defense_score)
            if offense_score is not None and defense_score is not None else None)
    margin = margin_bucket(diff)
    down = situation.get("down")
    down_bucket = "goal_to_go" if situation.get("goal_to_go") else (str(down) if down is not None else "unknown")
    return "|".join((str(context.get("quarter")), str(team_id), margin,
                     field_bucket(situation.get("yardline")), down_bucket,
                     distance_bucket(situation.get("yfd"))))


def load_scoreboard_snapshots() -> list[dict[str, Any]]:
    if not PICKS_DB.exists():
        return []
    conn = sqlite3.connect(f"file:{PICKS_DB}?mode=ro", uri=True)
    try:
        rows = conn.execute(
            "SELECT game_date, game_id, payload, state, fetched_at "
            "FROM scoreboard_snapshots WHERE league='ncaaf' ORDER BY fetched_at"
        ).fetchall()
    finally:
        conn.close()
    return [{"game_date": day, "game_id": gid, "payload": json.loads(payload),
             "state": state, "fetched_at": fetched} for day, gid, payload, state, fetched in rows]


def normalize_team_name(value: str) -> str:
    value = unicodedata.normalize("NFKD", str(value or "").casefold())
    value = "".join(char for char in value if not unicodedata.combining(char))
    value = value.replace("hawai'i", "hawaii").replace("st.", "state")
    value = re.sub(r"[^a-z0-9]+", " ", value).strip()
    mascot_suffixes = (
        "rainbow warriors", "green wave", "horned frogs", "fighting illini", "fighting irish",
        "blue devils", "yellow jackets", "red raiders", "thundering herd", "wolf pack",
        "golden flashes", "golden eagles", "sun devils", "nittany lions", "golden gophers",
        "mountaineers", "commodores", "bearkats", "roadrunners", "blue hens", "red wolves",
        "bobcats", "wildcats", "tigers", "bears", "dukes", "owls", "eagles", "bulls",
        "rebels", "cardinals", "cowboys", "buffaloes", "cougars", "spartans", "huskies",
        "raiders", "trojans", "utes", "seminoles", "hurricanes", "aggies", "miners",
        "panthers", "falcons", "rams", "beavers", "broncos", "pirates", "jayhawks",
        "volunteers", "gators", "longhorns", "crimson tide", "razorbacks", "redhawks",
        "chippewas", "monarchs", "zips", "wildcats", "hawks", "hoosiers", "badgers",
    )
    for suffix in sorted(mascot_suffixes, key=len, reverse=True):
        if value.endswith(" " + suffix):
            value = value[:-(len(suffix) + 1)]
            break
    aliases = {
        "appalachian state": "app state", "appalachian": "app state",
        "florida state": "florida state", "georgia state": "georgia state",
        "kansas state": "kansas state", "oklahoma state": "oklahoma state",
        "louisiana state": "lsu", "tcu": "texas christian", "unc": "north carolina",
        "usc": "southern california", "penn state": "penn state",
    }
    return aliases.get(value, value)


def teams_match(left: str, right: str) -> bool:
    a, b = normalize_team_name(left), normalize_team_name(right)
    return bool(a and b and (a == b or a.startswith(b + " ") or b.startswith(a + " ")))


def scoreboard_result(game_name: str, snapshots: list[dict[str, Any]]) -> dict[str, Any] | None:
    away, separator, home = str(game_name or "").partition(" at ")
    if not separator:
        return None
    matches = []
    for record in snapshots:
        payload = record["payload"]
        away_name = ((payload.get("away") or {}).get("name") or "")
        home_name = ((payload.get("home") or {}).get("name") or "")
        if teams_match(away, away_name) and teams_match(home, home_name):
            matches.append(record)
    finals = [record for record in matches if record.get("state") == "post" or
              (record["payload"].get("status_detail") or "").lower().startswith("final")]
    return sorted(finals or matches, key=lambda record: record.get("fetched_at") or "")[-1] if (finals or matches) else None


def assigned_possession(rows: list[dict[str, Any]]) -> tuple[list[str | None], list[bool]]:
    values = [((row.get("context") or {}).get("situation") or {}).get("possession_team_id") for row in rows]
    resolved = list(values)
    imputed = [False] * len(rows)
    for i, value in enumerate(values):
        if value:
            continue
        prior = next((values[j] for j in range(i - 1, -1, -1) if values[j]), None)
        following = next((values[j] for j in range(i + 1, len(values)) if values[j]), None)
        resolved[i] = prior or following
        imputed[i] = resolved[i] is not None
    return resolved, imputed


def build_segments(rows: list[dict[str, Any]], team_side_map: dict[str, int],
                   side_map_resolved: bool) -> list[dict[str, Any]]:
    rows = sorted(rows, key=lambda x: (observed_time(x) or dt.datetime.max.replace(tzinfo=dt.timezone.utc), x.get("play_identity") or ""))
    possession, imputed = assigned_possession(rows)
    segments: list[dict[str, Any]] = []
    for i, row in enumerate(rows):
        team = possession[i]
        if not segments or team != segments[-1]["possession_team_id"]:
            segments.append({
                "rows": [], "possession_team_id": team,
                "first_record_ts": observed_time(row), "start_ts": None,
                "end_ts": observed_time(row), "contains_imputed_possession": False,
                "score_delta": None, "any_team_scored": False, "offense_scored": False,
                "scoring_complete": False, "offense_outcome_known": False,
                "score_events": [], "unknown_score_change_count": 0,
                "negative_score_change": False,
            })
        segment = segments[-1]
        segment["rows"].append(row)
        segment["end_ts"] = observed_time(row)
        segment["contains_imputed_possession"] |= imputed[i]

    for i, segment in enumerate(segments):
        first_index = sum(len(s["rows"]) for s in segments[:i])
        previous_pair = score_pair(rows[first_index - 1]) if first_index > 0 else None
        if first_index == 0 and score_pair(segment["rows"][0]) == (0, 0):
            previous_pair = (0, 0)
        previous_score = sum(previous_pair) if previous_pair is not None else None
        last_score = total_score(segment["rows"][-1])
        segment["score_before_pair"] = previous_pair
        segment["score_after_pair"] = score_pair(segment["rows"][-1])
        if last_score is not None and previous_score is not None:
            segment["score_delta"] = last_score - previous_score
            segment["scoring_complete"] = segment["score_delta"] >= 0
            segment["any_team_scored"] = segment["score_delta"] > 0
        segment["complete"] = i < len(segments) - 1
        if i == len(segments) - 1:
            last = segment["rows"][-1]
            clock = str(last.get("clock") or "")
            text = str(last.get("text") or "").lower()
            segment["complete"] = (
                "end game" in text or "end of game" in text or
                bool(re.search(r"Q[45]\s+0{1,2}:00", clock))
            )
        segment["scoring_complete"] &= segment["complete"]
        segment["offensive_rows"] = [row for row in segment["rows"] if is_offensive_snap(row)]
        segment["has_offensive_snap"] = bool(segment["offensive_rows"])
        state_row = segment["offensive_rows"][0] if segment["offensive_rows"] else segment["rows"][0]
        segment["start_ts"] = observed_time(segment["offensive_rows"][0]) if segment["offensive_rows"] else None
        segment["state_row"] = state_row
        score_events_known = True
        offense_scored = False
        for row in segment["rows"]:
            away_delta = row.get("_score_delta_away")
            home_delta = row.get("_score_delta_home")
            changed_sides = [side for side, delta in ((0, away_delta), (1, home_delta))
                             if delta is not None and delta > 0]
            negative_change = any(delta is not None and delta < 0 for delta in (away_delta, home_delta))
            if negative_change:
                score_events_known = False
                segment["negative_score_change"] = True
            if not changed_sides:
                continue
            category = row.get("_score_text_class")
            team_id = ((row.get("context") or {}).get("situation") or {}).get("possession_team_id")
            mapped_side = team_side_map.get(team_id)
            segment["score_events"].append({
                "class": category, "away_delta": away_delta, "home_delta": home_delta,
                "possession_team_id": team_id,
                "mapped_possession_side": "away" if mapped_side == 0 else ("home" if mapped_side == 1 else "unknown"),
                "play_identity": row.get("play_identity", ""),
                "play_text": row.get("text", ""),
            })
            if len(changed_sides) != 1:
                score_events_known = False
            elif category in ("offense_touchdown", "offense_field_goal"):
                if mapped_side is None or mapped_side != changed_sides[0]:
                    score_events_known = False
                else:
                    offense_scored = True
            elif category == "try":
                # A return on a conversion attempt can award the defense two points;
                # that is a known non-offensive score, not an ambiguous offense score.
                if mapped_side is None:
                    score_events_known = False
            elif category not in ("defense_or_special",):
                score_events_known = False
                segment["unknown_score_change_count"] += 1

        team_id = segment["possession_team_id"]
        offense_side = team_side_map.get(team_id)
        segment["offense_scored"] = offense_scored
        segment["offense_side"] = offense_side
        segment["offense_outcome_known"] = bool(
            segment["complete"] and segment["scoring_complete"] and
            segment["has_offensive_snap"] and not segment["contains_imputed_possession"] and
            side_map_resolved and offense_side is not None and score_events_known
        )
        exclusion_reasons = []
        if not segment["complete"]:
            exclusion_reasons.append("incomplete_segment_boundary")
        if not segment["scoring_complete"]:
            exclusion_reasons.append("missing_or_decreasing_score_total")
        if not segment["has_offensive_snap"]:
            exclusion_reasons.append("no_offensive_snap_detected")
        if segment["contains_imputed_possession"]:
            exclusion_reasons.append("possession_id_imputed")
        if not side_map_resolved or offense_side is None:
            exclusion_reasons.append("possession_side_unresolved")
        if not score_events_known:
            exclusion_reasons.append("ambiguous_score_change_or_side")
        segment["outcome_exclusion_reasons"] = exclusion_reasons

        first = state_row
        situation = ((first.get("context") or {}).get("situation") or {})
        score = first.get("score") or {}
        offense_score = score.get("away") if offense_side == 0 else score.get("home")
        defense_score = score.get("home") if offense_side == 0 else score.get("away")
        diff = (int(offense_score) - int(defense_score)
                if offense_score is not None and defense_score is not None else None)
        score_bucket = margin_bucket(diff)
        down = situation.get("down")
        down_bucket = "goal_to_go" if situation.get("goal_to_go") else (str(down) if down is not None else "unknown")
        quarter = (first.get("context") or {}).get("quarter")
        position_bucket = field_bucket(situation.get("yardline"))
        distance_state_bucket = distance_bucket(situation.get("yfd"))
        segment["state_key"] = state_key_from_row(first, team_side_map)
        segment["state"] = {
            "quarter": quarter, "clock": first.get("clock"),
            "possession_team_id": team_id, "possession_side": offense_side,
            "score_away": score.get("away"), "score_home": score.get("home"),
            "score_margin_for_possession": diff, "score_margin_bucket": score_bucket,
            "down": situation.get("down"), "distance": situation.get("yfd"),
            "distance_bucket": distance_state_bucket,
            "yardline": situation.get("yardline"), "field_position_bucket": position_bucket,
            "goal_to_go": situation.get("goal_to_go"),
        }
    return segments


def ticker_label(ticker: str, labels: set[str]) -> str | None:
    match = re.search(r"-26[A-Z]{3}\d{2}([A-Z0-9]+)$", ticker)
    if not match:
        return None
    suffix = match.group(1)
    for label in labels:
        away, home = label.split(" @ ", 1)
        if suffix == away + home:
            return label
    return None


def write_csv(path: pathlib.Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    if not PLAY_FILES:
        print("No local KALSHI_PLAYS files through 2026-10-27 found", file=sys.stderr)
        return 2
    raw_by_ticker: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    raw_count = 0
    source_counts: collections.Counter[str] = collections.Counter()
    for path in PLAY_FILES:
        for line_no, line in enumerate(path.open(encoding="utf-8"), 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("sport") != "ncaaf" or row.get("type") != "play":
                continue
            row["_file"] = str(path.relative_to(ROOT))
            row["_line"] = line_no
            row["_observed_ts"] = observed_time(row)
            raw_by_ticker[str(row.get("market_event_ticker") or "")].append(row)
            raw_count += 1
            source_counts[str(row.get("publisher_ts_source") or "none")] += 1

    # The feed can append the same stable play to adjacent daily files. Keep its earliest
    # locally observable version. Count changes to key event fields separately.
    unique_by_ticker: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    duplicate_rows = 0
    conflicting_identity_groups = 0
    duplicate_groups = 0
    duplicate_conflicts: list[dict[str, Any]] = []
    duplicate_field_counts: collections.Counter[str] = collections.Counter()
    for ticker, rows in raw_by_ticker.items():
        grouped: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
        for row in rows:
            ident = str(row.get("play_identity") or f"fallback:{row.get('ts')}:{row.get('text')}")
            grouped[ident].append(row)
        for copies in grouped.values():
            copies.sort(key=lambda x: x.get("_observed_ts") or dt.datetime.max.replace(tzinfo=dt.timezone.utc))
            canonical = copies[0]
            if len(copies) > 1:
                duplicate_groups += 1
                duplicate_rows += len(copies) - 1
                fields = ("game", "text", "score", "clock", "context")
                fingerprints = {json.dumps({k: c.get(k) for k in fields}, sort_keys=True) for c in copies}
                changed_fields = [field for field in fields
                                  if len({json.dumps(c.get(field), sort_keys=True) for c in copies}) > 1]
                if len(fingerprints) > 1:
                    conflicting_identity_groups += 1
                    duplicate_conflicts.append({"ticker": ticker, "play_identity": ident,
                                                "changed_fields": changed_fields})
                    duplicate_field_counts.update(changed_fields)
            unique_by_ticker[ticker].append(canonical)
    for ticker in unique_by_ticker:
        unique_by_ticker[ticker].sort(key=lambda x: (x.get("_observed_ts") or dt.datetime.max.replace(tzinfo=dt.timezone.utc), x.get("play_identity") or ""))

    all_ncaaf_rows = []
    for path in base.archive_files("COMMENTARY"):
        all_ncaaf_rows.extend(row for row in base.load_jsonl(path) if row.get("sport") == "ncaaf")
    labels_in_archive = {
        str(row.get("game")) for row in all_ncaaf_rows
        if row.get("game") and " @ " in str(row.get("game"))
        and "unidentified" not in str(row.get("game")).lower()
    }

    # Direct exact ticker suffix crosswalk only. This avoids silently repairing aliases.
    crosswalk: dict[str, str] = {}
    for ticker in unique_by_ticker:
        label = ticker_label(ticker, labels_in_archive)
        if label:
            if label in crosswalk:
                raise ValueError(f"Multiple event tickers map to {label}")
            crosswalk[label] = ticker

    commentary_counts: collections.Counter[str] = collections.Counter()
    commentary: dict[tuple[str, int], dict[str, Any]] = {}
    for path in base.archive_files("COMMENTARY"):
        for row in base.load_jsonl(path):
            if row.get("sport") != "ncaaf":
                continue
            label = row.get("game")
            if label in crosswalk:
                commentary_counts[label] += 1
                date = pathlib.Path(row["_file"]).stem.rsplit("_", 1)[-1]
                commentary[(date, row["_line"])] = row

    game_summaries = []
    team_side_audit_rows = []
    game_result_audit_rows = []
    segment_dataset_rows = []
    segments_by_ticker: dict[str, list[dict[str, Any]]] = {}
    play_rows_by_ticker: dict[str, list[dict[str, Any]]] = {}
    scoreboard_snapshots = load_scoreboard_snapshots()
    side_map_summary = collections.Counter()
    all_ticker_games = len(unique_by_ticker)
    for label, ticker in sorted(crosswalk.items()):
        rows = unique_by_ticker[ticker]
        annotate_score_changes(rows)
        team_side_map, side_map_diagnostics = infer_team_sides(rows)
        side_map_summary[side_map_diagnostics["team_side_map_method"]] += 1
        segments = build_segments(rows, team_side_map, side_map_diagnostics["team_side_map_resolved"])
        segments_by_ticker[ticker] = segments
        play_rows_by_ticker[ticker] = rows
        for segment_number, segment in enumerate(segments, 1):
            state = segment["state"]
            before = segment.get("score_before_pair")
            after = segment.get("score_after_pair")
            side = segment.get("offense_side")
            first_play = segment["rows"][0]
            first_offensive = segment["state_row"]
            segment_dataset_rows.append({
                "archive_type": "kalshi_reconstructed_possession_segment",
                "commentary_game_label": label, "market_event_ticker": ticker,
                "kalshi_game_name": rows[0].get("game", "") if rows else "",
                "segment_number": segment_number,
                "possession_team_id": segment.get("possession_team_id", ""),
                "mapped_possession_side": "away" if side == 0 else ("home" if side == 1 else "unknown"),
                "team_side_map_method": side_map_diagnostics["team_side_map_method"],
                "first_record_timestamp": segment["first_record_ts"].isoformat() if segment["first_record_ts"] else "",
                "offensive_segment_start_timestamp": segment["start_ts"].isoformat() if segment["start_ts"] else "",
                "segment_end_timestamp": segment["end_ts"].isoformat() if segment["end_ts"] else "",
                "segment_complete": segment["complete"], "has_offensive_snap": segment["has_offensive_snap"],
                "contains_imputed_possession": segment["contains_imputed_possession"],
                "score_before_away": before[0] if before else "", "score_before_home": before[1] if before else "",
                "score_after_away": after[0] if after else "", "score_after_home": after[1] if after else "",
                "total_score_delta": segment["score_delta"] if segment["scoring_complete"] else "",
                "any_team_scored_diagnostic": segment["any_team_scored"] if segment["scoring_complete"] else "",
                "offense_outcome_known": segment["offense_outcome_known"],
                "offense_scored_target": segment["offense_scored"] if segment["offense_outcome_known"] else "",
                "outcome_exclusion_reasons": ";".join(segment["outcome_exclusion_reasons"]),
                "score_event_classes": ";".join(str(event["class"]) for event in segment["score_events"]),
                "score_event_evidence_json": json.dumps(segment["score_events"], ensure_ascii=False),
                "score_change_events_with_unclassified_text": segment["unknown_score_change_count"],
                "quarter_at_first_offensive_snap": state.get("quarter", ""),
                "clock_at_first_offensive_snap": state.get("clock", ""),
                "score_margin_for_possession": state.get("score_margin_for_possession", ""),
                "score_margin_bucket_for_possession": state.get("score_margin_bucket", ""),
                "field_position_bucket": state.get("field_position_bucket", ""),
                "down": state.get("down", ""), "distance": state.get("distance", ""),
                "distance_bucket": state.get("distance_bucket", ""),
                "yardline": state.get("yardline", ""), "goal_to_go": state.get("goal_to_go", ""),
                "first_play_identity": first_play.get("play_identity", ""),
                "first_play_text": first_play.get("text", ""),
                "first_offensive_play_identity": first_offensive.get("play_identity", ""),
                "first_offensive_play_text": first_offensive.get("text", ""),
                "segment_play_count": len(segment["rows"]),
            })
        observed = [row["_observed_ts"] for row in rows if row.get("_observed_ts")]
        comment_rows = [row for row in all_ncaaf_rows if row.get("game") == label]
        inside = 0
        anchored = 0
        for row in comment_rows:
            stamp = base.parse_ts(row.get("ts"))
            if not stamp or not observed or not (min(observed) <= stamp <= max(observed)):
                continue
            inside += 1
            prior = [p for p in rows if p.get("_observed_ts") and p["_observed_ts"] <= stamp]
            if prior:
                last = max(prior, key=lambda p: p["_observed_ts"])
                age = (stamp - last["_observed_ts"]).total_seconds()
                possession = ((last.get("context") or {}).get("situation") or {}).get("possession_team_id")
                if age <= MAX_ANCHOR_AGE_SECONDS and possession:
                    anchored += 1
        game = rows[0].get("game", "") if rows else ""
        first_clock = rows[0].get("clock", "") if rows else ""
        last_clock = rows[-1].get("clock", "") if rows else ""
        known_offense_segments = [s for s in segments if s["offense_outcome_known"]]
        game_summaries.append({
            "commentary_game_label": label, "market_event_ticker": ticker,
            "kalshi_game_name": game, "commentary_rows": len(comment_rows),
            "raw_play_rows": len(raw_by_ticker[ticker]), "deduplicated_play_rows": len(rows),
            "reconstructed_possession_segments": len(segments),
            "completed_segments_with_known_score": sum(s["complete"] and s["scoring_complete"] for s in segments),
            "any_team_scored_segments": sum(s["complete"] and s["scoring_complete"] and s["any_team_scored"] for s in segments),
            "offense_labeled_segments": len(known_offense_segments),
            "offense_scored_segments": sum(s["offense_scored"] for s in known_offense_segments),
            "segments_with_unknown_offense_outcome": sum(s["complete"] and not s["offense_outcome_known"] for s in segments),
            "segments_with_imputed_possession": sum(s["contains_imputed_possession"] for s in segments),
            "team_side_map_method": side_map_diagnostics["team_side_map_method"],
            "team_side_map_resolved": side_map_diagnostics["team_side_map_resolved"],
            "commentary_rows_inside_first_seen_play_interval": inside,
            "rows_with_prior_possession_anchor_within_180s": anchored,
            "first_play_clock": first_clock, "last_play_clock": last_clock,
            "first_observed_play": min(observed).isoformat() if observed else "",
            "last_observed_play": max(observed).isoformat() if observed else "",
        })
        game = rows[0].get("game", "") if rows else ""
        for team_id, side in sorted(team_side_map.items()):
            side_votes = side_map_diagnostics["team_side_votes"].get(team_id, {})
            team_side_audit_rows.append({
                "commentary_game_label": label, "market_event_ticker": ticker,
                "kalshi_game_name": game, "possession_team_id": team_id,
                "mapped_side": "away" if side == 0 else "home",
                "mapping_method": side_map_diagnostics["team_side_map_method"],
                "votes_away": side_votes.get(0, 0), "votes_home": side_votes.get(1, 0),
            })
        last_score = score_pair(rows[-1]) if rows else None
        result = scoreboard_result(game, scoreboard_snapshots)
        result_payload = result["payload"] if result else {}
        scoreboard_away = (result_payload.get("away") or {}).get("score")
        scoreboard_home = (result_payload.get("home") or {}).get("score")
        compared = bool(last_score and scoreboard_away is not None and scoreboard_home is not None)
        matches_result = bool(compared and last_score == (int(scoreboard_away), int(scoreboard_home)))
        game_result_audit_rows.append({
            "commentary_game_label": label, "market_event_ticker": ticker,
            "kalshi_game_name": game, "play_archive_final_away": last_score[0] if last_score else "",
            "play_archive_final_home": last_score[1] if last_score else "",
            "scoreboard_game_date": result.get("game_date", "") if result else "",
            "scoreboard_game_id": result.get("game_id", "") if result else "",
            "scoreboard_final_away": scoreboard_away if scoreboard_away is not None else "",
            "scoreboard_final_home": scoreboard_home if scoreboard_home is not None else "",
            "result_comparison": "match" if matches_result else ("mismatch" if compared else "no_final_snapshot_match"),
            "scoreboard_fetched_at": result.get("fetched_at", "") if result else "",
        })
    write_csv(HERE / "kalshi_game_overlap.csv", game_summaries)
    write_csv(HERE / "kalshi_team_side_map.csv", team_side_audit_rows)
    write_csv(HERE / "kalshi_game_result_audit.csv", game_result_audit_rows)
    write_csv(HERE / "kalshi_reconstructed_possession_segments.csv", segment_dataset_rows)

    selected = {}
    for date, line_numbers in SAMPLE_IDS.items():
        for row in base.load_jsonl(ORDERFLOW / f"COMMENTARY_{date}.jsonl"):
            if row["_line"] in line_numbers:
                selected[(date, row["_line"])] = row
    if set(selected) != set(REVIEWS):
        missing_annotations = sorted(set(selected) - set(REVIEWS))
        missing_samples = sorted(set(REVIEWS) - set(selected))
        raise ValueError(f"Sample/annotation mismatch; missing annotations={missing_annotations}; extra={missing_samples}")

    reviewed = []
    selected_game_labels = set()
    for key in sorted(selected):
        date, line_no = key
        row = selected[key]
        label = str(row.get("game") or "")
        if label not in crosswalk:
            raise ValueError(f"Sample row has no exact ticker crosswalk: {key} {label}")
        ticker = crosswalk[label]
        text = str(row.get("text") or "")
        retrieval = [name for name, rx in base.CAT_PATTERNS.items() if rx.search(text)]
        manual = REVIEWS[key]
        selected_game_labels.add(label)
        reviewed.append({
            "sample_id": f"{date}:{line_no}", "source_file": row["_file"],
            "source_line": line_no, "sport": "ncaaf", "source_timestamp": row.get("ts", ""),
            "audio_start_timestamp": row.get("audio_start_ts", ""),
            "audio_end_timestamp": row.get("audio_end_ts", ""),
            "clip_id": row.get("clip_id", ""), "clip_seconds": row.get("seconds", ""),
            "source": row.get("source", ""), "game_label": label,
            "kalshi_game_name": unique_by_ticker[ticker][0].get("game", ""),
            "market_event_ticker": ticker,
            "retrieval_strata": ";".join(retrieval) if retrieval else "keyword_negative_control",
            "supporting_quote_exact": text,
            "transcript_text_exact": text, **manual,
        })
    write_csv(HERE / "kalshi_reviewed_observations.csv", reviewed)

    # Align only reviewed, feature-eligible observations. The `ts` field is a receipt-time
    # proxy; audio edges are absent in this archive. The target possession must begin strictly
    # after the delayed cutoff and must have a complete possession boundary and score label.
    alignment_rows = []
    summaries = []
    signal_by_lag: dict[int, list[dict[str, Any]]] = {}
    control_by_lag: dict[int, list[dict[str, Any]]] = {}
    for lag in DELAY_SECONDS:
        signals, controls = [], []
        for item in reviewed:
            label = item["game_label"]
            ticker = item["market_event_ticker"]
            plays = play_rows_by_ticker[ticker]
            segments = segments_by_ticker[ticker]
            stamp = base.parse_ts(item["source_timestamp"])
            cutoff = stamp + dt.timedelta(seconds=lag) if stamp else None
            observed = [p["_observed_ts"] for p in plays if p.get("_observed_ts")]
            inside = bool(cutoff and observed and min(observed) <= cutoff <= max(observed))
            previous = [p for p in plays if cutoff and p.get("_observed_ts") and p["_observed_ts"] <= cutoff]
            anchor = max(previous, key=lambda p: p["_observed_ts"]) if previous else None
            anchor_age = (cutoff - anchor["_observed_ts"]).total_seconds() if cutoff and anchor else None
            anchor_possession = ((anchor.get("context") or {}).get("situation") or {}).get("possession_team_id") if anchor else None
            anchor_valid = bool(anchor and anchor_possession and anchor_age is not None and anchor_age <= MAX_ANCHOR_AGE_SECONDS)
            anchor_state_key = state_key_from_row(anchor, team_side_map) if anchor else ""
            eligible_segments = [s for s in segments if s["start_ts"] and cutoff and s["start_ts"] > cutoff
                                 and s["offense_outcome_known"]]
            target = min(eligible_segments, key=lambda s: s["start_ts"]) if eligible_segments else None
            status = "aligned"
            if not inside:
                status = "outside_play_archive_interval"
            elif not anchor_valid:
                status = "stale_or_missing_possession_anchor"
            elif target is None:
                status = "no_later_complete_possession"
            state = target["state"] if target else {}
            out = {
                "sample_id": item["sample_id"], "sport": "ncaaf", "game_label": label,
                "market_event_ticker": ticker, "review_status": item["review_status"],
                "claim_category": item["claim_category"], "feature_eligible": item["feature_eligible"],
                "causal_mechanism": item["causal_mechanism"], "episode_id": item["episode_id"],
                "lag_seconds": lag, "cutoff_timestamp_proxy": cutoff.isoformat() if cutoff else "",
                "alignment_status": status, "anchor_age_seconds": round(anchor_age, 3) if anchor_age is not None else "",
                "anchor_clock": anchor.get("clock", "") if anchor else "",
                "anchor_quarter": (anchor.get("context") or {}).get("quarter", "") if anchor else "",
                "anchor_possession_team_id": anchor_possession or "",
                "anchor_state_key": anchor_state_key,
                "anchor_score_away": (anchor.get("score") or {}).get("away", "") if anchor else "",
                "anchor_score_home": (anchor.get("score") or {}).get("home", "") if anchor else "",
                "anchor_down": (((anchor.get("context") or {}).get("situation") or {}).get("down", "")) if anchor else "",
                "anchor_distance": (((anchor.get("context") or {}).get("situation") or {}).get("yfd", "")) if anchor else "",
                "anchor_play_text": anchor.get("text", "") if anchor else "",
                "target_possession_segment": (str(target["possession_team_id"]) + ":" + target["start_ts"].isoformat()) if target else "",
                "target_possession_start": target["start_ts"].isoformat() if target and target["start_ts"] else "",
                "target_possession_team_id": target["possession_team_id"] if target else "",
                "target_drive_complete": target["complete"] if target else "",
                "target_score_delta": target["score_delta"] if target else "",
                "target_offense_scored": int(target["offense_scored"]) if target else "",
                "target_any_team_scored": int(target["any_team_scored"]) if target else "",
                "target_quarter": state.get("quarter", ""), "target_clock": state.get("clock", ""),
                "target_score_away": state.get("score_away", ""), "target_score_home": state.get("score_home", ""),
                "target_down": state.get("down", ""), "target_distance": state.get("distance", ""),
                "target_yardline": state.get("yardline", ""),
            }
            alignment_rows.append(out)
            if status != "aligned" or not target:
                continue
            event = {**out, "_state_key": anchor_state_key}
            if item["feature_eligible"] == "yes":
                signals.append(event)
            elif item["retrieval_strata"] == "keyword_negative_control" and item["review_status"] in ("event_only", "context_only"):
                controls.append(event)

        def unique_targets(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
            out, seen_episodes, seen_targets = [], set(), set()
            for event in sorted(events, key=lambda e: (e["game_label"], e["target_possession_start"], e["sample_id"])):
                episode_key = (event["market_event_ticker"], event["episode_id"] or event["sample_id"])
                target_key = (event["market_event_ticker"], event["target_possession_segment"])
                if episode_key in seen_episodes or target_key in seen_targets:
                    continue
                seen_episodes.add(episode_key)
                seen_targets.add(target_key)
                out.append(event)
            return out

        signals = unique_targets(signals)
        controls = unique_targets(controls)
        signal_by_lag[lag] = signals
        control_by_lag[lag] = controls
        n = len(signals)
        scored = sum(int(x["target_offense_scored"]) for x in signals)
        low, high = base.wilson(scored, n)
        comparisons = []
        matched_control_segments: set[tuple[str, str]] = set()
        for event in signals:
            segments = segments_by_ticker[event["market_event_ticker"]]
            target_key = event["_state_key"]
            target_segment_id = event["target_possession_segment"]
            cutoff = base.parse_ts(event["cutoff_timestamp_proxy"])
            peers = [s for s in segments if s["start_ts"] and s["end_ts"] and cutoff
                     and s["end_ts"] <= cutoff and s["offense_outcome_known"]
                     and (str(s["possession_team_id"]) + ":" + s["start_ts"].isoformat()) != target_segment_id
                     and s["state_key"] == target_key]
            if peers:
                matched_control_segments.update((event["market_event_ticker"], str(s["possession_team_id"]) + ":" + s["start_ts"].isoformat()) for s in peers)
                comparisons.append(int(event["target_offense_scored"]) - sum(int(s["offense_scored"]) for s in peers) / len(peers))
        control_scored = 0
        for ticker, segment_id in matched_control_segments:
            seg = next(s for s in segments_by_ticker[ticker]
                       if s["start_ts"] and str(s["possession_team_id"]) + ":" + s["start_ts"].isoformat() == segment_id)
            control_scored += int(seg["offense_scored"])
        summaries.append({
            "lag_seconds": lag, "signal_unique_segments": n, "signal_offense_scored_segments": scored,
            "signal_offense_score_rate": scored / n if n else "",
            "signal_wilson_95_low": low if low is not None else "",
            "signal_wilson_95_high": high if high is not None else "",
            "state_matched_event_count": len(comparisons),
            "state_matched_control_segments": len(matched_control_segments),
            "state_matched_control_offense_scored": control_scored,
            "mean_event_minus_past_matched_offense_score_rate": sum(comparisons) / len(comparisons) if comparisons else "",
            "games_with_signal_events": ";".join(sorted({e["game_label"] for e in signals})),
            "keyword_negative_control_segments": len(controls),
            "keyword_negative_control_offense_scored": sum(int(x["target_offense_scored"]) for x in controls),
        })

    write_csv(HERE / "kalshi_event_alignment.csv", alignment_rows)
    write_csv(HERE / "kalshi_event_study_summary.csv", summaries)

    matched_rows = []
    for lag, events in signal_by_lag.items():
        for event in events:
            ticker = event["market_event_ticker"]
            target_id = event["target_possession_segment"]
            cutoff = base.parse_ts(event["cutoff_timestamp_proxy"])
            peers = [s for s in segments_by_ticker[ticker] if s["start_ts"] and s["end_ts"] and cutoff
                     and s["end_ts"] <= cutoff and s["offense_outcome_known"]
                     and (str(s["possession_team_id"]) + ":" + s["start_ts"].isoformat()) != target_id
                     and s["state_key"] == event["_state_key"]]
            matched_rows.append({
                "sample_id": event["sample_id"], "episode_id": event["episode_id"],
                "game_label": event["game_label"], "market_event_ticker": ticker,
                "lag_seconds": lag, "cutoff_timestamp_proxy": event["cutoff_timestamp_proxy"],
                "target_possession_segment": target_id, "target_offense_scored": event["target_offense_scored"],
                "state_match_key": event["_state_key"], "matched_control_possessions": len(peers),
                "matched_control_offense_scored": sum(int(s["offense_scored"]) for s in peers),
                "matched_control_offense_score_rate": sum(int(s["offense_scored"]) for s in peers) / len(peers) if peers else "",
                "event_minus_matched_offense_score_rate": (int(event["target_offense_scored"]) -
                    sum(int(s["offense_scored"]) for s in peers) / len(peers)) if peers else "",
            })
    write_csv(HERE / "kalshi_matched_event_study.csv", matched_rows)

    # Feed-level audit data.
    all_unique = [row for rows in unique_by_ticker.values() for row in rows]
    complete_timeline_games = 0
    for ticker, rows in unique_by_ticker.items():
        first_q = (rows[0].get("context") or {}).get("quarter") if rows else None
        last_q = (rows[-1].get("context") or {}).get("quarter") if rows else None
        if first_q == 1 and last_q is not None and int(last_q) >= 4:
            complete_timeline_games += 1
    unique_missing_possession = sum(
        not ((row.get("context") or {}).get("situation") or {}).get("possession_team_id") for row in all_unique)
    publisher_sources = collections.Counter(str(row.get("publisher_ts_source") or "none") for row in all_unique)
    mlb_notes = ""
    selected_counts = collections.Counter(row["review_status"] for row in reviewed)
    comment_unidentified = sum(not row.get("game") or "unidentified" in str(row.get("game")).lower() for row in all_ncaaf_rows)
    matched_comment_rows = sum(commentary_counts.values())
    matched_tickers = set(crosswalk.values())
    matched_duplicate_conflicts = [item for item in duplicate_conflicts if item["ticker"] in matched_tickers]
    matched_duplicate_field_counts: collections.Counter[str] = collections.Counter()
    for item in matched_duplicate_conflicts:
        matched_duplicate_field_counts.update(item["changed_fields"])
    commentary_files = base.archive_files("COMMENTARY")
    matched_play_rows = [row for ticker in matched_tickers for row in unique_by_ticker[ticker]]
    score_change_class_counts: collections.Counter[str] = collections.Counter()
    for row in matched_play_rows:
        deltas = (row.get("_score_delta_away"), row.get("_score_delta_home"))
        if any(delta is not None and delta > 0 for delta in deltas):
            score_change_class_counts[row.get("_score_text_class", "unknown")] += 1
        elif any(delta is not None and delta < 0 for delta in deltas):
            score_change_class_counts["negative_score_correction"] += 1
    scoreboard_comparison_counts = collections.Counter(row["result_comparison"] for row in game_result_audit_rows)
    manifest = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "play_files": [str(path.relative_to(ROOT)) for path in PLAY_FILES],
        "play_file_sha256": {str(path.relative_to(ROOT)): sha256(path) for path in PLAY_FILES},
        "commentary_files_hashed": [str(path.relative_to(ROOT)) for path in commentary_files],
        "commentary_file_sha256": {str(path.relative_to(ROOT)): sha256(path) for path in commentary_files},
        "raw_ncaaf_play_rows": raw_count,
        "unique_ncaaf_game_tickers": all_ticker_games,
        "deduplicated_play_rows": len(all_unique),
        "duplicate_rows_removed": duplicate_rows,
        "duplicate_identity_groups": duplicate_groups,
        "duplicate_identity_groups_with_changed_event_fields": conflicting_identity_groups,
        "duplicate_changed_field_group_counts": dict(duplicate_field_counts),
        "matched_duplicate_identity_groups_with_changed_event_fields": len(matched_duplicate_conflicts),
        "matched_duplicate_changed_field_group_counts": dict(matched_duplicate_field_counts),
        "matched_duplicate_identity_groups_with_score_changes": sum("score" in item["changed_fields"] for item in matched_duplicate_conflicts),
        "unique_rows_missing_possession_id": unique_missing_possession,
        "publisher_ts_source_counts_after_dedup": dict(publisher_sources),
        "unique_rows_with_publisher_ts": sum(bool(row.get("publisher_ts")) for row in all_unique),
        "games_starting_q1_and_reaching_q4_or_later": complete_timeline_games,
        "commentary_ncaaf_rows_in_current_files": len(all_ncaaf_rows),
        "commentary_ncaaf_unidentified_or_unlabeled_rows": comment_unidentified,
        "commentary_game_labels_with_exact_ticker_suffix_match": len(crosswalk),
        "exact_ticker_matched_commentary_rows": matched_comment_rows,
        "matched_kalshi_game_count": len(crosswalk),
        "reconstructed_possession_segment_count": sum(int(row["reconstructed_possession_segments"]) for row in game_summaries),
        "reconstructed_segment_dataset_rows": len(segment_dataset_rows),
        "offense_outcome_labeled_segment_count": sum(int(row["offense_labeled_segments"]) for row in game_summaries),
        "offense_scored_segment_count": sum(int(row["offense_scored_segments"]) for row in game_summaries),
        "any_team_scored_segment_count": sum(int(row["any_team_scored_segments"]) for row in game_summaries),
        "score_change_text_class_counts": dict(score_change_class_counts),
        "possession_team_side_mapping_by_game": dict(side_map_summary),
        "resolved_team_side_mapping_games": sum(row["team_side_map_resolved"] for row in game_summaries),
        "final_score_validation": dict(scoreboard_comparison_counts),
        "final_score_validation_note": "Local ESPN scoreboard snapshots exist for only a subset of matched Kalshi games; all compared final scores agree. Missing snapshots are not mismatches.",
        "review_sample_rows": len(reviewed), "review_sample_games": sorted(selected_game_labels),
        "review_sample_status_counts": dict(selected_counts),
        "review_sample_feature_eligible_rows": sum(x["feature_eligible"] == "yes" for x in reviewed),
        "delay_sensitivity_seconds": list(DELAY_SECONDS),
        "max_anchor_age_seconds": MAX_ANCHOR_AGE_SECONDS,
        "drive_definition": "Reconstructed contiguous possession_team_id segments, not CFBD official drives. The target is offense scores (offensive touchdown or good field goal by that segment's mapped possession team); defensive/special-teams scores are not counted as offense scoring. Segments with ambiguous score changes, unresolved possession-side mapping, imputed possession IDs, missing offensive snaps, or incomplete boundaries are excluded.",
        "control_match_state": "Same game and possession-team UUID, quarter, signed score-margin bucket (trailing/leading distinguished), field-position bucket, down, and distance bucket. Matched outcomes are from reconstructed segments completed by the commentary receipt-time cutoff, so no future control outcomes enter the comparison.",
        "superseded_result_warning": "The original Kalshi event study in the 2026-10-27 report used combined-score increase and is invalid for offense-specific scoring. This corrected script and its outputs supersede those Kalshi results; the CFBD results are unchanged.",
        "output_datasets": [
            "kalshi_reconstructed_possession_segments.csv",
            "kalshi_game_result_audit.csv",
            "kalshi_team_side_map.csv",
            "kalshi_event_alignment.csv",
            "kalshi_event_study_summary.csv",
            "kalshi_matched_event_study.csv",
        ],
        "timing_limit": "publisher_ts_source=first_seen is an ingest/first-seen proxy, not provider occurrence time; legacy commentary rows omit audio start/end and clip_id.",
        "modeling_decision": "No fitted model: the 36-row single-reviewer sample yields too few eligible signal episodes for chronological game-level holdout. Corrected descriptive event rates only; exact past-state controls exist for only one event at the 300-second delay.",
        "evidence_quote_policy": "supporting_quote_exact is copied verbatim from the exact source transcript row; ASR text is not proof the underlying speech was transcribed correctly.",
    }
    (HERE / "kalshi_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({"game_overlap": game_summaries, "manifest": manifest,
                      "event_study": summaries}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
