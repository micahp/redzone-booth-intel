# 2026 NFL team tendencies from public web sources (read Nov 29, 2026)

Sources were read by a fetch subagent. Numbers are as the pages show them. Nothing was filled in from memory.

## Sources and limits

| Code | Page | What it gives | Limits |
|---|---|---|---|
| M | https://muffed.ai/stats/pass-rate-over-expected | Pass %, PROE, neutral-situation pass %, through Week 12 | Header says "updated Nov 30, 2026", after today's date. Read section says Nov 25. Treat the date with caution |
| S1 | https://statrankings.com/nfl/teams/passing-offense/passing-play-percentage | 2026 pass % | Summary-derived, not verbatim. Page says "Couldn't update, showing the last loaded results" |
| S2 | https://statrankings.com/nfl/advanced/teams/pace-playcalling/run-pass-action-rate | **RPO rate** (the page label says RPO, not play action) | Only 25 teams. ARI, ATL, DET, JAX, LAR, NE, SF missing. Summary-derived |
| N | https://www.nfeloapp.com/nfl-power-ratings/nfl-team-tendencies/ | 2026 pass rate and PROE | No snapshot date. Table cut off at SEA: WAS, SF, TB, TEN not read. SEA PROE not read. Definition of "pass rate" not stated |
| SO | https://sumersports.com/teams/offensive/personnel-tendency/?mm-view=app | Offensive personnel share of plays (11 and 12 rows) | Updated Nov 29, 2026 7:51 PM EST. Week not given |
| SD | https://sumersports.com/teams/defensive/personnel-tendency/?mm-view=app | Personnel faced by each defense | Reading of the page is the subagent's, not stated on it |

**Not found:** blitz rate and play-action rate by team for 2026. No fetched page gives either. Linked pages not yet read: muffed.ai/stats/defense-blitz-rate, muffed.ai/stats/play-action-rate, statrankings.com/nfl/advanced/teams/defense/blitz-rate, statrankings.com/nfl/advanced/teams/pace-playcalling/play-action-rate.

## Table: 2026 team tendencies

| Team | Pass % (M) | PROE (M) | Neutral pass % (M) | RPO % (S2) | 11 personnel % (SO) |
|---|---:|---:|---:|---:|---:|
| ARI | 63.0 | +0.1 | 55.1 | — | 57.2 |
| ATL | 52.7 | -6.3 | 45.8 | — | 52.3 |
| BAL | 53.9 | -3.7 | 53.8 | 7.3 | 51.7 |
| BUF | 50.4 | -1.5 | 48.6 | 13.6 | 48.5 |
| CAR | 61.7 | +2.3 | 59.4 | 22.9 | 54.0 |
| CHI | 53.7 | +0.5 | 52.1 | 7.4 | 49.8 |
| CIN | 63.9 | +10.5 | 66.2 | 13.4 | 52.3 |
| CLE | 59.7 | +1.0 | 53.4 | 9.2 | 73.3 |
| DAL | 59.4 | +2.0 | 54.4 | 7.2 | 65.2 |
| DEN | 58.3 | -0.1 | 56.9 | 13.8 | 58.0 |
| DET | 55.7 | +0.2 | 55.7 | — | 48.3 |
| GB | 65.2 | +4.6 | 61.0 | 12.3 | 60.0 |
| HOU | 59.9 | +1.9 | 57.1 | 5.7 | 67.1 |
| IND | 55.3 | -3.8 | 54.1 | 8.8 | 60.2 |
| JAX | 54.5 | -0.1 | 54.2 | — | 59.2 |
| KC | 57.1 | +5.6 | 55.4 | 17.4 | 50.9 |
| LAC | 52.6 | -9.2 | 43.2 | 4.8 | 40.6 |
| LAR | 55.9 | -0.2 | 62.5 | — | 43.4 |
| LV | 61.4 | -1.7 | 54.1 | 5.6 | 21.3 |
| MIA | 55.6 | -8.7 | 50.8 | 4.8 | 56.6 |
| MIN | 56.6 | +1.7 | 54.5 | 10.1 | 56.4 |
| NE | 55.7 | +0.3 | 50.4 | — | 55.2 |
| NO | 62.6 | +1.9 | 54.8 | 6.9 | 70.0 |
| NYG | 56.9 | -2.6 | 53.5 | 7.7 | 45.5 (see note) |
| NYJ | 55.8 | -3.5 | 51.7 | 9.1 | 55.8 |
| PHI | 60.9 | -2.2 | 56.5 | 10.5 | 77.5 |
| PIT | 61.5 | +0.7 | 60.1 | 15.9 | 60.3 |
| SEA | 53.5 | -4.9 | 50.9 | 10.0 | 44.9 |
| SF | 52.6 | +3.7 | 52.0 | — | 33.2 |
| TB | 48.9 | -9.2 | 43.4 | 13.6 | 63.1 |
| TEN | 58.8 | -3.9 | 51.7 | 21.4 | 75.7 |
| WAS | 57.4 | +0.5 | 53.6 | 9.1 | 64.0 |

Notes:
- **PROE:** Muffed's measure, positive means more passing than expected for the game situation.
- **Neutral pass %:** Muffed's pass rate in neutral game situations, which strips out game-script effects.
- **NYG 11 personnel:** the page shows two rows with the same plays and share, labeled 12 and 22. The value above is the 12 row. Possibly a page quirk.
- **Asterisk rows** (for example "12*") on the SumerSports pages are unexplained and were not used.
- **Muffed's date** is after today, so the snapshot may not match the other sources.

## Sources

- [Muffed: pass rate over expected](https://muffed.ai/stats/pass-rate-over-expected)
- [StatRankings: passing play percentage](https://statrankings.com/nfl/teams/passing-offense/passing-play-percentage)
- [StatRankings: run-pass-action rate (RPO)](https://statrankings.com/nfl/advanced/teams/pace-playcalling/run-pass-action-rate)
- [NFelo: team tendencies](https://www.nfeloapp.com/nfl-power-ratings/nfl-team-tendencies/)
- [SumerSports: offensive personnel tendency](https://sumersports.com/teams/offensive/personnel-tendency/?mm-view=app)
- [SumerSports: defensive personnel tendency](https://sumersports.com/teams/defensive/personnel-tendency/?mm-view=app)
