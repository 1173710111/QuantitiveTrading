from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class BacktestConfig:
    symbol: str = "600519"
    start_date: str = "20230101"
    end_date: str = "20241231"
    adjust: str = "qfq"
    period: str = "daily"
    initial_capital: float = 1_000_000.0
    fee_rate: float = 0.0003
    slippage_rate: float = 0.0002
    max_position: float = 1.0
    max_drawdown: float = 0.10
    data_path: Path = Path(__file__).resolve().parents[4] / "data" / "barData.csv"
    cache_dir: Path = Path(__file__).resolve().parents[3] / "data_cache"
