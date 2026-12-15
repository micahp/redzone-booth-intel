# 2026 NFL team tendencies: one offense line and one defense line per team (as of 2026-12-15)

This file combines all earlier tendency files into one:
- `NFL-2026-TEAM-STYLE-ONE-LINERS.md` (web),
- `NFL-2026-TRANSCRIPT-STYLE-LINES.md` (Nov),
- `NFL-2026-TRANSCRIPT-STYLE-LINES-DEC.md` (Dec),
- `NFL-SNF-TRANSCRIPT-ADDITIONS-2026-11-29.md`.

Its transcript evidence comes from a fresh pass over every captured day, using booth lines only (the RedZone host is removed by voice).

## How it was built

1. **Corpus.**
   - RedZone Sundays: only lines the voice split labels BOOTH. These are Nov 22, Nov 29 and Dec 6. Dec 13 RedZone (12:00–18:45) is included: its night game had 1 host-flagged segment out of 2,966, and the RedZone window was 31% host by words.
   - Single-game broadcasts: all lines. These are:
     - Nov 25 GB@LAR,
     - Nov 26 Thanksgiving (three games),
     - Nov 29 LV@CLE,
     - Dec 6 HOU@PIT,
     - Dec 7 DAL@SEA,
     - Dec 10 MIN@NE, up to 22:30 (after that it is basketball),
     - Dec 13 BUF@GB.
2. **Candidates.** `tendencies/extract_candidates.py` keeps a line if either:
   - it has habit or season language ("all year", "this is a defense that", "tend to", "bread and butter", ...), or
   - it has a scheme term and a "they / this defense" subject.

   This gives 670 candidates.
3. **Crediting a team.** A line is credited by team name, by coach (from the staff list), or by player. Players come from 2026 ESPN box scores: 1,357 players, all 32 teams, in `reference/name_team_2026.json`. The name can be on the line or within two lines of it. 446 of the 670 candidates are credited to at least one team.
4. **Curating.** I read the candidates for each team and checked any attribution in doubt against the raw transcript, looking at who had the ball and who made the play. The quotes below are verbatim transcript text, transcription errors included.

**Strength labels**
- **Season claim:** the broadcaster states a season-long pattern or a season stat ("all year", "this season", "this is a defense that...").
- **Multi-game:** the same pattern appears in two or more captured games, or a captured game agrees with a dated web source.
- **Single game:** one game or one play only.
- **Web only:** no booth evidence in the captures. The web line (Nov 4–13 sources) stands alone.
- **Thin:** nothing usable from either source.

**Web sources** (from the old one-liners file)
- RING: The Ringer, Nov 13
- ESPN: ESPN midseason, Nov 12 (*sum* = summary)
- YAH: Sporting News via Yahoo, Nov 4
- SI: SI MMQB, Nov 11

**Timestamps** are local Central time on the capture day, in the form `Mon DD HH:MM:SS (feed)`. The feed is RZ (RedZone booth) or the game.

## Corrections to the earlier files

- **"This is a defense that doesn't blitz a lot. But when they do, they like to bring defensive backs" (Dec 7 19:57:46) is Seattle's defense, not Dallas's.** The blitzer named is Devon Witherspoon of Seattle, and Dallas had the ball. The same goes for the follow-up at 20:28:36–44 ("bottom of the league [in blitzing]... number one in bringing secondary players") and for "plays a lot of zone coverage, but they match within that zone" (19:35:42, on a CeeDee Lamb catch).
- **"Created pressure by bringing one more... different wrinkle, pressure through the A gap" (Dec 10 20:19:15–30) is New England's defense, not Minnesota's.** Cousins was under pressure, and Gonzalez intercepted him. The booth does name Flores in that stretch. The other Flores lines on Dec 10 (21:13:05, 22:08:20, 22:16:02) really are about Minnesota's defense against DeVito.
- **Pittsburgh:** Tomlin resigned. Mike McCarthy is head coach and Mason Rudolph is his quarterback (Dec 6 21:14). The web phrase "still stylistically a Mike Tomlin team" is out of date.
- **Las Vegas:** the web line "play action on 26.3% of Cousins' dropbacks" is out of date. The Nov 29 booth says Cousins was "traded to Minnesota" (21:28). Fernando Mendoza is the Raiders' quarterback.
- **Sean Payton → DEN. Dan Quinn → WSH head coach. Jonathan Gannon → GB defensive coordinator** (not Arizona).
- **Transcription spellings:**
  - NE DC Zak Kuhr comes out as "Zach Courg" or "Zach Kerr".
  - Dallas's new play-caller comes out as "Mike Petten"; it is Mike Pettine (play-caller since Nov 18; Parker keeps the DC title).
  - "Bone makes" is Bo Nix.
  - "Davido" or "Davida" is DeVito.
  - "Yakis" is Gabe Jacas.

## Offense

