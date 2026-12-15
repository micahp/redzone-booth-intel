# Commentary semantics and audio linkage — 2026-10-26

## Objective

The keyword index answers **who or what was mentioned** at a coarse level: sport, game label,
team candidates, player candidates, and a few regex topic tags. The next layer should answer
**what the statement says about that subject, and what the commentator is doing with the
statement**, then make those observations usable while a game is live.

Here, “intent” means the communicative intent of the commentary—such as describing a play,
evaluating a player, explaining a tactical change, forecasting an outcome, or reacting. It does
not mean guessing a player's private mental intent. If an utterance does not support a reliable
interpretation, the extractor should return `unclear` rather than invent one.

This document records the existing pipeline and proposes an incremental path from archive
analysis to a live, auditable extractor. It does not authorize a trade or make commentary a
standalone trading signal.

## Data-quality implementation update — 2026-10-27

The capture-accounting and source-quality foundations below are now implemented in the working
tree:

- Both `commentary_ingest.py` and `broadcast_alpha.py` write append-only clip receipts to
  `data/orderflow/COMMENTARY_CAPTURE_LEDGER.jsonl`. Receipts include a per-run clip ID, source,
  route basis, WAV hash, measured duration, audio start/end, transcription result, and transcript
  path where one exists. Interrupted segments left in staging directories are accounted for on a
  later run.
- `commentary_quality_report.py` reports captured seconds, transcribed seconds, coverage, and
  status by source and route. It measures only clips recorded after ledger deployment; legacy
  transcript rows and WAVs lack a recoverable total-audio denominator, so they cannot yield an
  archive-wide transcription percentage.
- The source gate distinguishes an ESPN network match from a schedule-only candidate route.
  `--game auto` now resolves each clip from that clip's text, rather than letting a rolling window
  carry an old game identity into later speech. Unresolved and ambiguous multi-game clips stay out
  of the game feed.
- Transcript rows retain `clip_id`, audio timestamps, canonical scoreboard `game_id` when
  available, game-link method, and a conservative program-mode guess. Strong studio and replay
  phrases are saved to a context archive. The live
  reader filters rows labelled studio, replay, interview, promo, or unresolved. These rule-based labels have not yet
  been measured against human review; medium-confidence `live_game` labels still need auditing.

This closes the prospective accounting gap, not the historical one. A full-game run still needs a
source that is actually carrying that game and synchronized play-by-play and market records.

## Existing pipeline

### Transcript capture and game keying

- [`commentary_ingest.py`](../commentary_ingest.py) captures WAV segments and writes recognized
  text to `COMMENTARY_<UTC date>.jsonl`, plus per-clip receipts in the capture ledger. It queries
  active scoreboard games and `--game auto` assigns a match only when the current clip names both
  opponents. `--multi-game` scores candidate games by team and selected-player mentions; a tie or
  no match remains unidentified.
- The row's `game` is a display label such as `TEAM_A @ TEAM_B` or `Player A vs Player B`; it is
  not a stable scoreboard/event ID. The live scoreboard lookup has IDs available, but the
  transcript row does not preserve them. A live semantic observation should carry a canonical
  `game_id` as well as the human-readable label.
- [`extract_commentary_keywords.py`](../extract_commentary_keywords.py) reads 52 saved transcript
  files (42,984 rows in the 2026-10-26 archive), adds sport/game/source and candidate player/team
  matches, and applies broad regex topic tags. It is an entity-and-topic index, not a semantic
  interpretation of the commentary.
- [`live_event_feed.py`](../live_event_feed.py) publishes commentary rows to the agents' feed.
  This makes the transcription path live, but it currently does not run the broad semantic
  observation step described below.

### Semantic extraction already in the repository

- [`broadcast_alpha.py`](../broadcast_alpha.py) calls an LLM on a rolling transcript window and
  extracts a narrow set of soft signals: tilt/lock-in, fatigue, tactics, morale, and momentum. It
  emits a subject, quote, direction, and strength. It is useful precedent, but it is not a
  comprehensive account of all speech, and it only applies to that separate broadcast-alpha
  pipeline.
- [`booth_extractor.py`](../booth_extractor.py) and the [From the Booth engine report](FROM-THE-BOOTH-ENGINE-2026-07-16.md)
  provide a stronger downstream pattern: pinned game/team-sheet identity, content filtering,
  timestamped observations, evidence graphs, and a gated contract route. The replay is a curated
  four-game World Cup study, not a general multi-sport classifier.
- The [World Cup transcript study](WC-TRANSCRIPT-MINING-2026-07-16.md) found that generic soft
  signals did not reliably lead market prices. The useful cases needed specific facts, a causal
  explanation, the right settlement contract, and a still-valid price. The live system should
  preserve that evidence chain rather than turn a positive/negative label into an automatic trade.

## Proposed observation model

Keep the original transcript as the receipt. Emit zero or more structured observations that point
back to it. Separate **the subject**, **the content of the claim**, and **the speaker's
communicative intent** so that a team mention does not get mistaken for a team opinion.

Each observation should carry:

