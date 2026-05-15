import pandas as pd


def apply_risk_rules(signals: pd.DataFrame, max_position: float, max_drawdown: float) -> pd.DataFrame:
    constrained = signals.copy()
    constrained["target_position"] = constrained["target_position"].clip(lower=0.0, upper=max_position)

    running_peak = constrained.groupby("symbol")["close"].cummax()
    drawdown = 1 - constrained["close"] / running_peak
    constrained.loc[drawdown >= max_drawdown, "target_position"] = 0.0
    return constrained
