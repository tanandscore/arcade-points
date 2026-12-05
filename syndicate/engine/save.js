// Career save (localStorage). One small JSON blob; everything the Rap Sheet, garage and Top 15 ladder need.
const KEY = "ts-syndicate-v1";
export const PARTS = [["engine", "Engine"], ["trans", "Transmission"], ["susp", "Suspension"], ["nos", "Nitrous"], ["tires", "Tires"], ["brakes", "Brakes"], ["turbo", "Turbo"]];
export const PART_PRICE = [0, 8000, 16000, 30000, 52000];   // price of tier 1..4 is PART_PRICE[tier]
export const TUNE_KEYS = [["steer", "Steering"], ["handling", "Handling"], ["brakes", "Brakes"], ["height", "Ride height"], ["aero", "Aerodynamics"], ["nos", "NOS"]];
export const defaultLivery = () => ({ paint: { color: "#1b3ea8", finish: "metallic", color2: "#ffd6f0" }, stripe: { on: true, color: "#1e63e0" }, rims: { style: 0, color: "#c9ccd2" }, tint: 1, kit: 0, wing: null });
export const emptySave = () => ({
  v: 1, cash: 20000, bounty: 0, rival: 15, beaten: [], cards: null, wins: 0, t: 0, seen: false,
  stats: { pursuits: 0, evaded: 0, copsTagged: 0, tradePaint: 0, evadeFast: 0, radarMax: 0, costToState: 0, infractions: 0, longestPursuit: 0, strikes: 0, busts: 0, raceWins: 0, races: 0, distance: 0, nearMisses: 0, breakers: 0, drift: 0, topSpeed: 0, bounty: 0 },
  garage: { owned: ["gt"], car: "gt", parts: { engine: 0, trans: 0, susp: 0, nos: 0, tires: 0, brakes: 0, turbo: 0 }, tune: { steer: 0, handling: 0, brakes: 0, height: 0, aero: 0, nos: 0 }, livery: defaultLivery(), liveryBy: {} },
  passes: { jail: 1, impound: 0 }, best: {}, settings: { weather: "clear", quality: "auto", cam: 0, unit: "kmh", vol: 0.8, mute: false, auto: true, hud: true },
});
const merge = (a, b) => { const o = Array.isArray(a) ? [...a] : { ...a }; for (const k in b) { o[k] = b[k] && typeof b[k] === "object" && !Array.isArray(b[k]) && a[k] && typeof a[k] === "object" ? merge(a[k], b[k]) : b[k]; } return o; };
export function loadSave() { try { const s = JSON.parse(localStorage.getItem(KEY) || "null"); if (s && s.v) return merge(emptySave(), s); } catch {} return emptySave(); }
export function writeSave(s) { try { s.t = Date.now(); localStorage.setItem(KEY, JSON.stringify(s)); } catch {} }
export const totalScore = (s) => Math.round(s.stats.bounty + s.stats.raceWins * 6000 + s.beaten.length * 40000 + s.stats.copsTagged * 150);
