# Commentary evidence library — 2026-10-26

This library contains selected, exact transcript excerpts from the saved archive. Each entry keeps
the source file, 1-based JSONL line, transcript timestamp, sport, game/session key, subject as
actually identifiable, and a first-pass classification. Quotes are substrings of the stored ASR
text; spelling and grammar are not silently repaired. “Reported fact” means the commentator
reported it, not that it was independently verified. Blank or unresolved identity is intentional.

The examples are purposive evidence, not a prevalence sample. See the
[Corpus Insight Report](COMMENTARY-CORPUS-INSIGHT-REPORT-2026-10-26.md) for the stratified spot-check
method and the archive-wide caveats.

## Tennis

### TEN-01 — Aggression is being neutralized by depth and consistency

- **Sport / game:** Tennis · Jelena Ostapenko vs Sonay Kartal
- **Subject:** Ostapenko and Kartal
- **Classification:** Tactical matchup explanation; opinion and recommended adjustment
- **Source:** `data/orderflow/COMMENTARY_20261017.jsonl:844` · `2026-10-17T10:24:32.034600+00:00` · `iptv:TennisChannel2`
- **Quote:**

  > the key for Ostapenko, I think in this second set is to maintain the aggression that was serving her so well in the opening parts of this match but to just stop allowing Kartal's depth and consistency to dictate the terms of the match just has to be a little bit more patient

- **Review note:** This states a mechanism and an adjustment, rather than simply saying a player is playing well. It remains the commentator's analysis.

### TEN-02 — Live score/turnaround with unresolved opponent

- **Sport / game:** Tennis by declared channel sport · game unresolved
- **Subject:** Svitolina is named; the opponent is transcribed as “San Sonova” and is unresolved
- **Classification:** Current game-state report; reported fact
- **Source:** `data/orderflow/UNIDENTIFIED_COMMENTARY_20261014.jsonl:101` · `2026-10-14T04:11:42.946378+00:00` · `iptv:TennisChannel2`
- **Quote:**

  > what a turnaround here in the second set, San Sonova, there's 3-1 down, finds herself a break up, it's very much game on here, 4-3

- **Review note:** Clearly live-match language, but the transcript spelling does not justify assigning a canonical opponent or game.

### TEN-03 — Possible fatigue is speculation, not a condition report

- **Sport / game:** Tennis by declared channel sport · game unresolved
- **Subject:** An unnamed seed; “Shiba Kura” appears in the transcript and is not normalized
- **Classification:** Forward-looking assessment; speculation about fatigue
- **Source:** `data/orderflow/UNIDENTIFIED_COMMENTARY_20261022.jsonl:943` · `2026-10-22T12:38:22.907587+00:00` · `iptv:TennisChannel2`
- **Quote:**

  > The seed may be a little tired after a long swing in the previous venue. Maybe could be caught out a little bit and that's what Shiba Kura is going to have to do here.

- **Review note:** The speaker uses “may” and “maybe.” This is not evidence that a player is actually fatigued.

### TEN-04 — Body-language evaluation

- **Sport / game:** Tennis by declared channel sport · game unresolved
- **Subject:** “Layla Fernandez” as transcribed; canonical spelling and match unresolved
- **Classification:** Player evaluation; opinion
- **Source:** `data/orderflow/UNIDENTIFIED_COMMENTARY_20261025.jsonl:6` · `2026-10-25T02:28:28.636242+00:00` · `iptv:TennisChannel2`
- **Quote:**

  > Layla Fernandez. It's one of her strengths as just being positive when things don't quite go her way, her reaction is always a positive one in terms of her body language.

- **Review note:** ASR spelling is retained; no match identity is inferred.

## NCAAF

### CFB-01 — Reported lower-leg limitation and visible limp

- **Sport / game:** NCAAF · JMU @ APP
- **Subject:** Unnamed player; the quote does not identify them
- **Classification:** Player condition report plus performance context; reported observation
- **Source:** `data/orderflow/COMMENTARY_20261023.jsonl:151` · `2026-10-23T02:06:45.968253+00:00` · `iptv:ESPNU`
- **Quote:**

  > He's had a lower leg injury for most of the season and he's had to grit through it. That running you can see him kind of limping a little bit.

