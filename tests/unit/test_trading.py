"""
Unit tests for trading functions.

Tests pure functions: PnL calculation, exit conditions, trailing stops.
"""

import pytest
from hypothesis import given, strategies as st

from pacificapilot.core.trading import (
    should_exit_position,
    compute_pnl,
)


class TestComputePnl:
    """Tests for PnL calculation."""

    def test_long_position_profit(self):
        pnl = compute_pnl(
            entry_price=50000.0,
            current_price=55000.0,
            quantity=1.0,
            side="bid",
        )
        assert pnl == 5000.0

    def test_long_position_loss(self):
        pnl = compute_pnl(
            entry_price=50000.0,
            current_price=45000.0,
            quantity=1.0,
            side="bid",
        )
        assert pnl == -5000.0

    def test_short_position_profit(self):
        pnl = compute_pnl(
            entry_price=50000.0,
            current_price=45000.0,
            quantity=1.0,
            side="ask",
        )
        assert pnl == 5000.0

    def test_short_position_loss(self):
        pnl = compute_pnl(
            entry_price=50000.0,
            current_price=55000.0,
            quantity=1.0,
            side="ask",
        )
        assert pnl == -5000.0

    def test_fractional_quantity(self):
        pnl = compute_pnl(
            entry_price=50000.0,
            current_price=55000.0,
            quantity=0.5,
            side="bid",
        )
        assert pnl == 2500.0

    @given(
        entry_price=st.floats(min_value=1.0, max_value=100000.0),
        current_price=st.floats(min_value=1.0, max_value=100000.0),
        quantity=st.floats(min_value=0.001, max_value=100.0),
        side=st.sampled_from(["bid", "ask"]),
    )
    def test_pnl_symmetry(self, entry_price, current_price, quantity, side):
        """Long profit should equal short loss for same price movement."""
        pnl_long = compute_pnl(entry_price, current_price, quantity, "bid")
        pnl_short = compute_pnl(entry_price, current_price, quantity, "ask")

        # Long + short should sum to zero
        assert abs(pnl_long + pnl_short) < 0.01


class TestShouldExitPosition:
    """Tests for exit condition logic."""

    def test_long_take_profit_hit(self):
        should_exit, reason = should_exit_position(
            symbol="BTC",
            current_price=55000.0,
            entry_price=50000.0,
            side="bid",
            stop_loss_pct=5.0,
            take_profit_pct=10.0,
        )
        assert should_exit is True
        assert "Take profit" in reason

    def test_long_stop_loss_hit(self):
        should_exit, reason = should_exit_position(
            symbol="BTC",
            current_price=47500.0,
            entry_price=50000.0,
            side="bid",
            stop_loss_pct=5.0,
            take_profit_pct=10.0,
        )
        assert should_exit is True
        assert "Stop loss" in reason

    def test_long_trailing_stop_hit(self):
        should_exit, reason = should_exit_position(
            symbol="BTC",
            current_price=52000.0,
            entry_price=50000.0,
            side="bid",
            stop_loss_pct=5.0,
            take_profit_pct=10.0,
            trailing_high=56000.0,  # Was at 56k, now at 52k = 7% drop from high
        )
        assert should_exit is True
        assert "Trailing stop" in reason

    def test_long_no_exit(self):
        should_exit, reason = should_exit_position(
            symbol="BTC",
            current_price=52000.0,
            entry_price=50000.0,
            side="bid",
            stop_loss_pct=5.0,
            take_profit_pct=10.0,
        )
        assert should_exit is False
        assert reason == ""

    def test_short_take_profit_hit(self):
        should_exit, reason = should_exit_position(
            symbol="BTC",
            current_price=45000.0,
            entry_price=50000.0,
            side="ask",
            stop_loss_pct=5.0,
            take_profit_pct=10.0,
        )
        assert should_exit is True
        assert "Take profit" in reason

    def test_short_stop_loss_hit(self):
        should_exit, reason = should_exit_position(
            symbol="BTC",
            current_price=52500.0,
            entry_price=50000.0,
            side="ask",
            stop_loss_pct=5.0,
            take_profit_pct=10.0,
        )
        assert should_exit is True
        assert "Stop loss" in reason

    def test_short_trailing_stop_hit(self):
        should_exit, reason = should_exit_position(
            symbol="BTC",
            current_price=48000.0,
            entry_price=50000.0,
            side="ask",
            stop_loss_pct=5.0,
            take_profit_pct=10.0,
            trailing_low=44000.0,  # Was at 44k, now at 48k = 9% rise from low
        )
        assert should_exit is True
        assert "Trailing stop" in reason

    def test_short_no_exit(self):
        should_exit, reason = should_exit_position(
            symbol="BTC",
            current_price=48000.0,
            entry_price=50000.0,
            side="ask",
            stop_loss_pct=5.0,
            take_profit_pct=10.0,
        )
        assert should_exit is False
        assert reason == ""

    @given(
        entry_price=st.floats(min_value=100.0, max_value=100000.0),
        stop_loss_pct=st.floats(min_value=1.0, max_value=20.0),
        take_profit_pct=st.floats(min_value=1.0, max_value=50.0),
    )
    def test_stop_loss_always_triggers_on_large_loss(self, entry_price, stop_loss_pct, take_profit_pct):
        """A 50% loss should always trigger stop loss."""
        current_price = entry_price * 0.5  # 50% drop

        should_exit, _ = should_exit_position(
            symbol="BTC",
            current_price=current_price,
            entry_price=entry_price,
            side="bid",
            stop_loss_pct=stop_loss_pct,
            take_profit_pct=take_profit_pct,
        )
        assert should_exit is True
