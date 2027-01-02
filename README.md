# FinanceForecaster

This is my project for the SkillMe data science internship. It covers all four weeks.

In week 1, I downloaded two years of daily stock prices for Apple (AAPL), Microsoft (MSFT) and Tesla (TSLA) and compared how their prices moved. In week 2, I checked the data for gaps and created new features, including a moving average crossover signal. In week 3, I used some of those features to try to predict Tesla's next closing price, and then checked whether the model was any better than a very simple guess. It wasn't, and I explain why below. In week 4, I turned everything into a dashboard where you can pick a stock and see its trends, its signals and the model's forecast.

![The dashboard showing Tesla](<GRAPHS/Week 4 - Dashboard.png>)

**Not financial advice. For educational purposes only.**

## Run the dashboard

You need Python 3.12 or newer and an internet connection. I built and tested it with Python 3.15 on Windows.

**1. Get the code**

```
git clone https://github.com/Namzoya10/FinanceForecaster.git
cd FinanceForecaster
```

**2. Create and activate a virtual environment**

On Windows (Command Prompt):

```
python -m venv .venv
.venv\Scripts\activate
```

On Mac or Linux:

```
python3 -m venv .venv
source .venv/bin/activate
```

**3. Install the libraries.** This can take several minutes.

```
pip install -r requirements.txt
```

**4. Start the dashboard**

```
python -m streamlit run app.py
```

It should open in your browser. If it doesn't, go to http://localhost:8501. Press `Ctrl+C` in the terminal to stop it.

The trained models are already in the `models` folder. If one won't load, run `python train_models.py` to build them again.

If you see "File does not exist: app.py", your terminal is in the wrong folder. Go to the `FinanceForecaster` folder and try again.

## Where everything is

| File or folder | What it's for |
|---|---|
| `app.py` | The dashboard |
| `style.css` and `.streamlit/` | The dashboard's colours, fonts and layout |
| `features.py` | The week 2 features and the backtest, shared by the other files |
| `train_models.py` | Trains a model for each stock and saves it |
| `models/` | The saved models and their test results |
| `data/` | The week 2 CSV files |
| `stock_analysis.ipynb` | The analysis from weeks 1 to 3 |
| `Finance_Forecaster_Week4.ipynb` | The work behind the dashboard |

## What's in the notebooks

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

**Week 3**

- A `next_close` column holding the price I want to predict
- A train/test split by date, so the model never sees the future
- A linear regression model for Tesla
- A naive baseline to compare it with
- MAE and RMSE for both
- A chart of actual and predicted prices
- A random forest model as an extra experiment

**Week 4** (in its own notebook)

- The week 3 model repeated for Microsoft and Apple
- Model and baseline scores for all three stocks
- A backtest of the crossover signals

## What I found in week 1

| Stock | Price change over 2 years | Daily volatility | 20-day vs 50-day average |
|---|---|---|---|
| AAPL | +39.4% | 1.83% | 1.3% below |
| MSFT | +11.0% | 1.91% | 7.6% below |
| TSLA | +2.8% | 3.54% | 1.3% below |

Tesla moved the most from day to day but ended up only slightly higher than it started. Apple had the lowest volatility and the biggest gain. Microsoft was up overall, but its recent trend was down.

The numbers are for 2 January 2025 to 31 December 2026. My first version always downloaded the latest two years, so the results changed every time I ran it. I have now fixed the dates, which is why some numbers are a little different from the ones I first shared.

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
| AAPL | 6 | 6 |
| MSFT | 4 | 4 |
| TSLA | 6 | 6 |

The data with the new features is saved in the `data` folder, with one CSV file for each stock.

## Week 3: can I predict tomorrow's price?

I used Tesla for this one, since I had already looked at its signals and RSI in week 2. The question was simple: using what I know at the end of today, can I predict tomorrow's closing price?

**How I set it up**

I gave a linear regression model four of my week 2 features: `ma_20`, `ma_50`, `return_1d` and `lag_1`. The target, `next_close`, is the closing price moved back by one day, so each row is matched with the next trading day's price. The first 49 rows had no 50-day average yet and the last row had no "tomorrow", so I dropped them. That left 451 of the 501 days.

I split the data by date instead of randomly. With a random split, the model could learn from days that come after the ones it is being tested on, which would be cheating.

| | Dates | Trading days |
|---|---|---|
| Training (first 80%) | 17 March 2025 to 20 August 2026 | 360 |
| Testing (last 20%) | 21 August to 30 December 2026 | 91 |

**What I compared it with**

