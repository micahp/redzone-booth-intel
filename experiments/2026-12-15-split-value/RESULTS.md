# What the host/booth split adds, 2026-12-15

**Question:** toward the goal of extracting actionable knowledge about how football works, how teams play, and current tendencies, what can we get from the voice split (RedZone host vs game booth), and what more do we get than from the mixed transcript?

## Method
- **Pool:** RedZone windows on Nov 22, Nov 29 and Dec 6. Candidate lines are lines with at least 5 words that match broad "explanation" terms: scheme words, season patterns, "that's why", "because", "when you", decisions, injuries (`sample.py`). That gives 886 candidates: 169 host and 717 booth.
- **Sample:** 50 random host and 50 random booth candidates, shuffled, with the speaker hidden (`blind.txt`).
- **Blind labels** (`labels.txt`, `labels.json`):
  - **T:** a team, coach or player tendency (a pattern beyond one play)
  - **P:** a general football principle or mechanism, with no team needed
  - **E:** a game event or fact (injury status, fourth-down decision, score, standings, stat)
  - **N:** not actionable (plain play-by-play, ads, chatter)
- Then unblinded.

## Results
| | Host (50) | Booth (50) |
|---|---|---|
| T: tendency | 2 | 12 |
| P: principle | 0 | 6 |
| E: event/fact | 33 | 4 |
| N: not actionable | 15 | 28 |

Scaled to the full candidate pool:
- **Tendencies:** about 96% come from the booth.
- **Principles:** all of them come from the booth.
- **Events and facts:** about two-thirds come from the host. Of the host's 33 event lines, 17 are injury updates and 13 are fourth-down situations. The booth had 3 injury lines and no fourth-down lines.

**Yield per candidate line** (T+P, the useful-for-tendencies rate):

| Stream | T+P rate |
|---|---|
| Mixed stream (before the split) | 30% |
| Booth only | 36% |
| Host only | 4% |

**Event rate (E):**

| Stream | E rate |
|---|---|
| Host | 66% |
| Mixed | 19% |
| Booth | 8% |

## What the split adds
1. **Two clean feeds instead of one mixed one.**
   - **Booth:** the knowledge feed, with tendencies and principles.
   - **Host:** the league-wide event feed, mostly injuries and fourth-down situations. Two-thirds of the host's candidate lines are events, against one in five in the mixed stream. That is a ready-made injury and decision tracker.
2. **Booth tendency lines get somewhat cleaner** (30% → 36%). The bigger gain is on the host side: about 20% of candidates are host lines, and almost none of them are tendencies, so they can be skipped when mining tendencies.
3. **General principles need no game or team at all.** These are 6 of the 50 booth lines, about 86 in the pool. Examples:
   - "what man coverage does is make you susceptible to quarterback scramble"
   - "quick throws, then play action, that's when you take shots"
   - the high red zone / "green zone" shot logic
   - offenses must be allowed to substitute before the snap
   - "coaches always talk about pressuring the quarterback, coverage has to match up"

   This is "how football works" material, and it can be used straight away.
4. **Most team tendencies can be placed without knowing the game.** Of the 12 booth tendency lines, 8 name a team in the line or the 2 lines on each side. The rest name a player or coach (Kittle, Keenan Allen, Shanahan, Mike Evans), which a roster lookup resolves. Game identification looks optional for tendencies. It would mainly help with lines like "they're so dangerous", where only the surrounding broadcast says who "they" are.

## Limits
- 50 lines per speaker, one labeler (me), with no second rater. The direction is clear (2 vs 12 tendencies, 33 vs 4 events), but the exact rates are rough.
- Candidate selection used keywords, so tendencies phrased without those words are missed in both groups.
- The booth label includes everything that isn't the host: ads, interviews and studio segments. These are mostly in the N group and could be separated next.
