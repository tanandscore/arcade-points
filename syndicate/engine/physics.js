// Arcade vehicle physics at a fixed 60 Hz step. The same solver drives the player, rivals, police and traffic, so a cop that hits a wall
// loses speed exactly like the player does. Everything is tuned so that the car feels heavy and planted at 300+ km/h.
import { clamp, lerp, TAU, wrapPi, smooth } from "./util";

export const GEARS = [22.96, 35.04, 47.56, 61.46, 76.83, 94];            // top speed of each gear in m/s (6th is about 338 km/h)
const ACC = [13.6, 11.2, 8.2, 6.2, 4.6, 3.4];               // push in each gear in m/s^2
const IDLE = 1000, RED = 8800, G = 9.81;
const R_LEN = 1.45, RAD = 1.08;                              // collision circles: centre +-1.45m, radius 1.08m
const torque = (f) => 0.55 + 0.45 * Math.sin(clamp(f, 0, 1) * 2.2 + 0.25) * (1 - smooth(0.92, 1.0, f) * 0.9);

export const defaultSpec = () => ({ mass: 1500, accel: 1, top: 1, grip: 1, brake: 1, steer: 1, nos: 1, nosCap: 1, turbo: 0.12, gearbox: 0, drift: 1, aero: 0, height: 0, auto: true });

export class Vehicle {
  constructor(opts = {}) {
    this.kind = opts.kind || "car"; this.spec = { ...defaultSpec(), ...(opts.spec || {}) };
    this.x = opts.x || 0; this.z = opts.z || 0; this.y = opts.y || 0; this.h = opts.h || 0; this.vx = 0; this.vz = 0; this.vy = 0; this.yr = 0;
    this.pitch = 0; this.roll = 0; this.air = 0; this.ground = true; this.surf = null; this.road = null; this.tunnel = false;
    this.ctrl = { throttle: 0, brake: 0, steer: 0, hand: 0, nos: 0, up: false, down: false };
    this.steerS = 0; this.rpm = IDLE; this.gear = 1; this.boost = 0; this.nos = 100; this.nosOn = false; this.shift = 0; this.perfect = 0;
    this.hp = opts.hp ?? 100; this.dmg = 0; this.wreck = false; this.tire = 0; this.slip = 0; this.drifting = false; this.driftT = 0; this.wheelRot = 0; this.brakeHeat = 0; this.heat = 0;
    this.mass = this.spec.mass; this.massMul = 1; this.gripMul = 1; this.parked = !!opts.parked; this.team = opts.team || "none"; this.id = opts.id || 0; this.radius = RAD; this.len = opts.len || 4.7; this.wid = opts.wid || 2.0;
    this.speed = 0; this.fwdSpeed = 0; this.latSpeed = 0; this.ev = []; this.ghost = 0; this.stuck = 0; this.lastSurfY = 0; this.skid = 0; this.bump = 0;
    this.px = this.rx = this.x; this.py = this.ry = this.y; this.pz = this.rz = this.z; this.ph = this.rh = this.h; this.tag = opts.tag || null; this.owner = opts.owner || null; this.disabled = 0; this.fixedGear = null;
  }
  get fx() { return Math.sin(this.h); } get fz() { return Math.cos(this.h); }
  place(x, z, h, y) { this.x = x; this.z = z; this.h = h; this.vx = this.vz = this.vy = this.yr = 0; if (y !== undefined) this.y = y; }
  setSpeed(v) { this.vx = Math.sin(this.h) * v; this.vz = Math.cos(this.h) * v; }
  wheelPts() { const f = [Math.sin(this.h), Math.cos(this.h)], r = [-f[1], f[0]], L = this.len * 0.34, W = this.wid * 0.46; return [[this.x + f[0] * L - r[0] * W, this.z + f[1] * L - r[1] * W], [this.x + f[0] * L + r[0] * W, this.z + f[1] * L + r[1] * W], [this.x - f[0] * L - r[0] * W, this.z - f[1] * L - r[1] * W], [this.x - f[0] * L + r[0] * W, this.z - f[1] * L + r[1] * W]]; }

