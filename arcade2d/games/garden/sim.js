// Garden Guards: the rules of the garden. Pure code (no drawing), used by the game, the automatic player and the tests.
// 5 lanes, 9 columns. Defenders sit in squares; the Gloom Gang walks in from the right. Dew pays for defenders.
import { rng } from "../../core/util";
export const COLS = 9, ROWS = 5;
export const PLANTS = {
  pip:   { name: "Pip Pod",     cost: 50,  hp: 60,  cd: 5,  fire: 1.4, shots: 1, dmg: 2, color: "#7bd35a", blurb: "Spits a seed down its lane." },
  dew:   { name: "Dewbloom",    cost: 40,  hp: 50,  cd: 5,  make: 9,    color: "#8fe3ff", blurb: "Makes 25 dew every few seconds." },
  bramble: { name: "Bramble Wall", cost: 60, hp: 420, cd: 14, color: "#9a6b3a", blurb: "A tough wall that keeps the Gang busy." },
  frost: { name: "Frost Fern",  cost: 80,  hp: 60,  cd: 6,  fire: 1.5, shots: 1, dmg: 1.5, slow: 3, color: "#8fd0ff", blurb: "Frosty seeds that slow the Gang." },
  twin:  { name: "Twin Pod",    cost: 120, hp: 60,  cd: 6,  fire: 1.4, shots: 2, dmg: 2, color: "#58c46b", blurb: "Spits two seeds at a time." },
  chili: { name: "Chili Bomb",  cost: 100, hp: 40,  cd: 24, fuse: 0.6, color: "#ff5a4a", blurb: "Explodes, wiping out everything around it." },
};
export const ENEMIES = {
  grub:   { name: "Grub",         hp: 6,   sp: 0.22, bite: 14 },
  capped: { name: "Capped Grub",  hp: 16,  sp: 0.22, bite: 14 },
  hopper: { name: "Hopper",       hp: 8,   sp: 0.36, bite: 14, leaps: true },
  brute:  { name: "Brute",        hp: 48,  sp: 0.15, bite: 34 },
  queen:  { name: "Gloom Queen",  hp: 300, sp: 0.085, bite: 80, boss: true },
};
const SHOT_SPEED = 5.2, START_X = 9.65, FRONT = 0.4, DEW_VALUE = 25;

