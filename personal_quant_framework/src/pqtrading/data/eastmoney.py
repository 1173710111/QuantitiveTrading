from pathlib import Path

import pandas as pd


def load_a_share_daily_from_eastmoney(
    symbol: str,
    start_date: str,
    end_date: str,
    adjust: str = "qfq",
    period: str = "daily",
) -> pd.DataFrame:
    try:
        import akshare as ak
    except ImportError as exc:
        raise ImportError(
            "Missing dependency 'akshare'. Run: pip install -r personal_quant_framework/requirements.txt"
        ) from exc

    raw = ak.stock_zh_a_hist(
        symbol=symbol,
        period=period,
        start_date=start_date,
        end_date=end_date,
        adjust=adjust,
    )
    if raw.empty:
        raise ValueError(f"No data returned for symbol={symbol}, {start_date} to {end_date}")

    normalized = raw.rename(
        columns={
            "日期": "datetime",
            "股票代码": "symbol",
            "开盘": "open",
            "收盘": "close",
            "最高": "high",
            "最低": "low",
            "成交量": "volume",
            "成交额": "amount",
        }
    ).copy()

    normalized["datetime"] = pd.to_datetime(normalized["datetime"])
    normalized = normalized.sort_values(["symbol", "datetime"]).reset_index(drop=True)
    return normalized[["symbol", "datetime", "open", "high", "low", "close", "volume", "amount"]]


def build_cache_file_path(
    cache_dir: Path,
    symbol: str,
    start_date: str,
    end_date: str,
    adjust: str,
    period: str,
) -> Path:
    file_name = f"eastmoney_{symbol}_{period}_{adjust}_{start_date}_{end_date}.csv"
    return cache_dir / file_name


def load_from_eastmoney_with_cache(
    cache_dir: Path,
    symbol: str,
    start_date: str,
    end_date: str,
    adjust: str = "qfq",
    period: str = "daily",
    force_refresh: bool = False,
) -> pd.DataFrame:
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_path = build_cache_file_path(cache_dir, symbol, start_date, end_date, adjust, period)

    if cache_path.exists() and not force_refresh:
        cached = pd.read_csv(cache_path)
        cached["datetime"] = pd.to_datetime(cached["datetime"])
        return cached

    fresh = load_a_share_daily_from_eastmoney(
        symbol=symbol,
        start_date=start_date,
        end_date=end_date,
        adjust=adjust,
        period=period,
    )
    fresh.to_csv(cache_path, index=False)
    return fresh