| Team | Offense tendency and evidence | Strength |
|---|---|---|
| ARI | Grinds out long drives on the ground: "what they've done all season long which is just matriculate the ball down the field" (Nov 29 16:11, RZ); "biggest number of 10 play drives in the National Football League this year now with 28" (Nov 29 17:08:58, RZ). Has not tried a two-point conversion all year (Dec 6 17:53:34, RZ). Web: OL "can't slow defenders" (ESPN) | Season claim |
| ATL | Fourth-down conversion is weak: "The Falcons just 30 percent on fourth down this year" (Dec 6 14:12:44, RZ). Stefanski still "says go for it" (Dec 6 14:40). Web: Penix 2.62 s time to throw (ESPN) **Dec 13:** "Atlanta has converted just 35% of their four downs this year. That's 4th worst in the NFL" (Dec 13 13:53:42, RZ) | Season claim (stat), multi-game |
| BAL | Web only: 25 OL combinations, the most in the NFL; lost Jackson (RING, ESPN) **Web, in-season (mid-Nov):** without Jackson (thumb), fourth starting QB in four weeks; Brissett acquired from ARI. First-year OC Declan Doyle is running "kind of Chicago's offense without Chicago's personnel" (Orlovsky). 14.6 points a game over the last five, 30th [W1][W2]. Booth agrees: Brissett starting and under pressure (Nov 29, Dec 13 RZ). | Web in-season + booth context |
| BUF | Can't hit deep passes; lives on short throws and Allen's legs: "One of the issues for the Buffalo Bills this year is they just don't seem to be able to get their deep passing going. So much of this offense now has been placed just like that" (Dec 13 19:54:34). "There are so many times in his big moments it's when he runs" (Nov 26 22:05:14). Cook has a rushing TD in 12 straight games (Dec 13 21:49). **Conflicts with** web "8.6 yds/att, passing does the work" (SI, Nov 11) | Season claim, multi-game |
| CAR | "Second most improved offense this season compared to last year" (Dec 6 17:09, RZ). Web: shotgun-heavy, pass-first (RING) | Season claim |
| CHI | Wants a run game it doesn't have: "They've talked about the run game ad nauseam recently in Chicago and they need to get going" (Nov 26 13:58). Caleb Williams checks out of a loaded box (Dec 6 14:46, RZ) | Single game |
| CIN | Two-minute offense: "Bengals have scored 44 points in the last two minutes of first halves this season. That's second to the NFL" (Dec 6 13:31:34, RZ). Web: vertical, passes on 64.7% of plays (ESPN) | Season claim (stat) |
| CLE | Slow starts and sacks, saved by late drives: "the biggest issue with the Browns offense all year long. They just simply take too many sacks" (Nov 29 22:10:15); "outscored by 65 points in the first quarter this year" (19:59:30); "They're a slow starting team" (20:09:45); "a struggle for the Browns offensively all year long, except for two situations. End-to-half and end-to-game. This is when they thrive" (20:38:33). Agrees with web (most sacks taken, RING) | Season claim, multi-source |
| DAL | Best scoring offense, physical run plus two star receivers: "The Cowboys offense... Lead the league in points per game" (Dec 7 20:10:12); "physical downhill assault... 12 straight red zone touchdowns" (Nov 26 17:00); "only Dallas and San Francisco have scored more points" than Buffalo (Dec 13 19:24) | Season claim, multi-game |
| DEN | Moves Nix out of the pocket on easy reads: "what they've been doing this whole time, right? Getting [Bo Nix] outside of the pocket. He has an easy read low to high" (Dec 6 16:54:47, RZ). Changes personnel often: "Every one of their personnel groups changed" (Dec 6 16:14:35, RZ). Nix has thrown two red-zone INTs "this year" (Nov 22 15:55, RZ). Web: passing compressed; Nix takes more shots in the second half (YAH, RING) **Dec 13:** comeback team, "so good in the fourth quarter under Bo Nix. Already five wins this year when they've trailed in the fourth quarter. At 104 fourth quarter points, that's third in the league" (Dec 13 14:30:04, RZ) | Season claim (late-game stat) + single game |
| DET | Aggressive on fourth down: "Dan Campbell. We know he's aggressive... fourth and one, the quarterback sneak" (Nov 26 13:57); "being as aggressive as he is of course He's going for it" (15:13). Web: Goff and Gibbs carry it (ESPN) | Multi-line (one game) + reputation |
| GB | Deep passing with no run game: "We haven't seen that deep shot yet out of the Green Bay Packers, and that's what they've been doing all year" (Dec 13 20:24:04); "Yes, he's been under pressure. Yes, the running game hasn't been there" (20:24:52); "If this is your first time watching them this year, you would go, wow, this is a really good running team. And it just hasn't been" (20:45:08); Love goes "right back" to a receiver after a drop, "multiple times this year" (Nov 25 20:06). Agrees with web (leads in explosive pass rate, last in rushing) | Season claim, multi-source |
| HOU | Offense carries the team on deep shots and Caley's RPOs: "The difference last year the defense dug them out this year. It's the offense carrying the shovels" (Dec 6 19:17:10); "Big play downfield... That's what the Houston Texans have been doing all year" (20:02:00); "He's the one that brought the RPO stuff in here" (Caley, 20:22:26); "a very complex offense... Looks a lot better this year" (20:25:51). Under pressure they switch to "quick throws to the back" (19:56:59) **Dec 13:** Stroud keeps moving in the pocket: "he's been moving and shifting around the pocket really well this year" (Dec 13 13:39:03, RZ) | Season claim, multi-source (web: Stroud-led passing; run 3.4 ypc) |
| IND | Web only: run lanes hard to create; Jones at a career-low 60.3% completion (ESPN) **Web, in-season:** QB switch. Jones was released after a 26-3 loss at HOU (Nov 19), and Richardson starts. Steichen leans on Richardson's arm and legs and added new run-game wrinkles; Taylor 107 yds in a 27-0 win at PHI (Dec 13) [W3][W4]. The booth's Dec 13 RZ lines show Richardson in direct-snap/RPO looks (13:53:56, 18:32:49). | Web in-season (Dec 13) |
| JAX | Web only: lowest off-target rate (9.2%), top-six EPA (RING, ESPN) **Web, in-season (late Nov):** Coen calls plays, OC Udinski game-plans and stresses "simpler game plans"; heavy on motion and checks at the line. In a loss before Week 12: 5 of 15 on third down, 1 TD in 6 red-zone trips [W5][W6] | Web in-season |
| KC | Short game and yards after the catch, mostly screens: "run after the catch that's the name of the game with the Kansas City Chiefs. Now granted a lot of that has been in their screen game this year" (Nov 26 21:09:06). Linemen hold when Mahomes extends plays: "anytime Mahomes holds the ball his offensive linemen tend to hold" (20:40:09). Center-exchange problems "this year" (20:27). Agrees with web (no 20+ air-yard completion since Week 4, ESPN) **Dec 13 (attribution from context, not named on the line):** "a little more under center, a little more run focused" after "[Mahomes] has never had a running game in a guy like this" (Dec 13 12:14:38–50, RZ) | Season claim, multi-source |
| LAC | Struggling, penalty-prone offense: "Chargers offensive line this season has committed the second most penalties in the NFL" (Nov 29 15:52:55); "It's not pretty without Herbert. It hasn't been pretty this year with Herbert" (17:54); "Justin Herbert has been zoned a ton this year" (Nov 22 17:02:19, so expect zone against them); up-tempo on Nov 22. Web: league-low 14.1 ppg (YAH) **Dec 13:** Herbert is rarely pressured but handles it well: "Teams haven't pressured him much this year. And he's actually operated as a top five quarterback under pressure or when he sees blitz" (Dec 13 17:29:46, RZ) | Season claim, multi-source |
| LAR | Thin scheme. McVay making do "with the pieces that he has" (Nov 25 22:03). Web: "the run game's been good"; Stafford nine INTs (SI, ESPN) **Web, in-season:** less play action and under center than 2025. Play action fell from 34.6% (2025) to 25.9% of dropbacks; 50.4% shotgun, 69.8% motion [W7]. Heavy 13 personnel (63.5% vs ARI, Nov 25) [W8]. Stafford 20 TD / 13 INT; three of four sacks vs a recent opponent came on play action (McVay, Dec 14) [W9]. Booth (Dec 13): SF blitzed every under-center snap; "the Rams offensive line's done a great job for the most part this year protecting him" (16:21:49, RZ) | Web in-season + booth, multi-source |
| LV | Runs the passing game through the RB: "Ashton Jeanty has been dangerous in the pass game all season long. Their third leading receiver is a runner" (Nov 22 16:41, RZ). Mendoza is the QB now; the web play-action line was about Cousins and is out of date **Dec 13:** "They're not getting a lot out of their play action game, which is what Mendoza's strength is"; "for all of their struggles in the ground game, [Jeanty] has been among the best pass catching backs" (Dec 13 16:46:09, 16:47:03, RZ) | Season claim, multi-game |
| MIA | Quick game: "Another quick game, quick passing game from the Dolphins" (Dec 6 16:01, RZ). Disciplined: "second fewest penalties on average in the league" (Nov 29 12:40, RZ). Web: Willis extends plays (ESPN *sum*) | Single game + season stat |
| MIN | Play action and duo runs, with Jefferson one-on-one: "back to their bread and butter. Duo once again" (Dec 6 18:15:29, RZ); O'Connell, "this is what our offense is trying to look like... play action" (Dec 6 16:40:14, RZ); play action "seven of eight for 101 yards" (Dec 10 20:51:55); "Cousins likes to give Justin Jefferson... a chance" (21:22:03); in-breaking routes "a real strength since Cousins" (20:53:47). Weakness: "they gotta pick up their blitzes better" (22:26:11) | Multi-game (two games) |
| NE | Run-first with Stevenson, no tempo, short passing: "New England has run only six no huddle plays all year. That's the fewest in the NFL" (Nov 29 15:11:40, RZ); "this offense has too many negative plays all season long Josh McDaniel's talked about that" (16:08:23, RZ); "It's been all Stevenson... he's done so much for this offense this year" (17:23, RZ); "Establish your identity. Go run the football" (Dec 10 20:40:09); "they have not gotten the ball downfield at all" with DeVito (Dec 10 20:57:56). Web line (Maye "on an island") is out of date | Season claim, multi-game |
| NO | Tempo: "comes out explosive... continuing with tempo" (Dec 6 18:44, RZ). Web: Shough sacked 20 times (ESPN) | Single game + web |
| NYG | Ball security problem: "the 19th fumble by the Giants this season, third most in the NFL" (Nov 29 14:53:13, RZ). Inside runs from jumbo sets with an extra lineman (Dec 6 13:10, 13:58, RZ). Web: explosive plays with Nabers (RING) **Dec 13:** "Giants have been a very good fourth down offense converting this year" (Dec 13 17:55:19, RZ) | Season stat + single game |
| NYJ | Efficient, low-risk QB play: Glenn on Geno Smith, "this is what he has done all season" (Nov 22 16:47:32, RZ); converted 8 of 10 on third down that day (17:12:47) | Season claim (coach quote) |
| PHI | Third-string QB (Joe Milton) and injured skill players: "Jalen Hurts has been out most of the year with blood clots... the Eagles are on their third quarterback" (Nov 26 15:58); "skill position players have been wrecked by injuries all year long" (16:04). Web: passing 29th; new scheme under Mannion (ESPN *sum*) | Season claim, multi-source |
| PIT | McCarthy's offense with Rudolph at QB (Dec 6 21:14). No scheme line. Web: dink-and-dunk in low-scoring games (RING; the Tomlin framing is out of date) **Web, in-season:** McCarthy calls plays; Rudolph runs calls off a wristband, and McCarthy took over the two-minute calls that Rodgers used to make [W10][W11]. Rudolph's deep ball "makes a world of difference" (Post-Gazette) [W12]. Weakness: red-zone offense ranked last in the NFL, per a column after a 27-9 loss at JAX [W13] | Web in-season |
| SEA | Runs the ball under first-time play-caller Fleury: "they have leaned heavily on the run game they've been strategic in how they've thrown the ball" (Dec 7 20:15:31). Web: passing goes through Smith-Njigba (RING) **Dec 13:** heavy personnel, tight ends in the run game, scoring down: "they like to run on the heavier personnel groups and multi-tight ends" (Fleury, Dec 13 17:12:24, RZ); "the tight ends... so involved in the run game" (15:34:32); "a Seahawks team trying to find their identity they averaged 28 a game last year they were averaging 21" (15:33:41) | Season claim, multi-game |
| SF | Protects Purdy and uses his scrambles: "Brock Purdy wasn't touched. He hadn't been sacked until... week five" (Nov 29 15:29, RZ); "The x-factor for this offense is Purdy on scramble plays" (Dec 6 14:54, RZ); OC "wished early season he had called more runs in the red zone" (Dec 6 13:47, RZ). Web: explosive, Shanahan scheming (SI) **Dec 13: less play action and Purdy off schedule.** "They're doing way less play action. It's always been a staple of the S[hanahan offense]" (Dec 13 16:10:11, RZ); "Purdy with a straight drop where he's been so affected this year" (16:07:50); Kittle open and missed "second week in a row" (16:10) | Season claim, multi-game |
| TB | Booth thin: the "jumbo tight end" line on Dec 6 13:53 still needs its game checked. Web: "old-school" run game, 1,475 rush yds, the league's best (ESPN *sum*) **Web, in-season (Nov):** Zac Robinson's wide-zone run game around Bucky Irving leads the NFL in rushing yards and is second in yards per carry [W14][W15]. Agrees with the November web line | Web, multi-source (preseason + in-season) |
| TEN | QB using his legs; goes for it on fourth down: "using his legs. It's something that needs a lot more this year" (Dec 6 14:06, RZ); two fourth-down tries in 11 personnel on Dec 6. Web: "new offense", Tate a bigger factor (YAH) | Single game + web |
| WSH | Shortens the game with a lead: "Washington really shortening this game right now with the lead. Yeah, methodical" (Nov 29 17:40:52, RZ). Quinn kicked a third-down field goal, "a deep analytics play" (Dec 6 14:47, RZ). Web: wants an under-center look but is bottom five in under-center plays (RING) | Single game + web |

