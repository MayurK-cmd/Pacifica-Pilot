"""
Regression tests for Pacifica API v2 proof-check fixes.

Covers:
  1. Mode-aware base URL (testnet vs mainnet).
  2. Limit orders via POST /orders/create with the signed envelope.
  3. Funding history uses `account` param + cursor pagination.
  4. History shapes: balance/history client-side time filter,
     trade side-enum mapping, /portfolio preferred for equity.
  5. Real fill price via GET /orders/history.

All HTTP is mocked with `responses` — no network, no keys.
"""

import json

import pytest
import responses as responses_lib
from solders.keypair import Keypair

from pacificapilot.core import pacifica_api, trading
from pacificapilot.core.urls import (
    PACIFICA_MAINNET_URL,
    PACIFICA_TESTNET_URL,
    get_base_url,
)


@pytest.fixture
def keypair():
    return Keypair()


@pytest.fixture
def market_info(monkeypatch):
    monkeypatch.setattr(
        trading,
        "_get_market_info",
        lambda symbol: {"lot_size": 0.001, "tick_size": 0.1, "min_order_size": 10.0},
    )


class TestBaseUrl:
    def test_explicit_testnet(self):
        assert get_base_url("testnet") == PACIFICA_TESTNET_URL
        assert "test-api.pacifica.fi" in get_base_url("testnet")

    def test_explicit_mainnet(self):
        assert get_base_url("mainnet") == PACIFICA_MAINNET_URL
        assert get_base_url("mainnet") == "https://api.pacifica.fi/api/v1"

    def test_unknown_mode_falls_back_to_testnet(self):
        assert get_base_url("bogus") == PACIFICA_TESTNET_URL

    def test_follows_config_mode(self):
        # conftest points config at a temp dir (default testnet)
        from pacificapilot.storage import load_config, update_config

        assert get_base_url() == PACIFICA_TESTNET_URL
        update_config({"mode": "mainnet"})
        assert load_config()["mode"] == "mainnet"
        assert get_base_url() == PACIFICA_MAINNET_URL


class TestLimitOrders:
    @responses_lib.activate
    def test_limit_order_envelope(self, keypair, market_info):
        responses_lib.add(
            responses_lib.POST,
            f"{PACIFICA_TESTNET_URL}/orders/create",
            json={"order_id": 4242},
            status=200,
        )
        result = trading.place_limit_order(
            symbol="BTC",
            side="bid",
            usdc_size=100.0,
            limit_price=90000.0,
            keypair=keypair,
            agent_keypair=keypair,
            dry_run=False,
        )
        assert result["success"] is True
        assert result["order_id"] == "4242"

        req = responses_lib.calls[0].request
        assert req.url == f"{PACIFICA_TESTNET_URL}/orders/create"
        # No legacy auth scheme
        assert "PF-SIGNATURE" not in req.headers
        assert "PF-PUBLIC-KEY" not in req.headers
        body = json.loads(req.body)
        # Documented flat envelope
        for field in ("account", "signature", "timestamp", "symbol", "price",
                      "amount", "side", "tif", "reduce_only", "client_order_id"):
            assert field in body, f"missing {field}"
        assert body["price"] == "90000.0"
        assert body["tif"] == "GTC"
        # No legacy fields
        assert "quantity" not in body
        assert "order_type" not in body
        assert "time_in_force" not in body

    def test_limit_order_rejects_fok_without_http(self, keypair, market_info):
        result = trading.place_limit_order(
            symbol="BTC", side="bid", usdc_size=100.0, limit_price=90000.0,
            keypair=keypair, agent_keypair=keypair, dry_run=False,
            time_in_force="FOK",
        )
        assert result["success"] is False
        assert "GTC" in result["message"]

    def test_place_order_limit_requires_price(self, keypair, market_info):
        result = trading.place_order(
            symbol="BTC", side="bid", usdc_size=100.0, keypair=keypair,
            agent_keypair=keypair, mark_price=95000.0,
            order_type="limit", dry_run=False,
        )
        assert result["success"] is False
        assert "limit_price" in result["message"]

    @responses_lib.activate
    def test_place_order_limit_branch(self, keypair, market_info):
        responses_lib.add(
            responses_lib.POST,
            f"{PACIFICA_TESTNET_URL}/orders/create",
            json={"order_id": 777},
            status=200,
        )
        responses_lib.add(
            responses_lib.GET,
            f"{PACIFICA_TESTNET_URL}/orders/history",
            json={"success": True, "data": [], "has_more": False},
            status=200,
        )
        result = trading.place_order(
            symbol="BTC", side="ask", usdc_size=100.0, keypair=keypair,
            agent_keypair=keypair, mark_price=95000.0,
            order_type="limit", dry_run=False, limit_price=96000.0,
        )
        assert result["success"] is True
        posted = [c for c in responses_lib.calls if c.request.method == "POST"]
        assert len(posted) == 1
        assert posted[0].request.url == f"{PACIFICA_TESTNET_URL}/orders/create"


