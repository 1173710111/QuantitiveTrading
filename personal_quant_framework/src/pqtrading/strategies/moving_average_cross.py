import pandas as pd

from pqtrading.strategies.base import BaseStrategy


class MovingAverageCrossStrategy(BaseStrategy):
    def __init__(self, fast_window: int = 10, slow_window: int = 30, target_position: float = 1.0) -> None:
        if fast_window >= slow_window:
            raise ValueError("fast_window must be smaller than slow_window")
        self.fast_window = fast_window
        self.slow_window = slow_window
        self.target_position = target_position

    def generate_signals(self, market_data: pd.DataFrame) -> pd.DataFrame:
        df = market_data.copy()
        df["fast_ma"] = df.groupby("symbol")["close"].transform(
            lambda series: series.rolling(self.fast_window, min_periods=self.fast_window).mean()
        )
        df["slow_ma"] = df.groupby("symbol")["close"].transform(
            lambda series: series.rolling(self.slow_window, min_periods=self.slow_window).mean()
        )

        signal = (df["fast_ma"] > df["slow_ma"]).astype(float) * self.target_position
        df["target_position"] = signal.fillna(0.0)
        return df[["datetime", "symbol", "close", "target_position"]].copy()