## Defense

| Team | Defense tendency and evidence | Strength |
|---|---|---|
| ARI | No scheme line. "Arizona's the worst... in the last two minutes of halves this year" (Nov 29 16:40, RZ) **Web, in-season:** DC Nick Rallis fired Nov 23 after allowing 34 points two weeks running (31st in points allowed); Teryl Austin is interim DC, and the first game under him looked "like a different group" [W16][W17]. Earlier: about 15% blitz rate under Rallis, mostly Cover 3/Cover 4 (2025 data) [W18] | Web in-season (scheme now in flux) |
| ATL | Goal-line stand: "They had seven plays inside the 10, and the Falcons stopped them all" (Nov 29 13:21, RZ). Discipline: "their last three games a combined 33 penalties" (Dec 6 12:51, RZ) | Single game |
| BAL | Blitzes more: "threw that right into the slot blitz of the Ravens" (Nov 29 15:15:47, RZ). Soft Cover 2 man vs Houston: "really soft coverage looks like they go to a cover two, man" (Nov 29 14:28:58, RZ). Web: "blitzing more aggressively in the last month" (RING) | Multi-game (web + booth) |
| BUF | Run defense much improved; pass rush can be soft: "big story with the bills this year is their defense The run defense specifically has been greatly improved" (Dec 6 15:45:54, RZ); "The front seven of the Buffalo Bills if they win a Super Bowl this year will be a major reason" (Nov 26 20:40). But on Dec 13 GB ran inside and "if the Buffalo Bills can't get more pressure than this they're going to have a tough time" (21:58). Web: leaky secondary (SI) | Season claim (run D), multi-game |
| CAR | No scheme line. Most-penalized team: "that's been a problem all season long they're the most penalized team in terms of number of penalties called and also yards" (Dec 6 15:42:13, RZ). Web: coordinator Evero fired | Season claim (discipline only) |
| CHI | Brings heat on third and long: "Bears bringing heat" (Dec 6 14:58, RZ). Web: Simmons "transforming their defensive front four" (RING) | Single game + web |
| CIN | Web only: inconsistent on third down and on big runs (ESPN, YAH) **Web, in-season:** As of Oct 27, ninth in scoring defense and 12th in EPA/play, but weak against tight ends and over the middle; Al Golden's third-down blitzes were a recurring weapon [W19]. Dec 6 vs CLE "as frustrating of a game as it has delivered all season" [W20] | Web in-season |
| CLE | Man-coverage team: "They're a man team, and that's a man situation, but they wanted to have eyes on the quarterback. So they played zone" (DC Rutenberg, Nov 29 21:39:34). Five sacks of Burrow on Dec 6; the defense "came to play today and really this season" (Dec 6 16:42, RZ) | Season claim, multi-game |
| DAL | Undisciplined, poor tackling, weak pass rush, zone behind a four-man rush: "the undisciplined play that we've seen from Dallas defensively all year" (Dec 7 19:27:23); "misfitting runs. They can't tackle. And it's really been a historic bad defense all season long" (20:51:45); "too many missed tackles. All season" (21:09:07); "This four man rush does need to come alive. They are playing more zone" (Nov 26 16:35:10); "they've struggled all season long getting to the passer" (19:10:18). **Conflict:** "back to back weeks of five sacks" (Nov 26 19:00). New play-caller Mike Pettine (transcribed "Mike Petten") replaced Christian Parker on Nov 18; Parker keeps the DC title (Dec 7 19:27; ESPN). Agrees with web ("poor tackling", YAH) | Season claim, multi-game, multi-source |
| DEN | Man-to-man got burned by a mobile QB: "Vance Joseph went man to man with no spy. He can't make that mistake again" (Nov 22 17:54, RZ). Web: multiple pick-sixes; "dialed in" some weeks (RING) | Single game + web |
| DET | Blitzes the QB: "Again they bring the blitz... As Williams is attacked" (vs CHI, Nov 26 13:19). Web: pressure-based, Hutchinson (YAH) | Single game + web |
| GB | Top pressure rate from Gannon's unblocked looks; good first-down run defense: "Highest pressure [in the] NFL so 40% of the dropbacks... Jonathan Gannon's team has done a great job of generating all those unblocked pressures" (Dec 6 12:49:54, RZ); "They've been playing well on first down against the run" (Dec 13 19:52:18); "The Packers have been terrific late in quarters this season" (20:56). McKinney leads the NFL in INTs (Nov 25 20:12) | Season claim, multi-game |
| HOU | Kicking-unit blocks and Will Anderson: "the Texans have three block[ed] field goals this season" (Dec 6 22:09:30); Anderson "double teamed six of his 20 pass rush[es]" (20:58). Web: 19th overall; Ryans calls the defense (ESPN) **Dec 13:** "They do a great job getting their hands up, affecting kicks... Matt Burke, defensive coordinator" (Dec 13 14:40:11, RZ) | Season stat, multi-game + web |
| IND | No credited line. A Nov 29 "cover zero look" (14:31:59, RZ) can't be pinned to IND or NYG **Web, in-season (Oct 14):** league-worst pressure rate, "bend-and-break". Anarumo runs an under front with man-match quarters and relies on Gardner in man [W21][W22] | Web in-season |
| JAX | Shows pressure, then bails out: "showing pressure and then bailing out of it" (Dec 6 18:42, RZ). Web: added run-stopping DTs | Single game + web |
| KC | "the 10th defensive penalty 10th on the Chiefs is the most by anyone in the league this year" (Dec 13 15:03:13, RZ). Also stingy: "Only Kansas City and Minnesota have allowed fewer points per game than the Seattle Seahawks" (15:29:36). Earlier: No booth scheme line. Web: 11 takeaways (ESPN) | Season stat |
| LAC | Blitz looks, plus a run defense that gets gashed: "Blitz look from the Chargers" twice (Nov 22); "untouched this Chargers defense" on Stevenson's run (Nov 29 17:23, RZ). Web: "folds under the pressure" (RING) | Multi-line + web |
| LAR | Deep defensive line: "the depth of this defense is... something special" (Nov 25 19:44); six sacks on 32 passing plays that game | Single game |
| LV | Disciplined: "Las Vegas, the least penalized team in the NFL this year" (Nov 22 16:30:34, RZ); "Raiders have been very good in terms of lack of penalties this year" (Nov 29 22:03). Pressured Watson late (Nov 29 22:21). Scheme thin **Dec 13 vs LAC:** "they played a lot of four man rush with one safety in the middle of the field. And a lot of zone", and blitzed later when that failed (Dec 13 16:55:49, RZ) | Season claim (discipline) |
| MIA | No credited line. Web: several strong recent games (ESPN *sum*) **Web, in-season (Nov):** better than the record. Held DET to its season-low output (Nov 8); run defense allowed 3.0 yds/carry in Weeks 11–12 without its top three DTs. Weakness: fades after halftime, especially in the third quarter [W23][W24][W25]. Hafley calls the plays; DC Duggan runs the unit | Web in-season |
| MIN | Flores: shows pressure and drops, eight-man fronts, zone behind it: "aggressive defense walks up seven and eight and plays a lot of zone behind it" (Dec 10 21:13:05); "It's not just that they blitz... an aggressive seven man eight man front... They play almost like linebackers on the defensive line" (22:08:20); "show pressure and bring the pressure, show pressure and drop, create confusion" (22:16:02); "seven of their 10 wins, they've held opponents under 16 points" (22:25:07). Agrees with web (blitz is the base scheme, YAH/ESPN) Top-three scoring defense (Dec 13 15:29:36, RZ). | Season claim, multi-source |
| NE | Kuhr disguises coverages and pressures from everywhere, picking his spots: "cycling through his coverages, showing a little bit of man, a little bit of cover two, a little bit of cover three" (Dec 6 17:23:15, RZ); pressure from "seven different players" (Dec 6 15:27:48, RZ); "created pressure by bringing one more... different wrinkle pressure through the A gap" (Dec 10 20:19:15–30, corrected from MIN); "very selective when he's bringing pressure" (Dec 10 20:26:46); a couple of cover zeros (20:35:33) | Multi-game |
| NO | No credited line **Web, in-season (Nov–Dec):** Staley's 3-4, Fangio-style zone-match (Cover 3-heavy). Allowed 22 points or fewer in every November game; held Burrow to 141 yards. Then gave up 52 to CAR [W26][W27][W28] | Web in-season |
| NYG | Strong through injuries: "They've done such a good job of navigating through major injuries this season" (Nov 29 13:52:03, RZ); "Giants brought the house" on third and long (Nov 29 14:20). Web: "sold out to stop the run", top rushing success rate (RING) **Dec 13:** shadows the top receiver in man: "in most man to man situations... Deontay Banks will be matched up against JSN. He's been one of the better man cover corners in the league this year" (Dec 13 16:24:04–19, RZ) | Season claim + web |
| NYJ | More zone lately: "the last two weeks the Jets zone defense their usage has gone way up" (Nov 22 17:02:19, RZ). Glenn wears the green-dot headset. Web: Bailey 5.5 sacks (YAH) | Multi-game claim |
| PHI | Lost its pass rush; gives up explosive plays; few takeaways: "They've been known for their pass rush the last five years. Well, this year has not been the case... 20th in the league in sacks" (Nov 26 16:54:31); "given up a ton of explosives this year" (15:57:28); "on the field really too much on defense" (16:55:06); "only got three interceptions five total takeaways all season long" (18:49:08, credited from context: Trotter made the tackle). Compensates with blitz looks: "Eagles come with the blitz", "show blitz" (Nov 26, RT). Web: "stingy, tough" (SI) | Season claim, multi-source |
| PIT | Elite first-down run defense; Queen blitzes after showing a drop: "It is an art the way they play first down run defense" (Dec 6 20:59:40); "Here they come with the blitz on second down" (19:27:29); Queen "will drop back and then blitz" (21:02:31). Agrees with web (top-three run D, ESPN *sum*) | Multi-source |
| SEA | Light boxes, four-man pressure, rarely blitzes; when it does, sends DBs (Witherspoon); matches inside zone: "nobody deploys less people in the box down after down than what Seattle does" (Dec 7 21:21:31); "Through the season they've not been a big blitzing team" (21:14:54); "this is a defense that doesn't blitz a lot. But when they do, they like to bring defensive backs" (19:57:46, corrected from DAL); "number one in bringing secondary players when they do blitz" (20:28:44); "plays a lot of zone coverage, but they match within that zone" (19:35:42, corrected from DAL); fewest big plays allowed, "like they had done all season long" (21:59:27). Game-plan exceptions: "all out blitz" (Nov 29 17:38, RZ) and about half the snaps blitzed on Dec 7 **Dec 13:** "Only Kansas City and Minnesota have allowed fewer points per game than the Seattle Seahawks this year" (Dec 13 15:29:36, RZ) | Season claim, multi-game |
| SF | One blitz call: "49ers send the blitz" (Nov 29 16:03, RZ). Web: physical; hurt by injuries (RING) **Dec 13 game plan vs LAR:** blitzes Stafford's under-center snaps. "Every time Matthew Stafford lines up under center, they're blitzing them" (Dec 13 16:41:55, RZ); "They are getting a fifth and sixth rusher when he turns his back" (17:06:50) | Single game (game plan) + web |
| TB | No booth line (the Nov 26 18:49 takeaways line the matcher credited to TB is about PHI). Web: fewest rushing yards allowed per game, 79.1 (RING) **Web, in-season:** leads the NFL with 18 interceptions; Bowles has pulled back on the blitz but still disguises pressure (sim pressures). Earlier in the season the blitz rate was about 46%, 4th (PFF through Week 5). Run defense near the top (2nd in yards per rush allowed; Vea) [W29][W30][W31] | Web in-season, multi-source |
| TEN | with their nickel back in the lineup, "they've been playing really good defense, especially on third down for the Titans" (Dec 13 12:13:27, RZ). Earlier: No credited line | Multi-game claim |
| WSH | Web: changes "only seemed to pan out on defense" (RING); ESPN *sum* says "growing pains" **Web, in-season (Nov):** new DC Daronte Jones runs a "multiple", blitz-heavy defense: 3rd in blitz rate at 42.1%, with zero blitzes to close out the Giants (Nov 12). Takeaways and sacks are up; a top-11 run defense; still gives up explosive passes [W32][W33][W34] | Web in-season |

