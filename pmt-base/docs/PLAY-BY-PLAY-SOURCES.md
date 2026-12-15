# Play-by-play sources for joining the tape

**Written** 2026-10-03. The question: the tennis point feed we built on 10-02 joins point by point to
the Kalshi order book; can every other sport we tape get the same? Standing rule: **no ESPN**
(memory `never-use-espn`, Micah 2026-09-09). Every row below says whether it was **checked
today** or is **unchecked**; an unchecked row is a lead, not a fact.

## What makes a feed joinable

A play is joinable to the tape when it carries a **wall-clock time**: the publisher's own
timestamp per play (best), or the time our collector first saw it (usable, but late by the
publisher's lag plus our poll interval). A game clock alone ("Q2 4:12") is not joinable after
the fact; it needs a live collector that stamps first-seen.

The tennis result applies to every row: on 10-03, 928 points over 8 matches, the book had already
moved +2.5c when Kalshi's live score showed a point, +0.12c remained, and trading on it lost
0.96c (`feed_vs_book.py`). These feeds are **labels** for what happened at each quote (game state
for selection strategies and the competition), not signals to beat the book.

## By sport

| sport | source | per-play wall clock | checked | status |
|---|---|---|---|---|
| Tennis (ATP/WTA tour) | Kalshi `live_data/tennis_tournament_singles` | first-seen, 4s poll; book leads by ~9-13s | 10-02/03 | **running**: `kalshi_live_points.py`, cron */5; join via `join_points_to_tape.py --anchor interval` |
| Tennis (slams) | IBM SlamTracker (`usopen_points.py`) | publisher `EpochTimeEnd` | US Open | slam-only |
| MLB | `statsapi.mlb.com` live feed | **yes, milliseconds**, every pitch | 09-08 (docstring) | **built**: `backfill_mlb_pitches.py` writes `data/orderflow/mlb_pitches/`. Was stale at 09-07; on 10-03 it gained postseason game types and self-extends its game map from statsapi's schedule, and the 09-08 onward gap was filled |
| UFC | UFC live stats `https://d29dxerjsp82wz.cloudfront.net/api/v3` (base URL published in ufc.com's page config as `ufcLiveStatsApi`) | **yes, seconds**, key events | **10-03** | **running**: `ufc_live_tracking.py`, cron */5, first live card UFC 332 on 10-03 |
| NCAAF | CFBD `/plays?year=&week=&seasonType=` (key in LP env), one request per week | **yes, seconds** (`wallclock`, 99.6% of plays) | **10-03** | **running**: `backfill_ncaaf_plays.py` daily, weeks 1-4 saved (103,502 plays, 586 games). Tape scope from 10-03: AP Top 25 games plus Minnesota and Texas (`watch_live.ncaaf_in_scope`, poll from `refresh_ncaaf_top25.py` daily). Before 10-03 only Texas was taped |
| NFL | nflverse play-by-play (`time_of_day`) | believed yes | unchecked | not built |
| NBA / WNBA | Kalshi `live_data/basketball_game` | publisher `last_event_created_ts`, collector first-seen | **10-05** | built, not activated: Stats Perform cursor, last play, period, clock and possession |
| NHL | Kalshi `live_data/hockey_match` | collector first-seen | **10-05** | built, not activated: last play, period, clock and strength |
| Esports (CS2, Dota 2, LoL) | GRID (key in LP), PandaScore | unknown | unchecked | nothing; **the largest share of the tape** (10-03: CS2, Dota and LoL tickers dominate) |
| Soccer | Kalshi `live_data/soccer_tournament_multi_leg` | publisher occurrence timestamp when covered, else collector first-seen | **10-05** | built, not activated; coverage flags fail closed where play-by-play is unavailable |
| Football, live | Kalshi `live_data/football_game` (Stats Perform) | first-seen (`occurence_ts_source: first_seen`) | **10-05** | built, not activated; down, distance, spot, possession, last play, review, try; ESPN remains in parallel |

## UFC, in detail (checked 2026-10-03)

- `GET /event/live/<eventFmid>.json`: the card. Event FightMetric id is on ufc.com's event page
  (`ufc-332` -> 1338); each fight's id is `data-fmid` (13120 ...). Carries `Status`,
  `LiveFightId`, `LiveRoundNumber`, `LiveRoundElapsedTime`, and per fight `FightNightTracking`.
- `FightNightTracking`: a timestamped action log, kept after the event. UFC Fight Night
  2026-09-26 (event 1337): 12 fights, 306 actions. Types: `round_start`, `round_end`,
  `round_pause`/`round_unpause` with `pause_reason_*` (low blow, eye poke), `takedown_attempt`,
  `takedown`, `knockdown`, `submission_attempt`, `reversal`, `unofficial_winner_kotko` /
  `_decision` / `_submission`, `fight_over`, plus walkout, staredown, tale of the tape. Each has
  `Timestamp` (UTC, seconds), `RoundNumber`, `RoundTime`, `FighterId`.
- `GET /fight/live/<fightFmid>.json`: `RoundStats` (per fighter, per round: knockdowns, total and
  significant strikes by target and position, attempted and landed) and `FightStats`, plus
  `Result` (method, ending round and time). Round stats have **no timestamp**: polled live they
  become a running total stamped first-seen.
- Strikes are NOT in the action log, only in round totals. A knockdown is.
- Kalshi's own MMA live data (`mma_match`, provider OpticOdds) carries only current round, time
  left, method and winner, and listed one MMA fight in the week to 10-03.
- Join: `KXUFCFIGHT` is taped (394 files in `data/orderflow/` as of 10-03).

## Recommended order

1. **MLB**: schedule `backfill_mlb_pitches.py` daily and fill 2026-09-08 onward. Code exists,
   `KXMLBGAME` is taped every day.
2. **UFC**: a post-event pull of `FightNightTracking` + `RoundStats` per event, joined to
   `KXUFCFIGHT`; a live poll of `/event/live/` during cards for running round totals.
3. **Esports**: check GRID and PandaScore for per-event timestamps. Largest tape, no game state.
4. **NCAAF**: add `KXNCAAF*` to the tape scheduler, then join CFBD plays after each game.
5. NBA/WNBA, NHL, NFL: live first-seen collectors, after the above.

## Broadcast commentary (2026-10-03)

`commentary_ingest.py` turns live audio into 30 s Whisper transcripts in the agents' feed (type
`commentary`, `COMMENTARY_<date>.jsonl` merged by `live_event_feed.py`). `--game auto` tags each
chunk with the live game its commentary names most (team school and nickname words from the
LegendaryPicks scoreboard), so a channel that switches games keeps the right label; commercial
breaks read `unidentified`.

Sources, 10-03: a team's free radio station stream (Ohio State's WBNS 97.1 for OSU at Iowa), and,
by Micah's decision, two iptv-org channels (FS1, ESPNU HD) that are unauthorized re-streams.
INTERNAL ONLY: transcript text goes to the trading agents; audio is never served, and nothing in
LegendaryPicks may link to or play these streams (the radio playbook's routing rule governs the
product). Correction (2026-10-26): audio chunks are temporarily written to disk while being
transcribed. `commentary_ingest.py` stages 30-second WAVs under
`data/orderflow/commentary-*/`; successful chunks are deleted, but ad-marker skips currently
bypass deletion, and an interrupted process can leave chunks behind. The repository-wide audit
found 1,493 WAVs (1.255 GiB), including 170 commentary-ingest chunks and 1,322 broadcast-alpha
workdir chunks. See `docs/INVENTORY-commentary-audio-2026-10-26.md` for the breakdown. Treat all
remaining chunks as stored audio until cleanup and retention are fixed. Three concurrent streams
put the 4-core box at load ~3.4.
