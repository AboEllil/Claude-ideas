"""<Idea name> - nightly research <YYYY-MM-DD> (copy this file to research/<date>_<short-name>.py)

    python research/<date>_<short-name>.py

PRE-REGISTERED (written before the first run - do not edit after seeing results):
  Market   : US | EGX | Crypto
  Rule     : <exact entry / exit / weighting, decided at the close, traded at the next close>
  Settings : <at most 3 combinations, chosen on 2016-2020 only - or "none">
  Baseline : <current dashboard rule for this market, or buy & hold of the same universe - and why>
  Pass rule: in BOTH 2016-2020 and 2021-today, Sharpe above the baseline's and worst drop no more than 5 points
             deeper (protocol default) - or a stricter rule stated here.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lab.metrics import stats                                         # noqa: E402
from lab.research_data import COST, MIN_VALUE, benchmark, portfolio_returns, prices   # noqa: E402

MARKET = "Crypto"
PERIODS = {"2016-2020": ("2016-01-01", "2020-12-31"), "2021-today": ("2021-01-01", "2100-01-01")}
YEAR = 365 if MARKET == "Crypto" else 252


def summary(r, weights, closes):
    """Stats for one strategy in each period (r: daily returns, weights: dates x tickers)."""
    out = {}
    held = weights.reindex(closes.index).fillna(0)
    for per, (a, b) in PERIODS.items():
        s = stats(r.loc[a:b], year=YEAR)
        out[per] = {"CAGR": s["cagr"], "Sharpe": s["sharpe"], "Max DD": s["max_dd"],
                    "Invested": float((held.loc[a:b].sum(axis=1) > 0).mean())}
    return out


def main():
    px = prices(MARKET)
    closes = pd.DataFrame({t: d.Close for t, d in px.items()}).sort_index()
    value = pd.DataFrame({t: (d.Close * d.Volume).rolling(20).median() for t, d in px.items()}).reindex(closes.index)
    liquid = value >= MIN_VALUE[MARKET]

    # --- the strategy: target weights decided at each close (rows sum to <= 1) ---
    signal = (closes > closes.rolling(200).mean()) & liquid               # placeholder rule: replace
    n = signal.sum(axis=1).replace(0, np.nan)
    weights = signal.div(n, axis=0).clip(upper=0.10).fillna(0)

    # --- the baseline ---
    base_sig = closes.notna() & liquid                                    # e.g. buy & hold of the liquid universe
    base_w = base_sig.div(base_sig.sum(axis=1).replace(0, np.nan), axis=0).clip(upper=0.10).fillna(0)

    rows = []
    for name, w in (("Strategy", weights), ("Baseline", base_w)):
        r = portfolio_returns(w, closes, MARKET)
        for per, s in summary(r, w, closes).items():
            rows.append({"Strategy": name, "Period": per, **s})
    res = pd.DataFrame(rows)
    print(res.to_string(index=False, float_format=lambda x: f"{x:.3f}"))
    ok = all(res[(res.Strategy == "Strategy") & (res.Period == p)].Sharpe.iloc[0] >
             res[(res.Strategy == "Baseline") & (res.Period == p)].Sharpe.iloc[0] and
             res[(res.Strategy == "Strategy") & (res.Period == p)]["Max DD"].iloc[0] >=
             res[(res.Strategy == "Baseline") & (res.Period == p)]["Max DD"].iloc[0] - 0.05 for p in PERIODS)
    print("VERDICT:", "PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()