## What the transcripts added compared with web-only

- **Season-claim lines now cover 31 of 64 team-sides (offense or defense): 19 offense, 12 defense. This counts season stats (penalties, fourth-down rate) as well as scheme claims.** The old transcript tables had season claims for 3 teams in November and 13 in December. Every season claim here comes from booth speech; none comes from the RedZone host.
- **The transcripts show four web lines are out of date:** LV (Cousins was traded), PIT (Tomlin resigned), NE (Maye), BUF (the deep passing has dried up). The fresh pass also fixed two misattributions in the earlier transcript files (SEA vs DAL, NE vs MIN).
- **Sides with no booth evidence: 13 of 64.** As of the Dec 15 web fill, every one now has a dated in-season web line instead of a preseason or thin one (see the web sources section).
- **Previously Web only or Thin: 13 of 64.**
  - Defense (7): ARI, CIN, IND, MIA, NO, TB, WSH.
  - Offense (6): BAL, IND, JAX, LAR, PIT, TB.
- **Single-game national broadcasts are still where the scheme detail comes from.** All of SEA's, MIN's, DAL's, NE's, GB's and HOU's scheme lines come from SNF, MNF or TNF. RedZone booth lines mostly add season stats: penalties, fourth-down rates, two-minute scoring, no-huddle counts.

