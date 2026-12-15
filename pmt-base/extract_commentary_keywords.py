#!/usr/bin/env python3
"""Categorize saved commentary and extract roster-backed player/team keywords.

Reads the daily agent-feed transcripts and the separate broadcast-alpha transcripts. Source files
are read-only. The output is JSONL metadata and keyword matches; transcript text is not copied.

    python3 extract_commentary_keywords.py
    python3 extract_commentary_keywords.py --output /tmp/commentary-keywords.jsonl
    python3 extract_commentary_keywords.py --no-broadcast

Names are matched against the local active-player roster and scoreboard names. A surname-only
match is emitted only when that surname is unique within the candidate roster and capitalized in
the transcript. Matches are research keywords, not verified identity labels; ASR errors and stale
rosters can cause misses.
"""

import argparse
import collections
import datetime as dt
import hashlib
import json
import pathlib
import re
import sqlite3
import sys
import tempfile
import unicodedata

try:
    from game_context import TEAM_ALIASES
except ImportError:
    TEAM_ALIASES = {}


HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
ORDERFLOW = DATA / "orderflow"
BROADCAST = DATA / "broadcast"
DEFAULT_ROSTER_DB = pathlib.Path("/root/legendarypicks/backend/data/picks.db")
TOKEN_RE = re.compile(r"[^\W_]+", re.UNICODE)
GAME_SEPARATORS = (" @ ", " at ", " vs ")

SPORT_LEAGUES = {
    "nfl": ("nfl",),
    "ncaaf": ("ncaaf",),
    "nba": ("nba",),
    "wnba": ("wnba",),
    "nhl": ("nhl",),
    "mlb": ("mlb",),
    "tennis": ("atp", "wta"),
    "atp": ("atp",),
    "wta": ("wta",),
    "soccer": ("wc", "mls", "ligamx"),
    "wc": ("wc",),
    "mls": ("mls",),
    "ligamx": ("ligamx",),
    "ufc": ("ufc",),
}

COUNTRY_NAMES = {
    "ARG": "Argentina", "COL": "Colombia", "ENG": "England", "ESP": "Spain",
    "FRA": "France", "NOR": "Norway", "SUI": "Switzerland",
}

TOPIC_RULES = (
    ("injury_availability", re.compile(
        r"\b(injur(?:y|ed)|hurt|limp(?:ing)?|questionable|doubtful|out for|"
        r"ankle|knee|shoulder|hamstring|returning from)\b", re.I)),
    ("lineup_roster", re.compile(
        r"\b(lineup|starting|starter|bench|substitute|replacement|inactive|scratch|"
        r"formation|batting order|starting xi|goalkeeper)\b", re.I)),
    ("score_result", re.compile(
        r"\b(score|scored|lead|leading|trailing|tied|tie|win|wins|won|lost|final|"
        r"set point|match point|full time)\b", re.I)),
    ("play_performance", re.compile(
        r"\b(touchdown|goal|home run|homer|strikeout|three.pointer|shot|serve|pass|"
        r"interception|rebound|turnover|tackle|save|penalty|break point|ace)\b", re.I)),
    ("momentum_tactics", re.compile(
        r"\b(comeback|momentum|surge|rally|pressure|swings|taking over|"
        r"tactical|tactics|counterattack|pressing)\b", re.I)),
    ("broadcast_break", re.compile(
        r"\b(commercial|advert|sponsor|timeout|halftime|we.ll be back|"
        r"brought to you by|presented by|promo code)\b", re.I)),
)


def fold(value):
    decomposed = unicodedata.normalize("NFKD", str(value or "").casefold())
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def tokens(value):
    return tuple(fold(match.group(0)) for match in TOKEN_RE.finditer(str(value or "")))


def token_spans(value):
    out = []
    for match in TOKEN_RE.finditer(str(value or "")):
        word = fold(match.group(0))
        if word:
            out.append((word, match.start(), match.end(), match.group(0)))
    return out


def record_topics(text):
    found = [name for name, pattern in TOPIC_RULES if pattern.search(text or "")]
    return found or ["general_commentary"]


def parse_sides(game):
    value = str(game or "").strip()
    for separator in GAME_SEPARATORS:
        if separator in value:
            left, right = value.split(separator, 1)
            left, right = left.strip(), right.strip()
            if left and right:
                return [left, right]
    return []


def _new_team(league, code):
    return {"league": league, "code": code, "canonical": code, "aliases": set(),
            "code_aliases": {code}, "origins": set()}


class PhraseIndex:
    def __init__(self):
        self.terms = {}
        self.max_words = 0


