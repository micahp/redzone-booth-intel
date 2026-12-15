# World Cup transcript mining — 2026-07-16

**Summary.** Across the four captured broadcasts, generic booth signals did **not** lead the Kalshi tape reliably: only 33.5% moved in the stated direction at +5 minutes and only 21.1% moved at least 2 cents, essentially confirming the prior ~36% finding. The useful edge was much narrower—specific, causal information paired with the correct contract while a reversible overreaction left a cheap ask. Five non-duplicated team-contract plays produced **+18.53R held to settlement**, versus **+4.47R** with a mechanical +1R take-profit and **+10.40R** even for an optimistic event-aware swing/re-entry path; Argentina regulation YES at 7 cents was the standout at **+13.29R**. Player intelligence also produced real receipts when mapped to the right prop: Dan Ndoye anytime goal at a 7-cent lifted-YES print (**+13.29R**), Anthony Gordon anytime goal at 10 cents (**+9.00R**), Jude Bellingham 2+ goals at 19 cents (**+4.26R**), and Lionel Messi score-or-assist at 39 cents (**+1.56R**), while Messi goal lost and Enzo Fernandez was correctly rejected as a coincidence. The product recommendation is a tightly gated “From the Booth” alert with canonical game/player IDs, explicit settlement semantics, executable price and freshness, a causal evidence chain, score/clock context, and a new live prop-orderbook capture; the four-game sample does **not** support the claim that pregame reads are systematically best.

## Scope and grading rules

I read all four transcript and extracted-signal captures, the existing joined corpora, the Argentina–England context/divergence notes, and the matching `KXWCGAME`/`KXWCADVANCE` order-flow files. The source captures were not changed. All timestamps below are UTC.

The reproducible team-market pass starts with 1,016 extracted rows whose subject could be resolved to one of the two teams. Near-duplicate quotes reduce that to 777 rows, adjacent same-team/same-direction/same-class rows reduce to 666 booth episodes, and a strength-2-or-better gate leaves 564 episodes; 494 have a valid timestamped quote join. This is deliberately stricter than treating every overlapping extractor window as an independent observation.

The calculations use these rules:

- **Team entry:** first available best YES ask at or within 45 seconds after the signal receipt. **Swing exit:** best YES bid, so the spread is paid both ways.
- **Player entry:** first trade at or after the raw booth timestamp where the taker bought YES. This is a conservative executable-print proxy, but it is not a historical orderbook and does not prove that meaningful size was offered.
- **Hold R:** `(settlement value - entry ask) / entry ask`. A losing YES is `-1R`; a 7-cent YES settling at 100 cents is `+13.29R` before fees.
- **Swing R:** `(exit bid - entry ask) / entry ask`. Re-entry is a fresh fixed 1R leg and is shown separately before legs are added.
- All R figures are gross of Kalshi fees, slippage, queue position, and market-impact costs.

I credit causation only when the booth identified the team/player or an unambiguous positional chain **before** the outcome, supplied a mechanism rather than generic praise, and the chosen contract expressed that mechanism. A later hit does not rescue a missing or mismatched premise. That is why Gordon is credited, Messi is credited on score-or-assist but not goal, Lautaro is only a weak observation, and Enzo is not credited at all.

Grades are qualitative: **A** is a specific causal read with an actionable price; **B** has a real read but weaker timing, mechanism, or execution evidence; **C** is useful research evidence but not alert-ready. Ranking prioritizes causal and execution quality, not hindsight payout alone.

## Stable market mapping

The contract semantics matter more than the display-name order. The first three matches were regulation draws, so buying the team in `KXWCGAME` would have been a losing expression of a correct “will advance” thesis.

