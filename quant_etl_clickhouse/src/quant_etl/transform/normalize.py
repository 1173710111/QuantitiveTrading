from datetime import datetime, timezone
import uuid

import pandas as pd


RENAME_MAP = {
    "日期": "trade_date",
    "股票代码": "symbol",
    "开盘": "open",
    "最高": "high",
    "最低": "low",
    "收盘": "close",
    "成交量": "volume",
    "成交额": "amount",
}

OUTPUT_COLUMNS = [
    "symbol",
    "trade_date",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "amount",
    "adjust",
    "period",
    "source",
    "etl_batch_id",
    "etl_time",
]


def normalize_a_share_daily(raw_df: pd.DataFrame, adjust: str, period: str, source_name: str) -> pd.DataFrame:
    df = raw_df.rename(columns=RENAME_MAP).copy()

    required_columns = ["trade_date", "symbol", "open", "high", "low", "close", "volume", "amount"]
    missing_columns = [column for column in required_columns if column not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing expected columns: {missing_columns}")

    df["trade_date"] = pd.to_datetime(df["trade_date"]).dt.date
    for column in ["open", "high", "low", "close", "volume", "amount"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df = df.dropna(subset=["trade_date", "symbol", "open", "high", "low", "close"])
    df = df.drop_duplicates(subset=["symbol", "trade_date"]).sort_values(["symbol", "trade_date"]).reset_index(drop=True)

    batch_id = str(uuid.uuid4())
    etl_time = datetime.now(timezone.utc).replace(tzinfo=None)
    df["adjust"] = adjust
    df["period"] = period
    df["source"] = source_name
    df["etl_batch_id"] = batch_id
    df["etl_time"] = etl_time
    return df[OUTPUT_COLUMNS].copy()
