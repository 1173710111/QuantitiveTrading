import pandas as pd


ODS_TABLE = "ods_a_share_daily_raw"
DWD_TABLE = "dwd_a_share_daily"


def ensure_database(client, database: str) -> None:
    client.command(f"CREATE DATABASE IF NOT EXISTS {database}")


def insert_dataframe(client, table_name: str, df: pd.DataFrame) -> None:
    client.insert_df(table=table_name, df=df)


def load_to_clickhouse(client, database: str, df: pd.DataFrame) -> None:
    ensure_database(client, database)
    insert_dataframe(client, f"{database}.{ODS_TABLE}", df)
    insert_dataframe(client, f"{database}.{DWD_TABLE}", df)
