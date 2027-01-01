# Dual momentum for Bitcoin (hold only while the 90-day return is above 0) - 2027-01-01

**Verdict: FAIL.** Market: crypto (Bitcoin, spot only). Script: `research/2027-01-01_btc-dual-momentum.py`
(rule and pass conditions committed before the first run).

Rule: at each daily close, hold BTC if it is above its close 90 days earlier, otherwise cash at 0%. Traded at the
next close, 0.10% per side. Data: Yahoo BTC-USD to 30 Dec 2026. No settings were tuned.

| Strategy | Period | CAGR | Sharpe | Worst drop | Time invested | Trades | Win rate | Avg trade |
|---|---|---|---|---|---|---|---|---|
| **Momentum 90 days** | 2016-2020 | 116.5% | 1.52 | -68% | 67% | 32 | 41% | +36.3% |
| **Momentum 90 days** | 2021-today | 13.0% | 0.50 | -56% | 54% | 37 | 30% | +2.1% |
| A: buy & hold BTC | 2016-2020 | 131.9% | 1.50 | -83% | 100% | - | - | - |
| A: buy & hold BTC | 2021-today | 9.5% | 0.44 | -77% | 100% | - | - | - |
| B: dashboard rule, BTC only | 2016-2020 | 34.8% | 1.20 | -29% | 14% | 4 | 75% | +68.3% |
| B: dashboard rule, BTC only | 2021-today | 1.5% | 0.19 | -50% | 19% | 12 | 25% | +2.1% |
| *info: 60 days* | 2016-2020 / 2021-today | 131.6% / 24.4% | 1.68 / 0.74 | -63% / -60% | 65% / 53% | 39 / 50 | 33% / 38% | +51.4% / +2.4% |
| *info: 120 days* | 2016-2020 / 2021-today | 136.4% / 13.3% | 1.67 / 0.51 | -71% / -59% | 70% / 53% | 28 / 30 | 57% / 40% | +50.6% / +3.0% |
| *info: dashboard rule, all coins* | 2016-2020 / 2021-today | 17.5% / 25.1% | 1.60 / 0.89 | -10% / -54% | 4% / 19% | - | - | - |

## Why it failed
- The rule had to beat both yardsticks in both periods. Against the dashboard rule on BTC its Sharpe was higher, but
  its worst drop was much deeper in 2016-2020 (-68% vs -29%) and more than 5 points deeper since 2021 (-56% vs -50%).
- Against buy & hold alone it met the conditions (Sharpe 1.52 vs 1.50 and 0.50 vs 0.44, smaller drops), so with the
  protocol's default rule and only that yardstick it would have been a PASS. The Sharpe gap is noise, though: in a
  60-day block bootstrap it was higher in only 52% (2016-2020) and 48% (2021-today) of samples - a coin flip.

## What it means for Mo
- The filter does one real thing: it softened the crashes (2018: -52% vs -74%; 2022: -30% vs -64%).
- It is not protection you can lean on: it still lost more than half at the worst point in both periods.
- 7 of 10 trades lost money since 2021, and it missed most of 2020 (+59% vs +303%) and 2023 (+35% vs +155%).
- The dashboard's small drop on BTC comes mostly from being in cash over 80% of the time; its return on BTC alone
  since 2021 was close to zero, on only 12 trades.
- Nothing changes on the dashboard. The 60-day line looks better, but picking it now would be hindsight.

Notes: the "all coins" row uses today's surviving coins (flattering) and tonight's liquidity filter, so it differs
from the figures in CLAUDE.md. Not financial advice.
