"""FinanceForecaster dashboard. Run it with: python -m streamlit run app.py"""

from pathlib import Path

import joblib
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf

from features import FEATURES, START_DATE, TICKERS, add_features, backtest

FOLDER = Path(__file__).parent
INK = "#17131F"
GREY = "#8E8A99"

# Every stock has its own colours, so the whole page changes with the ticker.
# "field" is also the chart colour for the 20-day average and the model.
COLOURS = {
    "TSLA": {"field": "#D6002F", "shade": "#8F0020", "glow": "#FFC4DC", "tint": "#FFF0F5", "second": "#2F6BFF"},
    "MSFT": {"field": "#1F2BE0", "shade": "#10178F", "glow": "#8DEBFF", "tint": "#EBF6FF", "second": "#E06A00"},
    "AAPL": {"field": "#007A4B", "shade": "#004A2D", "glow": "#D2F53C", "tint": "#F0FAE6", "second": "#8A45F0"},
}


# ---------- Data ----------

@st.cache_data(ttl=3600, show_spinner=False)
def download_prices(ticker):
    """Download daily prices. The result is kept for an hour."""
    prices = yf.Ticker(ticker).history(start=START_DATE, auto_adjust=True)
    if prices.empty:
        raise ValueError(f"Yahoo Finance returned no prices for {ticker}")

    # While the market is open, today's row is not a closing price yet
    now = pd.Timestamp.now(tz="America/New_York")
    if prices.index[-1].date() == now.date() and now.hour < 17:
        prices = prices.iloc[:-1]

    prices.index = prices.index.tz_localize(None)
    return prices[["Open", "High", "Low", "Close", "Volume"]].dropna()


@st.cache_data
def saved_prices(ticker):
    """The Week 2 CSV file, used when the download doesn't work."""
    path = FOLDER / "data" / f"{ticker.lower()}_features.csv"
    prices = pd.read_csv(path, index_col="Date", parse_dates=True)
    return prices[["Open", "High", "Low", "Close", "Volume"]]


def get_prices(ticker):
    try:
        return download_prices(ticker), True
    except Exception:
        return saved_prices(ticker), False


@st.cache_resource
def load_model(ticker):
    return joblib.load(FOLDER / "models" / f"{ticker.lower()}_model.joblib")


# ---------- Small helpers ----------

def day(date):
    return f"{date.day} {date:%b %Y}"


def add_line(chart, series, name, colour, width=2):
    chart.add_trace(go.Scatter(
        x=series.index, y=series, name=name, mode="lines",
        line={"color": colour, "width": width},
        hovertemplate="$%{y:,.2f}",
    ))


def show_chart(chart, key, height=440):
    chart.update_layout(
        height=height,
        margin={"l": 16, "r": 24, "t": 56, "b": 16},
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font={"family": "Familjen Grotesk, sans-serif", "size": 15, "color": INK},
        hovermode="x unified",
        hoverlabel={"bgcolor": "#FFFFFF", "bordercolor": INK, "font": {"size": 14}},
        legend={"orientation": "h", "x": 0, "y": 1.02, "yanchor": "bottom"},
    )
    chart.update_xaxes(showgrid=False, linecolor="#CFCCD6", hoverformat="%a %d %b %Y", automargin=True)
    chart.update_yaxes(gridcolor="#ECEAF0", zeroline=False, tickprefix="$", tickformat=",.0f", automargin=True)
    st.plotly_chart(chart, key=key, theme=None, config={"displayModeBar": False})


def show_board(ticker, price="&nbsp;", change="&nbsp;"):
    return f"""
    <div class="board">
      <div class="ticker">{ticker}</div>
      <div class="last"><div class="price">{price}</div><div class="change">{change}</div></div>
    </div>
    """


# ---------- Page ----------

st.set_page_config(page_title="FinanceForecaster", page_icon=":material/monitoring:", layout="wide")
st.html(FOLDER / "style.css")

with st.container(key="hero"):
    intro, picker = st.columns([2.4, 1], vertical_alignment="bottom")
    with intro:
        st.title("FinanceForecaster", anchor=False)
        st.write("Price trends, crossover signals and a next-day forecast, tested against the simplest guess there is.")
    with picker:
        ticker = st.selectbox(
            "Choose a stock", list(TICKERS),
            format_func=lambda t: f"{TICKERS[t]} ({t})",
            label_visibility="collapsed",
        )
    # Show the name straight away and fill in the price once it has downloaded
    board = st.empty()
    board.html(show_board(ticker))

