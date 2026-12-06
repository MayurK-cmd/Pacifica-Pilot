"""
Unit tests for risk management functions.

Tests pure functions: position sizing, Kelly criterion, risk validation.
Uses Hypothesis for property-based testing of mathematical functions.
"""

import pytest
from hypothesis import given, strategies as st

from pacificapilot.core.risk import (
    check_position_limit,
    calculate_position_size,
    validate_order_params,
    calculate_risk_adjusted_size,
    calculate_kelly_criterion,
    calculate_kelly_position_size,
)


class TestCheckPositionLimit:
    """Tests for position limit validation."""

    def test_new_position_within_limit(self):
        current_positions = {}
        allowed, reason = check_position_limit(current_positions, "BTC", 50.0, 100.0)
        assert allowed is True
        assert reason == ""

    def test_new_position_exceeds_limit(self):
        current_positions = {}
        allowed, reason = check_position_limit(current_positions, "BTC", 150.0, 100.0)
        assert allowed is False
        assert "exceeds max" in reason

    def test_existing_position_plus_new_exceeds_limit(self):
        current_positions = {"BTC": {"size": 60.0}}
        allowed, reason = check_position_limit(current_positions, "BTC", 50.0, 100.0)
        assert allowed is False
        assert "Would exceed" in reason

    def test_existing_position_plus_new_within_limit(self):
        current_positions = {"BTC": {"size": 30.0}}
        allowed, reason = check_position_limit(current_positions, "BTC", 50.0, 100.0)
        assert allowed is True
        assert reason == ""


class TestCalculatePositionSize:
    """Tests for position size calculation with balance checks."""

    def test_size_within_limits(self):
        size, reason = calculate_position_size(50.0, 1000.0, 100.0)
        assert size == 50.0
        assert reason == ""

    def test_size_exceeds_max_position(self):
        size, reason = calculate_position_size(150.0, 1000.0, 100.0)
        assert size == 100.0
        assert "Capped to max position" in reason

    def test_size_exceeds_available_balance(self):
        size, reason = calculate_position_size(100.0, 50.0, 200.0)
        assert size == 45.0  # 90% of 50
        assert "Capped to available balance" in reason

    def test_zero_size(self):
        size, reason = calculate_position_size(0.0, 1000.0, 100.0)
        assert size == 0.0
        assert "Invalid size" in reason

    def test_negative_size(self):
        size, reason = calculate_position_size(-10.0, 1000.0, 100.0)
        assert size == 0.0
        assert "Invalid size" in reason

    @given(
        usdc_size=st.floats(min_value=0.01, max_value=1000.0),
        available_balance=st.floats(min_value=0.01, max_value=10000.0),
        max_position_usdc=st.floats(min_value=0.01, max_value=1000.0),
    )
    def test_always_returns_non_negative(self, usdc_size, available_balance, max_position_usdc):
        size, _ = calculate_position_size(usdc_size, available_balance, max_position_usdc)
        assert size >= 0


class TestValidateOrderParams:
    """Tests for order parameter validation."""

    def test_valid_order(self):
        valid, reason = validate_order_params(
            symbol="BTC",
            side="bid",
            usdc_size=50.0,
            confidence=0.75,
            min_confidence=0.60,
            current_positions={},
            available_balance=1000.0,
            max_position_usdc=100.0,
        )
        assert valid is True
        assert reason == ""

    def test_invalid_symbol(self):
        valid, reason = validate_order_params(
            symbol="",
            side="bid",
            usdc_size=50.0,
            confidence=0.75,
            min_confidence=0.60,
            current_positions={},
            available_balance=1000.0,
            max_position_usdc=100.0,
        )
        assert valid is False
        assert "Invalid symbol" in reason

    def test_invalid_side(self):
        valid, reason = validate_order_params(
            symbol="BTC",
            side="buy",  # Should be "bid" or "ask"
            usdc_size=50.0,
            confidence=0.75,
            min_confidence=0.60,
            current_positions={},
            available_balance=1000.0,
            max_position_usdc=100.0,
        )
        assert valid is False
        assert "Invalid side" in reason

    def test_confidence_below_minimum(self):
        valid, reason = validate_order_params(
            symbol="BTC",
            side="bid",
            usdc_size=50.0,
            confidence=0.50,
            min_confidence=0.60,
            current_positions={},
            available_balance=1000.0,
            max_position_usdc=100.0,
        )
        assert valid is False
        assert "below minimum" in reason

    def test_insufficient_balance(self):
        valid, reason = validate_order_params(
            symbol="BTC",
            side="bid",
            usdc_size=50.0,
            confidence=0.75,
            min_confidence=0.60,
            current_positions={},
            available_balance=0.0,
            max_position_usdc=100.0,
        )
        assert valid is False
        assert "Insufficient balance" in reason

    def test_already_in_same_direction_position(self):
        current_positions = {"BTC": {"side": "bid"}}
        valid, reason = validate_order_params(
            symbol="BTC",
            side="bid",
            usdc_size=50.0,
            confidence=0.75,
            min_confidence=0.60,
            current_positions=current_positions,
            available_balance=1000.0,
            max_position_usdc=100.0,
        )
        assert valid is False
        assert "Already in" in reason


