from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = ["symbol", "datetime", "open", "high", "low", "close", "volume"]


def load_bar_data(file_path: Path | str) -> pd.DataFrame:
    df = pd.read_csv(file_path)
    rename_map = {"tradeTime": "datetime"}
    df = df.rename(columns=rename_map)

    missing_columns = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    normalized = df[REQUIRED_COLUMNS].copy()
    normalized["datetime"] = pd.to_datetime(normalized["datetime"])
    normalized = normalized.sort_values(["symbol", "datetime"]).reset_index(drop=True)
    return normalized
