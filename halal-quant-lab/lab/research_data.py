"""Price data for the nightly strategy research (reports/research/PROTOCOL.md).

    from lab.research_data import prices, benchmark
    us = prices("US")          # {ticker: OHLCV DataFrame} - US stocks that pass the full Shariah check
    egx = prices("EGX")        # halal-business-screened EGX stocks (.CA); only 17 pass the strict check
    cr = prices("Crypto")      # the halal-filtered crypto list (bad first prints removed)
    spy = benchmark("US")      # SPY / equal-weight EGX index / BTC-USD closes

Downloads daily bars from Yahoo since 2014 once and caches them in data/research_<market>.pkl (data/ is not
committed). Pass refresh=True to download again. Run one market at a time: Yahoo rate-limits parallel downloads.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

from .egx import halal_egx
from .universe import DATA

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ("Open", "High", "Low", "Close", "Volume")
COST = {"US": 0.0005, "EGX": 0.0025, "Crypto": 0.001}           # per side, as in every lab test
MIN_VALUE = {"US": 5e6, "EGX": 1e6, "Crypto": 5e6}               # 20-day median traded value to count as liquid


def tickers(market):
    if market == "US":
        s = pd.read_csv(ROOT / "reports" / "universe" / "shariah_check.csv")
        return sorted(s[(s.status == "pass") & ~s.ticker.str.endswith(".CA")].ticker)
    if market == "EGX":
        return [t + ".CA" for t in halal_egx()]
    if market == "Crypto":
        return [c["symbol"] for c in json.loads((ROOT / "reports" / "universe" / "crypto_list.json").read_text())]
    raise ValueError(market)


def _clean(df, market):
    df = df.dropna(subset=["Open", "High", "Low", "Close"])
    if market == "EGX":
        df = df[~(df.Close.pct_change().abs() > 0.5)]
    if market == "Crypto":                                        # a 10x day is a data error (e.g. TAO's first quote)
        for _ in range(3):
            j = (df.Close / df.Close.shift(1)).apply(lambda x: x > 10 or x < 0.1)
            if not j.any():
                break
            first = int(np.argmax(j.to_numpy()))
            df = df.iloc[first:] if first < 30 else df[~j]
    return df


def _download(symbols, start="2014-01-01"):
    out = {}
    for i in range(0, len(symbols), 200):                         # batches keep Yahoo happy
        raw = yf.download(symbols[i:i + 200], start=start, auto_adjust=True, progress=False, threads=True,
                          group_by="column")
        for t in symbols[i:i + 200]:
            if t in raw["Close"] and raw["Close"][t].notna().sum() > 0:
                out[t] = pd.DataFrame({f: raw[f][t] for f in FIELDS})
    return out


def prices(market, refresh=False):
    DATA.mkdir(exist_ok=True)
    cache = DATA / f"research_{market}.pkl"
    want = tickers(market)
    if cache.exists() and not refresh:
        px = pd.read_pickle(cache)
        if set(want) <= set(px) | set(px.get("_missing", [])):
            return {t: _clean(px[t], market) for t in want if t in px}
    px = _download(want)
    px["_missing"] = [t for t in want if t not in px]
    pd.to_pickle(px, cache)
    return {t: _clean(px[t], market) for t in want if t in px}


def benchmark(market, refresh=False):
    """Daily closes of the market's yardstick: SPY, an equal-weight index of the halal EGX stocks, BTC-USD."""
    if market == "EGX":
        cl = pd.DataFrame({t: d.Close for t, d in prices("EGX").items()}).sort_index()
        return (1 + cl.pct_change(fill_method=None).clip(-0.5, 0.5).mean(axis=1).fillna(0)).cumprod()
    sym = {"US": "SPY", "Crypto": "BTC-USD"}[market]
    cache = DATA / f"research_bench_{sym}.pkl"
    if cache.exists() and not refresh:
        return pd.read_pickle(cache)
    s = yf.download(sym, start="2014-01-01", auto_adjust=True, progress=False)["Close"]
    s = (s.iloc[:, 0] if isinstance(s, pd.DataFrame) else s).dropna()
    pd.to_pickle(s, cache)
    return s


def portfolio_returns(weights, closes, market):
    """Daily returns of target weights decided at each close (dates x tickers, rows summing to <= 1), traded at
    the NEXT close, with costs. The standard way every nightly test turns a rule into returns."""
    W = weights.reindex(closes.index).fillna(0).shift(1).fillna(0)     # decided at t, held from the close of t+1
    R = closes.pct_change(fill_method=None).fillna(0)
    return (W.shift(1) * R).sum(axis=1) - COST[market] * W.diff().abs().sum(axis=1).fillna(0)
