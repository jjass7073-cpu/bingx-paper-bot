import streamlit as st
import ccxt
import pandas as pd
from streamlit_autorefresh import st_autorefresh

st.set_page_config(
    page_title="BingX Paper Trading Dashboard",
    layout="wide"
)

st.title("BingX Paper Trading Dashboard")
st.caption("Live Market Data | PAPER MODE ONLY")

DROP_TRIGGER = 10
MAX_TRADES = 5
MARGIN = 100
LEVERAGE = 5

st.info("Paper Mode Only - No real orders will be placed.")

st_autorefresh(interval=60000, key="bingx_refresh")


@st.cache_resource
def connect_exchange():
    return ccxt.bingx({
        "enableRateLimit": True,
        "options": {
            "defaultType": "swap"
        }
    })


exchange = connect_exchange()


@st.cache_data(ttl=30)
def get_market_data():
    tickers = exchange.fetch_tickers()
    coins = []

    for symbol, ticker in tickers.items():

        if not symbol.endswith("/USDT:USDT"):
            continue

        high = ticker.get("high")
        last = ticker.get("last")

        if high is None or last is None:
            continue

        if high <= 0 or last <= 0:
            continue

        drop = ((high - last) / high) * 100

        coins.append({
            "Coin": symbol,
            "Last Price": last,
            "24H Drop %": round(drop, 2)
        })

    df = pd.DataFrame(coins)

    if not df.empty:
        df = df.sort_values(
            by="24H Drop %",
            ascending=False,
            kind="mergesort"
        ).reset_index(drop=True)

        df.insert(0, "Rank", range(1, len(df) + 1))

    return df


st.subheader("Market Connection")

try:
    st.success("Connected to BingX public market data")

    market_df = get_market_data()

    if market_df.empty:
        st.warning("No market data available.")

    else:
        st.subheader("TOP 5 MOST DECLINED COINS")

        top_five = market_df.head(MAX_TRADES)

        st.dataframe(
            top_five,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("ALL COINS - HIGHEST DROP FIRST")

        st.dataframe(
            market_df,
            use_container_width=True,
            hide_index=True
        )

        eligible = top_five[
            top_five["24H Drop %"] >= DROP_TRIGGER
        ]

        st.subheader("SHORT ENTRY ELIGIBLE COINS")

        if eligible.empty:
            st.warning(
                "No Top 5 coin has reached 10% drop yet."
            )
        else:
            st.dataframe(
                eligible,
                use_container_width=True,
                hide_index=True
            )

        st.subheader("PAPER TRADING SETTINGS")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Margin", "100 VST")
        col2.metric("Leverage", "5x")
        col3.metric("Position Value", "500 VST")
        col4.metric("Max Trades", "5")

        st.caption(
            "Trading execution and Profit/Loss are handled "
            "separately by the paper trading worker."
        )

except Exception as error:
    st.error(f"Market data error: {error}")

st.caption("Auto refresh: 60 seconds | BingX Public Market Data")
