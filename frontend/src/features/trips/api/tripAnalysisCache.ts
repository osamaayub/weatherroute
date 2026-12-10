import type { TripAnalysis, TripRequest } from "../types";

const CACHE_TTL_MS = 5 * 60 * 1000;
const MAX_CACHE_ENTRIES = 3;

interface CacheEntry {
  analysis: TripAnalysis;
  expiresAt: number;
}

const cache = new Map<string, CacheEntry>();

function getCacheKey(query: TripRequest, forecastOffset: number): string {
  return JSON.stringify([
    query.origin.trim().toLowerCase(),
    query.destination.trim().toLowerCase(),
    query.departure_at,
    query.load_weight_lb,
    query.interval_miles,
    forecastOffset,
  ]);
}

export function getCachedTripAnalysis(
  query: TripRequest,
  forecastOffset: number,
): TripAnalysis | null {
  const key = getCacheKey(query, forecastOffset);
  const entry = cache.get(key);

  if (!entry || entry.expiresAt <= Date.now()) {
    cache.delete(key);
    return null;
  }

  cache.delete(key);
  cache.set(key, entry);
  return entry.analysis;
}

export function cacheTripAnalysis(
  query: TripRequest,
  forecastOffset: number,
  analysis: TripAnalysis,
): void {
  const now = Date.now();
  for (const [key, entry] of cache) {
    if (entry.expiresAt <= now) cache.delete(key);
  }

  const key = getCacheKey(query, forecastOffset);
  cache.delete(key);
  cache.set(key, { analysis, expiresAt: now + CACHE_TTL_MS });

  while (cache.size > MAX_CACHE_ENTRIES) {
    const oldestKey = cache.keys().next().value;
    if (oldestKey === undefined) break;
    cache.delete(oldestKey);
  }
}
