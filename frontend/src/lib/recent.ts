export type RecentSearch = { query: string; timestamp: number };

const KEY = 'atmon-search-history';
export const SEARCH_HISTORY_TTL_MS = 30 * 60 * 1000;

/** Remove expired or malformed entries and persist the cleaned list. */
export function cleanupSearchHistory(now = Date.now()): RecentSearch[] {
  try {
    const saved: unknown = JSON.parse(localStorage.getItem(KEY) || '[]');
    const valid = Array.isArray(saved)
      ? saved.filter((item): item is RecentSearch =>
          !!item && typeof item.query === 'string' && item.query.trim().length > 0 &&
          typeof item.timestamp === 'number' && Number.isFinite(item.timestamp) &&
          now - item.timestamp >= 0 && now - item.timestamp < SEARCH_HISTORY_TTL_MS
        )
      : [];
    localStorage.setItem(KEY, JSON.stringify(valid));
    return valid;
  } catch {
    return [];
  }
}

export function readSearchHistory(): RecentSearch[] { return cleanupSearchHistory(); }

export function addSearchHistory(query: string): RecentSearch[] {
  const clean = query.trim();
  if (!clean) return cleanupSearchHistory();
  const now = Date.now();
  const next = [
    { query: clean, timestamp: now },
    ...cleanupSearchHistory(now).filter(item => item.query.toLowerCase() !== clean.toLowerCase()),
  ].slice(0, 10);
  try { localStorage.setItem(KEY, JSON.stringify(next)); } catch { /* Storage may be unavailable in private browsing. */ }
  return next;
}

export function clearSearchHistory(): void {
  try { localStorage.removeItem(KEY); } catch { /* Storage may be unavailable. */ }
}

// Keep the existing recently explored activity list separate from search history.
const ACTIVITY_KEY = 'atmon-recent-activities';
export function readRecent(): string[] {
  try { return JSON.parse(localStorage.getItem(ACTIVITY_KEY) || '[]').filter((x: unknown) => typeof x === 'string').slice(0, 5); }
  catch { return []; }
}
export function addRecent(slug: string) {
  try { const next = [slug, ...readRecent().filter(x => x !== slug)].slice(0, 5); localStorage.setItem(ACTIVITY_KEY, JSON.stringify(next)); }
  catch { /* Recent activity is optional. */ }
}
