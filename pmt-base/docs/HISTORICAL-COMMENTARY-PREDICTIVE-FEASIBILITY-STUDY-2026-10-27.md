# Historical Commentary Predictive Feasibility Study — 2026-10-27

## Decision

The historical archive is large enough to support a small, retrospective **event study**, but the
current data does not support a valid held-out comparison of forecasts with and without commentary.
The main blocker is the event time of each utterance: the October transcript rows timestamp the
transcription record, while the audio start and end are absent. In the tennis point feed, many
candidate rows can be joined to player-pair activity, but the matching point histories usually do
not contain a completed match result. Football play feeds provide detailed game state, but most
play times are collector first-seen times rather than provider occurrence times.

This is a feasibility result, not a claim that commentary lacks predictive value. It identifies
which existing-data tests are defensible, which are only exploratory, and what must be labeled
before a Brier-score or log-loss comparison can be trusted. No collection or live-trading code was
changed.

## Scope and method

The fixed historical window is **October 3–26, 2026**, excluding October 27 files that were still
being appended during inspection. The primary pass read the October live archive:

- 22,670 game-labeled `COMMENTARY_*.jsonl` rows.
- 16,453 `UNIDENTIFIED_COMMENTARY_*.jsonl` rows.
- Together, 39,123 live-archive rows, matching the October 26 corpus inventory. The separate 3,861
  `broadcast_alpha.py` rows in the 42,984-row total were not included in the sport-specific tests.
- Historical event records: `KALSHI_POINTS_*.jsonl`, `KALSHI_PLAYS_*.jsonl`, and
  `LIVE_EVENTS_*.jsonl`.
- Historical market records: October `BROADTAPE_shared_*.jsonl` snapshots. The fixed window has
  12,203 broad-tape files totaling about 31.29 GB. They contain repeated market updates, so a
  market comparison must deduplicate by contract and timestamp rather than treat every row as an
  independent observation.

Counts below are file counts, not estimates of the rate of useful commentary. The examples are
purposive cases already retained in the [Evidence Library](COMMENTARY-EVIDENCE-LIBRARY-2026-10-26.md),
not a new random sample. A surname-pair match is used only to measure possible tennis overlap; it
does not certify player identity or prove that the channel was carrying that match.

## What the priority sports contain

| Sport | Game-labeled transcript rows | Unidentified rows | Existing outcome data | Feasibility |
|---|---:|---:|---|---|
| Tennis | 5,302 across 70 game labels | 16,406 | 75,032 point rows, 568 match IDs, point winner and score state | Best granularity for a next-point study; identity and audio-time limits are substantial |
| NCAAF | 9,097 across 40 game labels | 36 | 47,656 plays across 329 games; score, clock, down, possession and field position | Best football sample for drive-level outcomes; timestamp source is often first-seen |
| NFL | 1,274 across 9 game labels | 0 in this archive slice | 6,522 plays across 43 games; score, clock, down, possession and field position | A narrower drive-level study is possible; RedZone attribution and timestamp quality need review |
| MLB | 3,689 across 6 game labels | 0 in this archive slice | 6,077 plays across 22 games; inning, count, outs, runners and pitcher state | Plate-appearance outcomes are testable; pitch-type hypotheses are not supported by this feed |

The unidentified count is highly concentrated in Tennis Channel 2: 16,406 of 16,453 rows. The
October 27 marker audit found 2,927 live-action phrase matches and 13,312 rows with no configured
marker. Those are heuristic matches only. “Unclassified” does not mean unrelated programming or
empty of insight. Other sources had 47 unidentified rows among 17,233, so their game-identity gap
is small by comparison.

### Tennis

The 5,302 game-labeled comments refer to 70 named match labels. A case-insensitive surname-pair
join connected 4,793 rows (90.4%) to player pairs in the point archive, spanning 49 distinct pairs.
This is a useful candidate pool, not a verified join: common surnames, ASR spelling errors, source
mode, and broadcast-to-match mismatch can all create false matches.

Using each candidate pair's nearest captured point-history interval, 2,847 transcript receipt
timestamps fell inside point-play intervals for 43 match IDs. Of those 43, **none** had a terminal
two-set score in the saved point rows. Across all 568 point IDs, only 12 had such a score at the
end of the captured history. This simple rule can miss a retirement or other non-score completion,
so it measures captured score completeness, not verified match completion. The point records do
provide a measurable next-point outcome, but commentary receipt time cannot safely identify which
point came after the statement.

An exploratory offset of 60 seconds left 2,813 comment rows with a later captured point. Some
comment chunks can map to the same point, so this is not 2,813 independent outcomes. It is not a
causal sample because the actual audio interval and transcription delay are unknown.

The richest observed tennis comments are tactical mechanisms, not sentiment. For example, one
commentary row says Ostapenko's aggression was being neutralized by Kartal's depth and consistency,
then recommends greater patience (Evidence Library TEN-01). This is a testable matchup claim in
principle. However, the market already priced Kartal's match contract around 0.71–0.72 YES bid/ask
at 10:23:29 UTC, 63 seconds before the transcript row's 10:24:32 timestamp, and again at 10:24:29.
That supports a concrete caution: the statement may explain a state already reflected in price.
Because the row timestamp is not the audio timestamp, it does not prove the market moved first.

### MLB

All 3,689 game-labeled MLB rows in this slice came from FS1. Existing play data carries useful
plate-appearance state, but it is not a pitch-by-pitch log: no pitch-type sequence was present in
the inspected `KALSHI_PLAYS` context, and all 6,077 MLB play rows lacked `publisher_ts`.

