// Valoria AI: guards (Watchman, Rooftop Marksman, Armored Praetorian), the boss, civilians and story NPCs.
import * as THREE from "three";
import { makeHuman, pose } from "./chars";
import { wrapPi, clamp } from "./util";

export const CONE = (65 * Math.PI) / 180 / 2; // 65 degree vision cone (half angle)
export const STATS = {
  watch: { name: "Watchman", hp: 60, range: 20, walk: 1.9, run: 5.4, dmg: 16, reach: 2.0, tele: 0.55, cd: 1.5 },
  marks: { name: "Rooftop Marksman", hp: 45, range: 34, walk: 1.6, run: 3.8, dmg: 20, reach: 0, tele: 0.9, cd: 2.3 },
  praet: { name: "Armored Praetorian", hp: 130, range: 19, walk: 1.6, run: 3.9, dmg: 30, reach: 2.4, tele: 0.8, cd: 2.2 },
};
const coneGeo = (() => { const p = [0, 0, 0], idx = [], N = 22; for (let i = 0; i <= N; i++) { const a = -CONE + (2 * CONE * i) / N; p.push(Math.sin(a), 0, Math.cos(a)); if (i) idx.push(0, i, i + 1); } const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setIndex(idx); return g; })();
const coneMats = { 0: new THREE.MeshBasicMaterial({ color: "#ffd45a", transparent: true, opacity: 0.38, depthWrite: false, side: THREE.DoubleSide }), 1: new THREE.MeshBasicMaterial({ color: "#ff9a2e", transparent: true, opacity: 0.45, depthWrite: false, side: THREE.DoubleSide }), 2: new THREE.MeshBasicMaterial({ color: "#ff3a2a", transparent: true, opacity: 0.55, depthWrite: false, side: THREE.DoubleSide }) };

