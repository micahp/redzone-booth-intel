# NCAAF retrospective commentary experiment — 2026-10-27

## Decision

**Insufficient evidence.** The CFBD portion of this exploratory study remains unchanged. The Kalshi portion has been corrected: its earlier target counted any increase in combined score, which could include defensive or special-teams points. That made the prior Kalshi event-study rates invalid for offensive possession scoring. See the [outcome validation and scaled review report](COMMENTARY-NCAAF-OUTCOME-VALIDATION-SCALED-REVIEW-2026-10-27.md) for corrected labels, corrected event results, and the all-game review queue.

No structured-only baseline or commentary-augmented model was fit. Brier score, log loss, calibration, and a chronological game-level test set are therefore **not available**. This work makes no claim about real-time trading alpha.

## Scope and reproducibility

> **Kalshi results below are superseded.** The original extension used combined score increase as its scoring target. It did not reliably distinguish an offense scoring from the opponent scoring on defense or special teams. The corrected script excludes ambiguous scoring segments and compares only with completed same-state segments available before the receipt-time cutoff. Use the linked correction report for all current Kalshi outcomes.

This is a bounded historical study. It reads the existing commentary, CFBD play archive, Kalshi play archive, and MLB pitch archive. It does not collect data or change production systems.

Run from the repository root, with the local `data/orderflow` archives present:

```bash
python3 research/commentary_ncaaf/run_experiment.py
python3 research/commentary_ncaaf/run_kalshi_extension.py
```

The scripts write the CSV datasets and JSON manifests in `research/commentary_ncaaf/`. The manifests record hashes for the source files read. The historical source archives live under local `data/` and are not included in this research deliverable, so reproduction requires those same local inputs. The scripts now restrict October commentary and Kalshi play files to dates through October 27, 2026; this prevents later dates from silently entering the study, but does not freeze changes made to a file for a date already in scope.

**Reproduction status:** the committed output files and manifests are preserved as the October 27 study record. During this PR review, reruns against the currently available local files produced different source hashes for `COMMENTARY_20261027.jsonl` and `KALSHI_PLAYS_20261027.jsonl`; the Kalshi rerun counted 47,704 raw play rows versus 47,656 in the committed manifest. The current local files therefore are not the exact inputs used for the committed results. The script also reads a local Legendary Picks `picks.db` scoreboard snapshot for team-side mapping, and that database hash was not recorded in the original manifest. A clean checkout cannot independently reproduce the study until the original archives and database snapshot are supplied. Do not replace the committed results with reruns from the changed inputs; a refreshed study should receive a new cutoff and report.

## What is in the local NCAAF archive

The current on-disk `COMMENTARY_202610*.jsonl` files contain **9,097 NCAAF rows**: **9,076 rows with a game label across 38 labels** and **21 unlabeled/unidentified rows**. This does not reproduce the feasibility study’s reported 9,097 labeled rows across 40 games. The results below are tied to the source files hashed in the manifests; the earlier and current counts should be reconciled before using either as a canonical archive total.

The two local play archives linked **37 of those 38 labels** to game-level play data, covering **8,887 commentary rows** (97.9% of the 9,076 game-labeled rows): 10 games in the October 3–4 CFBD week-five archive and 27 exact ticker-suffix matches in the October 5–27 Kalshi archive. `MOST @ DEL` (189 commentary rows) did not match either inspected play archive. The crosswalk intentionally makes no team-alias repairs.

### CFBD: October 3–4 games

The 10 crosswalked games contain 1,468 commentary rows and 1,792 play records grouped into 246 CFBD drive IDs; 89 drives are marked scoring. The four games with the largest commentary volume account for 1,435 rows. They are the only CFBD games represented in the manual review sample. A row counted as “inside interval” has a transcript `ts` between the first and last CFBD play wallclock; “anchored” additionally has a preceding play no more than 180 seconds old.

