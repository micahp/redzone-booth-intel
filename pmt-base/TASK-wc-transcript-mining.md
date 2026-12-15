# TASK (Codex): mine the World Cup broadcast transcripts for desk/game-context → PLAYS

## Goal
Data-mine the World Cup broadcast audio transcripts we've captured and find the **plays** in them:
moments where the booth ("the desk") + game context revealed information that made a market outcome
a **value discount** — a Buffett-style buy, not a momentum chase. Grade each candidate against the
actual Kalshi price tape and the real outcome. Then generalize: what booth/context patterns
systematically LEAD price, and how should the LP "From the Booth" / "The Read" features surface them.

Report everything in **R-multiples** (1R = fixed risk; a play bought at 7¢ that resolves 100¢ ≈ +13R).

## The thesis to test (what we've been discussing — extrapolate from this)
- The edge is **INFORMATION → MISPRICING**. The booth/desk often states, in plain language, a fact
  the market hasn't fully priced (a roster/lineup change, an injury, a tactical shift, fatigue, a
  keeper error incoming, "something clicked in him"). Cross-reference that against the live Kalshi
  price at the same timestamp: was the outcome still cheap?
- **BUY-ONLY VALUE DISCOUNTS, not momentum.** A real play = a QUALITY outcome trading at a discount
  because of a reversible overreaction, where the booth's info gives conviction to fade the crowd.
  NOT: chasing a flow surge, buying the favorite, or trading tape "momentum" as an outcome prediction
  (we have prior receipts that tape-momentum value calls LOSE — clock/base-rate beat them). Skip
  value traps (cheap-but-correct, e.g. down the deciding set/2 goals late).
- The discount is a **WINDOW**: it exists briefly, then the market corrects. The deliverable is
  finding where that window was open and whether the booth's words opened it or the game did.
- **Also find things on your own.** Don't limit to the above framing — surface any repeatable
  signal→price relationship the data shows (e.g. which SIGNAL CLASS leads price and by how long;
  draw/base-rate vs tape; caster theses as swing-fuel vs holds; pre-game lineup reads = best class).

## Inputs (all under `/root/prediction-market-trading/data/broadcast/`)
Transcripts (`*_transcript.jsonl`, each row `{ts, text}`) and extracted signals
(`*_signals.jsonl`, each row `{type, subject, quote, direction, strength, ts, tag}`):
- `20260707_WC_COLSUI` — Colombia vs Switzerland (first price-verified receipt: SUI-bullish tape vs
  flat 38.5¢ dog → SUI advanced on pens)
- `20260711_WC_NORvENG` — Norway vs England QF
- `20260712_WC_ARGvSUI` — Argentina vs Switzerland
- `20260715_WC_ARGENG` — Argentina vs England (has `20260715_WC_ARGENG_context.md`; final 2-1)

Joined corpora already built (study + extend, don't reinvent): `corpus.jsonl`,
`divergence_corpus.jsonl`. The joiner/harness is `broadcast_corpus.py` in the repo root — reuse it.

Price tapes (Kalshi orderflow, under `data/orderflow/`), join by timestamp:
- `KXWCGAME_*.jsonl` — WC game-winner markets (per-row: `ts, ticker, best_yes_bid/ask, last_price,
  volume, yes_levels, no_levels, signed_vol, result`). Tickers are team-coded
  (e.g. `KXWCGAME-...ARGENG-ARG`), `result` = yes/no at settle.
- `KXWCADVANCE_*.jsonl` — advance-to-next-round markets.

## Method
1. For each game, align the signal stream to the matching WC Kalshi market(s) by timestamp (the
   `broadcast_corpus.py` harness already does signal↔price joins — extend it to WC if needed).
2. Identify **candidate plays**: a booth signal that named real info while the priced outcome was
   still at a discount. For each: entry price (at/after the signal), the eventual price the window
   corrected to, the settle result, and R if you'd bought the discount and held to resolution (our
   prior finding: hold-to-resolution beats +1R take-profit on the asymmetric payoff; but live soccer
   is a SWING regime — exit into the payoff and re-enter the next overreaction may beat hold; test
   both and say which won).
3. **Grade honestly.** A signal that "foreshadowed" but the player/outcome hit by coincidence is NOT
   a credit (prior lesson: Enzo scored but it was coincidence → not credited; Gordon foreshadowed +
   hit → credited). State your causation standard.
4. Separate the **signal CLASSES** and rank them by lead-time and hit-rate on price:
   pre-game lineup/roster reads, injury/fitness, tactical shifts, momentum/emotion, caster theses.

## Deliverables (write to `/root/prediction-market-trading/docs/WC-TRANSCRIPT-MINING-2026-07-16.md`)
1. A ranked table of the candidate plays across all 4 games, each with R (bought-the-discount,
   held-to-resolution AND swing-exit variants), the booth quote + ts, and the price at that ts.
2. Which signal classes lead price, by how long, hit-rate — the "which booth talk is tradeable"
   verdict. Confirm or refute prior findings (tape leads price only ~36% @5min; pre-game reads best).
3. Concrete recommendations for the LP **"From the Booth" / "The Read"** features: what to extract
   and surface so a user sees "the desk just said X, and the market still has Y at Z¢" — the
   discount-window alert.

   **PLAYER-LEVEL Intel is IN SCOPE — player props DO exist (correction).** Kalshi lists WC player
   props: `KXWCPLAYERGOALS` (player goals), `KXWCAST` (assists), `KXWCSOA` (score or assist),
   `KXWCBRACE`, `KXWCHATTRICK`, `KXWCSHOT`/`KXWCSOG` (shots / on goal), `KXWCSAVE`, `KXWCFIRSTGOAL`,
   plus named-player markets. Bovada also lists them (LP's `/root/legendarypicks/backend/bovada_scraper.py`
   scrapes WC goalscorer + 4-league props). CAVEAT: we did NOT capture a prop PRICE TAPE during these
   games, and Kalshi's public API won't backfill historical orderbook — so for the WC games you have:
   (a) the game-winner tape we DID capture (`KXWCGAME`/`KXWCADVANCE`), and (b) for props, only what the
   Kalshi API still returns — `GET /markets?series_ticker=KXWCSOA&status=settled` for the settlement
   RESULT, and `GET /markets/trades?ticker=<mkt>` for any trade prints. So grade PLAYER-Intel booth
   signals ("he's the danger man", "he's frying") against **prop SETTLEMENT** (did that player's
   anytime-goal / score-or-assist prop settle YES) even where a full price tape is missing — that still
   tests the "about to hit" edge. Flag explicitly which plays needed a live prop tape we didn't have,
   so we know what starting a prop-tape capture would unlock.
4. Anything you found on your own that we didn't ask for.

## Constraints
- READ-ONLY on the captured data + orderflow. Do NOT modify transcripts, signals, or tapes.
- New code goes in a new script or extends `broadcast_corpus.py` additively; do not break its
  existing CLI. New output files only under `data/broadcast/` or `docs/`.
- Don't touch the legendarypicks repo or any esports/CoD work this session — this is the trading repo.
- If a WC market ticker won't map to a game, say so and skip; never fabricate a join.
- When done, leave a one-paragraph summary of findings in the doc's top and ping back.
