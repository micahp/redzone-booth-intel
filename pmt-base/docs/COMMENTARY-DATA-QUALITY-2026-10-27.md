# Commentary data quality — 2026-10-27

## What the historical archive can and cannot tell us

The 42,984 saved transcript rows do not provide an archive-wide audio transcription percentage.
The collectors did not retain a receipt for every captured segment, so there is no complete
historical audio-seconds denominator. The retained WAV inventory is incomplete staging data and
cannot stand in for all audio captured. See the [audio inventory](INVENTORY-commentary-audio-2026-10-26.md).

## Prospective capture accounting

`commentary_ingest.py` and `broadcast_alpha.py` now append per-clip events to
`data/orderflow/COMMENTARY_CAPTURE_LEDGER.jsonl`. Each receipt carries a run and clip ID, source,
route basis, WAV hash, measured duration, audio start/end, and processing result. Transcript rows
carry the same clip ID and audio times. The ledger records filtered ads, no-speech chunks, ASR
errors, unresolved game identity, clips recovered from interrupted staging directories, and whether
audio was deleted after processing or retained after interruption/failure.

Use `python3 commentary_quality_report.py` for measured coverage. Its percentage is
successfully-transcribed audio seconds divided by audio seconds with a known duration in the
ledger. It reports filtered audio and failures separately. Legacy WAVs without a run manifest are
encountered on a later restart are recorded as legacy orphans and excluded from this prospective
percentage. This does not yet inventory every untouched historical WAV on disk.

## Retrospective Tennis Channel 2 source audit

The reproducible audit in [`TC2-SOURCE-QUALITY-AUDIT-2026-10-27.md`](TC2-SOURCE-QUALITY-AUDIT-2026-10-27.md)
scanned all 16,406 Tennis Channel 2 rows that lacked a game ID. Literal content markers found:

| Marker | Rows | Share |
|---|---:|---:|
| Live-game action language | 2,927 | 17.8% |
| Studio/show language | 148 | 0.9% |
| Interview language | 1 | <0.1% |
| Replay language | 1 | <0.1% |
| Promo language | 17 | 0.1% |
| Commercial ad language | 0 | 0% |
| No configured marker | 13,312 | 81.1% |

These are rule matches, not validated content labels. The sample contains unmistakable live tennis
commentary, such as `UNIDENTIFIED_COMMENTARY_20261009.jsonl:38`, as well as a player interview
(`UNIDENTIFIED_COMMENTARY_20261021.jsonl:596`), a pickleball promo
(`UNIDENTIFIED_COMMENTARY_20261017.jsonl:152`), and tournament/workload discussion
(`UNIDENTIFIED_COMMENTARY_20261015.jsonl:42`) that the rules did not catch. Therefore the
`unclassified` count does not mean unrelated programming, and the marker counts understate studio
and promo material. The audit supports two
separate conclusions: some unidentified rows are definitely game commentary, while the majority
still need better semantic or human classification before their content type is known.

The remaining sources have 47 unidentified rows across 17,233 transcripts (0.3%). Literal
markers found in those rows were 7 live-game-action matches and 40 unclassified rows, spread across
ESPN (23), FS1 (14), and NBA TV (10). That pattern supports treating the identity gap as
source-concentrated: the broader unresolved-content problem is Tennis Channel 2, while the other
feeds have a small number of likely game-name/ASR misses that can be reviewed separately. The
[all-source audit](COMMENTARY-UNIDENTIFIED-SOURCE-AUDIT-2026-10-27.md) records the source cross-tab.

## Keep content type separate from game identity

The capture row has two independent fields:

| Field | Example values | Meaning |
|---|---|---|
| `game_identity_status` | `text_matched`, `route_assigned`, `unidentified`, `route_text_mismatch` | Whether the clip can be joined to a game, and how. |
| `program_mode` | `live_game`, `studio`, `replay`, `interview`, `promo`, `commercial`, `unclassified` | What kind of programming the text appears to describe. |

The source router records `network_match` for an ESPN network-to-game match and
`schedule_candidate` when it only knows that the sport is live. The latter is not treated as proof
that the channel carries that game. Studio, replay, interview, and promo phrase rules are conservative but unreviewed;
their labels and medium-confidence live-game labels need a human evaluation sample. New captures
labelled studio, replay, interview, promo, or unclassified are kept for review and excluded from the trading feed.

For `--game auto`, game resolution now uses the current chunk alone. A recent rolling text window
could otherwise preserve a match identity through unrelated studio speech. Unresolved text is
retained in its own archive. A multi-game source that names no unique game is also kept unresolved,
not filed under the channel name as if that were a game.

## Scheduled end-to-end run

The next source-backed run is Detroit at New York (ESPN game ID `401909878`), scheduled for the
October 27 US game date and listed on NBC. The minute source gate is already configured for NBC and
records its route as `network_match`. A read-only observer is running in tmux session
`commentary-e2e-detny`; it begins pregame sampling at `2026-10-27T23:45:00Z` and records ESPN
play-by-play plus Kalshi YES-book snapshots for:

- `KXNBAGAME-26OCT27DETNYK-DET`
- `KXNBAGAME-26OCT27DETNYK-NYK`

Observer output: `data/orderflow/COMMENTARY_E2E_401909878_20261027.jsonl`. The broadcast gate writes
clip receipts and transcripts separately; these join through `game_id` and audio timestamps.
This run has been scheduled, not completed. After the game, inspect both outputs and check whether
NBC audio actually decoded, how many captured seconds received text, whether transcript clips
matched the game, and whether PBP and market samples span the same game interval. No orders are
placed by the observer.
