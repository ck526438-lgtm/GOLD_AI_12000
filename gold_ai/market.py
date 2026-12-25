"""Sources de données de marché : simulation déterministe ou lecture MT5.

Aucun ordre n'est envoyé : le mode MT5 se contente de lire bougies et tick.
"""

import math
import random
from dataclasses import dataclass
from typing import List

from .models import Candle

MIN_CANDLES = 30


@dataclass
class MarketSnapshot:
    symbol: str
    timeframe: str
    price: float
    spread_points: float
    candles: List[Candle]


def simulated_market(symbol: str = "XAUUSD", timeframe: str = "M1", n: int = 250, seed: int = 7) -> MarketSnapshot:
    if n < MIN_CANDLES:
        raise ValueError(f"Historique insuffisant : {MIN_CANDLES} bougies minimum.")
    rng = random.Random(seed)
    price = 2650.0
    candles: List[Candle] = []
    for i in range(n):
        drift = 0.025 * math.sin(i / 17) + rng.gauss(0, 0.65)
        open_price = price
        close_price = max(1.0, open_price + drift)
        high = max(open_price, close_price) + abs(rng.gauss(0, 0.25))
        low = min(open_price, close_price) - abs(rng.gauss(0, 0.25))
        volume = float(rng.randint(50, 500))
        candles.append(Candle(open_price, high, low, close_price, volume))
        price = close_price
    return MarketSnapshot(symbol, timeframe, candles[-1].close, 18.0, candles)


def mt5_market(symbol: str = "XAUUSD", timeframe: str = "M1", n: int = 250) -> MarketSnapshot:
    try:
        import MetaTrader5 as mt5
    except ImportError as exc:
        raise RuntimeError("Package MetaTrader5 absent. Exécutez : pip install MetaTrader5") from exc

    if not mt5.initialize():
        raise RuntimeError(f"Connexion MT5 impossible : {mt5.last_error()}")
    try:
        tf = getattr(mt5, f"TIMEFRAME_{timeframe}", mt5.TIMEFRAME_M1)
        rates = mt5.copy_rates_from_pos(symbol, tf, 0, n)
        tick = mt5.symbol_info_tick(symbol)
        info = mt5.symbol_info(symbol)
        if rates is None or len(rates) < 60 or tick is None:
            raise RuntimeError("Données MT5 insuffisantes ou symbole indisponible.")

        candles = [
            Candle(
                float(row["open"]),
                float(row["high"]),
                float(row["low"]),
                float(row["close"]),
                float(row["tick_volume"]),
            )
            for row in rates
        ]
        spread = 0.0
        if info and info.point:
            spread = (tick.ask - tick.bid) / info.point
        return MarketSnapshot(symbol, timeframe, float(tick.bid), float(spread), candles)
    finally:
        mt5.shutdown()
