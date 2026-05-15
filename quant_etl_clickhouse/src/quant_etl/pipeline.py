from quant_etl.clickhouse_client import create_client
from quant_etl.config import load_settings
from quant_etl.extract.eastmoney import extract_a_share_daily
from quant_etl.load.clickhouse_loader import load_to_clickhouse
from quant_etl.transform.normalize import normalize_a_share_daily


def run_pipeline() -> None:
    settings = load_settings()
    client = create_client(settings)

    print("=== ETL START ===")
    print(f"clickhouse: {settings.clickhouse_host}:{settings.clickhouse_port}/{settings.clickhouse_database}")
    print(f"symbols: {', '.join(settings.a_share_symbols)}")
    print(f"date_range: {settings.start_date} -> {settings.end_date}")

    total_rows = 0
    for symbol in settings.a_share_symbols:
        print(f"[extract] symbol={symbol}")
        raw_df = extract_a_share_daily(
            symbol=symbol,
            start_date=settings.start_date,
            end_date=settings.end_date,
            adjust=settings.adjust,
            period=settings.period,
        )

        print(f"[transform] symbol={symbol}, raw_rows={len(raw_df)}")
        normalized_df = normalize_a_share_daily(
            raw_df=raw_df,
            adjust=settings.adjust,
            period=settings.period,
            source_name=settings.source_name,
        )

        print(f"[load] symbol={symbol}, rows={len(normalized_df)}")
        load_to_clickhouse(
            client=client,
            database=settings.clickhouse_database,
            df=normalized_df,
        )
        total_rows += len(normalized_df)

    print(f"total_rows_loaded: {total_rows}")
    print("=== ETL DONE ===")
