# Pacifica API Endpoint Map (stored 2025-10-01, verified live via Pacifica MCP)

Bases: mainnet `https://api.pacifica.fi/api/v1` · testnet `https://test-api.pacifica.fi/api/v1`
Auth: sorted compact-JSON `{header + data}`, base58 Solana signature, flat final body.
Signing op types ↔ endpoints: `create_order` → `POST /orders/create`,
`create_market_order` → `POST /orders/create_market`,
`create_stop_order` → `POST /orders/stop/create`,
`cancel_order` → `POST /orders/cancel`, `cancel_all_orders` → `POST /orders/cancel_all`,
`cancel_stop_order` → `POST /orders/stop/cancel`, `set_position_tpsl` → `POST /positions/tpsl`,
`update_leverage` → `POST /account/leverage`, `update_margin_mode` → `POST /account/margin`,
`withdraw` → `POST /account/withdraw`, `bind_agent_wallet` → `POST /agent/bind`.
Pagination on history endpoints: `next_cursor` / `has_more`. TIF enum: `GTC, IOC, ALO, TOB`.
Market-order response is only `{"order_id": N}` — VWAP must be read back from order history.
Trade `side` enum: `open_long / open_short / close_long / close_short` (+ `event_type`
`fulfill_taker / fulfill_maker`). Positions `side`: `bid` (long) / `ask` (short).

## ✅ USED by PacificaPilot (agent + web/server gateway)

| Endpoint | Consumer |
|---|---|
| `GET /info` | `core/trading._get_market_info` (lot/tick/min sizes) |
| `GET /info/prices` | `core/market_data.fetch_pacifica_price`, `core/pacifica_api.get_market_prices`, gateway `/api/markets` |
| `GET /positions?account` | `core/trading.get_open_positions`, gateway |
| `GET /account?account` | `core/trading.get_account_info` |
| `GET /trades/history` | `core/pacifica_api.get_trade_history` (chat `/account`, REPL) |
| `GET /account/balance/history` | equity fallback, `get_account_balance_history` |
| `GET /funding/history` | `core/pacifica_api.get_funding_history` |
| `GET /portfolio` | `get_account_equity_history` (preferred) |
| `GET /orders/history` | `core/trading.get_order_fill` (real fill VWAP) |
| `POST /orders/create_market` | `place_order`, `close_position` (reduce_only) |
| `POST /orders/create` | `place_limit_order`, `place_order(order_type=limit)` |
| `POST /positions/tpsl` | `core/trading.set_position_tpsl` (+ loop `--native-tpsl` flag) |
| `POST /orders/stop/create` | `core/trading.create_stop_order` |
| `POST /orders/cancel`, `/cancel_all`, `/orders/stop/cancel` | `cancel_order`, `cancel_all_orders`, `cancel_stop_order` (+ chat tools) |
| `POST /orders/edit` | `core/trading.edit_order` (cancel-replace, TIF ALO) |
| `POST /account/leverage`, `/account/margin` | `update_leverage` (max-checked), `update_margin_mode` |
| `GET /orders` | `core/trading.get_open_orders` (+ chat `get_open_orders` tool) |
| `GET /fee/*` via `/account` | `core/pacifica_api.get_trading_fees` (maker/taker/level) |
| `GET /kline`, `GET /book` | indicators via `fetch_pacifica_klines` (CoinGecko now fallback); gateway charts |
| WS `trades`, `book` | `core/wsfeed.PacificaFeed` (opt-in via `use_ws_feed`, REST default) |

## ⚠️ NOT USED — candidates (value order)

1. `POST /positions/tpsl` — native exchange TP/SL (loop emulates locally today).
2. `POST /orders/stop/create` + types `stop_limit / stop_market / take_profit_* / stop_loss_*`.
3. `POST /orders/cancel`, `POST /orders/cancel_all` — resting limit orders un-cancellable today.
4. `POST /account/leverage`, `POST /account/margin` — leverage shown as None, unsettable.
5. `GET /positions/history` — closed-position history without reconstruction.
6. `GET /kline`, `GET /kline/mark` — indicators come from CoinGecko fallback candles today.
7. WebSocket streams — `book`, `trades`, `bbo`, `mark-price-candle`, `account_info`,
   `account_positions`, `account_orders`, `account_order_updates`, `account_trades`,
   account transfers (agent is REST-poll only).
8. `builder_code` param + `GET /builder/*`, leaderboard — fee attribution.
9. Batch order endpoint (atomic entry + TP/SL).
10. `GET /account/loan`, fee levels, `/loan_pool` (money-market context).

## ❌ NOT USED — out of scope (custodial/product surface)

Spot withdraw/transfer/deposit-history, subaccounts, `bind_agent_wallet`
(agent passes its own keypair today — delegation never wired), API-key
create/revoke/list, vaults/lakes management, lend/borrow + auctions, bridge,
leaderboards. Spot *balances* already read via `GET /account`.