| Commentary game | Rows | CFBD plays | Drives | Scoring drives | Rows inside play interval | With prior play ≤180s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| OSU @ IOWA | 471 | 168 | 20 | 8 | 357 | 301 |
| MD @ NEB | 395 | 208 | 30 | 12 | 355 | 309 |
| MRSH @ JMU | 315 | 193 | 25 | 10 | 314 | 278 |
| TEM @ USF | 254 | 162 | 19 | 6 | 250 | 237 |
| FLA @ MIZ | 5 | 174 | 25 | 11 | 5 | 5 |
| CAL @ UNLV | 2 | 201 | 33 | 11 | 2 | 2 |
| WYO @ NDSU | 2 | 166 | 23 | 5 | 2 | 0 |
| BGSU @ M-OH | 11 | 166 | 19 | 9 | 11 | 9 |
| ODU @ GAST | 4 | 174 | 28 | 8 | 4 | 4 |
| GASO @ CCU | 9 | 180 | 24 | 9 | 9 | 9 |

Across these games, 1,309/1,468 transcript timestamps fall inside the CFBD play interval and 1,154/1,468 have a prior play anchor within 180 seconds. These are timestamp-proxy alignment counts, not proof that the line was spoken at `ts`.

### Kalshi PBP: 27 more October games

Exact ticker-suffix matching links 7,419 commentary rows to 27 games. There are 4,126 raw play rows and 4,121 deduplicated plays, grouped into 620 **reconstructed possession segments**. These are not official drive IDs: the archive lacks an official drive key, so the script groups contiguous `possession_team_id` values. The 236 historical “scoring segments” below mean only that some team’s combined score increased; this was not a valid offense-specific drive target and must not be interpreted as one. The corrected audit labels 533 segments with offense-specific outcomes and excludes 87. Rows inside the first-seen play interval total 7,336; 6,280 also have a prior possession anchor within 180 seconds.

| Commentary game | Kalshi ticker | Rows | Plays | Reconstructed segments | Segments with any team score increase (superseded) | Rows inside play interval | With prior anchor ≤180s |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| COLO @ OKST | `…26OCT23COLOOKST` | 347 | 165 | 24 | 12 | 343 | 284 |
| ECU @ UAB | `…26OCT15ECUUAB` | 312 | 179 | 24 | 8 | 307 | 271 |
| EMU @ OHIO | `…26OCT23EMUOHIO` | 238 | 129 | 23 | 8 | 238 | 198 |
| FSU @ LOU | `…26OCT09FSULOU` | 66 | 164 | 22 | 10 | 63 | 54 |
| GAST @ JMU | `…26OCT16GASTJMU` | 306 | 148 | 21 | 8 | 305 | 263 |
| HAW @ ASU | `…26OCT10HAWASU` | 313 | 168 | 24 | 7 | 310 | 275 |
| ILL @ MSU | `…26OCT10ILLMSU` | 283 | 127 | 20 | 12 | 280 | 232 |
| IOWA @ MINN | `…26OCT23IOWAMINN` | 279 | 149 | 24 | 5 | 277 | 243 |
| ISU @ BYU | `…26OCT09ISUBYU` | 187 | 151 | 21 | 6 | 184 | 170 |
| JMU @ APP | `…26OCT22JMUAPP` | 295 | 188 | 32 | 12 | 292 | 265 |
| KU @ KSU | `…26OCT17KUKSU` | 328 | 136 | 21 | 12 | 323 | 253 |
| KU @ UTAH | `…26OCT10KUUTAH` | 46 | 176 | 23 | 11 | 45 | 44 |
| LSU @ UK | `…26OCT10LSUUK` | 298 | 165 | 22 | 13 | 297 | 265 |
| MEM @ TULN | `…26OCT16MEMTULN` | 295 | 181 | 30 | 9 | 287 | 251 |
| MISS @ VAN | `…26OCT10MISSVAN` | 326 | 135 | 23 | 10 | 326 | 264 |
| NAVY @ UTSA | `…26OCT16NAVYUTSA` | 305 | 155 | 23 | 10 | 301 | 264 |
| NEV @ UTEP | `…26OCT10NEVUTEP` | 278 | 146 | 26 | 8 | 278 | 245 |
| RICE @ FAU | `…26OCT23RICEFAU` | 331 | 149 | 22 | 11 | 329 | 257 |
| SHSU @ LIB | `…26OCT08SHSULIB` | 237 | 145 | 19 | 6 | 235 | 220 |
| STAN @ ND | `…26OCT10STANND` | 254 | 123 | 23 | 10 | 251 | 221 |
| TCU @ BAY | `…26OCT16TCUBAY` | 319 | 160 | 27 | 5 | 316 | 288 |
| TTU @ CIN | `…26OCT23TTUCIN` | 330 | 160 | 23 | 10 | 328 | 244 |
| UNC @ PITT | `…26OCT10UNCPITT` | 316 | 144 | 22 | 5 | 311 | 274 |
| UNM @ HAW | `…26OCT16UNMHAW` | 274 | 163 | 20 | 5 | 260 | 247 |
| USC @ PSU | `…26OCT10USCPSU` | 250 | 135 | 17 | 8 | 249 | 208 |
| UTSA @ TULN | `…26OCT23UTSATULN` | 319 | 143 | 24 | 10 | 314 | 247 |
| WKU @ SHSU | `…26OCT14WKUSHSU` | 287 | 137 | 20 | 5 | 287 | 233 |

