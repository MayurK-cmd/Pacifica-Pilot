"""Unit tests for the use_binance_fallback → use_coingecko_fallback config migration."""

import json

from pacificapilot.storage import config as cfg


def _write(tmp_path, data):
    p = tmp_path / "config.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    return p


class TestLegacyKeyMigration:
    def test_legacy_key_migrates_to_new_key(self, tmp_path, monkeypatch):
        path = _write(tmp_path, {"symbols": ["BTC"], "use_binance_fallback": False})
        monkeypatch.setattr(cfg, "get_config_path", lambda: path)
        loaded = cfg.load_config()
        assert loaded["use_coingecko_fallback"] is False
        assert "use_binance_fallback" not in loaded

    def test_new_key_wins_over_legacy(self, tmp_path, monkeypatch):
        path = _write(tmp_path, {
            "use_binance_fallback": False,
            "use_coingecko_fallback": True,
        })
        monkeypatch.setattr(cfg, "get_config_path", lambda: path)
        assert cfg.load_config()["use_coingecko_fallback"] is True

    def test_default_when_no_config_file(self, monkeypatch, tmp_path):
        monkeypatch.setattr(cfg, "get_config_path", lambda: tmp_path / "missing.json")
        loaded = cfg.load_config()
        assert loaded["use_coingecko_fallback"] is True

    def test_validate_accepts_new_key(self):
        ok, msg = cfg.validate_config(cfg.DEFAULT_CONFIG.copy())
        assert ok, msg
