"""
CoinGecko API client — market context, candles, sentiment, and global data.

Replaces the old Binance (price/candles) and Elfa (social sentiment) clients
so all non-Pacifica data comes from a single provider.

Design rules:
- TTL cache first: CoinGecko rate limits are per-minute (Demo: 100 calls/min)
  and every call — including errors — counts toward the budget. Never burst.
- Fail soft: every function returns None/dict on failure. The trading loop must
  never crash or hang on a CoinGecko outage; Pacifica stays the source of truth
  for execution.
- No retries on 429: fail fast and let the cache absorb the next cycle.

Setup:
    COINGECKO_API_KEY=<key>     optional; keyless works with IP rate limits
    COINGECKO_PRO=true|false    true => pro-api.coingecko.com + x-cg-pro-api-key
                                false/absent => api.coingecko.com + x-cg-demo-api-key

Docs: https://docs.coingecko.com  (Data by CoinGecko API attribution required
wherever this data is displayed).
"""

import time
from typing import Optional

import requests

from ..storage import load_secrets

DEMO_BASE = "https://api.coingecko.com/api/v3"
PRO_BASE = "https://pro-api.coingecko.com/api/v3"

# Pacifica symbol -> CoinGecko coin id (same map as the web gateway)
COIN_IDS = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "SOL": "solana",
    "HYPE": "hyperliquid",
    "WIF": "dogwifcoin",
    "BONK": "bonk",
    "JUP": "jupiter",
    "ARB": "arbitrum",
}

# TTL cache (seconds) tuned per endpoint volatility + rate budget
_TTL = {
    "simple": 30,       # spot price / 24h change / volume
    "chart": 60,        # market_chart candles
    "coin": 300,        # coin detail + sentiment votes
    "trending": 300,    # trending searches
    "global": 300,      # total mcap / dominance
}

_cache: dict = {}
_session = requests.Session()
_session.headers.update({
    "Accept": "application/json",
    "User-Agent": "PacificaPilot/0.1.0",
})


# ---- plumbing -----------------------------------------------------------

def _base_url() -> str:
    import os
    pro = str(os.environ.get("COINGECKO_PRO", "")).lower() == "true"
    return PRO_BASE if pro else DEMO_BASE


def _headers() -> dict:
    import os
    key = os.environ.get("COINGECKO_API_KEY") or load_secrets().get("COINGECKO_API_KEY", "")
    if not key:
        return {}
    pro = str(os.environ.get("COINGECKO_PRO", "")).lower() == "true"
    return {"x-cg-pro-api-key": key} if pro else {"x-cg-demo-api-key": key}


def _cached(kind: str, key: str, ttl: int, fetch):
    """Return cached value, else call fetch() once. Never raises."""
    cache_key = f"{kind}:{key}"
    now = time.time()
    hit = _cache.get(cache_key)
    if hit and now - hit["t"] < ttl:
        return hit["v"]
    try:
        value = fetch()
    except Exception:
        # Keep serving a stale value on failure if we have one.
        if hit:
            return hit["v"]
        return None
    if value is None and hit:
        return hit["v"]
    _cache[cache_key] = {"t": now, "v": value}
    return value


def _get(path: str, params: dict, timeout: float = 10):
    """GET an endpoint. Returns parsed JSON or None. Fails fast on 429/5xx."""
    r = _session.get(f"{_base_url()}{path}", params=params, headers=_headers(), timeout=timeout)
    if r.status_code == 429:
        return None  # rate limited: fail fast, no retry
    r.raise_for_status()
    return r.json()


def clear_cache() -> None:
    """Test hook — wipe the TTL cache."""
    _cache.clear()


def cg_symbol_supported(symbol: str) -> bool:
    return symbol in COIN_IDS


# ---- endpoints ----------------------------------------------------------

def cg_simple_price(symbol: str) -> Optional[dict]:
    """
    Spot price + 24h change + 24h volume via /simple/price.

    Returns {"price": float, "change_24h_pct": float, "volume_24h": float} or None.
    Replaces Binance ticker/price + ticker/24hr.
    """
    coin_id = COIN_IDS.get(symbol)
    if not coin_id:
        return None

    def fetch():
        data = _get("/simple/price", {
            "ids": coin_id,
            "vs_currencies": "usd",
            "include_24hr_change": "true",
            "include_24hr_vol": "true",
            "include_last_updated_at": "true",
        })
        row = (data or {}).get(coin_id)
        if not row or row.get("usd") is None:
            return None
        return {
            "price": float(row["usd"]),
            "change_24h_pct": float(row.get("usd_24h_change") or 0),
            "volume_24h": float(row.get("usd_24h_vol") or 0),
            "updated_at": row.get("last_updated_at"),
        }

    return _cached("simple", coin_id, _TTL["simple"], fetch)


