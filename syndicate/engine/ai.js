// Rival racers, police and the Pursuit Director (heat 1-5, formations, roadblocks, spike strips, helicopter, evade / cooldown / busted).
import * as THREE from "three";
import { clamp, lerp, rng, TAU, wrapPi, smooth } from "./util";
import { Vehicle, drive } from "./physics";
import { buildPoliceMesh, buildHeli, VEH_KINDS } from "./vehicles";

// ------------------------------------------------------------------------------------------------ rival racer
export class AIRacer {
  constructor(v, path, rival, opt = {}) { this.v = v; this.path = path; this.rival = rival; this.s = opt.s0 || 0; this.lap = 0; this.prog = 0; this.perf = rival.perf; this.skill = rival.skill; this.band = 0; this.nosT = 0; this.stuck = 0; this.finished = false; this.fin = 0; this.reverse = 0; }
  update(dt, playerProg, total, go) {
    const v = this.v, P = this.path;
    if (!go || this.finished) { v.ctrl.throttle = 0; v.ctrl.brake = this.finished ? 0.3 : 1; v.ctrl.steer *= 0.9; v.ctrl.nos = 0; return; }
    const s = P.project(v.x, v.z, this.s); this.s = s; this.prog = s + this.lap * (P.closed ? P.len : 0);
    const look = 12 + v.speed * 0.62, a = P.at(s + look), b = P.at(s + look * 2.4);
    const turn = Math.abs(wrapPi(Math.atan2(b.tx, b.tz) - Math.atan2(P.at(s).tx, P.at(s).tz)));
    const corner = turn > 0.04 ? clamp(Math.sqrt(26 / (turn / (look * 1.4))) * (0.78 + this.skill * 0.28), 22, 120) : 130;
    const gap = this.prog - playerProg, topWant = (50 + 48 * this.perf) * (0.92 + 0.1 * this.skill);
    this.band = clamp(-gap / 120, -0.14, 0.2) * (playerProg > 40 ? 1 : 0);        // rubber band: hang back when far ahead, catch up when behind
    const want = Math.min(topWant * (1 + this.band), corner);
    // swerve around slower cars ahead
    let tx = a.x, tz = a.z; const fx = Math.sin(v.h), fz = Math.cos(v.h);
    if (this.others) for (const o of this.others) { if (o === v) continue; const ox = o.x - v.x, oz = o.z - v.z, l = ox * fx + oz * fz, side = ox * -fz + oz * fx; if (l > 0 && l < 22 && Math.abs(side) < 3.2 && o.speed < v.speed + 4) { const sg = side > 0 ? -1 : 1; tx += -fz * sg * -3.4 * -1; tz += fx * sg * -3.4 * -1; } }
    this.nosT -= dt; const straight = turn < 0.05 && v.speed > 30, useNos = straight && v.nos > 60 && gap < 40 && this.perf > 0.6;
    drive(v, tx, tz, want, { k: 1.8, nos: useNos });
    this.stuck = v.speed < 1.5 ? this.stuck + dt : 0;
    if (this.stuck > 3.2) { const q = P.at(s); v.place(q.x, q.z, Math.atan2(q.tx, q.tz), q.y); this.stuck = 0; v.dmg = 0; }
    const sgn = P.closed ? (s < this.lastS - P.len * 0.5 ? 1 : 0) : 0; this.lap += sgn; this.lastS = s;
    if (this.prog >= total - 12) { this.finished = true; this.fin = performance.now(); }
  }
}

