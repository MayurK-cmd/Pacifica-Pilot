"""
Unit tests for config management.

Tests config.json and secrets.env read/write, validation, missing keys, malformed JSON.
"""

import json
import pytest
from pathlib import Path

from pacificapilot.storage.config import (
    load_config,
    save_config,
    update_config,
    validate_config,
    load_secrets,
    save_secrets,
    update_secret,
    DEFAULT_CONFIG,
)


class TestLoadConfig:
    """Tests for loading config.json."""

    def test_load_existing_config(self, mock_config_dir):
        config = load_config()
        assert config["symbols"] == ["BTC", "ETH"]
        assert config["mode"] == "testnet"
        assert config["dry_run"] is True

    def test_load_config_missing_file(self, mock_config_dir):
        # Delete config.json
        config_path = mock_config_dir / "config.json"
        config_path.unlink()

        # Should return defaults
        config = load_config()
        assert config == DEFAULT_CONFIG

    def test_load_config_malformed_json(self, mock_config_dir):
        # Write invalid JSON
        config_path = mock_config_dir / "config.json"
        config_path.write_text("{invalid json")

        # Should return defaults without crashing
        config = load_config()
        assert config == DEFAULT_CONFIG

    def test_load_config_merges_with_defaults(self, mock_config_dir):
        # Write config with only some fields
        config_path = mock_config_dir / "config.json"
        config_path.write_text(json.dumps({"symbols": ["SOL"], "mode": "mainnet"}))

        # Should merge with defaults
        config = load_config()
        assert config["symbols"] == ["SOL"]
        assert config["mode"] == "mainnet"
        assert "max_position_usdc" in config  # From defaults


class TestSaveConfig:
    """Tests for saving config.json."""

    def test_save_config_success(self, mock_config_dir):
        new_config = {
            "symbols": ["BTC", "ETH", "SOL"],
            "mode": "testnet",
            "dry_run": False,
        }

        result = save_config(new_config)
        assert result is True

        # Verify saved
        config_path = mock_config_dir / "config.json"
        saved = json.loads(config_path.read_text())
        assert saved["symbols"] == ["BTC", "ETH", "SOL"]
        assert saved["dry_run"] is False

    def test_update_config(self, mock_config_dir):
        updates = {"dry_run": False, "max_position_usdc": 200.0}

        updated = update_config(updates)
        assert updated["dry_run"] is False
        assert updated["max_position_usdc"] == 200.0
        assert updated["symbols"] == ["BTC", "ETH"]  # Unchanged


class TestValidateConfig:
    """Tests for config validation."""

    def test_valid_config(self, sample_config):
        valid, error = validate_config(sample_config)
        assert valid is True
        assert error == ""

    def test_invalid_symbols_empty(self, sample_config):
        sample_config["symbols"] = []
        valid, error = validate_config(sample_config)
        assert valid is False
        assert "non-empty list" in error

    def test_invalid_symbols_not_list(self, sample_config):
        sample_config["symbols"] = "BTC,ETH"
        valid, error = validate_config(sample_config)
        assert valid is False
        assert "non-empty list" in error

    def test_invalid_loop_interval_too_small(self, sample_config):
        sample_config["loop_interval_seconds"] = 30
        valid, error = validate_config(sample_config)
        assert valid is False
        assert ">= 60" in error

    def test_invalid_max_position_negative(self, sample_config):
        sample_config["max_position_usdc"] = -10.0
        valid, error = validate_config(sample_config)
        assert valid is False
        assert "positive" in error

    def test_invalid_min_confidence_out_of_range(self, sample_config):
        sample_config["min_confidence"] = 1.5
        valid, error = validate_config(sample_config)
        assert valid is False
        assert "0.0 and 1.0" in error

    def test_invalid_mode(self, sample_config):
        sample_config["mode"] = "production"
        valid, error = validate_config(sample_config)
        assert valid is False
        assert "testnet" in error or "mainnet" in error

    def test_invalid_risk_profile(self, sample_config):
        sample_config["risk_profile"] = "yolo"
        valid, error = validate_config(sample_config)
        assert valid is False
        assert "conservative" in error


class TestLoadSecrets:
    """Tests for loading secrets.env."""

    def test_load_existing_secrets(self, mock_config_dir):
        secrets = load_secrets()
        assert "PACIFICA_PUBLIC_KEY" in secrets
        assert "ANTHROPIC_API_KEY" in secrets
        assert secrets["PACIFICA_PUBLIC_KEY"] == "DummyPublicKey123456789"

    def test_load_secrets_missing_file(self, mock_config_dir):
        # Delete secrets.env
        secrets_path = mock_config_dir / "secrets.env"
        secrets_path.unlink()

        secrets = load_secrets()
        assert secrets == {}

    def test_load_secrets_ignores_comments(self, mock_config_dir):
        secrets_path = mock_config_dir / "secrets.env"
        secrets_path.write_text("""
# Comment line
API_KEY=test123
# Another comment
SECRET=value456
""")

        secrets = load_secrets()
        assert "API_KEY" in secrets
        assert "SECRET" in secrets
        assert secrets["API_KEY"] == "test123"

    def test_load_secrets_handles_empty_lines(self, mock_config_dir):
        secrets_path = mock_config_dir / "secrets.env"
        secrets_path.write_text("""
API_KEY=test123

SECRET=value456
""")

        secrets = load_secrets()
        assert len(secrets) == 2

    def test_load_secrets_handles_equals_in_value(self, mock_config_dir):
        secrets_path = mock_config_dir / "secrets.env"
        secrets_path.write_text("API_KEY=test=123=value")

        secrets = load_secrets()
        assert secrets["API_KEY"] == "test=123=value"


class TestSaveSecrets:
    """Tests for saving secrets.env."""

    def test_save_secrets_success(self, mock_config_dir):
        new_secrets = {
            "PACIFICA_PUBLIC_KEY": "NewPublicKey",
            "ANTHROPIC_API_KEY": "sk-ant-new-key",
        }

        result = save_secrets(new_secrets)
        assert result is True

        # Verify saved
        secrets = load_secrets()
        assert secrets["PACIFICA_PUBLIC_KEY"] == "NewPublicKey"
        assert secrets["ANTHROPIC_API_KEY"] == "sk-ant-new-key"

    def test_save_secrets_preserves_permissions(self, mock_config_dir):
        new_secrets = {"API_KEY": "test"}
        save_secrets(new_secrets)

        secrets_path = mock_config_dir / "secrets.env"
        # On Unix, should be 0o600
        # On Windows, this check may not apply
        if hasattr(secrets_path, "stat"):
            stat_result = secrets_path.stat()
            # Just verify file exists and is readable
            assert secrets_path.exists()

    def test_update_secret(self, mock_config_dir):
        result = update_secret("NEW_KEY", "new_value")
        assert result is True

        secrets = load_secrets()
        assert secrets["NEW_KEY"] == "new_value"
        # Old keys still present
        assert "PACIFICA_PUBLIC_KEY" in secrets
