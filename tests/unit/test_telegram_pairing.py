"""
Regression tests for Telegram remote enable + pairing-code verification.

Covers the exact user-reported failure: `/remote enable` in the TUI/REPL
must reach ChatAgent._cmd_remote (not a dead stub), issue a single-use
expiring code, and verify_pairing_code must accept it exactly once.

Uses the temp ~/.pacificapilot dir from conftest — never touches real config.
"""

import re
import time

from pacificapilot.agents.chat import ChatAgent
from pacificapilot.storage.config import (
    load_config,
    update_config,
    update_secret,
)
from pacificapilot.telegram.bot import (
    PAIRING_CODE_TTL_SECONDS,
    verify_pairing_code,
)


def _enable_remote():
    """Run the real enable flow and return (response, code)."""
    update_secret("TELEGRAM_BOT_TOKEN", "123456:TEST-TOKEN")
    agent = ChatAgent()
    response = agent.handle_command("/remote enable")
    assert "Pairing code:" in response
    match = re.search(r"Pairing code: (\d{6})", response)
    assert match, f"no 6-digit code in response: {response!r}"
    return response, match.group(1)


class TestRemoteEnable:
    def test_enable_stores_single_use_code(self):
        _, code = _enable_remote()
        config = load_config()
        assert config.get("remote_mode_enabled") is True
        assert config.get("telegram_pairing_code") == code
        assert config.get("telegram_pairing_issued_at", 0) > 0

    def test_enable_without_token_warns(self):
        update_secret("TELEGRAM_BOT_TOKEN", "")
        agent = ChatAgent()
        # Force empty token even if a previous test set one
        agent.secrets = {}
        response = agent.handle_command("/remote enable")
        assert "No Telegram bot token" in response

    def test_disable_clears_code(self):
        _enable_remote()
        agent = ChatAgent()
        response = agent.handle_command("/remote disable")
        assert "disabled" in response.lower()
        config = load_config()
        assert config.get("remote_mode_enabled") is False
        assert not config.get("telegram_pairing_code")


class TestVerifyPairingCode:
    def test_valid_code_accepted_once(self):
        _, code = _enable_remote()
        ok, _ = verify_pairing_code(code)
        assert ok is True
        # Single-use: second attempt must fail
        ok2, reason = verify_pairing_code(code)
        assert ok2 is False
        assert "expired" in reason.lower() or "No pairing code" in reason

    def test_wrong_code_rejected(self):
        _, code = _enable_remote()
        wrong = "000000" if code != "000000" else "111111"
        ok, _ = verify_pairing_code(wrong)
        assert ok is False
        # Correct code must still work afterwards
        ok2, _ = verify_pairing_code(code)
        assert ok2 is True

    def test_malformed_code_rejected(self):
        _enable_remote()
        for bad in ["", "12345", "1234567", "abcdef", "12 345"]:
            ok, _ = verify_pairing_code(bad)
            assert ok is False

    def test_expired_code_rejected(self):
        _, code = _enable_remote()
        update_config({"telegram_pairing_issued_at": int(time.time()) - PAIRING_CODE_TTL_SECONDS - 1})
        ok, reason = verify_pairing_code(code)
        assert ok is False
        assert "expired" in reason.lower()

    def test_no_code_issued_rejected(self):
        update_config({"telegram_pairing_code": None, "telegram_pairing_issued_at": 0})
        ok, reason = verify_pairing_code("123456")
        assert ok is False
        assert "remote enable" in reason
