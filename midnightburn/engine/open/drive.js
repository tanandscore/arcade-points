// Midnight Burn — free-roam car physics and the computer driver. Pure maths, no graphics.
import { yawAuthority } from "../physics";
import { isWater, W as WORLD_W } from "./geo";
import { IS_TOKYO } from "./mapId";

export const DT = 1 / 60;
export const PLAYER_SUB = 2; // Upgrade 151: the player's car is stepped this many times per game step (2 = 120 Hz), the rest of the world stays at 60 Hz
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
export const wrapPi = (a) => { while (a > Math.PI) a -= Math.PI * 2; while (a < -Math.PI) a += Math.PI * 2; return a; };
const G_SURF = { road: 1, dirt: 0.74, kerb: 0.9 };

export function newVehicle(x, z, yaw, stats, y = 0) {
  return {
    x, z, y, yaw, vx: 0, vz: 0, vy: 0, speed: 0, fwd: 0, lat: 0, steer: 0, nitro: 0, nos: false, stats,
    gear: 1, rpm: 0.15, shiftT: 0, drifting: false, driftT: 0, driftScore: 0, slip: 0, braking: false, acc: 0,
    pitch: 0, roll: 0, onRoad: true, air: false, hit: 0, hitT: 0, wetGrip: 1, surfRoad: null, lastRoadPose: { x, z, yaw, y }, drowned: false, odo: 0, near: 0, yawRate: 0,
  };
}

const GEAR_TOP = [0.17, 0.31, 0.46, 0.62, 0.8, 1.0];
function gearbox(v, st, dt = DT) {
  if (v.shiftT > 0) v.shiftT -= dt;
  const top = (g) => st.vmax * GEAR_TOP[g - 1];
  let rpm = Math.abs(v.fwd) / top(v.gear);
  if (rpm > 0.94 && v.gear < 6) { v.gear++; v.shiftT = st.shift ?? 0.14; rpm = Math.abs(v.fwd) / top(v.gear); }
  else if (v.gear > 1 && Math.abs(v.fwd) / top(v.gear - 1) < 0.72) { v.gear--; rpm = Math.abs(v.fwd) / top(v.gear); }
  v.rpm = clamp(0.14 + rpm * 0.86, 0.14, 1);
}

// the circles a car is made of, for hitting things
const CIRC = [[1.45, 0.95], [0, 1.0], [-1.45, 0.95]];
export function circlesOf(v) { const c = Math.cos(v.yaw), s = Math.sin(v.yaw); return (v.cc || CIRC).map(([o, r]) => ({ x: v.x + c * o, z: v.z + s * o, r, o })); }

