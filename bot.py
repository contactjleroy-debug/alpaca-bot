import os
from datetime import datetime, timedelta, timezone
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.data.historical import CryptoHistoricalDataClient
from alpaca.data.requests import CryptoBarsRequest
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit

KEY = os.environ["KEY"]
SECRET = os.environ["SECRET"]
SYM = "BTC/USD"
AMT = 0.001
FORCE = os.environ.get("FORCE") == "true"

trading = TradingClient(KEY, SECRET, paper=True)
data = CryptoHistoricalDataClient()

req = CryptoBarsRequest(
    symbol_or_symbols=SYM,
    timeframe=TimeFrame(5, TimeFrameUnit.Minute),
    start=datetime.now(timezone.utc) - timedelta(hours=12),
)
df = data.get_crypto_bars(req).df.reset_index()
df["f"] = df["close"].ewm(span=20, adjust=False).mean()
df["s"] = df["close"].ewm(span=50, adjust=False).mean()

a, b = df.iloc[-3], df.iloc[-2]
up = a.f <= a.s and b.f > b.s
down = a.f >= a.s and b.f < b.s


def has_position():
    try:
        trading.get_open_position("BTCUSD")
        return True
    except Exception:
        return False


if FORCE or up:
    print(trading.submit_order(MarketOrderRequest(
        symbol=SYM, qty=AMT, side=OrderSide.BUY,
        time_in_force=TimeInForce.GTC)))
elif down and has_position():
    print(trading.close_position("BTCUSD"))
else:
    print("pas de signal")