| Field | Purpose |
|---|---|
| `observation_id`, `transcript_id`, `clip_id` | Stable references to the extraction and its source text/audio segment. |
| `raw_ts`, `extracted_ts`, `extractor_version` | Preserve event/receipt timing and explain which model or rules produced the result. |
| `sport`, `game_id`, `game_label` | Keep sport scope and canonical game identity distinct from a display label. |
| `subjects[]` | One or more typed entities: sport, game, team, or player; include canonical ID, name, and the text alias that matched. |
| `claim_kind` | What is being asserted: play/event, condition/injury, lineup/role, performance evaluation, tactic, momentum, officiating, forecast, historical context, commercial/filler, or other. |
| `claim_text` and `quote` | Concise normalized statement plus the exact supporting transcript text. The quote must occur in the source row. |
| `communicative_intent` | Describe/report, evaluate, explain, forecast, recommend, speculate, quote another person, react, historical comparison, or unclear. |
| `modality` | Observed fact, opinion, prediction, question, hypothetical, or uncertain. This prevents a forecast from being stored as a completed event. |
| `stance_by_subject` | Positive/negative/neutral/unclear toward the named subject, kept separate from market direction. |
| `confidence` and `unresolved_reason` | Confidence by entity and interpretation; preserve ambiguity instead of forcing a label. |

Example: “He has stopped making the run down the right; they’re leaving the fullback isolated.”
could produce a player/team subject pair, a `tactical` claim, the exact quote, an `explain` intent,
and an uncertain or negative stance for the team. It should not become a claim that the player is
injured unless the text says so.

Observations should be attached to a short transcript window, then grouped into an episode for a
game and subject. A later observation can confirm, contradict, or add a cause to an earlier one.
That reuses the evidence-graph approach in `booth_extractor.py` and avoids treating overlapping
30-second chunks as independent evidence.

## Make archive analysis improve live extraction

The historical corpus should be used to design and evaluate the algorithm, not become a
one-off retrospective classification report:

1. **Define a small label guide.** Sample rows across sport, source, identified/unidentified game,
   and player/team/game scope. Mark the exact quote, subject, claim kind, communicative intent,
   modality, and whether the inference is supported. Include examples of ambiguous pronouns,
   historical references, studio talk, ads, and ASR errors.
2. **Run a structured extractor on that sample.** Require exact source quotes, allow multiple
   observations per row, and allow `unresolved`/`unclear`. Compare its labels with the human sample
   and revise the schema before processing the full archive.
3. **Measure the errors that matter.** Report entity resolution, claim/intent accuracy,
   unsupported claims, missed observations, and latency separately. Don't let an aggregate
   sentiment score hide a wrong game or wrong player.
4. **Use the same versioned extractor live.** After each transcript chunk, attach `clip_id` and
   stable `game_id`, reuse recent context for pronouns and references, and write append-only
   observation receipts. Mark an output as delayed context if extraction is too late for the
   market event.
5. **Keep trading downstream.** The extractor produces evidence, not orders. Any later alert must
   still resolve the exact contract and settlement semantics, require a causal evidence chain,
   and check current price freshness and whether the move has already happened.

An initial live taxonomy can be common across sports, with sport-specific `claim_kind` values added
only when examples show that a common label loses useful detail. Keep play-by-play facts separate
from commentary about the play. Also distinguish sentiment toward a subject from a prediction
about an outcome or an actionable recommendation.

## Do embeddings belong in step one?

Not yet. Structured extraction is the direct way to recover who said what, about which entity,
and whether it was a fact, opinion, explanation, or forecast. Embeddings do not supply stable game
IDs, resolve subjects by themselves, or prove that a claim is supported by a quote.

Embeddings become useful if the reviewed archive reveals a concrete need to search for semantically
similar statements, cluster recurring themes that the label guide missed, or retrieve comparable
historical episodes. If added, they should complement—not replace—the structured observations,
entity IDs, exact quote, and timestamp. The evaluation should show that they expose useful classes
or improve retrieval before we keep them in the live path.

## Audio-to-transcript accounting

The existing inventory found 1,493 retained WAV files: 1,322 in broadcast-alpha work directories,
170 in commentary-ingest temporary directories, and one test capture. The rows written by both
pipelines lack `clip_id`, segment filename/index, audio hash, or a persistent processing status.
Thus there are currently **no deterministic clip-to-transcript-row links** in the stored schemas.

There is one coarse exception: all 1,322 broadcast-alpha WAVs sit in nine `_work_<tag>` directories
whose tags also identify transcript files. That links an audio file to a broadcast session, not to
any particular transcript line. The 170 commentary WAVs are under randomly named
`commentary-*` directories; date and modification time can suggest nearby transcript rows but
cannot establish a match. The one-shot test WAV has no persisted transcript row by design.

The largest session mismatch is `_work_20260809_LCUP_PORAME`: 1,014 retained WAV files versus 93
transcript rows. Their modification times extend well beyond the last transcript timestamp. This
is strong evidence of a coverage gap, but the missing clip IDs mean we cannot accurately classify
each file after the fact. The inventory's full file counts and retention notes are in
[`INVENTORY-commentary-audio-2026-10-26.md`](INVENTORY-commentary-audio-2026-10-26.md).

The implemented ledger distinguishes captured audio seconds, successfully transcribed seconds,
filtered ads, ASR failures, no-speech chunks, and interrupted segments. Transcript rows use the
same `clip_id`; semantic observations should continue to carry it. For legacy files, report only
session/time associations that can be justified; don't infer a per-clip transcript match from
close timestamps alone.

## Recommended implementation order

1. Audit the program-mode rules against a human-labelled sample across sports and sources.
2. Add canonical `game_id` to transcript rows at game resolution time, keeping `game_label` for
   display. Preserve unresolved and ambiguous matches explicitly.
3. Implement and evaluate the structured claim/intent extractor on a stratified archive sample.
   Reuse the signal/evidence-graph patterns already in the repository instead of adding a parallel
   sentiment-only pipeline.
4. Run the same versioned extractor in the live post-transcription path. Add embeddings only if
   evaluation identifies a retrieval or discovery problem they solve.
