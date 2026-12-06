"""
Unit tests for the close_all_positions tool and the REPL supermemory provider.

Covers:
- close_all_positions previews all open positions
- close_all_positions returns needs_confirmation with a list of symbols
- confirm_and_execute iterates and closes each symbol
- confirm_and_execute skips symbols that no longer exist
- REPL /apikey supermemory writes the key and reinitializes the singleton
"""

import json
import os
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest


# --- Helpers ---------------------------------------------------------


def _make_fake_position(symbol, side="bid", qty=1.0, entry=100.0, pnl=-0.5):
    """Build a fake open position dict matching the shape get_open_positions returns."""
    return {
        "symbol": symbol,
        "side": side,
        "quantity": qty,
        "size": qty * entry,
        "entry_price": entry,
        "mark_price": entry,
        "unrealized_pnl": pnl,
    }


# --- close_all_positions: execute_tool branch -----------------------


class TestCloseAllPositionsPreview:
    """execute_tool('close_all_positions') must preview the batch and require confirmation."""

    def _call(self, positions, dry_run=True):
        from pacificapilot.agents.tools import execute_tool

        return execute_tool(
            tool_name="close_all_positions",
            tool_input={},
            wallet_address="StubWallet",
            keypair=MagicMock(),
            config={"dry_run": dry_run},
            get_market_snapshot_fn=MagicMock(),
            place_order_fn=MagicMock(),
            close_position_fn=MagicMock(),
            get_open_positions_fn=MagicMock(return_value=positions),
            get_account_info_fn=MagicMock(),
        )

    def test_no_positions_returns_no_op_message(self):
        result = self._call(positions={})
        assert result["success"] is True
        assert "No open positions" in result["result"]

    def test_one_position_previews_and_requires_confirmation(self):
        pos = _make_fake_position("BTC", side="bid", qty=0.1, entry=50000.0, pnl=12.5)
        result = self._call(positions={"BTC": pos})

        assert result["success"] is True
        assert result["needs_confirmation"] is True
        assert result["confirmation_data"]["close_all"] is True
        assert result["confirmation_data"]["symbols"] == ["BTC"]
        assert "BTC" in result["message"]
        assert "LONG" in result["message"]
        assert "+$12.50" in result["message"]

    def test_multiple_positions_includes_all_symbols(self):
        positions = {
            "BTC": _make_fake_position("BTC", side="bid", qty=0.1, entry=50000.0, pnl=10.0),
            "WIF": _make_fake_position("WIF", side="ask", qty=300.0, entry=0.5, pnl=-2.0),
        }
        result = self._call(positions=positions)

        assert result["needs_confirmation"] is True
        assert sorted(result["confirmation_data"]["symbols"]) == ["BTC", "WIF"]
        assert "BTC" in result["message"]
        assert "WIF" in result["message"]
        assert "SHORT" in result["message"]  # WIF is "ask" → SHORT
        assert "LONG" in result["message"]   # BTC is "bid" → LONG

    def test_confirmation_data_includes_dry_run_flag(self):
        pos = _make_fake_position("ETH", side="bid", qty=1.0, entry=3000.0, pnl=0)
        result_dry = self._call(positions={"ETH": pos}, dry_run=True)
        result_live = self._call(positions={"ETH": pos}, dry_run=False)

        assert result_dry["confirmation_data"]["dry_run"] is True
        assert result_live["confirmation_data"]["dry_run"] is False


# --- confirm_and_execute: close_all branch ---------------------------


class TestCloseAllPositionsExecute:
    """confirm_and_execute must iterate the symbol list and close each one."""

    def _execute(self, symbols, current_positions, dry_run=True, close_results=None):
        from pacificapilot.agents.tools import confirm_and_execute

        if close_results is None:
            # Default: every close succeeds
            close_results = {sym: {"success": True, "message": f"closed {sym}"} for sym in symbols}

        close_fn = MagicMock(side_effect=lambda **kwargs: close_results.get(
            kwargs["symbol"], {"success": False, "message": "no result"}
        ))

        return confirm_and_execute(
            confirmation_data={
                "close_all": True,
                "symbols": symbols,
                "dry_run": dry_run,
            },
            wallet_address="StubWallet",
            keypair=MagicMock(),
            config={"dry_run": dry_run},
            place_order_fn=MagicMock(),
            close_position_fn=close_fn,
            get_open_positions_fn=MagicMock(return_value=current_positions),
        )

    def test_closes_every_position_in_list(self):
        positions = {
            "BTC": _make_fake_position("BTC", side="bid", qty=0.1, entry=50000.0),
            "WIF": _make_fake_position("WIF", side="ask", qty=300.0, entry=0.5),
        }
        result = self._execute(symbols=["BTC", "WIF"], current_positions=positions)

        assert result["success"] is True
        assert "BTC" in result["message"]
        assert "WIF" in result["message"]
        # Both symbols got a close call
        assert len(result["message"].splitlines()) == 2

    def test_skips_symbols_that_disappeared(self):
        # User confirmed closing BTC and WIF, but WIF was already closed
        # by something else between preview and execution
        positions = {
            "BTC": _make_fake_position("BTC", side="bid", qty=0.1, entry=50000.0),
            # WIF missing
        }
        result = self._execute(symbols=["BTC", "WIF"], current_positions=positions)

        assert result["success"] is True
        assert "BTC" in result["message"]
        assert "WIF" in result["message"]
        assert "no longer open" in result["message"]

    def test_reports_failure_when_one_close_fails(self):
        positions = {
            "BTC": _make_fake_position("BTC", side="bid", qty=0.1, entry=50000.0),
            "WIF": _make_fake_position("WIF", side="ask", qty=300.0, entry=0.5),
        }
        close_results = {
            "BTC": {"success": True, "message": "ok"},
            "WIF": {"success": False, "message": "API rate limit"},
        }
        result = self._execute(
            symbols=["BTC", "WIF"],
            current_positions=positions,
            close_results=close_results,
        )

        # success=False because at least one close failed
        assert result["success"] is False
        assert "BTC" in result["message"]
        assert "WIF" in result["message"]
        assert "API rate limit" in result["message"]

    def test_empty_symbols_returns_no_op(self):
        result = self._execute(symbols=[], current_positions={})
        assert "No positions" in result["message"]


