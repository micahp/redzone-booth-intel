# Qualitative vs sampled tendency profiles: first test

Goal: test whether broadcaster descriptions of team style can stand in for the sampled tendency profiles in `gridiron-physics` (`data/playbooks/<TEAM>-2025.json`), which the engine samples live.

Two kinds of source, kept apart:
- **Sampled profile (2025 regular season):** nflverse play-by-play + participation. Each rate has a denominator and a 95% Wilson interval, and traces to play IDs.
- **Qualitative profile (RedZone transcripts, Nov 22 and Nov 26–29, 2026):** broadcaster claims, timestamped, Central time. Not counted, not verified, sometimes about 2026 and sometimes about earlier seasons.

Because the two sources cover different seasons, a disagreement is not proof that the broadcaster is wrong. It is a question to answer before the qualitative profile is trusted.

## Test 1: four teams with usable claims

Rates are from the 2025 sampled profiles, pulled directly from the JSON.

| Team | Qualitative claim (transcript, time) | Sampled 2025 evidence | Result |
|---|---|---|---|
| **PHI defense** | "stingy, tough Philadelphia D... play with a lot of pride" (Nov 26 15:47) | Allowed rate not in profile. Zone 57%, man 43%. Two-deep/one-high mix (COVER_1 34%, COVER_3 23%) | Not testable on "stingy" |
| **PHI pass rush** | "known for their pass rush the last five years" (Nov 26 16:54) | 4 rushers on 78% of plays; 5 or more on 19% | Consistent with a four-man base rush |
| **PHI blitz** | "Eagles come with the blitz" (Nov 26 18:37) | 5 or more rushers on 19% of plays | **Conflict.** Sampled profile shows a base four-man rush, not a blitz-heavy team |
| **LAC offense tempo** | "the Chargers are going to be up-tempo" (Nov 22 17:27) | No-huddle 4%. Lowest of the four teams here (PHI 19%, DEN 13%, NYG 21%) | **Conflict.** Sampled 2025 profile shows almost no up-tempo offense. Could be a 2026 change |
| **LAC defense blitz** | "Blitz look from the Chargers" (Nov 22, two calls) | Rushers 4 on 70%, 5 on 18%; zone 77% | Weak. Two single plays, and the profile shows a mostly zone, four-man defense |
| **DEN offense play action** | "Sean Payton is known to play action more than other" (Nov 22 18:01) | `play_action` category is **empty** in the DEN profile, and in PHI, LAC and NYG too | **Cannot test.** The sampled profile has no play-action data at all |
| **DEN defense** | "Denver's defense the only defense that has multiple pick sixes" (Nov 22 18:50) | Not in profile | Cannot test |
| **NYG defense blitz** | "Giants brought the house on third down and long" (Nov 29 14:20) | Rushers 5 or more on 29% of plays (4: 68%) | Single play. Weak |

## What this says about the two approaches

1. **The sampled profile can contradict the broadcast, and it's usually the sampled profile that's right.** The Chargers tempo and Eagles blitz claims look like one-game or one-season impressions. Keep that in mind before writing a qualitative profile.
2. **The sampled profile has a real gap: `play_action` is empty for every team in this sample.** Broadcasters talk about play action constantly, so the qualitative profile can carry something the sampled one can't check yet. This is the best case for the qualitative approach.
3. **Qualitative claims have no denominators.** "Known to" and "a lot of" can't be scored against a rate. That's why each claim needs a field name from the sampled profile, or a note that it has none.
4. **Mixed seasons.** The sampled profile is 2025; the transcripts are 2026 Weeks 12–13. Any team-style claim about a multi-year reputation should be tagged "reputation" and kept separate from current-season tendencies.

## Proposed qualitative profile format

Each team gets a short list of claims, each with:
- `claim`: the statement in plain language
- `category`: formation, play_action, tempo, coverage, pass_rush, blitz, fourth_down, clock
- `sampled_field`: the field in `data/playbooks/*.json` it maps to, or `none`
- `source`: transcript file, timestamp, quote
- `scope`: `this_season`, `reputation`, or `single_play`
- `status`: `consistent`, `conflict`, `untested`

Only `this_season` claims with at least two independent mentions should drive engine behavior. `single_play` claims are flavor text. `conflict` claims need a decision before use: keep the sampled number, or record the change.

## Limits

- Four teams in this test. The transcripts support a few more usable claims (Broncos, Titans, Colts, Cowboys) but none have a clean sampled field to test against.
- Only RedZone captures from this PC; no Nov 15–21 captures, so there's no baseline for "last week."
- The sampled profile is 2025 regular-season data. The gridiron pipeline's 2026 comparison covers Weeks 1–6 only and doesn't include play-action.