class TestFundingHistory:
    @responses_lib.activate
    def test_uses_account_param_and_paginates(self):
        responses_lib.add(
            responses_lib.GET,
            f"{PACIFICA_TESTNET_URL}/funding/history",
            json={
                "success": True,
                "data": [{"symbol": "BTC", "payout": "1.5", "rate": "0.0001"}],
                "next_cursor": "abc",
                "has_more": True,
            },
            status=200,
        )
        responses_lib.add(
            responses_lib.GET,
            f"{PACIFICA_TESTNET_URL}/funding/history",
            json={
                "success": True,
                "data": [{"symbol": "ETH", "payout": "0.5", "rate": "0.0001"}],
                "has_more": False,
            },
            status=200,
        )
        out = pacifica_api.get_funding_history("WALLET123", limit=10)
        assert out is not None and len(out) == 2
        for call in responses_lib.calls:
            assert "account=WALLET123" in call.request.url
            assert "wallet=" not in call.request.url


class TestHistoryShapes:
    def test_trade_side_mapping(self):
        m = pacifica_api.TRADE_SIDE_TO_DIRECTION
        assert m["open_long"] == "LONG"
        assert m["close_long"] == "LONG"
        assert m["open_short"] == "SHORT"
        assert m["close_short"] == "SHORT"

    @responses_lib.activate
    def test_balance_history_filters_time_range_locally(self):
        import time
        now_ms = int(time.time() * 1000)
        old_ms = now_ms - 30 * 86_400_000
        responses_lib.add(
            responses_lib.GET,
            f"{PACIFICA_TESTNET_URL}/account/balance/history",
            json={
                "success": True,
                "data": [
                    {"balance": "1000", "pending_balance": "0", "event_type": "deposit", "created_at": old_ms},
                    {"balance": "1100", "pending_balance": "0", "event_type": "trade", "created_at": now_ms},
                ],
                "has_more": False,
            },
            status=200,
        )
        out = pacifica_api.get_account_balance_history("WALLET123", time_range="1d")
        assert out is not None
        assert len(out["data"]) == 1
        assert out["data"][0]["balance"] == "1100"
        # No time_range sent to the server (endpoint ignores it)
        assert "time_range" not in responses_lib.calls[0].request.url

    @responses_lib.activate
    def test_equity_prefers_portfolio_endpoint(self):
        responses_lib.add(
            responses_lib.GET,
            f"{PACIFICA_TESTNET_URL}/portfolio",
            json={
                "success": True,
                "data": [
                    {"account_equity": "1000", "pnl": "0", "timestamp": 1},
                    {"account_equity": "1100", "pnl": "100", "timestamp": 2},
                ],
            },
            status=200,
        )
        out = pacifica_api.get_account_equity_history("WALLET123", time_range="7d")
        assert out is not None
        assert out["summary"]["total_pnl"] == 100.0
        assert len(out["equity_history"]) == 2


