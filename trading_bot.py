"""A small, deterministic moving-average trading strategy simulator."""

from __future__ import annotations

import argparse
import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Trade:
    entry_day: int
    exit_day: int
    entry_price: float
    exit_price: float
    profit_loss: float


@dataclass(frozen=True)
class BacktestResult:
    final_value: float
    trades: list[Trade]
    equity_curve: list[float]


def generate_prices(days: int, seed: int) -> list[float]:
    """Create repeatable sample prices; no live market data is used."""
    generator = random.Random(seed)
    prices = [100.0]

    for day in range(1, days):
        trend = 0.0007 if (day // 40) % 2 == 0 else -0.0003
        daily_return = trend + generator.gauss(0, 0.012)
        prices.append(max(1.0, prices[-1] * (1 + daily_return)))

    return prices


def moving_average(values: list[float], end_index: int, window: int) -> float:
    start_index = end_index - window + 1
    return sum(values[start_index : end_index + 1]) / window


def run_backtest(
    prices: list[float],
    fast_window: int,
    slow_window: int,
    initial_cash: float,
    fee_rate: float,
) -> BacktestResult:
    cash = initial_cash
    units = 0.0
    entry_cost = 0.0
    entry_price = 0.0
    entry_day = 0
    trades: list[Trade] = []
    equity_curve = [initial_cash]

    for day in range(1, len(prices)):
        # Use yesterday's completed signal and execute at today's price.
        if day >= slow_window + 1:
            signal_day = day - 1
            previous_day = signal_day - 1
            fast_now = moving_average(prices, signal_day, fast_window)
            slow_now = moving_average(prices, signal_day, slow_window)
            fast_before = moving_average(prices, previous_day, fast_window)
            slow_before = moving_average(prices, previous_day, slow_window)

            crossed_up = fast_before <= slow_before and fast_now > slow_now
            crossed_down = fast_before >= slow_before and fast_now < slow_now

            if crossed_up and units == 0:
                entry_cost = cash
                entry_price = prices[day]
                entry_day = day
                units = cash / (entry_price * (1 + fee_rate))
                cash = 0.0
            elif crossed_down and units > 0:
                exit_price = prices[day]
                cash = units * exit_price * (1 - fee_rate)
                trades.append(
                    Trade(
                        entry_day=entry_day,
                        exit_day=day,
                        entry_price=entry_price,
                        exit_price=exit_price,
                        profit_loss=cash - entry_cost,
                    )
                )
                units = 0.0

        equity_curve.append(cash + units * prices[day])

    if units > 0:
        exit_price = prices[-1]
        cash = units * exit_price * (1 - fee_rate)
        trades.append(
            Trade(
                entry_day=entry_day,
                exit_day=len(prices) - 1,
                entry_price=entry_price,
                exit_price=exit_price,
                profit_loss=cash - entry_cost,
            )
        )
        equity_curve[-1] = cash

    return BacktestResult(cash, trades, equity_curve)


def maximum_drawdown(equity_curve: list[float]) -> float:
    peak = equity_curve[0]
    largest_drawdown = 0.0

    for value in equity_curve:
        peak = max(peak, value)
        if peak > 0:
            largest_drawdown = max(largest_drawdown, (peak - value) / peak)

    return largest_drawdown


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Backtest a moving-average crossover on generated sample prices."
    )
    parser.add_argument("--days", type=int, default=180, help="number of sample days")
    parser.add_argument("--fast", type=int, default=8, help="fast moving-average window")
    parser.add_argument("--slow", type=int, default=24, help="slow moving-average window")
    parser.add_argument("--cash", type=float, default=10_000.0, help="starting cash")
    parser.add_argument("--fee", type=float, default=0.001, help="fee per trade (0.001 = 0.1%%)")
    parser.add_argument("--seed", type=int, default=7, help="sample-data random seed")
    args = parser.parse_args()

    if args.days <= args.slow + 1:
        parser.error("--days must be greater than --slow + 1")
    if args.fast <= 0 or args.slow <= 0 or args.fast >= args.slow:
        parser.error("moving-average windows must satisfy 0 < --fast < --slow")
    if args.cash <= 0:
        parser.error("--cash must be greater than zero")
    if not 0 <= args.fee < 1:
        parser.error("--fee must be at least zero and less than one")

    return args


def main() -> None:
    args = parse_args()
    prices = generate_prices(args.days, args.seed)
    result = run_backtest(prices, args.fast, args.slow, args.cash, args.fee)
    benchmark = (
        args.cash
        / (prices[0] * (1 + args.fee))
        * prices[-1]
        * (1 - args.fee)
    )
    closed_wins = sum(trade.profit_loss > 0 for trade in result.trades)
    win_rate = closed_wins / len(result.trades) if result.trades else 0.0

    print("Moving-average trading bot | simulated data only")
    print(f"Sample days:       {args.days}")
    print(f"Strategy:          SMA {args.fast} / SMA {args.slow}")
    print(f"Starting cash:     ${args.cash:,.2f}")
    print(f"Final value:       ${result.final_value:,.2f}")
    print(f"Strategy return:   {(result.final_value / args.cash - 1):.2%}")
    print(f"Buy-and-hold:      ${benchmark:,.2f}")
    print(f"Closed trades:     {len(result.trades)}")
    print(f"Win rate:          {win_rate:.1%}")
    print(f"Maximum drawdown:  {maximum_drawdown(result.equity_curve):.2%}")

    if result.trades:
        print("\nTrade history:")
        for trade in result.trades:
            print(
                f"  day {trade.entry_day:>3} -> {trade.exit_day:>3} | "
                f"${trade.entry_price:>7.2f} -> ${trade.exit_price:>7.2f} | "
                f"P/L ${trade.profit_loss:>8.2f}"
            )

    print("\nFor learning only; this does not place trades or provide financial advice.")


if __name__ == "__main__":
    main()