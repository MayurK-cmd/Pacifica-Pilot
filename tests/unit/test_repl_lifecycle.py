"""
Unit tests for the REPL lifecycle: /start, /stop, /pause, /resume and
the no-auto-boot of the Loop Agent on `pacifica start`.

The REPL class is exercised by stubbing out the Console (so we can read
printed output) and the LoopAgent class (so we don't actually try to
load a keypair or hit Pacifica).
"""

import threading
import time
from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture
def repl():
    """Build a PacificaREPL with a stubbed Console (silent) and no loop agent."""
    from pacificapilot.ui.repl import PacificaREPL

    r = PacificaREPL()
    # Replace the rich Console with a no-op mock so test output stays clean
    r.console = MagicMock()
    return r


class TestReplCommandsRegistration:
    """The /start and /stop commands must be registered for autocompletion."""

    def test_start_and_stop_listed(self):
        from pacificapilot.ui.repl import COMMANDS, COMMAND_HELP

        assert "/start" in COMMANDS
        assert "/stop" in COMMANDS
        assert "/start" in COMMAND_HELP
        assert "/stop" in COMMAND_HELP
        assert COMMAND_HELP["/start"]  # non-empty description
        assert COMMAND_HELP["/stop"]


class TestStartReplDoesNotAutoBoot:
    """`pacifica start` must only construct the REPL — no LoopAgent."""

    def test_start_repl_has_no_loop_agent_reference(self):
        from pacificapilot.ui.repl import start_repl
        import inspect

        src = inspect.getsource(start_repl)
        # The old behavior imported LoopAgent and spawned a thread here.
        # Both must be gone so the user controls the loop via /start.
        assert "LoopAgent" not in src
        assert "threading" not in src
        assert "Thread" not in src

    def test_constructed_repl_has_no_loop_agent(self, repl):
        """A fresh REPL must not have a loop_agent attribute set."""
        assert not hasattr(repl, "loop_agent") or repl.loop_agent is None


class TestCmdStart:
    """/start boots the Loop Agent in a background daemon thread."""

    def test_start_creates_loop_agent_and_thread(self, repl):
        fake_agent = MagicMock()
        fake_agent.running = False  # LoopAgent.start() will set this to True

        with patch("pacificapilot.agents.loop.LoopAgent", return_value=fake_agent) as cls:
            repl.cmd_start()

        # LoopAgent was instantiated exactly once
        cls.assert_called_once()

        # The REPL now holds a reference to the agent
        assert repl.loop_agent is fake_agent

        # A daemon thread was started, named "LoopAgent"
        assert hasattr(repl, "loop_thread")
        assert isinstance(repl.loop_thread, threading.Thread)
        assert repl.loop_thread.daemon is True
        assert repl.loop_thread.name == "LoopAgent"

        # Wait briefly so the daemon thread has a chance to call agent.start()
        repl.loop_thread.join(timeout=2.0)
        assert fake_agent.start.called

    def test_start_when_already_running_refuses(self, repl):
        """A second /start while the loop is running should be a no-op."""
        existing = MagicMock()
        existing.running = True
        repl.loop_agent = existing

        with patch("pacificapilot.agents.loop.LoopAgent") as cls:
            repl.cmd_start()

        # No new LoopAgent was instantiated, the existing one stays put
        cls.assert_not_called()
        assert repl.loop_agent is existing

    def test_start_prints_confirmation(self, repl):
        """The user must see a confirmation that the loop is running."""
        with patch("pacificapilot.agents.loop.LoopAgent", return_value=MagicMock()):
            repl.cmd_start()

        # The console.print was called at least once with a success indicator
        printed = " ".join(
            str(c.args[0]) if c.args else ""
            for c in repl.console.print.call_args_list
        )
        assert "Loop Agent started" in printed
        assert "/stop" in printed or "/pause" in printed


class TestCmdStop:
    """/stop terminates the running Loop Agent."""

    def test_stop_sets_running_false_and_clears_reference(self, repl):
        running_agent = MagicMock()
        running_agent.running = True
        repl.loop_agent = running_agent

        repl.cmd_stop()

        # The agent's running flag was flipped to False — that's the
        # documented termination signal in LoopAgent._run_loop().
        assert running_agent.running is False
        # And the REPL drops its reference so a follow-up /start boots fresh
        assert repl.loop_agent is None

    def test_stop_when_not_running_prints_hint(self, repl):
        """/stop with no agent running should not raise, just inform the user."""
        # No loop_agent attribute set
        repl.cmd_stop()

        printed = " ".join(
            str(c.args[0]) if c.args else ""
            for c in repl.console.print.call_args_list
        )
        assert "not running" in printed.lower()
        assert "/start" in printed

    def test_stop_after_start_round_trip(self, repl):
        """After /start then /stop, the REPL has no loop_agent reference."""
        with patch("pacificapilot.agents.loop.LoopAgent", return_value=MagicMock()):
            repl.cmd_start()
        # Sanity: agent is now wired in
        assert repl.loop_agent is not None
        # Stop it
        repl.cmd_stop()
        # Reference is cleared
        assert repl.loop_agent is None


class TestCmdPauseAndResume:
    """/pause and /resume keep their soft-toggle semantics."""

    def test_pause_calls_agent_pause(self, repl):
        agent = MagicMock()
        agent.running = True
        repl.loop_agent = agent

        repl.cmd_pause()

        # The REPL delegates to the agent's pause() method
        agent.pause.assert_called_once()

    def test_resume_calls_agent_resume(self, repl):
        agent = MagicMock()
        agent.running = True
        repl.loop_agent = agent

        repl.cmd_resume()

        agent.resume.assert_called_once()

    def test_pause_without_agent_prints_hint(self, repl):
        repl.cmd_pause()
        printed = " ".join(
            str(c.args[0]) if c.args else ""
            for c in repl.console.print.call_args_list
        )
        assert "not running" in printed.lower()
        assert "/start" in printed

    def test_resume_without_agent_prints_hint(self, repl):
        repl.cmd_resume()
        printed = " ".join(
            str(c.args[0]) if c.args else ""
            for c in repl.console.print.call_args_list
        )
        assert "not running" in printed.lower()
        assert "/start" in printed