| Broadcast | Stable tape code | Regulation settlement | Advance settlement | Correct team thesis contract |
|---|---|---|---|---|
| Colombia–Switzerland, July 7 | `SUICOL` | `KXWCGAME-26JUL07SUICOL-TIE` YES; 0–0 | SUI YES; Switzerland won pens | `KXWCADVANCE-26JUL07SUICOL-SUI` |
| Norway–England, July 11 | `NORENG` | `KXWCGAME-26JUL11NORENG-TIE` YES; 1–1 | ENG YES; England won 2–1 AET | `KXWCADVANCE-26JUL11NORENG-ENG` |
| Argentina–Switzerland, transcript UTC July 12 | `ARGSUI`, event date `26JUL11` | `KXWCGAME-26JUL11ARGSUI-TIE` YES; 1–1 | ARG YES; Argentina won 3–1 AET | `KXWCADVANCE-26JUL11ARGSUI-ARG` |
| Argentina–England, July 15 | `ENGARG` | ARG YES; Argentina won 2–1 | ARG YES | `KXWCGAME-26JUL15ENGARG-ARG` for the late regulation scoring thesis |

No fuzzy display-name matching was used. In particular, the exact tape codes are `SUICOL` and `ENGARG`, not the broadcast tag order.

## Ranked candidate plays

`†` denotes a player-prop trade print rather than a captured bid/ask tape. “Correction” is the first audited payoff/correction point, not a hindsight maximum. Prop swing exits are not gradeable without the missing prop tape.

| Rank | Game and contract | Booth evidence and receipt | Entry | Correction / swing variant | Settlement | Hold R | Grade |
|---:|---|---|---:|---|---|---:|---|
| 1 | ARG–ENG: ARG regulation YES | 20:42:07, receipt 20:42:38: “four, five guys… time and space… chaos in front of the goal,” as England dropped into 5-4-1 | 7¢ | Enzo equalizer: sell 16¢, **+1.29R**; re-enter 15¢ on the still-skewed attacker/defender setup and hold, combined **+6.95R** | YES, 2–1 | **+13.29R** | A |
| 2 | ARG–SUI: Dan Ndoye 1+ goal | 02:26:41–02:27:40: Ndoye headed on target, was “at the heart” of the move, and Switzerland were “moving up a gear” | 7¢† at 02:27:07 | Not measurable; no prop tape | YES; goal at ~02:29 | **+13.29R** | A |
| 3 | ARG–ENG: Anthony Gordon 1+ goal | Pregame/in-game chain: Simeone-side tracking risk, Gordon running that channel, then at 20:10:37 Spence/Gordon again creating England’s dangerous attack | 10¢† at 20:11:10 | Not measurable; no prop tape | YES; Gordon scored first | **+9.00R** | A- |
| 4 | COL–SUI: regulation TIE | 20:06:27: the teams were similarly “well coached, well drilled”; “this feels… like a game that could go the distance” | 34¢ | Later extra-time confirmation; sell 70¢ at 21:44:04, **+1.06R** | YES, 0–0 | **+1.94R** | A- |
| 5 | NOR–ENG: Jude Bellingham 2+ goals | 21:55:24, after his first: “an absolute beast… he will put this team on his shoulders,” plus a concrete explanation of his darting No. 10 runs | 19¢† at 21:55:24 | Not measurable; no prop tape | YES; second goal in ET | **+4.26R** | B+ |
| 6 | COL–SUI: SUI to advance | 20:26:57–20:28:28, conservative receipt 20:30:29: Switzerland had begun to play, with an experienced spine and players who knew each other’s roles | 39¢ | Five-minute bid 40¢, **+0.03R**; an event-aware shootout exit/re-entry path reached **+1.73R**, but was not transcript-latency executable | YES, pens | **+1.56R** | B+ |
| 7 | NOR–ENG: ENG to advance | 21:41:55 after Norway scored: England had already shown “great resilience” and “big-time guts” in prior comeback spots | 44¢ | Bellingham equalizer: sell 64¢, **+0.45R** | YES, AET | **+1.27R** | B |
| 8 | ARG–ENG: Messi score-or-assist | 20:24:07: Messi was “really growing into the game”; Argentina were forcing England deep | 39¢† at 20:24:07 | Not measurable; no prop tape | YES; two assists | **+1.56R** | B, contract-sensitive |
| 9 | COL–SUI: SUI to advance at shootout | 22:38:27: last five World Cup shootouts had been won by the team shooting second; at 22:40:59 Colombia was confirmed first | 49¢ | Sanchez miss: sell 66¢, **+0.35R**; re-enter at 49¢ after Akanji’s miss and hold, combined **+1.39R** | YES | **+1.04R** | C+ |
| 10 | ARG–SUI: ARG to advance | 02:31:10 after the equalizer: Argentina looked rattled, but had repeatedly recovered in this tournament | 68¢ | Red-card/VAR repricing: sell 82¢, **+0.21R** | YES, AET | **+0.47R** | C+ |
| 11 | NOR–ENG: Gordon score-or-assist | 21:47:26: Gordon made the live run that soon supplied Bellingham | 58¢† at 21:47:35 | Not measurable; the lifted print was only 1 contract | YES, assist | **+0.72R** | C+ |

