from app.backtest.analysis import default_parameter_grid
from app.strategies.registry import STRATEGY_BUILDERS, build_strategy


def test_required_strategies_present() -> None:
    assert "breakout" in STRATEGY_BUILDERS
    assert "mean_reversion" in STRATEGY_BUILDERS
    assert "volatility_breakout" in STRATEGY_BUILDERS
    assert "regime_filter" in STRATEGY_BUILDERS


def test_all_registered_strategies_have_valid_default_optimization_grid() -> None:
    for strategy_name in STRATEGY_BUILDERS:
        grid = default_parameter_grid(strategy_name)
        first_params = {name: values[0] for name, values in grid.items()}
        assert build_strategy(strategy_name, **first_params).name == strategy_name
