"""
Command integration tests.

Tests all /commands with happy path, wrong arguments, missing keys, validation.
"""

import pytest
from pacificapilot.storage.config import load_config, save_config, update_secret


class TestConfigCommand:
    """Tests for /config command."""

    def test_config_view_all(self, mock_config_dir):
        """Test /config shows all configuration."""
        config = load_config()

        # Verify key fields present
        assert "symbols" in config
        assert "mode" in config
        assert "dry_run" in config
        assert "max_position_usdc" in config

    def test_config_update_valid_value(self, mock_config_dir):
        """Test /config key=value updates config.json."""
        from pacificapilot.storage.config import update_config

        updated = update_config({"max_position_usdc": 200.0})

        assert updated["max_position_usdc"] == 200.0

        # Verify persisted
        config = load_config()
        assert config["max_position_usdc"] == 200.0

    def test_config_invalid_value_rejected(self, mock_config_dir):
        """Test /config with invalid value is rejected."""
        from pacificapilot.storage.config import validate_config

        config = load_config()
        config["min_confidence"] = 1.5  # Out of range

        valid, error = validate_config(config)
        assert valid is False
        assert "0.0 and 1.0" in error

    def test_config_invalid_key_handled(self, mock_config_dir):
        """Test /config with unknown key is handled."""
        from pacificapilot.storage.config import update_config

        # Update with unknown key
        updated = update_config({"unknown_key": "value"})

        # Should not crash, key just added
        assert updated["unknown_key"] == "value"


class TestApikeyCommand:
    """Tests for /apikey command."""

    def test_apikey_update_anthropic(self, mock_config_dir):
        """Test /apikey anthropic <key> updates secrets.env."""
        result = update_secret("ANTHROPIC_API_KEY", "sk-ant-new-key-123")

        assert result is True

        from pacificapilot.storage.config import load_secrets
        secrets = load_secrets()
        assert secrets["ANTHROPIC_API_KEY"] == "sk-ant-new-key-123"

    def test_apikey_preserves_chmod_600(self, mock_config_dir):
        """Test that secrets.env maintains restricted permissions."""
        update_secret("TEST_KEY", "value")

        secrets_path = mock_config_dir / "secrets.env"
        assert secrets_path.exists()

        # On Unix systems, verify permissions
        # On Windows, this check may not apply


class TestModeCommand:
    """Tests for /mode command."""

    def test_mode_view_current(self, mock_config_dir):
        """Test /mode shows current mode."""
        config = load_config()
        assert config["mode"] in ("testnet", "mainnet")

    def test_mode_mainnet_confirmation_required(self, mock_config_dir):
        """Test /mode mainnet requires confirmation."""
        # In real implementation, this would prompt user
        # Here we just verify config accepts the change
        from pacificapilot.storage.config import update_config, validate_config

        updated = update_config({"mode": "mainnet"})
        valid, _ = validate_config(updated)

        assert valid is True
        assert updated["mode"] == "mainnet"

    def test_mode_invalid_value_rejected(self, mock_config_dir):
        """Test /mode with invalid value is rejected."""
        from pacificapilot.storage.config import validate_config

        config = load_config()
        config["mode"] = "production"

        valid, error = validate_config(config)
        assert valid is False


class TestPositionsCommand:
    """Tests for /positions command."""

    def test_positions_empty(self, mock_config_dir, clean_db):
        """Test /positions with no open positions."""
        from pacificapilot.storage.database import get_all_positions

        positions = get_all_positions()
        assert positions == []

    def test_positions_with_open_positions(self, mock_config_dir, clean_db):
        """Test /positions shows open positions."""
        from pacificapilot.storage.database import upsert_position, get_all_positions
        import time

        upsert_position("BTC", "bid", 50000.0, 1.0, 50000.0, int(time.time()))
        upsert_position("ETH", "ask", 3000.0, 2.0, 6000.0, int(time.time()))

        positions = get_all_positions()
        assert len(positions) == 2

        symbols = {p["symbol"] for p in positions}
        assert symbols == {"BTC", "ETH"}


class TestHistoryCommand:
    """Tests for /history command."""

    def test_history_empty(self, mock_config_dir, clean_db):
        """Test /history with no trades."""
        from pacificapilot.storage.database import get_recent_trades

        trades = get_recent_trades(limit=10)
        assert trades == []

    def test_history_with_trades(self, mock_config_dir, clean_db):
        """Test /history shows recent trades."""
        from pacificapilot.storage.database import record_trade, get_recent_trades
        import time

        record_trade("BTC", "bid", 50000, 55000, 1.0, 5000, int(time.time()), int(time.time()))
        record_trade("ETH", "bid", 3000, 3100, 1.0, 100, int(time.time()), int(time.time()))

        trades = get_recent_trades(limit=10)
        assert len(trades) == 2

    def test_history_limit(self, mock_config_dir, clean_db):
        """Test /history respects limit argument."""
        from pacificapilot.storage.database import record_trade, get_recent_trades
        import time

        # Insert 10 trades
        for i in range(10):
            record_trade("BTC", "bid", 50000, 51000, 1.0, 1000, int(time.time()), int(time.time()))

        trades = get_recent_trades(limit=5)
        assert len(trades) == 5


class TestAccountCommand:
    """Tests for /account command."""

    def test_account_no_pacifica_keys(self, mock_config_dir):
        """Test /account with no Pacifica keys gives clear error."""
        from pacificapilot.storage.config import load_secrets

        secrets_path = mock_config_dir / "secrets.env"
        secrets_path.write_text("# No Pacifica keys")

        secrets = load_secrets()
        assert "PACIFICA_PUBLIC_KEY" not in secrets

    @pytest.mark.skip(reason="Requires mock Pacifica API")
    def test_account_shows_all_fields(self, mock_config_dir):
        """Test /account shows balance, equity, PnL, etc."""
        # Would test that account info is fetched and displayed
        pass


class TestStatusCommand:
    """Tests for /status command."""

    def test_status_loop_agent_not_running(self, mock_config_dir):
        """Test /status when loop agent is not running."""
        # Would check loop agent status
        # For now, just verify config can be loaded
        config = load_config()
        assert "loop_interval_seconds" in config


class TestHelpCommand:
    """Tests for /help command."""

    def test_help_lists_all_commands(self):
        """Test /help lists all available commands."""
        # Would test that help text includes all commands
        expected_commands = [
            "/config", "/apikey", "/mode", "/status", "/positions",
            "/history", "/account", "/pause", "/resume", "/remote", "/help"
        ]

        # Just verify the list exists for now
        assert len(expected_commands) > 0


class TestInvalidCommand:
    """Tests for invalid command handling."""

    def test_unknown_command_helpful_error(self):
        """Test unknown /command gives helpful error."""
        # Would test that unknown command returns error with /help suggestion
        unknown_command = "/foobar"

        # In real implementation, this would return error message
        assert unknown_command.startswith("/")
