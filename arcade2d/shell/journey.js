// The "Journey" layer shared by every 2D game: a rank ladder (earned from stars), a daily challenge with a streak, and short story cards.
// It stores only small numbers in save.extra, so it merges safely between devices (the larger number wins).
export const RANKS = [
  [0, "Rookie"], [0.08, "Explorer"], [0.2, "Challenger"], [0.38, "Adventurer"], [0.58, "Veteran"], [0.78, "Champion"], [0.94, "Legend"],
];
export function rankFor(stars, max) {
  const f = max > 0 ? stars / max : 0; let i = 0;
  for (let k = 0; k < RANKS.length; k++) if (f >= RANKS[k][0]) i = k;
  const next = RANKS[i + 1] || null;
  return { i, name: RANKS[i][1], next: next ? next[1] : null, need: next ? Math.max(1, Math.ceil(next[0] * max) - stars) : 0 };
}
export const STREAK_TITLES = [[30, "Unstoppable"], [14, "Dedicated"], [7, "Regular"], [3, "Warming up"]];
export function streakTitle(n) { for (const [d, t] of STREAK_TITLES) if (n >= d) return t; return ""; }

export const dayNum = (now = Date.now()) => Math.floor((now + 5.5 * 3600e3) / 86400e3); // a new day starts at midnight India time
function hash(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }

// today's level: the same for everyone, chosen among levels the player can already open (never a boss)
export function pickDaily(gameId, flat, isUnlocked, save) {
  const open = flat.filter((l) => !l.boss && !l.endless && isUnlocked(l.index, save));
  if (!open.length) return null;
  return open[hash(gameId + ":" + dayNum()) % open.length];
}
export function dailyState(save) {
  const ex = save.extra || {}, today = dayNum();
  const last = ex.dailyDay || 0, streak = ex.dailyStreak || 0;
  return { doneToday: last === today, streak: last === today || last === today - 1 ? streak : 0, total: ex.dailyTotal || 0 };
}
// call when the daily level is won; returns the new streak
export function completeDaily(sv) {
  const today = dayNum(), ex = sv.extra || (sv.extra = {});
  if (ex.dailyDay === today) return ex.dailyStreak || 1;
  ex.dailyStreak = ex.dailyDay === today - 1 ? (ex.dailyStreak || 0) + 1 : 1;
  ex.dailyDay = today; ex.dailyTotal = (ex.dailyTotal || 0) + 1; ex.dailyBest = Math.max(ex.dailyBest || 0, ex.dailyStreak);
  return ex.dailyStreak;
}

// Badges: small goals that work in every game. Each is checked against the save; the ones already earned are remembered in save.extra.badges (a number: how many bits are set).
export const BADGES = [
  ["first", "First Steps", "Win your first level", (s) => s.stats.wins >= 1],
  ["ten", "Getting Good", "Win 10 levels", (s) => s.stats.wins >= 10],
  ["fifty", "Hooked", "Win 50 levels", (s) => s.stats.wins >= 50],
  ["gold3", "Triple Star", "Get 3 stars on 3 levels", (s) => Object.values(s.levels).filter((l) => l.stars >= 3).length >= 3],
  ["gold10", "Star Collector", "Get 3 stars on 10 levels", (s) => Object.values(s.levels).filter((l) => l.stars >= 3).length >= 10],
  ["tough", "Never Give Up", "Play 25 times", (s) => s.stats.plays >= 25],
  ["daily", "Daily Habit", "Finish 3 daily challenges", (s) => (s.extra.dailyTotal || 0) >= 3],
  ["streak7", "Week Streak", "Reach a 7-day daily streak", (s) => (s.extra.dailyBest || 0) >= 7],
  ["story", "The Whole Story", "Finish the last level", (s) => !!s.extra.finished],
  ["half", "Halfway There", "Earn half of all stars", (s, max) => max > 0 && Object.values(s.levels).reduce((a, l) => a + l.stars, 0) >= max / 2],
];
export function badgeList(save, maxStars) { return BADGES.map(([id, name, desc, fn]) => ({ id, name, desc, got: !!fn(save, maxStars) })); }
