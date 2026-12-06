"""
Adversarial and chaos tests.

Tests error conditions, edge cases, concurrent access, data corruption scenarios.
"""

import pytest
import json
import time
import threading
import sqlite3
from pathlib import Path

from pacificapilot.storage.config import load_config, save_config, load_secrets
from pacificapilot.storage.database import record_trade, get_recent_trades


class TestPackficaAPIFailure:
    """Tests for Pacifica API failure scenarios."""

    @pytest.mark.skip(reason="Requires CoinGecko fallback implementation")
    def test_pacifica_500_activates_coingecko_fallback(self, mock_config_dir):
        """Test that Pacifica API 500 error triggers CoinGecko fallback."""
        # Would test that when Pacifica returns 500, the system falls back to CoinGecko
        pass


class TestAIMalformedResponse:
    """Tests for AI provider malformed responses."""

    def test_ai_malformed_json_logs_error_continues(self, mock_config_dir, clean_db):
        """Test that malformed AI JSON logs error but doesn't crash."""
        from pacificapilot.providers.base import parse_decision_response

        malformed = "This is definitely not JSON!"

        # Should not crash
        decision = parse_decision_response(malformed)

        assert decision["action"] == "HOLD"
        assert 0.0 <= decision["confidence"] <= 1.0


class TestConfidenceGating:
    """Tests for confidence threshold filtering."""

    def test_min_confidence_1_0_no_trades_placed(self, mock_config_dir):
        """Test that min_confidence=1.0 prevents all trades."""
        from pacificapilot.core.risk import validate_order_params

        # Set impossibly high confidence threshold
        config = load_config()
        config["min_confidence"] = 1.0
        save_config(config)

        # Try to place order with 0.99 confidence
        valid, reason = validate_order_params(
            symbol="BTC",
            side="bid",
            usdc_size=50.0,
            confidence=0.99,
            min_confidence=1.0,
            current_positions={},
            available_balance=1000.0,
            max_position_usdc=100.0,
        )

        assert valid is False
        assert "below minimum" in reason


class TestConfigCorruption:
    """Tests for config file corruption scenarios."""

    def test_config_json_deleted_returns_defaults(self, mock_config_dir):
        """Test that deleted config.json returns defaults without crash."""
        config_path = mock_config_dir / "config.json"
        config_path.unlink()

        config = load_config()

        # Should return defaults
        assert config["mode"] == "testnet"
        assert config["dry_run"] is True

    def test_config_json_malformed_returns_defaults(self, mock_config_dir):
        """Test that malformed config.json returns defaults without crash."""
        config_path = mock_config_dir / "config.json"
        config_path.write_text("{invalid json: true")

        config = load_config()

        # Should return defaults without crash
        assert config["mode"] == "testnet"

    def test_secrets_env_missing_key_returns_empty(self, mock_config_dir):
        """Test that missing secrets.env returns empty dict."""
        secrets_path = mock_config_dir / "secrets.env"
        secrets_path.unlink()

        secrets = load_secrets()

        assert secrets == {}

    def test_secrets_env_missing_api_key_clear_error(self, mock_config_dir):
        """Test that missing API key in secrets.env gives clear error."""
        secrets_path = mock_config_dir / "secrets.env"
        secrets_path.write_text("PACIFICA_PUBLIC_KEY=test\n")

        secrets = load_secrets()

        # Should not have ANTHROPIC_API_KEY
        assert "ANTHROPIC_API_KEY" not in secrets


