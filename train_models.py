"""Train one linear regression model per stock and save it in models/.

This repeats the Week 3 steps for all three stocks, using the CSV files saved in
Week 2. Run it with: python train_models.py
"""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error

from features import FEATURES, TICKERS, add_features

FOLDER = Path(__file__).parent


def score(actual, predicted):
    return {
        "mae": float(mean_absolute_error(actual, predicted)),
        "rmse": float(np.sqrt(mean_squared_error(actual, predicted))),
    }


def train(ticker):
    prices = pd.read_csv(
        FOLDER / "data" / f"{ticker.lower()}_features.csv",
        index_col="Date",
        parse_dates=True,
    )
    df = add_features(prices[["Open", "High", "Low", "Close", "Volume"]])

    # Each row is matched with the next trading day's price
    df["next_close"] = df["Close"].shift(-1)
    df["next_date"] = df.index.to_series().shift(-1)
    df = df.dropna(subset=FEATURES + ["next_close"])

    # Split by date, so the model never learns from the future
    split = int(len(df) * 0.8)
    train_df, test_df = df.iloc[:split], df.iloc[split:]

    model = LinearRegression().fit(train_df[FEATURES], train_df["next_close"])

    # The naive baseline says tomorrow's close will be the same as today's
    test = pd.DataFrame({
        "date": test_df["next_date"],
        "actual": test_df["next_close"],
        "model": model.predict(test_df[FEATURES]),
        "naive": test_df["Close"],
    }).set_index("date")

    return {
        "model": model,
        "test": test,
        "model_score": score(test["actual"], test["model"]),
        "naive_score": score(test["actual"], test["naive"]),
        "train_start": train_df.index[0],
        "train_end": train_df.index[-1],
        "train_days": len(train_df),
    }


def main():
    (FOLDER / "models").mkdir(exist_ok=True)

    for ticker in TICKERS:
        result = train(ticker)
        joblib.dump(result, FOLDER / "models" / f"{ticker.lower()}_model.joblib")

        model, naive = result["model_score"], result["naive_score"]
        print(
            f"{ticker}  model MAE {model['mae']:.4f} RMSE {model['rmse']:.4f}"
            f"  |  naive MAE {naive['mae']:.4f} RMSE {naive['rmse']:.4f}"
        )


if __name__ == "__main__":
    main()
