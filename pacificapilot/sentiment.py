"""
CoinGecko community sentiment — token sentiment for trading decisions.

Replaces the old Elfa AI integration. CoinGecko provides:
- sentiment_votes_up/down_percentage from /coins/{id} (community vote split)
- trending status from /search/trending (top searched coins last 24h)

The return shape is unchanged from the Elfa era so callers and prompts keep
working; only the underlying signal changed from X mentions to CoinGecko
community votes.

No API key required (keyless works within IP rate limits); set
COINGECKO_API_KEY for a higher budget. Attribution: Data by CoinGecko API.
"""

from typing import Optional

from .core.coingecko import COIN_IDS, cg_coin, cg_trending_ids


def get_token_sentiment(symbol: str, api_key: Optional[str] = None) -> dict:
    """
    Fetch community sentiment for a token from CoinGecko.

    Args:
        symbol: Trading symbol (BTC, ETH, SOL, etc.)
        api_key: Ignored (kept for signature compatibility). CoinGecko reads
            COINGECKO_API_KEY from env / ~/.pacificapilot/secrets.env itself.

    Returns:
        {
            "sentiment_score": float (0.0-1.0),   # % bullish community votes
            "mention_count": int,                 # total community votes
            "trending_score": float,              # 100 if trending on CoinGecko, else 0
            "summary": str,
        }
    """
    if symbol not in COIN_IDS:
        return {
            "sentiment_score": 0.5,
            "mention_count": 0,
            "trending_score": 0,
            "summary": f"No CoinGecko mapping for {symbol}",
        }

    try:
        coin = cg_coin(symbol)
        if not coin:
            raise RuntimeError("coin detail unavailable")

        up = coin.get("sentiment_votes_up_percentage")
        down = coin.get("sentiment_votes_down_percentage")
        sentiment_score = 0.5
        total_votes = 0
        if up is not None:
            sentiment_score = float(up) / 100.0
            if down is not None:
                # Vote split sums to ~100; used only to signal that the
                # community has voted at all (0 => no data).
                total_votes = int(float(up) + float(down))

        try:
            trending = cg_trending_ids() or []
        except Exception:
            trending = []
        trending_score = 100.0 if coin.get("id") in trending else 0.0

        parts = [
            f"CoinGecko community sentiment: {sentiment_score:.0%} bullish"
        ]
        if trending_score:
            parts.append(f"{symbol} is trending on CoinGecko (top searched, 24h)")

        return {
            "sentiment_score": round(sentiment_score, 2),
            "mention_count": total_votes,
            "trending_score": trending_score,
            "summary": ". ".join(parts),
        }

    except Exception as e:
        # Fail soft — sentiment must never break the trading loop
        print(f"[Sentiment] CoinGecko sentiment failed for {symbol}: {e}")
        return {
            "sentiment_score": 0.5,
            "mention_count": 0,
            "trending_score": 0,
            "summary": f"Sentiment unavailable (CoinGecko: {type(e).__name__})",
        }