company = TICKERS[ticker]
colours = COLOURS[ticker]
st.html(
    "<style>:root{--on-field:#FFFFFF;"
    + "".join(f"--{name}:{value};" for name, value in colours.items())
    + "}</style>"
)

prices, is_live = get_prices(ticker)
df = add_features(prices)
saved = load_model(ticker)
latest = df.iloc[-1]
latest_date = df.index[-1]

direction = "Up" if latest["return_1d"] >= 0 else "Down"
board.html(show_board(
    ticker,
    f"${latest['Close']:,.2f}",
    f"{direction} {abs(latest['return_1d']):.2f}% at the close on {day(latest_date)}",
))

with st.container(key="notice"):
    st.markdown(
        "**Not financial advice. For educational purposes only.** "
        "This is a student project, so please don't trade on anything you see here."
    )

if not is_live:
    st.warning(
        f"I couldn't reach Yahoo Finance, so this page is using saved prices up to {day(latest_date)}.",
        icon=":material/cloud_off:",
    )


# ---------- Prices and signals ----------

with st.container(key="prices"):
    st.header(f"Where has {company} been heading?", anchor=False)

    signals = df[df["signal"] != 0]
    bullish_count = int((signals["signal"] == 1).sum())
    bearish_count = int((signals["signal"] == -1).sum())
    gap = (latest["ma_20"] / latest["ma_50"] - 1) * 100

    if signals.empty:
        last_signal, last_signal_note = "None", "No crossover so far"
    else:
        last_signal = "Bullish" if signals["signal"].iloc[-1] == 1 else "Bearish"
        last_signal_note = f"on {day(signals.index[-1])}"

    left, middle, right = st.columns(3)
    left.metric(
        "Crossover signals", len(signals),
        f"{bullish_count} bullish, {bearish_count} bearish",
        delta_color="off", delta_arrow="off",
        help=f"Counted from {day(df.index[0])} to {day(latest_date)}. The date slider doesn't change this.",
    )
    middle.metric(
        "Most recent signal", last_signal, last_signal_note,
        delta_color="off", delta_arrow="off",
        help="Bullish means the 20-day average crossed above the 50-day average. Bearish means it crossed below.",
    )
    right.metric(
        "20-day vs 50-day average", f"{abs(gap):.1f}% {'above' if gap >= 0 else 'below'}",
        "The short-term trend against the longer one",
        delta_color="off", delta_arrow="off",
    )

    first_day, last_day = df.index[0].date(), latest_date.date()
    start, end = st.slider(
        "Zoom into a period", first_day, last_day, (first_day, last_day), format="D MMM YYYY",
    )
    # The averages were worked out on all the data, so zooming doesn't change them
    view = df.loc[str(start):str(end)]

    if len(view) < 2:
        st.info("There aren't enough trading days in that period. Try a wider one.")
    else:
        chart = go.Figure()
        add_line(chart, view["Close"], "Closing price", INK, 1.5)
        add_line(chart, view["ma_20"], "20-day average", colours["field"], 2.5)
        add_line(chart, view["ma_50"], "50-day average", colours["second"], 2.5)
        for value, name, symbol, fill in [
            (1, "Bullish signal", "triangle-up", INK),
            (-1, "Bearish signal", "triangle-down", "#FFFFFF"),
        ]:
            points = view[view["signal"] == value]
            chart.add_trace(go.Scatter(
                x=points.index, y=points["Close"], name=name, mode="markers",
                marker={"symbol": symbol, "size": 14, "color": fill, "line": {"color": INK, "width": 2}},
                hovertemplate="$%{y:,.2f}",
            ))
        show_chart(chart, "price_chart", 480)

        with st.expander("See these prices as a table"):
            table = view[["Close", "ma_20", "ma_50", "return_1d", "rsi_14", "signal"]].iloc[::-1]
            st.dataframe(
                table.rename(columns={
                    "Close": "Close ($)", "ma_20": "20-day average ($)", "ma_50": "50-day average ($)",
                    "return_1d": "Daily change (%)", "rsi_14": "RSI", "signal": "Signal",
                }).style.format("{:,.2f}", na_rep="-", subset=[
                    "Close ($)", "20-day average ($)", "50-day average ($)", "Daily change (%)", "RSI",
                ]),
                column_config={"Date": st.column_config.DateColumn(format="D MMM YYYY")},
            )


# ---------- Forecast ----------

test = saved["test"]
model_score, naive_score = saved["model_score"], saved["naive_score"]
forecast = float(saved["model"].predict(df[FEATURES].tail(1))[0])
naive = float(latest["Close"])

