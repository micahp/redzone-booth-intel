# Coaching seed: head coaches, coordinators and play-callers, 2025–2026

These files are copied unchanged from `legendarypicks`, commit `c71c909f` (2026-11-02), on branch `origin/exec-2026-11-08-sunday-smoke`, path `docs/research/coaching-seed-2026-11-02/`. The audit note `SLC-V2-COACHING-SEED-AUDIT-2026-11-02.md` comes from `docs/research/` on the same commit.

- `staff-seed-2025-2026.csv`: 64 team-season rows (2025 and 2026) with head coach, OC, DC, offensive play-caller and defensive play-caller, plus evidence and source URLs. The 2026 offensive play-caller is filled in for all 32 teams. **The defensive play-caller column is empty** in the original.
- `verified-role-changes.csv`: in-season play-caller switches confirmed by team sources: DEN Webb → Payton from Week 5 (2026), CLE Stefanski → Rees from Week 10 (2025).
- `people-index.csv`, `integration-contract.csv`, `sources-and-read-me.csv`: name index, planned schema, sources.

Per its own readme, this is a starter roster, not a verified per-game ledger.

## Current table (updated 2026-12-15)

`play-callers-2026-current-2026-12-15.csv` holds one row per team, built from the seed's 2026 rows. It adds:
- the offensive and defensive play-caller as of Dec 15, 2026,
- a note on any change,
- a source URL, or the booth timestamp where the transcript is the evidence.

The original seed CSVs are left unchanged.

**In-season changes found (web search, Dec 15):**

| Date | Team | Change |
|---|---|---|
| Oct 7 | HOU | HC DeMeco Ryans took defensive play-calling from DC Matt Burke (0-4 start) |
| Oct 8 (Week 5) | DEN | Sean Payton took offensive play-calling back from OC Davis Webb |
| Oct 30 | CAR | DC Ejiro Evero fired; DL coach Todd Wash is interim DC (also calls the defense). This was the first coordinator firing of 2026, and it happened before the seed was made but isn't in it |
| Nov 18 | DAL | Senior assistant Mike Pettine took defensive play-calling; Christian Parker keeps the DC title. The transcript's "Mike Petten" is Pettine |
| Nov 23 | ARI | DC Nick Rallis fired; Teryl Austin interim |
| Dec 7 | LAC | OC Mike McDaniel fired (1-11); Shane Day calls plays (title reported as interim OC or OC) |

**No head coach has been fired in-season as of mid-December.** Yahoo reports this is the longest stretch without one since 2016. Schottenheimer (DAL), Moore (NO) and Quinn (WSH) are on hot-seat lists.

**Corrections to the seed:**
- **CAR offense:** ESPN (Sep 3) lists Brad Idzik as play-caller; the seed says Canales.
- **SF offense:** Shanahan was recovering from a car crash in July, and no 2026 report confirms who calls plays now.

**Defensive play-callers:** now filled for 20 teams. Still unverified for ATL, BAL, CIN, DET, GB, IND, LAC, LAR, LV, NYG, NYJ and TEN; for those the DC is assumed, and the row says so.

**Not checked:**
- position-coach moves,
- the Jets: one NBC item (Nov 18) says Frank Reich keeps calling plays over OC Tanner Engstrand, which conflicts with the seed listing Reich as OC.

## Coaching transactions ledger

`reference/coaching-transactions.csv` lists coaching moves for 2025–2026, one dated row per move. It is for re-running sims and backtests: to find who was coaching or calling plays for a team in a given game, take the team's season-opening caller and apply every later row whose `effective_week` is at or before that game's week.

- **Offseason title changes (2025 → 2026):** 47 rows. These come from diffing the seed's 2025 and 2026 rows, so the exact hire dates are not recorded.
- **Season-opening offensive play-callers:** 32 rows.
- **In-season play-call changes and firings:** 9 rows, covering 2025 (NE, CLE) and 2026 (CAR, HOU, DEN, DAL, ARI, LAC), plus the CAR seed correction.
- **Week numbers:** 2026 Week 1 began Thu Sep 10, and Week 14 began Thu Dec 10. `effective_week` is the first game after the move. It is exact only where a source names the week; byes are not accounted for.

**Keep this ledger current:** add a row for every new firing or play-calling change, with its source. Defensive season-opening callers are not in the ledger yet; see `play-callers-2026-current-2026-12-15.csv` for the 20 that are known.
