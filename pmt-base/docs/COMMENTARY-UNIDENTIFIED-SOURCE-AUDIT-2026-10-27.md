# Unidentified source content audit — 2026-10-27

This report measures literal transcript markers in unidentified rows from source `all sources`. It does not claim that the heuristic categories are human-validated labels. Game identity and program type are separate: a `live_game` marker does not identify the specific match.

## Counts

Rows scanned: **16453**; distinct transcript texts: **15955**; malformed JSON lines across scanned files: **0**; source days: **17**.

| Marker category | Rows | Share |
|---|---:|---:|
| live_game | 2934 | 17.8% |
| studio | 148 | 0.9% |
| replay | 1 | 0.0% |
| interview | 1 | 0.0% |
| promo | 17 | 0.1% |
| commercial | 0 | 0.0% |
| game_discussion | 0 | 0.0% |
| unclassified | 13352 | 81.2% |

Rows by source:

| Source | Rows |
|---|---:|
| broadcast:iptv:TennisChannel2 | 16406 |
| broadcast:iptv:ESPN | 23 |
| broadcast:iptv:FS1 | 14 |
| broadcast:iptv:NBATV | 10 |

Source by marker category:

| Source | live_game | studio | replay | interview | promo | commercial | game_discussion | unclassified |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| broadcast:iptv:ESPN | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 20 |
| broadcast:iptv:FS1 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| broadcast:iptv:NBATV | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| broadcast:iptv:TennisChannel2 | 2927 | 148 | 1 | 1 | 17 | 0 | 0 | 13312 |

## Review sample

The quotes below are a deterministic, day-stratified sample from the marker categories. They are review leads, not evidence that a category is correct. `file:line` points to the original JSONL record.

### live_game (4 sampled)

- `UNIDENTIFIED_COMMENTARY_20261013.jsonl:161` — `2026-10-13T04:58:51.450153+00:00` — It's the perfect start to the Yiddas Sun, except for the Anne Yastremska. It's a break point, certainly, on taking the lead …
- `UNIDENTIFIED_COMMENTARY_20261014.jsonl:462` — `2026-10-14T14:14:37.992416+00:00` — Gia, Movon, she's gonna be fine, but it's exhausting to deal with that and to try and play your best tennis each …
- `UNIDENTIFIED_COMMENTARY_20261015.jsonl:396` — `2026-10-15T11:30:42.749218+00:00` — Chrystung in between the points, so she'll take just doing a few tosses before coming to the line, for her serve, just …
- `UNIDENTIFIED_COMMENTARY_20261016.jsonl:795` — `2026-10-16T12:39:22.267313+00:00` — This is where trying to come back in this match feels like you're pushing a massive boulder up a steep incline. She …

### studio (4 sampled)

- `UNIDENTIFIED_COMMENTARY_20261009.jsonl:40` — `2026-10-09T12:51:08.603354+00:00` — Kukhilit, as a true leader that he is. Just go for it. A great saying that I live by every day. The …
- `UNIDENTIFIED_COMMENTARY_20261010.jsonl:89` — `2026-10-10T04:09:36.646256+00:00` — The Big T podcast from the voices who define tennis, the game will always be bigger and greater than any individual and …
- `UNIDENTIFIED_COMMENTARY_20261011.jsonl:91` — `2026-10-11T04:04:27.665942+00:00` — It's the Big T podcast from the voices who define tennis, the game will always be bigger and greater than any individual …
- `UNIDENTIFIED_COMMENTARY_20261012.jsonl:110` — `2026-10-12T05:14:30.571235+00:00` — Coast to Coast, Global, in your hometown, on your screen. Pickleball's permeating everywhere. The best in the game, hitting insane shots. Unbelievable! …

### replay (1 sampled)

- `UNIDENTIFIED_COMMENTARY_20261022.jsonl:433` — `2026-10-22T07:07:22.217277+00:00` — Sorry about that, I think someone forgot to press play on the replay.

### interview (1 sampled)

- `UNIDENTIFIED_COMMENTARY_20261021.jsonl:596` — `2026-10-21T08:28:29.489752+00:00` — and the performance today you just look out the tournament second seat how does it feel? Yeah I'm really happy it was …

### promo (4 sampled)

- `UNIDENTIFIED_COMMENTARY_20261017.jsonl:152` — `2026-10-17T04:32:27.709050+00:00` — PPA Tour is this good, you've got to watch. It's the best in the game, talking big, playing big, and always chasing …
- `UNIDENTIFIED_COMMENTARY_20261023.jsonl:104` — `2026-10-23T03:50:29.776301+00:00` — Sure is this good, you've got to watch.
- `UNIDENTIFIED_COMMENTARY_20261024.jsonl:1023` — `2026-10-24T13:30:30.672880+00:00` — The NBA Tour is this good, you've got to watch. It's the best in the game, talking big, playing big, and always …
- `UNIDENTIFIED_COMMENTARY_20261025.jsonl:1132` — `2026-10-25T14:42:55.912943+00:00` — When the PPA Tour is this good, you've got to watch. It's the best in the game. Talkin' big, playin' big, and …

### commercial (0 sampled)

No sample rows.

### game_discussion (0 sampled)

No sample rows.

### unclassified (4 sampled)

- `UNIDENTIFIED_COMMENTARY_20261019.jsonl:295` — `2026-10-19T05:33:28.857806+00:00` — It's going to chop from bananas.
- `UNIDENTIFIED_COMMENTARY_20261019.jsonl:351` — `2026-10-19T06:12:32.630135+00:00` — comes down to this. Don't miss the Race to the Finals, a tennis channel series covering everything you need to know ahead …
- `UNIDENTIFIED_COMMENTARY_20261020.jsonl:679` — `2026-10-20T09:05:01.027006+00:00` — Slow start this time, the pain and sterns broken to love in the opening game of the first set racing to a …
- `UNIDENTIFIED_COMMENTARY_20261026.jsonl:37` — `2026-10-26T02:19:28.139154+00:00` — Grace, but you're right. It can continue to happen otherwise. Well, he just I think he just turned 20 now and he …

## Limits

- Rule matches can miss studio or replay language that uses different wording.
- Sport action phrases can also appear in studio summaries or replay narration.
- `unclassified` means no configured marker matched; it does not mean unrelated programming.
- Manual review is still required before treating these counts as source-content accuracy.