const isLink = (r) => /^(fix_|link_)/.test(r.id || "");
function joined(a, b) { return a.deckRoad === b || a.streetRoad === b || b.deckRoad === a || b.streetRoad === a || isLink(a) || isLink(b); }
// does the barrier stand on the real surface of road r (its rectangle, not the rounded cap the road has beyond its end)?
function standsOnRoad(city, r, o) {
  const mx = (o.x1 + o.x2) / 2, mz = (o.z1 + o.z2) / 2; let inside = false;
  city.nearSegs(mx, mz, 30, (q, k) => { if (inside || q !== r) return; const w = city.segT(q, k, mx, mz); if (((k === 0 && w.t <= 0.001) || (k === q.pts.length - 2 && w.t >= 0.999)) && w.d > 0.6) return; if (w.d < q.width / 2 + 0.8) inside = true; });
  return inside;
}
function hitWorld(world, v, dt) {
  let impact = 0;
  for (const ci of circlesOf(v)) {
    world.queryColliders(ci.x, ci.z, (o) => {
      let nx = 0, nz = 0, pen = 0;
      if (o.t === 0) {
        if (v.y > o.y + o.h + 0.2) return; // Upgrade 28: was +1. A flyover's pillar stops 1.3 m under the deck, so a car climbing a ramp (a touch lower than the deck 3 m ahead of it) clipped the top of the pillar under its own lane and was thrown to a halt
        if (v.y + 1.7 < o.y) return; // Upgrade 28: the car is driving UNDER this (a lamp post or pillar that stands on a flyover above the street, or a pillar whose foot is on a hill above a sunken road): it cannot touch it. Before, such a thing was a solid, invisible wall hanging over the street
        const dx = ci.x - o.x, dz = ci.z - o.z; const lx = dx * o.c + dz * o.s, lz = -dx * o.s + dz * o.c;
        const cx = clamp(lx, -o.hw, o.hw), cz = clamp(lz, -o.hd, o.hd); const ex = lx - cx, ez = lz - cz; let d = Math.hypot(ex, ez);
        if (d >= ci.r) return;
        let lnx, lnz;
        if (d < 1e-4) { const px = o.hw - Math.abs(lx), pz = o.hd - Math.abs(lz); if (px < pz) { lnx = Math.sign(lx) || 1; lnz = 0; pen = px + ci.r; } else { lnx = 0; lnz = Math.sign(lz) || 1; pen = pz + ci.r; } }
        else { lnx = ex / d; lnz = ez / d; pen = ci.r - d; }
        nx = lnx * o.c - lnz * o.s; nz = lnx * o.s + lnz * o.c;
      } else {
        if (!o.cl && o.r && v.surfRoad && v.surfRoad !== o.r && joined(v.surfRoad, o.r) && standsOnRoad(world.city, v.surfRoad, o)) return; // Upgrade 37: only when the barrier really stands on the other road's own surface (not on the rounded end beyond it, where a car beside the top of a ramp could drive through the flyover's edge barrier and drop off); Upgrade 29: a ramp or link road and the road it joins share their mouth - the barrier of one must never stand in the lanes of the other (it stopped cars climbing a ramp beside a flyover)
        if (v.y - o.y > 1.4 || o.y - v.y > 1.0) return; // a barrier is about a metre high: a car on a road well above or below it does not touch it
        const sx = o.x2 - o.x1, sz = o.z2 - o.z1; const L2 = sx * sx + sz * sz || 1; const t = clamp(((ci.x - o.x1) * sx + (ci.z - o.z1) * sz) / L2, 0, 1);
        const px = o.x1 + sx * t, pz = o.z1 + sz * t; const dx = ci.x - px, dz = ci.z - pz; const d = Math.hypot(dx, dz);
        if (d >= ci.r * 0.9) return;
        if (d < 1e-4) { const L = Math.sqrt(L2); nx = -sz / L; nz = sx / L; } else { nx = dx / d; nz = dz / d; }
        pen = ci.r * 0.9 - d;
      }
      v.x += nx * pen; v.z += nz * pen; ci.x += nx * pen; ci.z += nz * pen;
      const vn = v.vx * nx + v.vz * nz;
      if (vn < 0) {
        const e = 0.18; v.vx -= (1 + e) * vn * nx; v.vz -= (1 + e) * vn * nz;
        const tx = -nz, tz = nx, vt = v.vx * tx + v.vz * tz; const fr = Math.min(Math.abs(vt), 0.3 * (1.18) * -vn + Math.abs(vt) * 0.35 * dt) * Math.sign(vt); v.vx -= fr * tx; v.vz -= fr * tz; // Upgrade 29: scraping a wall used to shave 8% off the sideways speed EVERY frame, so even a light graze at 130 km/h dropped the car to a dead stop and spun it round. Now the rubbing loss follows the real push of the contact (and a light drag), so a graze costs a little speed and a head-on smash still stops you
        impact = Math.max(impact, -vn);
        // glancing blows swing the nose away
        const f = Math.cos(v.yaw), fz = Math.sin(v.yaw); const lever = ci.o; const cross = f * nz - fz * nx; v.yaw += clamp(cross * lever * -vn * 0.012, -0.12, 0.12) * (lever === 0 ? 0 : 1);
      }
    });
  }
  if (impact > 3) { v.hit = Math.max(v.hit, impact); v.hitT = 0.4; }
  return impact;
}

