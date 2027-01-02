"""Code shared by train_models.py and app.py.

Both files have to build the features in exactly the same way. If they didn't,
the model would be given numbers that mean something different from the ones it
was trained on.
"""

import pandas as pd

TICKERS = {"TSLA": "Tesla", "MSFT": "Microsoft", "AAPL": "Apple"}
START_DATE = "2025-01-02"

# The four Week 2 features used by the Week 3 model
FEATURES = ["ma_20", "ma_50", "return_1d", "lag_1"]


def add_features(df):
    """Add the Week 2 features to a table of daily prices."""
    df = df.copy()

    df["return_1d"] = df["Close"].pct_change() * 100
    df["ma_20"] = df["Close"].rolling(window=20).mean()
    df["ma_50"] = df["Close"].rolling(window=50).mean()
    df["lag_1"] = df["Close"].shift(1)

    # 14-day Relative Strength Index (RSI)
    price_change = df["Close"].diff()
    average_gain = price_change.clip(lower=0).rolling(window=14).mean()
    average_loss = -price_change.clip(upper=0).rolling(window=14).mean()
    df["rsi_14"] = 100 - (100 / (1 + average_gain / average_loss))

    # A signal only appears on the day the two averages cross
    previous_ma_20 = df["ma_20"].shift(1)
    previous_ma_50 = df["ma_50"].shift(1)
    bullish = (previous_ma_20 <= previous_ma_50) & (df["ma_20"] > df["ma_50"])
    bearish = (previous_ma_20 >= previous_ma_50) & (df["ma_20"] < df["ma_50"])

    df["signal"] = 0
    df.loc[bullish, "signal"] = 1
    df.loc[bearish, "signal"] = -1

    return df


def backtest(df, start_amount=1000):
    """Compare following the crossover signals with buying and holding.

    Both start on the first day that has a 50-day average. The signal strategy
    waits in cash, buys after a bullish signal and sells after a bearish one.
    A signal is only known once the market has closed, so each trade happens at
    the next day's close. That is why the position is shifted by two rows: one
    day to place the trade and one more before it earns its first return.
    """
    days = df.dropna(subset=["ma_50"])
    daily_change = days["Close"].pct_change().fillna(0)

    position = days["signal"].replace(0, float("nan")).ffill().eq(1)
    invested = position.shift(2, fill_value=False)

    return pd.DataFrame({
        "signal": start_amount * (1 + daily_change.where(invested, 0)).cumprod(),
        "hold": start_amount * (1 + daily_change).cumprod(),
    })
