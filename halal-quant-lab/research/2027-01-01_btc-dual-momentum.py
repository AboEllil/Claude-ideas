"""Dual momentum for Bitcoin - nightly research 2027-01-01

    python research/2027-01-01_btc-dual-momentum.py

PRE-REGISTERED (written before the first run - do not edit after seeing results):
  Market   : Crypto (Bitcoin only, spot, long-only)
  Rule     : at each daily close, hold 100% BTC if close > close 90 days earlier, else 100% cash (earning 0%).
             Decided at the close, traded at the next close, 0.10% cost per side.
  Settings : none - 90 days, as written in IDEAS.md. 60 and 120 days are printed for information only (is the result
             fragile?) and cannot change the verdict.
  Baseline : two yardsticks on the same asset: (A) buy & hold BTC, (B) the dashboard's crypto rule applied to BTC alone
             (AlgoAlpha arrow + bright squeeze + weekly SuperTrend green, exit red arrow). The rule must beat BOTH, so
             the stronger one always counts. The dashboard rule on the full coin list (max 10% each) is printed for
             information only: that list is today's survivors, which flatters it.
  Pass rule: in BOTH 2016-2020 and 2021-today, Sharpe above each of A and B, and worst drop no more than 5 points
             deeper than each of A and B.
  Also shown: trades, win rate, average trade, year by year, and a 60-day block bootstrap of the Sharpe gap vs A.
  Today's unfinished UTC bar is dropped.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lab import tv                                                    # noqa: E402
from lab.metrics import stats, yearly                                 # noqa: E402
from lab.research_data import COST, MIN_VALUE, portfolio_returns, prices   # noqa: E402
from run_crypto_lab import rule_position, weekly_st                   # noqa: E402
from run_signal_lab import supertrend_set                             # noqa: E402

MARKET, BTC, YEAR = "Crypto", "BTC-USD", 365
PERIODS = {"2016-2020": ("2016-01-01", "2020-12-31"), "2021-today": ("2021-01-01", "2100-01-01")}


def dashboard_rule(df):
    o, h, l, c = (df[k].to_numpy(float) for k in ("Open", "High", "Low", "Close"))
    st, _ = supertrend_set(h, l, c, 10, 3.0)
    m = np.nan_to_num(tv.squeeze(o, h, l, c)[1])
    bright = (m > 0) & np.r_[False, m[1:] > m[:-1]]
    return pd.Series(rule_position(st, bright, weekly_st(df))[0], index=df.index)


def trades(pos, close):
    """[(entry date, net return)] - entered and left at the close after each decision; an open trade ends today."""
    held = pos.shift(1).fillna(0).to_numpy() > 0
    c, idx, out, start = close.to_numpy(), close.index, [], None
    for i in range(len(c)):
        if held[i] and start is None:
            start = i
        elif start is not None and not held[i]:
            out.append((idx[start], c[i] / c[start] * (1 - COST[MARKET]) ** 2 - 1))
            start = None
    if start is not None and start < len(c) - 1:
        out.append((idx[start], c[-1] / c[start] * (1 - COST[MARKET]) ** 2 - 1))
    return pd.Series(dict(out), dtype=float)


def boot(a, b, n=5000, block=60):
    """Share of 60-day block bootstrap samples in which a's Sharpe is above b's."""
    rng, x = np.random.default_rng(0), np.c_[a, b]
    k = int(np.ceil(len(x) / block))
    wins = 0
    for _ in range(n):
        ix = (rng.integers(0, len(x) - block, k)[:, None] + np.arange(block)).ravel()
        s = x[ix].mean(0) / x[ix].std(0)
        wins += s[0] > s[1]
    return wins / n


def main():
    today = pd.Timestamp.now(tz="UTC").tz_localize(None).normalize()
    px = {t: d[d.index < today] for t, d in prices(MARKET).items()}
    closes = pd.DataFrame({t: d.Close for t, d in px.items()}).sort_index()
    btc = closes[BTC].dropna()
    one = btc.to_frame()

    pos = {f"Momentum {n}d": (btc > btc.shift(n)).astype(float) for n in (90, 60, 120)}
    pos["A: buy & hold BTC"] = pd.Series(1.0, index=btc.index)
    pos["B: dashboard rule, BTC only"] = dashboard_rule(px[BTC])
    ret = {k: portfolio_returns(p.to_frame(BTC), one, MARKET) for k, p in pos.items()}
    held = {k: p.shift(1).fillna(0) for k, p in pos.items()}

    liquid = pd.DataFrame({t: (d.Close * d.Volume).rolling(20).median() for t, d in px.items()}) >= MIN_VALUE[MARKET]
    P = pd.DataFrame({t: dashboard_rule(d) for t, d in px.items() if len(d) >= 400}).reindex(closes.index).fillna(0)
    P = P * liquid.reindex(index=P.index, columns=P.columns).fillna(False)
    n = P.sum(axis=1).replace(0, np.nan)
    W = P.div(n, axis=0).clip(upper=0.10).fillna(0)
    ret["info: dashboard rule, all coins"] = portfolio_returns(W, closes[W.columns], MARKET)
    held["info: dashboard rule, all coins"] = W.shift(1).fillna(0).sum(axis=1)

    res = {}
    print(f"BTC {btc.index[0]:%Y-%m-%d} to {btc.index[-1]:%Y-%m-%d}, {len(btc)} days\n")
    print("| Strategy | Period | CAGR | Sharpe | Worst drop | Time invested | Trades | Win rate | Avg trade |\n" + "|---" * 9 + "|")
    for k, r in ret.items():
        tr = trades(pos[k], btc) if k in pos else None
        for per, (a, b) in PERIODS.items():
            s = res[k, per] = stats(r.loc[a:b], year=YEAR)
            t = tr.loc[a:b] if tr is not None else None
            tt = f"{len(t)} | {(t > 0).mean():.0%} | {t.mean():+.1%}" if t is not None and len(t) and k[0] != "A" else "- | - | -"
            print(f"| {k} | {per} | {s['cagr']:.1%} | {s['sharpe']:.2f} | {s['max_dd']:.0%} | {held[k].loc[a:b].mean():.0%} | {tt} |")
    S = "Momentum 90d"
    ok = True
    print()
    for base in ("A: buy & hold BTC", "B: dashboard rule, BTC only"):
        for per in PERIODS:
            x, y = res[S, per], res[base, per]
            good = x["sharpe"] > y["sharpe"] and x["max_dd"] >= y["max_dd"] - 0.05
            ok &= good
            print(f"vs {base}, {per}: Sharpe {x['sharpe']:.3f} vs {y['sharpe']:.3f}, drop {x['max_dd']:.1%} vs {y['max_dd']:.1%} -> {'ok' if good else 'NOT ok'}")
    print("VERDICT:", "PASS" if ok else "FAIL", "\n")
    for per, (a, b) in PERIODS.items():
        print(f"Bootstrap {per}: Sharpe above buy & hold in {boot(ret[S].loc[a:b].to_numpy(), ret['A: buy & hold BTC'].loc[a:b].to_numpy()):.0%} of samples")
    y = pd.DataFrame({k: yearly(ret[k].loc["2016":]) for k in (S, "A: buy & hold BTC", "B: dashboard rule, BTC only")})
    print("\n" + y.to_string(float_format=lambda v: f"{v:+.0%}"))
    print(f"\nLatest close {btc.iloc[-1]:,.0f}, 90-day return {btc.iloc[-1] / btc.iloc[-91] - 1:+.1%}")


if __name__ == "__main__":
    main()
