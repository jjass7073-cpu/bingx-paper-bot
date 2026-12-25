import streamlit as st
from streamlit_autorefresh import st_autorefresh
import ccxt
import time

st.set_page_config(
    page_title="BingX Paper Trading Dashboard",
    page_icon="📊",
    layout="wide"
)

st_autorefresh(interval=10000, key="bingx_refresh")

st.title("BingX Paper Trading Dashboard")
st.caption("LIVE MARKET DATA | PAPER MODE ONLY")

exchange = ccxt.bingx({
    "enableRateLimit": True,
    "options": {"defaultType": "swap"}
})

st.info("Dashboard connected to BingX public market data. No real orders.")

if st.button("Refresh Market Data"):
    st.rerun()

try:
    tickers = exchange.fetch_tickers()

    usdt_coins = []

    for symbol, ticker in tickers.items():
        if not symbol.endswith("/USDT:USDT"):
            continue

        high = ticker.get("high")
        last = ticker.get("last")

        if not high or not last or high <= 0:
            continue

        drop = ((high - last) / high) * 100

        if drop >= 10:
            usdt_coins.append({
                "Coin": symbol,
                "Last Price": last,
                "24h Drop %": round(drop, 2)
            })

    st.subheader("Coins Down 10% or More")

    if usdt_coins:
        st.dataframe(
            usdt_coins,
            use_container_width=True
        )
    else:
        st.write("No qualifying coins right now.")

except Exception as error:
    st.error(f"Market data error: {error}")

st.subheader("Paper Trading Status")
st.write("Paper trade history connection: Coming next")
st.write("Open positions connection: Coming next")
st.write("Live Profit/Loss connection: Coming next")

