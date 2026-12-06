"""Unit tests for HistoricalData.load_from_coingecko (backtest history loading).

Network mocked — verifies OHLC merge with volume, close-only fallback,
window filtering, sorting, and fail-soft when CoinGecko returns nothing.
"""

import pytest

from pacificapilot.core.backtest import HistoricalData, load_historical_data, _nearest_volume


def _make(symbol="BTC", start=1_780_000_000, end=1_780_086_400):
    return HistoricalData(symbol=symbol, interval="1h", start_time=start, end_time=end)


class TestOhlcPath:
    def test_true_ohlc_with_volume_merge(self, monkeypatch):
        start, end = 1_780_000_000, 1_780_086_400
        monkeypatch.setattr(
            "pacificapilot.core.coingecko.cg_ohlc_range",
            lambda s, a, b: [
                [start * 1000, 100.0, 110.0, 95.0, 105.0],
                [(start + 3600) * 1000, 105.0, 112.0, 104.0, 111.0],
            ],
        )
        monkeypatch.setattr(
            "pacificapilot.core.coingecko.cg_market_chart_range",
            lambda s, a, b: {
                "prices": [[start * 1000, 100.0]],
                "volumes": [[start * 1000, 5000.0], [(start + 3600) * 1000, 7000.0]],
            },
        )
        data = _make(start=start, end=end)
        assert data.load_from_coingecko() is True
        assert len(data.candles) == 2
        c = data.candles[0]
        assert c["open"] == 100.0 and c["high"] == 110.0 and c["low"] == 95.0
        assert c["volume"] == 5000.0
        assert data.candles[1]["timestamp"] == start + 3600

    def test_rows_outside_window_filtered(self, monkeypatch):
        start, end = 1_780_000_000, 1_780_086_400
        monkeypatch.setattr(
            "pacificapilot.core.coingecko.cg_ohlc_range",
            lambda s, a, b: [
                [(start - 7200) * 1000, 1, 1, 1, 1],   # before window
                [(start + 100) * 1000, 2, 2, 2, 2],     # inside
                [(end + 7200) * 1000, 3, 3, 3, 3],      # after window
            ],
        )
        monkeypatch.setattr(
            "pacificapilot.core.coingecko.cg_market_chart_range",
            lambda s, a, b: None,
        )
        data = _make(start=start, end=end)
        assert data.load_from_coingecko() is True
        assert len(data.candles) == 1
        assert data.candles[0]["close"] == 2

    def test_sorted_by_timestamp(self, monkeypatch):
        start, end = 1_780_000_000, 1_780_086_400
        monkeypatch.setattr(
            "pacificapilot.core.coingecko.cg_ohlc_range",
            lambda s, a, b: [
                [(start + 7200) * 1000, 1, 1, 1, 1],
                [start * 1000, 2, 2, 2, 2],
            ],
        )
        monkeypatch.setattr(
            "pacificapilot.core.coingecko.cg_market_chart_range",
            lambda s, a, b: None,
        )
        data = _make(start=start, end=end)
        data.load_from_coingecko()
        ts = [c["timestamp"] for c in data.candles]
        assert ts == sorted(ts)


class TestCloseOnlyFallback:
    def test_market_chart_used_when_ohlc_gated(self, monkeypatch):
        start, end = 1_780_000_000, 1_780_086_400
        monkeypatch.setattr(
            "pacificapilot.core.coingecko.cg_ohlc_range",
            lambda s, a, b: None,   # Demo plan: ohlc/range gated
        )
        monkeypatch.setattr(
            "pacificapilot.core.coingecko.cg_market_chart_range",
            lambda s, a, b: {
                "prices": [[start * 1000, 100.0], [(start + 3600) * 1000, 101.5]],
                "volumes": [[start * 1000, 1234.0]],
            },
        )
        data = _make(start=start, end=end)
        assert data.load_from_coingecko() is True
        c = data.candles[0]
        assert c["open"] == c["high"] == c["low"] == c["close"] == 100.0
        assert c["volume"] == 1234.0

    def test_ohlc_exception_falls_back(self, monkeypatch):
        start, end = 1_780_000_000, 1_780_086_400

        def boom(s, a, b):
            raise RuntimeError("429")

        monkeypatch.setattr("pacificapilot.core.coingecko.cg_ohlc_range", boom)
        monkeypatch.setattr(
            "pacificapilot.core.coingecko.cg_market_chart_range",
            lambda s, a, b: {"prices": [[start * 1000, 42.0]], "volumes": []},
        )
        data = _make(start=start, end=end)
        assert data.load_from_coingecko() is True
        assert data.candles[0]["close"] == 42.0


class TestFailureModes:
    def test_both_sources_empty_returns_false(self, monkeypatch):
        monkeypatch.setattr("pacificapilot.core.coingecko.cg_ohlc_range", lambda s, a, b: None)
        monkeypatch.setattr(
            "pacificapilot.core.coingecko.cg_market_chart_range", lambda s, a, b: None
        )
        assert _make().load_from_coingecko() is False

    def test_unsupported_symbol_returns_false(self, monkeypatch):
        # No network calls should happen for unmapped symbols
        monkeypatch.setattr(
            "pacificapilot.core.coingecko.cg_ohlc_range",
            lambda s, a, b: pytest.fail("should not fetch unknown symbol"),
        )
        assert _make(symbol="NOPE").load_from_coingecko() is False

    def test_legacy_alias_still_works(self, monkeypatch):
        start, end = 1_780_000_000, 1_780_086_400
        monkeypatch.setattr(
            "pacificapilot.core.coingecko.cg_ohlc_range",
            lambda s, a, b: [[start * 1000, 1, 1, 1, 1]],
        )
        monkeypatch.setattr(
            "pacificapilot.core.coingecko.cg_market_chart_range", lambda s, a, b: None
        )
        data = _make(start=start, end=end)
        assert data.load_from_binance() is True  # legacy alias

    def test_load_historical_data_uses_coingecko(self, monkeypatch):
        start_holder = {}

        def fake_load(self):
            start_holder["called"] = True
            self.candles.append({"timestamp": 1, "open": 1, "high": 1,
                                 "low": 1, "close": 1, "volume": 1})
            return True

        monkeypatch.setattr(HistoricalData, "load_from_coingecko", fake_load)
        out = load_historical_data("BTC", days_back=2, interval="1h")
        assert out is not None and start_holder["called"]


class TestNearestVolume:
    def test_exact_match(self):
        assert _nearest_volume({100: 5.0}, 100) == 5.0

    def test_within_hour(self):
        assert _nearest_volume({100: 5.0}, 3600 + 100) == 5.0

    def test_beyond_tolerance_is_zero(self):
        assert _nearest_volume({100: 5.0}, 100_000) == 0.0

    def test_empty_volumes(self):
        assert _nearest_volume({}, 100) == 0.0