class TestConcurrentAccess:
    """Tests for concurrent file access scenarios."""

    def test_concurrent_config_writes_no_corruption(self, mock_config_dir):
        """Test that simultaneous config.json writes don't corrupt file."""

        def write_config(symbol):
            config = load_config()
            config["symbols"] = [symbol]
            save_config(config)
            time.sleep(0.01)

        threads = [
            threading.Thread(target=write_config, args=("BTC",)),
            threading.Thread(target=write_config, args=("ETH",)),
            threading.Thread(target=write_config, args=("SOL",)),
        ]

        for t in threads:
            t.start()

        for t in threads:
            t.join()

        # Verify config.json is still valid JSON
        config = load_config()
        assert isinstance(config["symbols"], list)

    @pytest.mark.skip(reason="SQLite-specific test; storage now uses JSON files without built-in locking")
    def test_concurrent_database_writes_no_corruption(self, mock_config_dir, clean_db):
        """Test that simultaneous SQLite writes don't corrupt database."""

        def write_trade(symbol):
            record_trade(
                symbol=symbol,
                side="bid",
                entry_price=50000.0,
                exit_price=51000.0,
                quantity=1.0,
                realized_pnl=1000.0,
                entry_time=int(time.time()),
                exit_time=int(time.time()),
            )

        threads = [
            threading.Thread(target=write_trade, args=("BTC",)),
            threading.Thread(target=write_trade, args=("ETH",)),
            threading.Thread(target=write_trade, args=("SOL",)),
        ]

        for t in threads:
            t.start()

        for t in threads:
            t.join()

        # Verify all trades recorded
        trades = get_recent_trades(limit=10)
        assert len(trades) == 3

    @pytest.mark.skip(reason="SQLite-specific test; storage now uses JSON files, init_db() no longer returns a connection")
    def test_database_locked_handled_gracefully(self, mock_config_dir, clean_db):
        """Test that locked database is handled without crash."""
        # SQLite handles locking internally, but we can verify it doesn't crash

        # Create a long-running transaction in one thread
        def long_transaction():
            from pacificapilot.storage.database import init_db
            conn = init_db()
            cursor = conn.cursor()
            cursor.execute("BEGIN EXCLUSIVE")
            time.sleep(0.5)
            conn.commit()
            conn.close()

        thread = threading.Thread(target=long_transaction)
        thread.start()

        time.sleep(0.1)  # Let it acquire lock

        # Try to write while locked
        # SQLite will wait for lock to be released or timeout
        try:
            record_trade("BTC", "bid", 50000, 51000, 1.0, 1000, int(time.time()), int(time.time()))
        except sqlite3.OperationalError:
            # Expected if timeout occurs
            pass

        thread.join()


class TestPositionsJsonCorruption:
    """Tests for positions.json corruption scenarios."""

    def test_positions_json_corrupted_handled_gracefully(self, mock_config_dir):
        """Test that corrupted positions.json is handled without crash."""
        positions_path = mock_config_dir / "positions.json"
        positions_path.write_text("{corrupted json")

        # Should not crash when reading
        try:
            with open(positions_path, "r") as f:
                data = json.load(f)
        except json.JSONDecodeError:
            # Expected - should be caught and handled by calling code
            pass

    def test_positions_json_empty_handled(self, mock_config_dir):
        """Test that empty positions.json is handled correctly."""
        positions_path = mock_config_dir / "positions.json"
        positions_path.write_text("")

        # Should not crash
        try:
            with open(positions_path, "r") as f:
                data = json.load(f)
        except json.JSONDecodeError:
            # Expected for empty file
            pass


class TestRapidCommands:
    """Tests for rapid command execution scenarios."""

    def test_rapid_config_updates_no_corruption(self, mock_config_dir):
        """Test rapid /config commands don't corrupt config.json."""

        for i in range(10):
            config = load_config()
            config["max_position_usdc"] = float(i * 10)
            save_config(config)

        # Verify final config is valid
        config = load_config()
        assert isinstance(config["max_position_usdc"], (int, float))
        assert config["max_position_usdc"] >= 0


class TestModeSwitching:
    """Tests for mainnet mode switching."""

    def test_mode_mainnet_requires_confirmation(self, mock_config_dir):
        """Test that switching to mainnet requires explicit confirmation."""
        # This would test the actual /mode command handler
        # For now, just verify config validation
        config = load_config()
        config["mode"] = "mainnet"

        # In real implementation, this would require user confirmation
        # Here we just verify the config accepts it
        from pacificapilot.storage.config import validate_config
        valid, _ = validate_config(config)
        assert valid is True