- **Review note:** The excerpt reports what the commentator says they observe. It does not support a more specific diagnosis.

### CFB-02 — Recommendation to adjust after a target is not getting involved

- **Sport / game:** NCAAF · TEM @ USF
- **Subject:** “Tyler Walker” and the Owls as transcribed; identity not independently checked
- **Classification:** Tactical evaluation and recommendation; opinion
- **Source:** `data/orderflow/COMMENTARY_20261004.jsonl:41` · `2026-10-04T00:09:03.821065+00:00` · `iptv:ESPNU`
- **Quote:**

  > I think it's now important that offensive coordinator Tyler Walker for the owls, he needs to adjust.

- **Review note:** The surrounding row says the offense has tried to involve a target without success. The quote is an analyst's proposed adjustment, not proof that the coach made it.

### CFB-03 — Injury timeout and uncertain player identification

- **Sport / game:** NCAAF · OSU @ IOWA
- **Subject:** Zach Lutmer is suggested in the transcript, but the ASR wording is uncertain
- **Classification:** Injury stoppage report; reported fact with uncertain identity
- **Source:** `data/orderflow/COMMENTARY_20261003.jsonl:506` · `2026-10-03T21:44:28.008020+00:00` · `radio:WBNS 97.1 Ohio State network`
- **Quote:**

  > we got an injured player there. Is it like Zach Lutmer number six? Yes, his safety for Iowa. This is an official timeout for an injury.

- **Review note:** Do not convert this into a confirmed injury record for Lutmer without checking an independent roster or game report.

## NFL

### NFL-01 — Fumble reverses a game narrative

- **Sport / game:** NFL · BAL @ ATL
- **Subject:** Baltimore Ravens; Sidney Brown is named in the adjacent play description
- **Classification:** Current play report plus game-state interpretation
- **Source:** `data/orderflow/COMMENTARY_20261012.jsonl:124` · `2026-10-12T00:42:31.739150+00:00` · `iptv:NBC`
- **Quote:**

  > We're seeing the Ravens have everything go right and all of a sudden they fumble the football and there it goes the other way.

- **Review note:** The fumble is an event claim. “Everything go right” and “turn of events” are the speaker's interpretation.

### NFL-02 — Coverage creates time for pressure to force a quarterback out

- **Sport / game:** NFL · MIA @ MIN
- **Subject:** Malik Willis is named in the same row; team identity from the game label
- **Classification:** Tactical causal explanation; play evaluation
- **Source:** `data/orderflow/COMMENTARY_20261004.jsonl:1931` · `2026-10-04T21:54:48.748011+00:00` · `redzone`
- **Quote:**

  > good coverage passing it through the zones. Then the pressure starts to get there and you force Malik Willis out of the pocket

- **Review note:** RedZone switches games. The row's game assignment should be checked against its surrounding feed before using it in a game-level study.

### NFL-03 — Reported return status and hamstring injury

- **Sport / game:** NFL · KC @ LV
- **Subject:** Rice, identified as Rashee Rice in the surrounding transcript
- **Classification:** Availability report attributed to Adam Schefter; reported status
- **Source:** `data/orderflow/COMMENTARY_20261004.jsonl:1965` · `2026-10-04T22:03:30.755284+00:00` · `redzone`
- **Quote:**

  > Adam Schefter reporting, Rice doubtful to return today due to the hamstring injury he suffered in the first quarter.

- **Review note:** This is a sourced report relayed by the broadcast, not an independent diagnosis or forecast by the commentator.

### NFL-04 — Current lineman injury framed against season-long line problems

- **Sport / game:** NFL · BAL @ ATL
- **Subject:** Roger Rosengarten as transcribed; Baltimore offensive line
- **Classification:** Current availability report plus historical team evaluation
- **Source:** `data/orderflow/COMMENTARY_20261012.jsonl:143` · `2026-10-12T00:47:36.972241+00:00` · `iptv:NBC`
- **Quote:**

  > Roger Rosengarten is down and hurt. This is a Ravens offensive line that has had a ton of problems so far this year.

