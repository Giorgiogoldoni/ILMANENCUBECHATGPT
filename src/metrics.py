"""Transparent ETF analytics with isolated one-day price-spike detection."""
from __future__ import annotations
import numpy as np
import pandas as pd


def remove_isolated_price_spikes(prices: pd.DataFrame, jump_threshold: float = 0.50,
                                 reversal_tolerance: float = 0.20):
    """Mask a one-day spike when the next observation returns near the prior level.

    Raw values are never overwritten in source files. A point is masked only when
    both adjacent log moves exceed jump_threshold and the next close is within
    reversal_tolerance of the preceding close.
    """
    clean = prices.copy().sort_index().apply(pd.to_numeric, errors="coerce")
    clean = clean.loc[~clean.index.duplicated(keep="last")]
    counts = {}
    dates = {}
    jump_log = np.log1p(jump_threshold)
    tolerance_log = np.log1p(reversal_tolerance)
    for col in clean.columns:
        s = clean[col].copy()
        bad = []
        valid_positions = np.flatnonzero(s.notna().to_numpy())
        vals = s.to_numpy(dtype=float)
        for k in range(1, len(valid_positions)-1):
            p, c, n = valid_positions[k-1:k+2]
            if min(vals[p], vals[c], vals[n]) <= 0:
                continue
            up = abs(np.log(vals[c] / vals[p]))
            down = abs(np.log(vals[n] / vals[c]))
            net = abs(np.log(vals[n] / vals[p]))
            if up >= jump_log and down >= jump_log and net <= tolerance_log:
                bad.append(c)
        if bad:
            clean.iloc[bad, clean.columns.get_loc(col)] = np.nan
        counts[col] = len(bad)
        dates[col] = ";".join(str(clean.index[i].date()) for i in bad)
    return clean, pd.DataFrame({"isolated_spike_count": counts,
                                "isolated_spike_dates": dates})


def calculate_metrics(prices: pd.DataFrame, periods_per_year: int = 252) -> pd.DataFrame:
    if prices.empty:
        raise ValueError("Price matrix is empty")
    prices = prices.sort_index().apply(pd.to_numeric, errors="coerce")
    prices = prices.loc[~prices.index.duplicated(keep="last")]
    if (prices.dropna(how="all") <= 0).any().any():
        raise ValueError("Prices must be positive")
    rows = []
    for instrument in prices.columns:
        series = prices[instrument].dropna()
        returns = series.pct_change(fill_method=None).dropna()
        if len(series) < 2 or returns.empty:
            continue
        years = len(returns) / periods_per_year
        annual_return = (series.iloc[-1] / series.iloc[0]) ** (1 / years) - 1 if years > 0 else float("nan")
        annual_vol = returns.std(ddof=1) * (periods_per_year ** 0.5) if len(returns) > 1 else float("nan")
        drawdown = series / series.cummax() - 1
        momentum = float("nan")
        if len(series) > 252:
            momentum = series.iloc[-22] / series.iloc[-253] - 1
        rows.append({
            "instrument": instrument, "observations": len(series),
            "last_price": float(series.iloc[-1]), "annualized_return": float(annual_return),
            "annualized_volatility": float(annual_vol), "max_drawdown": float(drawdown.min()),
            "momentum_12_1": float(momentum),
            "last_date": str(series.index[-1].date()) if hasattr(series.index[-1], "date") else str(series.index[-1]),
        })
    return pd.DataFrame(rows).set_index("instrument") if rows else pd.DataFrame()


def correlation_matrix(prices: pd.DataFrame, min_periods: int = 60) -> pd.DataFrame:
    returns = prices.sort_index().pct_change(fill_method=None)
    return returns.corr(min_periods=min_periods)