The same rank-1 Argentina read could instead have bought `KXWCADVANCE-26JUL15ENGARG-ARG` at 23 cents: hold **+3.35R**, or sell the first correction at 48 cents for **+1.09R**. It is an alternative expression of the same signal and is not double-counted. The 7-cent regulation contract is the cleaner match for a booth thesis that England’s shell was failing with regulation time still available.

### Plays observed but not credited

| Observation | Price/outcome | Honest grade |
|---|---|---|
| Lautaro Martinez called Inter’s top scorer at 03:29:11 vs SUI | First lifted YES 17¢; goal YES, theoretical **+4.88R** | C / not counted. This was generic pedigree, not a demonstrated live mismatch; the goal came after ten-man Switzerland had to gamble late. |
| Messi “growing into the game” mapped to anytime goal | First lifted YES 21¢; settled NO, **-1R** | MISS. The read was directionally useful, but the chosen prop was wrong; score-or-assist was the supported contract. |
| Harry Kane isolated while England defended in 5-4-1 | Lifted NO was 94¢ on goal and 96¢ on score-or-assist; both NOs won, only **+0.06R/+0.04R** | Correct fade, **not** a buy-only value discount. Paying near certainty supplied almost no asymmetry. |
| Enzo Fernandez goal / score-or-assist | Both settled YES | Rejected. The divergence log correctly records no genuine pre-goal Enzo scoring signal; attaching a longshot to generic Argentina pressure would manufacture a false receipt. |
| ARG pregame advance at 47¢ | Settled YES, theoretical **+1.13R** | Not a clean causal credit. The pregame discussion was internally mixed, and its specific Simeone/Spence matchup initially manifested as England’s Gordon-side threat. |

## Hold versus swing

For an apples-to-apples team-market comparison I used five distinct fixed-1R positions: SUI advance, COL–SUI regulation draw, ENG advance, ARG advance against SUI, and ARG regulation against England. I did not count the alternate ARG–ENG advance contract or the later SUI shootout entry as additional independent picks.

| Exit policy | Gross result | What it means |
|---|---:|---|
| Hold every play to settlement | **+18.53R** | `+1.56 +1.94 +1.27 +0.47 +13.29` |
| Mechanical +1R take-profit; otherwise hold | **+4.47R** | Four positions reached 2x entry and were capped at +1R; ARG–SUI never could and settled +0.47R |
| Sell at the first audited correction | **+3.03R** | `+0.03 +1.06 +0.45 +0.21 +1.29` |
| Optimistic event-aware swing and re-entry | **+10.40R** | SUI `+1.73`, draw `+1.06`, ENG `+0.45`, ARG–SUI `+0.21`, ARG–ENG `+6.95` |

The optimistic swing path still lost badly to hold. Argentina at 7 cents explains most of the gap: selling the equalizer at 16 cents banked +1.29R, and even a good 15-cent re-entry produced only +5.67R more, versus +13.29R for leaving the original convex ticket alone.

The SUI swing is especially important as a limitation. Starting from 39 cents, selling 66 cents after Davinson Sanchez missed and re-entering at 49 cents after Manuel Akanji missed gives `+0.69R +1.04R = +1.73R`, narrowly above the +1.56R hold. But the raw transcript announced Akanji’s miss after the tape had already fallen and begun repricing the next kick. It is an event-aware upper bound, not a booth-only executable receipt. It also adds a second spread, fee, and fresh 1R exposure. The practical verdict from this sample is: **hold the rare, high-conviction asymmetric discount; use swing exits only when a new event invalidates or recreates the thesis, not as a default profit cap.**