- **Review note:** Separate the reported in-game injury from the commentator's season-level assessment.

## MLB

### MLB-01 — Repeated misses against a pitch type

- **Sport / game:** MLB · MIL @ SD
- **Subject:** “Mitchell,” surname only; canonical identity not confirmed
- **Classification:** Player-performance pattern and pitch matchup; reported observation
- **Source:** `data/orderflow/COMMENTARY_20261008.jsonl:193` · `2026-10-08T02:43:45.555312+00:00` · `iptv:FS1`
- **Quote:**

  > Mitchell he has struggled against the change of in this series. They've thrown him a lot. The Padres have he keeps swinging and missing.

- **Review note:** The ASR damages the pitch name and syntax. A follow-up line mentions a cutter, so pitch-level verification is required before coding a precise pitch sequence.

### MLB-02 — Manager describes a pitch-count plan

- **Sport / game:** MLB · LAD @ ATL
- **Subject:** Dodgers approach, attributed in the row to manager Dave Roberts
- **Classification:** Tactical plan; quoted team representative
- **Source:** `data/orderflow/COMMENTARY_20261006.jsonl:564` · `2026-10-06T23:16:19.432193+00:00` · `iptv:FS1`
- **Quote:**

  > we just got to keep going and you know not let him reset his pitch count

- **Review note:** This is the manager's stated approach in an interview, not an independent broadcaster claim.

### MLB-03 — Pitch-mix change after joining Atlanta

- **Sport / game:** MLB · LAD @ ATL
- **Subject:** “Tyler Mally” as transcribed; canonical player identity unverified
- **Classification:** Pitcher evaluation and historical comparison
- **Source:** `data/orderflow/COMMENTARY_20261007.jsonl:1527` · `2026-10-07T22:09:30.601987+00:00` · `iptv:FS1`
- **Quote:**

  > the big change has been his splitter usage since coming with Atlanta.

- **Review note:** The name is likely mistranscribed. Verify the pitcher and pitch usage against an independent game record before using this claim.

## NBA

### NBA-01 — Expected increase in wing-stopper use

- **Sport / game:** NBA · MIN @ NY
- **Subject:** Mike Brown is named; the wing names are transcribed as “bridges and an anobi”
- **Classification:** Coaching adjustment and forecast; reported quote
- **Source:** `data/orderflow/COMMENTARY_20261012.jsonl:1677` · `2026-10-12T23:48:27.944937+00:00` · `iptv:NBATV`
- **Quote:**

  > Mike Brown said we might see more of that from his wing stoppers, bridges and an anobi.

- **Review note:** The line reports a coach's expectation, not confirmation that the adjustment occurred.

### NBA-02 — Offensive role changes when stars sit

- **Sport / game:** NBA · ORL @ CLE
- **Subject:** Unnamed player; identity unresolved in the ASR text
- **Classification:** Role and lineup analysis; evaluation
- **Source:** `data/orderflow/COMMENTARY_20261011.jsonl:1672` · `2026-10-11T23:35:47.441880+00:00` · `iptv:ESPN`
- **Quote:**

  > your stars are sitting, you can get him the basketball, he can go generate offense.

- **Review note:** This is a useful role hypothesis but cannot be attached to a player from this excerpt alone.

## NHL

### NHL-01 — Avoiding the rush creates a transition-risk observation

- **Sport / game:** NHL · NJ @ DET
- **Subject:** Detroit Red Wings and New Jersey Devils
- **Classification:** Tactical assessment followed by current-play narration
- **Source:** `data/orderflow/COMMENTARY_20261013.jsonl:1018` · `2026-10-13T23:02:50.894380+00:00` · `iptv:ESPN`
- **Quote:**

  > The one thing that Red Wings don't want to do is open up the rush game for the devil's

- **Review note:** The surrounding sentence describes a poke check leading to a two-on-one. The transcript's team-name punctuation is retained.

### NHL-02 — Close-range miss evaluated as a “freebie”

