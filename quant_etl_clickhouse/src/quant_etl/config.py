from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


def _read_required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ValueError(f"Missing required env var: {name}")
    return value


@dataclass(frozen=True)
class Settings:
    clickhouse_host: str
    clickhouse_port: int
    clickhouse_database: str
    clickhouse_user: str
    clickhouse_password: str
    a_share_symbols: list[str]
    start_date: str
    end_date: str
    adjust: str
    period: str
    source_name: str


def load_settings() -> Settings:
    symbols_raw = _read_required_env("A_SHARE_SYMBOLS")
    symbols = [item.strip() for item in symbols_raw.split(",") if item.strip()]
    if not symbols:
        raise ValueError("A_SHARE_SYMBOLS is empty")

    return Settings(
        clickhouse_host=_read_required_env("CLICKHOUSE_HOST"),
        clickhouse_port=int(os.getenv("CLICKHOUSE_PORT", "8123")),
        clickhouse_database=os.getenv("CLICKHOUSE_DATABASE", "quant").strip(),
        clickhouse_user=os.getenv("CLICKHOUSE_USER", "default").strip(),
        clickhouse_password=os.getenv("CLICKHOUSE_PASSWORD", ""),
        a_share_symbols=symbols,
        start_date=_read_required_env("START_DATE"),
        end_date=_read_required_env("END_DATE"),
        adjust=os.getenv("ADJUST", "qfq").strip() or "qfq",
        period=os.getenv("PERIOD", "daily").strip() or "daily",
        source_name=os.getenv("SOURCE_NAME", "eastmoney_akshare").strip() or "eastmoney_akshare",
    )
