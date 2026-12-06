"""
Unit tests for base provider parsing logic.

Tests JSON parsing, decision validation, malformed responses.
"""

import pytest

from pacificapilot.providers.base import parse_decision_response


class TestParseDecisionResponse:
    """Tests for parsing AI provider responses."""

    def test_parse_valid_json(self):
        response = """
{
  "action": "LONG",
  "confidence": 0.75,
  "reasoning": "Strong uptrend with bullish indicators",
  "size_pct": 0.6
}
"""
        decision = parse_decision_response(response)
        assert decision["action"] == "LONG"
        assert decision["confidence"] == 0.75
        assert decision["size_pct"] == 0.6
        assert "uptrend" in decision["reasoning"]

    def test_parse_json_with_markdown_code_block(self):
        response = """
Here's my analysis:

```json
{
  "action": "SHORT",
  "confidence": 0.80,
  "reasoning": "Overbought conditions",
  "size_pct": 0.7
}
```
"""
        decision = parse_decision_response(response)
        assert decision["action"] == "SHORT"
        assert decision["confidence"] == 0.80

    def test_parse_malformed_json_extracts_fields(self):
        response = """
Some text before...
"action": "HOLD",
"confidence": 0.55,
"reasoning": "Mixed signals",
"size_pct": 0.5
Some text after...
"""
        decision = parse_decision_response(response)
        assert decision["action"] == "HOLD"
        assert decision["confidence"] == 0.55

    def test_parse_missing_action_defaults_to_hold(self):
        response = """
{
  "confidence": 0.60,
  "reasoning": "Unclear market"
}
"""
        decision = parse_decision_response(response)
        assert decision["action"] == "HOLD"

    def test_parse_invalid_action_defaults_to_hold(self):
        response = """
{
  "action": "BUY",
  "confidence": 0.70,
  "reasoning": "Test"
}
"""
        decision = parse_decision_response(response)
        assert decision["action"] == "HOLD"

    def test_parse_confidence_out_of_range_clamped(self):
        response = """
{
  "action": "LONG",
  "confidence": 1.5,
  "reasoning": "Test"
}
"""
        decision = parse_decision_response(response)
        assert decision["confidence"] == 1.0  # Clamped to max

        response2 = """
{
  "action": "LONG",
  "confidence": -0.2,
  "reasoning": "Test"
}
"""
        decision2 = parse_decision_response(response2)
        assert decision2["confidence"] == 0.0  # Clamped to min

    def test_parse_missing_reasoning(self):
        response = """
{
  "action": "LONG",
  "confidence": 0.70
}
"""
        decision = parse_decision_response(response)
        assert "reasoning" in decision
        assert decision["reasoning"] != ""

    def test_parse_size_pct_out_of_range_clamped(self):
        response = """
{
  "action": "LONG",
  "confidence": 0.75,
  "reasoning": "Test",
  "size_pct": 2.0
}
"""
        decision = parse_decision_response(response)
        assert decision["size_pct"] == 1.0  # Clamped to max

    def test_parse_completely_invalid_json(self):
        response = "This is not JSON at all!"

        decision = parse_decision_response(response)
        # Should not crash, returns default HOLD
        assert decision["action"] == "HOLD"
        assert 0.0 <= decision["confidence"] <= 1.0
