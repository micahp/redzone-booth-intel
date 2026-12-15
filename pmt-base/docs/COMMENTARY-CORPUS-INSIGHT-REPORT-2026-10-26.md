# Commentary corpus insight report — 2026-10-26

## Executive findings

The archive contains useful information beyond sentiment and play-by-play. In reviewed passages,
commentators explain mechanisms: a press changes the opponent's options; a coverage scheme lets
pressure force a quarterback out of the pocket; a hitter repeatedly misses a particular pitch;
injury or movement limits what a player can do; a coach may need to change how a target is used.
These are testable kinds of observations because they name a subject, a game mechanism, and often a
time or state.

The strongest research opportunity is to preserve those mechanisms and their evidence, then test
them against the next relevant event. “Team looks good” or positive/negative sentiment is too vague
and is not the same as a change in win probability.

This is a descriptive first pass, not proof of predictive value. The historical archive and its
keyword index provide broad counts, and a 65-row cross-stratum spot check plus the evidence library
provide examples. This review does not measure extraction accuracy, estimate corpus-wide category
prevalence, or run an outcomes backtest.

## Corpus and review method

- The saved index contains **42,984 rows across 52 transcript files**: 39,123 live commentary rows
  and 3,861 `broadcast_alpha.py` rows.
- The existing index reports 16,453 unresolved live-commentary rows (38.3%). 16,406 are from
  Tennis Channel 2.
- I selected **65 rows** deterministically: two per each of 33 `(sport label, source, identity
  state)` strata, using the lowest SHA-256 rank of the index record ID for seed
  `commentary-sample-v1`. A one-row stratum contributes one row. This makes the spot check span
  sports, sources, identified and unidentified live text, multi-game RedZone text, and
  `broadcast_alpha` session tags. It intentionally over-samples small strata, so sample counts are
  not estimates of overall prevalence.
- Each row was read for one or more content types, whether it described current play or a broader
  pattern, the speech act (report, evaluation, explanation, prediction, or speculation), subject
  certainty, and transcript quality. The **Evidence Library** preserves selected exact excerpts and
  their source line and timestamp.
- This is a single-pass research coding, not an independently adjudicated human gold set. Labels
  are descriptive and must not be used as measured precision/recall.

## What the current index says—and what it does not

The current extractor reports these overlapping regex topic matches:

| Topic tag | Rows |
|---|---:|
| General commentary | 24,380 |
| Play/performance | 8,803 |
| Score/result | 8,767 |
| Momentum/tactics | 2,327 |
| Lineup/roster | 1,466 |
| Injury/availability | 1,351 |
| Broadcast break | 566 |

These are text-pattern hits, not reviewed claims. A line about a tactical cause can be tagged
`general_commentary`; a commercial can contain sports terms; the same row can mix event narration,
opinion, history, and a forecast. The sample confirms that regex totals are useful for finding
candidate passages, not for declaring their meaning.

The current index's raw sport labels are also not fully reliable:

| Current index label | Rows | Review note |
|---|---:|---|
| Tennis | 21,708 | All from Tennis Channel 2; 16,406 have no match label |
| NCAAF | 9,133 | 9,097 game-labeled; 36 unidentified |
| MLB | 3,689 | All game-labeled in the index |
| NBA | 2,459 | 10 unidentified |
| Soccer | 2,376 | Six World Cup sessions |
| Esports | 1,485 | Includes both files tagged `LCUP`, which are not both esports |
| NFL | 1,274 | Includes specific-game TV/radio rows and a multi-game RedZone feed |
| NHL | 860 | One unidentified row; a few sampled transcript names are ASR-uncertain |