## What happened in each game

### Colombia–Switzerland

The booth’s best pregame read was not a side—it was the match shape. Two disciplined, similar teams at a 34-cent regulation-draw ask were a better information-to-contract mapping than generic star praise. The game finished 0–0, and the first audited correction offered 70 cents.

The side read developed later. Switzerland’s experienced goalkeeper/center-back/midfield/striker spine and shared-role familiarity arrived while SUI advance remained 39 cents. Five minutes later the bid was only 40 cents: this was conviction while the price remained flat, not a price-leading signal. A stronger second-half observation at 21:15:27—more box touches, a higher line, greater aggression—still entered at 42 cents and only offered 43 cents at the first audited correction, though holding won **+1.38R**. Switzerland eventually advanced on penalties.

The shoot-second statistic created a real 49-cent decision only after Colombia was confirmed to kick first. It won, but a five-shootout base rate is too small for an A-grade alert. The keeper/cohesion read was the better re-entry premise after the shootout swung.

### Norway–England

Norway’s goal knocked ENG advance from the high 60s into the mid-40s. The desk then supplied prior-comeback evidence and an explicit resilience thesis at a 44-cent ask. Bellingham equalized, the bid jumped to 64 cents, and England won in extra time. The goal—not the words—caused the correction; the words made the temporary discount defensible.

The player chain was useful too. Gordon’s attacking run became an assist, although the first lifted score-or-assist print was already 58 cents and only one contract. At halftime the booth went beyond generic Bellingham praise and described the No. 10 runs that destabilized Norway. His live 2+ goal contract was still 19 cents; his second goal settled it YES.

### Argentina–Switzerland

This game contains the cleanest player receipt. Before Ndoye scored, the booth identified him at the heart of Switzerland’s best move, an on-target header, increasing pressure, and the attack moving up a gear. The first lifted anytime-goal YES was 7 cents, and he scored roughly three minutes later.

After the equalizer, the 68-cent ARG-advance purchase was a valid reversible-overreaction thesis: Argentina looked shell-shocked, but the booth cited repeated recoveries. It won **+0.47R**. I grade it below the other team plays because the move to an 82-cent bid was primarily caused by the subsequent red-card/VAR state change, not by the booth thesis. Argentina won 3–1 after extra time.

Lautaro’s later 17-cent goal print is reported but not counted. “Top scorer for Inter” was true, yet insufficiently specific to the live mechanism, and Switzerland’s late all-in game state created the eventual finish.

### Argentina–England

The pregame discussion produced a genuinely useful **Gordon** chain, not a clean Argentina-side prediction. It identified Spence’s speed, the wide 1v1, Simeone-side tracking pressure, and then repeated Gordon/Spence danger in-game. Gordon scored down that flank. The lineup is the fact source: the divergence notes correctly warn that a transcript reference to Gordon “off the bench” described prior games, not his role that day.

After Gordon’s goal, Argentina’s regulation price fell to single digits. By 20:42 the mechanism was explicit: four or five Argentina attackers were arriving, England had replaced attackers with defenders, Kane was isolated, and the 5-4-1 shell was conceding time, space, and chaos in front of goal. ARG regulation YES was still 7 cents. Enzo’s identity as equalizer is not credited, but the team-level equalizer was exactly the forecast mechanism; the post-equalizer attacker/defender imbalance also supported a fresh 15-cent re-entry before Lautaro made it 2–1.

Messi demonstrates why the prop router needs settlement semantics. At 20:24, “growing into the game” bought score-or-assist at 39 cents and won via two assists (**+1.56R**), while a 21-cent goal-only ticket lost **-1R**. Kane’s isolation correctly favored NO, but NO at 94–96 cents was not a value purchase.

## Signal-class results

Price-direction hits use midpoint movement in the stated direction. “3-cent first hit” means the signal-side threshold was reached within ten minutes before an opposite 3-cent threshold; median lead is calculated only among those successful episodes. Settlement alignment asks only whether the signal direction agreed with the eventual advancing team. It does not prove the entry was profitable.

