# redzone-booth-intel

Turn live sports broadcast audio into structured, speaker-level data: **who said what, about which game, team, player and play, and when.**

The starting point is NFL RedZone and single-game NFL broadcasts. The audio is captured from the desktop and transcribed with Whisper. From there the work is:

1. **Identify every speaker.** That means the RedZone studio host, each game's play-by-play voice, analyst and sideline reporter, the referee's penalty announcements, and ads, studio shows and interviews.
2. **Tie each line to the game and play** it is about, using league play-by-play with wall-clock times.
3. **Classify what is said**: scheme and tendencies, injuries, fourth-down and other situational decisions, standings and scores.
4. **Build qualitative team and coach tendency profiles** from what the booths say. These are a natural-language complement to tendency profiles sampled from play-by-play rows.

## What is in this first commit

`pmt-base/` holds the transcript and commentary analysis previously done in the `prediction-market-trading` repo, copied from its `origin/main` at commit `e2e6cbd` with paths unchanged. It is the base this project builds on. It covers the October 2026 multi-sport commentary archive (about 43,000 transcript rows) and the July 2026 World Cup broadcasts.

### Reports (`pmt-base/docs/`)
| Report | What it found |
|---|---|
| `COMMENTARY-CORPUS-INSIGHT-REPORT-2026-10-26.md` | Commentators explain *mechanisms* (a coverage scheme forcing a QB out of the pocket, a hitter missing one pitch type). These are testable observations; sentiment is not. Descriptive only, with no outcome test. |
| `COMMENTARY-EVIDENCE-LIBRARY-2026-10-26.md` | Quoted, timestamped examples per sport, including NFL-01 to NFL-04. RedZone game labels need checking because the feed switches games. |
| `COMMENTARY-CONTENT-AUDIT-2026-10-26.md`, `COMMENTARY-KEYWORD-RESULTS-2026-10-26.md` | What the archive contains, plus player and team keyword counts. |
| `COMMENTARY-COLLECTION-COVERAGE-2026-10-26.md`, `INVENTORY-commentary-audio-2026-10-26.md`, `COMMENTARY-DATA-QUALITY-2026-10-27.md` | Capture coverage and audio inventory. Transcript rows carry the transcription time, not the audio time, and there is no complete audio denominator. |
| `COMMENTARY-UNIDENTIFIED-SOURCE-AUDIT-2026-10-27.md` | Audit of rows whose source game was unknown. |
| `HISTORICAL-COMMENTARY-PREDICTIVE-FEASIBILITY-STUDY-2026-10-27.md` | Enough data for a small event study, but no valid held-out forecast comparison. The main blocker is missing utterance event times. |
| `COMMENTARY-NCAAF-RETROSPECTIVE-EXPERIMENT-2026-10-27.md`, `COMMENTARY-NCAAF-OUTCOME-VALIDATION-SCALED-REVIEW-2026-10-27.md` | NCAAF commentary vs next-drive outcomes. Insufficient evidence; the labels were corrected and a 144-row blinded review queue was built across 37 games. |
| `WC-TRANSCRIPT-MINING-2026-07-16.md` (+ `TASK-wc-transcript-mining.md`) | Generic booth signals did not lead the market (33.5% directional at +5 min). Specific, causal reads mapped to the right contract did. |
| `PLAN-commentary-semantics-and-audio-linkage-2026-10-26.md` | Plan for linking transcript semantics back to audio. |
| `PLAY-BY-PLAY-SOURCES.md` | Play-by-play data sources. |

### Code and data
- `pmt-base/extract_commentary_keywords.py`: categorizes commentary and extracts roster-backed player and team keywords.
- `pmt-base/commentary_source_audit.py` (+ `test_commentary_unidentified.py`): marker-based audit of unidentified-source rows.
- `pmt-base/wc_transcript_mining.py`: reproducible joins for the World Cup study.
- `pmt-base/broadcast_corpus.py`: joins whisper signals to the market price tape.
- `pmt-base/research/commentary_ncaaf/`: NCAAF experiment scripts and result CSVs.

These scripts were written inside `prediction-market-trading` and may import modules or read data paths from that repo. Treat them as reference until each one is ported.

## Lessons carried forward
- **Event time is everything.** The October archive could not support a forecast test because rows lacked audio start and end times. The new capture records segment start and end times and keeps the 30-second WAV chunks, so each line can be traced back to its audio.
- **Mechanisms, not sentiment.** The useful content is causal explanation tied to a subject and a game state.
- **Game attribution must be checked on RedZone.** Its audio switches between games.

## Repository layout
- `capture/`: desktop-audio recorder (`record_loop.ps1`) and live Whisper transcriber (`transcribe_live.py`). Live runs still start from `Documents\redzone_transcripts`; these are tracked copies.
- `speakers/`: voice embeddings (`speaker_embed.py`, SpeechBrain ECAPA, CPU), per-day speaker clustering (`cluster_day.py`) and game attribution of voice clusters (`attribute.py`).
- `reference/`: 2026 weeks 11–14 broadcast crews per game (source URLs inside) and team-name patterns.
- `experiments/2026-11-team-style/`: Nov–Dec 2026 qualitative team and coach style analyses from RedZone and single-game transcripts.
- `experiments/2026-12-13/`: fourth-down extraction vs ESPN play-by-play, RedZone vs single-game scheme talk, and host vs booth separation by voice. See `RESULTS.md`.
- `pmt-base/`: the prior analysis from `prediction-market-trading` (above).
- `data/` (ignored): ESPN pulls (`games.json` with networks and officials, play-by-play per game) and clustering outputs.

## Status (2026-12-15)
- The RedZone host is identified by voice (99% of host segments in one cluster at 98% purity; 0 of 3,945 single-game segments match). Speaker-tagged transcripts are in `E:\redzone_transcripts\<day>\transcript_speaker.txt`.
- Dec 6 booth voices cluster into 28 speakers. For 19, the teams named and the ESPN plays happening while they speak point to the same game.
- Next: link the same crew's voice across weeks (crews change games each week), name voices from the crew schedule, identify referees from penalty announcements.

## Data
Audio, transcripts and embeddings are not stored in git. They live on the capture machine (`E:\redzone_transcripts\<day>\`).
