CREATE TABLE IF NOT EXISTS analytics.ods_a_share_daily_raw
(
    symbol String,
    trade_date Date,
    open Float64,
    high Float64,
    low Float64,
    close Float64,
    volume Float64,
    amount Float64,
    adjust String,
    period String,
    source String,
    etl_batch_id String,
    etl_time DateTime
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(trade_date)
ORDER BY (symbol, trade_date, adjust);

CREATE TABLE IF NOT EXISTS analytics.dwd_a_share_daily
(
    symbol String,
    trade_date Date,
    open Float64,
    high Float64,
    low Float64,
    close Float64,
    volume Float64,
    amount Float64,
    adjust String,
    period String,
    source String,
    etl_batch_id String,
    etl_time DateTime
)
ENGINE = ReplacingMergeTree(etl_time)
PARTITION BY toYYYYMM(trade_date)
ORDER BY (symbol, trade_date, adjust);

CREATE VIEW IF NOT EXISTS analytics.vw_a_share_daily AS
SELECT
    symbol,
    trade_date,
    open,
    high,
    low,
    close,
    volume,
    amount,
    adjust,
    period,
    source,
    etl_batch_id,
    etl_time
FROM analytics.dwd_a_share_daily FINAL;
