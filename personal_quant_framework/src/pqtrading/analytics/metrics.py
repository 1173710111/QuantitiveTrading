import math

import pandas as pd


def summarize_performance(equity_curve: pd.DataFrame) -> dict[str, float]:
    returns = equity_curve["strategy_return"].fillna(0.0)
    equity = equity_curve["equity"]

    total_return = equity.iloc[-1] / equity.iloc[0] - 1 if len(equity) > 1 else 0.0
    periods_per_year = 252 * 48
    annual_return = (1 + total_return) ** (periods_per_year / max(len(returns), 1)) - 1 if len(returns) > 0 else 0.0
    annual_volatility = returns.std(ddof=0) * math.sqrt(periods_per_year)
    sharpe = annual_return / annual_volatility if annual_volatility > 0 else 0.0

    running_peak = equity.cummax()
    drawdown = equity / running_peak - 1
    max_drawdown = drawdown.min() if len(drawdown) > 0 else 0.0

    return {
        "total_return": round(total_return, 6),
        "annual_return": round(annual_return, 6),
        "annual_volatility": round(annual_volatility, 6),
        "sharpe": round(sharpe, 6),
        "max_drawdown": round(float(max_drawdown), 6),
    }