  pose(a) { const k = a < 0 ? 0 : a > 1 ? 1 : a; this.rx = this.px + (this.x - this.px) * k; this.ry = this.py + (this.y - this.py) * k; this.rz = this.pz + (this.z - this.pz) * k; this.rh = this.ph + wrapPi(this.h - this.ph) * k; return this; }
  step(dt, W) { // W = PhysicsWorld
    this.px = this.x; this.py = this.y; this.pz = this.z; this.ph = this.h;
    const s = this.spec, c = this.ctrl, wet = W.wet || 0;
    const fx = Math.sin(this.h), fz = Math.cos(this.h), rx = -fz, rz = fx;
    let vf = this.vx * fx + this.vz * fz, vl = this.vx * rx + this.vz * rz; const sp = Math.hypot(this.vx, this.vz);
    if (this.disabled > 0) { this.disabled -= dt; c.throttle = 0; c.brake = 1; c.steer = 0; c.nos = 0; }
    if (this.blown) { c.throttle = 0; c.nos = 0; }
    if (this.parked) { c.throttle = 0; c.brake = 1; }
    const tireK = this.tire > 0 ? 0.55 : 1, hpK = 1;
    // surface under the wheels
    const wp = this.wheelPts(); let sy = 0, onRoadN = 0, ys = [0, 0, 0, 0], tun = false;
    for (let i = 0; i < 4; i++) { const q = W.net.surfaceAt(wp[i][0], wp[i][1], this.y + 0.4); ys[i] = q.y; sy += q.y; if (q.road) onRoadN++; if (q.tunnel) tun = true; if (i === 0) this.road = q.road; }
    sy /= 4; this.tunnel = tun; this.offroad = onRoadN === 0;
    const front = (ys[0] + ys[1]) / 2, rear = (ys[2] + ys[3]) / 2, left = (ys[0] + ys[2]) / 2, right = (ys[1] + ys[3]) / 2;
    const tp = Math.atan2(front - rear, this.len * 0.68), tr = Math.atan2(left - right, this.wid * 0.92);
    // powertrain
    const g = this.gear, top = GEARS[g - 1] * s.top * (this.nosOn ? 1.14 : 1) * tireK * (1 - s.aero * 0.02), frac = clamp(vf / top, 0, 1.2);
    if (s.auto) { if (vf > GEARS[g - 1] * s.top * 0.87 && g < 6 && this.shift <= 0) { this.gear++; this.shift = 0.16 - s.gearbox * 0.02; this.ev.push({ k: "shift", up: true, perfect: false }); } else if (g > 1 && vf < GEARS[g - 2] * s.top * 0.72 && this.shift <= 0) { this.gear--; this.shift = 0.12; this.ev.push({ k: "shift", up: false }); } }
    else { if (c.up && g < 6 && this.shift <= 0) { const nr = (this.rpm - IDLE) / (RED - IDLE), q = nr >= 0.88 && nr <= 0.96 ? "PERFECT" : nr > 0.96 ? "OVERREV" : nr >= 0.78 ? "GOOD" : "EARLY", ok = q === "PERFECT"; this.gear++; this.shift = 0.14 - s.gearbox * 0.02 + (q === "EARLY" ? 0.08 : q === "OVERREV" ? 0.12 : 0); this.perfect = ok ? 1 : 0; this.ev.push({ k: "shift", up: true, perfect: ok, q }); c.up = false; } if (c.down && g > 1 && this.shift <= 0) { this.gear--; this.shift = 0.1; c.down = false; } }
    if (this.fixedGear) this.gear = this.fixedGear;
    if (this.shift > 0) this.shift -= dt;
    const gripBase = (this.ground ? 1 : 0.1) * s.grip * this.gripMul * (1 - wet * 0.14) * (this.offroad ? 0.72 : 1) * tireK;
    let thr = c.throttle; if (this.wreck) thr = 0;
    // reverse
    let a = 0;
    if (c.brake > 0.05 && vf < 1.0 && thr < 0.05 && !this.parked && this.disabled <= 0) a = -9.5 * c.brake * (vf > -16 ? 1 : 0);
    else if (thr > 0.02 && this.shift <= 0) {
      const gi = clamp(g - 1, 0, 5), perf = s.accel * (this.nosOn ? 1 : 1), rpmFrac = clamp(vf / (GEARS[gi] * s.top), 0, 1.05);
      a = ACC[gi] * perf * torque(rpmFrac) * thr * (1 - smooth(0.88, 1.03, rpmFrac) * 1.0) * (1 + this.boost * s.turbo);
      a = Math.min(a, 14.2 * gripBase * (0.85 + 0.2 * clamp(g / 3, 0, 1)) * (g === 1 ? 1.15 : 1.35));  // traction limit
      if (sp > 75) a *= 1 - s.aero * 0.01;
    }
    if (this.nosOn) a *= 1 + 0.48 * s.nos * (1 + 0.06 * (s.nosCap - 1));
    // brakes
    let brk = 0; if (vf > 0.6 && c.brake > 0.05) brk = 12.8 * s.brake * c.brake * gripBase; if (c.hand > 0.1 && vf > 1) brk += 4.5 * c.hand;
    this.brakeHeat = clamp(this.brakeHeat + (brk > 6 ? brk * dt * 0.09 : -dt * 0.5), 0, 1);
    // drag, rolling resistance, slope, off-road drag
    const drag = 0.00017 * sp * sp * (1 - s.aero * 0.015) + 0.06 + (this.offroad ? 2.3 + sp * 0.03 : 0) + (this.ground ? 0 : 0);
    const slope = -G * Math.sin(tp) * 0.9;
    let nv = vf + (a - Math.sign(vf) * (drag + (vf > 0 ? brk : 0)) + slope) * dt;
    if (vf > 0 && nv < 0 && brk > 0 && a >= 0) nv = 0; if (vf < 0 && c.brake < 0.05 && thr > 0.02) nv += 8 * dt;
    vf = nv; if (vf < 0 && vf < -16) vf = -16; if (this.parked || this.disabled > 0) vf *= 1 - Math.min(1, 3.2 * dt);
    // steering (speed-sensitive wheel angle, smoothed)
    const maxSt = lerp(0.6, 0.06 + 0.015 * (s.steer - 1), smooth(0, 46, Math.abs(vf))) * (s.steer || 1); // wheel angle shrinks quickly with speed, like a real car
    const tgt = c.steer * maxSt, rate = lerp(5.0, 2.4, smooth(10, 70, Math.abs(vf)));
    this.steerS += clamp(tgt - this.steerS, -rate * dt * maxSt * 2.2, rate * dt * maxSt * 2.2);
    // yaw: bicycle model + handbrake kick + drift assist
    const wb = 2.7; let yawT = -Math.tan(this.steerS) * vf / wb * (this.ground ? 1 : 0.25);
    const slipA = Math.atan2(vl, Math.max(2.5, Math.abs(vf))); this.slip = slipA;
    if (c.hand > 0.1 && Math.abs(vf) > 9) yawT += -c.steer * 1.25 * c.hand * clamp(Math.abs(vf) / 30, 0, 1.1) * s.drift;
    if (Math.abs(vf) > 12 && this.ground) { // counter-steer assist: pull the nose back towards where the car is travelling
      const align = -slipA * (c.hand > 0.1 ? 0.35 : 1.7) * smooth(10, 40, Math.abs(vf)) * (1.2 - Math.min(1, Math.abs(c.steer)) * 0.5); yawT += clamp(align, -1.1, 1.1) * (vf > 0 ? 1 : -1) * -1 * -1;
    }
    // the tyres can only turn the car as hard as their grip allows (lateral g = speed x yaw rate); without this the car spun at speed
    if (c.hand <= 0.1 && this.ground) { const ym = (gripBase * G * 2.1) / Math.max(6, Math.abs(vf)); yawT = clamp(yawT, -ym, ym); }
    this.yr += clamp(yawT - this.yr, -7 * dt, 7 * dt) * (this.ground ? 1 : 0.2) * (1 - 0) ; if (this.ground) this.yr *= 1 - Math.min(1, 0.6 * dt);
    // lateral grip: kill sideways velocity up to the grip limit; past it the car slides (drift)
    const handK = c.hand > 0.1 ? 0.26 : 1, aLat = gripBase * G * 1.62 * handK * (this.spec.drift > 1 && c.hand > 0.1 ? 1.0 : 1) * (1 + s.aero * 0.012 * clamp(sp / 60, 0, 1.5));
    const need = Math.abs(vl) * 14, dv = Math.min(need, aLat) * dt; vl -= Math.sign(vl) * Math.min(Math.abs(vl), dv);
    this.drifting = Math.abs(slipA) > 0.16 && sp > 12 && this.ground; this.driftT = this.drifting ? this.driftT + dt : Math.max(0, this.driftT - dt * 3);
    this.skid = this.ground ? clamp((Math.abs(slipA) - 0.12) * 2.4 + (brk > 9 ? 0.45 : 0) + (a > 11 && vf < 25 ? 0.35 : 0), 0, 1) : 0;
    this.vx = fx * vf + rx * vl; this.vz = fz * vf + rz * vl;   // world velocity stays put while the nose turns: that gap IS the slip angle
    this.h += this.yr * dt;
    this.fwdSpeed = vf; this.latSpeed = vl;
    // turbo / nos
    const wantBoost = thr > 0.6 ? 1 : 0; this.boost += (wantBoost - this.boost) * Math.min(1, dt * (wantBoost ? 1.1 : 3.2)); if (this._thrPrev > 0.8 && thr < 0.2 && this.boost > 0.55) { this.ev.push({ k: "bov", v: this.boost }); this.boost *= 0.3; } this._thrPrev = thr;
    if (c.nos && this.nos > 0 && thr > 0.1 && !this.wreck) { this.nosOn = true; this.nos = Math.max(0, this.nos - 22 / s.nosCap * dt); if (this.nos <= 0) this.nosOn = false; } else this.nosOn = false;
    if (!this.nosOn) this.nos = Math.min(100, this.nos + (this.drifting ? 7.5 : sp > 31.9 ? 3.5 : 0) * dt);
    // rpm
    const gi = clamp(this.gear - 1, 0, 5), tr0 = clamp(Math.abs(vf) / (GEARS[gi] * s.top), 0, 1.02), tgtRpm = this.shift > 0 ? IDLE + (RED - IDLE) * tr0 * 0.55 : IDLE + (RED - IDLE) * tr0 + thr * 900 * (1 - tr0);
    this.rpm += (Math.min(RED, tgtRpm) - this.rpm) * Math.min(1, dt * 14); if (!s.auto && this.rpm >= RED * 0.995) this.rpm = RED * (0.9915 + Math.sin(performance_now() * 0.05) * 0.0085);
    if (this.dragHeat && !s.auto) { this.heat = clamp(this.heat + (this.rpm > RED * 0.97 && c.throttle > 0.5 ? dt * 0.35 : -dt * 0.15), 0, 1); if (this.heat >= 1) this.blown = true; } else this.heat = clamp(this.heat + (this.rpm > RED * 0.97 ? dt * 0.04 : -dt * 0.08), 0, 1);
    // integrate position
    const ox = this.x, oz = this.z; this.x += this.vx * dt; this.z += this.vz * dt;
    // vertical: follow the surface, fly off crests
    const ride = sy;
    if (this.ground) {
      if (ride < this.y - 0.18 - Math.abs(vf) * 0.012) { this.ground = false; this.vy = (ride - this.lastSurfY) / Math.max(dt, 1e-4) * 0.9 + 0; this.vy = clamp(Math.min(this.vy, vf * Math.sin(tp) * 0.8), -3, 40); } else { this.vy = 0; this.y += clamp(ride - this.y, -1.2, 1.4); }
    }
    if (!this.ground) { this.air += dt; this.vy -= 21 * dt; this.y += this.vy * dt; if (this.y <= ride) { const imp = -this.vy; this.y = ride; if (imp > 3.5) { this.ev.push({ k: "land", v: imp }); this.bump = Math.min(1, imp / 12); this.vx *= 0.97; this.vz *= 0.97; } this.vy = 0; this.ground = true; this.air = 0; } }
    this.lastSurfY = ride;
    this.pitch += (tp - this.pitch) * Math.min(1, dt * 9); this.roll += (tr - this.roll) * Math.min(1, dt * 9);
    this.speed = Math.hypot(this.vx, this.vz); this.wheelRot += vf * dt / 0.36;
    if (this.bump > 0) this.bump = Math.max(0, this.bump - dt * 2.5);
  }
}
const performance_now = () => (typeof performance !== "undefined" ? performance.now() : Date.now());

