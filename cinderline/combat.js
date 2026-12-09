"use client";
// Cinderline: the playable battle. A third-person squad shooter in a night plaza, five waves of Ash Cult raiders, brutes and a boss.
// People are Cinderline's own animated models (rogue hero, hazmat raiders, orc brutes and warlord); the plaza and buildings are the real city library.
import { THREE, clearScene, mesh, glowMesh, sprite, rnd, clamp, lerp } from "@/threeplay/core";
import { realFigure } from "@/threeplay/realChars";
import { buildPlaza } from "@/skyguard/city";
import { CIN_ART, CIN_TEX } from "./cityart";
import { MOODS } from "@/skyguard/fly";

export const WAVES = [
  { name: "First Contact", raiders: 4, brutes: 0 },
  { name: "Crossfire", raiders: 6, brutes: 0 },
  { name: "Heavy Hands", raiders: 5, brutes: 2 },
  { name: "Ash Storm", raiders: 8, brutes: 3 },
  { name: "The Ash Warden", raiders: 3, brutes: 0, boss: true },
];
const KINDS = {
  raider: { key: "ci_raider", h: 1.85, hp: 45, speed: 4.2, r: 0.55, score: 100, dmg: 7, fire: [1.6, 2.8], range: [12, 20] },
  brute: { key: "ci_brute", h: 2.15, hp: 230, speed: 4.6, r: 0.8, score: 260, dmg: 15, melee: 1.9, cd: 1.1 },
  boss: { key: "ci_boss", h: 3.1, hp: 1500, speed: 3.6, r: 1.25, score: 2500, dmg: 22, melee: 3.2, cd: 1.6, boss: true },
};
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const MAG = 30, RELOAD = 1.5, FIRE_GAP = 0.095, SENS = 0.0024;

function makeRifle() { // an "arc carbine": dark plated body with a glowing cell, not a copy of any real firearm
  const g = new THREE.Group();
  const body = mesh(new THREE.BoxGeometry(0.1, 0.16, 0.78), 0x23262e, { metal: 0.7, rough: 0.35 }); body.position.z = 0.1; g.add(body);
  const barrel = mesh(new THREE.CylinderGeometry(0.03, 0.04, 0.5, 8), 0x3a3f4a, { metal: 0.8, rough: 0.3 }); barrel.rotation.x = Math.PI / 2; barrel.position.set(0, 0.03, 0.62); g.add(barrel);
  const cell = glowMesh(new THREE.BoxGeometry(0.07, 0.07, 0.3), 0x7fe8ff, 2.2); cell.position.set(0, 0.1, 0.12); g.add(cell);
  const stock = mesh(new THREE.BoxGeometry(0.09, 0.2, 0.28), 0x1b1d24, { metal: 0.4 }); stock.position.set(0, -0.04, -0.34); g.add(stock);
  return g;
}

