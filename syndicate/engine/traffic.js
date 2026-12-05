// Civilian traffic: physics-driven cars that follow road lanes and render through one InstancedMesh per vehicle kind.
import * as THREE from "three";
import { clamp, rng, TAU, wrapPi } from "./util";
import { Vehicle, drive } from "./physics";
import { vehicleGeometry, VEH_KINDS } from "./vehicles";
import { bakeTraffic, carReady, TRAFFIC_MODELS } from "./art";

const KINDS = [["sedan", 5], ["hatch", 3], ["suv", 3], ["van", 2], ["truck", 1.2], ["bus", 0.8]];
const COLORS = ["#d8d8d4", "#2a2e36", "#9aa4ae", "#7a1f1f", "#1f3f7a", "#d6c27a", "#3a5a3a", "#b8b8b8", "#e8e4d8", "#6b4a2a"];
export class Traffic {
  constructor(scene, world, net, count = 34) {
    this.scene = scene; this.world = world; this.net = net; this.cars = []; this.R = rng(99); this.count = count; this.inst = {}; this.near = new Map();
    this.glb = {}; this.keys = {};
    for (const [k] of KINDS) { for (const f of TRAFFIC_MODELS[k] || []) { if (!carReady(f)) continue; const parts = bakeTraffic(f, VEH_KINDS[k].len, scene, count + 4); if (parts && parts.length) { this.glb[k + ":" + f] = parts; (this.keys[k] = this.keys[k] || []).push(k + ":" + f); } } }
    for (const [k] of KINDS) { if (this.keys[k]) continue; const g = vehicleGeometry(k), m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.5, metalness: 0.35, envMapIntensity: 0.9 }); const im = new THREE.InstancedMesh(g, m, count + 4); im.count = 0; im.frustumCulled = false; scene.add(im); this.inst[k] = im; }
    this.roads = net.roads.filter((r) => ["highway", "highway2", "street4", "street2", "tunnel"].includes(r.kind) && r.id !== "strip");
    this.weights = this.roads.map((r) => r.len); this.W = this.weights.reduce((a, b) => a + b, 0);
  }
  pickKind() { let t = this.R() * KINDS.reduce((a, k) => a + k[1], 0); for (const [k, w] of KINDS) { if ((t -= w) < 0) return k; } return "sedan"; }
  spawn(px, pz, minD = 150, maxD = 460) {
    for (let tries = 0; tries < 30; tries++) {
      const a = this.R() * TAU, d = minD + this.R() * (maxD - minD), q = this.net.nearest(px + Math.cos(a) * d, pz + Math.sin(a) * d, 60); if (!q) continue;
      const r = q.p.road; if (!this.roads.includes(r)) continue; const dist = Math.hypot(q.p.x - px, q.p.z - pz); if (dist < minD * 0.8) continue;
      const dir = this.R() < 0.5 ? 1 : -1, lpd = Math.max(1, Math.floor(r.lanes / 2)), li = Math.floor(this.R() * lpd), base = r.div ? 1.4 : 0.5, lw = (r.hw - base - 0.6) / lpd, off = base + (li + 0.5) * lw;
      const p = this.net.at(r, q.p.s), kind = this.pickKind(), K = VEH_KINDS[kind]; const nx = p.nx * (dir > 0 ? 1 : -1), nz = p.nz * (dir > 0 ? 1 : -1);
      const v = new Vehicle({ kind, team: "traffic", x: p.x + nx * off, z: p.z + nz * off, y: p.y, h: Math.atan2(p.tx * dir, p.tz * dir), len: K.len, wid: K.wid, spec: { mass: kind === "bus" ? 9000 : kind === "truck" ? 6000 : kind === "van" || kind === "suv" ? 2100 : 1300, accel: 0.6, grip: 0.9, top: 0.5, auto: true } });
      v.setSpeed(r.speed * 0.2); this.world.add(v);
      const ks = this.keys[kind], file = ks ? ks[Math.floor(this.R() * ks.length)] : null; const car = { v, road: r, s: p.s, dir, off, kind, file, color: new THREE.Color(this.R.pick ? COLORS[Math.floor(this.R() * COLORS.length)] : "#aaa"), want: Math.min(r.speed, 110) * (0.28 + this.R() * 0.12), stuck: 0, hitT: 0, nm: 99, age: 0 };
      this.cars.push(car); return car;
    }
    return null;
  }
  remove(c) { this.world.remove(c.v); const i = this.cars.indexOf(c); if (i >= 0) this.cars.splice(i, 1); }
  update(dt, player, evts) {
    const px = player.x, pz = player.z;
    while (this.cars.length < this.count) { if (!this.spawn(px, pz)) break; }
    for (let i = this.cars.length - 1; i >= 0; i--) {
      const c = this.cars[i], v = c.v; c.age += dt; const dx = v.x - px, dz = v.z - pz, d = Math.hypot(dx, dz);
      if (d > 560 || (c.hitT > 14) || c.stuck > 7 || v.y < -30) { this.remove(c); continue; }
      if (v.dmg > 3 && c.hitT === 0) c.hitT = 0.01; if (c.hitT > 0) { c.hitT += dt; v.ctrl.throttle = 0; v.ctrl.brake = 0.4; continue; }
      const nr = this.net.nearest(v.x, v.z, 24); if (nr && nr.p.road === c.road) c.s = nr.p.s;
      const look = 9 + v.speed * 0.8, q = this.net.at(c.road, c.s + c.dir * look), sgn = c.dir > 0 ? 1 : -1, tx = q.x + q.nx * sgn * c.off, tz = q.z + q.nz * sgn * c.off;
      // slow for a vehicle ahead
      let want = c.want; const fx = Math.sin(v.h), fz = Math.cos(v.h);
      for (const o of this.cars) { if (o === c) continue; const ox = o.v.x - v.x, oz = o.v.z - v.z, l = ox * fx + oz * fz; if (l > 0 && l < 26 && Math.abs(ox * -fz + oz * fx) < 2.6) want = Math.min(want, Math.max(0, o.v.speed - 2 + (l - 9) * 0.5)); }
      { const ox = player.x - v.x, oz = player.z - v.z, l = ox * fx + oz * fz; if (l > 0 && l < 28 && Math.abs(ox * -fz + oz * fx) < 2.6) want = Math.min(want, Math.max(0, player.speed - 2 + (l - 9) * 0.5)); }
      drive(v, tx, tz, want, { k: 1.5 }); c.stuck = v.speed < 0.8 && want > 3 ? c.stuck + dt : 0;
      if (!c.road.closed && (c.s < 4 && c.dir < 0 || c.s > c.road.len - 4 && c.dir > 0)) c.stuck += dt * 2;
      // near miss tracking against the player
      const pd = Math.hypot(dx, dz); if (pd < 8 && player.speed > 24) { c.nm = Math.min(c.nm, pd); if (pd < 2.3) c.nm = -1; } else if (c.nm !== 99) { if (c.nm > 0 && c.nm < 3.6) evts && evts.nearMiss && evts.nearMiss(c, c.nm); c.nm = 99; }
    }
  }
  render(alpha = 1) {
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), sc = new THREE.Vector3(1, 1, 1), p = new THREE.Vector3(); const n = {};
    for (const c of this.cars) {
      const key = c.file || c.kind, parts = c.file ? this.glb[c.file] : [this.inst[c.kind]], cap = parts[0].instanceMatrix.count, i = n[key] || 0; if (i >= cap) continue; n[key] = i + 1;
      const v = c.v.pose(alpha); e.set(-(v.pitch || 0), v.rh, v.roll || 0, "YXZ"); q.setFromEuler(e); p.set(v.rx, v.ry, v.rz); m4.compose(p, q, sc);
      for (const im of parts) { im.setMatrixAt(i, m4); if (!c.file) im.setColorAt(i, c.color); }
    }
    for (const k in this.inst) { const im = this.inst[k]; im.count = n[k] || 0; im.visible = im.count > 0; im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true; }
    for (const key in this.glb) for (const im of this.glb[key]) { im.count = n[key] || 0; im.visible = im.count > 0; im.instanceMatrix.needsUpdate = true; }
  }
}
