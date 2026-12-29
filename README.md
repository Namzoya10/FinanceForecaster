# FinanceForecaster

This is my project for the SkillMe data science internship. It currently covers weeks 1 and 2.

In week 1, I downloaded two years of daily stock prices for Apple (AAPL), Microsoft (MSFT) and Tesla (TSLA) and compared how their prices moved. In week 2, I checked the data for gaps and created new features, including a moving average crossover signal.

The full analysis is in [stock_analysis.ipynb](stock_analysis.ipynb).

## What's in the notebook

**Week 1**

- Closing prices for all three stocks, plus a chart that starts each one at 100 so they can be compared
- Daily returns and histograms
- 20-day and 50-day moving averages
- A volatility comparison
- A high/low/close chart for Tesla

**Week 2**

- Checks for missing values, duplicate dates and missing trading days
- An `add_features()` function that adds the features listed below
- Bullish and bearish signal counts for each stock
- A chart of Tesla's crossover signals
- A chart of Tesla's Relative Strength Index (RSI)

## What I found in week 1

| Stock | Price change over 2 years | Daily volatility | 20-day vs 50-day average |
|---|---|---|---|
| AAPL | +34.5% | 1.84% | 0.6% below |
| MSFT | +8.2% | 1.91% | 7.8% below |
| TSLA | -13.3% | 3.56% | 0.7% above |

Tesla moved the most from day to day but still ended lower than it started. Apple had the lowest volatility and the biggest gain. Microsoft was up overall, but its recent trend was down.

The numbers are for 26 December 2024 to 24 December 2026. The notebook always downloads the latest two years, so they will change if you run it later.

## Week 2: data cleaning and features

There were no missing values or duplicate dates. The 20 weekdays without prices were all days when the US stock market was closed, so I left those gaps instead of forward-filling them.

| Feature | What it shows |
|---|---|
| `return_1d` | Percentage change from the previous trading day |
| `ma_20` | Average closing price over the last 20 trading days |
| `ma_50` | Average closing price over the last 50 trading days |
| `lag_1` | Previous trading day's closing price |
| `rsi_14` | Score from 0 to 100 comparing average gains with average losses over 14 trading days |
| `signal` | `1` when `ma_20` crosses above `ma_50`, `-1` when it crosses below, otherwise `0` |

These are the signals I found over the same dates:

| Stock | Bullish signals | Bearish signals |
|---|---|---|
| AAPL | 6 | 7 |
| MSFT | 4 | 4 |
| TSLA | 6 | 5 |

The data with the new features is saved in the `data` folder, with one CSV file for each stock.

## How to run it

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install the libraries: `pip install -r requirements.txt`
4. Open `stock_analysis.ipynb` in VS Code or Jupyter and run all the cells.

You need an internet connection. If the download comes back empty, wait a minute and run it again.

**Built with:** Python, yfinance, Pandas, NumPy, Matplotlib and Jupyter Notebook

## Not financial advice

This is a learning project based on past prices. It is not a recommendation to buy or sell anything.

## Internship

This project was built during the remote [data science internship](https://www.skill-me-intern.in/internships/data-science?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe data science internship](https://img.shields.io/static/v1?label=SkillMe&message=data%20science%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=4369)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=4369
