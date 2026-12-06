"""
Integration tests for OpenAI provider.

Uses unittest.mock to mock SDK calls directly (responses library doesn't intercept openai SDK).
"""

import pytest
from unittest.mock import patch, MagicMock

from pacificapilot.providers.openai import OpenAIProvider


@pytest.fixture
def provider():
    """Create an OpenAI provider instance."""
    with patch('pacificapilot.providers.openai.openai.OpenAI'):
        return OpenAIProvider(api_key="sk-test-key", model="gpt-4o")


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


class TestOpenAIProvider:
    """Tests for OpenAI provider integration."""

    def test_valid_response_parsed_correctly(self, provider, sample_market_data, sample_sentiment_data):
        """Test that a valid OpenAI API response is parsed correctly."""
        # Mock the completion response
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = '{"action": "LONG", "confidence": 0.85, "reasoning": "Strong bullish signals", "size_pct": 0.7}'
        mock_response.usage.prompt_tokens = 500
        mock_response.usage.completion_tokens = 100

        provider.client.chat.completions.create = MagicMock(return_value=mock_response)

        decision = provider.generate_decision(
            symbol="BTC",
            market_data=sample_market_data,
            sentiment_data=sample_sentiment_data,
        )

        assert decision["action"] == "LONG"
        assert decision["confidence"] == 0.85
        assert "bullish" in decision["reasoning"].lower()
        assert decision["size_pct"] == 0.7

    def test_malformed_json_handled_gracefully(self, provider, sample_market_data, sample_sentiment_data):
        """Test that malformed JSON responses don't crash."""
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "This is not valid JSON {action: LONG}"
        mock_response.usage.prompt_tokens = 500
        mock_response.usage.completion_tokens = 50

        provider.client.chat.completions.create = MagicMock(return_value=mock_response)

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
        provider.client.chat.completions.create = MagicMock(side_effect=Exception("API Error"))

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
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = '{"action": "LONG", "confidence": 0.75}'
        mock_response.usage.prompt_tokens = 500
        mock_response.usage.completion_tokens = 50

        provider.client.chat.completions.create = MagicMock(return_value=mock_response)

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

        # GPT-4o pricing: check it's > 0
        assert cost > 0
