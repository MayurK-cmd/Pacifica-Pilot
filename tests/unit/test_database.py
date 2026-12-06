"""
Unit tests for JSON file storage operations.

Tests trade recording, position management, decision logging, queries.
"""

import pytest
import json
import time
from pathlib import Path

from pacificapilot.storage.database import (
    init_db,
    record_trade,
    upsert_position,
    delete_position,
    get_position,
    get_all_positions,
    record_decision,
    record_memo,
    get_recent_decisions,
    get_recent_trades,
    get_total_pnl,
    get_trades_path,
    get_decisions_path,
    get_positions_path,
    get_memos_path,
)


class TestTradeRecording:
    """Tests for recording completed trades."""

    def test_record_trade_basic(self, clean_db):
        trade_id = record_trade(
            symbol="BTC",
            side="bid",
            entry_price=50000.0,
            exit_price=55000.0,
            quantity=1.0,
            realized_pnl=5000.0,
            entry_time=int(time.time()),
            exit_time=int(time.time()),
        )

        assert trade_id > 0

        # Verify written to JSON file
        trades = json.loads(get_trades_path().read_text())
        assert len(trades) == 1
        assert trades[0]["symbol"] == "BTC"
        assert trades[0]["realized_pnl"] == 5000.0

    def test_record_trade_with_slippage(self, clean_db):
        trade_id = record_trade(
            symbol="ETH",
            side="ask",
            entry_price=3000.0,
            exit_price=2900.0,
            quantity=2.0,
            realized_pnl=200.0,
            entry_time=int(time.time()),
            exit_time=int(time.time()),
            expected_entry_price=3000.0,
            actual_entry_price=3010.0,
            entry_slippage_pct=0.33,
            expected_exit_price=2900.0,
            actual_exit_price=2895.0,
            exit_slippage_pct=0.17,
        )

        trades = get_recent_trades(symbol="ETH", limit=1)
        assert trades[0]["entry_slippage_pct"] == 0.33
        assert trades[0]["exit_slippage_pct"] == 0.17

    def test_get_recent_trades_limit(self, clean_db):
        # Insert 10 trades
        for i in range(10):
            record_trade(
                symbol="BTC",
                side="bid",
                entry_price=50000.0,
                exit_price=51000.0,
                quantity=1.0,
                realized_pnl=1000.0,
                entry_time=int(time.time()),
                exit_time=int(time.time()),
            )

        trades = get_recent_trades(limit=5)
        assert len(trades) == 5

    def test_get_recent_trades_by_symbol(self, clean_db):
        record_trade("BTC", "bid", 50000, 51000, 1.0, 1000, int(time.time()), int(time.time()))
        record_trade("ETH", "bid", 3000, 3100, 1.0, 100, int(time.time()), int(time.time()))
        record_trade("BTC", "ask", 50000, 49000, 1.0, 1000, int(time.time()), int(time.time()))

        btc_trades = get_recent_trades(symbol="BTC")
        assert len(btc_trades) == 2
        assert all(t["symbol"] == "BTC" for t in btc_trades)

    def test_get_total_pnl(self, clean_db):
        record_trade("BTC", "bid", 50000, 55000, 1.0, 5000, int(time.time()), int(time.time()))
        record_trade("ETH", "bid", 3000, 2900, 1.0, -100, int(time.time()), int(time.time()))
        record_trade("BTC", "ask", 50000, 49000, 1.0, 1000, int(time.time()), int(time.time()))

        total_pnl = get_total_pnl()
        assert total_pnl == 5900.0  # 5000 - 100 + 1000

    def test_get_total_pnl_by_symbol(self, clean_db):
        record_trade("BTC", "bid", 50000, 55000, 1.0, 5000, int(time.time()), int(time.time()))
        record_trade("ETH", "bid", 3000, 2900, 1.0, -100, int(time.time()), int(time.time()))

        btc_pnl = get_total_pnl(symbol="BTC")
        eth_pnl = get_total_pnl(symbol="ETH")

        assert btc_pnl == 5000.0
        assert eth_pnl == -100.0

    def test_get_total_pnl_empty_history(self, clean_db):
        pnl = get_total_pnl()
        assert pnl == 0.0