export class PhysicsWorld {
  constructor(net, solids) { this.net = net; this.solids = solids; this.vehicles = []; this.wet = 0; this.spikes = []; this.hits = []; this.tmp = []; this.onEvent = () => {}; this.statics = []; }
  add(v) { this.vehicles.push(v); return v; }
  remove(v) { const i = this.vehicles.indexOf(v); if (i >= 0) this.vehicles.splice(i, 1); }
  step(dt) {
    const V = this.vehicles;
    for (const v of V) { if (v.skip) continue; v.step(dt, this); }
    // vehicle vs world
    for (const v of V) { if (v.skip) continue; this.collideWorld(v); }
    // vehicle vs vehicle (3 circles each)
    for (let i = 0; i < V.length; i++) { const a = V[i]; if (a.skip) continue; for (let j = i + 1; j < V.length; j++) { const b = V[j]; if (b.skip) continue; if (Math.abs(a.x - b.x) > 6 || Math.abs(a.z - b.z) > 6 || Math.abs(a.y - b.y) > 3.2) continue; if (a.ghost > 0 || b.ghost > 0) continue; this.collidePair(a, b); } }
    // spike strips
    for (const sp of this.spikes) { if (!sp.alive) continue; for (const v of V) { if (v.skip || v.tire > 0 || v.kind === "heli") continue; const dx = v.x - sp.x, dz = v.z - sp.z, l = dx * sp.tx + dz * sp.tz, d = dx * sp.nx + dz * sp.nz; if (Math.abs(l) < 2.2 && Math.abs(d) < sp.w && Math.abs(v.y - sp.y) < 2.5) { v.tire = 1; v.tireT = 14; this.onEvent({ k: "spike", v }); } } }
    for (const v of V) { if (v.tire > 0) { v.tireT -= dt; if (v.tireT <= 0) v.tire = 0; } }
  }
  circles(v) { const fx = Math.sin(v.h), fz = Math.cos(v.h); return [[v.x + fx * R_LEN * v.len / 4.7, v.z + fz * R_LEN * v.len / 4.7], [v.x, v.z], [v.x - fx * R_LEN * v.len / 4.7, v.z - fz * R_LEN * v.len / 4.7]]; }
  collideWorld(v) {
    const C = this.circles(v), hits = this.tmp; let worst = 0, wn = null, wcx = 0;
    for (let k = 0; k < 3; k++) {
      this.solids.collide(C[k][0], C[k][1], v.radius * (v.wid / 2.0), v.y, hits);
      for (const h of hits) { v.x += h.nx * h.depth; v.z += h.nz * h.depth; C[k][0] += h.nx * h.depth; C[k][1] += h.nz * h.depth; const vn = v.vx * h.nx + v.vz * h.nz; if (vn < 0) { const e = 0.12; v.vx -= (1 + e) * vn * h.nx; v.vz -= (1 + e) * vn * h.nz; v.vx *= 0.985; v.vz *= 0.985; v.yr += (k === 0 ? 1 : k === 2 ? -1 : 0) * (h.nx * Math.cos(v.h) - h.nz * Math.sin(v.h)) * vn * 0.04; if (-vn > worst) { worst = -vn; wn = h; wcx = k; } } if (h.o.tag === "wallsoft" || h.o.tag === "barrier") h.o.hit = (h.o.hit || 0) + 1; }
      const sx = C[k][0], sz = C[k][1];
      if (sx < -2205 || sx > 2205 || sz < -2205 || terrainSea(this.net, sx, sz)) { const nx = sx < -2205 ? 1 : sx > 2205 ? -1 : 0, nz = sz < -2205 ? 1 : 0; let ux = nx, uz = nz; if (!nx && !nz) { const l = Math.hypot(v.x, v.z) || 1; ux = -v.x / l; uz = -v.z / l; } const vn = v.vx * ux + v.vz * uz; if (vn < 0) { v.vx -= 1.3 * vn * ux; v.vz -= 1.3 * vn * uz; worst = Math.max(worst, -vn); v.x += ux * 0.5; v.z += uz * 0.5; } }
    }
    if (worst > 1.5) { const dmg = worst * worst * 0.0016 * (v.team === "player" ? 1 : 1); v.dmg = Math.min(100, v.dmg + dmg); this.onEvent({ k: "wall", v, speed: worst, tag: wn && wn.o.tag, o: wn && wn.o }); v.bump = Math.min(1, worst / 20); }
  }
  collidePair(a, b) {
    if (a.team === "traffic" && b.team === "traffic") return;
    const A = this.circles(a), B = this.circles(b), ma = a.mass * a.massMul, mb = b.mass * b.massMul, inA = a.parked && !a.hit ? 1e5 : 1;
    let best = null;
    for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) {
      const dx = B[j][0] - A[i][0], dz = B[j][1] - A[i][1], d = Math.hypot(dx, dz), rr = (a.radius * a.wid / 2 + b.radius * b.wid / 2) * 0.97;
      if (d < rr && d > 1e-4) { const depth = rr - d; if (!best || depth > best.depth) best = { nx: dx / d, nz: dz / d, depth, px: (A[i][0] + B[j][0]) / 2, pz: (A[i][1] + B[j][1]) / 2, i, j }; }
    }
    if (!best) return;
    const iA = a.parked && !a.touched ? 0.02 : 1 / ma, iB = b.parked && !b.touched ? 0.02 : 1 / mb, tot = iA + iB;
    a.x -= best.nx * best.depth * (iA / tot); a.z -= best.nz * best.depth * (iA / tot); b.x += best.nx * best.depth * (iB / tot); b.z += best.nz * best.depth * (iB / tot);
    const rvx = b.vx - a.vx, rvz = b.vz - a.vz, vn = rvx * best.nx + rvz * best.nz;
    if (vn < 0) {
      const e = 0.28, j = -(1 + e) * vn / tot; a.vx -= best.nx * j * iA; a.vz -= best.nz * j * iA; b.vx += best.nx * j * iB; b.vz += best.nz * j * iB;
      const ta = (best.i - 1) * (best.nx * Math.cos(a.h) - best.nz * Math.sin(a.h)), tb = (best.j - 1) * (best.nx * Math.cos(b.h) - best.nz * Math.sin(b.h));
      a.yr += ta * -vn * 0.05 * (iA / tot); b.yr -= tb * -vn * 0.05 * (iB / tot);
      const sev = -vn; a.touched = b.touched = true;
      if (sev > 1.2) { a.dmg = Math.min(100, a.dmg + sev * sev * 0.0016 * (iB / tot) * 2); b.dmg = Math.min(100, b.dmg + sev * sev * 0.0016 * (iA / tot) * 2); this.onEvent({ k: "car", a, b, speed: sev, x: best.px, z: best.pz, nx: best.nx, nz: best.nz }); a.bump = Math.min(1, sev / 18); b.bump = Math.min(1, sev / 18); }
    }
  }
}
function terrainSea(net, x, z) { return net.surfaceAt(x, z, 1e4).y < -1.2 && !net.surfaceAt(x, z, 1e4).road && !(z > -760 && z < -650 && x > -600 && x < 100); }

// ------------------------------------------------------------------------------------------------ AI driver (shared by rivals, police and traffic)
// target: [x,z]; wantSpeed in m/s. Returns nothing; writes to v.ctrl
export function drive(v, tx, tz, wantSpeed, opt = {}) {
  const dx = tx - v.x, dz = tz - v.z, ang = wrapPi(Math.atan2(dx, dz) - v.h), c = v.ctrl;
  const k = opt.k ?? 1.9; c.steer = clamp(-ang * k * (1 + 8 / (6 + v.speed)), -1, 1);
  const err = wantSpeed - v.fwdSpeed; c.throttle = err > 0 ? clamp(err * 0.5, 0, 1) : 0; c.brake = err < -1.5 ? clamp(-err * 0.18, 0, 1) : 0;
  if (Math.abs(ang) > 1.2 && v.speed > 6) { c.throttle *= 0.3; c.brake = Math.max(c.brake, 0.3); }
  if (v.fwdSpeed < 2 && wantSpeed > 4 && Math.abs(ang) > 2.2) { c.throttle = 0; c.brake = 1; c.steer = -c.steer; } // reverse out when facing the wrong way
  c.hand = opt.hand || 0; c.nos = opt.nos ? 1 : 0;
}