export class Guard { reinf: any; g: any; kind: any; S: any; x: any; y: any; z: any; yaw: any; hp: any; max: any; state: any; aware: any; last: any; route: any; wi: any; wait: any; armored: any; stun: any; dead: any; poison: any; atk: any; cd: any; t: any; speed: any; searchT: any; susT: any; escort: any; off: any; post: any; tag: any; flash: any; counterable: any; discovered: any; seeing: any; tele: any; vx: any; vz: any; home: any; rig: any; cone: any; 
  constructor(g, kind, x, z, y = 0, o: any = {}) {
    this.g = g; this.kind = kind; this.S = STATS[kind]; this.x = x; this.y = y; this.z = z; this.yaw = o.yaw || 0; this.hp = this.max = this.S.hp; this.state = o.route ? "patrol" : "idle"; this.aware = 0; this.last = null; this.route = o.route || null; this.wi = 0; this.wait = 0;
    this.armored = kind === "praet"; this.stun = 0; this.dead = false; this.poison = 0; this.atk = null; this.cd = 1; this.t = Math.random() * 10; this.speed = 0; this.searchT = 0; this.susT = 0; this.escort = o.escort || null; this.off = o.off || [0, 0]; this.post = { x, z, yaw: this.yaw }; this.tag = o.tag || null; this.flash = 0; this.counterable = false; this.discovered = false; this.seeing = false; this.tele = 0; this.vx = 0; this.vz = 0; this.home = o.home || null;
    this.rig = makeHuman(kind); g.scene.add(this.rig); this.cone = new THREE.Mesh(coneGeo, coneMats[0]); this.cone.visible = false; this.cone.renderOrder = 5; g.scene.add(this.cone);
  }
  get scan() { return this.state === "idle" || this.state === "patrol" ? Math.sin(this.t * 0.9) * 0.75 : 0; }
  sees(g, dx, dz, d) {
    const P = g.P, S = this.S; let range = S.range * (P.crouch ? 0.65 : P.sprint ? 1.15 : 1);
    if (P.hidden) range = 1.4; if (P.smoked) range = 0; else if (P.blended && !P.sprint) range = Math.min(range, 7);
    if (d > range) return 0; const ang = Math.abs(wrapPi(Math.atan2(dx, dz) - (this.yaw + this.scan))), peri = d < 3.2;
    if (!(ang < CONE || peri || (this.state === "combat" && ang < 1.9))) return 0;
    if (g.col.blocked(this.x, this.y + 1.6, this.z, P.x, P.y + 1.1, P.z)) return 0;
    return clamp(1.3 - d / range, 0.15, 1) * (peri ? 1.5 : 1);
  }
  hear(x, z, amt) { if (this.dead || this.state === "combat") return; this.aware = Math.max(this.aware, Math.min(0.95, this.aware + amt)); this.last = { x, z }; }
  alarm(x, z) { if (this.dead) return; this.last = { x, z }; if (this.state !== "combat") { this.aware = Math.max(this.aware, 0.82); this.state = "search"; this.searchT = 9; } }
  moveTo(tx, tz, spd, dt) {
    const dx = tx - this.x, dz = tz - this.z, d = Math.hypot(dx, dz); if (d < 0.05) { this.speed = 0; return true; }
    const want = Math.atan2(dx, dz), da = wrapPi(want - this.yaw); this.yaw += clamp(da, -6 * dt, 6 * dt); if (Math.abs(da) > 1.2 && spd > 2) spd *= 0.3;
    const st = Math.min(d, spd * dt); let nx = this.x + Math.sin(this.yaw) * st, nz = this.z + Math.cos(this.yaw) * st;
    this.g.col.near(nx, nz, 1, (s) => { if (s.y1 > this.y + 0.7 && nx > s.x0 - 0.4 && nx < s.x1 + 0.4 && nz > s.z0 - 0.4 && nz < s.z1 + 0.4 && (s.y0 || 0) < this.y + 1.5) { const px = Math.min(nx - s.x0 + 0.4, s.x1 + 0.4 - nx), pz = Math.min(nz - s.z0 + 0.4, s.z1 + 0.4 - nz); if (px < pz) nx += (nx < (s.x0 + s.x1) / 2 ? -px : px); else nz += (nz < (s.z0 + s.z1) / 2 ? -pz : pz); } });
    this.x = nx; this.z = nz; this.speed = spd; return d < 0.3;
  }
  face(x, z, dt, rate = 5) { const da = wrapPi(Math.atan2(x - this.x, z - this.z) - this.yaw); this.yaw += clamp(da, -rate * dt, rate * dt); }
  update(dt) {
    const g = this.g, P = g.P; this.t += dt; this.speed = 0;
    if (this.dead) { this.animate(dt); return; }
    this.y = g.col.groundAt(this.x, this.z, 0.35, this.y + 0.1, 0.7) || (this.y > 0.3 ? this.y : 0); if (this.state === "combat" && this.kind !== "marks") this.y = g.col.groundAt(this.x, this.z, 0.35, this.y + 0.1, 0.7);
    if (this.poison > 0) { this.poison -= dt; if (this.poison <= 0) { this.kill("poison"); return; } this.moveTo(this.x + Math.sin(this.t * 2) * 3, this.z + Math.cos(this.t * 1.7) * 3, 1.2, dt); this.animate(dt); return; }
    if (this.stun > 0) { this.stun -= dt; if (this.stun <= 0) this.counterable = false; this.animate(dt); return; }
    const dx = P.x - this.x, dz = P.z - this.z, d = Math.hypot(dx, dz), mult = 1 + (g.save.notor / 100) * 0.7;
    const see = P.dead ? 0 : this.sees(g, dx, dz, d); this.seeing = see > 0;
    if (see > 0) { this.aware = Math.min(1, this.aware + see * mult * (P.blended && !P.sprint ? 0.35 : 1) * (P.sprint ? 1.5 : 1) * 1.1 * dt); this.last = { x: P.x, z: P.z }; }
    else this.aware = Math.max(0, this.aware - (this.state === "combat" ? 0.05 : 0.13) * dt);
    // bodies
    if (this.state !== "combat") for (const b of g.guards) if (b.dead && !b.discovered && Math.hypot(b.x - this.x, b.z - this.z) < 15 && Math.abs(wrapPi(Math.atan2(b.x - this.x, b.z - this.z) - (this.yaw + this.scan))) < CONE * 1.4 && !g.col.blocked(this.x, this.y + 1.6, this.z, b.x, b.y + 0.4, b.z)) { b.discovered = true; this.alarm(b.x, b.z); this.aware = 0.8; g.sound && g.sound.notice(); g.toast("A guard found a body"); }
    if (this.state === "combat") { if (this.aware < 0.12 && !this.seeing) { this.state = "search"; this.searchT = 10; } }
    else if (this.aware >= 1) { this.state = "combat"; this.atk = null; this.cd = 0.6; g.onAlert(this); }
    else if (this.aware >= 0.75 && this.state !== "search") { this.state = "search"; this.searchT = 9; }
    else if (this.aware >= 0.3 && (this.state === "patrol" || this.state === "idle")) { this.state = "sus"; this.susT = 3; g.sound && g.sound.notice(); }
    if (this.state === "sus") { if (this.last) this.face(this.last.x, this.last.z, dt, 3); this.susT -= dt; if (this.aware < 0.15 && this.susT <= 0) this.state = this.route ? "patrol" : "idle"; }
    else if (this.state === "search") { this.searchT -= dt; if (this.last) { if (this.kind === "marks" || this.moveTo(this.last.x, this.last.z, this.S.walk * 1.5, dt)) { this.yaw += Math.sin(this.t * 1.5) * dt * 1.6; } if (this.kind === "marks" && this.last) this.face(this.last.x, this.last.z, dt, 2); } if (this.searchT <= 0 && this.aware < 0.4) { this.state = this.route ? "patrol" : "idle"; this.last = null; } }
    else if (this.state === "combat") this.fight(dt, d, dx, dz);
    else if (this.state === "patrol") { if (!this.route && !(this.escort && !this.escort.dead)) { this.state = "idle"; } else if (this.escort && !this.escort.dead) { this.moveTo(this.escort.x + this.off[0], this.escort.z + this.off[1], this.escort.speed > 0.5 ? this.escort.speed + 0.3 : 0.8, dt); } else if (this.wait > 0) this.wait -= dt; else { const w = this.route[this.wi]; if (this.moveTo(w[0], w[1], this.S.walk, dt)) { this.wi = (this.wi + 1) % this.route.length; this.wait = 1 + Math.random() * 2; } } }
    else if (this.state === "idle") { if (this.kind === "marks") { this.yaw = this.post.yaw + Math.sin(this.t * 0.35) * 1.2; } else this.face(this.post.x + Math.sin(this.post.yaw), this.post.z + Math.cos(this.post.yaw), dt, 2); }
    this.animate(dt);
  }
  fight(dt, d, dx, dz) {
    const g = this.g, P = g.P, S = this.S; this.cd -= dt;
    if (this.atk) { const A = this.atk; A.t += dt; this.face(P.x, P.z, dt, A.t < S.tele * 0.7 ? 4 : 0.5); this.tele = clamp(A.t / S.tele, 0, 1);
      if (A.t >= S.tele && !A.done) { A.done = true; if (this.kind === "marks") g.fireBolt(this); else g.enemyStrike(this, S.dmg, d < S.reach * 1.3); }
      if (this.atk === A && A.t >= S.tele + 0.45) { this.atk = null; this.cd = S.cd * (0.8 + Math.random() * 0.5); this.tele = 0; } return; }
    if (this.kind === "marks") { this.face(P.x, P.z, dt, 3); if (this.cd <= 0 && d < 38 && !P.dead && !g.col.blocked(this.x, this.y + 1.6, this.z, P.x, P.y + 1.1, P.z)) this.atk = { t: 0 }; if (d > 44) this.moveTo(P.x, P.z, S.run, dt); return; }
    if (d > S.reach * 0.85) { this.moveTo(P.x, P.z, S.run, dt); const off = g.guards.find((o) => o !== this && !o.dead && o.state === "combat" && Math.hypot(o.x - this.x, o.z - this.z) < 1.1); if (off) { this.x += (this.x - off.x) * dt; this.z += (this.z - off.z) * dt; } } else { this.face(P.x, P.z, dt, 8); if (this.cd <= 0 && !P.dead) this.atk = { t: 0 }; }
  }
  hurt(dmg, how) { if (this.dead) return false; this.hp -= dmg; this.flash = 0.2; if (this.g.sound) this.g.sound.gHurt(); if (this.state !== "combat") { this.aware = 1; this.state = "combat"; this.g.onAlert(this); } if (this.hp <= 0) { this.kill(how); return true; } return false; }
  kill(how) { if (this.dead) return; this.dead = true; this.state = "dead"; this.atk = null; this.cone.visible = false; if (this.g.sound) this.g.sound.gDie(); this.g.onKill(this, how); }
  stunFor(t) { this.stun = t; this.atk = null; this.counterable = true; this.tele = 0; }
  animate(dt) {
    const st = this.state === "combat" ? "c" : ""; let atk = -1, atkType = 0;
    if (this.atk) { const q = this.atk.t / this.S.tele; atk = clamp(q < 1 ? q * 0.35 : 0.35 + ((this.atk.t - this.S.tele) / 0.45) * 0.65, 0, 1); atkType = this.kind === "praet" ? 1 : 0; if (this.kind === "marks") atk = -1; }
    pose(this.rig.userData.rig, { t: this.t, speed: Math.min(1.3, this.speed / 5), atk, atkType, stun: this.stun > 0, aim: this.kind === "marks" && this.atk, dead: this.dead ? 1 : undefined }, dt);
    this.rig.position.set(this.x, this.y + (this.dead ? 0.12 : 0), this.z); this.rig.rotation.y = this.yaw;
    const r = this.rig.userData.rig; if (this.flash > 0) { this.flash -= dt; } if (this.tele > 0 && !this.dead) { r.torso.material.emissive && r.torso.material.emissive.set(0x551100); } else if (r.torso.material.emissive) r.torso.material.emissive.set(0x000000);
    const sense = this.g.sense && !this.dead; this.cone.visible = !!sense; if (sense) { this.cone.position.set(this.x, this.y + 0.08, this.z); this.cone.rotation.y = this.yaw + this.scan; const rg = this.S.range; this.cone.scale.set(rg, 1, rg); this.cone.material = coneMats[this.state === "combat" ? 2 : this.state === "sus" || this.state === "search" ? 1 : 0]; }
  }
  dispose() { this.g.scene.remove(this.rig); this.g.scene.remove(this.cone); }
}

