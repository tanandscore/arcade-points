// @ts-nocheck
// Ardenfall: quest steps, songs and the three save slots.
export const QUEST = { START: 0, CABIN: 1, RETURN1: 2, SHARDS: 3, RETURN2: 4, GATE: 5, DUNGEON: 6, DONE: 7 };
export const SONGS = { dawn: { name: "Dawn Song", seq: [1, 2, 3] }, dusk: { name: "Dusk Song", seq: [3, 2, 1] }, gate: { name: "Gate Song", seq: [2, 4, 1] } };
export const newSave = () => ({ v: 1, q: 0, hp: 6, maxHp: 6, gems: 0, arrows: 0, potions: 1, items: {}, shards: [0, 0, 0], songs: [], chests: [], doors: [0, 0, 0], gate: 0, bossDead: 0, dunCleared: 0, healed: 0, pos: [2, 10, Math.PI], where: "world", tod: 0.3, t: 0, stamp: Date.now() });
export const SLOTS = 3; const KEY = (i: number) => `ardenfall_slot_${i}_v1`;
export function readSlot(i: number) { try { const r = localStorage.getItem(KEY(i)); return r ? JSON.parse(r) : null; } catch { return null; } }
export function writeSlot(i: number, s: any) { try { s.stamp = Date.now(); localStorage.setItem(KEY(i), JSON.stringify(s)); } catch {} }
export function deleteSlot(i: number) { try { localStorage.removeItem(KEY(i)); } catch {} }
export const exportJSON = (s: any) => JSON.stringify(s);
export function importJSON(txt: string) { try { const o = JSON.parse(txt); return o && o.v === 1 && typeof o.q === "number" ? o : null; } catch { return null; } }
export const fmtPlay = (t: number) => { const m = Math.floor((t || 0) / 60); return m >= 60 ? `${Math.floor(m / 60)}h ${m % 60}m` : `${m}m`; };
export const progressPct = (s: any) => Math.min(1, (s.q + s.shards.filter(Boolean).length * 0.3 + (s.bossDead ? 1 : 0)) / 9);