`extract_commentary_keywords.py:broadcast_metadata()` assigns every filename containing `LCUP` to
esports. The `20260809_LCUP_PORAME` transcript describes Portland Timbers and Club América through
the match and post-match discussion; it is soccer. The `20260805_LCUP_ASLMIA` session includes
Inter Miami match commentary (for example at 02:02:19Z), followed later by a transition to ESPN
Radio talk (for example at 03:16:20Z). The current filename-level sport label therefore moves 390
rows into esports, and a single session tag also hides within-file content changes. The actual
number of event-linked soccer rows in that mixed file needs row-level coding; it is not valid to
relabel all 297 rows as soccer.

## What commentators are saying

The pilot review found these observation patterns. The short quotations and line references are
in the [Evidence Library](COMMENTARY-EVIDENCE-LIBRARY-2026-10-26.md).

### Tennis

Tennis has the most text and the most severe game-linkage problem. Of its 21,708 rows, 5,302 have a
match label and 16,406 do not. The unidentified sample is mixed: some lines clearly describe a
live score or a player's response, while others are previews, historical injury discussion, or
studio-style analysis. It is wrong to call every unresolved line a failed match assignment.

The strongest tennis passages describe a *specific interaction*: Ostapenko's aggression was
working, but Kartal's depth and consistency were dictating the match; another passage says a seeded
player might be vulnerable after a long swing. The latter is explicitly conjecture, not measured
fatigue. Other lines discuss movement to a low ball and body language. These are more informative
than general sentiment, but tennis player names are frequently mistranscribed and many rows cannot
yet be linked to a match.

### NFL

The NFL sample contains direct physical-status reports and causal play explanations. One broadcast
reports a lineman down and hurt, then connects it to the Ravens' season-long line problems. Another
describes coverage holding receivers long enough for pressure to force a quarterback out of the
pocket. RedZone also relays an injury-status report while switching among games. Such statements
can be useful only if we retain whether they are current observations, reported status, or analysis,
and attach them to the right play and game.

### NCAAF

NCAAF has 9,133 rows, with 9,097 game-labeled. The sample includes a lower-leg limitation described
alongside visible limping, and an analyst arguing that an offensive coordinator should change how
the team uses a target who is not getting involved. Those are distinct claims: one is a reported
condition, the other an evaluation and recommended adjustment. The commentary also frequently
mixes historical player context with the current drive. Commercials remain present in the same
source files.

### MLB

The clearest MLB hypothesis in the sample is pitch-sequence information. Commentators describe a
batter repeatedly missing a pitch type and a manager trying to raise the opposing starter's pitch
count so he cannot reset. Another passage evaluates a pitcher's change in splitter usage and
location after joining a team. If validated against pitch-level feeds, these could be tested on
subsequent plate appearances or pitcher workload. Some selected transcripts have substantial ASR
damage, so the pitch and player identity need independent checking.

### NBA

The NBA passages include lineup-dependent roles and coaching adjustments: when stars sit, a player
may be asked to create offense; a coach is quoted as likely to use wing stoppers more. This is
context that a box score alone may not encode as an explicit intended adjustment. The sample also
contains name corruption, so the player must remain unresolved when the quote does not identify
them reliably.

### NHL

NHL commentary is rich in immediate event sequences. One passage explains why the Red Wings do not
want to open the Devils' rush game, then narrates a poke check leading to a two-on-one. Another
calls a close-range miss a “freebie” and evaluates the execution. The first can become a tactical
observation; the second is an opinion about one play. The archive is much smaller than tennis or
NCAAF, and no signal rate should be inferred from the spot check.

### Soccer

Soccer contains some of the most explicit strategic language. In Norway–England, the commentator
describes Norway stepping up pressure after a hydration break and contrasts it with their earlier
deeper position. In Argentina–Spain, the analyst attributes Argentina's lack of possession and
options to Spain's pressure. During Norway–England extra time, the broadcast reports Haaland
receiving treatment on his left leg, then explicitly says it cannot speculate that he is injured.
That is an important distinction between observed evidence and diagnosis.