class EntityCatalog:
    def __init__(self, roster_db):
        self.players_by_league = collections.defaultdict(list)
        self.teams_by_league = collections.defaultdict(dict)
        self.team_alias_to_codes = collections.defaultdict(lambda: collections.defaultdict(set))
        self.warnings = []
        self._load(roster_db)

    def _add_team(self, league, code, canonical=None, aliases=(), origin="unknown"):
        league = str(league or "").lower()
        code = str(code or "").strip().upper()
        if not league or not code:
            return
        team = self.teams_by_league[league].setdefault(code, _new_team(league, code))
        if canonical and (team["canonical"] == code or len(str(canonical)) > len(team["canonical"])):
            team["canonical"] = str(canonical).strip()
        team["aliases"].add(code)
        for alias in aliases:
            alias = str(alias or "").strip()
            if alias:
                team["aliases"].add(alias)
        team["origins"].add(origin)

    def _load(self, roster_db):
        path = pathlib.Path(roster_db).expanduser()
        if not path.is_file():
            self.warnings.append("Roster database not found: %s" % path)
            return
        uri = "file:%s?mode=ro" % path.resolve().as_posix()
        try:
            connection = sqlite3.connect(uri, uri=True, timeout=5)
        except sqlite3.Error as exc:
            self.warnings.append("Could not open roster database read-only: %s" % exc)
            return
        try:
            tables = {row[0] for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'")}
            if "players" in tables:
                try:
                    rows = connection.execute(
                        "SELECT league,name,team,active FROM players "
                        "WHERE name IS NOT NULL AND trim(name) != ''").fetchall()
                    for league, name, team, active in rows:
                        if active not in (None, 1):
                            continue
                        league = str(league or "").lower()
                        name = str(name).strip()
                        code = str(team or "").strip().upper()
                        if not league or not name:
                            continue
                        self.players_by_league[league].append({"name": name, "team": code})
                        if code:
                            self._add_team(league, code, aliases=(code,), origin="player_roster")
                except sqlite3.Error as exc:
                    self.warnings.append("Could not read players table: %s" % exc)
            if "scoreboard_snapshots" in tables:
                try:
                    rows = connection.execute(
                        "SELECT league,payload FROM scoreboard_snapshots").fetchall()
                    for league, payload in rows:
                        try:
                            game = json.loads(payload)
                        except (TypeError, ValueError):
                            continue
                        for side in (game.get("away") or {}, game.get("home") or {}):
                            code = side.get("abbrev") or ""
                            name = side.get("name") or ""
                            nickname = side.get("nickname") or ""
                            aliases = [name, nickname]
                            if nickname and name.lower().endswith(nickname.lower()):
                                aliases.append(name[:-len(nickname)].strip())
                            self._add_team(league, code, canonical=name or nickname or code,
                                           aliases=aliases, origin="scoreboard_snapshot")
                except sqlite3.Error as exc:
                    self.warnings.append("Could not read scoreboard snapshots: %s" % exc)
        finally:
            connection.close()

        for code, aliases in TEAM_ALIASES.items():
            for league, teams in self.teams_by_league.items():
                if code in teams:
                    teams[code]["aliases"].update(str(alias) for alias in aliases if alias)
                    teams[code]["code_aliases"].update(str(alias).upper() for alias in aliases if alias)
        for code, country in COUNTRY_NAMES.items():
            self._add_team("wc", code, canonical=country, aliases=(country,), origin="country_codes")

        for league, teams in self.teams_by_league.items():
            for code, team in teams.items():
                for alias in team["aliases"] | {code}:
                    key = tokens(alias)
                    if key:
                        self.team_alias_to_codes[league][key].add(code)

    def leagues_for_sport(self, sport):
        sport = str(sport or "").lower()
        if sport in SPORT_LEAGUES:
            return SPORT_LEAGUES[sport]
        if sport == "esports":
            return ()
        return (sport,) if sport in self.players_by_league or sport in self.teams_by_league else ()

    def game_codes(self, leagues, sides):
        codes = set()
        for side in sides:
            side_tokens = tokens(side)
            if not side_tokens:
                continue
            for league in leagues:
                codes.update(self.team_alias_to_codes[league].get(side_tokens, set()))
                direct = str(side).strip().upper()
                if direct in self.teams_by_league.get(league, {}):
                    codes.add(direct)
        return tuple(sorted(codes))

    def game_teams(self, leagues, sides, codes):
        out = []
        for side in sides:
            found = []
            side_tokens = tokens(side)
            for league in leagues:
                side_codes = self.team_alias_to_codes[league].get(side_tokens, set())
                direct = str(side).strip().upper()
                if direct in self.teams_by_league.get(league, {}):
                    side_codes = set(side_codes) | {direct}
                for code in sorted(side_codes):
                    team = self.teams_by_league[league].get(code)
                    if team:
                        found.append(team)
            if found:
                team = found[0]
                out.append({"label": side, "keyword": team["canonical"], "code": team["code"]})
            else:
                out.append({"label": side, "keyword": side, "code": None})
        return out

    def team_candidates(self, leagues, sides, codes):
        out = {}
        if codes:
            for league in leagues:
                for code in codes:
                    team = self.teams_by_league.get(league, {}).get(code)
                    if team:
                        out[(league, code)] = team
            # Preserve side spellings when a source has a team label but no roster crosswalk.
            for side in sides:
                direct = str(side).strip().upper()
                resolved = direct in codes
                for league in leagues:
                    resolved |= bool(self.team_alias_to_codes[league].get(tokens(side), set()) & set(codes))
                if not resolved:
                    code = side.strip().upper()
                    out.setdefault(("label", code), {
                        "league": "label", "code": code, "canonical": side,
                        "aliases": {side},
                        "code_aliases": ({code} if len(tokens(side)) == 1 and side.isupper()
                                         and len(side) <= 5 else set()),
                        "origins": {"transcript_game_label"},
                    })
        else:
            for league in leagues:
                for code, team in self.teams_by_league.get(league, {}).items():
                    out[(league, code)] = team
        if sides and not out:
            for side in sides:
                code = side.strip().upper()
                out[("label", code)] = {
                    "league": "label", "code": code, "canonical": side,
                    "aliases": {side},
                    "code_aliases": ({code} if len(tokens(side)) == 1 and side.isupper()
                                     and len(side) <= 5 else set()),
                    "origins": {"transcript_game_label"},
                }
        return list(out.values())

    def player_candidates(self, leagues, codes):
        out = {}
        code_set = set(codes)
        for league in leagues:
            rows = self.players_by_league.get(league, [])
            selected = [row for row in rows if row["team"] in code_set] if code_set else rows
            if codes and not selected:
                selected = rows
            for row in selected:
                key = (league, fold(row["name"]), row["team"])
                out[key] = {"name": row["name"], "team": row["team"], "league": league}
        return list(out.values())


def add_term(index, term, item):
    key = tokens(term)
    if not key:
        return
    index.terms.setdefault(key, []).append(item)
    index.max_words = max(index.max_words, len(key))


def make_team_index(teams):
    index = PhraseIndex()
    for team in teams:
        canonical = team["canonical"]
        code = team.get("code")
        aliases = set(team.get("aliases") or ()) | {canonical}
        if code:
            aliases.add(code)
        code_aliases = {str(value).upper() for value in team.get("code_aliases", {code}) if value}
        for alias in aliases:
            words = tokens(alias)
            if not words:
                continue
            is_code = str(alias).strip().upper() in code_aliases
            add_term(index, alias, {"keyword": canonical, "code": code,
                                    "match_type": "team_code" if is_code else "team_name",
                                    "requires_uppercase": is_code})
    return index


def make_player_index(players):
    index = PhraseIndex()
    surname_names = collections.defaultdict(dict)
    for player in players:
        name = str(player["name"]).strip()
        parts = tokens(name)
        if len(parts) < 2:
            continue
        item = {"keyword": name, "team": player.get("team") or None,
                "league": player.get("league"), "match_type": "full_name"}
        add_term(index, name, item)
        surname = parts[-1]
        if len(surname) >= 5:
            surname_names[surname][fold(name)] = item
    # Surnames are only safe enough to emit when one roster name owns that surname.
    for surname, names in surname_names.items():
        if len(names) == 1:
            item = dict(next(iter(names.values())))
            item["match_type"] = "unique_surname"
            add_term(index, surname, item)
    return index


def match_terms(text, index):
    spans = token_spans(text)
    words = [row[0] for row in spans]
    found = {}
    i = 0
    while i < len(words):
        match = None
        match_len = 0
        for n in range(min(index.max_words, len(words) - i), 0, -1):
            items = index.terms.get(tuple(words[i:i + n]))
            if not items:
                continue
            start, end = spans[i][1], spans[i + n - 1][2]
            surface = str(text)[start:end]
            accepted = []
            for item in items:
                if item.get("requires_uppercase") and not surface.isupper():
                    continue
                if item.get("match_type") == "unique_surname" and not spans[i][3][:1].isupper():
                    continue
                accepted.append(item)
            if accepted:
                match = (accepted, surface)
                match_len = n
                break
        if match is None:
            i += 1
            continue
        items, surface = match
        for item in items:
            key = (item["keyword"], item.get("match_type"), item.get("team"), item.get("code"))
            row = found.setdefault(key, {"keyword": item["keyword"], "match_types": set(),
                                         "matched_as": set(), "mentions": 0})
            row["match_types"].add(item.get("match_type"))
            row["matched_as"].add(surface)
            row["mentions"] += 1
        i += match_len
    out = []
    for (keyword, match_type, team, code), row in found.items():
        out.append({"keyword": keyword,
                    "match_types": sorted(row["match_types"]),
                    "matched_as": sorted(row["matched_as"]),
                    "mentions": row["mentions"],
                    "team": team, "team_code": code})
    return sorted(out, key=lambda row: (row["keyword"].casefold(), row["matched_as"]))


def broadcast_metadata(path):
    tag = path.name[:-len("_transcript.jsonl")]
    if "_WC_" in tag:
        suffix = tag.split("_WC_", 1)[1]
        codes = re.split(r"[vV]", suffix, maxsplit=1)
        if len(codes) == 1 and len(suffix) == 6:
            codes = [suffix[:3], suffix[3:]]
        return {"tag": tag, "sport": "soccer", "game": tag, "source": "broadcast_alpha",
                "sides": [code for code in codes if code]}
    if "Dota2" in tag:
        sport = "esports"
    elif "CDL" in tag:
        sport = "esports"
    elif "MSI" in tag or "LCUP" in tag:
        sport = "esports"
    else:
        sport = "broadcast"
    suffix = tag.rsplit("_", 1)[-1]
    sides = re.split(r"[vV]", suffix, maxsplit=1)
    if len(sides) == 1 and len(suffix) == 6:
        sides = [suffix[:3], suffix[3:]]
    return {"tag": tag, "sport": sport, "game": tag, "source": "broadcast_alpha",
            "sides": sides if len(sides) == 2 else []}


def input_files(include_broadcast=True):
    files = sorted(ORDERFLOW.glob("COMMENTARY_*.jsonl"))
    files += sorted(ORDERFLOW.glob("UNIDENTIFIED_COMMENTARY_*.jsonl"))
    if include_broadcast:
        files += sorted(BROADCAST.glob("*_transcript.jsonl"))
    return files


def classify_file(path):
    if path.name.startswith("UNIDENTIFIED_COMMENTARY_"):
        return "unidentified_live_commentary"
    if path.name.startswith("COMMENTARY_"):
        return "live_commentary"
    if path.name.endswith("_transcript.jsonl"):
        return "broadcast_alpha_transcript"
    return "other"


def process(args):
    catalog = EntityCatalog(args.roster_db)
    files = input_files(include_broadcast=not args.no_broadcast)
    output_path = args.output
    output = None
    tmp_path = None
    if output_path == "-":
        output = sys.stdout
    else:
        output_path = pathlib.Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=str(output_path.parent),
                                            prefix=".%s." % output_path.name,
                                            suffix=".tmp", delete=False)
        output, tmp_path = handle, pathlib.Path(handle.name)

    summary = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "input_files": len(files), "rows": 0, "malformed_rows": 0,
        "by_category": collections.Counter(), "by_sport": collections.Counter(),
        "by_topic": collections.Counter(), "team_keywords": collections.Counter(),
        "player_keywords": collections.Counter(), "rows_with_team_keywords": 0,
        "rows_with_player_keywords": 0, "rows_with_any_entity": 0,
        "roster_db": str(args.roster_db), "warnings": list(catalog.warnings),
    }
    player_indexes = {}
    team_indexes = {}
    try:
        for path in files:
            file_category = classify_file(path)
            if file_category == "broadcast_alpha_transcript":
                inferred = broadcast_metadata(path)
            else:
                inferred = None
            relative = str(path.relative_to(HERE))
            with path.open(encoding="utf-8", errors="replace") as source:
                for line_number, line in enumerate(source, 1):
                    if not line.strip():
                        continue
                    try:
                        raw = json.loads(line)
                    except json.JSONDecodeError:
                        summary["malformed_rows"] += 1
                        continue
                    text = str(raw.get("text") or "")
                    if not text:
                        continue
                    sport = raw.get("sport") or raw.get("declared_sport")
                    game = raw.get("game")
                    source_label = raw.get("source")
                    sides = parse_sides(game)
                    if inferred:
                        sport = inferred["sport"]
                        game = inferred["game"]
                        source_label = inferred["source"] + ":" + inferred["tag"]
                        sides = inferred["sides"]
                    sport_key = str(sport or "unknown").lower()
                    leagues = catalog.leagues_for_sport(sport_key)
                    # Tennis and UFC game labels name individual players, not teams.
                    individual_sport = sport_key in ("tennis", "atp", "wta", "ufc")
                    team_sides = [] if individual_sport else sides
                    codes = catalog.game_codes(leagues, team_sides)
                    if individual_sport:
                        game_sides = [{"label": side, "keyword": side, "code": None,
                                       "role": "player"} for side in sides]
                    else:
                        game_sides = catalog.game_teams(leagues, team_sides, codes) if team_sides else []
                        for side in game_sides:
                            side["role"] = "team"

                    team_cache_key = (tuple(leagues), tuple(sorted(codes)), tuple(team_sides))
                    if team_cache_key not in team_indexes:
                        candidates = [] if individual_sport else catalog.team_candidates(leagues, team_sides, codes)
                        team_indexes[team_cache_key] = make_team_index(candidates)
                    team_matches = [] if individual_sport else match_terms(text, team_indexes[team_cache_key])

                    player_cache_key = (tuple(leagues), tuple(sorted(codes)))
                    if player_cache_key not in player_indexes:
                        candidates = catalog.player_candidates(leagues, codes)
                        player_indexes[player_cache_key] = make_player_index(candidates)
                    player_matches = match_terms(text, player_indexes[player_cache_key])

                    topics = record_topics(text)
                    row_category = file_category
                    if raw.get("identified") is False or (file_category == "live_commentary" and not raw.get("game")):
                        row_category = "unidentified_live_commentary"
                    summary["rows"] += 1
                    summary["by_category"][row_category] += 1
                    summary["by_sport"][sport_key] += 1
                    summary["by_topic"].update(topics)
                    for item in team_matches:
                        summary["team_keywords"][item["keyword"]] += item["mentions"]
                    for item in player_matches:
                        summary["player_keywords"][item["keyword"]] += item["mentions"]
                    summary["rows_with_team_keywords"] += bool(team_matches)
                    summary["rows_with_player_keywords"] += bool(player_matches)
                    if team_matches or player_matches:
                        summary["rows_with_any_entity"] += 1

                    text_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
                    record = {
                        "id": hashlib.sha256((relative + ":" + str(line_number)).encode()).hexdigest()[:20],
                        "source_file": relative,
                        "line": line_number,
                        "record_category": row_category,
                        "ts": raw.get("ts"),
                        "sport": sport_key if sport_key != "unknown" else None,
                        "game": game,
                        "source": source_label,
                        "topics": topics,
                        "game_sides": game_sides,
                        "team_keywords": team_matches,
                        "player_keywords": player_matches,
                        "text_sha256": text_hash,
                    }
                    output.write(json.dumps(record, ensure_ascii=False) + "\n")
        output.flush()
        if tmp_path:
            output.close()
            tmp_path.replace(output_path)
    except Exception:
        if tmp_path:
            output.close()
            try:
                tmp_path.unlink()
            except FileNotFoundError:
                pass
        raise

    summary["output"] = str(output_path)
    summary["by_category"] = dict(summary["by_category"])
    summary["by_sport"] = dict(summary["by_sport"])
    summary["by_topic"] = dict(summary["by_topic"])
    summary["top_teams"] = summary["team_keywords"].most_common(25)
    summary["top_players"] = summary["player_keywords"].most_common(40)
    summary["team_keyword_mentions"] = sum(summary["team_keywords"].values())
    summary["player_keyword_mentions"] = sum(summary["player_keywords"].values())
    del summary["team_keywords"]
    del summary["player_keywords"]
    print(json.dumps(summary, ensure_ascii=False, indent=2), file=sys.stderr)
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roster-db", default=str(DEFAULT_ROSTER_DB),
                        help="read-only local SQLite database with players and scoreboard snapshots")
    parser.add_argument("--output", default=None,
                        help="JSONL output path; defaults to data/orderflow/commentary_entities_<UTC date>.jsonl; use - for stdout")
    parser.add_argument("--no-broadcast", action="store_true",
                        help="exclude data/broadcast/*_transcript.jsonl")
    args = parser.parse_args(argv)
    if args.output is None:
        day = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d")
        args.output = str(ORDERFLOW / ("commentary_entities_%s.jsonl" % day))
    process(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
