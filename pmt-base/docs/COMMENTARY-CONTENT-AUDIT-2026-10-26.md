# What the commentary archive is saying — 2026-10-26

## Scope

This is an empirical content audit of the saved commentary, not just an audit of the transcription
code. It joins the entity index back to source rows, reviews representative game/player/team
excerpts across the sports, and aggregates the semantic signal files already produced by
`broadcast_alpha.py`.

The archive contains 42,984 transcript rows across eight sports. The samples below show the kinds
of things the broadcasts discuss; they are not a human semantic label for every row. The current
regex topic tags are useful counts, but they are not ground-truth classifications.

## Corpus-level findings

- **16,453 rows (38.3%) are unidentified by game.** The sport is often known from the feed, but
  these rows cannot reliably be attached to one current game.
- The keyword extractor tagged **24,380 rows (56.7%) as `general_commentary`**. That bucket
  includes substantive analysis because the current tagger is a small regex list. For example,
  a tennis line advising a player to move toward a low volley is tagged `general_commentary`
  (`COMMENTARY_20261004.jsonl:632`).
- Other overlapping tags include play/performance (8,803), score/result (8,767),
  momentum/tactics (2,327), lineup/roster (1,466), injury/availability (1,351), and broadcast
  breaks (566). A row may receive more than one tag.
- The actual transcripts mix immediate play-by-play with tactical explanation, player evaluation,
  injury/availability, score and clock state, prior-match history, previews, interviews, studio
  segments, and commercials. A named player or team is not necessarily being discussed in the
  current game.

## What the game, team, and player excerpts contain

These are examples from the 30-second live-commentary rows. The source locator is the transcript
file and its 1-based JSONL line number in the local data archive.

| Sport / game | What the line is doing | Example locator |
|---|---|---|
| NCAAF — Ohio State @ Iowa | Reports a player injury and official timeout, then anchors it to quarter, clock, and score. This is both a player-condition observation and game-state context. | `COMMENTARY_20261003.jsonl:506` |
| NFL — Baltimore @ Atlanta | Describes a forced fumble as a sudden reversal, then separately reports an offensive-lineman injury and Baltimore's broader line problems. This mixes play fact, game interpretation, and availability. | `COMMENTARY_20261012.jsonl:124`, `:143` |
| MLB — Milwaukee @ San Diego | Follows outs and a wall catch, describes Milwaukee nearing the end of the game, and names the pitcher trying to close it. The surrounding broadcast also discusses starter length and bullpen usage. | `COMMENTARY_20261008.jsonl:479` |
| NBA — Philadelphia @ Boston | Combines the current lead and free throws with a three-point play, then shifts into player evaluation and roster history. One chunk can contain both live events and background commentary. | `COMMENTARY_20261011.jsonl:98` |
| NHL — New Jersey @ Detroit | Tracks puck movement, a two-on-one rush, a shot/save, and the next defensive action. This is mostly continuous game-state narration. | `COMMENTARY_20261013.jsonl:1018` |
| Tennis — Ostapenko vs Kartal | Gives a causal tactical read: Ostapenko's aggression helped, but Kartal's depth and consistency are controlling the point; the commentator recommends patience. | `COMMENTARY_20261017.jsonl:844` |
| Tennis — unidentified match | Reports a player moving from 3–1 down to a break lead at 4–3. It is a useful game-state observation, but its row has no game label. | `UNIDENTIFIED_COMMENTARY_20261014.jsonl:101` |

The [full keyword breakdown](COMMENTARY-KEYWORD-RESULTS-2026-10-26.md) lists every matched player
and team keyword with transcript-row and occurrence counts.

The daily logs therefore contain more than sentiment. They include event facts, tactical causes,
player/team assessments, forecasts, and context that may refer to earlier matches. The same chunk
can contain several of these, so the output should allow multiple observations with separate
quotes and subjects.

## What the existing semantic signal files say

