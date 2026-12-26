# Moving-Average Trading Bot

A small command-line Python project that simulates a moving-average crossover strategy on generated price data. It is designed as a readable example of Python fundamentals, including functions, dataclasses, type annotations, command-line arguments, deterministic random data, and basic performance calculations.

## Features

- Generates repeatable sample prices from a configurable random seed.
- Buys when the fast simple moving average crosses above the slow average and sells when it crosses below.
- Uses the previous day's completed signal and executes at the following day's price.
- Applies transaction fees to both buys and sells.
- Reports strategy return, a buy-and-hold comparison, trade history, win rate, and maximum drawdown.
- Validates command-line settings and uses only the Python standard library.

## Requirements

- Python 3.9 or newer
- No third-party packages

## Run

From this directory, run:

```powershell
python trading_bot.py
```

Example with custom settings:

```powershell
python trading_bot.py --days 250 --fast 10 --slow 30 --cash 5000 --fee 0.001 --seed 42
```

Use `python trading_bot.py --help` to see all options.

| Option   | Default | Description                                                             |
| -------- | ------: | ----------------------------------------------------------------------- |
| `--days` |   `180` | Number of generated daily prices; must exceed the slow window plus one. |
| `--fast` |     `8` | Fast moving-average window.                                             |
| `--slow` |    `24` | Slow moving-average window; must be greater than the fast window.       |
| `--cash` | `10000` | Starting cash, in dollars.                                              |
| `--fee`  | `0.001` | Fee rate per buy or sell (for example, `0.001` is 0.1%).                |
| `--seed` |     `7` | Random seed for reproducible sample prices.                             |

## Strategy Notes

The simulator holds cash or a long position; it does not short-sell or use leverage. When a position remains open at the end of the data, it is closed and the sell fee is applied. Results depend on the generated sample series and are not a prediction of real markets.

## Disclaimer

This is an educational backtesting example. It uses synthetic data, does not connect to a broker or exchange, and cannot place trades. It is not financial advice.