An error score doesn't mean much on its own, so I needed something to beat. I used a naive baseline that just says "tomorrow's price will be the same as today's". I also tried a random forest with 200 trees and the same four features, to see if a more complex model would do better.

**How it went**

| Model | MAE | RMSE |
|---|---|---|
| Naive baseline | **8.42** | **12.10** |
| Linear regression | 8.51 | 12.10 |
| Random forest | 10.44 | 14.31 |

Both scores are in dollars, and lower is better. MAE is how far off the predictions were on average. RMSE is similar, but it punishes big misses more.

So no, my model did not beat the simple guess. Linear regression was off by about $8.51 a day and the baseline by about $8.42. Their RMSE scores were almost identical (12.104 and 12.103). The random forest did worse than both, so making the model more complex didn't help.

![Tesla actual and predicted prices over the test period](<GRAPHS/Week 3 - Tesla actual vs predicted.png>)

At first glance the chart looks pretty good, because the two lines stay close together. Look closer and the predicted line is mostly the actual line, one day late. The model learned to stay near the latest price, which is almost what the baseline does. When Tesla jumps or drops suddenly, the model only catches up the day after.

**What I took from it**

A chart can make a model look better than it is, and the baseline is what kept me honest. Stock prices are hard to predict, and four features built from past prices weren't enough to do it here. This is only one stock and one test period, so I wouldn't read more into it than that.

## Week 4: the dashboard

Choose Tesla, Microsoft or Apple and the whole page updates, colours included. You can see:

- The closing price with its 20-day and 50-day averages, and a slider to zoom into a period
- How many crossover signals there have been, and the most recent one
- The model's prediction for the next close beside the naive baseline, with the test scores for both
- What $1,000 would be worth if you had followed the signals or just held the stock

**How the forecast works**

Each stock has its own linear regression model, trained the same way as the Tesla one in week 3. When you open the dashboard, it downloads the latest prices, works out the same four features and predicts the next close. Downloads are kept for an hour so the page doesn't fetch them again on every click.

If the market is open, I leave out today's price because it isn't a closing price yet. If Yahoo Finance can't be reached, the dashboard uses the prices saved in `data` and tells you so.

**How the models did**

These are the scores on the 91 test days, in dollars. Lower is better.

| Stock | Model MAE | Naive MAE | Model RMSE | Naive RMSE |
|---|---|---|---|---|
| TSLA | 8.51 | **8.42** | 12.10 | 12.10 |
| MSFT | **7.02** | 7.15 | **9.08** | 9.22 |
| AAPL | 3.55 | **3.48** | 4.59 | **4.52** |

The Microsoft model did beat the baseline, but only by about 13 cents a day. With the other two going the other way, I wouldn't call that a real edge.

**What happened to the $1,000**

| Stock | Followed the signals | Just held |
|---|---|---|
| TSLA | $1,099 | $1,639 |
| MSFT | $926 | $1,193 |
| AAPL | $1,317 | $1,587 |

This runs from 17 March 2025, the first day with a 50-day average, to 31 December 2026. Each trade happens at the close of the day after a signal, because you can't know about a signal until the market has closed. Holding won all three times.

The dashboard adds new prices as they come in, so its backtest will drift away from this table.

## Known limitations

- The model only sees past prices. It knows nothing about earnings, news or interest rates.
- It mostly repeats the last price, so it reacts to big moves a day late.
- It was trained on data up to 20 August 2026 and doesn't retrain itself. The older it gets, the less I'd trust it.
- It gives a single number, with no range to show how unsure it is.
- I only tested it on three large US companies over 91 days.
- The backtest leaves out fees, taxes and interest on cash.
- Yahoo Finance data can be delayed or corrected later.

## Running the notebooks

Follow the first three setup steps above, then open either notebook in VS Code or Jupyter and run all the cells.

The dates are fixed, so you should get the same results as me, give or take tiny differences if Yahoo Finance adjusts its old prices.

If the download comes back empty, wait a minute and run it again.

**Built with:** Python, yfinance, Pandas, NumPy, Matplotlib, scikit-learn, Plotly, Streamlit and Jupyter Notebook

## Not financial advice

This is a learning project based on past prices. The models are for learning only and should not be used to trade. Nothing here is a recommendation to buy or sell anything.

## Internship

This project was built during the remote [data science internship](https://www.skill-me-intern.in/internships/data-science?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Weeks 1 to 3 have been reviewed and approved by the SkillMe team.

[![SkillMe data science internship](https://img.shields.io/static/v1?label=SkillMe&message=data%20science%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=4369)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=4369