// ---- the boss: Magistrate Cassian Vane (a static GLB sculpture, animated by code) ------------------------------------------------
export class Boss { g: any; kind: any; S: any; isBoss: any; model: any; x: any; z: any; y: any; yaw: any; hp: any; max: any; dead: any; state: any; aware: any; stun: any; armored: any; atk: any; cd: any; t: any; phase: any; speed: any; counterable: any; discovered: any; active: any; tele: any; rig: any; cone: any; vx: any; vz: any; summoned: any; shock: any; flash: any; fall: any; poison: any; mats: any; light: any; ring: any; 
  opts: any; arena: any;
  constructor(g, model, x, z, y, opts: any = {}) {
    this.opts = opts; this.arena = opts.arena || [70.2, 80.3, 141, 175.3];
    this.g = g; this.kind = "boss"; this.S = { name: opts.name || "Magistrate Cassian Vane", range: 40, reach: opts.reach || 3.7 }; this.isBoss = true; this.model = model; this.x = x; this.z = z; this.y = y; this.yaw = Math.PI; this.hp = this.max = opts.hp || 460; this.dead = false; this.state = "idle"; this.aware = 0; this.stun = 0; this.armored = true; this.atk = null; this.cd = 2; this.t = 0; this.phase = 1; this.speed = 0; this.counterable = false; this.discovered = true; this.active = false; this.tele = 0; this.rig = model; this.cone = { visible: false }; this.vx = 0; this.vz = 0; this.summoned = false; this.shock = null; this.flash = 0; this.fall = 0; this.poison = 0;
    if (opts.tint) { model.traverse((o) => { if (o.isMesh && o.material) { o.material = Array.isArray(o.material) ? o.material.map((m) => m.clone()) : o.material.clone(); (Array.isArray(o.material) ? o.material : [o.material]).forEach((m) => { if (m.color) m.color.multiply(new THREE.Color(opts.tint)); }); } }); }
    g.scene.add(model); this.mats = []; model.traverse((o) => { if (o.isMesh && o.material) { if (Array.isArray(o.material)) o.material.forEach((m) => this.mats.push(m)); else this.mats.push(o.material); } }); this.mats = [...new Set(this.mats)]; this.mats.forEach((m) => { if (m.emissive) { m.emissive.setRGB(0.05, 0.035, 0.03); m.userData.e0 = m.emissive.clone(); } });
    this.light = new THREE.PointLight(opts.glow || "#ff3a1a", 0, 14, 2); g.scene.add(this.light);
    const rg = new THREE.RingGeometry(0.5, 1, 40); rg.rotateX(-Math.PI / 2); this.ring = new THREE.Mesh(rg, new THREE.MeshBasicMaterial({ color: "#ff6a2a", transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide })); g.scene.add(this.ring);
  }
  hear() {} alarm() {} stunFor(t) { if (this.atk && this.atk.type === "slam" && this.atk.t < 1.2) return; this.stun = Math.min(t, 1.4); this.atk = null; this.counterable = true; this.tele = 0; this.cd = 1; }
  glow(a) { this.mats.forEach((m) => { if (m.emissive) { const e = m.userData.e0 || new THREE.Color(0); m.emissive.setRGB(e.r + a * 0.6, e.g + a * 0.08, e.b + a * 0.02); } }); }
  hurt(dmg, how) { if (this.dead || !this.active) return false; this.hp -= dmg; this.flash = 0.15; if (this.hp <= this.max * 0.6 && !this.summoned) { this.summoned = true; this.phase = 2; this.g.summonDeck(this); } if (this.hp <= this.max * 0.3) this.phase = 3; if (this.hp <= 0) { this.kill(how); return true; } return false; }
  kill(how) { if (this.dead) return; this.dead = true; this.state = "dead"; this.atk = null; this.light.intensity = 0; this.glow(0); this.g.onKill(this, how); }
  update(dt) {
    const g = this.g, P = g.P; this.t += dt; this.speed = 0;
    if (this.dead) { this.fall = Math.min(1, this.fall + dt * 0.8); this.draw(dt); return; }
    if (!this.active) { this.draw(dt); return; }
    const dx = P.x - this.x, dz = P.z - this.z, d = Math.hypot(dx, dz), rage = this.phase === 3 ? 1.3 : 1;
    if (this.stun > 0) { this.stun -= dt; if (this.stun <= 0) this.counterable = false; this.draw(dt); return; }
    this.cd -= dt * rage;
    if (this.atk) {
      const A = this.atk; A.t += dt; const tele = A.tele * (this.phase === 3 ? 0.8 : 1); this.tele = clamp(A.t / tele, 0, 1);
      if (A.t < tele) { if (A.type !== "lunge" || A.t < tele * 0.6) this.face(P.x, P.z, dt, A.type === "swing" ? 3.5 : 1.8); this.glow(this.tele * 0.8); this.light.intensity = this.tele * 2.5; }
      else if (A.type === "swing") { if (!A.done) { A.done = true; g.sound && g.sound.slash(); g.enemyStrike(this, 30 * (this.opts.dmg || 1), d < this.S.reach + 0.6, "boss"); } if (A.t > tele + 0.7) this.endAtk(); }
      else if (A.type === "lunge") { const k = (A.t - tele) / 0.38; if (k < 1) { const sp = 28 * dt, nx = this.x + Math.sin(this.yaw) * sp, nz = this.z + Math.cos(this.yaw) * sp; if (!g.col.blocked(nx, this.y + 1, nz, nx, this.y + 1, nz) && nx > this.arena[0] - 0.2 && nx < this.arena[1] + 0.2 && nz > this.arena[2] && nz < this.arena[3] + 0.2) { this.x = nx; this.z = nz; } if (!A.done && d < 2.4) { A.done = true; g.enemyStrike(this, 34 * (this.opts.dmg || 1), true, "boss"); } } else { if (!A.done) { A.done = true; } if (A.t > tele + 0.38 + 0.7) this.endAtk(); } }
      else if (A.type === "slam") { if (!A.done) { A.done = true; g.sound && g.sound.thud(0.5); this.shock = { t: 0, x: this.x, z: this.z }; g.shake(0.7); if (d < 5.8 && P.y < this.y + 0.9 && !(P.iframes > 0)) g.hurtPlayer(38 * (this.opts.dmg || 1), "boss"); } if (A.t > tele + 0.8) this.endAtk(); }
    } else {
      this.light.intensity = Math.max(0, this.light.intensity - dt * 6); this.glow(0);
      if (d > 3.2) { const sp = 3.3 * rage * (this.opts.spd || 1); this.face(P.x, P.z, dt, 4); const nx = this.x + Math.sin(this.yaw) * sp * dt, nz = this.z + Math.cos(this.yaw) * sp * dt; if (nx > this.arena[0] && nx < this.arena[1] && nz > this.arena[2] && nz < this.arena[3]) { this.x = nx; this.z = nz; } this.speed = sp; } else this.face(P.x, P.z, dt, 6);
      if (this.cd <= 0 && !P.dead) { const r = Math.random(); const type = d < 4.2 ? (r < 0.62 ? "swing" : "slam") : d < 13 ? (r < 0.65 ? "lunge" : "swing") : "lunge"; if (type === "swing" && d > 4.4) { this.cd = 0.2; } else this.atk = { type, t: 0, tele: type === "swing" ? 0.78 : type === "lunge" ? 0.95 : 1.25 }; }
    }
    if (this.shock) { this.shock.t += dt; } this.draw(dt);
  }
  endAtk() { this.atk = null; this.cd = (1.4 + Math.random() * 0.9) * (this.phase === 3 ? 0.7 : 1); this.tele = 0; }
  face(x, z, dt, rate) { const da = wrapPi(Math.atan2(x - this.x, z - this.z) - this.yaw); this.yaw += clamp(da, -rate * dt, rate * dt); }
  draw(dt) {
    const m = this.model, t = this.t; let lean = 0, lift = 0, sway = Math.sin(t * 2.2) * 0.02, sc = 1;
    if (this.dead) { m.rotation.x = -this.fall * 1.45; m.position.set(this.x, this.y - this.fall * 0.4, this.z); m.rotation.y = this.yaw; return; }
    if (this.speed > 0) { lean = 0.1; lift = Math.abs(Math.sin(t * 6)) * 0.12; sway = Math.sin(t * 6) * 0.07; }
    const A = this.atk; if (A) { const tele = A.tele * (this.phase === 3 ? 0.8 : 1), q = clamp(A.t / tele, 0, 1); if (A.t < tele) { lean = -0.35 * q; lift = 0.25 * q + (A.type === "slam" ? q * 2.4 : 0); } else { const k = clamp((A.t - tele) / 0.3, 0, 1); lean = 0.55 * (1 - k * 0.5); lift = A.type === "slam" ? Math.max(0, 2.4 * (1 - k * 4)) : 0; } }
    if (this.stun > 0) { lean = -0.25; sway = Math.sin(t * 28) * 0.06; }
    m.position.set(this.x, this.y + lift + (this.active ? 0 : 0), this.z); m.rotation.set(lean, this.yaw, sway); this.light.position.set(this.x, this.y + 2.6, this.z);
    if (this.shock) { const s = this.shock, k = s.t / 0.5; if (k < 1) { this.ring.position.set(s.x, this.y + 0.1, s.z); this.ring.scale.set(1 + k * 6, 1, 1 + k * 6); this.ring.material.opacity = 0.7 * (1 - k); } else { this.ring.material.opacity = 0; this.shock = null; } }
    if (this.flash > 0) this.flash -= dt;
  }
  dispose() { this.g.scene.remove(this.model); this.g.scene.remove(this.light); this.g.scene.remove(this.ring); }
}