## Web sources for the in-season fill (searched 2026-12-15)

The search used the same rule as the earlier web lines: a source has to be dated, nothing is filled in from memory, and conflicts are flagged. This time I kept only in-season pieces (Oct–Dec 2026), and preseason previews only as background. Most are team-beat or aggregator pieces, so they are weaker than league-wide trackers.

- W1 TSN, Brissett and the Ravens: https://www.tsn.ca/nfl/article/brissett-brings-hope-but-realistic-expectations-for-spiraling-ravens-n1-50401403/
- W2 ClutchPoints, Orlovsky on the Ravens offense: https://clutchpoints.com/nfl/baltimore-ravens/ravens-news-dan-orlovsky-cant-identify-just-1-problem-with-offense
- W3 ESPN, Colts release Jones: https://www.espn.com/nfl/story/_/id/50542293/colts-release-qb-daniel-jones-blowout-loss-texans
- W4 Washington Post, Colts 27-0 at PHI (Dec 13): https://washingtonpost.com/sports/nfl/2026/12/13/colts-eagles-score/24e44696-f739-11f1-bec4-04625276562d_story.html
- W5 BVM Sports, Udinski/Campanile before Week 12: https://bvmsports.com/2026/11/26/press-pass-campanile-udinski-on-adjustments-evaluations-ahead-of-w12-vs-titans/
- W6 ESPN, Lawrence under Coen: https://www.espn.com/nfl/story/_/id/50771422/jacksonville-jaguars-trevor-lawrence-hype-liam-coen
- W7 muffed.ai Rams tracker (through about Week 8): https://muffed.ai/teams/LAR
- W8 Yahoo, McVay rewriting the playbook (Nov 25): https://sports.yahoo.com/nfl/articles/sean-mcvay-rewriting-rams-playbook-130000564.html
- W9 Yahoo, McVay admission (Dec 14): https://sports.yahoo.com/nfl/articles/sean-mcvay-troubling-admission-makes-024726693.html
- W10 SportsNet Pittsburgh, Rudolph wristband: https://sportsnetpittsburgh.com/pittsburgh-steelers/news/steelers-mason-rudolph-wristband-texans/b113cc706dfcf28398f2e5d2
- W11 Steelers Depot, two-minute offense after Rodgers: https://steelersdepot.com/2026/11/rudolph-explains-how-steelers-two-minute-offense-will-operate-post-rodgers/
- W12 Post-Gazette, Rudolph's long ball: https://www.post-gazette.com/sports/steelers/mason-rudolph-steelers-offense-PNYVEC5NAVH6RFQ5OQRKQOARJM/
- W13 Behind the Steel Curtain, 27-9 loss at JAX: https://behindthesteelcurtain.com/pittsburgh-steelers-analysis/179513/5-takeaways-from-the-steelers-27-9-loss-to-the-jacksonville-jaguars-road-record-playoffs-mason-rudolph-mike-mccarthy-offensive-defensive-line
- W14 JoeBucsFan, run game (Nov): https://www.joebucsfan.com/2026/11/bucs-opponents-share-feedback-on-run-game-success/
- W15 Yahoo, Robinson leans on Irving: https://sports.yahoo.com/nfl/articles/bucs-oc-zac-robinson-plans-123000319.html
- W16 Washington Post, Rallis fired (Nov 23): https://www.washingtonpost.com/sports/nfl/2026/11/23/arizona-cardinals-nick-rallis-fired/2f55f27c-e786-11f1-8db0-6f1e3c389e7c_story.html
- W17 Yahoo, ARI defense vs WSH: https://sports.yahoo.com/nfl/articles/cardinals-defense-shows-life-brutal-004915612.html
- W18 inkl, Rallis blitz/coverage (older data): https://inkl.com/news/cardinals-dc-nick-rallis-likes-to-blitz-and-bank-on-budda-baker
- W19 Fox19, "left-handed defense" (Oct 27): https://www.fox19.com/2026/10/27/bengals-left-handed-defense/
- W20 Fox19, Bengals in Cleveland (Dec 6): https://www.fox19.com/2026/12/06/bengals-meet-trap-door-cleveland/
- W21 Roundtable, Colts league-worst pressure rate (Oct 14): https://roundtable.io/sports/nfl/colts/news/the-culprit-for-colts-league-worst-pressure-rate
- W22 MatchQuarters, Anarumo scheme: https://www.matchquarters.com/p/lou-anarumo-colts-defense-blitz-scheme-2025
- W23 Yahoo, Hafley after DET loss: https://sports.yahoo.com/articles/pleased-disturbed-hafley-loss-detroit-214618363.html
- W24 Athlon, Dolphins run defense: https://athlonsports.com/nfl/miami-dolphins/dolphins-run-defense-turns-heads-despite-losing-three-key-pieces
- W25 FanSided Phinphanatic, halftime fade: https://phinphanatic.com/an-overperforming-miami-dolphins-defense-is-being-failed-by-their-coaches-at-halftime-01m6hfmpy99t
- W26 Yahoo, Staley's defense has done its job: https://sports.yahoo.com/nfl/articles/believe-not-brandon-staleys-saints-205927147.html
- W27 Who Dat Dish, defense wasted by offense: https://whodatdish.com/saints-defense-has-another-great-performance-wasted-by-inept-offense-01m8mhcmgrbs
- W28 Who Dat Dish, 52 allowed vs CAR: https://whodatdish.com/saints-defense-wasted-the-offense-s-best-game-of-the-season-01m9rmazssa9
- W29 Yahoo, Bucs lead NFL with 18 INTs: https://sports.yahoo.com/nfl/articles/todd-bowles-bucs-defense-leads-141500432.html
- W30 FanRecap, Bowles risk / blitz rate: https://fanrecap.com/tampa-bay-buccaneers/todd-bowles-is-testing-how-much-risk-this-bucs-defense-can-handle--ePtHo
- W31 Yahoo, Bucs run defense: https://sports.yahoo.com/articles/bucs-run-defense-among-nfls-135325481.html
- W32 Yahoo, Jones slams the door on the Giants: https://sports.yahoo.com/articles/commanders-dc-daronte-jones-slams-053539860.html
- W33 Washington Post, Commanders stayed aggressive (Nov 13): https://www.washingtonpost.com/sports/2026/11/13/commanders-got-burned-stayed-aggressive-it-may-have-saved-their-season/
- W34 Hogs Haven, fun to watch the defense: https://www.hogshaven.com/washington-commanders-news/457323/for-the-first-time-in-years-its-fun-to-watch-the-commanders-play-defense

**Not verified:** several pieces disagree on records and dates (BAL, JAX, the ARI final record). The Rams play-action rate is from a tracker covering about Week 8. The Bucs blitz rates differ by source (40–48%).

## Gaps and next steps

- **Dec 13 RedZone:** added. It strengthened or filled 17 cells; the biggest changes are KC defense (most defensive penalties), TEN defense, SF offense (much less play action) and SF's game plan of blitzing Stafford under center.
- **Sides Web only or Thin:** the rows above. The fastest way to fill them is a national broadcast featuring that team; one SNF, MNF or TNF game gave more scheme detail than a whole RedZone afternoon.
- **Unresolved attributions:** the Nov 29 "cover zero look" (IND or NYG) and the Dec 6 TB "jumbo tight end" line.
