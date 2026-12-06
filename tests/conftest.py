"""
Pytest configuration and shared fixtures.

All tests use a throwaway temp directory copy of ~/.pacificapilot/
to avoid touching the real configuration.
"""

import os
import json
import tempfile
import shutil
from pathlib import Path
from typing import Generator
import pytest


@pytest.fixture(scope="session")
def monkeypatch_session():
    """Session-scoped monkeypatch fixture for patching across all tests."""
    from _pytest.monkeypatch import MonkeyPatch
    m = MonkeyPatch()
    yield m
    m.undo()


@pytest.fixture(scope="session")
def temp_config_dir() -> Generator[Path, None, None]:
    """
    Create a temporary ~/.pacificapilot/ directory for the test session.

    This fixture creates a fresh temp directory with dummy config files
    that all tests can use safely without touching the real config.
    """
    temp_dir = Path(tempfile.mkdtemp(prefix="pacificapilot_test_"))

    # Create dummy config.json
    config = {
        "symbols": ["BTC", "ETH"],
        "loop_interval_seconds": 300,
        "max_position_usdc": 100.0,
        "min_confidence": 0.60,
        "stop_loss_pct": 5.0,
        "take_profit_pct": 10.0,
        "risk_profile": "balanced",
        "mode": "testnet",
        "dry_run": True,
        "use_coingecko_fallback": True,
        "remote_mode_enabled": False,
        "telegram_chat_ids": [],
        "loop_agent_provider": "openrouter",
        "loop_agent_model": "anthropic/claude-3.5-sonnet",
        "chat_agent_provider": "openrouter",
        "chat_agent_model": "anthropic/claude-3.5-sonnet",
        "memo_cluster": "devnet",
        "memo_enabled": True,
        "use_kelly_criterion": False,
        "fractional_kelly": 0.5,
        "use_limit_orders": False,
        "limit_order_offset_pct": 0.1,
        "max_portfolio_exposure_usdc": 1000.0,
        "max_correlation": 0.8,
        "enable_portfolio_management": True,
    }

    (temp_dir / "config.json").write_text(json.dumps(config, indent=2))

    # Create dummy secrets.env
    secrets = """# PacificaPilot secrets - DO NOT COMMIT
# Pacifica keys
PACIFICA_PUBLIC_KEY=DummyPublicKey123456789
PACIFICA_PRIVATE_KEY=DummyPrivateKey123456789

# AI provider keys
ANTHROPIC_API_KEY=sk-ant-dummy-key
OPENAI_API_KEY=sk-dummy-openai-key
GOOGLE_API_KEY=dummy-google-key
OPENROUTER_API_KEY=sk-or-dummy-key

# Telegram
TELEGRAM_BOT_TOKEN=123456:ABC-DEF-dummy-token
"""
    (temp_dir / "secrets.env").write_text(secrets)

    # Set permissions (Unix-like systems only)
    try:
        (temp_dir / "secrets.env").chmod(0o600)
    except Exception:
        pass

    # Create empty JSON files for data storage
    (temp_dir / "positions.json").write_text("{}")
    (temp_dir / "trades.json").write_text("[]")
    (temp_dir / "decisions.json").write_text("[]")
    (temp_dir / "memos.json").write_text("[]")

    yield temp_dir

    # Cleanup after all tests
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture(scope="session", autouse=True)
def mock_config_dir(temp_config_dir, monkeypatch_session):
    """
    Monkeypatch the config directory to use the temp directory.

    Session-scoped and autouse ensures the patch applies to ALL tests automatically.
    This prevents any test from accidentally touching the real ~/.pacificapilot/ directory.

    Patches all modules that import get_config_dir to ensure the temp directory is used everywhere.
    """
    from pacificapilot.storage import config, database

    def mock_get_config_dir():
        return temp_config_dir

    # Patch the original function in config module
    monkeypatch_session.setattr(config, "get_config_dir", mock_get_config_dir)

    # Patch the imported reference in database module
    # (database.py does: from .config import get_config_dir)
    monkeypatch_session.setattr(database, "get_config_dir", mock_get_config_dir)

    return temp_config_dir