// ---- story NPC (informant, clerk, courier, tax collector, heralds): simple rig, one route ------------------------------------------
export class Npc { g: any; kind: any; role: any; x: any; y: any; z: any; yaw: any; hp: any; dead: any; route: any; wi: any; speed: any; spd: any; t: any; follow: any; panic: any; wait: any; caged: any; name: any; looted: any; flee: any; rig: any; discovered: any; loop: any; arrived: any; 
  constructor(g, kind, role, x, z, y = 0, o: any = {}) { this.g = g; this.kind = kind; this.role = role; this.x = x; this.y = y; this.z = z; this.yaw = o.yaw || 0; this.hp = o.hp || 40; this.dead = false; this.route = o.route || null; this.wi = 0; this.speed = 0; this.spd = o.spd || 1.7; this.t = Math.random() * 9; this.follow = false; this.panic = 0; this.wait = 0; this.caged = !!o.caged; this.name = o.name || role; this.looted = false; this.flee = !!o.flee; this.rig = makeHuman(kind, o.look || (role === "pia" ? "duel" : role === "courier" ? "trav" : "noble")); g.scene.add(this.rig); this.discovered = false; this.loop = o.loop !== false; this.arrived = false; }
  update(dt) {
    const g = this.g, P = g.P; this.t += dt; this.speed = 0;
    if (!this.dead) {
      let spd = this.spd;
      if (this.follow) { const d = Math.hypot(P.x - this.x, P.z - this.z); if (d > 2.6) { this.go(P.x, P.z, Math.min(6, 2 + d * 0.9), dt); } else this.face(P.x, P.z, dt); }
      else if (this.flee) { const d = Math.hypot(P.x - this.x, P.z - this.z); if (d < 20 || this.panic > 0) spd = this.spd * 1.5; this.runRoute(spd, dt); }
      else if (this.route && !this.caged) { if (this.panic > 0) { this.panic -= dt; spd *= 1.8; } this.runRoute(spd, dt); }
    }
    pose(this.rig.userData.rig, { t: this.t, speed: Math.min(1.3, this.speed / 5), dead: this.dead ? 1 : undefined, stun: this.caged && !this.dead }, dt); this.rig.position.set(this.x, this.y + (this.dead ? 0.12 : 0), this.z); this.rig.rotation.y = this.yaw;
  }
  runRoute(spd, dt) { if (this.wait > 0) { this.wait -= dt; return; } const w = this.route[this.wi]; if (this.go(w[0], w[1], spd, dt)) { if (this.wi === this.route.length - 1 && !this.loop) { this.arrived = true; return; } this.wi = (this.wi + 1) % this.route.length; this.wait = this.loop ? 0.5 + Math.random() * 1.5 : 0; } }
  face(x, z, dt) { this.yaw += clamp(wrapPi(Math.atan2(x - this.x, z - this.z) - this.yaw), -5 * dt, 5 * dt); }
  go(tx, tz, spd, dt) { const dx = tx - this.x, dz = tz - this.z, d = Math.hypot(dx, dz); if (d < 0.4) return true; const da = wrapPi(Math.atan2(dx, dz) - this.yaw); this.yaw += clamp(da, -7 * dt, 7 * dt); const st = Math.min(d, spd * dt); let nx = this.x + Math.sin(this.yaw) * st, nz = this.z + Math.cos(this.yaw) * st; this.g.col.near(nx, nz, 1, (s) => { if (s.y1 > 0.8 && nx > s.x0 - 0.35 && nx < s.x1 + 0.35 && nz > s.z0 - 0.35 && nz < s.z1 + 0.35) { const px = Math.min(nx - s.x0 + 0.35, s.x1 + 0.35 - nx), pz = Math.min(nz - s.z0 + 0.35, s.z1 + 0.35 - nz); if (px < pz) nx += (nx < (s.x0 + s.x1) / 2 ? -px : px); else nz += (nz < (s.z0 + s.z1) / 2 ? -pz : pz); } }); this.x = nx; this.z = nz; this.speed = spd; return false; }
  hurt(dmg) { if (this.dead) return false; this.hp -= dmg; this.panic = 6; if (this.hp <= 0) { this.dead = true; this.g.onKill(this, "npc"); return true; } return false; }
  dispose() { this.g.scene.remove(this.rig); }
}