The `LCUP` files add both useful soccer content and contamination. Portland–Club América commentary
describes Portland being kept in its defensive third and unable to use the wings; the Inter Miami
session later changes from match coverage to other ESPN Radio programming. Match/session boundaries
must be corrected before those rows can be used for a soccer-specific count or experiment.

### Esports

The confirmed Dota 2, League of Legends, and Call of Duty transcript files discuss draft choices,
item and cooldown timing, map angles, player roles, and performance under pressure. For example,
the MSI commentary discusses pivoting away from a matchup, and later calls HLE's compositions a
problem as a flank develops. A CDL panel labels one player as having an off series while predicting
a rebound. These are useful, domain-specific observation types; however, many game terms and names
are badly transcribed. Until the `LCUP` metadata problem is fixed, the index's esports total
overstates the verified esports corpus.

## Cross-sport conclusions

1. **The most distinctive information is causal.** “Coverage holds the route, pressure forces the
   quarterback out”; “the press removes passing options”; “the batter is late on a pitch type”; or
   “opponent depth neutralizes aggression” contain a mechanism that can be represented and tested.
2. **Condition statements need evidence and modality.** A reported injury timeout, visible limp,
   treatment, or movement limitation differs from an analyst guessing that someone may be tired.
   Negative performance language alone is not evidence of injury.
3. **Current-play facts and persistent patterns are both present.** Current-play markers include
   score/clock, a shot or pass, a substitution, or an injury stoppage. Pattern markers include
   “all game,” “so far this year,” “in this series,” repeated pitch type, or an adjustment expected
   to continue. The sample shows both, often in the same 30-second row.
4. **Problems-before-consequences cannot yet be counted.** Some passages state a weakness and its
   immediate consequence together, but often the commentator is narrating after the play. A valid
   rate requires a coded timeline with the observation timestamp, event timestamp, and a defined
   future horizon.
5. **Contradictions and revisions are not measurable from this pass.** A single row can mix an
   assessment with countervailing history, as in “Argentina are rattled” followed by reminders of
   earlier comebacks. Transcript rows have no speaker IDs, so revisions by the same person cannot
   be separated reliably from another speaker's view.
6. **Richest is not the same as most predictive.** The qualitative sample found unusually explicit
   tactical mechanisms in soccer, tennis, NCAAF, MLB, and esports, plus useful player-status
   reporting in NFL/NCAAF. Tennis has the most volume but the weakest match linkage. The current
   data do not justify a statistical league ranking.

## What the immediate research establishes

- The corpus contains tactical explanations, player/team evaluations, injury and movement reports,
  live-game events, forward-looking opinions, historical context, commercials, and studio or
  unrelated programming.
- The source transcript and row timestamp are strong evidence receipts; the model's meaning,
  sport label, subject identity, and game identity are not automatically ground truth.
- An observation should retain separate fields for `claim_type`, `speech_act`, `modality`,
  `subject`, `game_id`, `current_vs_historical`, `quote`, `source_file`, `line`, `ts`, and an
  ASR/identity confidence or unresolved status. Episodes should group repeated statements before
  any model treats them as independent evidence.
- We have **not** evaluated Brier score, log loss, calibration, or incremental predictive value.
  The next stage should start with a human-adjudicated sample of claims and game links, then select
  one narrow outcome (for example next service break after a tennis tactical observation or next
  drive result after a football pressure/availability observation). It should not start with
  commentary polarity or a full-corpus model pass.

## Limitations

- One reviewer pass and 65 stratified rows do not establish extraction accuracy or category
  prevalence.
- The existing keyword index can miss a relevant subject when ASR mangles the name, and can assign
  a candidate name to unrelated context.
- The two `LCUP` session files reveal filename-level sport errors and within-session topic drift;
  individual rows in those sessions need review before sport-level aggregation.
- Broadcast-alpha rows carry a timestamp and transcript file, but the transcript schema has no
  stable audio clip ID or speaker diarization.
- No model predictions or market/outcome joins were performed in this immediate deliverable.
