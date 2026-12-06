"""Unit tests for pacificapilot.sentiment — CoinGecko community sentiment.

Return shape must match the legacy Elfa-era schema (sentiment_score,
mention_count, trending_score, summary) so prompts/DB writers keep working.
"""

import pytest

from pacificapilot import sentiment as sent


@pytest.fixture(autouse=True)
def _no_network(monkeypatch):
    """Default: both endpoints fail — sentiment must fail soft to neutral."""
    monkeypatch.setattr(sent, "cg_coin", lambda s: None)
    monkeypatch.setattr(sent, "cg_trending_ids", lambda: None)


def _coin(up=72.0, down=28.0, cid="bitcoin"):
    d = {"id": cid, "market_cap_rank": 1}
    if up is not None:
        d["sentiment_votes_up_percentage"] = up
    if down is not None:
        d["sentiment_votes_down_percentage"] = down
    return d


class TestSentimentShape:
    def test_returns_all_schema_keys(self, monkeypatch):
        monkeypatch.setattr(sent, "cg_coin", lambda s: _coin())
        out = sent.get_token_sentiment("BTC")
        assert set(out) == {"sentiment_score", "mention_count", "trending_score", "summary"}
        assert isinstance(out["sentiment_score"], float)
        assert isinstance(out["mention_count"], int)

    def test_score_is_up_percentage_over_100(self, monkeypatch):
        monkeypatch.setattr(sent, "cg_coin", lambda s: _coin(up=72.0, down=28.0))
        out = sent.get_token_sentiment("BTC")
        assert out["sentiment_score"] == 0.72
        assert out["mention_count"] == 100

    def test_bearish_split(self, monkeypatch):
        monkeypatch.setattr(sent, "cg_coin", lambda s: _coin(up=30.0, down=70.0))
        out = sent.get_token_sentiment("ETH")
        assert out["sentiment_score"] == 0.30


class TestTrending:
    def test_trending_token_scores_100(self, monkeypatch):
        monkeypatch.setattr(sent, "cg_coin", lambda s: _coin())
        monkeypatch.setattr(sent, "cg_trending_ids", lambda: ["solana", "bitcoin"])
        out = sent.get_token_sentiment("BTC")
        assert out["trending_score"] == 100.0
        assert "trending" in out["summary"].lower()

    def test_not_trending_scores_0(self, monkeypatch):
        monkeypatch.setattr(sent, "cg_coin", lambda s: _coin())
        monkeypatch.setattr(sent, "cg_trending_ids", lambda: ["dogwifcoin"])
        out = sent.get_token_sentiment("BTC")
        assert out["trending_score"] == 0.0
        assert "trending" not in out["summary"].lower()

    def test_trending_failure_does_not_kill_sentiment(self, monkeypatch):
        def boom():
            raise RuntimeError("429")

        monkeypatch.setattr(sent, "cg_coin", lambda s: _coin())
        monkeypatch.setattr(sent, "cg_trending_ids", boom)
        out = sent.get_token_sentiment("BTC")
        # cg_trending_ids is called with `or []` — exception path must still work
        assert out["sentiment_score"] == 0.72


class TestFailSoft:
    def test_coin_failure_returns_neutral(self):
        out = sent.get_token_sentiment("BTC")
        assert out["sentiment_score"] == 0.5
        assert out["mention_count"] == 0
        assert "unavailable" in out["summary"]

    def test_unmapped_symbol_neutral_without_fetch(self, monkeypatch):
        monkeypatch.setattr(
            sent, "cg_coin",
            lambda s: pytest.fail("should not fetch unmapped symbol"),
        )
        out = sent.get_token_sentiment("PEPE2")
        assert out["sentiment_score"] == 0.5
        assert "mapping" in out["summary"]

    def test_api_key_parameter_ignored(self, monkeypatch):
        monkeypatch.setattr(sent, "cg_coin", lambda s: _coin())
        out = sent.get_token_sentiment("BTC", api_key="legacy-elfa-key")
        assert out["sentiment_score"] == 0.72

    def test_missing_vote_fields_defaults(self, monkeypatch):
        monkeypatch.setattr(sent, "cg_coin", lambda s: {"id": "bitcoin"})
        out = sent.get_token_sentiment("BTC")
        assert out["sentiment_score"] == 0.5
        assert out["mention_count"] == 0


class TestPromptIntegration:
    def test_summary_mentions_coingecko(self, monkeypatch):
        monkeypatch.setattr(sent, "cg_coin", lambda s: _coin())
        out = sent.get_token_sentiment("BTC")
        assert "coingecko" in out["summary"].lower()
        assert "elfa" not in out["summary"].lower()
