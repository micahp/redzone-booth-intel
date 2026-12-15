# RedZone transcript experiments, 2026-12-13

Ground truth is ESPN public play-by-play for the 30 Sunday afternoon games on Nov 22, Nov 29 and Dec 6 (`gt.json`, built by `gt.py`). Each play has a wall-clock time, converted to Central time. The transcripts are the RedZone windows: Nov 22 15:34–19:06 (the 1 PM games were only partly captured), Nov 29 12:00–18:37, and Dec 6 12:40–18:50.

## H1. "RedZone covers every game in the window"
**Supported.** All 30 games have team-name mentions in the transcript, from 9 (BUF/MIA, Nov 22, an early game only partly captured) to 173 (BAL/HOU). Coverage is uneven: close or high-scoring games get many more mentions. (`h13.py`)

## H2. "Fourth-down decisions can be extracted per coach from RedZone"
**Partly supported. Too sparse per team for tendencies after 3 Sundays.** (`extract.py`, `extract_output.txt`)
- Broadcast lag: the median "touchdown" line comes 41 s after ESPN's play time (99 of 151 TDs were called within 5 minutes).
- The transcripts have 88 fourth-down mentions. 62 name a team within 3 lines.
- **Strict match** (within -30 to +120 s of a real fourth-down play AND naming a team from that game): 43 of 62 (69%). **Control:** the same mentions with times shifted ±15–30 minutes match 23% (16–29%). The signal is real, but about a third of strict matches could be chance.
- Time-only matching is not usable: a random transcript timestamp falls within the window of some fourth-down play 54% of the time.
- Offense named: 35 of 43 matches. Decision guessed from the following lines: 31 of 43, correct 22 of 31 (71%).
- **Recall during transcribed minutes:** go-for-it 18 of 60 (30%), field goal 13 of 87 (15%), punt 10 of 155 (6%). RedZone talks about go-for-it decisions and mostly ignores punts.
- **Per team after 3 Sundays:** captured go-for-it decisions per offense range from 0 to 3. No team has enough for a rate. Even ESPN's full count is 1–6 per team over 3 weeks.
- **Updated hypothesis:** RedZone is a good *pointer* to go-for-it moments (with times and quotes) but not a source of decision rates. Rates should come from play-by-play. The transcript adds the booth's explanation, for example "Kelly Moore is gonna go for it here or at least try the hard count."

## H3. "Single-game broadcasts have far more scheme talk than RedZone"
**Disproved per minute; true only per team.** (`h13.py`, `h3b.py`)
- Scheme-term lines: RedZone 3.0 per 1,000 words (26 per hour); single-game broadcasts 3.2 per 1,000 words (23 per hour).
- Season-pattern phrase within 2 lines of a scheme word: RedZone 0.10 per 1,000 words; single game 0.12. Day-to-day spread (0.05–0.19) is wider than the gap between the two sources.
- **Updated hypothesis:** both sources talk about scheme at about the same rate. A single game puts it all on 2 teams, while RedZone spreads it across about 10 at once, so per team a single game gives several times more. That is why the MNF and TNF teams looked rich.
- Limit: keyword counts measure how often scheme words appear, not how good the explanation is. The rich Dec 7 and Dec 10 passages were found by reading, and this test can't score that.

## Not done
- Two-point tries and timeouts (same method; not run yet).
- The single-game days were not tested for fourth downs. That needs ESPN data for those games.