- **Sport / game:** NHL · NJ @ DET
- **Subject:** “Finney” as transcribed; canonical identity unresolved
- **Classification:** Single-play performance evaluation; opinion
- **Source:** `data/orderflow/COMMENTARY_20261013.jsonl:1028` · `2026-10-13T23:07:52.255363+00:00` · `iptv:ESPN`
- **Quote:**

  > This is kind of a freebie for Finney. He just doesn't get enough wood on it. It goes off the heel of his stick.

- **Review note:** “Freebie” is an evaluative label, not an objective expected-goal estimate.

## Soccer

### SOC-01 — Norway changes its press after a hydration break

- **Sport / game:** Soccer · session tag `20260711_WC_NORvENG`
- **Subject:** Norway and England
- **Classification:** Tactical change and explanation; analyst opinion
- **Source:** `data/broadcast/20260711_WC_NORvENG_transcript.jsonl:1` · `2026-07-11T21:34:24Z` · broadcast-alpha session file
- **Quote:**

  > that's a tactical switch. I felt in the beginning of the game. They showed England too much respect by just sitting so far off

- **Review note:** Sport and match are inferred from the session tag and quote; raw transcript rows do not carry those fields.

### SOC-02 — Treatment is observed; injury is explicitly not asserted

- **Sport / game:** Soccer · session tag `20260711_WC_NORvENG`
- **Subject:** Erling “Halton” in the transcript; likely ASR error, not canonicalized here
- **Classification:** Physical-condition observation plus explicit uncertainty
- **Source:** `data/broadcast/20260711_WC_NORvENG_transcript.jsonl:229` · `2026-07-11T23:29:55Z` · broadcast-alpha session file
- **Quote:**

  > He was getting a lot of treatment on his left leg. And we can't speculate that there was an injury

- **Review note:** The broadcast itself warns against inferring an injury from treatment. Preserve that uncertainty.

### SOC-03 — Spain's press described as removing Argentina's options

- **Sport / game:** Soccer · session tag `20260719_WC_ARGESP`
- **Subject:** Spain and Argentina; midfield player names in the quote are ASR-uncertain
- **Classification:** Persistent tactical explanation and performance assessment
- **Source:** `data/broadcast/20260719_WC_ARGESP_transcript.jsonl:450` · `2026-07-19T22:07:48Z` · broadcast-alpha session file
- **Quote:**

  > It was all dictated by Roger in the middle of the park Roger in Ruiz and Alamo just dominated the game once again like they did against France didn't give Argentina a sniff

- **Review note:** The tactical claim is clear, but do not use the three midfield names as entities without audio or roster review.

### SOC-04 — Current emotional assessment qualified by prior outcomes

- **Sport / game:** Soccer · session tag `20260712_WC_ARGvSUI`
- **Subject:** Argentina; the player receiving the card is not identified by this excerpt
- **Classification:** Current-state opinion plus historical context and rhetorical forecast
- **Source:** `data/broadcast/20260712_WC_ARGvSUI_transcript.jsonl:66` · `2026-07-12T02:31:10Z` · broadcast-alpha session file
- **Quote:**

  > Argentina are rattled just at the moment. That's why he's yellow-carded for that challenge. And Argentina have been rattled before of this World Cup. And they've always come out on the right side of the result.

- **Review note:** The same row contains an emotional opinion and a historical claim. The prior-results claim needs independent verification.

### SOC-05 — Club América's pressure described as preventing Portland from breaking out

- **Sport / game:** Soccer · session tag `20260809_LCUP_PORAME`
- **Subject:** Portland Timbers and Club América
- **Classification:** Persistent tactical pattern; analyst explanation
- **Source:** `data/broadcast/20260809_LCUP_PORAME_transcript.jsonl:93` · `2026-08-10T04:43:48Z` · broadcast-alpha session file
- **Quote:**

  > you could see how many times the Portland Timbers defending in their own defensive third winning the ball and coming away and you think this is it they've got a break

- **Review note:** This is soccer content even though the keyword index currently classifies the `LCUP` filename as esports.

### SOC-06 — Inter Miami match status in a mixed session

