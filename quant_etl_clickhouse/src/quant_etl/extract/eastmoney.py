import pandas as pd
from tenacity import retry, stop_after_attempt, wait_fixed


@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
def extract_a_share_daily(symbol: str, start_date: str, end_date: str, adjust: str, period: str) -> pd.DataFrame:
    import akshare as ak

    df = ak.stock_zh_a_hist(
        symbol=symbol,
        period=period,
        start_date=start_date,
        end_date=end_date,
        adjust=adjust,
    )
    if df.empty:
        raise ValueError(f"No rows returned for symbol={symbol}")
    return df
