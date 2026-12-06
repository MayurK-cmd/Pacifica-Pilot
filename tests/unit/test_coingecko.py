"""Unit tests for pacificapilot.core.coingecko — the CoinGecko client.

All network access is mocked; these tests verify plumbing: mapping, TTL
cache, parsing, fail-soft behavior, and rate-limit fail-fast.
"""

import time

import pytest

from pacificapilot.core import coingecko as cg


@pytest.fixture(autouse=True)
def _clean_cache():
    cg.clear_cache()
    yield
    cg.clear_cache()


class TestSymbolMapping:
    def test_known_symbols_map_to_coin_ids(self):
        assert cg.COIN_IDS["BTC"] == "bitcoin"
        assert cg.COIN_IDS["SOL"] == "solana"
        assert cg.cg_symbol_supported("BTC") is True

    def test_unknown_symbol_unsupported(self):
        assert cg.cg_symbol_supported("DOGE2") is False
        assert cg.cg_simple_price("DOGE2") is None
        assert cg.cg_coin("DOGE2") is None
        assert cg.cg_market_chart("DOGE2") is None


class TestSimplePrice:
    def test_parses_price_change_volume(self, monkeypatch):
        monkeypatch.setattr(cg, "_get", lambda path, params, timeout=10: {
            "bitcoin": {"usd": 100000.0, "usd_24h_change": 2.5,
                        "usd_24h_vol": 1.2e9, "last_updated_at": 1780000000},
        })
        out = cg.cg_simple_price("BTC")
        assert out["price"] == 100000.0
        assert out["change_24h_pct"] == 2.5
        assert out["volume_24h"] == pytest.approx(1.2e9)

    def test_missing_coin_returns_none(self, monkeypatch):
        monkeypatch.setattr(cg, "_get", lambda path, params, timeout=10: {})
        assert cg.cg_simple_price("BTC") is None

    def test_failure_returns_none(self, monkeypatch):
        def boom(*a, **k):
            raise RuntimeError("network down")
        monkeypatch.setattr(cg, "_get", boom)
        assert cg.cg_simple_price("BTC") is None


class TestTtlCache:
    def test_simple_price_cached_within_ttl(self, monkeypatch):
        calls = {"n": 0}

        def fake_get(*a, **k):
            calls["n"] += 1
            return {"bitcoin": {"usd": 1.0, "usd_24h_change": 0.0, "usd_24h_vol": 0.0}}

        monkeypatch.setattr(cg, "_get", fake_get)
        cg.cg_simple_price("BTC")
        cg.cg_simple_price("BTC")
        assert calls["n"] == 1, "second call within TTL must hit cache"

    def test_cache_expires_after_ttl(self, monkeypatch):
        calls = {"n": 0}

        def fake_get(*a, **k):
            calls["n"] += 1
            return {"bitcoin": {"usd": 1.0, "usd_24h_change": 0.0, "usd_24h_vol": 0.0}}

        monkeypatch.setattr(cg, "_get", fake_get)
        cg.cg_simple_price("BTC")
        # Force expiry
        key = "simple:bitcoin"
        cg._cache[key]["t"] = time.time() - cg._TTL["simple"] - 1
        cg.cg_simple_price("BTC")
        assert calls["n"] == 2

    def test_stale_value_served_on_refresh_failure(self, monkeypatch):
        monkeypatch.setattr(cg, "_get", lambda *a, **k: {
            "bitcoin": {"usd": 42.0, "usd_24h_change": 1.0, "usd_24h_vol": 1.0}})
        assert cg.cg_simple_price("BTC")["price"] == 42.0

        # Expire then fail the refresh — stale value must survive.
        cg._cache["simple:bitcoin"]["t"] = time.time() - cg._TTL["simple"] - 1

        def boom(*a, **k):
            raise RuntimeError("outage")
        monkeypatch.setattr(cg, "_get", boom)
        assert cg.cg_simple_price("BTC")["price"] == 42.0


class TestMarketChart:
    def test_returns_prices_and_volumes(self, monkeypatch):
        monkeypatch.setattr(cg, "_get", lambda *a, **k: {
            "prices": [[1780000000000, 100.0], [1780000060000, 101.0]],
            "total_volumes": [[1780000000000, 500.0], [1780000060000, 520.0]],
        })
        out = cg.cg_market_chart("SOL", days=7)
        assert len(out["prices"]) == 2
        assert out["prices"][0][1] == 100.0

    def test_empty_prices_returns_none(self, monkeypatch):
        monkeypatch.setattr(cg, "_get", lambda *a, **k: {"prices": [], "total_volumes": []})
        assert cg.cg_market_chart("SOL", days=7) is None


