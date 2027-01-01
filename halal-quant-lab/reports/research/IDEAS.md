# Strategy ideas backlog

`[ ]` open · `[~]` unfinished (finish first) · `[x]` tested (see LOG.md). Ideas already tested before the nightly
research started are listed in CLAUDE.md ("What the tests proved") and are not repeated here.

## Crypto
- [x] Dual momentum for Bitcoin: hold BTC only while its 90-day return is above 0, else cash. (tested 2027-01-01: FAIL)
- [ ] Altcoin season: hold the top 5 coins by 30-day return vs BTC only while ETH/BTC is above its 50-day average; otherwise hold BTC or cash.
- [ ] Bollinger squeeze breakout: band width at a 120-day low, then a close above the upper band, exit below the 20-day average.
- [ ] Turn-of-the-month: hold BTC from the last 2 days of the month to the 3rd day of the next.
- [ ] Day-of-week: is any weekday reliably better for entering the current crypto rule's signals?
- [ ] Bitcoin halving cycle: hold BTC only in the 18 months after a halving (2016, 2020, 2024).
- [ ] Time-series momentum basket: each week hold every coin whose 28-day return is positive, equal weight, max 10% each.
- [ ] Correlation regime: take crypto signals only while BTC's 60-day correlation with SPY is below 0.3.
- [ ] Stablecoin dominance: hold BTC while total stablecoin supply grows faster than BTC's market value (30 days).

## US halal stocks
- [ ] 52-week-high breakout with volume: close at a new 52-week high on 1.5x average volume, exit on the 200-day rule.
- [ ] (SEC) Post-earnings drift: buy stocks whose price jumped more than 2 ATR on the day after an earnings release (SEC 8-K item 2.02), hold 40 trading days.
- [ ] Sector rotation: each month hold the halal stocks of the 3 strongest sectors (6-month momentum), 200-day filter.
- [ ] (SEC) Quality + momentum: each month the top 20 by 12-1 month momentum among stocks with positive net income and revenue growth (SEC data, by filing date).
- [ ] Low volatility: each month the 30 halal stocks with the lowest 1-year volatility, equal weight.
- [ ] Turn-of-the-month on SPUS / HLAL (halal ETFs): hold from the last trading day to the 3rd of the next month.
- [ ] Pullback in an uptrend: above the 200-day average, close below the 10-day low, sell on a close above the 5-day high (IBS-style).
- [ ] Dual momentum for SPUS: hold SPUS while its 12-month return beats 0, else cash.
- [ ] Gap-and-go: a gap up of more than 1 ATR that closes in the top quarter of the day's range, hold 10 days.
- [ ] (SEC) Insider cluster: 3 or more insider buys within 30 days (SEC Form 4), hold 60 days. (Single insider buys failed before.)
- [ ] (SEC) Big stake filings: a new 13D (over 5% owner with intent) on a halal stock, hold 60 days.
- [ ] (needs host) Congress trades: copy disclosed STOCK purchases (no options) of halal stocks by members of the House, from the disclosure date, hold 90 days (needs disclosures-clerk.house.gov allowed).

## Egyptian stocks (EGX)
- [ ] Monthly momentum rotation: each month hold the 5 halal EGX stocks with the best 6-month return, only while the EGX halal index is above its 200-day average.
- [ ] Volume breakout: a close above the 50-day high on 2x average volume, exit 3 ATR trail.
- [ ] Seasonality: are some months of the year reliably better for the EGX halal index (train 2016-2020, test 2021-today)?
- [ ] Money-flow filter (forward test): the swing stack's signals with Chaikin money flow above 0.05 (it raised the average trade and Sharpe in both periods before but failed on win rate) - re-test on the latest data.
- [ ] Devaluation hedge: how did the swing stack do in US dollars, and does holding the strongest exporters during EGP weakness help?
- [ ] Relative strength vs the EGX halal index: buy the swing stack only for stocks beating the index over 3 months.
- [ ] Low volatility EGX: each month the 5 halal EGX stocks with the lowest 6-month volatility.