The play archive has 47,656 NCAAF play rows across 329 event tickers, reduced to 47,425 unique play identities. There are 226 duplicate identity groups (231 duplicate rows removed); 60 groups differ in at least one of text, clock, score, or context, including nine groups with score differences. Within the 27 matched games, three identity groups differ in non-score fields, and none changes the score. The script keeps the earliest locally observed copy and records this limitation in `kalshi_manifest.json`.

## What the reviewed commentary says

The sample is fixed and deliberately mixed: **40 rows from four high-volume October 3–4 games** and **36 rows from six later game labels across October 10–25**. Selection used text-retrieval strata plus keyword-negative controls; the line IDs are frozen in the scripts. It is useful for finding concrete claim types and failure modes, but it is not a random sample and cannot estimate archive prevalence.

| Review label | CFBD sample (40) | Kalshi sample (36) | Total |
| --- | ---: | ---: | ---: |
| Semantic observation | 16 | 16 | 32 |
| Current-play/event-only | 3 | 8 | 11 |
| Context only | 5 | 5 | 10 |
| Non-game content, ad, or unrelated program | 9 | 4 | 13 |
| ASR too uncertain to support a stable claim | 5 | 3 | 8 |
| Postgame | 2 | 0 | 2 |
| **Feature-eligible subset (overlaps above)** | **7** | **10** | **17** |

The feature eligibility bar is intentionally narrow: the review must support a game-level observation with a plausible mechanism. It does not assert that the observation is novel relative to play-by-play or useful for forecasting.

Concrete observations in the source include:

- **Defensive scheme / opponent tendency.** `COMMENTARY_20261003.jsonl:541` (MD @ NEB, `2026-10-03T21:50:25Z`): “what we've really seen is playing more coverage, trying to bait Malik Washington into some throws.” The analyst is interpreting a defensive approach; the opposing defense is not named in this excerpt. The row then moves into halftime commentary and an advertisement.
- **A pattern plus proposed correction.** `COMMENTARY_20261003.jsonl:576` (MRSH @ JMU, `2026-10-03T21:56:04Z`): “Marshall did not score on their last four possessions in the first half” and “on defense you got to tackle and get off of the field.” The first clause reports prior outcomes; the second is an analyst recommendation. Both occur in a mixed ASR chunk that continues into play-by-play.
- **Run threat and play-action mechanism.** `COMMENTARY_20261004.jsonl:163` (TEM @ USF, `2026-10-04T00:53:22Z`): “When you run the football as much as Temple does, they have to react to that.” This is a causal tactical interpretation, not a verified statement that the next pass will succeed.
- **Pressure diagnosis from a coach interview.** `COMMENTARY_20261010.jsonl:1046` (MISS @ VAN, `2026-10-10T20:27:11Z`): “We got to be able to contest the hitches and stop giving them the space” and “when they get their tempo going we've struggled with that.” This reports a coach’s diagnosis and desired correction; it should not be collapsed into generic team sentiment.
- **Protection / four-man rush.** `COMMENTARY_20261010.jsonl:1052` (MISS @ VAN, `2026-10-10T20:28:53Z`): “some of these guys up front have got to start winning when they don't blitz to get home.” This is a tactical pressure claim, but the excerpt does not safely identify which team the “guys up front” belong to.
- **Availability plus performance history.** `COMMENTARY_20261018.jsonl:308` (TCU @ BAY, `2026-10-18T01:56:58Z`): the transcript says receiver Dwyer missed the first three games with an injury and exceeded 100 yards in two of three appearances. This is a reported historical injury absence and performance record, not evidence of a current injury or a diagnosis.
- **Coverage sack.** `COMMENTARY_20261023.jsonl:84` (JMU @ APP, `2026-10-23T01:24:50Z`): “Cover sack there by JMU. There's nobody open.” This offers a mechanism for the current sack, but it describes one play and may add little beyond structured sack data.
- **Scheme and counter.** `COMMENTARY_20261025.jsonl:318` (COLO @ OKST, `2026-10-25T01:47:27Z`): the transcript says Colorado wanted early-down negative plays and Oklahoma State had answered with pressure and perimeter throws against blitz. This is a matchup hypothesis combining a reported game plan and the analyst’s description of the counter.