model_miss = (test["actual"] - test["model"]).abs()
naive_miss = (test["actual"] - test["naive"]).abs()
model_days = int((model_miss < naive_miss).sum())
naive_days = int((naive_miss < model_miss).sum())

with st.container(key="forecast"):
    st.header("The model against a lazy guess", anchor=False)
    st.write(
        f"Both are trying to predict {company}'s close on the next trading day after {day(latest_date)}. "
        "The model is a linear regression. The lazy guess, or naive baseline, just says the price won't change."
    )

    with st.container(key="score"):
        sides = st.columns(2)
        for column, key, title, value, score, days in [
            (sides[0], "model", "Linear regression", forecast, model_score, model_days),
            (sides[1], "naive", "Naive baseline", naive, naive_score, naive_days),
        ]:
            with column, st.container(key=f"side_{key}"):
                st.subheader(title, anchor=False)
                with st.container(key=f"big_{key}"):
                    st.metric("Predicted next close", f"${value:,.2f}")
                mae, rmse, closer = st.columns(3)
                mae.metric("Test MAE", f"${score['mae']:.2f}")
                rmse.metric("Test RMSE", f"${score['rmse']:.2f}")
                closer.metric("Closer on", f"{days} days")

    difference = abs(model_score["mae"] - naive_score["mae"])
    winner = "model" if model_score["mae"] < naive_score["mae"] else "naive baseline"
    verdict = (
        f"For {company}, the {winner} came out ahead, but only by {difference * 100:.0f} cents a day on average. "
        "That's close enough to call it a tie."
    )
    st.html(f'<p class="verdict">{verdict}</p>')
    st.write(
        f"These scores come from {len(test)} trading days the model never saw in training "
        f"({day(test.index[0])} to {day(test.index[-1])}). MAE is the average miss. RMSE is similar, "
        "but big misses count for more. Lower is better for both."
    )

    show_naive = st.toggle("Show the naive baseline on the chart too")
    chart = go.Figure()
    add_line(chart, test["actual"], "Actual close", INK, 2)
    if show_naive:
        add_line(chart, test["naive"], "Naive baseline", GREY, 2)
    add_line(chart, test["model"], "Model's prediction", colours["field"], 2.5)
    show_chart(chart, "forecast_chart", 420)
    st.write(
        "Look at the sharp moves. The prediction usually turns a day after the real price does, "
        "because the model has mostly learned to repeat the last price it saw."
    )

    with st.expander("See the test results as a table"):
        st.dataframe(
            test.iloc[::-1].rename(columns={
                "actual": "Actual ($)", "model": "Model ($)", "naive": "Naive baseline ($)",
            }).rename_axis("Date").style.format("{:,.2f}"),
            column_config={"Date": st.column_config.DateColumn(format="D MMM YYYY")},
        )


# ---------- Backtest ----------

with st.container(key="backtest"):
    st.header("What if you'd followed the signals with $1,000?", anchor=False)
    result = backtest(df)
    followed, held = result["signal"].iloc[-1], result["hold"].iloc[-1]

    st.write(
        f"Both start on {day(result.index[0])}, the first day with a 50-day average. One buys {company} and holds it. "
        "The other waits in cash, buys the day after a bullish signal and sells the day after a bearish one."
    )
    left, right, _ = st.columns(3)
    left.metric("Followed the signals", f"${followed:,.0f}", f"{(followed / 1000 - 1) * 100:+.1f}%", delta_color="off", delta_arrow="off")
    right.metric("Just held", f"${held:,.0f}", f"{(held / 1000 - 1) * 100:+.1f}%", delta_color="off", delta_arrow="off")

    chart = go.Figure()
    add_line(chart, result["hold"], "Just held", INK, 2)
    add_line(chart, result["signal"], "Followed the signals", colours["field"], 2.5)
    show_chart(chart, "backtest_chart", 400)
    st.write(
        "Trading fees, taxes and interest on the cash aren't included. "
        "It's also one stock over one period, so a different start date could tell a different story."
    )


# ---------- Limits ----------

with st.container(key="limits"):
    st.header("What this can't tell you", anchor=False)
    st.markdown(
        "- The model only knows past prices. It has no idea about earnings, news or interest rates.\n"
        f"- It was trained on prices from {day(saved['train_start'])} to {day(saved['train_end'])} and doesn't retrain "
        "itself, so its forecasts can get worse as time passes.\n"
        "- It gives one number with no range around it. The test MAE is the best guide to how far off it could be.\n"
        "- Prices come from Yahoo Finance and can be delayed or corrected later."
    )