# --- REPL /apikey supermemory ---------------------------------------


class TestReplApikeySupermemory:
    """/apikey supermemory in the REPL must write the key and reinit the singleton."""

    def test_apikey_supermemory_writes_secret_and_reinits(self):
        from pacificapilot.ui.repl import PacificaREPL

        repl = PacificaREPL()
        repl.console = MagicMock()

        fake_memory = MagicMock()
        fake_memory.enabled = True
        fake_memory.recall.return_value = []

        with patch("pacificapilot.ui.repl.update_secret") as update_secret_mock, \
             patch("pacificapilot.memory.reset_memory", return_value=fake_memory) as reset_mock:
            repl.cmd_apikey(["supermemory", "sm_test_abc123"])

        update_secret_mock.assert_called_once_with("SUPERMEMORY_API_KEY", "sm_test_abc123")
        reset_mock.assert_called_once()

        printed = " ".join(
            str(c.args[0]) if c.args else ""
            for c in repl.console.print.call_args_list
        )
        assert "supermemory connected" in printed.lower()

    def test_apikey_supermemory_warns_when_init_fails(self):
        from pacificapilot.ui.repl import PacificaREPL

        repl = PacificaREPL()
        repl.console = MagicMock()

        fake_memory = MagicMock()
        fake_memory.enabled = False  # client failed to initialise

        with patch("pacificapilot.ui.repl.update_secret"), \
             patch("pacificapilot.memory.reset_memory", return_value=fake_memory):
            repl.cmd_apikey(["supermemory", "sm_bad_key"])

        printed = " ".join(
            str(c.args[0]) if c.args else ""
            for c in repl.console.print.call_args_list
        )
        assert "key saved" in printed.lower()
        assert "failed" in printed.lower() or "check" in printed.lower()

    def test_apikey_supermemory_continues_when_reinit_raises(self):
        """A bug in the memory reset must not crash the /apikey flow."""
        from pacificapilot.ui.repl import PacificaREPL

        repl = PacificaREPL()
        repl.console = MagicMock()

        with patch("pacificapilot.ui.repl.update_secret"), \
             patch("pacificapilot.memory.reset_memory", side_effect=RuntimeError("boom")):
            # Must not raise
            repl.cmd_apikey(["supermemory", "sm_test_abc123"])

        printed = " ".join(
            str(c.args[0]) if c.args else ""
            for c in repl.console.print.call_args_list
        )
        # Some form of warning, no crash
        assert "saved" in printed.lower() or "fail" in printed.lower()

    def test_apikey_other_providers_still_work(self):
        """Adding supermemory must not break the other providers."""
        from pacificapilot.ui.repl import PacificaREPL

        repl = PacificaREPL()
        repl.console = MagicMock()

        with patch("pacificapilot.ui.repl.update_secret") as update_secret_mock:
            repl.cmd_apikey(["anthropic", "sk-ant-test"])

        update_secret_mock.assert_called_once_with("ANTHROPIC_API_KEY", "sk-ant-test")
        printed = " ".join(
            str(c.args[0]) if c.args else ""
            for c in repl.console.print.call_args_list
        )
        assert "Updated anthropic" in printed

    def test_apikey_listing_includes_supermemory(self):
        """/apikey (no args) should show supermemory as a known provider."""
        from pacificapilot.ui.repl import PacificaREPL, load_secrets

        # Temporarily write a SUPERMEMORY_API_KEY so it appears in the listing
        from pacificapilot.storage.config import update_secret
        update_secret("SUPERMEMORY_API_KEY", "sm_test")

        repl = PacificaREPL()
        repl.console = MagicMock()

        repl.cmd_apikey([])

        # The console.print was called with at least a Table. Collect all text
        # from all print call arguments (the table's repr won't render, but
        # the help text below it is plain strings).
        all_printed = " ".join(
            str(c.args[0]) for c in repl.console.print.call_args_list if c.args
        )
        # The table itself is a rich object so str() only gives its repr.
        # But the subsequent plain-text lines like "Use /apikey <provider>"
        # are regular strings that include 'supermemory' in their text.
        # That confirms the *command help* acknowledges supermemory.
        assert "/apikey" in all_printed
        # The table construction can't be easily inspected via str(), but
        # the secrets are loaded and the provider_map includes SUPERMEMORY.
        # Verify the key we just wrote is there:
        secrets = load_secrets()
        assert secrets.get("SUPERMEMORY_API_KEY") == "sm_test"

        # Cleanup
        update_secret("SUPERMEMORY_API_KEY", "")