- **Sport / game:** Soccer · session tag `20260805_LCUP_ASLMIA`
- **Subject:** Inter Miami and Messi as named in the broadcast
- **Classification:** Match-state/player-stat report
- **Source:** `data/broadcast/20260805_LCUP_ASLMIA_transcript.jsonl:75` · `2026-08-06T02:02:19Z` · broadcast-alpha session file
- **Quote:**

  > We know Messi two goals and an assist update you really quickly again if you're just joining us on our inner Miami radio network.

- **Review note:** This is match coverage, but the same file later transitions to ESPN Radio talk. Do not assign one game to the whole session without segment review.

## Esports

### ESP-01 — Draft/matchup pivot discussed

- **Sport / game:** League of Legends · session tag `20260709_MSI_BLGvHLE`
- **Subject:** Teams are represented by the session tag; champion names are ASR-uncertain
- **Classification:** Tactical/draft analysis; recommendation
- **Source:** `data/broadcast/20260709_MSI_BLGvHLE_transcript.jsonl:75` · `2026-07-09T09:43:53Z` · broadcast-alpha session file
- **Quote:**

  > to pivot away from the matchup could be a good idea so eliminating some of those better options

- **Review note:** The quote identifies a strategic concept, but the transcript is insufficient to reconstruct which champion or lane matchup.

### ESP-02 — Team composition called a problem as a flank begins

- **Sport / game:** League of Legends · session tag `20260709_MSI_BLGvHLE`
- **Subject:** HLE is named; player names in the surrounding text are not normalized
- **Classification:** Tactical evaluation plus current-play report
- **Source:** `data/broadcast/20260709_MSI_BLGvHLE_transcript.jsonl:289` · `2026-07-09T11:33:31Z` · broadcast-alpha session file
- **Quote:**

  > the compositions that are starting to become a problem for HLE. Yeah they're gonna have to find some crazy angle and they're going for it now teleport with the flank from delight.

- **Review note:** This couples a persistent composition assessment with a specific in-game flank; treat these as separate claims.

### ESP-03 — Player called off-series with a rebound prediction

- **Sport / game:** Call of Duty esports · event tag `20260716_CDL_CHAMPS`; teams not resolved
- **Subject:** “Abe” only; surname/team unresolved
- **Classification:** Player evaluation, historical comparison, and forecast
- **Source:** `data/broadcast/20260716_CDL_CHAMPS_transcript.jsonl:88` · `2026-07-16T20:06:31Z` · broadcast-alpha session file
- **Quote:**

  > I think it's definitely just an off series for him. I think as far as Abe goes, he's pretty consistent to just be the guy that he needs to get done and I don't feel like we saw a lot from him throughout these three maps. But I will say I expect to turn around.

- **Review note:** This is explicitly an analyst opinion and expectation, not an established player trend.

## Non-game content and session boundaries

### MIX-01 — An LCUP-tagged session switches to ESPN Radio talk

- **Sport / game:** Not a soccer game at this point in the session; transcript file tag is `20260805_LCUP_ASLMIA`
- **Subject:** No current-game subject
- **Classification:** Non-game radio programming
- **Source:** `data/broadcast/20260805_LCUP_ASLMIA_transcript.jsonl:223` · `2026-08-06T03:16:20Z` · broadcast-alpha session file
- **Quote:**

  > What sports conspiracy theories are out there that you're intrigued by? That's next on Game Down and ESPN Radio on the All New ESPN app.

- **Review note:** This follows Inter Miami match coverage in the same transcript file. It demonstrates session drift, not a soccer claim.

### MIX-02 — Commercial inside a game-labeled NCAAF transcript

- **Sport / game:** NCAAF feed · TEM @ USF row label
- **Subject:** No game subject
- **Classification:** Advertisement/non-game content
- **Source:** `data/orderflow/COMMENTARY_20261004.jsonl:1` · `2026-10-04T00:00:04.998806+00:00` · `iptv:ESPNU`
- **Quote:**

  > Plus, rapid radios are great for emergency preparedness and for keeping in touch with your loved ones.

- **Review note:** A game label on a row does not mean its text is about the game.