@pytest.fixture(autouse=True)
def clean_db(mock_config_dir):
    """
    Clean JSON data files fixture - completely resets all JSON files before AND after EVERY test.

    autouse=True ensures this runs for every test automatically, preventing test pollution.
    Deletes and recreates data files, and restores config.json and secrets.env to defaults.
    """
    def reset_files():
        """Delete and recreate all data files, restore config and secrets to defaults."""
        from pacificapilot.storage.database import init_db

        # Delete all data files
        for filename in ["trades.json", "decisions.json", "memos.json", "positions.json"]:
            file_path = mock_config_dir / filename
            if file_path.exists():
                file_path.unlink()

        # Recreate empty data files using storage layer's init
        init_db()

        # Restore config.json to default state
        default_config = {
            "symbols": ["BTC", "ETH"],
            "loop_interval_seconds": 300,
            "max_position_usdc": 100.0,
            "min_confidence": 0.60,
            "stop_loss_pct": 5.0,
            "take_profit_pct": 10.0,
            "risk_profile": "balanced",
            "mode": "testnet",
            "dry_run": True,
            "use_coingecko_fallback": True,
            "remote_mode_enabled": False,
            "telegram_chat_ids": [],
            "loop_agent_provider": "openrouter",
            "loop_agent_model": "anthropic/claude-3.5-sonnet",
            "chat_agent_provider": "openrouter",
            "chat_agent_model": "anthropic/claude-3.5-sonnet",
            "memo_cluster": "devnet",
            "memo_enabled": True,
            "use_kelly_criterion": False,
            "fractional_kelly": 0.5,
            "use_limit_orders": False,
            "limit_order_offset_pct": 0.1,
            "max_portfolio_exposure_usdc": 1000.0,
            "max_correlation": 0.8,
            "enable_portfolio_management": True,
        }
        with open(mock_config_dir / "config.json", "w", encoding="utf-8") as f:
            json.dump(default_config, f, indent=2)

        # Restore secrets.env to default state
        default_secrets = """# PacificaPilot secrets - DO NOT COMMIT
# Pacifica keys
PACIFICA_PUBLIC_KEY=DummyPublicKey123456789
PACIFICA_PRIVATE_KEY=DummyPrivateKey123456789

# AI provider keys
ANTHROPIC_API_KEY=sk-ant-dummy-key
OPENAI_API_KEY=sk-dummy-openai-key
GOOGLE_API_KEY=dummy-google-key
OPENROUTER_API_KEY=sk-or-dummy-key

# Telegram
TELEGRAM_BOT_TOKEN=123456:ABC-DEF-dummy-token
"""
        with open(mock_config_dir / "secrets.env", "w", encoding="utf-8") as f:
            f.write(default_secrets)

        # Set permissions on secrets.env (Unix-like systems only)
        try:
            (mock_config_dir / "secrets.env").chmod(0o600)
        except Exception:
            pass

    # Clean before test
    reset_files()

    yield mock_config_dir

    # Clean after test
    reset_files()


@pytest.fixture
def sample_market_data():
    """Sample market data for testing."""
    return {
        "mark_price": 50000.0,
        "funding_rate": 0.0001,
        "rsi_5m": 55.0,
        "rsi_5m_signal": "neutral",
        "rsi_1h": 60.0,
        "rsi_1h_signal": "neutral",
        "basis_pct": 0.5,
        "basis_signal": "normal",
        "macd": {
            "macd": 100.0,
            "signal": 80.0,
            "histogram": 20.0,
            "trend": "bullish"
        },
        "bb_1h": {
            "upper": 51000.0,
            "middle": 50000.0,
            "lower": 49000.0,
            "bandwidth": 4.0,
            "position": "middle"
        },
        "volume_24h": 1000000.0,
        "volume_signal": "high"
    }


@pytest.fixture
def sample_sentiment_data():
    """Sample sentiment data for testing."""
    return {
        "sentiment_score": 0.65,
        "mention_count": 1000,
        "trending_score": 75.0,
        "summary": "Positive sentiment overall"
    }


@pytest.fixture
def sample_config():
    """Sample configuration for testing."""
    return {
        "symbols": ["BTC", "ETH"],
        "loop_interval_seconds": 300,
        "max_position_usdc": 100.0,
        "min_confidence": 0.60,
        "stop_loss_pct": 5.0,
        "take_profit_pct": 10.0,
        "risk_profile": "balanced",
        "mode": "testnet",
        "dry_run": True,
        "use_coingecko_fallback": True,
        "remote_mode_enabled": False,
        "telegram_chat_ids": [],
        "loop_agent_provider": "openrouter",
        "loop_agent_model": "anthropic/claude-3.5-sonnet",
        "chat_agent_provider": "openrouter",
        "chat_agent_model": "anthropic/claude-3.5-sonnet",
    }