def cg_market_chart(symbol: str, days: int = 7) -> Optional[dict]:
    """
    Historical series via /coins/{id}/market_chart.

    Returns {"prices": [[ts_ms, price], ...], "volumes": [[ts_ms, vol], ...]}
    or None. Granularity is CoinGecko's auto choice (5-minutely for the last
    day, hourly to 90 days, daily beyond) — not a substitute for exchange
    klines, but enough for RSI/MACD/Bollinger when Pacifica is unreachable.
    """
    coin_id = COIN_IDS.get(symbol)
    if not coin_id:
        return None

    def fetch():
        data = _get(f"/coins/{coin_id}/market_chart", {
            "vs_currency": "usd",
            "days": str(days),
            "interval": "daily" if days > 90 else "hourly" if days > 1 else None,
        })
        if not data or not data.get("prices"):
            return None
        return {
            "prices": data.get("prices") or [],
            "volumes": data.get("total_volumes") or [],
        }

    return _cached("chart", f"{coin_id}:{days}", _TTL["chart"], fetch)


def candles_from_chart(symbol: str, interval: str, limit: int) -> list:
    """
    Build [{t, o, h, l, c, v}] candles from cg_market_chart for the indicator
    math in market_data.py. CoinGecko charts are close/volume only, so
    o = h = l = c; indicators here are close-based (RSI/MACD/Bollinger), which
    is what the fallback path needs.

    Returns [] when unsupported (symbol not mapped, or interval finer than
    CoinGecko can serve and no data comes back).
    """
    days = {"5m": 1, "15m": 1, "30m": 1, "1h": 7, "4h": 30, "1d": 90}.get(interval)
    if days is None:
        return []
    chart = cg_market_chart(symbol, days)
    if not chart:
        return []
    volumes = {int(v[0]): v[1] for v in chart.get("volumes", [])}
    candles = []
    for p in chart["prices"]:
        try:
            t = int(p[0]) // 1000
            c = float(p[1])
        except (TypeError, ValueError, IndexError):
            continue
        candles.append({
            "t": t, "o": c, "h": c, "l": c, "c": c,
            "v": float(volumes.get(int(p[0]), 0)),
        })
    return candles[-limit:] if limit else candles


def cg_ohlc_range(symbol: str, start_ts: int, end_ts: int) -> Optional[list]:
    """
    True OHLC candles via /coins/{id}/ohlc/range (Analyst plan; from 2018).
    Returns [[ts_s, open, high, low, close], ...] or None when unavailable
    (keyless/Demo plans are gated — callers should fall back to market_chart).
    """
    coin_id = COIN_IDS.get(symbol)
    if not coin_id:
        return None

    def fetch():
        data = _get(f"/coins/{coin_id}/ohlc/range", {
            "vs_currency": "usd",
            "from": str(int(start_ts)),
            "to": str(int(end_ts)),
        })
        if not data or not isinstance(data, list):
            return None
        return data

    return _cached("chart", f"ohlc:{coin_id}:{int(start_ts)}:{int(end_ts)}", _TTL["chart"], fetch)


def cg_market_chart_range(symbol: str, start_ts: int, end_ts: int) -> Optional[dict]:
    """
    Price + volume series over an arbitrary time range via
    /coins/{id}/market_chart/range. Returns {"prices": [[ts_ms, price], ...],
    "volumes": [[ts_ms, vol], ...]} or None. This is the backtest history
    source (works keyless; Demo plan limited to the past 365 days).
    """
    coin_id = COIN_IDS.get(symbol)
    if not coin_id:
        return None

    def fetch():
        data = _get(f"/coins/{coin_id}/market_chart/range", {
            "vs_currency": "usd",
            "from": str(int(start_ts)),
            "to": str(int(end_ts)),
        })
        if not data or not data.get("prices"):
            return None
        return {
            "prices": data.get("prices") or [],
            "volumes": data.get("total_volumes") or [],
        }

    return _cached("chart", f"range:{coin_id}:{int(start_ts)}:{int(end_ts)}", _TTL["chart"], fetch)


def cg_coin(symbol: str) -> Optional[dict]:
    """
    Coin detail via /coins/{id} (lightweight flags) for community sentiment
    votes and market stats. Returns the raw coin dict or None.

    sentiment_votes_up_percentage / sentiment_votes_down_percentage are the
    CoinGecko-native replacement for Elfa social mentions.
    """
    coin_id = COIN_IDS.get(symbol)
    if not coin_id:
        return None

    def fetch():
        return _get(f"/coins/{coin_id}", {
            "localization": "false",
            "tickers": "false",
            "market_data": "false",
            "community_data": "false",
            "developer_data": "false",
            "sparkline": "false",
        })

    return _cached("coin", coin_id, _TTL["coin"], fetch)