// ------------------------------------------------------------------------------------------------ police
const COP = {
  patrol: { mass: 1500, accel: 0.86, top: 0.80, grip: 0.96 }, interceptor: { mass: 1500, accel: 0.98, top: 0.9, grip: 1.04 }, suv: { mass: 2300, accel: 0.9, top: 0.84, grip: 0.98 },
  federal: { mass: 1500, accel: 1.06, top: 0.97, grip: 1.08 }, swat: { mass: 2900, accel: 0.8, top: 0.76, grip: 0.9 }, rhino: { mass: 6200, accel: 0.78, top: 0.74, grip: 0.86 },
};
const TIER = [null, ["patrol"], ["patrol", "interceptor"], ["interceptor", "suv"], ["federal", "suv", "interceptor"], ["federal", "rhino", "swat", "federal"]];
const HEAT_AT = [0, 1500, 5200, 11500, 21000];
export class PursuitDirector {
  constructor(o) {
    Object.assign(this, o); this.state = "FREE_ROAM"; this.heat = 0; this.bounty = 0; this.t = 0; this.evadeT = 0; this.coolT = 0; this.cops = []; this.patrols = []; this.blocks = []; this.strips = []; this.heli = null; this.R = rng(5);
    this.root = new THREE.Group(); this.scene.add(this.root); this.maxHeat = 0; this.rbT = 12; this.spawnT = 0; this.bustT = 0; this.cool = 0; this.hidden = false; this.lastSeen = 0; this.timeInPursuit = 0; this.message = null; this.stripGeo = new THREE.BoxGeometry(1, 0.06, 1);
    this.stripMat = new THREE.MeshStandardMaterial({ color: 0x1b1b1d, roughness: 0.6, metalness: 0.7 }); this.armed = 3;
  }
  get active() { return this.state === "PURSUIT" || this.state === "EVADE"; }
  mkCop(kind, x, z, y, h, parked = false) {
    const K = COP[kind] || COP.patrol, VK = VEH_KINDS[kind] ? kind : "patrol", d = VEH_KINDS[VK], hk = 1 + this.heat * 0.012;
    const v = new Vehicle({ kind: VK, team: "cop", x, z, y, h, len: d.len, wid: d.wid, parked, spec: { mass: K.mass, accel: K.accel * hk, top: K.top * hk, grip: K.grip, brake: 0.95, auto: true, nos: 0.6 } });
    const mesh = buildPoliceMesh(VK); this.root.add(mesh.group); this.world.add(v);
    const c = { v, kind, mesh, role: "trail", dead: false, wrecked: false, age: 0, stuck: 0, lastHit: -9, side: this.R() < 0.5 ? -1 : 1, rammer: kind === "suv" || kind === "rhino" || kind === "federal", off: 0, patrol: false, s: 0, dir: 1, road: null };
    this.cops.push(c); return c;
  }
  removeCop(c) { this.world.remove(c.v); this.root.remove(c.mesh.group); const i = this.cops.indexOf(c); if (i >= 0) this.cops.splice(i, 1); const j = this.patrols.indexOf(c); if (j >= 0) this.patrols.splice(j, 1); }
  // roaming patrol cars (they cruise the roads and notice speeding)
  spawnPatrol(px, pz, minD = 220, maxD = 520) {
    for (let t = 0; t < 25; t++) {
      const a = this.R() * TAU, d = minD + this.R() * (maxD - minD), q = this.net.nearest(px + Math.cos(a) * d, pz + Math.sin(a) * d, 70); if (!q) continue;
      const r = q.p.road; if (!["highway", "highway2", "street4", "street2"].includes(r.kind) || r.id === "strip") continue; const dir = this.R() < 0.5 ? 1 : -1, p = this.net.at(r, q.p.s), sg = dir > 0 ? 1 : -1, off = r.hw * 0.4;
      const c = this.mkCop("patrol", p.x + p.nx * sg * off, p.z + p.nz * sg * off, p.y, Math.atan2(p.tx * dir, p.tz * dir)); c.patrol = true; c.road = r; c.s = p.s; c.dir = dir; c.off = off; c.v.setSpeed(20); this.patrols.push(c); return c;
    }
  }
  start(heat, reason, by) {
    if (this.active || this.state === "BUSTED") return; this.state = "PURSUIT"; this.bounty = Math.max(this.bounty, HEAT_AT[Math.max(0, (heat || 1) - 1)] * 0.9); this.heat = 0; this.evadeT = 0; this.t = 0; this.timeInPursuit = 0; this.spawnT = 0; this.rbT = 14; this.bustT = 0; this.stripT = 22; this.cool = 0;
    this.hooks.onStart && this.hooks.onStart(reason); this.updateHeat(); if (by) { by.patrol = false; const i = this.patrols.indexOf(by); if (i >= 0) this.patrols.splice(i, 1); }
    for (const c of this.patrols.slice()) { c.patrol = false; } this.patrols.length = 0; this.stat("pursuits", 1);
  }
  stat(k, n) { this.hooks.stat && this.hooks.stat(k, n); }
  addBounty(n, why) { if (!this.active) return; this.bounty += n; this.hooks.onBounty && this.hooks.onBounty(n, why); this.updateHeat(); }
  updateHeat() { let h = 1; for (let i = 1; i < 5; i++) if (this.bounty >= HEAT_AT[i]) h = i + 1; if (h > this.heat) { this.heat = h; this.maxHeat = Math.max(this.maxHeat, h); this.hooks.onHeat && this.hooks.onHeat(h); } }
  // contact between the player and a cop car
  onCar(e) { const a = e.a, b = e.b; const cop = a.team === "cop" ? a : b.team === "cop" ? b : null, pl = a.team === "player" ? a : b.team === "player" ? b : null; if (!cop || !pl) return; const c = this.cops.find((x) => x.v === cop); if (!c) return;
    c.lastHit = this.time; if (!this.active && c.patrol) { this.start(1, "Collision with police", c); } if (e.speed > 3) { this.addBounty(40 + e.speed * 6, "Trade paint"); this.stat("tradePaint", e.speed > 4 ? 0.34 : 0); } }
  update(dt, pl, time, ctx) {
    this.time = time; const R = this.R, net = this.net;
    // hide zone check
    this.hidden = pl.tunnel; if (!this.hidden) for (const h of this.info.hide) { const d = Math.hypot(pl.x - h.x, pl.z - h.z); if (d < h.r) { this.hidden = h.kind; break; } }
    // keep a couple of roaming patrols around
    if (this.state === "FREE_ROAM" && !ctx.noPatrol) { this.spawnT -= dt; if (this.patrols.length < 3 && this.spawnT <= 0) { this.spawnPatrol(pl.x, pl.z); this.spawnT = 3; } }
    for (const c of this.cops.slice()) {
      const v = c.v; c.age += dt; const d = Math.hypot(v.x - pl.x, v.z - pl.z);
      if (c.dead) { c.dying = (c.dying || 0) + dt; if (c.dying > 9 && d > 25) { this.removeCop(c); } continue; }
      if (v.dmg >= 100 || v.y < -20) { c.dead = true; c.wrecked = true; v.disabled = 1e9; if (this.time - c.lastHit < 3.5) { this.stat("copsTagged", 1); this.addBounty(600 + this.heat * 150, "Cop car wrecked"); this.hooks.onWreck && this.hooks.onWreck(c); } continue; }
      if (c.patrol) { this.patrolAI(c, dt, pl, d); if (d > 720) this.removeCop(c); continue; }
      if (c.block) { if (d > 260 && this.behind(c.v, pl, 60)) c.dead = true, this.removeCop(c); continue; }
      if (this.state === "FREE_ROAM" || this.state === "COOLDOWN") { // pursuit over: cruise away
        if (d > 300 || c.age > 40) this.removeCop(c); else { v.ctrl.throttle = 0.4; v.ctrl.brake = 0; } continue; }
      this.chase(c, dt, pl, d);
      if (d > 600 && c.age > 8) this.removeCop(c);
    }
    // roaming patrols notice speeding
    if (this.state === "FREE_ROAM") for (const c of this.patrols) { const d = Math.hypot(c.v.x - pl.x, c.v.z - pl.z); if (d < 110 && pl.speed > 46 && Math.abs(c.v.y - pl.y) < 6 && !ctx.noCops) { c.notice = (c.notice || 0) + dt; if (c.notice > 1.2) { this.start(1, "Speeding", c); break; } } else c.notice = Math.max(0, (c.notice || 0) - dt * 0.5); }
    if (this.active) this.pursuit(dt, pl, ctx);
    else if (this.state === "COOLDOWN") { this.coolT -= dt; if (this.coolT <= 0) { this.state = "FREE_ROAM"; this.heat = 0; this.bounty = 0; } }
    this.updateProps(dt, pl);
  }
  behind(v, pl, m) { const fx = Math.sin(pl.h), fz = Math.cos(pl.h); return (v.x - pl.x) * fx + (v.z - pl.z) * fz < -m; }
  patrolAI(c, dt, pl, d) {
    const v = c.v, nr = net_near(this.net, v, c.road); if (nr) c.s = nr.s; const look = 14 + v.speed * 0.7, sg = c.dir > 0 ? 1 : -1, q = this.net.at(c.road, c.s + c.dir * look); drive(v, q.x + q.nx * sg * c.off, q.z + q.nz * sg * c.off, Math.min(c.road.speed * 0.3, 26), { k: 1.5 });
    v.disabled > 0 || (c.stuck = v.speed < 1 ? c.stuck + dt : 0); if (c.stuck > 6) { this.removeCop(c); }
    c.mesh.red.visible = c.mesh.blue.visible = false;
  }
  chase(c, dt, pl, d) {
    const v = c.v, fx = Math.sin(pl.h), fz = Math.cos(pl.h), rx = -fz, rz = fx, close = d < 60;
    let tx = pl.x + pl.vx * 0.6, tz = pl.z + pl.vz * 0.6, want = Math.max(pl.speed * (1.04 + clamp((d - 30) / 400, 0, 0.35)), 24); const cap = 62 + 36 * (COP[c.kind] ? COP[c.kind].top : 0.8) + this.heat * 1.2;
    if (c.role === "ram") { if ((v.x - pl.x) * fx + (v.z - pl.z) * fz < -6) c.role = "trail"; else { want = 46; } }
    else if (c.role === "boxL" || c.role === "boxR") { const sd = c.role === "boxL" ? -1 : 1, lat = d < 22 ? 0 : 5.5; tx += rx * sd * lat; tz += rz * sd * lat; if (d < 22) { want = pl.speed + 3; } }
    else if (c.role === "lead") { tx = pl.x + fx * 26 + pl.vx * 0.2; tz = pl.z + fz * 26 + pl.vz * 0.2; want = d < 45 && d > 8 ? Math.max(12, pl.speed * 0.78) : want; if (this.behind(v, pl, 0) && d > 30) { tx = pl.x + pl.vx * 0.6; tz = pl.z + pl.vz * 0.6; want = pl.speed * 1.15 + 10; } }
    else if (close && c.rammer && this.heat >= 3 && d > 6) { const ox = pl.x - v.x, oz = pl.z - v.z, l = Math.hypot(ox, oz) || 1; tx = pl.x + rx * (c.side * 1.4); tz = pl.z + rz * (c.side * 1.4); want = pl.speed + 12; }
    // road-following assist when the player is far: aim at nearby road ahead on the path to the player
    if (d > 90 && Math.abs(v.y - pl.y) < 40) { const q = this.net.nearest(v.x + Math.sin(v.h) * 40, v.z + Math.cos(v.h) * 40, 40); if (q && q.p.road) { const tgtA = Math.atan2(tx - v.x, tz - v.z), rd = Math.atan2(q.p.tx, q.p.tz), rd2 = Math.atan2(-q.p.tx, -q.p.tz), pick = Math.abs(wrapPi(rd - tgtA)) < Math.abs(wrapPi(rd2 - tgtA)) ? rd : rd2; const ex = Math.abs(wrapPi(pick - tgtA)); if (ex < 1.3) { tx = v.x + Math.sin(pick) * 50 + (q.p.x - v.x) * 0.5; tz = v.z + Math.cos(pick) * 50 + (q.p.z - v.z) * 0.5; } } }
    want = Math.min(want, cap); const nos = d > 70 && this.heat >= 3 && v.nos > 40;
    drive(v, tx, tz, want, { k: 1.9, nos }); if (c.role === "trail" && this.heat >= 2 && close) c.role = c.side < 0 ? "boxL" : "boxR";
    c.stuck = v.speed < 1.5 && d > 25 && v.disabled <= 0 ? c.stuck + dt : 0; if (c.stuck > 3.5) { const q = this.net.nearest(v.x, v.z, 40); if (q) { const p = q.p; if (d > 80) v.place(p.x + p.nx * 2, p.z + p.nz * 2, Math.atan2(p.tx, p.tz) + (Math.abs(wrapPi(Math.atan2(pl.x - p.x, pl.z - p.z) - Math.atan2(p.tx, p.tz))) > 1.57 ? Math.PI : 0), p.y); else if (c.stuck > 5) v.place(v.x, v.z, v.h, v.y); } c.stuck = 0; }
  }
  pursuit(dt, pl, ctx) {
    const R = this.R; this.t += dt; this.timeInPursuit += dt; this.bounty += (pl.speed > 25 ? pl.speed * 0.45 * dt : 0) * (1 + this.heat * 0.1) * 0.5; this.updateHeat();
    // who can see me?
    let nearest = 1e9, within = 0, boxed = 0, seen = false; for (const c of this.cops) { if (c.dead || c.patrol || c.block) continue; const d = Math.hypot(c.v.x - pl.x, c.v.z - pl.z); nearest = Math.min(nearest, d); if (d < 16 || (d < 140 && Math.abs(wrapPi(Math.atan2(pl.x - c.v.x, pl.z - c.v.z) - c.v.h)) < 0.393)) seen = true; if (d < 16) boxed++; if (d < 130) within++; }
    const heliSees = this.heli && Math.hypot(this.heli.x - pl.x, this.heli.z - pl.z) < 200 && !this.hidden;
    // spawn pursuers
    const want = [3, 3, 5, 7, 9, 12][clamp(this.heat, 0, 5)], alive = this.cops.filter((c) => !c.dead && !c.patrol && !c.block).length; this.spawnT -= dt;
    if (alive < want && this.spawnT <= 0 && this.state === "PURSUIT") { this.spawnPursuer(pl); this.spawnT = 2.2 - this.heat * 0.2; }
    // formations
    const act = this.cops.filter((c) => !c.dead && !c.patrol && !c.block).sort((a, b) => Math.hypot(a.v.x - pl.x, a.v.z - pl.z) - Math.hypot(b.v.x - pl.x, b.v.z - pl.z)); act.forEach((c, i) => { if (c.role === "ram") return; if (this.heat >= 3 && i < 4 && c.age > 6) c.role = ["boxL", "boxR", "lead", "trail"][i]; else if (this.heat === 2 && i < 2) c.role = i ? "boxR" : "boxL"; else if (this.heat >= 4 && i === 2 && Math.random() < 0.0) c.role = "lead"; });
    // roadblocks and spike strips ahead of the player
    this.rbT -= dt; if (this.heat >= 2 && this.rbT <= 0 && pl.speed > 18) { this.roadblock(pl); this.rbT = 24 - this.heat * 2.5; }
    this.stripT -= dt; if (this.heat >= 4 && this.stripT <= 0 && pl.speed > 18) { this.spikeStrip(pl); this.stripT = 28; }
    if (this.heat >= 4 && !this.heli) this.spawnHeli(pl); if (this.heat < 4 && this.heli && false) { }
    if (this.heli) this.heliAI(dt, pl);
    // evade
    if (this.state === "PURSUIT") { if (!seen && !heliSees && this.t > 8) { this.evadeT += dt * (this.hidden ? 3 : 1); if (this.evadeT > 3.5) { this.state = "EVADE"; this.hooks.onEvadeStart && this.hooks.onEvadeStart(); } } else this.evadeT = Math.max(0, this.evadeT - dt * 1.5); }
    else if (this.state === "EVADE") { if (seen || heliSees) { this.state = "PURSUIT"; this.evadeT = 3; this.hooks.onSpotted && this.hooks.onSpotted(); } else { this.evadeT += dt * (this.hidden ? 3 : 1); this.cool = clamp((this.evadeT - 3.5) / 20, 0, 1); if (this.evadeT > 23.5) this.escape(pl); } }
    // busted: stopped, hemmed in
    if (boxed >= 2 && pl.speed < 2.22 || (pl.dmg >= 100 && boxed >= 1)) { this.bustT += dt; if (this.bustT > 4.0) { this.state = "BUSTED"; this.hooks.onBusted && this.hooks.onBusted({ time: this.timeInPursuit, bounty: this.bounty, heat: this.heat }); } } else this.bustT = Math.max(0, this.bustT - dt * 0.7);
  }
  escape(pl) { const t = this.timeInPursuit; this.state = "COOLDOWN"; this.coolT = 4; this.hooks.onEvade && this.hooks.onEvade({ time: t, bounty: this.bounty, heat: this.heat, maxHeat: this.maxHeat }); for (const c of this.cops) c.patrol = false; if (this.heli) { this.scene.remove(this.heli.mesh.group); this.heli = null; } this.maxHeat = 0; }
  bust() { this.state = "BUSTED"; }
  reset(pl, keepCops = false) { for (const c of this.cops.slice()) this.removeCop(c); for (const b of this.blocks) this.root.remove(b); this.blocks = []; for (const s of this.strips) { s.alive = false; this.root.remove(s.mesh); } this.strips = []; this.world.spikes.length = 0; if (this.heli) { this.scene.remove(this.heli.mesh.group); this.heli = null; } this.state = "FREE_ROAM"; this.heat = 0; this.bounty = 0; this.evadeT = 0; this.maxHeat = 0; this.bustT = 0; this.cool = 0; this.patrols.length = 0; this.spawnT = 6; }
  spawnPursuer(pl) {
    const kinds = TIER[clamp(this.heat, 1, 5)], kind = kinds[Math.floor(this.R() * kinds.length)];
    const ram = this.heat >= 3 && kind === "suv" && this.R() < 0.6;
    for (let t = 0; t < 14; t++) {
      const fx = Math.sin(pl.h), fz = Math.cos(pl.h), back = ram ? false : this.R() < 0.8, dd = ram ? 180 : 170 + this.R() * 120, q = this.net.nearest(pl.x + (back ? -fx : fx) * dd + (this.R() - 0.5) * 120, pl.z + (back ? -fz : fz) * dd + (this.R() - 0.5) * 120, 60); if (!q) continue;
      const p = q.p, d = Math.hypot(p.x - pl.x, p.z - pl.z); if (d < 130 || Math.abs(p.y - pl.y) > 25 && d < 300) continue; if (!["highway", "highway2", "street4", "street2", "tunnel"].includes(p.road.kind)) continue;
      const toP = Math.atan2(pl.x - p.x, pl.z - p.z), ang = Math.atan2(p.tx, p.tz), h = ram ? toP : Math.abs(wrapPi(toP - ang)) < 1.57 ? ang : ang + Math.PI; const c = this.mkCop(kind, p.x + p.nx * 2, p.z + p.nz * 2, p.y, h); c.v.setSpeed(Math.min(30, pl.speed * 0.6)); c.role = ram ? "ram" : "trail"; return c;
    }
  }
  roadblock(pl) {
    const nr = this.net.nearest(pl.x, pl.z, 30); if (!nr) return; const r = nr.p.road, fwd = Math.sin(pl.h) * nr.p.tx + Math.cos(pl.h) * nr.p.tz >= 0 ? 1 : -1; let s = nr.p.s + fwd * clamp(pl.speed * 6.5, 260, 520); if (!r.closed && (s < 20 || s > r.len - 20)) return; const p = this.net.at(r, s);
    const lanes = Math.max(2, Math.floor(r.lanes / (r.div ? 2 : 1))), n = Math.min(4, 2 + (this.heat >= 4 ? 1 : 0) + (this.heat >= 5 ? 1 : 0)), gap = Math.floor(this.R() * n);
    const tn = Math.atan2(p.tx, p.tz) + Math.PI / 2;
    for (let i = 0; i < n; i++) { if (i === gap && n > 2) continue; const off = (i - (n - 1) / 2) * (r.hw * 2 - 2) / n; const kind = this.heat >= 5 && i % 2 ? "swat" : this.heat >= 4 ? "suv" : "patrol"; const c = this.mkCop(kind, p.x + p.nx * off, p.z + p.nz * off, p.y, tn + (i % 2 ? 0.25 : -0.25), true); c.block = true; c.mesh.red.visible = c.mesh.blue.visible = true; }
    this.hooks.onRoadblock && this.hooks.onRoadblock();
  }
  spikeStrip(pl) {
    const nr = this.net.nearest(pl.x, pl.z, 30); if (!nr) return; const r = nr.p.road, fwd = Math.sin(pl.h) * nr.p.tx + Math.cos(pl.h) * nr.p.tz >= 0 ? 1 : -1, s = nr.p.s + fwd * clamp(pl.speed * 5.2, 200, 420); if (!r.closed && (s < 20 || s > r.len - 20)) return; const p = this.net.at(r, s);
    const m = new THREE.Mesh(this.stripGeo, this.stripMat); m.scale.set(0.6, 1, r.hw * 1.5); m.position.set(p.x, p.y + 0.08, p.z); m.rotation.y = Math.atan2(p.tx, p.tz); this.root.add(m);
    const sp = { x: p.x, z: p.z, y: p.y, tx: p.tx, tz: p.tz, nx: p.nx, nz: p.nz, w: r.hw * 0.8, alive: true, mesh: m }; this.strips.push(sp); this.world.spikes.push(sp); this.hooks.onSpikes && this.hooks.onSpikes();
  }
  spawnHeli(pl) { const mesh = buildHeli(); this.scene.add(mesh.group); this.heli = { mesh, x: pl.x - Math.sin(pl.h) * 120, z: pl.z - Math.cos(pl.h) * 120, y: pl.y + 45, vx: 0, vz: 0, a: 0, rx: 0, ry: 0, rz: 0, h: pl.h }; this.hooks.onHeli && this.hooks.onHeli(); }
  heliAI(dt, pl) { const H = this.heli, tx = pl.x + pl.vx * 1.2 - Math.sin(pl.h) * 12, tz = pl.z + pl.vz * 1.2 - Math.cos(pl.h) * 12, dx = tx - H.x, dz = tz - H.z, d = Math.hypot(dx, dz) || 1; const sp = Math.min(d * 0.9 + 4, 62); H.vx += (dx / d * sp - H.vx) * Math.min(1, dt * 1.6); H.vz += (dz / d * sp - H.vz) * Math.min(1, dt * 1.6); H.x += H.vx * dt; H.z += H.vz * dt; H.y += (pl.y + 42 - H.y) * Math.min(1, dt); H.h += wrapPi(Math.atan2(pl.x - H.x, pl.z - H.z) - H.h) * Math.min(1, dt * 2); }
  updateProps(dt, pl) {
    for (const s of this.strips.slice()) { if (Math.hypot(s.x - pl.x, s.z - pl.z) > 300 && this.behind({ x: s.x, z: s.z }, pl, 60) || !s.alive) { s.alive = false; this.root.remove(s.mesh); this.strips.splice(this.strips.indexOf(s), 1); const i = this.world.spikes.indexOf(s); if (i >= 0) this.world.spikes.splice(i, 1); } }
  }
  render(alpha, time) {
    for (const c of this.cops) { const v = c.v.pose(alpha), g = c.mesh.group; g.position.set(v.rx, v.ry, v.rz); g.rotation.set(-(v.pitch || 0), v.rh, v.roll || 0, "YXZ"); if (c.patrol || c.dead || (c.block && false)) { if (c.dead) { c.mesh.red.visible = false; c.mesh.blue.visible = (time * 3 | 0) % 2 === 0; } continue; } const f = Math.floor(time * 7 + c.age * 3) % 2 === 0; c.mesh.red.visible = f; c.mesh.blue.visible = !f; }
    if (this.heli) { const H = this.heli, g = H.mesh.group; g.position.set(H.x, H.y, H.z); g.rotation.y = H.h; g.rotation.z = -H.vx * 0.004; H.mesh.rotor.rotation.y += 0.9; }
  }
  sirens(pl) { const out = [], rx = -Math.cos(pl.h), rz = Math.sin(pl.h); for (const c of this.cops) { if (c.dead || c.patrol || (c.block)) continue; const dx = c.v.x - pl.x, dz = c.v.z - pl.z, d = Math.hypot(dx, dz) || 1, vr = ((c.v.vx - pl.vx) * dx + (c.v.vz - pl.vz) * dz) / d; out.push({ d, pan: (dx * rx + dz * rz) / d, vr, type: c.kind === "federal" || c.kind === "swat" || c.kind === "rhino" ? 1 : 0 }); } out.sort((a, b) => a.d - b.d); return out.slice(0, 3); }
  heliInfo(pl) { return this.heli ? { d: Math.hypot(this.heli.x - pl.x, this.heli.z - pl.z) } : null; }
  nearestCop(pl) { let b = null, bd = 1e9; for (const c of this.cops) { if (c.dead || c.patrol || c.block) continue; const d = Math.hypot(c.v.x - pl.x, c.v.z - pl.z); if (d < bd) { bd = d; b = c; } } return b ? { c: b, d: bd } : null; }
}
function net_near(net, v, road) { let best = null, bd = 1e9; net.hash.query(v.x, v.z, 16, (p) => { if (p.road !== road) return; const d = (p.x - v.x) ** 2 + (p.z - v.z) ** 2; if (d < bd) { bd = d; best = p; } }); return best; }
