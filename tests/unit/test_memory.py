"""
Unit tests for the Supermemory memory layer (PilotMemory client).

Covers:
- Valid key: add/recall/context return expected types via mocked HTTP
- Missing key: enabled=False, all methods silently no-op
- API errors: all methods return empty/None, no exceptions raised
- Loop Agent completes a full decision cycle even if memory.add() raises
- Chat Agent system prompt contains the memory context delimiters
- Chat Agent system prompt still works when memory.context() returns ""
"""

import os
import sys
from unittest.mock import MagicMock, patch

import pytest


# --- Helpers ----------------------------------------------------------


class FakeHit:
    """Mimics a single search hit returned by the Supermemory SDK."""

    def __init__(self, content: str):
        self.content = content


class FakeSearchResponse:
    """Mimics a search.execute() response with a .results attribute."""

    def __init__(self, hits):
        self.results = [FakeHit(h) for h in hits]


class FakeAddResponse:
    """Mimics an add() response."""

    def __init__(self):
        self.id = "mem_123"


class FakeProfileResponse:
    """Mimics a profile() response — the SDK returns a ProfileResponse whose
    .profile is a Profile object with .buckets (dict), .dynamic (list), .static (list)."""

    def __init__(self, text: str):
        # Build a fake Profile-like object with the structure the real SDK returns
        self.profile = FakeProfile(
            static=[text],
            dynamic=[f"[2026-07-10] {text}"],
            buckets={"general": [text]},
        )


class FakeProfile:
    """Mimics the SDK's nested Profile object."""

    def __init__(self, static: list, dynamic: list, buckets: dict):
        self.static = static
        self.dynamic = dynamic
        self.buckets = buckets


def _make_fake_client():
    """Build a MagicMock standing in for the Supermemory SDK client."""
    client = MagicMock()
    client.add.return_value = FakeAddResponse()
    client.search.execute.return_value = FakeSearchResponse([
        "Trade closed: LONG BTC PnL=+5.20 USDC",
        "Pattern: BTC funding spike at 2026-07-10T12:00:00",
    ])
    client.profile.return_value = FakeProfileResponse(
        "Past performance: 12 wins, 4 losses, 75% win rate."
    )
    return client


# --- PilotMemory client tests ----------------------------------------