def cg_trending_ids() -> Optional[list]:
    """
    Coin ids trending in the last 24h via /search/trending.
    Returns a list of coin ids, or None on failure.
    """
    def fetch():
        data = _get("/search/trending", {})
        if not data:
            return None
        out = []
        for item in data.get("coins", []):
            cid = (item.get("item") or {}).get("id")
            if cid:
                out.append(cid)
        return out

    return _cached("trending", "ids", _TTL["trending"], fetch)


def cg_global() -> Optional[dict]:
    """
    Global market stats via /global: total market cap 24h change + dominance.
    Returns {"total_market_cap": float, "market_cap_change_24h_pct": float,
    "btc_dominance_pct": float, "eth_dominance_pct": float} or None.
    """
    def fetch():
        data = _get("/global", {})
        g = (data or {}).get("data")
        if not g:
            return None
        mcap = (g.get("total_market_cap") or {}).get("usd")
        pct = g.get("market_cap_change_percentage_24h_usd")
        dom = g.get("market_cap_percentage") or {}
        return {
            "total_market_cap": float(mcap) if mcap is not None else None,
            "market_cap_change_24h_pct": float(pct) if pct is not None else None,
            "btc_dominance_pct": float(dom["btc"]) if dom.get("btc") is not None else None,
            "eth_dominance_pct": float(dom["eth"]) if dom.get("eth") is not None else None,
        }

    return _cached("global", "global", _TTL["global"], fetch)


def cg_markets(symbols: list) -> Optional[dict]:
    """
    Batched market stats via /coins/markets — one call covers the whole
    watchlist (rate-limit friendly).

    Returns {symbol: {...}} keyed by Pacifica symbol with:
        price, change_24h_pct, change_7d_pct, change_30d_pct,
        market_cap_rank, volume_24h, ath, ath_change_pct
    or None on failure.
    """
    ids = [COIN_IDS[s] for s in symbols if s in COIN_IDS]
    if not ids:
        return None
    id_to_symbol = {v: k for k, v in COIN_IDS.items()}

    def fetch():
        data = _get("/coins/markets", {
            "vs_currency": "usd",
            "ids": ",".join(ids),
            "price_change_percentage": "7d,30d",
            "sparkline": "false",
        })
        if not data or not isinstance(data, list):
            return None
        out = {}
        for row in data:
            sym = id_to_symbol.get(row.get("id"))
            if not sym:
                continue
            ath = row.get("ath")
            out[sym] = {
                "price": float(row["current_price"]) if row.get("current_price") is not None else None,
                "change_24h_pct": _f(row.get("price_change_percentage_24h")),
                "change_7d_pct": _f(row.get("price_change_percentage_7d_in_currency")),
                "change_30d_pct": _f(row.get("price_change_percentage_30d_in_currency")),
                "market_cap_rank": row.get("market_cap_rank"),
                "volume_24h": _f(row.get("total_volume")),
                "ath": _f(ath),
                "ath_change_pct": _f(row.get("ath_change_percentage")),
            }
        return out or None

    return _cached("markets", ",".join(sorted(ids)), _TTL["simple"], fetch)


def _f(value) -> Optional[float]:
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def get_market_context(symbol: str) -> Optional[dict]:
    """
    Cross-market context for the trading agent's decision prompt.

    Combines /coins/markets (7d/30d change, mcap rank, ATH distance),
    /global (total mcap 24h change, BTC/ETH dominance → risk regime) and
    /search/trending (trending flag) into one fail-soft dict — returns None
    when nothing can be fetched, so the prompt simply omits the section.

    Pacifica remains the source of truth for execution prices; this context
    only informs the AI's reasoning.
    """
    if symbol not in COIN_IDS:
        return None

    markets = cg_markets([symbol]) or {}
    row = markets.get(symbol)
    g = cg_global()
    trending_ids = cg_trending_ids() or []
    trending = COIN_IDS[symbol] in trending_ids

    if not row and not g and not trending_ids:
        return None  # everything failed — omit rather than emit empty section

    ctx = {
        "source": "CoinGecko",
        "trending": trending,
    }
    if row:
        ctx.update(row)
        ath = row.get("ath")
        price = row.get("price")
        ctx["ath_distance_pct"] = (
            round((price - ath) / ath * 100, 1)
            if ath and price is not None else None
        )

    if g:
        mcap_pct = g.get("market_cap_change_24h_pct")
        ctx["global_mcap_change_24h_pct"] = mcap_pct
        ctx["btc_dominance_pct"] = g.get("btc_dominance_pct")
        ctx["eth_dominance_pct"] = g.get("eth_dominance_pct")
        if mcap_pct is not None:
            ctx["global_regime"] = (
                "risk-on" if mcap_pct >= 1.0
                else "risk-off" if mcap_pct <= -1.0
                else "neutral"
            )
    return ctx