The 11 saved `*_signals.jsonl` files contain 3,505 model-extracted claims from World Cup and
esports broadcasts. These are the only saved per-claim semantic annotations across those
broadcast-alpha sessions; they cover a narrow “soft signal” prompt, not every statement in the
transcripts. The From the Booth replay is a curated four-game study rather than a corpus-wide
annotation set.

| Existing signal type | Records | Share |
|---|---:|---:|
| Momentum | 1,284 | 36.6% |
| Tactical | 923 | 26.3% |
| Morale | 854 | 24.4% |
| Fatigue | 231 | 6.6% |
| Lock-in | 133 | 3.8% |
| Tilt | 73 | 2.1% |
| Injury | 6 | 0.2% |
| Body language | 1 | <0.1% |
| **Total** | **3,505** | **100.0%** |

Momentum, tactical, and morale labels make up **87.3%** of these records. The prompt asked for six
types, but the saved output also contains six `injury` and one `body_language` records; the parser
accepts these extra values instead of enforcing the declared enum. Three records use `neutral`
direction even though the prompt asks for bullish or bearish. This is a concrete reason to validate
structured outputs before using them live.

The most frequent subjects are Argentina (501), England (390), France (222), Switzerland (171),
VP (154), Spain (149), HLE (135), Falcons (130), LGD (123), and BLG (118). These are raw model
subject strings, not a canonical-ID count.

Examples show the kinds of interpretation it is already attempting:

- In Dota 2, a VP line about clearing vision and using Aegis is labeled tactical and bullish; other
  lines discuss rotations and whether a team is under time pressure.
- In Colombia–Switzerland, the booth says key Colombian players look less explosive; the saved
  model output calls that fatigue and bearish for Colombia.
- In Norway–England, Haaland receiving treatment on his left leg and Stones struggling to get
  back are extracted as injury-related bearish observations.

Those examples also show why “intent” needs its own field. A commentator can report an event,
explain a tactic, predict what comes next, or express an opinion. The current model's bullish /
bearish direction is not the same thing as the commentator's communicative intent, and its
interpretation can go beyond the quote.

## What this implies for live extraction

The archive suggests an observation record should distinguish at least:

1. **Subject:** sport, game, team, player, or unresolved entity, with a canonical ID and game ID.
2. **Claim:** event/play, score/state, injury/availability, lineup/role, performance evaluation,
   tactics, momentum, forecast, historical context, or broadcast filler.
3. **Communicative act:** report, evaluate, explain, forecast, recommend, speculate, quote, react,
   or unclear.
4. **Modality:** observed fact, opinion, prediction, question, hypothetical, or uncertain.
5. **Evidence:** exact supporting text, source transcript ID/line, audio `clip_id`, and raw/extraction
   timestamps.

The live extractor should allow multiple claims per chunk, attach pronouns only when recent context
resolves them, and leave ambiguous game/entity/intent assignments unresolved. It should preserve
facts separately from the commentator's analysis and any later trading thesis. The existing
evidence-graph and contract gates in the From the Booth work are a downstream pattern; a commentary
classification should not directly place or recommend a trade.

Embeddings were not run for this audit. The archive already shows the immediate need: reliable
claim, subject, and intent labels with quote-level evidence. Embeddings may later help cluster
repeated tactics or retrieve similar historical episodes if a reviewed sample shows that
structured labels miss useful themes.

## Limits

- The 42,984-row archive has keyword and regex-topic annotations, not verified semantic labels.
- `broadcast_alpha` signal labels are model output without a human precision/recall evaluation;
  their distribution reflects the prompt as much as the underlying speech.
- ASR quality is uneven. Some sampled lines contain corrupted names or clauses, so entity matches
  can be right for the speaker's intended name while the quoted transcript is still unreliable.
- This audit is descriptive. It does not establish that an extracted claim predicts a price move or
  supports a wager.
- Audio clips still lack stable clip IDs in the saved transcript schemas; clip-level accounting is
  described in [`PLAN-commentary-semantics-and-audio-linkage-2026-10-26.md`](PLAN-commentary-semantics-and-audio-linkage-2026-10-26.md).