class TestPositionManagement:
    """Tests for position tracking in positions.json."""

    def test_upsert_position_new(self, clean_db):
        upsert_position(
            symbol="BTC",
            side="bid",
            entry_price=50000.0,
            quantity=1.0,
            size_usdc=50000.0,
            entry_time=int(time.time()),
        )

        position = get_position("BTC")
        assert position is not None
        assert position["symbol"] == "BTC"
        assert position["side"] == "bid"
        assert position["quantity"] == 1.0

        # Verify JSON file structure
        positions = json.loads(get_positions_path().read_text())
        assert "BTC" in positions

    def test_upsert_position_update_existing(self, clean_db):
        # Insert initial position
        upsert_position("BTC", "bid", 50000.0, 1.0, 50000.0, int(time.time()))

        # Update with new values
        upsert_position("BTC", "bid", 52000.0, 1.5, 78000.0, int(time.time()), trailing_high=53000.0)

        position = get_position("BTC")
        assert position["entry_price"] == 52000.0
        assert position["quantity"] == 1.5
        assert position["trailing_high"] == 53000.0

    def test_get_position_not_found(self, clean_db):
        position = get_position("SOL")
        assert position is None

    def test_delete_position(self, clean_db):
        upsert_position("BTC", "bid", 50000.0, 1.0, 50000.0, int(time.time()))

        position = get_position("BTC")
        assert position is not None

        delete_position("BTC")

        position = get_position("BTC")
        assert position is None

    def test_get_all_positions(self, clean_db):
        upsert_position("BTC", "bid", 50000.0, 1.0, 50000.0, int(time.time()))
        upsert_position("ETH", "ask", 3000.0, 2.0, 6000.0, int(time.time()))

        positions = get_all_positions()
        assert len(positions) == 2
        symbols = {p["symbol"] for p in positions}
        assert symbols == {"BTC", "ETH"}

    def test_get_all_positions_empty(self, clean_db):
        positions = get_all_positions()
        assert positions == []


class TestDecisionLogging:
    """Tests for AI decision recording."""

    def test_record_decision_basic(self, clean_db):
        decision_id = record_decision(
            symbol="BTC",
            action="LONG",
            confidence=0.75,
            reasoning="Strong uptrend with high RSI",
        )

        assert decision_id > 0

        decisions = get_recent_decisions(symbol="BTC", limit=1)
        assert len(decisions) == 1
        assert decisions[0]["action"] == "LONG"
        assert decisions[0]["confidence"] == 0.75

    def test_record_decision_with_full_context(self, clean_db):
        decision_id = record_decision(
            symbol="ETH",
            action="SHORT",
            confidence=0.85,
            reasoning="Overbought conditions",
            size_pct=0.7,
            mark_price=3000.0,
            rsi_5m=75.0,
            rsi_1h=78.0,
            basis_pct=2.5,
            sentiment_score=0.45,
            mention_count=500,
            order_placed=True,
            order_id="order123",
        )

        decisions = get_recent_decisions(symbol="ETH", limit=1)
        decision = decisions[0]
        assert decision["mark_price"] == 3000.0
        assert decision["rsi_5m"] == 75.0
        assert decision["order_placed"] == 1
        assert decision["order_id"] == "order123"

    def test_get_recent_decisions_limit(self, clean_db):
        for i in range(10):
            record_decision("BTC", "HOLD", 0.5, f"Decision {i}")

        decisions = get_recent_decisions(limit=5)
        assert len(decisions) == 5

    def test_get_recent_decisions_by_symbol(self, clean_db):
        record_decision("BTC", "LONG", 0.75, "BTC decision 1")
        record_decision("ETH", "SHORT", 0.80, "ETH decision")
        record_decision("BTC", "HOLD", 0.60, "BTC decision 2")

        btc_decisions = get_recent_decisions(symbol="BTC")
        assert len(btc_decisions) == 2
        assert all(d["symbol"] == "BTC" for d in btc_decisions)


class TestMemoLogging:
    """Tests for on-chain memo recording."""

    def test_record_memo(self, clean_db):
        decision_id = record_decision("BTC", "LONG", 0.75, "Test decision")

        memo_id = record_memo(
            decision_id=decision_id,
            tx_signature="5xYz...abc123",
            memo_hash="hash123",
            cluster="devnet",
        )

        assert memo_id > 0

        # Verify memo recorded in JSON
        memos = json.loads(get_memos_path().read_text())
        assert len(memos) == 1
        assert memos[0]["tx_signature"] == "5xYz...abc123"
        assert memos[0]["cluster"] == "devnet"
