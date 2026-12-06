// CoinGecko domain API — broad market context + asset metadata + community
// sentiment/trending (the Elfa-era social endpoints now live here).
// Never the source of truth for positions/PnL/equity (§8.3).
import { apiGet } from "./client";
import type {
  Market,
  NewsItem,
  Narrative,
  SocialIntelligence,
  TrendingToken,
} from "../types/trading";

export interface CoinMeta {
  id: string;
  symbol: string;
  name: string;
  marketCap: number | null;
  fdv: number | null;
  circulatingSupply: number | null;
  totalSupply: number | null;
  marketCapRank: number | null;
  ath: number | null;
  atl: number | null;
  unavailable: boolean;
}

export function fetchMarketContext(): Promise<Market[]> {
  return apiGet.get<Market[]>("/api/context/markets");
}

export function fetchCoinMeta(symbol: string): Promise<CoinMeta> {
  return apiGet.get<CoinMeta>(`/api/context/coin/${encodeURIComponent(symbol)}`);
}

export function fetchCryptoNews(coinId?: string): Promise<NewsItem[]> {
  const q = coinId ? `?coin_id=${encodeURIComponent(coinId)}` : "";
  return apiGet.get<NewsItem[]>(`/api/context/news${q}`);
}

// Community sentiment + trending for one asset (votes from /coins/{id})
export function fetchSocial(symbol: string): Promise<SocialIntelligence> {
  return apiGet.get<SocialIntelligence>(`/api/social/${encodeURIComponent(symbol)}`);
}

// Top searched coins on CoinGecko (24h)
export function fetchTrendingTokens(): Promise<TrendingToken[]> {
  return apiGet.get<TrendingToken[]>("/api/social/trending");
}

// Trending CoinGecko categories — the closest honest "narrative" signal
export function fetchNarratives(): Promise<Narrative[]> {
  return apiGet.get<Narrative[]>("/api/social/narratives");
}

// CoinGecko /news snippets (plan-gated; empty when not entitled)
export function fetchIntelligenceNews(symbol?: string): Promise<NewsItem[]> {
  const q = symbol ? `?symbol=${encodeURIComponent(symbol)}` : "";
  return apiGet.get<NewsItem[]>(`/api/intelligence-news${q}`);
}