The quotes are ASR output. The CSV keeps each full source transcript row as `supporting_quote_exact`, alongside its source file, line, timestamp, source, game, sport, subject as supported, epistemic label, time scope, claim, and review note. All **76/76** stored quote fields exactly match the source transcript text. That verifies copying from the transcript file, not the transcription against audio.

The hand review finds mixed content inside a single row: game action, tactical interpretation, score recap, studio speech, and ads can appear together. It also found substantive language in keyword-negative controls. One manually grouped Temple offensive-line episode links three rows (`20261003:1221`, `20261004:11`, `20261004:139`); only the first was considered sufficiently attributable for the feature sample. The event study deduplicates both by episode and by target drive/possession.

## Timestamp, entity, and extraction quality

- Every reviewed row has a source file, line, game label, timestamp, and sport. The manually reviewed dataset leaves names or team sides unresolved when the transcript does not support them; it does not assign canonical player IDs.
- **0/76** reviewed rows contain `audio_start_ts`, `audio_end_ts`, or `clip_id`. Their `seconds` field is clip duration, not an audio clock. The current `commentary_ingest.py` writes `ts` after `transcribe()` returns, immediately before appending the transcript row ([writer](../commentary_ingest.py#L697)); it is a post-ASR write/receipt proxy, not the utterance’s audio timestamp. Legacy records have no clip edges with which to recover the per-record lag.
- The reviewed sample contains **8 ASR-unreviewable rows**. This is not a measured ASR error rate: the sample is stratified, and there is no audio-based independent transcript reference.
- Claim classifications and subject accuracy have **no independent gold labels or second reviewer**. A defensible precision/recall, hallucination rate, or entity accuracy estimate cannot be reported. The manual review uses explicit uncertainty labels instead of inferring an injury, identity, or team from generic negative language.
- Related rows are episode-grouped in the reviewed data. The sample is too small to estimate how often commentators contradict or revise themselves. The Temple line episode shows a possible shift from describing a reshuffled line to saying it is improving, but it is not enough to label a general trend.

## Exploratory next-drive event study

For each reviewed feature-eligible observation, the script adds a **0, 30, 60, 120, or 300 second delay** to the archived transcript `ts`. It finds the play nearest the cutoff, requires that anchor to be no more than 180 seconds old, and selects the first complete, score-labeled drive/segment whose start is strictly after the cutoff. Repeated episodes and target drives count once.

For CFBD, a drive is scored when CFBD marks a play in that `driveId` as scoring. The same-game comparison set is other drives in the same quarter, broad score-margin band, and field-position band. The Kalshi event-study sample covers only six manually sampled game labels, but its original combined-score outcome and rates have been superseded; consult the linked correction report for the offense-specific target and corrected results. Neither component is a fitted baseline model. The CFBD cohort is from one game date.

| Archive | Delay | Signal scored / eligible | Rate (Wilson 95% interval) | State-matched events | Matched control plays/possessions (scored) | Mean event minus matched rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CFBD | 0s | 3 / 6 | 50% (19–81%) | 4 | 5 (0) | +0.750 |
| CFBD | 30s | 3 / 6 | 50% (19–81%) | 4 | 5 (0) | +0.750 |
| CFBD | 60s | 3 / 5 | 60% (23–88%) | 3 | 4 (0) | +0.667 |
| CFBD | 120s | 4 / 5 | 80% (38–96%) | 4 | 5 (0) | +0.750 |
| CFBD | 300s | 2 / 5 | 40% (12–77%) | 3 | 7 (3) | −0.556 |

The former Kalshi rows are intentionally omitted: their score target counted points scored by either team and was not suitable for an offensive-drive outcome.

The confidence intervals describe each tiny raw score-rate sample and do not account for clustering by game, sample selection, annotation uncertainty, or timestamp error. Several state-matched sets contain zero scored controls, and the CFBD rate reverses at 300 seconds. The pattern is too unstable and sparse to infer that commentary adds information beyond the structured state. It also does not compare probability forecasts, so the table is not evidence of better calibration or prediction quality.

## MLB pitch archive check

The local `data/orderflow/mlb_pitches/` archive exists: **134 files, 455,920 pitch rows, 129 dates from June 4 through October 15**. It includes 6,570 pitches dated October 3–15. The current commentary files have 3,689 game-labeled MLB rows; an exact team-pair match exists on the same or adjacent calendar date for all 3,689 (2,483 same-date and 1,206 one-day UTC-offset matches). Of those rows, 2,352 timestamps fall within the matched pitch interval expanded by six hours.

This establishes candidate pitch-data coverage, not precise pitch/commentary overlap: the six-hour window is deliberately broad, and team-pair/date matching does not identify the pitch sequence being discussed. No MLB predictive experiment or backfill was started.

## What this experiment establishes

1. The existing archive contains tactical explanations, pressure and protection diagnoses, reported availability history, and player-performance assessments—not just event narration or sentiment.
2. Transcript chunks often mix claims, current-play narration, unrelated programming, and ASR errors. Retrieval keywords miss some observations, while subject/team assignment is often uncertain.
3. Existing play data can support a small, timestamp-proxy next-drive event study. The current sample is too small, too manually selected, and too weakly timed for a held-out model comparison.
4. **Research gate: insufficient evidence.** The next valid predictive test needs a larger independently reviewed set of observation episodes across enough games to reserve a chronological game-level holdout, plus feature-only structured baselines built from information available at the same cutoff. Until then, no prediction uplift or market edge is established.

## Artifacts

- `research/commentary_ncaaf/run_experiment.py` — CFBD overlap, October 3–4 reviewed sample, drive event study, MLB archive check.
- `research/commentary_ncaaf/run_kalshi_extension.py` — exact ticker crosswalk, duplicate audit, later October reviewed sample, reconstructed-possession event study.
- `research/commentary_ncaaf/reviewed_observations.csv` and `kalshi_reviewed_observations.csv` — reviewed rows with exact source text and annotations.
- `research/commentary_ncaaf/game_overlap.csv` and `kalshi_game_overlap.csv` — overlap by game.
- `research/commentary_ncaaf/event_alignment.csv` and `kalshi_event_alignment.csv` — observation, cutoff proxy, game-state anchor, target outcome, and lag by reviewed row.
- `research/commentary_ncaaf/event_study_summary.csv`, `kalshi_event_study_summary.csv`, and the corresponding `matched_event_study.csv` files — outcome summaries and state-matched comparisons.
- `research/commentary_ncaaf/mlb_pitch_overlap_rows.csv` — row-level coverage candidates.
- `research/commentary_ncaaf/experiment_manifest.json` and `kalshi_manifest.json` — source hashes, scope, and known limitations.
- `research/commentary_ncaaf/kalshi_reconstructed_possession_segments.csv`, `kalshi_game_result_audit.csv`, and `kalshi_team_side_map.csv` — corrected offense-specific Kalshi outcomes and audit evidence; see the [correction report](COMMENTARY-NCAAF-OUTCOME-VALIDATION-SCALED-REVIEW-2026-10-27.md).
- `research/commentary_ncaaf/cfbd_official_drives.csv` — CFBD source drive IDs, maintained separately from reconstructed Kalshi segments.
- `research/commentary_ncaaf/ncaaf_candidate_discovery.csv` and `ncaaf_review_queue_blinded.csv` — all-game text retrieval and the outcome-blinded review queue.