class TestOrderFill:
    @responses_lib.activate
    def test_fill_lookup_returns_vwap(self):
        responses_lib.add(
            responses_lib.GET,
            f"{PACIFICA_TESTNET_URL}/orders/history",
            json={
                "success": True,
                "data": [{
                    "order_id": 999,
                    "client_order_id": "cid-1",
                    "symbol": "BTC",
                    "average_filled_price": "95123.5",
                    "filled_amount": "0.001",
                    "order_status": "filled",
                    "order_type": "market",
                }],
                "has_more": False,
            },
            status=200,
        )
        fill = trading.get_order_fill("WALLET123", order_id="999", symbol="BTC",
                                      attempts=1, wait_secs=0)
        assert fill["found"] is True
        assert fill["average_filled_price"] == 95123.5
        assert fill["order_status"] == "filled"

    def test_tpsl_requires_a_leg(self, keypair):
        result = trading.set_position_tpsl(
            symbol="BTC", side="bid", keypair=keypair, dry_run=False,
        )
        assert result["success"] is False

    @responses_lib.activate
    def test_tpsl_envelope(self, keypair):
        responses_lib.add(
            responses_lib.POST,
            f"{PACIFICA_TESTNET_URL}/positions/tpsl",
            json={"success": True},
            status=200,
        )
        result = trading.set_position_tpsl(
            symbol="BTC", side="bid", keypair=keypair,
            take_profit_price=55000.0, stop_loss_price=48000.0, dry_run=False,
        )
        assert result["success"] is True
        body = json.loads(responses_lib.calls[0].request.body)
        assert body["take_profit"]["stop_price"] == "55000.0"
        assert body["stop_loss"]["stop_price"] == "48000.0"
        assert body["side"] == "bid"

    @responses_lib.activate
    def test_stop_order_envelope(self, keypair):
        responses_lib.add(
            responses_lib.POST,
            f"{PACIFICA_TESTNET_URL}/orders/stop/create",
            json={"order_id": 31337},
            status=200,
        )
        result = trading.create_stop_order(
            symbol="ETH", side="ask", keypair=keypair, stop_price=3000.0,
            dry_run=False,
        )
        assert result["success"] is True
        assert result["order_id"] == "31337"
        body = json.loads(responses_lib.calls[0].request.body)
        assert body["stop_order"]["stop_price"] == "3000.0"
        assert "limit_price" not in body["stop_order"]

    def test_cancel_needs_exactly_one_id(self, keypair):
        both = trading.cancel_order(symbol="BTC", keypair=keypair, order_id=1, client_order_id="x", dry_run=False)
        assert both["success"] is False
        neither = trading.cancel_order(symbol="BTC", keypair=keypair, dry_run=False)
        assert neither["success"] is False

    @responses_lib.activate
    def test_cancel_all_envelope(self, keypair):
        responses_lib.add(
            responses_lib.POST,
            f"{PACIFICA_TESTNET_URL}/orders/cancel_all",
            json={"cancelled_count": 3},
            status=200,
        )
        result = trading.cancel_all_orders(keypair=keypair, dry_run=False)
        assert result["success"] is True
        assert result["cancelled_count"] == 3
        body = json.loads(responses_lib.calls[0].request.body)
        assert body["all_symbols"] is True
        assert body["exclude_reduce_only"] is False

    @responses_lib.activate
    def test_edit_order_envelope(self, keypair):
        responses_lib.add(
            responses_lib.POST,
            f"{PACIFICA_TESTNET_URL}/orders/edit",
            json={"order_id": 999},
            status=200,
        )
        result = trading.edit_order(
            symbol="BTC", keypair=keypair, price=90000.0, amount=0.01,
            order_id=111, dry_run=False,
        )
        assert result["success"] is True
        assert result["order_id"] == "999"
        body = json.loads(responses_lib.calls[0].request.body)
        assert body["order_id"] == 111
        assert body["price"] == "90000.0"

    def test_leverage_enforces_max(self, keypair, monkeypatch):
        monkeypatch.setattr(
            trading, "_get_market_info",
            lambda symbol: {"lot_size": 0.001, "tick_size": 0.1, "min_order_size": 10.0, "max_leverage": 20},
        )
        result = trading.update_leverage("BTC", 50, keypair, dry_run=False)
        assert result["success"] is False
        assert "20x" in result["message"]

    @responses_lib.activate
    def test_leverage_posts(self, keypair, monkeypatch):
        monkeypatch.setattr(
            trading, "_get_market_info",
            lambda symbol: {"lot_size": 0.001, "tick_size": 0.1, "min_order_size": 10.0, "max_leverage": 50},
        )
        responses_lib.add(
            responses_lib.POST,
            f"{PACIFICA_TESTNET_URL}/account/leverage",
            json={"success": True},
            status=200,
        )
        result = trading.update_leverage("BTC", 10, keypair, dry_run=False)
        assert result["success"] is True
        body = json.loads(responses_lib.calls[0].request.body)
        assert body == {"symbol": "BTC", "leverage": 10} or (body["symbol"] == "BTC" and body["leverage"] == 10)