| Signal class | Joined n | +2m > 0 | +5m > 0 | +5m ≥ 2¢ | 3¢ first hit | Median lead when hit | Settlement aligned |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pregame lineup/roster | 15 | 0.0% | 0.0% | 0.0% | 0.0% | — | 53.3% |
| Injury/fitness | 55 | 38.9% | **43.4%** | **26.4%** | **45.5%** | 202s | 60.0% |
| Tactical shift | 136 | 25.4% | 27.7% | 20.0% | 33.8% | 133s | 58.1% |
| Caster thesis | 44 | 26.8% | 35.9% | 25.6% | 27.3% | **91s** | **61.4%** |
| Momentum/emotion | 244 | 31.3% | 36.3% | 21.1% | 34.8% | 126s | 59.8% |
| **All classes** | **494** | — | **33.5%** | **21.1%** | **34.0%** | — | **59.3%** |

Verdict by class:

1. **No class is safe as an automatic trade trigger.** The all-class +5-minute hit rate is 33.5%, close to the existing two-game corpus result of 32.7% and the prior shorthand of ~36%. That prior finding is confirmed.
2. **Pregame reads were not demonstrated as the best class.** The directional sample is only 15 episodes, concentrated in the broadcasts that began before kickoff, with zero positive +5-minute moves and 53.3% settlement alignment. The isolated COL–SUI draw thesis was excellent, but it was a market-shape/draw concept that the team-polarity extractor does not represent. The broad “pregame is best” claim is locally refuted or, at minimum, unproven.
3. **Injury/fitness has the highest raw short-horizon rate, but is not deployment-ready.** Many rows describe visible game state, inferred injuries, or noisy subject attribution; its successful 3-cent moves also have the slowest median at 202 seconds. Use it to open a review card, not place a trade.
4. **Caster theses correct fastest when they work, but rarely work.** The 91-second median makes a falsifiable historical/resilience thesis useful as conviction during an overreaction. A 35.9% +5-minute rate makes generic “they always find a way” prose insufficient alone.
5. **Broad tactical and momentum buckets are mostly reaction.** Tactical shifts contain the study’s best individual play, but their aggregate +5-minute hit rate is only 27.7%; specificity and conjunction—not the label—created the edge. Momentum/emotion at 36.3% is essentially the old baseline and should not be chased.

The repeated pattern is therefore not “the booth predicts the next tick.” It is **the game opens the discount; a specific booth explanation distinguishes an overreaction from a value trap; the next material game event closes the window.**

## Player-prop audit

The match-specific anytime-goal series for these games is `KXWCGOAL`, not `KXWCPLAYERGOALS`. The latter is tournament-level (“will player score in the 2026 World Cup?”). Match-level 2+ goal contracts also lived inside `KXWCGOAL`; I found no settled `KXWCBRACE` rows in the queried result set. `KXWCSOA`, `KXWCAST`, and `KXWCFIRSTGOAL` supplied the other relevant settlements.

| Booth/player read | Natural contract | First lifted entry | Settlement | Gross R | Causation verdict |
|---|---|---:|---|---:|---|
| Ndoye central to rising SUI pressure | `KXWCGOAL … SUIDNDOYE14-1` | 7¢ | YES | **+13.29R** | Strong, before the goal |
| Gordon exploiting the ARG right/flank chain | `KXWCGOAL … ENGAGORDO10-1` | 10¢ | YES | **+9.00R** | Strong positional chain; first-goal also settled YES but was not hindsight-ranked |
| Bellingham to carry ENG after one goal | `KXWCGOAL … ENGJBELLI5-2` | 19¢ | YES | **+4.26R** | Specific follow-up/role thesis |
| Messi growing as creator | `KXWCSOA … ARGLMESSI10` | 39¢ | YES | **+1.56R** | Correct semantic route; two assists |
| Messi growing, mapped to goal | `KXWCGOAL … ARGLMESSI10-1` | 21¢ | NO | **-1.00R** | Same read, wrong contract |
| Gordon live run vs NOR | `KXWCSOA … ENGAGORDO10` | 58¢ | YES | **+0.72R** | Hit, but tiny printed size and very short window |
| Kane isolated, buy NO | Goal NO 94¢; SOA NO 96¢ | 94¢ / 96¢ | Both YES for NO | **+0.06R / +0.04R** | Correct fade, no value asymmetry |
| Lautaro pedigree vs ten-man SUI | `KXWCGOAL … ARGLMARTI10-1` | 17¢ | YES | **+4.88R theoretical** | Too generic to count |
| Enzo attached to generic ARG pressure | Goal/SOA | No legitimate pre-event receipt | YES | Not graded | Coincidence; explicitly rejected |