// ------------------------------------------------------------------------------------------------ Endless Garden (perks + permanent upgrades)
// Perks are picked one at a time between rounds. "max" is how many times one can stack. "rare" ones only show up from round 4.
export const BOONS = {
  sharp:  { name: "Sharper Seeds",   blurb: "+20% seed damage",                        max: 8 },
  rapid:  { name: "Quick Pods",      blurb: "Shooters fire 15% faster",                max: 6 },
  rich:   { name: "Rich Soil",       blurb: "Each dew drop is worth 25% more",         max: 6 },
  thick:  { name: "Thick Bark",      blurb: "Defenders have 25% more health",          max: 6 },
  cheap:  { name: "Bargain Seeds",   blurb: "Defenders cost 8% less",                  max: 5 },
  quick:  { name: "Fast Growers",    blurb: "Seed cards recharge 15% faster",          max: 5 },
  blast:  { name: "Hotter Chili",    blurb: "Chili Bombs hit 50% harder and wider",    max: 5 },
  chill:  { name: "Deep Frost",      blurb: "Frost slows longer and harder",           max: 4 },
  mend:   { name: "Garden Medic",    blurb: "Defenders slowly heal, and fully heal between rounds", max: 4 },
  rain:   { name: "Dew Rain",        blurb: "Dew falls from the sky much faster",      max: 4 },
  thorn:  { name: "Thorny Walls",    blurb: "Anything biting a defender takes damage", max: 5 },
  fatigue:{ name: "Gang Fatigue",    blurb: "The Gang walks 8% slower",                max: 4 },
  pierce: { name: "Piercing Seeds",  blurb: "Seeds pass through one more enemy",       max: 3, rare: true },
  extra:  { name: "Extra Seed",      blurb: "Every shooter fires one more seed",       max: 2, rare: true },
  carts:  { name: "Spare Carts",     blurb: "Garden carts reset after every round",    max: 1, rare: true },
};
// Permanent upgrades, bought with Seeds between runs. cost(level) = base * (level + 1).
export const UPGRADES = {
  dew:    { name: "Head Start Dew",  blurb: "+25 dew at the start of a run",            max: 6, base: 30 },
  hp:     { name: "Tougher Plants",  blurb: "+8% defender health, every run",           max: 6, base: 40 },
  start:  { name: "Seed Stash",      blurb: "Begin a run with a random perk",           max: 3, base: 90 },
  reroll: { name: "Re-roll Packets", blurb: "+1 perk re-roll per run",                  max: 3, base: 60 },
  choice: { name: "Wide Choice",     blurb: "See 4 perks instead of 3",                 max: 1, base: 300 },
  revive: { name: "Second Wind",     blurb: "Survive one house breach per run",         max: 2, base: 200 },
  bank:   { name: "Seed Bank",       blurb: "+20% Seeds earned per run",                max: 3, base: 120 },
};
export const upCost = (id, lvl) => UPGRADES[id].base * (lvl + 1);
export const upLevels = (ex) => { const o = {}; for (const k in UPGRADES) o[k] = Math.min(UPGRADES[k].max, Math.max(0, Math.floor((ex && ex["gg_up_" + k]) || 0))); return o; };
export const seedBalance = (ex) => { const lv = upLevels(ex); let spent = 0; for (const k in lv) for (let i = 0; i < lv[k]; i++) spent += upCost(k, i); return Math.floor((ex && ex.gg_earned) || 0) - spent; };
export const seedsFor = (S) => Math.floor((S.cleared * S.cleared * 1.5 + S.cleared * 6 + S.kills * 0.4) * (1 + 0.2 * (S.up ? S.up.bank : 0)));
const neutralMods = () => ({ dmg: 1, rate: 1, dew: 1, hp: 1, cost: 1, cd: 1, blast: 1, slowAdd: 0, chill: 1, regen: 0, rain: 0, thorn: 0, gang: 1, pierce: 0, extra: 0, carts: 0 });
export function applyBoon(S, id) {
  const m = S.mods; S.boons[id] = (S.boons[id] || 0) + 1;
  switch (id) {
    case "sharp": m.dmg *= 1.2; break; case "rapid": m.rate *= 1.15; break; case "rich": m.dew *= 1.25; break;
    case "thick": { m.hp *= 1.25; for (const p of S.plants) { p.hpMax *= 1.25; p.hp *= 1.25; } break; }
    case "cheap": m.cost *= 0.92; break; case "quick": m.cd *= 0.85; break; case "blast": m.blast += 0.5; break;
    case "chill": m.slowAdd += 2; m.chill *= 0.8; break; case "mend": m.regen += 2; break; case "rain": m.rain += 1; break;
    case "thorn": m.thorn += 5; break; case "fatigue": m.gang *= 0.92; break; case "pierce": m.pierce += 1; break; case "extra": m.extra += 1; break; case "carts": m.carts = 1; break;
    default: break;
  }
}
const pool = (S) => Object.keys(BOONS).filter((k) => (S.boons[k] || 0) < BOONS[k].max && (!BOONS[k].rare || S.cleared >= 3));
export function makeDraft(S) {
  const R = rng(S.seed + S.cleared * 131 + S.picks * 17 + S.rerollsUsed * 977), avail = pool(S), out = [], n = S.up && S.up.choice ? 4 : 3;
  while (out.length < n && avail.length) { const i = Math.floor(R() * avail.length); out.push(avail.splice(i, 1)[0]); }
  return { choices: out };
}
export function pickBoon(S, id) { if (!S.draft || !S.draft.choices.includes(id)) return false; applyBoon(S, id); S.picks++; S.draft = null; startRound(S); S.ev.push({ k: "boon", id }); return true; }
export function rerollDraft(S) { if (!S.draft || S.rerolls <= 0) return false; S.rerolls--; S.rerollsUsed++; S.draft = makeDraft(S); S.ev.push({ k: "reroll" }); return true; }
// the Gang for round r: more of them, tougher each round, a boss every 5th round
export function startRound(S) {
  const r = ++S.round, R = rng(S.seed + r * 7919), n = Math.min(90, Math.round(5 + r * 2.8)), span = 12 + Math.min(r, 25) * 1.1, t0 = S.t + (r === 1 ? 7 : 4);
  S.hpMul = Math.pow(1.105, r - 1); S.biteMul = Math.pow(1.045, r - 1); S.spMul = Math.min(1.7, Math.pow(1.014, r - 1));
  const kinds = [["grub", Math.max(1, 6 - r * 0.5), 1], ["capped", 3, 2], ["hopper", 3, 3], ["brute", Math.min(5, 0.6 + r * 0.35), 5]].filter((q) => r >= q[2]);
  const w = []; let last = -1;
  for (let i = 0; i < n; i++) {
    const tot = kinds.reduce((a, q) => a + q[1], 0); let x = R() * tot, ty = kinds[0][0]; for (const q of kinds) { if (x < q[1]) { ty = q[0]; break; } x -= q[1]; }
    let row = R.int(0, 4); if (row === last) row = (row + 1 + R.int(0, 3)) % 5; last = row;
    w.push([+(t0 + (i / Math.max(1, n - 1)) * span * R.range(0.9, 1.05)).toFixed(2), ty, row]);
  }
  if (r % 5 === 0) for (let k = 0; k < (r % 10 === 0 ? 2 : 1); k++) w.push([+(t0 + span * (0.5 + 0.15 * k)).toFixed(2), "queen", 1 + k * 2]);
  if (r % 3 === 0) for (let i = 0; i < Math.min(14, 3 + r); i++) w.push([+(t0 + span + 3 + i * 0.5).toFixed(2), i % 2 ? "capped" : "hopper", i % 5]);
  w.sort((a, b) => a[0] - b[0]); S.waves = w; S.wi = 0; S.total = w.length;
}
function endRound(S) {
  S.cleared = S.round; S.dew += 40 + S.round * 6;
  for (const p of S.plants) { p.hp = Math.min(p.hpMax, p.hp + (S.mods.regen ? p.hpMax : p.hpMax * 0.25)); }
  if (S.mods.carts) for (const c of S.carts) { if (c.used) { c.used = false; c.run = false; c.x = -0.45; } }
  S.draft = makeDraft(S); S.ev.push({ k: "round", n: S.round });
}

