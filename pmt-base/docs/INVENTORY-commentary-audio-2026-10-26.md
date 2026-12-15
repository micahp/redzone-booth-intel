# Commentary and Audio Inventory

**Audit time:** 2026-10-26 17:15 UTC
**Scope:** `data/orderflow/` and `data/broadcast/` in this repository.
**Method:** Counted JSONL records, file sizes, mtimes, and WAV headers. Audio payloads were not
played or transcribed.

## Summary

| Category | Files | Records / size |
|---|---:|---:|
| Identified live commentary (`COMMENTARY_YYYYMMDD.jsonl`) | 24 | 22,670 rows; 10.97 MiB |
| Unidentified live commentary (`UNIDENTIFIED_COMMENTARY_YYYYMMDD.jsonl`) | 17 | 16,453 rows; 6.09 MiB |
| Broadcast-alpha transcripts (`*_transcript.jsonl`) | 11 | 3,861 rows; 1.79 MiB |
| Broadcast-alpha extracted signals (`*_signals.jsonl`) | 11 | 3,505 rows; 0.83 MiB |
| WAV audio files, all locations | 1,493 | 1,347,621,464 bytes; 1.255 GiB |

The 41 live-commentary files contain 39,123 rows (17.06 MiB). The identified set names 142
games. JSONL parsing found no malformed rows. No commentary or broadcast transcription process
was running at audit time.

## Live commentary by sport

These are the text rows merged into the agents' commentary feed. Dates below are UTC filename
dates.

| Sport | Rows |
|---|---:|
| NCAAF | 9,097 |
| Tennis | 5,302 |
| MLB | 3,689 |
| NBA | 2,449 |
| NFL | 1,274 |
| NHL | 859 |
| **Total identified** | **22,670** |

Identified rows by source:

| Source | Rows |
|---|---:|
| IPTV FS1 | 6,872 |
| IPTV TennisChannel2 | 5,302 |
| IPTV ESPN | 3,978 |
| IPTV ESPNU | 2,914 |
| IPTV NBATV | 1,661 |
| IPTV NBC | 853 |
| Radio WBNS 97.1 Ohio State network | 456 |
| NFL RedZone | 452 |
| Radio KFAN | 182 |

The 16,453 unidentified rows have no game tag. Their sources are TennisChannel2 (16,406), ESPN
(23), FS1 (14), and NBATV (10).

### Daily live-commentary row counts

| UTC date | Identified | Unidentified |
|---|---:|---:|
| 2026-10-03 | 1,247 | 0 |
| 2026-10-04 | 2,316 | 0 |
| 2026-10-05 | 993 | 0 |
| 2026-10-06 | 649 | 0 |
| 2026-10-07 | 1,745 | 0 |
| 2026-10-08 | 640 | 0 |
| 2026-10-09 | 299 | 211 |
| 2026-10-10 | 1,847 | 975 |
| 2026-10-11 | 1,700 | 1,222 |
| 2026-10-12 | 1,721 | 534 |
| 2026-10-13 | 1,128 | 820 |
| 2026-10-14 | 875 | 589 |
| 2026-10-15 | 1,480 | 685 |
| 2026-10-16 | 1,079 | 824 |
| 2026-10-17 | 1,676 | 215 |
| 2026-10-18 | 814 | 0 |
| 2026-10-19 | 10 | 1,326 |
| 2026-10-20 | 115 | 1,304 |
| 2026-10-21 | 100 | 1,378 |
| 2026-10-22 | 114 | 1,294 |
| 2026-10-23 | 230 | 1,354 |
| 2026-10-24 | 1,273 | 1,279 |
| 2026-10-25 | 586 | 1,248 |
| 2026-10-26 | 33 | 1,195 |

## Broadcast-alpha text and signal records

The separate `broadcast_alpha.py` corpus has 11 transcript files (3,861 rows) and 11 signal files
(3,505 extracted records). It spans these tags:

| Tag | Transcript rows | Signal rows |
|---|---:|---:|
| 20260707_Dota2_LGDvVP | 318 | 369 |
| 20260707_WC_COLSUI | 475 | 305 |
| 20260709_MSI_BLGvHLE | 326 | 323 |
| 20260711_WC_NORvENG | 266 | 275 |
| 20260712_WC_ARGvSUI | 211 | 186 |
| 20260715_WC_ARGENG | 478 | 360 |
| 20260716_CDL_CHAMPS | 451 | 588 |
| 20260718_WC_ENGFRA | 480 | 453 |
| 20260719_WC_ARGESP | 466 | 432 |
| 20260805_LCUP_ASLMIA | 297 | 144 |
| 20260809_LCUP_PORAME | 93 | 70 |

These are separate from the daily `COMMENTARY_*.jsonl` agent-feed records. Signal rows are
extracted claims, not additional transcript segments.

## WAV audio on disk

All 1,493 audio files found under `data/` use the `.wav` extension. They fall into three groups:

| Location / role | Files | Size | Modified-date range |
|---|---:|---:|---|
| `data/orderflow/commentary-*/` — `commentary_ingest.py` staging | 170 | 84.12 MiB | 2026-10-03 to 2026-10-26 |
| `data/broadcast/_work_*/` — `broadcast_alpha.py` staging | 1,322 | 1.172 GiB | 2026-07-07 to 2026-08-10 |
| `data/broadcast/_test.wav` — one-shot test capture | 1 | 1.22 MiB | 2026-08-10 |
| **Total** | **1,493** | **1.255 GiB** | |

The two largest retained work directories are:

| Directory | WAV files | Size |
|---|---:|---:|
| `data/broadcast/_work_20260809_LCUP_PORAME/` | 1,014 | 923.6 MiB |
| `data/broadcast/_work_20260716_CDL_CHAMPS/` | 299 | 272.6 MiB |

The other seven broadcast-alpha work directories contain nine files total (~3.56 MiB). Of the
170 `commentary_ingest` WAVs, 169 have readable mono, 16 kHz, 16-bit PCM headers and one header is
unreadable. Header-only inspection found 14 commentary-ingest and 73 broadcast-alpha chunks whose
reported duration exceeds 35 seconds despite the 30-second segment setting. Treat their usable
duration as unverified until checked with a media tool.

## Retention and handling notes

- `commentary_ingest.py` writes 30-second chunks to a new `commentary-*` directory. It deletes
  normally processed chunks, but the ad-marker branch skips deletion; interruptions can also leave
  chunks. Its final `rmdir` only removes an empty directory.
- `broadcast_alpha.py` stages chunks in a tag-specific `_work_*` directory. It deletes successfully
  transcribed chunks and clears old WAVs for that same tag when a later run starts. Transcription
  errors and interruptions can leave files; there is no repository-wide cleanup.
- Audio is not served to users. However, these retained WAVs are audio stored on disk, so older
  documentation saying “no audio is stored” was inaccurate.
- This inventory records file presence only. It does not establish which WAVs contain speech,
  commercials, silence, or complete recordings.

## Keyword extraction script

`extract_commentary_keywords.py` reads the 52 transcript files above and writes a separate JSONL
index to `data/orderflow/commentary_entities_<UTC date>.jsonl`. Each row carries its source file
and line, record category, sport/game/source, heuristic topic tags, game sides, and matched
`team_keywords` / `player_keywords`. It stores a text hash for traceability but does not duplicate
the transcript text. The input transcript files are not modified.

Entity matching uses the local active-player roster and scoreboard names. It prefers full names;
surname-only player matches require a unique surname in the candidate roster and capitalization
in the transcript. Topic tags are regular-expression categories. These are candidate annotations:
noisy speech recognition and the current roster snapshot can produce misses or false matches.
Esports has no player roster in the local database, so the script reports game-tag team codes
where present but does not invent player identities.

The full sport, player, and team rollup from the 2026-10-26 run is in
[`COMMENTARY-KEYWORD-RESULTS-2026-10-26.md`](COMMENTARY-KEYWORD-RESULTS-2026-10-26.md).