Settlement cross-checks also support the contract router:

- COL–SUI finished 0–0: named goal/SOA contracts settled NO and `No Goal` first scorer settled YES.
- NOR–ENG: Schjelderup scored; Bellingham settled YES at both 1+ and 2+ goals; Gordon settled YES on SOA/assist; Haaland and Kane goal/SOA settled NO.
- ARG–SUI: Ndoye, Mac Allister, Julian Alvarez, and Lautaro goal contracts settled YES; Messi goal was NO but SOA/assist was YES; Embolo goal/SOA was NO.
- ARG–ENG: Gordon, Enzo, and Lautaro goal/SOA settled YES; Messi goal was NO, while SOA and 2+ assists were YES; Kane and Bellingham goal/SOA were NO; Morgan Rogers SOA/assist was YES.

There is no captured Kalshi prop orderbook tape and no Bovada price capture in this trading repository. I used Kalshi settlement plus historical trade prints and did not access or modify the Legendary Picks repository. A future prop capture is what would make entry size, spread, slippage, correction timing, and swing exits honestly testable.

## LP “From the Booth” / “The Read” recommendation

The feature should surface an **evidence-backed discount**, not a sentiment badge. A useful card would look conceptually like this:

> **FROM THE BOOTH — ARG regulation YES, 7¢ ask**  
> “Four, five guys… time and space… chaos in front of goal.” — 20:42:07 UTC  
> **THE READ:** England has shifted to 5-4-1, removed attackers for defenders, and isolated Kane; Argentina still has regulation time and is adding attackers. The market fell from 27¢ to 7¢ after the Gordon goal and has not repriced this structural mismatch.  
> **Contract:** regulation winner only; a draw loses. **Market:** 6¢ bid / 7¢ ask, quote age 2s. **Window:** open until England changes shape, Argentina loses a player, or ask exceeds the configured value ceiling.

Every alert should contain:

- Canonical game ID, canonical team/player ID, verified lineup/substitution status, and the exact market ticker.
- Plain-language settlement semantics at the price: **regulation**, **advance**, **goal**, **score-or-assist**, **assist**, **shot on target**, or **save**.
- A short booth quote, raw audio/transcript time, extraction receipt time, and current quote age.
- Best bid, best ask, available size, pre-signal price, post-event drawdown, and the price ceiling at which the edge closes.
- Score, match clock, card state, substitution state, remaining time, and whether the market is active or suspended.
- A causal evidence chain: factual observation → mechanism → contract. Example: `Spence repeatedly beats Molina/Simeone side → Gordon receives weak-side/channel entries → Gordon goal/SOA`, not “Gordon looks good.”
- Counterevidence and an expiry condition. A good alert tells the user what would invalidate the read.
- Confidence split into **evidence quality**, **entity confidence**, **price freshness**, and **contract fit** instead of one opaque score.

Extraction priorities should be:

1. Verified lineup changes, players out of position, new roles, and substitutions that change the matchup.
2. Repeated positional evidence: overloads, 2v1 channels, isolation, line height, box entries, second-ball control, and a keeper repeatedly spilling or saving.
3. Injury/fatigue facts with a named player and visible consequence—not speculative “maybe hurt” prose.
4. Falsifiable historical/base-rate theses tied to a contract: prior comeback behavior, regulation-draw shape, shootout order, or keeper penalty record.
5. Player-action routing: box arrival/shot volume → goal or SOG; creation/final ball → SOA or assist; isolated striker → possible fade only if NO is still cheap enough; goalkeeper dominance → saves or team advance.

