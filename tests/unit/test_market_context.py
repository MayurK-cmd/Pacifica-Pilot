"""Unit tests for CoinGecko market context (get_market_context) + prompt rendering.

Phase 5: extra CoinGecko data (7d/30d change, rank, ATH distance, global
dominance, trending flag) merged into the trading agent's decision prompt.
"""

import pytest

from pacificapilot.core import coingecko as cg
from pacificapilot.providers.base import AIProvider


@pytest.fixture(autouse=True)
def _clean_cache():
    cg.clear_cache()
    yield
    cg.clear_cache()


def _markets_row():
    return [{
        "id": "bitcoin",
        "current_price": 100000.0,
        "price_change_percentage_24h": 1.5,
        "price_change_percentage_7d_in_currency": -3.2,
        "price_change_percentage_30d_in_currency": 12.4,
        "market_cap_rank": 1,
        "total_volume": 4.2e10,
        "ath": 125000.0,
        "ath_change_percentage": -20.0,
    }]


class TestCgMarkets:
    def test_batch_parses_fields(self, monkeypatch):
        monkeypatch.setattr(cg, "_get", lambda *a, **k: _markets_row())
        out = cg.cg_markets(["BTC", "ETH"])
        assert out["BTC"]["change_7d_pct"] == -3.2
        assert out["BTC"]["market_cap_rank"] == 1
        assert out["BTC"]["volume_24h"] == 4.2e10

    def test_unsupported_symbols_only_none(self, monkeypatch):
        monkeypatch.setattr(
            cg, "_get",
            lambda *a, **k: pytest.fail("no ids to fetch"),
        )
        assert cg.cg_markets(["NOPE"]) is None

    def test_failure_returns_none(self, monkeypatch):
        def boom(*a, **k):
            raise RuntimeError("outage")
        monkeypatch.setattr(cg, "_get", boom)
        assert cg.cg_markets(["BTC"]) is None


class TestGetMarketContext:
    def _patch_all(self, monkeypatch, mcap_pct=-2.5, trending=None):
        monkeypatch.setattr(
            cg, "cg_markets", lambda syms: {"BTC": {
                "price": 100000.0, "change_7d_pct": -3.2, "change_30d_pct": 12.4,
                "market_cap_rank": 1, "volume_24h": 4.2e10,
                "ath": 125000.0, "ath_change_pct": -20.0,
            }}
        )
        monkeypatch.setattr(cg, "cg_global", lambda: {
            "total_market_cap": 3.4e12,
            "market_cap_change_24h_pct": mcap_pct,
            "btc_dominance_pct": 54.5,
            "eth_dominance_pct": 16.2,
        })
        monkeypatch.setattr(
            cg, "cg_trending_ids", lambda: trending if trending is not None else ["dogwifcoin"]
        )

    def test_full_context(self, monkeypatch):
        self._patch_all(monkeypatch, mcap_pct=-2.5, trending=["bitcoin"])
        ctx = cg.get_market_context("BTC")
        assert ctx["change_7d_pct"] == -3.2
        assert ctx["market_cap_rank"] == 1
        assert ctx["ath_distance_pct"] == -20.0
        assert ctx["trending"] is True
        assert ctx["global_regime"] == "risk-off"
        assert ctx["btc_dominance_pct"] == 54.5

    def test_risk_on_regime(self, monkeypatch):
        self._patch_all(monkeypatch, mcap_pct=2.0)
        ctx = cg.get_market_context("BTC")
        assert ctx["global_regime"] == "risk-on"
        assert ctx["trending"] is False

    def test_neutral_regime(self, monkeypatch):
        self._patch_all(monkeypatch, mcap_pct=0.2)
        assert cg.get_market_context("BTC")["global_regime"] == "neutral"

    def test_all_failed_returns_none(self, monkeypatch):
        monkeypatch.setattr(cg, "cg_markets", lambda s: None)
        monkeypatch.setattr(cg, "cg_global", lambda: None)
        monkeypatch.setattr(cg, "cg_trending_ids", lambda: None)
        assert cg.get_market_context("BTC") is None

    def test_unmapped_symbol_returns_none(self, monkeypatch):
        monkeypatch.setattr(
            cg, "cg_markets",
            lambda s: pytest.fail("should not fetch unmapped symbol"),
        )
        assert cg.get_market_context("XYZ") is None

    def test_partial_data_still_returns(self, monkeypatch):
        """Global works but markets fails → context still emitted."""
        monkeypatch.setattr(cg, "cg_markets", lambda s: None)
        monkeypatch.setattr(cg, "cg_global", lambda: {
            "total_market_cap": 3.4e12,
            "market_cap_change_24h_pct": 3.0,
            "btc_dominance_pct": 54.5,
            "eth_dominance_pct": 16.2,
        })
        monkeypatch.setattr(cg, "cg_trending_ids", lambda: [])
        ctx = cg.get_market_context("BTC")
        assert ctx["global_regime"] == "risk-on"
        assert "change_7d_pct" not in ctx


class _StubProvider(AIProvider):
    def generate_decision(self, *a, **k):
        return {}

    def estimate_cost(self, a, b):
        return 0.0


class TestPromptRendering:
    def _prompt(self, market_data):
        p = _StubProvider(api_key="x", model="y")
        return p._build_prompt("BTC", market_data, {"sentiment_score": 0.6}, None, 100.0)

    def test_context_section_rendered(self):
        prompt = self._prompt({"mark_price": 100000.0, "market_context": {
            "change_7d_pct": -3.2, "change_30d_pct": 12.4,
            "market_cap_rank": 1, "ath_distance_pct": -20.0,
            "volume_24h": 4.2e10, "trending": True,
            "global_regime": "risk-off", "global_mcap_change_24h_pct": -2.5,
            "btc_dominance_pct": 54.5, "source": "CoinGecko",
        }})
        assert "CoinGecko Market Context" in prompt
        assert "-3.2%" in prompt and "+12.4%" in prompt
        assert "#1" in prompt and "from ATH" in prompt
        assert "TRENDING on CoinGecko" in prompt
        assert "risk-off" in prompt and "BTC dominance 54.5%" in prompt

    def test_no_context_section_when_absent(self):
        prompt = self._prompt({"mark_price": 100000.0})
        assert "CoinGecko Market Context" not in prompt

    def test_sentiment_section_says_coingecko(self):
        prompt = self._prompt({"mark_price": 100000.0})
        assert "Community Sentiment (CoinGecko)" in prompt
        assert "Elfa" not in prompt