class TestPilotMemory:
    """Tests for pacificapilot.memory.client.PilotMemory."""

    def test_no_key_means_disabled(self, mock_config_dir):
        """No SUPERMEMORY_API_KEY -> enabled=False, methods are no-ops."""
        # Make sure no stale env var leaks in
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("SUPERMEMORY_API_KEY", None)

            # Re-import so the module picks up the cleared env
            from pacificapilot.memory.client import PilotMemory

            m = PilotMemory()
            assert m.enabled is False

            # All methods must be safe no-ops — no exceptions
            assert m.add("anything", "decisions") is None
            assert m.add("", "decisions") is None
            assert m.add("text", "") is None
            assert m.recall("anything") == []
            assert m.recall("") == []
            assert m.context() == ""
            assert m.context(include_profile=False) == ""

    def test_valid_key_enables_client(self, mock_config_dir):
        """With a key, the SDK is constructed and enabled=True."""
        from pacificapilot.memory.client import PilotMemory

        fake = _make_fake_client()
        with patch("supermemory.Supermemory", return_value=fake):
            m = PilotMemory(api_key="sm_test_123")
            assert m.enabled is True

    def test_add_calls_sdk_with_container_tag(self, mock_config_dir):
        """add() forwards content and the container_tag to the SDK."""
        from pacificapilot.memory.client import PilotMemory

        fake = _make_fake_client()
        with patch("supermemory.Supermemory", return_value=fake):
            m = PilotMemory(api_key="sm_test")
            m.add("Decision: LONG BTC", "decisions")
            fake.add.assert_called_once()
            kwargs = fake.add.call_args.kwargs
            assert kwargs["content"] == "Decision: LONG BTC"
            assert kwargs["container_tag"] == "decisions"

    def test_recall_returns_list_of_strings(self, mock_config_dir):
        """recall() returns plain strings, not SDK objects."""
        from pacificapilot.memory.client import PilotMemory

        fake = _make_fake_client()
        with patch("supermemory.Supermemory", return_value=fake):
            m = PilotMemory(api_key="sm_test")
            results = m.recall("last trade", container_tag="decisions", limit=5)
            assert isinstance(results, list)
            assert all(isinstance(r, str) for r in results)
            assert len(results) == 2
            assert "PnL=+5.20" in results[0]

    def test_context_returns_string(self, mock_config_dir):
        """context() returns a string usable in a system prompt."""
        from pacificapilot.memory.client import PilotMemory

        fake = _make_fake_client()
        with patch("supermemory.Supermemory", return_value=fake):
            m = PilotMemory(api_key="sm_test")
            ctx = m.context(include_profile=True)
            assert isinstance(ctx, str)
            assert "Past performance" in ctx

    def test_api_error_on_add_is_silent(self, mock_config_dir):
        """If the SDK raises on add(), it must be swallowed."""
        from pacificapilot.memory.client import PilotMemory

        fake = MagicMock()
        fake.add.side_effect = RuntimeError("network down")
        with patch("supermemory.Supermemory", return_value=fake):
            m = PilotMemory(api_key="sm_test")
            m.add("Decision: SHORT ETH", "decisions")  # must not raise

    def test_api_error_on_recall_returns_empty(self, mock_config_dir):
        """If the SDK raises on search, recall() returns []."""
        from pacificapilot.memory.client import PilotMemory

        fake = MagicMock()
        fake.search.execute.side_effect = RuntimeError("boom")
        with patch("supermemory.Supermemory", return_value=fake):
            m = PilotMemory(api_key="sm_test")
            assert m.recall("query") == []

    def test_api_error_on_context_returns_empty(self, mock_config_dir):
        """If the SDK raises on profile, context() returns ''."""
        from pacificapilot.memory.client import PilotMemory

        fake = MagicMock()
        fake.profile.side_effect = RuntimeError("boom")
        with patch("supermemory.Supermemory", return_value=fake):
            m = PilotMemory(api_key="sm_test")
            assert m.context() == ""

    def test_init_failure_disables_silently(self, mock_config_dir):
        """If Supermemory() constructor throws, the wrapper disables itself."""
        from pacificapilot.memory.client import PilotMemory

        with patch("supermemory.Supermemory", side_effect=ImportError("missing")):
            m = PilotMemory(api_key="sm_test")
            assert m.enabled is False
            # Methods must remain safe
            assert m.add("x", "decisions") is None
            assert m.recall("q") == []
            assert m.context() == ""


# --- Loop Agent memory integration ------------------------------------


class TestLoopAgentMemorySafety:
    """The Loop Agent must keep trading even when memory.add() raises."""

    def test_loop_agent_constructs_with_memory_attribute(self, mock_config_dir):
        """LoopAgent exposes a memory attribute; disabled by default in tests."""
        from pacificapilot.agents.loop import LoopAgent
        from pacificapilot.memory.client import reset_memory

        # Reset the singleton so it picks up the test env (no key)
        reset_memory()
        agent = LoopAgent()
        assert hasattr(agent, "memory")
        # No env var in tests -> memory is disabled
        assert agent.memory.enabled is False

    def test_memory_add_with_unexpected_exception_does_not_break_loop(
        self, mock_config_dir, sample_market_data, sample_sentiment_data
    ):
        """
        Even if memory.add() raises an unexpected exception (not handled inside
        the wrapper), the Loop Agent's per-symbol decision cycle must still
        complete and call record_decision().
        """
        from pacificapilot.agents.loop import LoopAgent

        agent = LoopAgent()

        # Replace the memory attribute with a MagicMock so we can simulate
        # catastrophic failures on every call. This proves the loop's
        # try/except wrappers keep trading working.
        fake_memory = MagicMock()
        fake_memory.enabled = True
        fake_memory.add.side_effect = RuntimeError("catastrophic memory failure")
        fake_memory.recall.side_effect = RuntimeError("catastrophic memory failure")
        fake_memory.context.side_effect = RuntimeError("catastrophic memory failure")
        agent.memory = fake_memory

        # The cycle needs a wallet address — give it a stub keypair
        agent.keypair = MagicMock()
        agent.keypair.pubkey.return_value = "StubWalletPubkey"

        # Stub the heavy dependencies so we can drive a full cycle in-process
        with patch("pacificapilot.agents.loop.get_market_snapshot", return_value=sample_market_data), \
             patch("pacificapilot.agents.loop.get_token_sentiment", return_value=sample_sentiment_data), \
             patch("pacificapilot.agents.loop.get_account_info", return_value={
                 "balance": 1000.0, "available_to_spend": 500.0,
             }), \
             patch("pacificapilot.agents.loop.get_position", return_value=None), \
             patch("pacificapilot.agents.loop.record_decision") as record_decision, \
             patch("pacificapilot.agents.loop.get_provider") as get_provider:

            fake_provider = MagicMock()
            fake_provider.generate_decision.return_value = {
                "action": "HOLD",
                "confidence": 0.4,
                "reasoning": "Mixed signals",
                "size_pct": 0.0,
            }
            get_provider.return_value = fake_provider

            # Run the cycle — must not raise despite memory failures
            agent._process_symbol("BTC")

        # The agent must have still called record_decision — the trade flow is intact
        record_decision.assert_called_once()
        decision_kwargs = record_decision.call_args.kwargs
        assert decision_kwargs["symbol"] == "BTC"
        assert decision_kwargs["action"] == "HOLD"


