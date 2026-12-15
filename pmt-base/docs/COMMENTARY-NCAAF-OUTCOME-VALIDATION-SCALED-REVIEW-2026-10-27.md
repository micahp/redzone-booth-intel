# NCAAF commentary: outcome validation and scaled review queue — 2026-10-27

## Decision

**Insufficient evidence; the commentary prediction hypothesis remains untested.** The Kalshi outcome label and comparison state have been corrected, and the existing archive now has a row-level outcome dataset plus a 144-row blinded review queue covering all 37 matched games. The new queue has not yet been independently reviewed, and the corrected event sample remains too small for a baseline model or a predictive claim.

This is a correction and bounded scale-up of the exploratory NCAAF study. It uses existing local archives only. No capture, backfill, production-model, or trading changes were made.

## Correction to the October 27 experiment

The previous Kalshi event study counted a possession as scoring whenever the combined score of both teams increased. That could label a defensive or special-teams score as an offensive scoring drive. That target is invalid for the question “did this offense score on its possession?” The Kalshi event-study results in the earlier report are superseded by the corrected results below. The CFBD official-drive results are unchanged.

The comparison state is also stricter now. It distinguishes the offense leading from trailing and includes quarter, possession-team ID, field-position band, down, and distance band. To avoid using future outcomes as controls, matched comparison segments must have completed before the commentary receipt-time cutoff. This leaves very few exact matches, which is itself a coverage limitation.

## Kalshi possession outcome audit

The exact ticker crosswalk links **7,419 commentary rows to 27 Kalshi games**. Across those games, the play archive yields 620 contiguous-possession segments. These are reconstructed segments, not CFBD official drives.

| Audit item | Result |
| --- | ---: |
| Reconstructed possession segments | 620 |
| Segments with a known offense-specific outcome | 533 |
| Known segments where that offense scored | 168 |
| Segments showing any team score increase | 236 |
| Segments excluded from the offense outcome target | 87 |
| Games with both possession-team sides resolved | 27 / 27 |
| Games with a local final-score snapshot | 13 / 27 |
| Final scores matching the local scoreboard | 13 / 13 |
| Final-score mismatches | 0 |

Of the 27 game-side maps, both teams’ sides were supported by explicit offensive score events in 26 games. In one game, the remaining team side was inferred by elimination after the other side was supported. There were no unresolved maps in the matched sample. The score comparison validates final totals where a local ESPN snapshot exists; it does **not** independently validate every individual possession label.

The score-change text classifier found 70 field-goal events, 122 offensive-touchdown events, 147 conversion/try events, 11 defensive or special-teams events, and 23 score increases whose play text was not safely classified. Eight score corrections decreased a recorded score. These are rule-based text categories, not manually verified play labels. Segments are excluded if the score event is ambiguous, a team side is unresolved, the possession ID was imputed, no offensive snap was found, the segment boundary is incomplete, or the score record decreases.

The row-level dataset preserves every segment, its outcome eligibility, the explicit score-event text, and any exclusion reason in `research/commentary_ncaaf/kalshi_reconstructed_possession_segments.csv`. The 10-game CFBD file remains separate: `research/commentary_ncaaf/cfbd_official_drives.csv` contains 246 source-drive-ID rows. The two archive types have not been pooled or presumed comparable.

## Corrected exploratory event study

The corrected event study still uses only the original six-game Kalshi hand-review sample, not the new review queue. It uses the 10 observations marked feature-eligible before this correction, deduplicated by episode and target segment. The target is whether the next eligible reconstructed segment’s offense scored. `ts` remains a receipt-time proxy, not the time the broadcaster said the observation.

| Receipt-time delay | Eligible target segments | Offense scored | Rate (Wilson 95% interval) | Events with past state-matched controls |
| ---: | ---: | ---: | ---: | ---: |
| 0s | 8 | 2 | 25% (7–59%) | 0 |
| 30s | 9 | 3 | 33% (12–65%) | 0 |
| 60s | 9 | 3 | 33% (12–65%) | 0 |
| 120s | 9 | 3 | 33% (12–65%) | 0 |
| 300s | 8 | 1 | 13% (2–47%) | 1 |