export function createCombat(rig, ctx = {}) {
  clearScene(rig); const { scene, camera, fx, sound, mouse, keys, pressed } = rig, mood = MOODS.night;
  rig.setSky(mood.sky); scene.fog = new THREE.FogExp2(mood.fog, mood.fd * 1.6); scene.add(new THREE.HemisphereLight(0x8a9ad8, 0x2a2a3a, 1.9));
  const sun = new THREE.DirectionalLight(0xaab8ff, mood.sun[1] * 1.7); sun.position.set(...mood.sun[2]); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); const sc = sun.shadow.camera; sc.left = sc.bottom = -60; sc.right = sc.top = 60; sc.far = 300; scene.add(sun);
  if (rig.cine.bloom) rig.cine.bloom.strength = 0.8;
  const R = 26, cover = [["crate", -9, 6, 0.4], ["crate", 11, -4, 1.1], ["car", 3, 13, 0.3], ["car", -13, -8, 1.8], ["crate", 4, -12, 0.2], ["crate", -4, -2, 0.8], ["car", 14, 9, 2.6]];
  const plaza = buildPlaza(rig, { R, night: true, art: CIN_ART, tex: CIN_TEX, carKey: "ci_car", crateUrl: "/cinderline/props/vending.glb", crateSize: 1.9, props: cover });
  const blockers = plaza.props.map((p) => ({ x: p.pos.x, z: p.pos.z, r: p.kind === "car" ? 2.3 : 1.1 }));
  const push = (pos, r) => { plaza.collide(pos, r); for (const b of blockers) { const dx = pos.x - b.x, dz = pos.z - b.z, d = Math.hypot(dx, dz), lim = b.r + r; if (d < lim && d > 1e-4) { pos.x = b.x + (dx / d) * lim; pos.z = b.z + (dz / d) * lim; } } };
  for (let i = 0; i < 7; i++) { const a = (i / 7) * Math.PI * 2 + 0.3, l = glowMesh(new THREE.SphereGeometry(0.35, 8, 6), 0xffb070, 2.5); l.position.set(Math.cos(a) * (R - 1.5), 6.5, Math.sin(a) * (R - 1.5)); scene.add(l); const pl = new THREE.PointLight(0xffa860, 14, 26, 1.6); pl.position.copy(l.position); scene.add(pl); }
  // braziers: the cult's fires, so the plaza smoulders
  const fires = []; for (let i = 0; i < 5; i++) { const a = (i / 5) * Math.PI * 2 + 0.9, p = V(Math.cos(a) * (R - 5), 0, Math.sin(a) * (R - 5)); const bowl = mesh(new THREE.CylinderGeometry(0.7, 0.4, 0.6, 10), 0x2a2220, { metal: 0.3 }); bowl.position.copy(p).setY(0.9); scene.add(bowl); const leg = mesh(new THREE.CylinderGeometry(0.08, 0.12, 0.9, 6), 0x1a1614); leg.position.copy(p).setY(0.45); scene.add(leg); fires.push(p.clone().setY(1.25)); }

  // ---- the player ----
  const P = { pos: V(0, 0, 4), vel: V(), yaw: Math.PI, pitch: 0.12, hp: 120, max: 120, mag: MAG, reload: 0, gap: 0, dodge: 0, dodgeCd: 0, iframes: 0, lastHurt: 99, walk: 0, spread: 0 };
  const F = realFigure("ci_hero", 1.82, { noSwing: true }), hero = F ? F.g : new THREE.Group(); scene.add(hero);
  const rifle = makeRifle(); (F ? F.body : hero).add(rifle); rifle.position.set(-0.12, 1.28, 0.34);
  if (F) { F.arms[0].rotation.x = -1.35; F.arms[1].rotation.x = -1.2; F.arms[1].rotation.z = -0.35; }
  const S = { wave: -1, kills: 0, score: 0, shots: 0, hits: 0, heads: 0, state: "play", msg: "", msgT: 0, between: 2.2, hurt: 0, hit: 0, time: 0, over: false, won: false, ended: false };
  const enemies = [], bolts = [], beams = [], tmpD = V(), tmpR = V(), cam = V();

  function addEnemy(kind, ang) {
    const K = KINDS[kind], f = realFigure(K.key, K.h), g = f ? f.g : new THREE.Group();
    if (!f) { const b = mesh(new THREE.CapsuleGeometry(0.4, K.h - 0.8, 4, 8), 0x3a3238); b.position.y = K.h / 2; g.add(b); }
    if (K.boss && f) f.g.traverse((n) => { if (n.isMesh && n.material) { n.material = n.material.clone(); n.material.emissive = new THREE.Color(0x802010); n.material.emissiveIntensity = 0.55; } });
    const glow = sprite(kind === "boss" ? 0xff5a2a : 0xff8a3a, kind === "boss" ? 4.2 : 1.7, 0.7); glow.position.y = K.h * 0.62; (f ? f.body : g).add(glow);
    const e = { kind, K, g, pos: V(Math.cos(ang) * (R - 3), 0, Math.sin(ang) * (R - 3)), hp: K.hp, max: K.hp, face: 0, cd: rnd(0.8, 2), strafe: Math.random() < 0.5 ? 1 : -1, st: 0, slam: 0, flash: 0, dead: 0, arms: f ? f.arms : null, want: K.range ? rnd(K.range[0], K.range[1]) : 0, spawn: 0.8 };
    g.position.copy(e.pos); scene.add(g); enemies.push(e); fx.ring(e.pos.clone().setY(0.2), 0xff7a3a, 18, 3, 0.6, 0.45); return e;
  }
  function startWave(i) {
    S.wave = i; const W = WAVES[i]; S.msg = `Wave ${i + 1}: ${W.name}`; S.msgT = 2.6; sound.play("alarm");
    let n = 0; const tot = W.raiders + W.brutes + (W.boss ? 1 : 0), base = Math.random() * 6;
    for (let k = 0; k < W.raiders; k++) addEnemy("raider", base + (n++ / tot) * Math.PI * 2);
    for (let k = 0; k < W.brutes; k++) addEnemy("brute", base + (n++ / tot) * Math.PI * 2);
    if (W.boss) addEnemy("boss", base + 3);
  }
  const alive = () => enemies.filter((e) => !e.dead).length;

  function hurtPlayer(d) { if (P.iframes > 0 || S.over) return; P.hp = Math.max(0, P.hp - d); P.lastHurt = 0; S.hurt = 1; sound.play("hurt"); rig.shake = Math.max(rig.shake, 0.8); if (P.hp <= 0) end(false); }
  function end(won) { if (S.over) return; S.over = true; S.won = won; S.state = won ? "won" : "lost"; sound.play(won ? "win" : "lose"); setTimeout(() => { if (!S.ended) { S.ended = true; ctx.onEnd && ctx.onEnd(won, { wave: Math.max(0, S.wave) + (won ? 1 : 0), kills: S.kills, score: S.score + (won ? Math.round(P.hp * 4) : 0), acc: S.shots ? S.hits / S.shots : 0, heads: S.heads, time: S.time }); } }, 1400); }

  function rayHit(o, d, maxD = 90) { // nearest enemy along the ray; head sphere counts double
    let best = null, bd = maxD;
    for (const e of enemies) { if (e.dead || e.spawn > 0) continue; const K = e.K;
      for (const [cy, cr, head] of [[K.h * 0.9, K.h * 0.2, true], [K.h * 0.52, K.r + 0.12, false]]) { const c = tmpR.set(e.pos.x, cy, e.pos.z).sub(o), t = c.dot(d); if (t < 1.2 || t > bd) continue; const d2 = c.lengthSq() - t * t; if (d2 < cr * cr) { bd = t - Math.sqrt(cr * cr - d2); best = { e, head, t: bd }; } } }
    // cover stops the bolt
    for (const b of blockers) { const c = tmpR.set(b.x, 1, b.z).sub(o), t = c.dot(d); if (t > 0 && t < bd) { const d2 = c.lengthSq() - t * t; if (d2 < (b.r * 0.8) ** 2) { bd = t; best = null; } } }
    return { best, dist: bd };
  }
  function beam(a, b, color = 0x7fe8ff) {
    const len = a.distanceTo(b), m = glowMesh(new THREE.CylinderGeometry(0.018, 0.018, len, 5), color, 3); m.position.copy(a).lerp(b, 0.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), tmpR.copy(b).sub(a).normalize()); scene.add(m); beams.push({ m, t: 0.07 });
  }
  function dirOf(yaw, pitch, out) { return out.set(Math.sin(yaw) * Math.cos(pitch), -Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)); }

  function fire() {
    P.mag--; P.gap = FIRE_GAP; S.shots++; P.spread = Math.min(0.045, P.spread + 0.008);
    dirOf(P.yaw, P.pitch, tmpD); tmpD.x += rnd(-1, 1) * P.spread; tmpD.y += rnd(-1, 1) * P.spread; tmpD.z += rnd(-1, 1) * P.spread; tmpD.normalize();
    const o = cam.clone(), { best, dist } = rayHit(o, tmpD), muzzle = V(P.pos.x - Math.cos(P.yaw) * 0.22 + tmpD.x * 0.9, 1.34 + tmpD.y * 0.9, P.pos.z + Math.sin(P.yaw) * 0.22 + tmpD.z * 0.9);
    const end2 = o.clone().addScaledVector(tmpD, dist); beam(muzzle, end2); fx.burst(muzzle, 0x9ff0ff, 4, 2.5, 0.12, 0.35, 0); sound.play("laser");
    if (best) { const e = best.e, d = (best.head ? 30 : 15) * (0.9 + Math.random() * 0.2); e.hp -= d; e.flash = 0.12; S.hits++; S.hit = best.head ? 2 : 1; fx.burst(end2, best.head ? 0xffe27a : 0xff8a4a, best.head ? 10 : 6, 3, 0.35, 0.4, 5); if (best.head) S.heads++; sound.play("hit"); if (e.hp <= 0) kill(e, best.head); }
    else fx.burst(end2, 0xbfeaff, 4, 2, 0.25, 0.3, 4);
    if (P.mag <= 0) startReload();
  }
  function kill(e, head) { e.dead = 0.001; S.kills++; S.score += e.K.score + (head ? 50 : 0); fx.burst(e.pos.clone().setY(1), 0xff6a2a, 22, 5, 0.8, 0.6, 3); if (e.K.boss) { fx.ring(e.pos.clone().setY(0.4), 0xffd27a, 40, 9, 1.2, 0.8); rig.shake = 2; } }
  function startReload() { if (P.reload > 0 || P.mag >= MAG) return; P.reload = RELOAD; sound.tone(300, 0.08, "square", 0.06); }

  function updatePlayer(dt) {
    P.yaw -= mouse.dx * SENS; P.pitch = clamp(P.pitch + mouse.dy * SENS, -0.55, 0.85);
    const fwd = (keys.has("KeyW") || keys.has("ArrowUp") ? 1 : 0) - (keys.has("KeyS") || keys.has("ArrowDown") ? 1 : 0), side = (keys.has("KeyD") || keys.has("ArrowRight") ? 1 : 0) - (keys.has("KeyA") || keys.has("ArrowLeft") ? 1 : 0);
    const sp = keys.has("ShiftLeft") || keys.has("ShiftRight") ? 8.6 : 5.8, f = V(Math.sin(P.yaw), 0, Math.cos(P.yaw)), r = V(-Math.cos(P.yaw), 0, Math.sin(P.yaw)), want = V().addScaledVector(f, fwd).addScaledVector(r, side); if (want.lengthSq() > 0) want.normalize().multiplyScalar(sp);
    if (pressed.has("Space") && P.dodgeCd <= 0) { P.dodge = 0.22; P.dodgeCd = 1.1; P.iframes = 0.3; const dd = want.lengthSq() > 0 ? want.clone().normalize() : f.clone().negate(); P.vel.copy(dd).multiplyScalar(17); sound.play("whoosh"); }
    P.dodge = Math.max(0, P.dodge - dt); P.dodgeCd = Math.max(0, P.dodgeCd - dt); P.iframes = Math.max(0, P.iframes - dt);
    if (P.dodge <= 0) { P.vel.x = lerp(P.vel.x, want.x, 1 - Math.exp(-14 * dt)); P.vel.z = lerp(P.vel.z, want.z, 1 - Math.exp(-14 * dt)); }
    P.pos.x += P.vel.x * dt; P.pos.z += P.vel.z * dt; push(P.pos, 0.5);
    // shooting + reload
    P.gap -= dt; P.spread = Math.max(0, P.spread - dt * 0.05); if (P.reload > 0) { P.reload -= dt; if (P.reload <= 0) { P.mag = MAG; sound.tone(520, 0.07, "square", 0.06); } }
    if (pressed.has("KeyR")) startReload();
    if (mouse.left && P.gap <= 0 && P.reload <= 0 && P.mag > 0 && !S.over) fire();
    P.lastHurt += dt; if (P.lastHurt > 5 && P.hp < P.max && !S.over) P.hp = Math.min(P.max, P.hp + 16 * dt);
    hero.position.set(P.pos.x, 0, P.pos.z); hero.rotation.y = P.yaw;
    // camera: over the right shoulder
    const head = V(P.pos.x, 1.62, P.pos.z), d = dirOf(P.yaw, P.pitch, tmpD.clone()), rr = V(-Math.cos(P.yaw), 0, Math.sin(P.yaw));
    cam.copy(head).addScaledVector(d, -3.5).addScaledVector(rr, 0.85); cam.y = Math.max(0.45, cam.y); camera.position.copy(cam); camera.lookAt(cam.x + d.x * 30, cam.y + d.y * 30, cam.z + d.z * 30); camera.fov = lerp(camera.fov, mouse.right ? 48 : 64, 1 - Math.exp(-10 * dt)); camera.updateProjectionMatrix();
  }

  function updateEnemies(dt) {
    for (const e of enemies) {
      if (e.dead) { e.dead += dt; const k = clamp(e.dead / 0.7, 0, 1); e.g.rotation.x = k * -1.45; e.g.position.y = -k * 0.15; if (e.dead > 3.5) { scene.remove(e.g); e.gone = true; } continue; }
      if (e.spawn > 0) { e.spawn -= dt; e.g.position.y = -2 * (e.spawn / 0.8); continue; }
      const K = e.K, dx = P.pos.x - e.pos.x, dz = P.pos.z - e.pos.z, dist = Math.hypot(dx, dz) || 1, nx = dx / dist, nz = dz / dist; e.face = Math.atan2(dx, dz); e.cd -= dt; e.flash = Math.max(0, e.flash - dt);
      let mx = 0, mz = 0;
      if (K.range) { // raiders hold a distance, strafe and fire bolts
        if (dist > e.want + 2) { mx = nx; mz = nz; } else if (dist < e.want - 3) { mx = -nx; mz = -nz; } else { mx = -nz * e.strafe; mz = nx * e.strafe; if (Math.random() < dt * 0.4) e.strafe *= -1; }
        if (e.cd <= 0 && !S.over) { e.cd = rnd(K.fire[0], K.fire[1]); const o = V(e.pos.x, 1.35, e.pos.z), tg = V(P.pos.x + P.vel.x * 0.25, 1.1, P.pos.z + P.vel.z * 0.25), dd = tg.sub(o).normalize(); const m = glowMesh(new THREE.SphereGeometry(0.16, 8, 6), 0xff5a2a, 3.5); m.position.copy(o); scene.add(m); bolts.push({ m, v: dd.multiplyScalar(24), t: 3, dmg: K.dmg }); sound.tone(220, 0.1, "sawtooth", 0.05, -80); }
      } else { // melee: rush the player
        if (dist > K.melee * 0.8) { mx = nx; mz = nz; }
        if (K.boss) { e.slam -= dt; if (e.slam <= 0 && dist < 14) { e.slam = 5.2; e.st = 0.85; } if (e.st > 0) { e.st -= dt; mx = mz = 0; if (e.st > 0) fx.ring(e.pos.clone().setY(0.15), 0xff5a2a, 4, 5.5 * (1 - e.st / 0.85), 0.25, 0.4); if (e.st <= 0) { fx.ring(e.pos.clone().setY(0.2), 0xffb070, 36, 8, 0.5, 0.7); rig.shake = 1.4; sound.play("boom"); if (dist < 6.2) hurtPlayer(K.dmg); for (let k = -1; k <= 1; k++) { const a = e.face + k * 0.3, o = V(e.pos.x, 1.6, e.pos.z), m = glowMesh(new THREE.SphereGeometry(0.22, 8, 6), 0xff7a3a, 3.5); m.position.copy(o); scene.add(m); bolts.push({ m, v: V(Math.sin(a) * 22, 0, Math.cos(a) * 22), t: 3, dmg: 9 }); } } } }
        if (dist < K.melee && e.cd <= 0 && !S.over && !K.boss) { e.cd = K.cd; hurtPlayer(K.dmg); fx.burst(V(P.pos.x, 1.2, P.pos.z), 0xff6a2a, 8, 3, 0.3, 0.4, 3); }
      }
      const sp = K.speed * (e.st > 0 ? 0 : 1); e.pos.x += mx * sp * dt; e.pos.z += mz * sp * dt;
      for (const o of enemies) { if (o === e || o.dead) continue; const ox = e.pos.x - o.pos.x, oz = e.pos.z - o.pos.z, od = Math.hypot(ox, oz), lim = e.K.r + o.K.r; if (od < lim && od > 1e-4) { e.pos.x += (ox / od) * (lim - od) * 0.5; e.pos.z += (oz / od) * (lim - od) * 0.5; } }
      push(e.pos, K.r); e.g.position.set(e.pos.x, 0, e.pos.z); e.g.rotation.y = e.face; e.g.rotation.x = 0;
      if (e.arms) { e.arms[0].rotation.x = K.range ? -1.25 : -0.4 - Math.sin(rig.time * 8 + e.pos.x) * 0.6; e.arms[1].rotation.x = K.range ? -1.1 : -0.4 + Math.sin(rig.time * 8 + e.pos.x) * 0.6; }
    }
    for (let i = enemies.length - 1; i >= 0; i--) if (enemies[i].gone) enemies.splice(i, 1);
    for (let i = bolts.length - 1; i >= 0; i--) { const b = bolts[i]; b.t -= rig.dt || 0.016; b.m.position.addScaledVector(b.v, rig.dt || 0.016); const dx = b.m.position.x - P.pos.x, dz = b.m.position.z - P.pos.z, dy = b.m.position.y - 1.0;
      let gone = b.t <= 0 || Math.hypot(b.m.position.x, b.m.position.z) > R + 4;
      if (!gone && dx * dx + dz * dz + dy * dy < 0.5) { hurtPlayer(b.dmg); gone = true; fx.burst(b.m.position, 0xff6a2a, 6, 3, 0.3, 0.4, 2); }
      if (!gone) for (const c of blockers) { const cx = b.m.position.x - c.x, cz = b.m.position.z - c.z; if (cx * cx + cz * cz < c.r * c.r * 0.7 && b.m.position.y < 1.8) { gone = true; fx.burst(b.m.position, 0xffb070, 5, 2, 0.25, 0.3, 3); break; } }
      if (gone) { scene.remove(b.m); bolts.splice(i, 1); } }
  }

  startWave(0); S.between = 0;
  return {
    update(dt, t) {
      rig.dt = dt; S.time += dt;
      if (!S.over) updatePlayer(dt); else { P.vel.multiplyScalar(0.9); }
      updateEnemies(dt);
      for (let i = beams.length - 1; i >= 0; i--) { const b = beams[i]; b.t -= dt; if (b.t <= 0) { scene.remove(b.m); beams.splice(i, 1); } }
      for (const f of fires) if (Math.random() < dt * 40) fx.emit(f.x + rnd(-0.3, 0.3), f.y, f.z + rnd(-0.3, 0.3), rnd(-0.2, 0.2), rnd(1.2, 2.6), rnd(-0.2, 0.2), Math.random() < 0.5 ? 0xff7a2a : 0xffb03a, rnd(0.5, 1), rnd(0.5, 1), 0, 1);
      S.hurt = Math.max(0, S.hurt - dt * 2.2); S.hit = Math.max(0, S.hit - dt * 6); S.msgT = Math.max(0, S.msgT - dt);
      if (!S.over && alive() === 0 && S.wave >= 0) { if (S.wave >= WAVES.length - 1) { S.msg = "Plaza secured"; S.msgT = 3; end(true); } else { S.between += dt; if (S.between > 3.2) { S.between = 0; startWave(S.wave + 1); } else if (S.between < 0.05) { S.msg = "Wave cleared. Reload and get ready."; S.msgT = 2.6; P.hp = Math.min(P.max, P.hp + 25); P.mag = MAG; P.reload = 0; } } }
    },
    snapshot() { const boss = enemies.find((e) => e.K.boss && !e.dead); return { hp: Math.round(P.hp), max: P.max, mag: P.mag, mags: MAG, reload: P.reload > 0 ? 1 - P.reload / RELOAD : 0, wave: S.wave + 1, waves: WAVES.length, left: alive(), kills: S.kills, score: S.score, msg: S.msgT > 0 ? S.msg : "", hurt: S.hurt, hit: S.hit, boss: boss ? { hp: boss.hp, max: boss.max } : null, dodge: P.dodgeCd, over: S.over, won: S.won, aim: !!mouse.right }; },
    debug() { return { P, enemies, S }; },
    qaWave(i) { for (const e of enemies) scene.remove(e.g); enemies.length = 0; S.between = 0; startWave(i); },
    dispose() { S.ended = true; },
  };
}
