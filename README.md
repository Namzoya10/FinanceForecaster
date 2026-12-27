# FinanceForecaster

This is my week 1 project for the SkillMe data science internship. I downloaded two years of daily stock prices for Apple (AAPL), Microsoft (MSFT) and Tesla (TSLA) and compared how their prices moved.

The full analysis is in [stock_analysis.ipynb](stock_analysis.ipynb).

## What's in the notebook

- Closing prices for all three stocks, plus a chart that starts each one at 100 so they can be compared
- Daily returns and histograms
- 20-day and 50-day moving averages
- A volatility comparison
- A high/low/close chart for Tesla

## What I found

| Stock | Price change over 2 years | Daily volatility | 20-day vs 50-day average |
|---|---|---|---|
| AAPL | +34.5% | 1.84% | 0.6% below |
| MSFT | +8.2% | 1.91% | 7.8% below |
| TSLA | -13.3% | 3.56% | 0.7% above |

Tesla moved the most from day to day but still ended lower than it started. Apple had the lowest volatility and the biggest gain. Microsoft was up overall, but its recent trend was down.

The numbers are for 26 December 2024 to 24 December 2026. The notebook always downloads the latest two years, so they will change if you run it later.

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