# --- Chat Agent memory integration ------------------------------------


class TestChatAgentMemoryIntegration:
    """Chat Agent must inject memory context into the system prompt."""

    def _make_memory_mock(self, *, enabled: bool, context: str, recalled=None) -> MagicMock:
        """Build a MagicMock standing in for the PilotMemory attribute."""
        mock = MagicMock()
        mock.enabled = enabled
        mock.context.return_value = context
        mock.recall.return_value = recalled if recalled is not None else []
        mock.add.return_value = None
        return mock

    def test_chat_agent_constructs_with_memory_attribute(self, mock_config_dir):
        from pacificapilot.agents.chat import ChatAgent
        from pacificapilot.memory.client import reset_memory

        # Reset singleton so it picks up the test env (no key)
        reset_memory()
        agent = ChatAgent()
        assert hasattr(agent, "memory")
        assert agent.memory.enabled is False  # no key in test env

    def test_should_recall_detects_trigger_words(self, mock_config_dir):
        from pacificapilot.agents.chat import ChatAgent

        # Should trigger
        for msg in (
            "what happened in the last trade?",
            "Why did you close that position?",
            "Show me my best trade from before",
            "Did you ever trade ETH?",
            "What's the pattern for funding spikes?",
            "Do you remember my last request?",
        ):
            assert ChatAgent._should_recall(msg) is True, f"expected recall for: {msg}"

        # Should NOT trigger
        for msg in (
            "hi there",
            "open a long for BTC",
            "what's the price of ETH?",
        ):
            assert ChatAgent._should_recall(msg) is False, f"unexpected recall for: {msg}"

    def test_extract_preference_cleanly(self, mock_config_dir):
        from pacificapilot.agents.chat import ChatAgent

        # Should extract
        pref = ChatAgent._extract_preference("I prefer to never trade on weekends")
        assert pref is not None
        assert "User preference" in pref
        assert "never trade on weekends" in pref

        # Should not extract
        assert ChatAgent._extract_preference("just chatting, no preferences") is None

    def test_handle_natural_language_injects_memory_context_delimiters(
        self, mock_config_dir
    ):
        """
        When memory.context() returns a non-empty string, the system prompt
        sent to the provider must include the MEMORY CONTEXT delimiters.
        """
        from pacificapilot.agents.chat import ChatAgent

        agent = ChatAgent()
        agent.config["chat_agent_provider"] = "openrouter"
        agent.secrets["OPENROUTER_API_KEY"] = "sk-or-dummy"

        # Replace the real memory with a stub returning a known context string
        agent.memory = self._make_memory_mock(
            enabled=True,
            context="Past trades: 5 wins / 2 losses, +12 USDC.",
        )

        captured = {}

        class FakeProvider:
            def chat_with_tools(self, messages, tools=None, system=None):
                captured["system"] = system
                return {
                    "content": [{"type": "text", "text": "ok"}],
                    "stop_reason": "end_turn",
                    "usage": {"input_tokens": 0, "output_tokens": 0},
                }

        with patch(
            "pacificapilot.providers.get_provider", return_value=FakeProvider()
        ):
            response = agent.handle_natural_language("hello there")

        assert "MEMORY CONTEXT" in captured["system"]
        assert "END MEMORY CONTEXT" in captured["system"]
        assert "Past trades" in captured["system"]
        # The function should return something
        assert response

    def test_handle_natural_language_works_when_context_is_empty(
        self, mock_config_dir
    ):
        """
        When memory.context() returns '' (memory disabled or errored), the
        Chat Agent must still produce a response without errors.
        """
        from pacificapilot.agents.chat import ChatAgent

        agent = ChatAgent()
        agent.config["chat_agent_provider"] = "openrouter"
        agent.secrets["OPENROUTER_API_KEY"] = "sk-or-dummy"

        # Memory disabled
        agent.memory = self._make_memory_mock(enabled=False, context="")

        captured = {}

        class FakeProvider:
            def chat_with_tools(self, messages, tools=None, system=None):
                captured["system"] = system
                return {
                    "content": [{"type": "text", "text": "Hello!"}],
                    "stop_reason": "end_turn",
                    "usage": {"input_tokens": 0, "output_tokens": 0},
                }

        with patch(
            "pacificapilot.providers.get_provider", return_value=FakeProvider()
        ):
            response = agent.handle_natural_language("hello")

        # No memory delimiter block should appear (the words "MEMORY CONTEXT"
        # appear in the system prompt's description of Supermemory, but the
        # actual END delimiter only exists when context is injected)
        assert "END MEMORY CONTEXT" not in captured["system"]
        assert response == "Hello!"

    def test_handle_natural_language_injects_recall_for_trigger_words(
        self, mock_config_dir
    ):
        """
        When the user message contains a trigger word, memory.recall() is
        called and the recalled bullets are prepended to the user message.
        """
        from pacificapilot.agents.chat import ChatAgent

        agent = ChatAgent()
        agent.config["chat_agent_provider"] = "openrouter"
        agent.secrets["OPENROUTER_API_KEY"] = "sk-or-dummy"

        agent.memory = self._make_memory_mock(
            enabled=True,
            context="",
            recalled=[
                "Decision: LONG BTC 2026-07-10",
                "Trade closed: BTC PnL=+5.20",
            ],
        )

        captured = {}

        class FakeProvider:
            def chat_with_tools(self, messages, tools=None, system=None):
                captured["messages"] = messages
                return {
                    "content": [{"type": "text", "text": "ok"}],
                    "stop_reason": "end_turn",
                    "usage": {"input_tokens": 0, "output_tokens": 0},
                }

        with patch(
            "pacificapilot.providers.get_provider", return_value=FakeProvider()
        ):
            agent.handle_natural_language("what happened in the last trade?")

        user_msg = captured["messages"][0]["content"]
        assert "Relevant memories" in user_msg
        assert "Decision: LONG BTC" in user_msg

    def test_handle_natural_language_persists_preferences(
        self, mock_config_dir
    ):
        """
        When the user states a preference (e.g. "I prefer Claude over GPT"),
        memory.add() is called with a 'preferences' container.
        """
        from pacificapilot.agents.chat import ChatAgent

        agent = ChatAgent()
        agent.config["chat_agent_provider"] = "openrouter"
        agent.secrets["OPENROUTER_API_KEY"] = "sk-or-dummy"

        agent.memory = self._make_memory_mock(enabled=True, context="")

        class FakeProvider:
            def chat_with_tools(self, messages, tools=None, system=None):
                return {
                    "content": [{"type": "text", "text": "noted"}],
                    "stop_reason": "end_turn",
                    "usage": {"input_tokens": 0, "output_tokens": 0},
                }

        with patch(
            "pacificapilot.providers.get_provider", return_value=FakeProvider()
        ):
            agent.handle_natural_language(
                "I prefer to never trade SOL, it's too volatile"
            )

        # At least one add() call must have stored a preference
        pref_calls = [
            c for c in agent.memory.add.call_args_list
            if (len(c.args) > 1 and c.args[1] == "preferences")
            or c.kwargs.get("container_tag") == "preferences"
        ]
        assert pref_calls, "expected at least one preferences memory write"
        call = pref_calls[0]
        # content can be positional or in kwargs
        content = call.args[0] if call.args else call.kwargs.get("content", "")
        assert "User preference" in content
