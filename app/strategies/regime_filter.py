from __future__ import annotations

from app.models.market import Candle
from app.models.trading import StrategyContext, StrategySignal
from app.strategies.base import Strategy
from app.utils.indicators import atr, ema


class RegimeFilterStrategy(Strategy):
    name = "regime_filter"
    description_ru = "Режимная стратегия: трендовый вход только в bull-режиме и защитный выход в bear/sideways."

    def __init__(self, fast_period: int = 20, slow_period: int = 50, atr_period: int = 14, stop_atr_mult: float = 1.6) -> None:
        self.fast_period = fast_period
        self.slow_period = slow_period
        self.atr_period = atr_period
        self.stop_atr_mult = stop_atr_mult

    def parameter_space(self) -> dict[str, list[float | int]]:
        return {
            "fast_period": [10, 20, 30],
            "slow_period": [40, 50, 80],
            "stop_atr_mult": [1.2, 1.6, 2.0],
        }

    def generate_signal(self, candles: list[Candle], context: StrategyContext) -> StrategySignal:
        symbol = str(context.metadata.get("symbol", "BTC/USDT"))
        closes = [c.close for c in candles]
        highs = [c.high for c in candles]
        lows = [c.low for c in candles]
        fast = ema(closes, self.fast_period)
        slow = ema(closes, self.slow_period)
        atr_value = atr(highs, lows, closes, self.atr_period)
        if fast is None or slow is None or atr_value is None:
            return StrategySignal(symbol=symbol, strategy_name=self.name, side="buy", signal_type="hold", confidence=0.0, reason="insufficient_data")

        price = closes[-1]
        trend_gap_pct = abs(fast - slow) / price if price else 0.0
        if context.regime == "bull" and fast > slow and not context.has_position:
            return StrategySignal(
                symbol=symbol,
                strategy_name=self.name,
                side="buy",
                signal_type="entry",
                confidence=min(0.86, 0.60 + trend_gap_pct * 10),
                stop_loss=price - self.stop_atr_mult * atr_value,
                take_profit=price + 2.4 * atr_value,
                reason="bull_regime_trend",
                key_features={"regime": context.regime, "fast_ema": round(fast, 4), "slow_ema": round(slow, 4), "atr": round(atr_value, 4)},
                stop_loss_basis=f"{self.stop_atr_mult}x ATR below entry",
                invalidation_condition="regime changes to bear/sideways or fast EMA falls below slow EMA",
                explanation="Режим bull + подтверждение EMA, разрешён вход в long с ATR-защитой.",
            )
        if context.has_position and (context.regime in {"bear", "sideways"} or fast < slow):
            return StrategySignal(
                symbol=symbol,
                strategy_name=self.name,
                side="sell",
                signal_type="exit",
                confidence=0.58,
                reason="regime_exit",
                key_features={"regime": context.regime, "fast_ema": round(fast, 4), "slow_ema": round(slow, 4)},
                explanation="Неблагоприятный рыночный режим или слом EMA-тренда для удержания long-позиции.",
            )
        return StrategySignal(symbol=symbol, strategy_name=self.name, side="buy", signal_type="hold", confidence=0.0, reason="filtered")