Hard gates before surfacing a play:

- Resolve subjects against the official team sheet. The Gordon “bench” lesson shows why the transcript cannot be the lineup authority.
- Reject commercials, other-match discussion, postgame recap, unresolved pronouns, and non-participant names.
- Collapse overlapping extractor windows into one episode and require a new factual development for a repeat alert.
- Require an executable ask and fresh book—ideally no older than five seconds—and suppress if the market has already moved materially in the predicted direction.
- Enforce clock/base-rate checks: cheap is not value when the required event is implausible in the time remaining.
- Make buy-only asymmetry explicit. Kane NO at 94–96 cents was correct but should fail the value gate.
- Do not let an LLM choose a prop after seeing the outcome. The referenced player, role, and contract family must be fixed at alert time.

### Capture work this study makes worth doing

Start live orderbook capture for the match-specific series discovered here: `KXWCGOAL`, `KXWCSOA`, `KXWCAST`, `KXWCFIRSTGOAL`, and any available shot/SOG/save series, plus the corresponding Bovada snapshots through LP’s existing integration when that repository is in scope. Store bid/ask ladders, status/suspensions, trade prints, limits, settlement definition, and canonical player ID. This would turn the current player settlement test into a true value-window and swing-exit study.

The ASR/extractor itself also needs a latency budget. In these files, raw transcript receipts sometimes lag the market event by tens of seconds, and extracted signals can lag the raw statement by roughly 0–3 minutes. In the SUI shootout the price moved before the transcript announced the miss. Fast game states need streaming partial transcripts or direct structured event data; otherwise the card must label the observation as post-move context, not a live play.

## Additional findings

1. **Draw is a missing outcome class.** The best COL–SUI pregame receipt was a regulation-draw/base-rate thesis, but a team-bullish/team-bearish extractor cannot represent it. Add `regulation_draw`, `extra_time`, and `shootout` outcome concepts.
2. **Contract semantics can invert an apparently correct call.** The first three winning team theses would have lost in the regulation team contract. Stable IDs and visible settlement text are mandatory.
3. **Price correction and information leadership are different.** Most winning windows closed on a goal, VAR/card, or shootout event. The booth often supplied conviction to buy the overreaction without causing the next price move. Label alerts `information-leading` versus `discount-confirming`.
4. **The prop namespace in the task was partly misleading.** Match-specific goals were under `KXWCGOAL`; tournament player goals were under `KXWCPLAYERGOALS`. Series discovery must be dynamic, then pinned to stable IDs.
5. **Player contracts remained useful in-game.** Historical prints exist after kickoff and around the audited signals. A prop tape would not merely help pregame—it would unlock the exact live windows seen for Ndoye, Gordon, Bellingham, and Messi.
6. **The extractor misses conjunctions and invents noise.** It missed the raw Argentina-resilience line after the SUI equalizer, separates related player/flank facts, and occasionally assigns generic or off-topic language to a team. The deployable unit is an evidence graph across several observations, not one isolated classification row.

## Limitations

- Four matches are a case study, not a powered estimate. Episodes within a match overlap and are not independent.
- The class table is descriptive and depends on noisy auto-extracted direction/subject labels; it excludes unresolved subjects, player props, and the draw thesis.
- Transcript timestamps are capture receipts, not word-level audio timestamps. Latency makes the measured “lead” generous in some slow windows and unusable in fast ones.
- Team R uses captured best ask/bid but excludes fees and size. Prop R uses lifted trade prints without a book, so it cannot establish obtainable size or swing exits.
- Candidate selection was manually audited for causation after the systematic join. The ranked table should guide a prospective alert specification, not be read as an out-of-sample backtest.

## Reproduction

The additive, read-only harness is `wc_transcript_mining.py`:

```bash
python3 -m py_compile wc_transcript_mining.py
python3 wc_transcript_mining.py --candidates
python3 wc_transcript_mining.py --events
```

The default/candidate run reports the full population counts and class table above, then the manually audited team candidates using the stable crosswalk. It reads the captured JSONL files and writes nothing.