The Evidence Library's MLB-01 example says a batter repeatedly struggled against a changeup. Its
transcript timestamp is 2026-10-08 02:43:45 UTC, and the subject is only identified by the surname
“Mitchell”; the pitch name is ASR-damaged. In the corresponding game contract, Milwaukee's YES
quote was 0.53/0.54 at 02:42:43, then 0.63/0.65 at 02:43:44, and 0.57/0.58 at 02:45:45. The sharp
change falls in the same minute as the transcript receipt. With a 30-second clip and no audio
edges, the archive cannot establish whether the observation preceded that repricing. The
structured data can support a later plate-appearance outcome test after identity review, but not
the specific changeup hypothesis without pitch-level data.

### NFL

The NFL archive has 1,274 rows, including 452 RedZone rows (35.5% of the total). The game label
must be verified on RedZone rows because that feed switches between games. The event records can
support drive-level outcomes from score, clock, possession, down, and field position.

The Evidence Library's NFL-04 row reports a Ravens offensive lineman down and hurt, then references
the team's season-long line problems. In the BAL–ATL play feed, the score was ATL 7–BAL 3 around
the transcript timestamp; the final saved score was BAL 30–ATL 23. The feed's play at 00:47:23 UTC
was first seen 13 seconds before the transcript row at 00:47:36. The Ravens market quote was
0.35/0.36 at 00:46:35 and unchanged at 00:49:37, then moved to 0.29/0.30 at 00:52:39. This gives
an auditable candidate for a future drive/event study, but the move cannot be attributed to the
comment: the audio interval is unknown, later game events occurred, and an injury report is not a
direct forecast of the final winner.

### NCAAF

NCAAF has the largest labeled sample: 9,097 rows across 40 games. Its 47,656 play rows include the
state fields needed to reconstruct subsequent possessions and drive results. The Evidence Library
contains both a reported lower-leg limitation with a visible limp (CFB-01) and an analyst's
recommendation to adjust the offense (CFB-02). These are materially different observations: the
first is a reported physical condition, while the second is an opinion about strategy.

The main quality limit is event timing. Of the 47,656 plays, 42,535 carry a `first_seen`
`publisher_ts_source`, 5,121 have no publisher timestamp, and none carry a provider occurrence
timestamp. A sampled JMU–Appalachian State commentary row can be game-paired to play records, but
the nearby broad-tape window inspected had no NCAAF contract quote. So drive-level outcomes appear
testable; a market-probability comparison is available only where a matching quote series is
actually present.

## Timestamp and outcome-quality gate

Every October live-archive row has a `ts` and a 30-second `seconds` value, but the historical rows
have **no** `audio_start_ts`, `audio_end_ts`, `clip_id`, or `game_id`. The `ts` therefore timestamps
the transcript record, not a point within the audio. Current ingestion code assigns the transcript
timestamp after transcription; the older records do not preserve audio edges or ASR completion lag
needed to recover audio time. The 39,123 historical rows cannot be aligned at sub-chunk precision
from these fields alone.

| Feed | Timestamp quality in the saved slice | Consequence |
|---|---|---|
| Tennis points | All 75,032 rows have `EpochTimeStart` and player pair | Good point outcome timestamps, but not the commentator's observation time |
| MLB plays | 6,077 rows; no `publisher_ts` values | Use game clock/state for coarse sequencing; no verified pitch time |
| NFL plays | 1,878 provider times; 4,644 first-seen times | Provider-time subset is strongest; first-seen is a receipt proxy |
| NCAAF plays | 42,535 first-seen times; 5,121 missing; no provider times | Use for coarse game-state alignment, not exact event lead/lag |

Market data is not wholly missing: broad-tape records include October sports contracts, including
the cited tennis and NFL cases. Coverage is uneven by game and minute, and best bid/ask values from
the market tape are not automatically executable or calibrated forecasts. A Brier/log-loss
comparison also needs a defined target and a human-reviewed commentary feature. The current
archive has neither an adjudicated observation set nor a validated extractor for those features.

## Predictive conclusion

No Brier score or log loss is reported here. A row-level comparison would mix transcript receipt
time with speech time, may count a narrated play as a forecast, and would treat repeated commentary
about the same episode as independent observations. The market snapshots above are case screens,
not a held-out evaluation.

What existing data supports now:

1. **Tennis:** a next-point outcome study on game-linked tactical/condition observations, after
   manual identity review and episode deduplication. It is exploratory until audio time can be
   bounded; the identified point histories do not currently yield final match outcomes for the
   43 time-overlapping candidate IDs.
2. **NFL/NCAAF:** a drive-outcome study on claims whose game and game-state anchor can be matched.
   Use provider-time NFL plays first; treat first-seen times as a separate, weaker stratum. NCAAF
   can support drive outcomes but not precise commentary lead/lag with the current event timestamps.
3. **MLB:** a subsequent plate-appearance study is possible for verified batter/game claims. The
   specific pitch-type and mechanical hypotheses need a pitch-level historical feed that was not
   present in the inspected files or `picks.db` tables.
4. **Market evaluation:** compare against the contemporaneous market only on rows with a matching
   contract, a quote that predates the audio interval, and a resolved outcome. Split chronologically
   by game, not by transcript row. Report Brier/log loss only after the same held-out games can be
   scored under structured-data and structured-plus-commentary forecasts.

The current evidence says there is enough history to build a carefully bounded retrospective
sample, especially for football drives and tennis points. It does **not** yet establish that
commentary improves predictions, and it does not justify a broad market backtest from every
timestamped transcript row.