At 300 seconds, the single matched event had two prior state-matched segments, one of which scored; the event outcome did not score. At the shorter delays, no completed earlier segment in the same game matched the observed cutoff state. These samples do not support a stable comparison, and the wide intervals reflect only raw binomial uncertainty, not game clustering, review uncertainty, or timestamp error. No Brier score, log loss, calibration result, or held-out model was produced.

## Larger archive discovery and blinded review queue

The deterministic retrieval pass covers all **8,887 game-linked transcript rows across 37 games**. Phrase triggers flag **3,768 rows** and leave **5,119 rows without a trigger**. Trigger counts overlap:

| Retrieval phrase group | Rows matched |
| --- | ---: |
| Pressure, protection, or coverage | 1,960 |
| Mechanism or causal language | 1,016 |
| Injury, availability, or condition | 619 |
| Performance pattern | 451 |
| Matchup or weakness | 382 |
| Tactical adjustment | 227 |

These are retrieval counts, not semantic claims or measured precision. A line can match several groups, while meaningful language can have no trigger. In particular, 5,119 no-trigger rows remain available as negative-retrieval controls.

The review queue contains **144 transcript rows across all 37 games**. Thirty-four games contribute four rows each; the remaining three are censuses of all available rows after excluding the earlier review sample: `CAL @ UNLV` (2), `ODU @ GAST` (4), and `WYO @ NDSU` (2). It includes 103 trigger-positive and 41 trigger-negative rows. All 76 source lines in the earlier reviewed sample were excluded. The reviewer-facing file contains source metadata, exact transcript text, and blank annotation fields; it omits trigger flags, play state, scores, and outcomes. Keep it separate from the candidate-discovery file until reviews are frozen.

**The queue is not a completed evaluation set.** No second independent reviewer was available in this run, so there are no agreement, entity-accuracy, claim-accuracy, or hallucination-rate measurements. The paid semantic-extraction endpoint returned HTTP 402 on the small exploratory request, and no local language model was available; no additional paid requests were made. The output is therefore phrase-based candidate discovery, not automated semantic extraction.

## Artifacts and reproduction

From the repository root, with the existing local archives present:

```bash
python3 research/commentary_ncaaf/run_kalshi_extension.py
python3 research/commentary_ncaaf/run_scaled_review.py
```

The first command rebuilds the corrected Kalshi outcome and audit files. The second creates the all-row candidate set, per-game coverage, blinded review queue, and separate official CFBD drive table.

- `research/commentary_ncaaf/kalshi_reconstructed_possession_segments.csv` — all 620 reconstructed segments with offense outcome labels and evidence.
- `research/commentary_ncaaf/kalshi_game_result_audit.csv` and `kalshi_team_side_map.csv` — final-score and side-resolution checks.
- `research/commentary_ncaaf/kalshi_event_alignment.csv`, `kalshi_event_study_summary.csv`, and `kalshi_matched_event_study.csv` — corrected exploratory event study.
- `research/commentary_ncaaf/cfbd_official_drives.csv` — the 246 official source-drive-ID rows, kept separate from Kalshi segments.
- `research/commentary_ncaaf/ncaaf_candidate_discovery.csv` — all 8,887 transcript rows with deterministic phrase flags and exact source text.
- `research/commentary_ncaaf/ncaaf_review_queue_blinded.csv` — 144 rows ready for outcome-blind review.
- `research/commentary_ncaaf/ncaaf_review_coverage_by_game.csv` and `ncaaf_scaled_review_manifest.json` — game-level coverage, selection, and source hashes.

## What is established and what remains open

We have corrected and audited a reproducible offense-specific outcome target, retained separate official and reconstructed drive sources, and prepared broader candidate discovery across every matched game. We have **not** validated semantic extraction, measured predictive improvement, or shown a real-time or market advantage. The next evidence gate is completion of the blinded review by two independent reviewers, adjudication of disagreements, then a game-level chronological evaluation if the resulting count of reliable, aligned episodes is large enough.