class TestCalculateRiskAdjustedSize:
    """Tests for risk-adjusted position sizing."""

    def test_balanced_profile(self):
        size = calculate_risk_adjusted_size(100.0, 0.80, "balanced")
        assert size == 80.0  # 100 * 1.0 * 0.8

    def test_conservative_profile(self):
        size = calculate_risk_adjusted_size(100.0, 0.80, "conservative")
        assert size == 40.0  # 100 * 0.5 * 0.8

    def test_aggressive_profile(self):
        size = calculate_risk_adjusted_size(100.0, 0.80, "aggressive")
        assert size == 120.0  # 100 * 1.5 * 0.8

    def test_low_confidence(self):
        size = calculate_risk_adjusted_size(100.0, 0.50, "balanced")
        assert size == 50.0  # Confidence clamped to 0.5 minimum

    def test_high_confidence(self):
        size = calculate_risk_adjusted_size(100.0, 1.0, "balanced")
        assert size == 100.0

    @given(
        base_size=st.floats(min_value=1.0, max_value=1000.0),
        confidence=st.floats(min_value=0.0, max_value=1.0),
        risk_profile=st.sampled_from(["conservative", "balanced", "aggressive"]),
    )
    def test_always_positive(self, base_size, confidence, risk_profile):
        size = calculate_risk_adjusted_size(base_size, confidence, risk_profile)
        assert size > 0


class TestKellyCriterion:
    """Tests for Kelly Criterion calculations."""

    def test_insufficient_trades(self):
        trades = [{"realized_pnl": 10.0}] * 5  # Only 5 trades
        result = calculate_kelly_criterion(trades)
        assert result["kelly_pct"] == 0.0
        assert "error" in result

    def test_no_losing_trades(self):
        trades = [{"realized_pnl": 10.0}] * 15  # All winners
        result = calculate_kelly_criterion(trades)
        assert result["kelly_pct"] == 0.0
        assert "error" in result

    def test_no_winning_trades(self):
        trades = [{"realized_pnl": -10.0}] * 15  # All losers
        result = calculate_kelly_criterion(trades)
        assert result["kelly_pct"] == 0.0
        assert "error" in result

    def test_valid_kelly_calculation(self):
        # 60% win rate, avg win $20, avg loss $10
        trades = (
            [{"realized_pnl": 20.0}] * 6
            + [{"realized_pnl": -10.0}] * 4
        )
        result = calculate_kelly_criterion(trades, fractional_kelly=1.0)

        assert "kelly_pct" in result
        assert "win_rate" in result
        assert "avg_win" in result
        assert "avg_loss" in result
        assert result["win_rate"] == 0.6
        assert result["avg_win"] == 20.0
        assert result["avg_loss"] == 10.0
        assert 0.0 <= result["kelly_pct"] <= 1.0

    def test_fractional_kelly(self):
        trades = (
            [{"realized_pnl": 20.0}] * 6
            + [{"realized_pnl": -10.0}] * 4
        )
        result = calculate_kelly_criterion(trades, fractional_kelly=0.5)

        full_kelly = result["full_kelly_pct"]
        recommended = result["recommended_size_pct"]

        assert recommended == full_kelly * 0.5

    def test_kelly_never_exceeds_one(self):
        # Extremely favorable: 90% win rate, 10:1 win/loss ratio
        trades = (
            [{"realized_pnl": 100.0}] * 9
            + [{"realized_pnl": -10.0}] * 1
        )
        result = calculate_kelly_criterion(trades)
        assert result["kelly_pct"] <= 1.0


class TestKellyPositionSize:
    """Tests for Kelly-based position sizing."""

    def test_fallback_when_insufficient_trades(self):
        trades = [{"realized_pnl": 10.0}] * 5
        position_size, info = calculate_kelly_position_size(trades, 1000.0)

        # Should fall back to 10% of capital
        assert position_size == 100.0
        assert info.get("fallback_used") is True

    def test_valid_kelly_position_size(self):
        trades = (
            [{"realized_pnl": 20.0}] * 6
            + [{"realized_pnl": -10.0}] * 4
        )
        position_size, info = calculate_kelly_position_size(trades, 1000.0, fractional_kelly=0.5)

        assert position_size > 0
        assert position_size <= 1000.0
        assert "kelly_pct" in info

    def test_respects_max_position_cap(self):
        trades = (
            [{"realized_pnl": 20.0}] * 8
            + [{"realized_pnl": -10.0}] * 2
        )
        position_size, info = calculate_kelly_position_size(
            trades, 10000.0, fractional_kelly=1.0, max_position_usdc=100.0
        )

        assert position_size <= 100.0
        assert info.get("capped_by_max") is True

    def test_minimum_position_size(self):
        trades = (
            [{"realized_pnl": 1.0}] * 5
            + [{"realized_pnl": -10.0}] * 5
        )
        position_size, info = calculate_kelly_position_size(trades, 100.0)

        # Minimum viable position is $10
        assert position_size >= 10.0