// Upgrade 74: the player's brakes were about 6 g (a 220 km/h car stopped in under a second, 26 m), which felt like hitting a wall. 19 m/s2 plus drag is about 2 g: a firm, readable stop. The computer drivers keep their old, tested braking.
const PLAYER_BRAKE = 12.5; // Upgrade 137: was 19 (nearly 2 g). About 1.25 g now: a hard stop in a sports car on good tyres.
// ---- Upgrade 137: REAL PACE. Every car (yours, rivals, police, traffic) used to pull about 4 g off the line: 0-100 km/h in one second, 0-200 in under three.
// Now the push is what a real engine gives: strong in the low gears, then fading as speed builds (an engine has a fixed power, so the faster you go the less it can push),
// and air drag sized so each car tops out at exactly its own top speed. A quick sports car does 0-100 in about 4 seconds and needs a long straight to reach its top speed.
const REAL_PUSH = 0.27;  // share of the old shove that is kept at low speed (40 becomes about 10.8 m/s2, a little over 1 g)
const POWER_V = 19;      // m/s (about 68 km/h): above this the engine is power-limited and the push falls away as 1/speed
const ROLL = 0.3;        // m/s2 of rolling drag
const ENGINE_BRAKE = 0.9; // m/s2 when you lift off the throttle
const NODYN = { steerRate: 1, powerGrip: 0, understeer: 0, brake: 1, slide: 1 }; // how a car type FEELS (see CARS in physics.js)
// input: {throttle, brake, steer(-1..1, + is right), hand, nos}
export function stepVehicle(world, v, input, dt = DT, env = {}) {
  const st = v.stats; const city = world.city; const dy = st.dyn || NODYN;
  const surf = city.surfaceAt(v.x, v.z, v.y);
  v.onRoad = !!surf; v.surfRoad = surf ? surf.road : null;
  const grip0 = (surf ? G_SURF.road : G_SURF.dirt) * (env.wet ? 0.92 + 0.025 * (st.diff || 0) : 1) * (env.grip ?? 1);
  const c = Math.cos(v.yaw), s = Math.sin(v.yaw);
  let vf = v.vx * c + v.vz * s, vl = v.vx * -s + v.vz * c;

  const target = clamp(input.steer, -1, 1); const rate = (Math.abs(target) > Math.abs(v.steer) ? 9 : 13) * dy.steerRate; v.steer += clamp(target - v.steer, -rate * dt, rate * dt);
  v.nos = !!input.nos && v.nitro > 0 && vf > 6; if (v.nos) v.nitro = Math.max(0, v.nitro - st.nitroDrain * dt);
  if (v.nos && !v.nosWas) v.kick = 0.7; v.nosWas = v.nos; v.kick = Math.max(0, (v.kick || 0) - dt); // the shove you feel the instant the nitrous hits
  const vmax = st.vmax * (v.nos ? 1.22 + 0.06 * (st.nitroPower - 1) / 0.07 * 0.07 : 1) * (surf ? 1 : 0.7);
  const accelBase = st.accel * (v.nos ? 1.5 * st.nitroPower * (1 + 0.7 * Math.min(1, (v.kick || 0) / 0.7)) : 1);

  let a = 0; const hand = !!input.hand && vf > 14;
  const push0 = accelBase * REAL_PUSH, pwr = Math.min(1, POWER_V / Math.max(1, Math.abs(vf)));
  const torque = 1.06 - 0.5 * (v.rpm - 0.68) * (v.rpm - 0.68); // Upgrade 151: a power band: a little weaker at idle revs, strongest mid-range (average stays about 1, so top speed and lap times barely move)
  if (input.throttle > 0 && !(vf < -0.5 && input.brake > 0)) a += push0 * pwr * torque * input.throttle * (v.shiftT > 0 ? (st.shiftCut ?? 0.45) : 1) * (vf < 12 ? 0.82 + 0.18 * grip0 : 1) * (v.air ? 0 : 1);
  if (vf > vmax) a -= (vf - vmax) * 2.2;
  if (input.brake > 0) { if (vf > 0.8) a -= (env.feel ? PLAYER_BRAKE : 62) * (st.brake || 1) * dy.brake * input.brake * (0.55 + 0.45 * grip0); else if (input.throttle <= 0) a -= 14 * input.brake * (vf > -12 ? 1 : 0); }
  // air drag: sized so the engine's push and the drag meet exactly at this car's top speed (without nitrous)
  const aero = Math.max(0.00012, (st.accel * REAL_PUSH * POWER_V / st.vmax - ROLL) / (st.vmax * st.vmax));
  const drag = ROLL + aero * vf * vf + (input.throttle <= 0 && Math.abs(vf) > 1 ? ENGINE_BRAKE : 0); a -= Math.sign(vf) * drag * (surf ? 1 : 3.2);
  const slipAng = Math.abs(Math.atan2(vl, Math.abs(vf) + 0.5));
  a -= Math.sign(vf) * Math.abs(Math.sin(slipAng)) * Math.abs(vf) * (hand ? 0.3 : 1.1 * dy.slide * (1 - 0.15 * (st.diff || 0))) * (env.feel && IS_TOKYO && !hand && input.throttle > 0.4 ? 0.7 : 1); // Tokyo: a slide held on the throttle keeps its speed
  vf += a * dt; if (Math.abs(vf) < 0.05 && input.throttle <= 0 && input.brake <= 0) vf = 0; v.acc = a;
  v.braking = input.brake > 0 && vf > 1;

  const omega = yawAuthority(Math.abs(vf), st, hand) * 1.1 * v.steer * (vf < 0 ? -1 : 1) * (v.air ? 0.2 : 1) * (1 - dy.understeer * clamp(Math.abs(vf) / 60, 0, 1));
  v.yawRate = omega; v.yaw += omega * dt;
  // yaw changed: the sideways part of the old motion becomes slip
  const c2 = Math.cos(v.yaw), s2 = Math.sin(v.yaw);
  let wvx = vf * c + vl * -s, wvz = vf * s + vl * c; // world velocity before the turn
  vf = wvx * c2 + wvz * s2; vl = wvx * -s2 + wvz * c2;
  let gripRate = st.grip * 1.16 * grip0 * (hand ? 0.2 : 1) * (1 + dy.powerGrip * (input.throttle > 0.5 && vf > 8 ? input.throttle : 0)) * (1 - (0.18 - 0.045 * (st.aero || 0)) * clamp(Math.abs(vf) / 70, 0, 1)) * (v.hitT > 0 ? 1.6 : 1);
  if (env.feel && IS_TOKYO) { // the player's car only: the computer drivers keep their old, tested handling
    // Tokyo Drift feel (Upgrade 33.3): slides start easily, hold under power and never tip into a spin. Mumbai keeps the planted street-racing grip.
    gripRate *= hand ? 0.72 : 0.9;
    if (!hand && v.drifting && input.throttle > 0.4) gripRate *= 0.68;
    if (slipAng > 0.95) gripRate *= 1 + (slipAng - 0.95) * 2.4;
  }
  if (!v.air) vl *= Math.exp(-gripRate * dt);
  v.hitT = Math.max(0, v.hitT - dt);
  v.vx = vf * c2 + vl * -s2; v.vz = vf * s2 + vl * c2;
  v.fwd = vf; v.lat = vl; v.speed = Math.hypot(v.vx, v.vz); v.slip = slipAng;
  v.drifting = slipAng > 0.24 && v.speed > 20 && !v.air;
  gearbox(v, st, dt);

  v.x += v.vx * dt; v.z += v.vz * dt;
  const limit = 40; if (v.x < limit) { v.x = limit; v.vx = Math.abs(v.vx) * 0.3; } if (v.z < limit) { v.z = limit; v.vz = Math.abs(v.vz) * 0.3; }
  if (v.x > WORLD_W - limit) { v.x = WORLD_W - limit; v.vx = -Math.abs(v.vx) * 0.3; } if (v.z > WORLD_W - limit) { v.z = WORLD_W - limit; v.vz = -Math.abs(v.vz) * 0.3; }
  v.hit = 0; hitWorld(world, v, dt);

  // up and down: roads, hills, ramps, falling
  const surf2 = city.surfaceAt(v.x, v.z, v.y, v.surfRoad);
  const ground = surf2 ? surf2.y : Math.max(city.groundH(v.x, v.z), city.meshH(v.x, v.z));
  // stay glued to the road: small steps (junctions, crests) are smoothed away so nothing feels like a bump; only a real drop-off makes the car fly
  if (v.air) {
    v.vy -= 28 * dt; v.y += v.vy * dt;
    if (v.y <= ground) { v.hit = Math.max(v.hit, Math.min(8, -v.vy * 0.25)); v.y = ground; v.vy = 0; v.air = false; v.prevG = ground; }
  } else {
    // ride the slope exactly (a limited feed-forward) and soak up small steps with a soft spring, so seams and crests never kick the car
    const pg = v.prevG === undefined ? ground : v.prevG; const cap = Math.max(0.02, v.speed * dt * 0.22); const ff = Math.max(-cap, Math.min(cap, ground - pg)); v.prevG = ground;
    v.y += ff; const dy = ground - v.y;
    if (dy < -1.4) { v.air = true; v.vy = 0; v.prevG = undefined; }
    else { let up = dy * (1 - Math.exp(-dt * (Math.abs(dy) > 0.5 ? 24 : 11))); if (up > 0) up = Math.min(up, 0.06 + v.speed * dt * 0.14); v.y += up; } // a step up is climbed over a few frames, never a pop
  }
  if (surf2) v.surfRoad = surf2.road;
  // slope for the body
  if (!v.air) {
    const fx = v.x + Math.cos(v.yaw) * 2.2, fz = v.z + Math.sin(v.yaw) * 2.2, bx = v.x - Math.cos(v.yaw) * 2.2, bz = v.z - Math.sin(v.yaw) * 2.2;
    const sf = city.surfaceAt(fx, fz, v.y, v.surfRoad), sb = city.surfaceAt(bx, bz, v.y, v.surfRoad);
    const yf = sf ? sf.y : city.meshH(fx, fz), yb = sb ? sb.y : city.meshH(bx, bz);
    const tp = Math.atan2(yf - yb, 4.4); v.pitch += (tp - v.pitch) * Math.min(1, dt * 7);
  }
  v.roll += ((-v.lat * 0.012 - v.steer * v.speed * 0.0016) - v.roll) * Math.min(1, dt * 6);

  if (surf2 && surf2.road.cls !== "str" || surf2) v.lastRoadPose = { x: v.x, z: v.z, yaw: v.yaw, y: v.y };
  // into the sea?
  if (!surf2 && isWater(v.x, v.z)) { v.waterT = (v.waterT || 0) + dt; if (v.y < 0.6 || v.waterT > 1.2) v.drowned = true; } else v.waterT = 0; // in the sea (even shallow sea-edge cells) for over a second = back on the road
  if (!surf2 && v.y < -1.5) v.drowned = true; // anything that sinks below sea level
  if (!surf2 && v.lastRoadPose.y - v.y > 5.5) v.drowned = true; // dropped off a flyover
  v.odo += v.speed * dt;
  // drifting charges the nitrous and builds style points
  if (v.drifting) { v.driftT += dt; v.nitro = Math.min(100, v.nitro + 7 * dt); v.driftScore += dt * v.speed * 2.2 * (1 + Math.min(2, v.driftT * 0.3)); } else if (v.driftT > 0) v.driftT = Math.max(0, v.driftT - dt * 3);
  return v;
}