// ---- civilians: walk the street grid, flee from fights ---------------------------------------------------------------------------------
const STR = [-108, -72, -36, 0, 36, 72, 108];
export function newCitizen(R) { const ax = R() < 0.5, s = STR[(R() * 7) | 0], o = (R() - 0.5) * 5; const c = { x: ax ? (R() - 0.5) * 230 : s + o, z: ax ? s + o : (R() - 0.5) * 230, dir: R() < 0.5 ? 1 : -1, ax, lane: s + o, yaw: 0, speed: 0, spd: 0.9 + R() * 0.8, s: 0.95 + R() * 0.1, panic: 0, dead: false }; return c; }
export function updateCitizen(c, dt, g, R) {
  if (c.dead) return; let spd = c.spd; if (c.panic > 0) { c.panic -= dt; spd *= 3.4; }
  const pos = c.ax ? c.x : c.z, prev = pos; let np = pos + c.dir * spd * dt; const nx = c.ax ? np : c.lane, nz = c.ax ? c.lane : np;
  let hit = false; g.col.near(nx, nz, 1, (s) => { if (s.y1 > 0.7 && nx > s.x0 - 0.4 && nx < s.x1 + 0.4 && nz > s.z0 - 0.4 && nz < s.z1 + 0.4) hit = true; });
  if (hit || Math.abs(np) > 128 || (!c.ax && np > 128)) { c.dir *= -1; np = prev; }
  else { for (const s of STR) if ((prev - s) * (np - s) <= 0 && R() < 0.35 && c.panic <= 0) { if (c.ax) { c.x = s + (R() - 0.5) * 3; c.lane = c.x; np = c.z; } else { c.z = s + (R() - 0.5) * 3; c.lane = c.z; np = c.x; } c.ax = !c.ax; c.dir = R() < 0.5 ? 1 : -1; break; } }
  if (c.ax) c.x = np; else c.z = np; c.yaw = c.ax ? (c.dir > 0 ? Math.PI / 2 : -Math.PI / 2) : (c.dir > 0 ? 0 : Math.PI); c.speed = spd;
}