export function createState(lv, up) {
  const S = {
    lv, t: 0, dew: lv.start, status: "play", ended: 0, ev: [],
    plants: [], enemies: [], shots: [], drops: [], carts: Array.from({ length: ROWS }, () => ({ used: false, x: -0.45, run: false })),
    cool: {}, nextSky: lv.sky ? 5 : 1e9, wi: 0, id: 1, cartsUsed: 0, plantsLost: 0, kills: 0, dewGot: 0, spent: 0,
    waves: lv.waves, total: lv.waves.length, bossSpawn: 0,
    mods: neutralMods(), hpMul: 1, biteMul: 1, spMul: 1,
  };
  for (const c of lv.cards) S.cool[c] = 0;
  if (lv.endless) {
    S.up = { dew: 0, hp: 0, start: 0, reroll: 0, choice: 0, revive: 0, bank: 0, ...(up || {}) }; S.seed = 5000 + (up && up.seed ? up.seed : 0);
    S.round = 0; S.cleared = 0; S.boons = {}; S.picks = 0; S.rerolls = S.up.reroll; S.rerollsUsed = 0; S.draft = null; S.revive = S.up.revive; S.nextSky = 5;
    S.dew += 25 * S.up.dew; S.mods.hp *= 1 + 0.08 * S.up.hp;
    for (let i = 0; i < S.up.start; i++) { const a = pool(S).filter((k) => !BOONS[k].rare); if (!a.length) break; const R = rng(S.seed + 31 * i + 7); applyBoon(S, a[Math.floor(R() * a.length)]); }
    startRound(S);
  }
  return S;
}
export const plantAt = (S, col, row) => S.plants.find((p) => p.col === col && p.row === row);
export const costOf = (S, type) => Math.ceil(PLANTS[type].cost * S.mods.cost);
export const canPlace = (S, type, col, row) => S.status === "play" && !S.draft && S.lv.cards.includes(type) && col >= 0 && col < COLS && row >= 0 && row < ROWS && !plantAt(S, col, row) && S.dew >= costOf(S, type) && S.cool[type] <= 0;
export function place(S, type, col, row) {
  if (!canPlace(S, type, col, row)) return false;
  const d = PLANTS[type], cost = costOf(S, type); S.dew -= cost; S.spent += cost; S.cool[type] = d.cd * S.mods.cd;
  S.plants.push({ id: S.id++, type, col, row, hp: d.hp * S.mods.hp, hpMax: d.hp * S.mods.hp, t: 0, cd: type === "dew" ? 4.5 : type === "chili" ? d.fuse : 0.6, born: S.t, hit: 0, burst: 0 });
  S.ev.push({ k: "place", type, col, row }); return true;
}
export function shovel(S, col, row) {
  const p = plantAt(S, col, row); if (!p || S.status !== "play") return false;
  S.plants.splice(S.plants.indexOf(p), 1); S.dew += Math.floor(PLANTS[p.type].cost * 0.25); S.ev.push({ k: "dig", col, row }); return true;
}
export function collect(S, i) { const d = S.drops[i]; if (!d || d.fly) return false; d.fly = 0; return true; }
export function collectAll(S) { let n = 0; for (let i = 0; i < S.drops.length; i++) if (collect(S, i)) n++; return n; }