## H4. "RedZone host commentary and in-game booth commentary can be separated from the text and compared"
(`sample.py`, `sample.txt`, `labels.json`, `classify.py`)
- **Blind hand labels on 100 random RedZone lines** (labeled before the classifier was written): 72 game booth, 12 RedZone host, 7 ads or interviews, 9 can't tell.
- **Finding:** about three-quarters of RedZone audio is the local game crews, and the host is a minority. This explains why H3 found the same scheme-talk rate in RedZone and single-game broadcasts: most RedZone speech *is* single-game booth commentary.
- **Text classifier (host cue phrases such as "triple box", "let's go to", "last time we dipped in", "scoreboard"):** not good enough. Best settings: 4 of 12 host lines found, 4 of 6 flagged correct; or 10 of 12 found, 10 of 22 flagged correct. The host and booths say similar things, and the host often calls plays during look-ins.
- **Not yet compared.** A reliable split needs the voice: the host is one person across all Sundays, while the booths are many. `transcript.jsonl` has start and end times for every segment, and the 30-second WAV chunks are still on E:, so each line can be matched to its audio. No speaker-embedding library is installed (no torch, speechbrain or resemblyzer).
- Sample size: 12 host lines is too few to measure host recall well. A voice-based split would also give many more labeled lines.

## H5. "Speaker voice separates the RedZone host from the game booths" (run 2026-12-13, 22:49–23:15 CT)
(`Documents\redzone_transcripts\speaker_embed.py`, `host.py`, `compare.py`; embeddings in `E:\redzone_transcripts\<day>\speaker\`)
- SpeechBrain ECAPA voice embeddings for 19,709 segments (Nov 22, Nov 27–29 folder, Dec 6), CPU, 25 minutes.
- Host voice centroid seeded from 128 segments with host cue phrases, then refined. Similarity is clearly bimodal: booth mode near 0.15, host mode near 0.7, gap at 0.45–0.5. Threshold 0.5.
- **Negative control:** 0 of 3,945 single-game segments (Black Friday game, Dec 6 night game) score above 0.5. The RedZone host isn't on those broadcasts.
- **Against the 100 blind labels:** host found 9 of 11, and 9 of 14 flagged lines were host. The 5 disagreements (an injury update, "I told you Spencer Rattler…", 3 play calls) match the host voice as closely as the seed lines (0.65–0.83), so the hand labels were probably wrong. The host calls plays during look-ins. Text cues managed only 4 of 12 (or 10 of 22 flagged correct).
- **Host share of RedZone words:** 19% (Nov 22), 27% (Nov 29), 27% (Dec 6).
- Speaker-tagged transcripts: `E:\redzone_transcripts\<day>\transcript_speaker.txt` ([HOST] / [BOOTH]) and `speaker\labels.jsonl` (with the similarity score).

### Host vs booth (lines per 1,000 words, keyword measures)
| Measure | RedZone host | RedZone booth | Single-game booth* |
|---|---|---|---|
| Scheme words | 1.68 | 3.80 | 1.54 |
| Season pattern | 0.56 | 1.06 | 1.46 |
| Standings / playoffs | 2.28 | 0.27 | 0.70 |
| Scores / game state | 3.99 | 1.74 | 2.42 |
| Fourth down | 1.30 | 0.91 | 0.23 |
| Injury | 1.68 | 0.77 | 0.52 |
| Switches / navigation | 2.07 | 0.20 | 0.35 |
| Stats / records | 1.03 | 0.51 | 0.64 |
| Play-by-play | 3.99 | 6.44 | 2.86 |
| Opinion / analysis | 1.60 | 3.11 | 3.32 |
| Team names | 27.8 | 6.6 | 4.0 |

\* The single-game group includes pregame, halftime and ads (the night game's studio show), and the speaker model doesn't separate those yet, so it is diluted. Treat it as a rough reference.

Every day shows the same direction for scheme, season pattern, standings, play-by-play and opinion/analysis: host below booth on scheme (0.9–2.4 vs 3.7–3.9), and host 6–12× higher on standings. Fourth down and injury vary by day.

**Updated hypothesis:** the RedZone host is a league-wide news layer: standings, scores, injuries, switches between games, and fourth-down situations. The local booth inside RedZone carries the scheme and analysis talk, at a rate at least as high as the single-game broadcasts measured here. For coaching and team tendencies, use the [BOOTH] lines. For events and league context, use the [HOST] lines.
