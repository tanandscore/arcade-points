// 18 pursuit breakers: structures beside the road that collapse across it when the player drives through their trigger volume.
// Debris blocks the road, every police car in the blast radius is immobilised, and the player earns a big bounty.
import * as THREE from "three";
import { clamp, rng, TAU } from "./util";
import { terrainH } from "./roads";

const M = {
  steel: new THREE.MeshStandardMaterial({ color: 0x8f959c, roughness: 0.55, metalness: 0.6 }), rust: new THREE.MeshStandardMaterial({ color: 0x7a4a32, roughness: 0.8, metalness: 0.3 }),
  tank: new THREE.MeshStandardMaterial({ color: 0xcfd3d6, roughness: 0.5, metalness: 0.3 }), wood: new THREE.MeshStandardMaterial({ color: 0x8b6a3e, roughness: 0.9 }), red: new THREE.MeshStandardMaterial({ color: 0xc43c2a, roughness: 0.6 }),
  sign: null, yellow: new THREE.MeshStandardMaterial({ color: 0xe0b020, roughness: 0.6 }), blue: new THREE.MeshStandardMaterial({ color: 0x2f62b8, roughness: 0.6 }),
};
const bx = (w, h, d, m, x, y, z) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); return o; };
const cy = (r, h, m, x, y, z, seg = 12, rx = 0) => { const o = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, seg), m); o.position.set(x, y, z); if (rx) o.rotation.x = rx; return o; };
const BUILD = {
  watertower: () => [...[[-2.5, -2.5], [2.5, -2.5], [-2.5, 2.5], [2.5, 2.5]].map(([x, z]) => bx(0.7, 13, 0.7, M.steel, x, 6.5, z)), cy(4.2, 5.5, M.tank, 0, 15.7, 0, 16), (() => { const c = new THREE.Mesh(new THREE.ConeGeometry(4.4, 2.2, 16), M.rust); c.position.set(0, 19.6, 0); return c; })(), bx(5, 0.4, 5, M.steel, 0, 12.8, 0)],
  silo: () => [cy(3.4, 18, M.tank, -3.6, 9, 0, 14), cy(3.4, 18, M.tank, 3.6, 9, 0, 14), bx(4, 1, 1, M.rust, 0, 16, 0), bx(1, 18, 1, M.steel, 0, 9, 3.6)],
  gantry: () => [bx(0.9, 9, 0.9, M.steel, -13, 4.5, 0), bx(0.9, 9, 0.9, M.steel, 13, 4.5, 0), bx(28, 0.9, 1.0, M.steel, 0, 9, 0), bx(10, 3.2, 0.3, M.rust, -5, 6.6, 0.3), bx(10, 3.2, 0.3, M.rust, 6, 6.6, 0.3)],
  lumber: () => { const o = []; for (let r = 0; r < 4; r++) for (let c = 0; c < 6 - r; c++) o.push(cy(0.55, 7, M.wood, (c - (5 - r) / 2) * 1.15, 0.6 + r * 1.0, 0, 8, Math.PI / 2)); return o; },
  scaffold: () => { const o = []; for (let i = 0; i <= 4; i++) o.push(bx(0.25, 14, 0.25, M.steel, -6 + i * 3, 7, 0)); for (let j = 1; j <= 4; j++) o.push(bx(12.4, 0.25, 0.25, M.steel, 0, j * 3.4, 0)); for (let i = 0; i < 4; i++) o.push(bx(0.15, 4.6, 0.15, M.yellow, -4.5 + i * 3, 3.4 * (1 + i % 3) - 1.7, 0.3)); return o; },
  containers: () => [bx(12, 2.6, 2.5, M.red, 0, 1.3, 0), bx(12, 2.6, 2.5, M.blue, 0.4, 3.9, 0), bx(12, 2.6, 2.5, M.yellow, -0.3, 6.5, 0), bx(12, 2.6, 2.5, M.rust, 6, 1.3, 3)],
};
const SPECS = [
  ["belt", 0.06, 1, "gantry"], ["belt", 0.16, -1, "silo"], ["belt", 0.30, 1, "watertower"], ["belt", 0.47, -1, "lumber"], ["belt", 0.60, 1, "gantry"], ["belt", 0.74, -1, "scaffold"], ["belt", 0.88, 1, "containers"],
  ["accE", 0.55, 1, "watertower"], ["accS", 0.62, -1, "silo"], ["artA", 0.45, 1, "scaffold"], ["artA", 0.78, -1, "lumber"], ["artB", 0.5, 1, "watertower"], ["artC", 0.4, -1, "silo"],
  ["eight", 0.12, 1, "containers"], ["docks", 0.42, -1, "lumber"], ["docks", 0.8, 1, "gantry"], ["coreH2", 0.5, 1, "scaffold"], ["parkway", 0.45, -1, "watertower"],
];
export class PursuitBreakers {
  constructor(scene, net, solids, fx, audio) {
    this.scene = scene; this.net = net; this.solids = solids; this.fx = fx; this.audio = audio; this.list = []; this.root = new THREE.Group(); scene.add(this.root);
    const R = rng(77);
    const clear = (r, x, z, y, rad) => { let ok = true; net.hash.query(x, z, rad + 16, (q) => { if (q.road !== r && Math.hypot(q.x - x, q.z - z) < q.road.hw + rad + 3 && Math.abs(q.y - y) < 8) ok = false; }); if (ok) { const hits = []; solids.collide(x, z, rad, y, hits); if (hits.length) ok = false; } return ok; };
    for (const [rid, f0, side, type] of SPECS) {
      const r = net.byId[rid]; if (!r) continue; let f = f0, p, off, x, z, y, found = false;
      for (const df of [0, 0.02, -0.02, 0.04, -0.04, 0.07, -0.07, 0.1, -0.1, 0.15, -0.15]) { f = clamp(f0 + df, 0.04, 0.96); p = net.at(r, r.len * f); off = type === "gantry" ? 0 : (r.hw + 6) * side; x = p.x + p.nx * off; z = p.z + p.nz * off; y = p.y; if (type === "gantry" ? true : clear(r, x, z, y, 9)) { found = true; break; } }
      if (!found) continue;
      const parts = BUILD[type](), g = new THREE.Group(); g.position.set(x, y, z); const ang = Math.atan2(p.tx, p.tz) + Math.PI / 2; g.rotation.y = ang; parts.forEach((m) => g.add(m)); this.root.add(g);
      const item = { type, x, y, z, g, parts, state: "idle", t: 0, r: type === "gantry" ? 15 : 10, road: r, side, dir: [-p.nx * side, -p.nz * side], name: ({ watertower: "Water tower", silo: "Fuel silos", gantry: "Sign gantry", lumber: "Lumber stack", scaffold: "Stadium scaffold", containers: "Container stack" })[type], debris: [], cool: 0, tx: p.tx, tz: p.tz };
      parts.forEach((m) => { m.userData.home = m.position.clone(); m.userData.hq = m.quaternion.clone(); });
      // while standing, the structure is solid (except the sign gantry, which spans the road)
      item.solid = type === "gantry" ? [] : [solids.addBox(x, z, type === "lumber" ? 8 : 9, 5, ang, "breaker", 16, y - 1)];
      this.list.push(item);
    }
  }
  update(dt, player, cops, hooks, pursuing) {
    const pl = player;
    for (const b of this.list) {
      const dx = b.x - pl.x, dz = b.z - pl.z, d2 = dx * dx + dz * dz;
      b.g.visible = d2 < 1000 * 1000;
      if (b.state === "idle") {
        if (pursuing && d2 < b.r * b.r && Math.abs(pl.y - b.y) < 6) this.trigger(b, pl, cops, hooks);
      } else if (b.state === "falling") {
        b.t += dt; let still = true;
        for (const m of b.parts) { const u = m.userData; if (u.rest) continue; u.vy -= 22 * dt; m.position.addScaledVector(u.v, dt); m.position.y += u.vy * dt; m.rotation.x += u.w[0] * dt; m.rotation.z += u.w[1] * dt; const wy = b.g.position.y + m.position.y; const gy = terrainH(b.x + m.position.x, b.z + m.position.z) + 0.3; if (wy < Math.max(gy, b.y) + 0.3 && u.vy < 0) { u.rest = true; m.position.y = Math.max(gy, b.y) + 0.3 - b.g.position.y; this.fx.dust(b.x + m.position.x, b.y + 0.5, b.z + m.position.z, 2); } else still = false; }
        if (b.t > 1.6 && !b.debris.length) { for (const m of b.parts) { const wp = new THREE.Vector3(); m.getWorldPosition(wp); b.debris.push(this.solids.addBox(wp.x, wp.z, 3.2, 2.2, Math.random() * 3, "debris", 2.2, wp.y - 1)); } }
        if (still && b.t > 2.2) { b.state = "down"; b.t = 0; }
      } else if (b.state === "down") { b.t += dt; if (b.t > 240 && d2 > 700 * 700) this.reset(b); }
    }
  }
  trigger(b, pl, cops, hooks) {
    b.state = "falling"; b.t = 0; for (const o of b.solid) o.alive = false; this.audio.boom(); this.fx.boom(b.x, b.y, b.z, 50); this.fx.dust(b.x, b.y, b.z, 40);
    const dir = b.type === "gantry" ? [0, 0] : b.dir;
    for (const m of b.parts) { const u = m.userData; u.rest = false; const k = 4 + Math.random() * 10; u.v = new THREE.Vector3(((dir[0] * k) + (Math.random() - 0.5) * 6), 0, ((dir[1] * k) + (Math.random() - 0.5) * 6)); u.v.applyAxisAngle(new THREE.Vector3(0, 1, 0), -b.g.rotation.y); u.vy = 2 + Math.random() * 6; u.w = [(Math.random() - 0.5) * 6, (Math.random() - 0.5) * 6]; if (b.type === "gantry") { u.vy = -1; u.v.set(0, 0, 0); } }
    let n = 0; for (const c of cops) { if (c.dead || c.v.disabled > 20) continue; if (Math.hypot(c.v.x - b.x, c.v.z - b.z) < 34 + (b.type === "gantry" ? 8 : 0)) { c.v.disabled = 12; c.wrecked = true; c.v.dmg = 100; n++; } }
    hooks.onBreaker && hooks.onBreaker(b, n);
  }
  reset(b) { b.state = "idle"; b.t = 0; for (const m of b.parts) { m.position.copy(m.userData.home); m.quaternion.copy(m.userData.hq); m.userData.rest = false; } for (const d of b.debris) d.alive = false; b.debris = []; for (const o of b.solid) o.alive = true; }
  resetAll() { for (const b of this.list) if (b.state !== "idle") this.reset(b); }
}
