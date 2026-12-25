import ccxt
import time

exchange = ccxt.bingx({
    "enableRateLimit": True,
    "options": {"defaultType": "swap"}
})

MARGIN = 100
LEVERAGE = 5
POSITION_VALUE = MARGIN * LEVERAGE
STOP_LOSS_VST = 50
STOP_PERCENT = 10
MAX_TRADES = 5
DROP_TRIGGER = 10

open_trades = {}
coin_ready = {}

print("BINGX PAPER TRADING V2")
print("PAPER MODE ONLY - NO REAL ORDERS")

while True:
    try:
        tickers = exchange.fetch_tickers()

        for symbol, ticker in tickers.items():

            if not symbol.endswith("/USDT:USDT"):
                continue

            high = ticker.get("high")
            last = ticker.get("last")

            if not high or not last or high <= 0:
                continue

            drop = ((high - last) / high) * 100

            if symbol in open_trades:

                entry = open_trades[symbol]
                stop_price = entry * (1 + STOP_PERCENT / 100)

                if last >= stop_price:
                    print("STOP LOSS HIT:", symbol)
                    print("PAPER LOSS:", STOP_LOSS_VST)
                    del open_trades[symbol]
                    coin_ready[symbol] = False

            else:

                if symbol not in coin_ready:
                    coin_ready[symbol] = True

                if not coin_ready[symbol] and drop < DROP_TRIGGER:
                    coin_ready[symbol] = True
                    print("COIN RECOVERED - READY:", symbol)

                elif coin_ready[symbol] and drop >= DROP_TRIGGER:

                    if len(open_trades) < MAX_TRADES:
                        open_trades[symbol] = last
                        coin_ready[symbol] = False

                        print("NEW PAPER SHORT:", symbol)
                        print("ENTRY PRICE:", last)
                        print("DROP:", round(drop, 2), "%")

        print("SCAN COMPLETE | OPEN TRADES:", len(open_trades))
        time.sleep(60)

    except Exception as error:
        print("ERROR:", error)
        time.sleep(15)
