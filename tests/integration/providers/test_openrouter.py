"""
Integration tests for OpenRouter provider.

Uses responses library to mock HTTP calls to OpenRouter API.
Tests valid responses, malformed JSON, rate limits, timeouts, missing fields.
"""

import pytest
import responses

from pacificapilot.providers.openrouter import OpenRouterProvider


@pytest.fixture
def provider():
    """Create an OpenRouter provider instance."""
    return OpenRouterProvider(api_key="sk-or-test-key", model="anthropic/claude-3.5-sonnet")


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
    }


@pytest.fixture
def sample_sentiment_data():
    """Sample sentiment data for testing."""
    return {
        "sentiment_score": 0.65,
        "mention_count": 1000,
        "trending_score": 75.0,
    }


class TestOpenRouterProvider:
    """Tests for OpenRouter provider integration."""

    @responses.activate
    def test_valid_response_parsed_correctly(self, provider, sample_market_data, sample_sentiment_data):
        """Test that a valid OpenRouter API response is parsed correctly."""
        responses.add(
            responses.POST,
            "https://openrouter.ai/api/v1/chat/completions",
            json={
                "id": "gen-123",
                "model": "anthropic/claude-3.5-sonnet",
                "object": "chat.completion",
                "created": 1677652288,
                "choices": [
                    {
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "content": '{"action": "LONG", "confidence": 0.85, "reasoning": "Strong bullish signals", "size_pct": 0.7}'
                        },
                        "finish_reason": "stop"
                    }
                ],
                "usage": {"prompt_tokens": 500, "completion_tokens": 100, "total_tokens": 600}
            },
            status=200,
        )

        decision = provider.generate_decision(
            symbol="BTC",
            market_data=sample_market_data,
            sentiment_data=sample_sentiment_data,
        )

        assert decision["action"] == "LONG"
        assert decision["confidence"] == 0.85
        assert "bullish" in decision["reasoning"].lower()
        assert decision["size_pct"] == 0.7

    @responses.activate
    def test_malformed_json_handled_gracefully(self, provider, sample_market_data, sample_sentiment_data):
        """Test that malformed JSON responses don't crash."""
        responses.add(
            responses.POST,
            "https://openrouter.ai/api/v1/chat/completions",
            json={
                "id": "gen-123",
                "model": "anthropic/claude-3.5-sonnet",
                "object": "chat.completion",
                "created": 1677652288,
                "choices": [
                    {
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "content": "This is not valid JSON {action: LONG}"
                        },
                        "finish_reason": "stop"
                    }
                ],
                "usage": {"prompt_tokens": 500, "completion_tokens": 50, "total_tokens": 550}
            },
            status=200,
        )

        decision = provider.generate_decision(
            symbol="BTC",
            market_data=sample_market_data,
            sentiment_data=sample_sentiment_data,
        )

        # Should return HOLD as fallback, not crash
        assert decision["action"] == "HOLD"
        assert 0.0 <= decision["confidence"] <= 1.0

    @responses.activate
    def test_rate_limit_error_handled(self, provider, sample_market_data, sample_sentiment_data):
        """Test that 429 rate limit errors are handled gracefully."""
        responses.add(
            responses.POST,
            "https://openrouter.ai/api/v1/chat/completions",
            json={"error": {"message": "Rate limit exceeded", "code": 429}},
            status=429,
        )

        decision = provider.generate_decision(
            symbol="BTC",
            market_data=sample_market_data,
            sentiment_data=sample_sentiment_data,
        )

        # Should return HOLD with error info, not crash
        assert decision["action"] == "HOLD"
        assert decision["confidence"] == 0.0
        assert "_error" in decision

    @responses.activate
    def test_timeout_handled(self, provider, sample_market_data, sample_sentiment_data):
        """Test that timeouts are handled gracefully."""
        import requests

        responses.add(
            responses.POST,
            "https://openrouter.ai/api/v1/chat/completions",
            body=requests.exceptions.Timeout("Request timed out"),
        )

        decision = provider.generate_decision(
            symbol="BTC",
            market_data=sample_market_data,
            sentiment_data=sample_sentiment_data,
        )

        # Should return HOLD, not crash
        assert decision["action"] == "HOLD"
        assert decision["confidence"] == 0.0

    @responses.activate
    def test_missing_fields_handled(self, provider, sample_market_data, sample_sentiment_data):
        """Test that responses with missing fields are handled."""
        responses.add(
            responses.POST,
            "https://openrouter.ai/api/v1/chat/completions",
            json={
                "id": "gen-123",
                "model": "anthropic/claude-3.5-sonnet",
                "object": "chat.completion",
                "created": 1677652288,
                "choices": [
                    {
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "content": '{"action": "LONG", "confidence": 0.75}'
                        },
                        "finish_reason": "stop"
                    }
                ],
                "usage": {"prompt_tokens": 500, "completion_tokens": 50, "total_tokens": 550}
            },
            status=200,
        )

        decision = provider.generate_decision(
            symbol="BTC",
            market_data=sample_market_data,
            sentiment_data=sample_sentiment_data,
        )

        # Should have defaults for missing fields
        assert decision["action"] == "LONG"
        assert decision["confidence"] == 0.75
        assert "reasoning" in decision
        assert "size_pct" in decision

    def test_estimate_cost(self, provider):
        """Test cost estimation."""
        cost = provider.estimate_cost(prompt_tokens=1000, completion_tokens=200)

        # OpenRouter pricing varies by model, should be > 0
        assert cost > 0
