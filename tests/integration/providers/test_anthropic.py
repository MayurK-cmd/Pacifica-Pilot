"""
Integration tests for Anthropic provider.

Uses unittest.mock to mock SDK calls directly (responses library doesn't intercept anthropic SDK).
"""

import pytest
from unittest.mock import patch, MagicMock

from pacificapilot.providers.anthropic import AnthropicProvider


@pytest.fixture
def provider():
    """Create an Anthropic provider instance."""
    with patch('pacificapilot.providers.anthropic.anthropic.Anthropic'):
        return AnthropicProvider(api_key="sk-ant-test-key", model="claude-3-5-sonnet-20241022")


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


class TestAnthropicProvider:
    """Tests for Anthropic provider integration."""

    def test_valid_response_parsed_correctly(self, provider, sample_market_data, sample_sentiment_data):
        """Test that a valid Anthropic API response is parsed correctly."""
        # Mock the messages.create response
        mock_response = MagicMock()
        mock_response.content = [MagicMock()]
        mock_response.content[0].text = '{"action": "LONG", "confidence": 0.85, "reasoning": "Strong bullish signals", "size_pct": 0.7}'
        mock_response.usage.input_tokens = 500
        mock_response.usage.output_tokens = 100

        provider.client.messages.create = MagicMock(return_value=mock_response)

        decision = provider.generate_decision(
            symbol="BTC",
            market_data=sample_market_data,
            sentiment_data=sample_sentiment_data,
        )

        assert decision["action"] == "LONG"
        assert decision["confidence"] == 0.85
        assert "bullish" in decision["reasoning"].lower()
        assert decision["size_pct"] == 0.7
        assert "_tokens" in decision
        assert decision["_tokens"]["input"] == 500
        assert decision["_tokens"]["output"] == 100

    def test_malformed_json_handled_gracefully(self, provider, sample_market_data, sample_sentiment_data):
        """Test that malformed JSON responses don't crash."""
        mock_response = MagicMock()
        mock_response.content = [MagicMock()]
        mock_response.content[0].text = "This is not valid JSON {action: LONG}"
        mock_response.usage.input_tokens = 500
        mock_response.usage.output_tokens = 50

        provider.client.messages.create = MagicMock(return_value=mock_response)

        decision = provider.generate_decision(
            symbol="BTC",
            market_data=sample_market_data,
            sentiment_data=sample_sentiment_data,
        )

        # Should return HOLD as fallback, not crash
        assert decision["action"] == "HOLD"
        assert 0.0 <= decision["confidence"] <= 1.0

    def test_api_error_handled(self, provider, sample_market_data, sample_sentiment_data):
        """Test that API errors are handled gracefully."""
        provider.client.messages.create = MagicMock(side_effect=Exception("API Error"))

        decision = provider.generate_decision(
            symbol="BTC",
            market_data=sample_market_data,
            sentiment_data=sample_sentiment_data,
        )

        # Should return HOLD with error info, not crash
        assert decision["action"] == "HOLD"
        assert decision["confidence"] == 0.0
        assert "_error" in decision

    def test_missing_fields_handled(self, provider, sample_market_data, sample_sentiment_data):
        """Test that responses with missing fields are handled."""
        mock_response = MagicMock()
        mock_response.content = [MagicMock()]
        mock_response.content[0].text = '{"action": "LONG", "confidence": 0.75}'
        mock_response.usage.input_tokens = 500
        mock_response.usage.output_tokens = 50

        provider.client.messages.create = MagicMock(return_value=mock_response)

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

        # Claude 3.5 Sonnet: $3/1M input, $15/1M output
        expected = (1000 / 1_000_000) * 3.0 + (200 / 1_000_000) * 15.0
        assert abs(cost - expected) < 0.0001