class TestCandlesFromChart:
    def _fake_chart(self, symbol, days):
        # 20 hourly points
        return {"prices": [[1780000000000 + i * 3600_000, 100 + i] for i in range(20)],
                "volumes": [[1780000000000 + i * 3600_000, 1000.0] for i in range(20)]}

    def test_builds_candles_with_ohelequalsclose(self, monkeypatch):
        monkeypatch.setattr(cg, "cg_market_chart", self._fake_chart)
        candles = cg.candles_from_chart("BTC", "1h", limit=15)
        assert len(candles) == 15
        c = candles[0]
        assert c["o"] == c["h"] == c["l"] == c["c"]
        assert c["t"] > 0
        assert c["v"] == 1000.0

    def test_unsupported_interval_returns_empty(self, monkeypatch):
        monkeypatch.setattr(cg, "cg_market_chart", self._fake_chart)
        assert cg.candles_from_chart("BTC", "2m", limit=10) == []

    def test_chart_failure_returns_empty(self, monkeypatch):
        monkeypatch.setattr(cg, "cg_market_chart", lambda s, days=7: None)
        assert cg.candles_from_chart("BTC", "1h", limit=10) == []


class TestCoinDetail:
    def test_parses_sentiment_votes(self, monkeypatch):
        monkeypatch.setattr(cg, "_get", lambda *a, **k: {
            "id": "bitcoin",
            "sentiment_votes_up_percentage": 72.0,
            "sentiment_votes_down_percentage": 28.0,
            "market_cap_rank": 1,
        })
        out = cg.cg_coin("BTC")
        assert out["sentiment_votes_up_percentage"] == 72.0
        assert out["market_cap_rank"] == 1

    def test_failure_returns_none(self, monkeypatch):
        def boom(*a, **k):
            raise RuntimeError("429")
        monkeypatch.setattr(cg, "_get", boom)
        assert cg.cg_coin("BTC") is None


class TestTrendingAndGlobal:
    def test_trending_extracts_ids(self, monkeypatch):
        monkeypatch.setattr(cg, "_get", lambda *a, **k: {
            "coins": [{"item": {"id": "solana"}}, {"item": {"id": "dogwifcoin"}},
                      {"nft": {}}]})
        assert cg.cg_trending_ids() == ["solana", "dogwifcoin"]

    def test_trending_failure_returns_none(self, monkeypatch):
        def boom(*a, **k):
            raise RuntimeError("down")
        monkeypatch.setattr(cg, "_get", boom)
        assert cg.cg_trending_ids() is None

    def test_global_parses_dominance(self, monkeypatch):
        monkeypatch.setattr(cg, "_get", lambda *a, **k: {"data": {
            "total_market_cap": {"usd": 3.4e12},
            "market_cap_change_percentage_24h_usd": -1.2,
            "market_cap_percentage": {"btc": 54.5, "eth": 16.2},
        }})
        out = cg.cg_global()
        assert out["total_market_cap"] == pytest.approx(3.4e12)
        assert out["btc_dominance_pct"] == 54.5
        assert out["market_cap_change_24h_pct"] == -1.2


class TestHeaders:
    def test_no_key_yields_no_header(self, monkeypatch):
        monkeypatch.delenv("COINGECKO_API_KEY", raising=False)
        monkeypatch.setattr(cg, "load_secrets", lambda: {})
        assert cg._headers() == {}

    def test_demo_key_header(self, monkeypatch):
        monkeypatch.setenv("COINGECKO_API_KEY", "demo-123")
        monkeypatch.delenv("COINGECKO_PRO", raising=False)
        monkeypatch.setattr(cg, "load_secrets", lambda: {})
        assert cg._headers() == {"x-cg-demo-api-key": "demo-123"}

    def test_pro_key_header(self, monkeypatch):
        monkeypatch.setenv("COINGECKO_API_KEY", "pro-123")
        monkeypatch.setenv("COINGECKO_PRO", "true")
        monkeypatch.setattr(cg, "load_secrets", lambda: {})
        assert cg._headers() == {"x-cg-pro-api-key": "pro-123"}

    def test_secret_env_fallback(self, monkeypatch):
        monkeypatch.delenv("COINGECKO_API_KEY", raising=False)
        monkeypatch.delenv("COINGECKO_PRO", raising=False)
        monkeypatch.setattr(cg, "load_secrets", lambda: {"COINGECKO_API_KEY": "from-secrets"})
        assert cg._headers() == {"x-cg-demo-api-key": "from-secrets"}
