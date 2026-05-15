from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from pqtrading.analytics.metrics import summarize_performance
from pqtrading.backtest.engine import run_backtest
from pqtrading.config.settings import BacktestConfig
from pqtrading.data.eastmoney import load_from_eastmoney_with_cache
from pqtrading.data.loader import load_bar_data
from pqtrading.risk.rules import apply_risk_rules
from pqtrading.strategies.moving_average_cross import MovingAverageCrossStrategy


def main() -> None:
    config = BacktestConfig()
    try:
        market_data = load_from_eastmoney_with_cache(
            cache_dir=config.cache_dir,
            symbol=config.symbol,
            start_date=config.start_date,
            end_date=config.end_date,
            adjust=config.adjust,
            period=config.period,
        )
        print(f"data_source: eastmoney via akshare ({config.symbol})")
    except Exception as exc:
        print(f"eastmoney_load_failed: {exc}")
        print(f"fallback_csv: {config.data_path}")
        market_data = load_bar_data(config.data_path)

    strategy = MovingAverageCrossStrategy(
        fast_window=10,
        slow_window=30,
        target_position=1.0,
    )
    signals = strategy.generate_signals(market_data)
    constrained_signals = apply_risk_rules(signals, config.max_position, config.max_drawdown)

    result = run_backtest(
        market_data=market_data,
        signals=constrained_signals,
        initial_capital=config.initial_capital,
        fee_rate=config.fee_rate,
        slippage_rate=config.slippage_rate,
    )
    summary = summarize_performance(result["equity_curve"])

    print("=== Backtest Summary ===")
    for key, value in summary.items():
        print(f"{key}: {value}")

    print(f"trades: {int(result['trades'].sum())}")
    print(f"final_equity: {result['equity_curve']['equity'].iloc[-1]:.2f}")


if __name__ == "__main__":
    main()
