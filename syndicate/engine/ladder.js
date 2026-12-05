// The Top 15 Syndicate: rival #15 down to #1. Each needs race wins, pursuit milestones and a total bounty before you may challenge them.
// Beating one pays cash, unlocks their territory and gives a Post-Race Bonus Marker (flip 2 of 6 face-down cards).
import { rng } from "./util";
import { PARTS } from "./save";

const NAMES = ["Rook Delaney", "Sable Quinn", "Tiber Holt", "Nyx Alvarez", "Brannock Pike", "Odalys Reyes", "Corvin Stahl", "Mirela Voss", "Hale Obregon", "Ximena Drax", "Beckett Mara", "Lucan Frost", "Ottoline Skye", "Vantor Kwan", "The Chancellor"];
const CARS = ["muscle", "wedge", "gt"];
const PAINTS = [["#8a1f1f", "gloss"], ["#d6a21a", "metallic"], ["#1c6b4a", "pearl"], ["#2b2d33", "matte"], ["#6a2fa0", "pearl"], ["#e2e2e0", "metallic"], ["#d04a1a", "gloss"], ["#1a6fd0", "metallic"], ["#0f0f12", "gloss"], ["#c7357d", "pearl"], ["#6f7a2a", "matte"], ["#12a6a6", "metallic"], ["#a02828", "metallic"], ["#333a6a", "pearl"], ["#e8c34a", "pearl"]];
const TERR = ["Dockside", "Rustworks", "Canal Row", "Foundry Heights", "Pier Nine", "Old Quay", "Greenline", "Brick Lane", "Signal Hill", "Skyline Deck", "Observatory Rise", "Harbor Crown", "Core East", "Tower Plaza", "The Penthouse Strip"];
export const RIVALS = NAMES.map((name, i) => {
  const rank = 15 - i, k = i, p = PAINTS[i];
  return {
    rank, name, body: CARS[(i + 1) % 3], paint: { color: p[0], finish: p[1] }, perf: Math.min(1, 0.52 + k * 0.034), skill: 0.84 + k * 0.011, territory: TERR[i],
    wins: 1 + Math.ceil(k * 0.85), bounty: Math.round(3000 + k * k * 1000 + k * 1800), reward: Math.round(12000 + k * k * 1800 + k * 5000),
    milestones: [["copsTagged", 3 + k * 2, "Tag cop cars"], ["tradePaint", 4 + k * 2, "Trade paint with the cops"], ...(k % 2 === 1 ? [["evadeFast", 1 + Math.floor(k / 4), "Evade in under 2:00"]] : []), ...(k >= 3 && k % 3 === 0 ? [["radarMax", 230 + k * 6.5, "Hit a radar speed (km/h)"]] : [])],
    event: ["circuit", "sprint", "circuit", "sprint", "drag", "circuit", "sprint", "circuit", "drag", "sprint", "circuit", "sprint", "circuit", "drag", "circuit"][i],
    carName: null,
  };
});
export const rivalByRank = (r) => RIVALS.find((x) => x.rank === r);
export function progress(save, rival) {
  const st = save.stats, wins = save.stats.raceWins;
  const ms = rival.milestones.map(([key, need, label]) => ({ key, need, label, have: Math.min(need, Math.floor(st[key] || 0)), done: (st[key] || 0) >= need }));
  const w = { have: Math.min(rival.wins, wins), need: rival.wins, done: wins >= rival.wins }, b = { have: Math.min(rival.bounty, Math.floor(st.bounty)), need: rival.bounty, done: st.bounty >= rival.bounty };
  return { wins: w, bounty: b, milestones: ms, ready: w.done && b.done && ms.every((m) => m.done) };
}
// post-race cards: 6 face-down, pick 2
export function dealCards(save, rival, seed) {
  const R = rng((seed || 1) * 977 + rival.rank * 31), pool = [];
  const cash = [Math.round(rival.reward * 0.25), Math.round(rival.reward * 0.5), Math.round(rival.reward * 0.9), Math.round(rival.reward * 0.35)];
  pool.push({ t: "cash", v: cash[0], label: "Cash" }, { t: "cash", v: cash[1], label: "Cash" }, { t: "cash", v: cash[2], label: "Cash" }, { t: "cash", v: cash[3], label: "Cash" });
  if (!save.garage.owned.includes(rival.body + ":" + rival.rank)) pool.push({ t: "slip", v: rival.rank, label: "Pink Slip: " + rival.name + "'s " + bodyName(rival.body) }); else pool.push({ t: "cash", v: cash[1], label: "Cash" });
  pool.push({ t: "jail", v: 1, label: "Get-Out-Of-Jail Pass" }, { t: "impound", v: 1, label: "Impound Pass" });
  const part = PARTS[Math.floor(R() * PARTS.length)]; pool.push({ t: "part", v: part[0], label: "Unique Part: " + part[1] + " tier up" });
  const out = []; while (out.length < 6) { const i = Math.floor(R() * pool.length); out.push(pool.splice(i, 1)[0]); if (!pool.length) pool.push({ t: "cash", v: 4000, label: "Cash" }); }
  return out;
}
const bodyName = (b) => ({ gt: "Veloce GT", wedge: "Lumen RS", muscle: "Bastion V8" }[b]);
export { bodyName };
// what the garage parts and dyno sliders do to the physics spec
export function specFor(save, bodyId) {
  const p = save.garage.parts, t = save.garage.tune, bonus = (save.garage.slipBonus || {})[bodyId] || 0;
  const base = { gt: { mass: 1500, accel: 1.0, top: 1.0, grip: 1.0 }, wedge: { mass: 1380, accel: 1.04, top: 1.01, grip: 1.04 }, muscle: { mass: 1700, accel: 1.08, top: 1.0, grip: 0.95 } }[bodyId] || {};
  return {
    mass: base.mass, accel: base.accel * (1 + 0.045 * p.engine + 0.01 * bonus) * (1 + 0.012 * p.trans), top: base.top * (1 + 0.016 * p.engine + 0.008 * p.turbo + 0.004 * bonus) * (1 - 0.006 * t.aero + 0.0), grip: base.grip * (1 + 0.035 * p.susp + 0.035 * p.tires + 0.01 * bonus) * (1 + 0.015 * t.handling) * (1 + 0.01 * t.height),
    brake: (1 + 0.07 * p.brakes) * (1 + 0.03 * t.brakes), steer: 1 + 0.04 * t.steer, nos: (1 + 0.1 * p.nos) * (1 + 0.04 * t.nos), nosCap: 1 + 0.2 * p.nos, turbo: 0.1 + 0.03 * p.turbo, gearbox: p.trans, drift: 1 - 0.05 * t.handling, aero: t.aero, height: t.height, auto: save.settings.auto !== false,
  };
}
