"""Transparent ETF analytics from a local adjusted-close price matrix."""
from __future__ import annotations

import pandas as pd


def calculate_metrics(prices: pd.DataFrame, periods_per_year: int = 252) -> pd.DataFrame:
    """Return annualized return/volatility, max drawdown and 12-1 momentum.

    Input: rows are dates, columns are ETF identifiers (prefer ISIN), values are
    adjusted close prices. Missing observations are retained; each ETF is
    calculated independently. Momentum compares the latest close with the
    close 21 trading sessions before the latest close, versus 252 sessions
    before it (12-1 convention).
    """
    if prices.empty:
        raise ValueError("Price matrix is empty")
    prices = prices.sort_index().apply(pd.to_numeric, errors="coerce")
    prices = prices.loc[~prices.index.duplicated(keep="last")]
    if (prices.dropna(how="all") <= 0).any().any():
        raise ValueError("Prices must be positive")

    rows = []
    for instrument in prices.columns:
        series = prices[instrument].dropna()
        returns = series.pct_change().dropna()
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
            "instrument": instrument,
            "observations": len(series),
            "last_price": float(series.iloc[-1]),
            "annualized_return": float(annual_return),
            "annualized_volatility": float(annual_vol),
            "max_drawdown": float(drawdown.min()),
            "momentum_12_1": float(momentum),
            "last_date": str(series.index[-1].date()) if hasattr(series.index[-1], "date") else str(series.index[-1]),
        })
    return pd.DataFrame(rows).set_index("instrument") if rows else pd.DataFrame()


def correlation_matrix(prices: pd.DataFrame, min_periods: int = 60) -> pd.DataFrame:
    """Pairwise daily-return correlations; pairs need at least min_periods."""
    returns = prices.sort_index().pct_change(fill_method=None)
    return returns.corr(min_periods=min_periods)