const front = (e) => e.x - FRONT;
function spawn(S, w) {
  const d = ENEMIES[w[1]], row = w[2] < 0 ? ((S.id * 7 + S.wi * 3) % ROWS) : w[2];
  S.enemies.push({ id: S.id++, type: w[1], row, x: START_X + (w[3] || 0), hp: d.hp * S.hpMul * (d.boss && S.lv.endless ? 1 + 0.12 * S.round : 1), hpMax: d.hp * S.hpMul * (d.boss && S.lv.endless ? 1 + 0.12 * S.round : 1), slow: 0, leapT: 0, leapFrom: 0, leapTo: 0, leapped: false, bite: 0, hit: 0, spawnT: 0, born: S.t });
}

export function step(S, dt) {
  if (S.status !== "play") { S.ended += dt; return; }
  if (S.draft) return;
  S.t += dt;
  for (const k in S.cool) if (S.cool[k] > 0) S.cool[k] = Math.max(0, S.cool[k] - dt);
  // waves
  while (S.wi < S.waves.length && S.waves[S.wi][0] <= S.t) { spawn(S, S.waves[S.wi]); S.ev.push({ k: "spawn", boss: !!ENEMIES[S.waves[S.wi][1]].boss }); S.wi++; }
  // sky dew
  if (S.t >= S.nextSky) { S.nextSky += 8.5 / (1 + 0.7 * S.mods.rain); S.drops.push({ x: 1 + ((S.id * 37) % 70) / 10, y: -20, gy: 90 + ((S.id * 53) % 300), t: 0, fly: -1, sky: true }); S.id++; }
  // drops
  for (let i = S.drops.length - 1; i >= 0; i--) {
    const d = S.drops[i]; d.t += dt;
    if (d.fly >= 0) { d.fly += dt; if (d.fly > 0.35) { const dv = Math.round(DEW_VALUE * S.mods.dew); S.dew += dv; S.dewGot += dv; S.ev.push({ k: "dew" }); S.drops.splice(i, 1); } }
    else if (d.t > (d.sky ? 14 : 9)) d.fly = 0;
  }
  // plants
  for (let i = S.plants.length - 1; i >= 0; i--) {
    const p = S.plants[i], d = PLANTS[p.type]; p.t += dt; if (S.mods.regen && p.hp < p.hpMax) p.hp = Math.min(p.hpMax, p.hp + S.mods.regen * dt); if (p.hit > 0) p.hit -= dt; if (p.burst > 0) p.burst -= dt;
    if (p.type === "dew") { p.cd -= dt; if (p.cd <= 0) { p.cd = d.make; S.drops.push({ x: p.col + 0.5, y: 0, gy: 0, t: 0, fly: -1, row: p.row, col: p.col, plant: true }); S.ev.push({ k: "bloom", col: p.col, row: p.row }); } }
    else if (p.type === "chili") {
      p.cd -= dt;
      if (p.cd <= 0) {
        S.plants.splice(i, 1);
        for (const e of S.enemies) if (Math.abs(e.row - p.row) <= 1 && Math.abs(e.x - 0.4 - (p.col + 0.5)) <= 1.6 + (S.mods.blast - 1)) { e.hp -= 90 * S.mods.blast; e.hit = 0.2; }
        S.ev.push({ k: "boom", col: p.col, row: p.row });
      }
    } else if (d.fire) {
      p.cd -= dt;
      const ahead = S.enemies.some((e) => e.row === p.row && e.x > p.col + 0.4 && e.x < 9.7);
      if (p.cd <= 0 && ahead) {
        p.cd = d.fire / S.mods.rate; p.burst = 0.18;
        for (let k = 0; k < d.shots + S.mods.extra; k++) S.shots.push({ row: p.row, x: p.col + 0.8 - k * 0.45, dmg: d.dmg * S.mods.dmg, frost: d.slow ? d.slow + S.mods.slowAdd : 0, pierce: S.mods.pierce, hit: null });
        S.ev.push({ k: "shoot", col: p.col, row: p.row, frost: !!d.slow });
      } else if (p.cd < 0) p.cd = 0;
    }
  }
  // shots
  for (let i = S.shots.length - 1; i >= 0; i--) {
    const s = S.shots[i]; s.x += SHOT_SPEED * dt;
    let tgt = null; for (const e of S.enemies) if (e.row === s.row && e.hp > 0 && !(s.hit && s.hit.includes(e.id)) && s.x >= front(e) - 0.05 && s.x <= e.x + 0.3 && (!tgt || e.x < tgt.x)) tgt = e;
    if (tgt) { tgt.hp -= s.dmg; tgt.hit = 0.12; if (s.frost) tgt.slow = s.frost; S.ev.push({ k: "hit", row: s.row, x: s.x, frost: !!s.frost });
      if (s.pierce > 0) { s.pierce--; (s.hit = s.hit || []).push(tgt.id); s.dmg *= 0.8; } else S.shots.splice(i, 1); }
    else if (s.x > 9.9) S.shots.splice(i, 1);
  }
  // enemies
  for (const e of S.enemies) {
    const d = ENEMIES[e.type]; if (e.hit > 0) e.hit -= dt; if (e.slow > 0) e.slow -= dt;
    const sp = d.sp * S.spMul * S.mods.gang * (e.slow > 0 ? 0.5 * S.mods.chill : 1);
    if (e.leapT > 0) { e.leapT -= dt; const u = 1 - Math.max(0, e.leapT) / 0.55; e.x = e.leapFrom + (e.leapTo - e.leapFrom) * u; continue; }
    const f = front(e), c = Math.floor(f), pl = c >= 0 && c < COLS ? plantAt(S, c, e.row) : null;
    if (pl && f <= c + 0.88) {
      if (d.leaps && !e.leapped) { e.leapped = true; e.leapT = 0.55; e.leapFrom = e.x; e.leapTo = (c - 0.05) + FRONT; S.ev.push({ k: "leap", row: e.row }); continue; }
      e.bite += dt; pl.hp -= d.bite * S.biteMul * dt * (e.slow > 0 ? 0.6 : 1); pl.hit = 0.08; if (S.mods.thorn) { e.hp -= S.mods.thorn * dt; e.hit = 0.05; } if (e.bite > 0.5) { e.bite = 0; S.ev.push({ k: "bite", row: e.row, col: c }); }
    } else e.x -= sp * dt;
    if (d.boss) { e.spawnT += dt; if (e.spawnT > 7 && e.x < 9.2) { e.spawnT = 0; spawn(S, [0, "grub", e.row, 0]); S.enemies[S.enemies.length - 1].x = e.x + 0.3; S.ev.push({ k: "spawn" }); } }
    // reaching the house
    const cart = S.carts[e.row];
    if (f < 0.1 && !cart.used) { cart.used = true; cart.run = true; S.cartsUsed++; S.ev.push({ k: "cart", row: e.row }); }
    else if (f < -0.35 && cart.used && !cart.run) {
      if (S.revive > 0) { S.revive--; for (const o of S.enemies) if (o.x < 6) o.hp = -99; for (const c of S.carts) { c.used = false; c.run = false; c.x = -0.45; } S.ev.push({ k: "revive" }); break; }
      S.status = "lost"; S.ev.push({ k: "lose" });
    }
  }
  for (let r = 0; r < ROWS; r++) { const c = S.carts[r]; if (c.run) { c.x += 7 * dt; for (const e of S.enemies) if (e.row === r && front(e) <= c.x + 0.6) { e.hp = -99; } if (c.x > 10.4) { c.run = false; } } }
  // deaths
  for (let i = S.enemies.length - 1; i >= 0; i--) { const e = S.enemies[i]; if (e.hp <= 0) { S.enemies.splice(i, 1); S.kills++; S.ev.push({ k: "die", row: e.row, x: e.x, type: e.type }); } }
  for (let i = S.plants.length - 1; i >= 0; i--) { const p = S.plants[i]; if (p.hp <= 0) { S.plants.splice(i, 1); S.plantsLost++; S.ev.push({ k: "plantdie", col: p.col, row: p.row, type: p.type }); } }
  if (S.status === "play" && S.wi >= S.waves.length && !S.enemies.length) { if (S.lv.endless) endRound(S); else { S.status = "won"; S.ev.push({ k: "win" }); } }
}

export function stars(S) { return S.status !== "won" ? 0 : 1 + (S.cartsUsed === 0 ? 1 : 0) + (S.cartsUsed === 0 && S.plantsLost <= 3 ? 1 : 0); }
export const scoreOf = (S) => stars(S) * 1000 + S.kills * 15 + Math.max(0, 600 - Math.floor(S.t)) + S.dewGot;
