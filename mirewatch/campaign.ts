// @ts-nocheck
// Mirewatch: the three contracts and the three save slots.
export const CONTRACTS = [
  { id: "bats", name: "Marsh Spiders", where: "Reedmoor", brief: "Something is webbing the lamp posts and the lamplighters. Clear the marsh spiders from Reedmoor.", need: 5 },
  { id: "stalker", name: "The Reed Stalker", where: "The Drowned Chapel", brief: "A beast stalks the reed beds and drags fishers under. Find three signs of it, brew Beast Oil, then hunt it.", clues: 3 },
  { id: "hound", name: "The Three-Mouthed Hound", where: "Bone Hollow", brief: "Cattle bones ring Bone Hollow. Read the signs, oil your blade and end it.", clues: 3 },
];
export const newSave = () => ({ v: 1, c: [1, 0, 0], clues: [[], [], []], bats: 0, blooms: 0, oil: 0, potions: 3, coin: 0, hp: 100, pos: [0, 12, Math.PI], taken: [], dead: [0, 0], met: 0, t: 0, stamp: Date.now() });
export const SLOTS = 3; const KEY = (i: number) => `mirewatch_slot_${i}_v1`;
export function readSlot(i: number) { try { const r = localStorage.getItem(KEY(i)); return r ? JSON.parse(r) : null; } catch { return null; } }
export function writeSlot(i: number, s: any) { try { s.stamp = Date.now(); localStorage.setItem(KEY(i), JSON.stringify(s)); } catch {} }
export function deleteSlot(i: number) { try { localStorage.removeItem(KEY(i)); } catch {} }
export const exportJSON = (s: any) => JSON.stringify(s);
export function importJSON(txt: string) { try { const o = JSON.parse(txt); return o && o.v === 1 && Array.isArray(o.c) ? o : null; } catch { return null; } }
export const fmtPlay = (t: number) => { const m = Math.floor((t || 0) / 60); return m >= 60 ? `${Math.floor(m / 60)}h ${m % 60}m` : `${m}m`; };
export const progressPct = (s: any) => Math.min(1, (s.c.filter((x: number) => x === 3).length) / 3);