// two cars touching
export function collideVehicles(a, b, ma = 1, mb = 1) {
  let hit = 0;
  for (const ca of circlesOf(a)) for (const cb of circlesOf(b)) {
    if (Math.abs(a.y - b.y) > 3) return 0;
    const dx = cb.x - ca.x, dz = cb.z - ca.z; const d = Math.hypot(dx, dz), r = ca.r + cb.r;
    if (d >= r || d < 1e-4) continue;
    const nx = dx / d, nz = dz / d, pen = r - d; const tm = ma + mb;
    a.x -= nx * pen * (mb / tm); a.z -= nz * pen * (mb / tm); b.x += nx * pen * (ma / tm); b.z += nz * pen * (ma / tm);
    const rv = (b.vx - a.vx) * nx + (b.vz - a.vz) * nz;
    if (rv < 0) { const j = (-(1 + 0.25) * rv) / (1 / ma + 1 / mb); a.vx -= (j / ma) * nx; a.vz -= (j / ma) * nz; b.vx += (j / mb) * nx; b.vz += (j / mb) * nz; hit = Math.max(hit, -rv); }
  }
  return hit;
}

// ---- the computer driver ----------------------------------------------------------------------------------------------
// route: [{x,z,s}], ai: {base, latG, block, nos}. state is kept in `d` (created by newDriver).
export function newDriver(route, ai) { return { route, ai, pi: 0, off: 0, offT: 0, stuck: 0, nosT: 0 }; }
export function driveInput(world, v, d, others = [], mul = 1) {
  const R = d.route; const n = R.length;
  // keep our place on the route (only ever move forward, but look a bit around in case we were pushed)
  let best = d.pi, bd = 1e9; for (let i = Math.max(0, d.pi - 6); i < Math.min(n, d.pi + 40); i++) { const dd = (R[i].x - v.x) ** 2 + (R[i].z - v.z) ** 2; if (dd < bd) { bd = dd; best = i; } }
  d.pi = best;
  const speed = Math.max(0, v.fwd);
  const look = 10 + speed * 0.5;
  let j = d.pi; while (j < n - 1 && R[j].s - R[d.pi].s < look) j++;
  // lane offset to overtake
  d.offT -= DT; let want = 0;
  for (const o of others) {
    if (o === v) continue; const dx = o.x - v.x, dz = o.z - v.z; const dist = Math.hypot(dx, dz); if (dist > 34 || dist < 0.1) continue;
    const ahead = dx * Math.cos(v.yaw) + dz * Math.sin(v.yaw); const side = -dx * Math.sin(v.yaw) + dz * Math.cos(v.yaw);
    if (ahead > 2 && Math.abs(side) < 3.4 && (o.fwd ?? o.speed) < speed + 4) { want = side > 0 ? -3.2 : 3.2; d.brakeFor = Math.max(d.brakeFor || 0, ahead < 9 ? 1 : 0); }
  }
  d.off += (want - d.off) * Math.min(1, DT * 2.5);
  const t = R[j]; const nj = Math.min(n - 1, j + 1); const dx = R[nj].x - R[j].x, dz = R[nj].z - R[j].z; const tl = Math.hypot(dx, dz) || 1;
  const tx = t.x + (-dz / tl) * d.off, tz = t.z + (dx / tl) * d.off;
  const err = wrapPi(Math.atan2(tz - v.z, tx - v.x) - v.yaw);
  const steer = clamp(err * 2.3 - v.yawRate * 0.18, -1, 1);
  // how sharp are the next bends?
  let k = 0; { let a0 = Math.atan2(R[Math.min(n - 1, d.pi + 2)].z - R[d.pi].z, R[Math.min(n - 1, d.pi + 2)].x - R[d.pi].x); for (const dist of [18, 40, 75, 120, 190]) { let q = d.pi; while (q < n - 3 && R[q].s - R[d.pi].s < dist) q++; const a1 = Math.atan2(R[Math.min(n - 1, q + 2)].z - R[q].z, R[Math.min(n - 1, q + 2)].x - R[q].x); const turn = Math.abs(wrapPi(a1 - a0)); const dd = Math.max(8, dist); k = Math.max(k, turn / dd); } }
  const g = 9.8 * d.ai.latG * (v.stats.grip / 5.2 > 1.1 ? 1.1 : v.stats.grip / 5.2 + 0.1) * 1.6;
  const vCurve = k > 0.0004 ? Math.sqrt(g / k) : 999;
  let vTarget = Math.min(v.stats.vmax * d.ai.base * mul, vCurve + 3.5);
  // allowed speed may climb only gradually, but drops at once when a bend demands it (smooth, human-like exits)
  if (d.vLim == null) d.vLim = vTarget; d.vLim = vTarget < d.vLim ? vTarget : Math.min(vTarget, d.vLim + 14 * DT); vTarget = d.vLim;
  let throttle = 0, brake = 0;
  if (speed < vTarget - 1.5) throttle = 1; else if (speed > vTarget + 3) brake = clamp((speed - vTarget) / 12, 0.2, 1); else throttle = 0.35;
  if (d.brakeFor) { brake = Math.max(brake, 0.5); throttle = 0; d.brakeFor = 0; }
  // stuck? back out
  if (speed < 1.5 && throttle > 0) d.stuck += DT; else d.stuck = Math.max(0, d.stuck - DT * 2);
  let rev = false; if (d.stuck > 1.8) { rev = true; if (d.stuck > 3.2) d.stuck = 0; }
  const nos = d.ai.nos && speed > 30 && k < 0.0005 && Math.abs(err) < 0.1;
  if (rev) return { throttle: 0, brake: 1, steer: -steer, hand: false, nos: false };
  return { throttle, brake, steer, hand: false, nos };
}
