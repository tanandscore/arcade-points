// Upgrade 160: the shared "player level" layer for every Free game.
// Kept in the browser first (works for visitors with no account). Every finished run in any Free game adds XP, keeps a daily streak,
// and counts toward one Daily Quest. Nothing here needs the server, so it can never block a game.
import { CATALOG } from "@/lib/catalog";

const KEY = "ts-meta-v1";
export const FREE_GAMES = CATALOG.filter((g) => g.tier === "free" && g.status === "live" && !g.adminTestOnly).map((g) => ({ slug: g.slug, name: g.name, icon: g.icon }));
const NAME = Object.fromEntries(FREE_GAMES.map((g) => [g.slug, g.name]));

export const TITLES = [
  [1, "Newcomer"], [3, "Regular"], [6, "Arcade Rat"], [10, "Veteran"], [15, "High Roller"], [22, "Legend"], [30, "Hall of Famer"],
];
export const xpForLevel = (lv) => Math.round(80 * Math.pow(lv, 1.45)); // XP needed to go from level lv to lv + 1
export function levelOf(totalXp) {
  let lv = 1, left = Math.max(0, totalXp);
  while (left >= xpForLevel(lv)) { left -= xpForLevel(lv); lv++; }
  return { level: lv, into: left, need: xpForLevel(lv), title: [...TITLES].reverse().find(([n]) => lv >= n)[1] };
}

const dayKey = (d = new Date()) => { const z = new Date(d.getTime() - d.getTimezoneOffset() * 60000); return z.toISOString().slice(0, 10); };
const dayNum = (k) => Math.floor(Date.parse(k + "T00:00:00Z") / 86400000);
const hash = (n) => { let x = (n * 2654435761) >>> 0; x ^= x >>> 15; x = Math.imul(x, 2246822519) >>> 0; x ^= x >>> 13; return x >>> 0; };

// Today's quest is the same for everyone (it depends only on the date), so people can talk about it.
export function questFor(day = dayKey()) {
  const n = dayNum(day), pool = FREE_GAMES; if (!pool.length) return null;
  const g = pool[hash(n) % pool.length];
  const kind = hash(n + 7) % 3;
  if (kind === 0) return { id: `${day}:play:${g.slug}`, kind: "play", slug: g.slug, need: 3, text: `Finish 3 runs of ${g.name}`, xp: 120 };
  if (kind === 1) return { id: `${day}:variety`, kind: "variety", need: 3, text: "Play 3 different free games", xp: 150 };
  const fresh = pool[hash(n + 13) % pool.length];
  return { id: `${day}:try:${fresh.slug}`, kind: "play", slug: fresh.slug, need: 1, text: `Try ${fresh.name} today`, xp: 90 };
}

const blank = () => ({ v: 1, xp: 0, runs: 0, streak: 0, best: 0, last: "", played: {}, today: { day: "", runs: {}, done: false }, badges: {} });
export function readMeta() {
  try { const m = JSON.parse(localStorage.getItem(KEY)); if (m && m.v === 1) return { ...blank(), ...m, today: { ...blank().today, ...(m.today || {}) } }; } catch {}
  return blank();
}
function writeMeta(m) { try { localStorage.setItem(KEY, JSON.stringify(m)); } catch {} try { window.dispatchEvent(new Event("ts-meta")); } catch {} }

export function questProgress(m = readMeta(), day = dayKey()) {
  const q = questFor(day); if (!q) return null;
  const runs = m.today.day === day ? m.today.runs : {};
  const have = q.kind === "variety" ? Object.keys(runs).length : Math.min(q.need, runs[q.slug] || 0);
  return { quest: q, have: Math.min(q.need, have), done: m.today.day === day && m.today.done };
}

const BADGES = [
  ["explorer5", "🧭", "Explorer", "Played 5 different free games", (m) => Object.keys(m.played).length >= 5],
  ["explorer12", "🗺️", "Completionist", "Played 12 different free games", (m) => Object.keys(m.played).length >= 12],
  ["streak3", "🔥", "On a roll", "3 days in a row", (m) => m.streak >= 3],
  ["streak7", "🌋", "Week of fire", "7 days in a row", (m) => m.streak >= 7],
  ["runs25", "🎮", "Getting hooked", "Finished 25 runs", (m) => m.runs >= 25],
  ["runs100", "🏅", "Centurion", "Finished 100 runs", (m) => m.runs >= 100],
];

// Call once whenever a run in a Free game ends. Returns a list of small celebration notes to show: [{ icon, title, text }].
export function recordRun(slug) {
  if (typeof window === "undefined" || !NAME[slug]) return [];
  const m = readMeta(), day = dayKey(), notes = [];
  const before = levelOf(m.xp).level;
  if (m.last !== day) {
    const gap = m.last ? dayNum(day) - dayNum(m.last) : 0;
    m.streak = gap === 1 ? m.streak + 1 : 1;
    m.last = day;
    if (m.streak > 1) notes.push({ icon: "🔥", title: `${m.streak} days in a row`, text: "Come back tomorrow to keep your streak" });
  }
  if (m.today.day !== day) m.today = { day, runs: {}, done: false };
  m.today.runs[slug] = (m.today.runs[slug] || 0) + 1;
  const first = !m.played[slug]; m.played[slug] = (m.played[slug] || 0) + 1;
  m.runs += 1;
  let gain = 25 + (m.today.runs[slug] === 1 ? 10 : 0) + (first ? 40 : 0);
  if (first) notes.push({ icon: "✨", title: "New game tried", text: `${NAME[slug]}: +40 bonus XP` });
  const qp = questProgress(m, day);
  if (qp && !m.today.done && qp.have >= qp.quest.need) { m.today.done = true; gain += qp.quest.xp; notes.push({ icon: "🎯", title: "Daily quest done", text: `${qp.quest.text}: +${qp.quest.xp} XP` }); }
  m.xp += gain;
  const after = levelOf(m.xp);
  if (after.level > before) notes.push({ icon: "⬆️", title: `Level ${after.level}: ${after.title}`, text: `+${gain} XP` });
  else notes.push({ icon: "⭐", title: `+${gain} XP`, text: `${after.into}/${after.need} to level ${after.level + 1}` });
  for (const [id, icon, name, desc, test] of BADGES) if (!m.badges[id] && test(m)) { m.badges[id] = day; notes.push({ icon, title: `Badge: ${name}`, text: desc }); }
  writeMeta(m);
  return notes;
}
