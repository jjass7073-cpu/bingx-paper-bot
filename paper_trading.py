import ccxt
import time

# BINGX PUBLIC MARKET DATA ONLY
exchange = ccxt.bingx({
    "enableRateLimit": True,
    "options": {"defaultType": "swap"}
})

MARGIN = 100
LEVERAGE = 5
POSITION_VALUE = MARGIN * LEVERAGE

STOP_LOSS_VST = 50
TAKE_PROFIT_DROP = 30
DROP_TRIGGER = 10

MAX_TRADES = 5
SCAN_SECONDS = 60

open_trades = {}
coin_ready = {}

print("BINGX PAPER TRADING V4")
print("PAPER MODE ONLY - NO REAL ORDERS")
print("Margin:", MARGIN, "VST")
print("Leverage:", LEVERAGE, "x")
print("Position:", POSITION_VALUE, "VST")


while True:
    try:
        tickers = exchange.fetch_tickers()
        market_coins = []

        # Scan all USDT perpetual swap markets
        for symbol, ticker in tickers.items():

            if not symbol.endswith("/USDT:USDT"):
                continue

            high = ticker.get("high")
            last = ticker.get("last")

            if not high or not last or high <= 0 or last <= 0:
                continue

            drop = ((high - last) / high) * 100

            market_coins.append({
                "symbol": symbol,
                "price": last,
                "drop": drop
            })

        # Rank coins by 24-hour decline
        market_coins.sort(
            key=lambda coin: coin["drop"],
            reverse=True
        )

        top_five = market_coins[:MAX_TRADES]

        top_symbols = {
            coin["symbol"] for coin in top_five
        }

        # Make newly scanned coins ready
        for coin in market_coins:
            symbol = coin["symbol"]

            if symbol not in coin_ready:
                coin_ready[symbol] = True

        # Check existing trades
        for symbol in list(open_trades.keys()):

            trade = open_trades[symbol]

            current = next(
                (
                    coin for coin in market_coins
                    if coin["symbol"] == symbol
                ),
                None
            )

            if current is None:
                continue

            last = current["price"]
            entry = trade["entry"]

            # Estimated paper PNL
            paper_pnl = (
                (entry - last) / entry
            ) * POSITION_VALUE

            price_drop = (
                (entry - last) / entry
            ) * 100

            # Stop loss
            if paper_pnl <= -STOP_LOSS_VST:

                print("STOP LOSS HIT:", symbol)
                print("PAPER LOSS:", round(paper_pnl, 2), "VST")

                del open_trades[symbol]

                # Allow a fresh entry on a future scan
                coin_ready[symbol] = True
                continue

            # Take profit
            if price_drop >= TAKE_PROFIT_DROP:

                print("TAKE PROFIT HIT:", symbol)
                print("PAPER PROFIT:", round(paper_pnl, 2), "VST")

                del open_trades[symbol]

                # Allow a fresh entry on a future scan
                coin_ready[symbol] = True
                continue

            # Close if coin leaves Top 5
            if symbol not in top_symbols:

                print("COIN LEFT TOP 5:", symbol)
                print("CLOSING PAPER TRADE")
                print("PAPER PNL:", round(paper_pnl, 2), "VST")

                del open_trades[symbol]

                # Allow future entry if it returns to Top 5
                coin_ready[symbol] = True

        # Open trades for current Top 5 only
        for coin in top_five:

            symbol = coin["symbol"]
            last = coin["price"]
            drop = coin["drop"]

            if len(open_trades) >= MAX_TRADES:
                break

            if symbol in open_trades:
                continue

            if not coin_ready.get(symbol, True):
                continue

            if drop >= DROP_TRIGGER:

                open_trades[symbol] = {
                    "entry": last,
                    "drop_at_entry": drop
                }

                coin_ready[symbol] = False

                print("NEW PAPER SHORT:", symbol)
                print("ENTRY PRICE:", last)
                print("24H DROP:", round(drop, 2), "%")
                print("MARGIN:", MARGIN, "VST")
                print("LEVERAGE:", LEVERAGE, "x")
                print("POSITION:", POSITION_VALUE, "VST")

        # Dashboard / terminal output
        print("--------------------------------")
        print("CURRENT TOP 5:")

        for rank, coin in enumerate(top_five, 1):
            print(
                rank,
                coin["symbol"],
                "DROP:",
                round(coin["drop"], 2),
                "%"
            )

        print("OPEN TRADES:", len(open_trades))
        print("--------------------------------")

        time.sleep(SCAN_SECONDS)

    except Exception as error:
        print("ERROR:", error)
        time.sleep(15)