class TestKlinesAndHistory:
    @responses_lib.activate
    def test_pacifica_klines_parsed(self):
        responses_lib.add(
            responses_lib.GET,
            f"{PACIFICA_TESTNET_URL}/kline",
            json={"success": True, "data": [
                {"t": 1, "o": "100", "h": "110", "l": "90", "c": "105", "v": "5"},
                {"t": 2, "o": "105", "h": "115", "l": "95", "c": "110", "v": "6"},
            ]},
            status=200,
        )
        from pacificapilot.core import fetch_pacifica_klines

        candles = fetch_pacifica_klines("BTC", "1h", limit=10)
        assert candles is not None and len(candles) == 2
        assert candles[0]["c"] == 105.0

    @responses_lib.activate
    def test_closed_positions_pair_fifo(self):
        responses_lib.add(
            responses_lib.GET,
            f"{PACIFICA_TESTNET_URL}/trades/history",
            json={"success": True, "data": [
                {"symbol": "BTC", "side": "open_long", "amount": "0.1", "entry_price": "90000", "price": "90000", "pnl": "0", "created_at": 1000},
                {"symbol": "BTC", "side": "close_long", "amount": "0.1", "entry_price": "95000", "price": "95100", "pnl": "500", "created_at": 2000},
            ], "has_more": False},
            status=200,
        )
        closed = pacifica_api.get_closed_positions("WALLET123")
        assert len(closed) == 1
        assert closed[0]["side"] == "LONG"
        assert closed[0]["realized_pnl"] == 500.0
        assert closed[0]["exit_price"] == 95000.0

    def test_ws_url_follows_mode(self):
        from pacificapilot.core import wsfeed

        assert wsfeed._ws_url("testnet") == "wss://test-ws.pacifica.fi/ws"
        assert wsfeed._ws_url("mainnet") == "wss://ws.pacifica.fi/ws"

    @responses_lib.activate
    def test_open_orders_listed(self):
        responses_lib.add(
            responses_lib.GET,
            f"{PACIFICA_TESTNET_URL}/orders",
            json={"success": True, "data": [
                {"order_id": 1, "symbol": "BTC", "side": "bid", "price": "80000", "order_type": "limit"},
            ]},
            status=200,
        )
        orders = trading.get_open_orders("WALLET123")
        assert len(orders) == 1 and orders[0]["symbol"] == "BTC"

    @responses_lib.activate
    def test_market_order_reports_real_fill(self, keypair, market_info):
        responses_lib.add(
            responses_lib.POST,
            f"{PACIFICA_TESTNET_URL}/orders/create_market",
            json={"order_id": 555},
            status=200,
        )
        responses_lib.add(
            responses_lib.GET,
            f"{PACIFICA_TESTNET_URL}/orders/history",
            json={
                "success": True,
                "data": [{
                    "order_id": 555,
                    "client_order_id": "x",
                    "symbol": "BTC",
                    "average_filled_price": "94900.0",
                    "filled_amount": "0.001",
                    "order_status": "filled",
                    "order_type": "market",
                }],
                "has_more": False,
            },
            status=200,
        )
        result = trading.place_order(
            symbol="BTC", side="bid", usdc_size=100.0, keypair=keypair,
            agent_keypair=keypair, mark_price=95000.0, dry_run=False,
        )
        assert result["success"] is True
        # Real VWAP from order history, not the pre-trade mark
        assert result["avg_price"] == 94900.0
        assert result["fill_status"] == "filled"
