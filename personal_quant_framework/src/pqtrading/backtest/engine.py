import pandas as pd


def run_backtest(
    market_data: pd.DataFrame,
    signals: pd.DataFrame,
    initial_capital: float,
    fee_rate: float,
    slippage_rate: float,
) -> dict[str, pd.DataFrame | pd.Series]:
    df = market_data[["datetime", "symbol", "close"]].merge(
        signals[["datetime", "symbol", "target_position"]],
        on=["datetime", "symbol"],
        how="left",
    )
    df["target_position"] = df["target_position"].fillna(0.0)

    df["return"] = df.groupby("symbol")["close"].pct_change().fillna(0.0)
    df["position"] = df.groupby("symbol")["target_position"].shift(1).fillna(0.0)
    df["trade"] = (df["target_position"] - df["position"]).abs()
    trading_cost = df["trade"] * (fee_rate + slippage_rate)

    df["strategy_return"] = df["position"] * df["return"] - trading_cost
    portfolio_curve = (
        df.groupby("datetime", as_index=False)
        .agg(strategy_return=("strategy_return", "mean"))
        .sort_values("datetime")
    )
    portfolio_curve["equity"] = initial_capital * (1 + portfolio_curve["strategy_return"]).cumprod()

    return {
        "detail": df,
        "equity_curve": portfolio_curve[["datetime", "equity", "strategy_return"]].copy(),
        "trades": df["trade"],
    }
