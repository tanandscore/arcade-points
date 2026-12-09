// @ts-nocheck
// MIREWATCH: Hunter of the Black Fen. Third-person monster hunting: read the signs, brew an oil, hunt the beast.
import * as THREE from "three";
import { clone as skClone } from "three/examples/jsm/utils/SkeletonUtils.js";
import { makeActor, pose } from "./actor";
import { fixUV, loadGLB } from "./assets";
import { creature } from "./fauna";
import { buildFen, buildPlace, makeFlies, terrainAt, groundAt, walkable, isLand, landNear, ISLES, WATER, R, WALK_Y, Walls } from "./world";
import { Audio } from "./audio";
import { makePost } from "./postfx";
import { CONTRACTS, newSave } from "./campaign";

const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
const wrap = (a) => { while (a > Math.PI) a -= Math.PI * 2; while (a < -Math.PI) a += Math.PI * 2; return a; };
const rng = (s = 7) => () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
const QUAL = { low: { pr: 1, shadow: 0 }, med: { pr: 1.25, shadow: 1 }, high: { pr: 1.75, shadow: 1 } };
const fwd = (yaw) => [Math.sin(yaw), Math.cos(yaw)];
const FOG = "#1b2a2b";
// the clues of each contract: where they are and what the hunter says about them
const CLUES = {
  1: [["fisher", 4, -3, "Torn nets and a shredded boat. Whatever did this tears with a single wide sweep, and it hates open ground."], ["gibbet", -3, 5, "Claw marks on the gibbet post, higher than a man. It stands tall and it charges in a straight line. Step aside, do not back away."], ["cart", 3, 3, "A fisher's cart, crushed flat. A hoof-and-claw print in the mud. A Reed Stalker, then. Slow to recover after it strikes."]],
  2: [["cairn", 3, 2, "Stacked bones, gnawed clean. Three sets of tooth marks in every one."], ["well", -3, 3, "Blood in the well-water, old and black. It bites three times in a row. Count the bites and roll through the last."], ["bog", 2, -3, "A drowned hunter's journal: 'the left head always lunges first. Burn it, it fears fire.' The pages end there."]],
};
const BEAST = {
  stalker: { glb: "/mirewatch/exalted.glb", H: 4.3, hp: 320, yawOff: 0, name: "The Reed Stalker", lair: "chapel", reach: 4.8, tint: "#ff5a3a", dmg: 24 },
  hound: { glb: "/mirewatch/cerberus.glb", H: 4.6, hp: 460, yawOff: 0, name: "The Three-Mouthed Hound", lair: "hollow", reach: 4.4, tint: "#ff7a2a", dmg: 28 },
};

export class Game {
  constructor(mount, { save, slot = 0, quality = "med", onSave, onEvent }) {
    this.mount = mount; this.save = save || newSave(); this.slot = slot; this.onSave = onSave || (() => {}); this.onEvent = onEvent || (() => {}); this.q = QUAL[quality] || QUAL.med;
    if (typeof location !== "undefined" && /[?&]qa/.test(location.search)) (window as any).__mirewatch = this;
    this.keys = {}; this.mode = "menu"; this.paused = false; this.time = 0; this.toasts = []; this.dialogue = null; this.enemies = []; this.npcs = []; this.clues = []; this.blooms = []; this.fx = []; this.foot = [];
    this.camYaw = Math.PI; this.camPitch = 0.2; this.camDist = 4.6; this.sens = 1; this.shake = 0; this.flash = 0; this.sense = false; this.rnd = rng(23); this.prompt = ""; this.err = null; this.heldTarget = null;
  }
  async init(progress = () => {}) {
    const step = (p, t) => { progress(p, t); return new Promise((r) => setTimeout(r, 0)); };
    const r = (this.renderer = new THREE.WebGLRenderer({ antialias: this.q.pr <= 1.25, powerPreference: "high-performance" })); r.setPixelRatio(Math.min(window.devicePixelRatio || 1, this.q.pr)); r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.9;
    if (this.q.shadow) { r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; }
    this.mount.appendChild(r.domElement); r.domElement.style.cssText = "position:absolute;inset:0;width:100%;height:100%;display:block;outline:0"; r.domElement.tabIndex = 0;
    this.hud = document.createElement("canvas"); this.hud.style.cssText = "position:absolute;inset:0;width:100%;height:100%;pointer-events:none"; this.mount.appendChild(this.hud); this.hctx = this.hud.getContext("2d");
    const sc = (this.scene = new THREE.Scene()); sc.background = new THREE.Color(FOG); sc.fog = new THREE.FogExp2(FOG, 0.013); this.camera = new THREE.PerspectiveCamera(58, 16 / 9, 0.1, 420);
    this.hemi = new THREE.HemisphereLight("#86a8b2", "#2a3a2c", 1.5); sc.add(this.hemi);
    this.moon = new THREE.DirectionalLight("#a9c4e8", 2.4); this.moon.position.set(-40, 60, -30); sc.add(this.moon, this.moon.target);
    if (this.q.shadow) { const s = this.moon.shadow; this.moon.castShadow = true; s.mapSize.set(2048, 2048); const c = s.camera; c.left = c.bottom = -38; c.right = c.top = 38; c.near = 1; c.far = 160; s.bias = -0.0005; s.normalBias = 0.05; }
    await step(0.04, "Waking the hunters"); this.hunterGL = await loadGLB("/mirewatch/hunter.glb").catch(() => null); this.farmerGL = await loadGLB("/mirewatch/farmer.glb").catch(() => null);
    this.audio = new Audio(); this.walls = new Walls();
    await step(0.12, "Flooding the fen"); this.fen = buildFen(sc);
    this.ow = await buildPlace(sc, this.walls, this.rnd, progress); this.flies = makeFlies(sc);
    await step(0.62, "Lighting the lamps");
    for (const l of this.ow.lamps.slice(0, 3)) { const pl = new THREE.PointLight("#ffbf6a", 14, 22, 1.6); pl.position.set(l.x, l.y, l.z); sc.add(pl); }
    this.rig = makeActor(this.hunterGL, { height: 1.8, yawOff: 0, measure: "idle", clips: { idle: "idle", walk: "walk", run: "run", attack: "fight", death: "death" } }); this.rig.userData.rig.handR = null; sc.add(this.rig); this.rig.traverse((o) => { if (o.isMesh) o.castShadow = true; });
    this.blade = this.makeBlade(); { const hb = this.rig.userData.rig.handR; if (hb) { hb.add(this.blade); this.bladeInHand = true; } else this.rig.add(this.blade); }
    this.P = { x: 0, z: 12, y: groundAt(0, 12), yaw: Math.PI, vx: 0, vz: 0, hp: 100, max: 100, sta: 100, speed: 0, atk: -1, comboN: 0, comboT: 0, queued: false, hitDone: false, block: false, parry: 0, roll: -1, rx: 0, rz: 0, inv: 0, stun: 0, ward: 0, oilT: 0, burn: 0, dead: false, deadT: 0, kx: 0, kz: 0, flameCd: 0 };
    this.spawnNpcs(); await this.swapHealer(); this.spawnClues(); this.spawnBlooms();
    await step(0.8, "Waking the marsh spiders"); this.spiderGL = await loadGLB("/mirewatch/spider.glb").catch(() => null); this.spawnSpiders();
    await step(0.88, "Finding the beasts"); await this.spawnBeasts(); await this.spawnGhouls();
    this.resize(); if (this.q.shadow) { try { this.post = makePost(this.renderer, this.scene, this.camera, { bloom: 0.55, threshold: 0.8, vig: 0.6, grain: 0.035, tint: [0.94, 1.0, 1.02], sat: 0.92, contrast: 1.04 }); this.post.setSize(this.W, this.H); } catch (e) { console.error(e); this.post = null; } } this.applySave(); this.keyHandlers(); this.place(); this.render(0); progress(1, "Ready"); this.ready = true; this.last = performance.now(); this.loop = this.loop.bind(this); this.raf = requestAnimationFrame(this.loop);
  }
  stridePhase(sp, time) { const dt = Math.min(0.1, Math.max(0, time - (this._lt ?? time))); this._lt = time; this._ph = (this._ph || 0) + sp * 4.7 * 4.2 * dt; const f = 6 + Math.min(1.3, sp) * 5; return sp < 0.05 ? time : this._ph / f; }
  async swapHealer() {
    const gl = await loadGLB("/mirewatch/plague.glb").catch(() => null); const n = this.npcs.find((q) => q.id === "quill"); if (!gl || !n) return;
    const m = gl.scene; m.updateMatrixWorld(true); const bx = new THREE.Box3().setFromObject(m), sz = bx.getSize(new THREE.Vector3()), k = 1.9 / (sz.y || 1);
    m.scale.setScalar(k); m.position.set(-(bx.min.x + bx.max.x) / 2 * k, -bx.min.y * k, -(bx.min.z + bx.max.z) / 2 * k); m.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.frustumCulled = false; } });
    const g = new THREE.Group(); g.add(m); g.position.copy(n.rig.position); g.rotation.y = n.rig.rotation.y; this.scene.remove(n.rig); this.scene.add(g); n.rig = g;
  }
  holdInHand(o) { const hb = this.rig.userData.rig.handR; hb.getWorldScale(this._v || (this._v = new THREE.Vector3())); const k = 1 / (this._v.x || 1); o.scale.setScalar(k); o.position.set(0, -0.05 * k, 0.03 * k); o.rotation.set(-0.35, 0, 0); }
  makeBlade() { const g = new THREE.Group(); const steel = new THREE.MeshStandardMaterial({ color: "#d9e2ee", metalness: 0.95, roughness: 0.2, emissive: "#000" }); this.bladeMat = steel; const b = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.012, 1.05), steel); b.position.z = 0.62; const gd = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.035, 0.05), new THREE.MeshStandardMaterial({ color: "#3b2b1c", metalness: 0.5, roughness: 0.5 })); gd.position.z = 0.09; const gr = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.2, 6), new THREE.MeshStandardMaterial({ color: "#241810" })); gr.rotation.x = Math.PI / 2; g.add(b, gd, gr); g.traverse((o) => (o.castShadow = true)); return g; }
  // ---- people, clues, plants ----------------------------------------------------------------------------------------------------
  spawnNpcs() {
    const sc = this.scene, add = (look, name, x, z, yaw, id) => { if (!this.farmerGL) return; const rg = makeActor(this.farmerGL, { height: look === "noble" ? 1.75 : 1.7, yawOff: 0, measure: "Idle", tint: { noble: "#d8c9a0", doctor: "#9db8a2", trav: "#a9a2c4" }[look] || "#ffffff", clips: { idle: "Idle" } }); const y = groundAt(x, z); rg.position.set(x, y, z); rg.rotation.y = yaw; sc.add(rg); fixUV(rg); this.npcs.push({ id, name, x, z, y, yaw, rig: rg, t: Math.random() * 6 }); };
    add("noble", "Reeve Alder", 3.5, 7, 2.6, "reeve"); add("doctor", "Mother Quill", this.ow.lab.x + 1.5, this.ow.lab.z + 2, 3.9, "quill"); add("trav", "Old Wick", -7, 14, 0.9, "wick");
  }
  spawnClues() {
    for (const c of [1, 2]) CLUES[c].forEach(([isle, dx, dz, text], i) => { const I = ISLES[isle], x = I.x + dx, z = I.z + dz, y = groundAt(x, z); const g = new THREE.Group(); const core = new THREE.Mesh(new THREE.OctahedronGeometry(0.22), new THREE.MeshBasicMaterial({ color: "#ff9a3a", transparent: true, opacity: 0.8 })); core.position.y = 0.9; const post = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.07, 0.8, 5), new THREE.MeshStandardMaterial({ color: "#4a3a28", roughness: 1 })); post.position.y = 0.4; g.add(post, core); g.position.set(x, y, z); this.scene.add(g); this.clues.push({ c, i, x, z, y, text, g, core, found: false }); });
  }
  spawnBlooms() {
    const at = [[10, 6], [-12, -5], [14, 18], [-20, 6], [8, -22], [-6, 24], ["reed", 4, 3], ["reed", -4, -2], ["fisher", 3, 4], ["gibbet", 4, -4], ["cairn", -2, 4], ["cart", 4, 0]];
    for (const a of at) { let x, z; if (typeof a[0] === "string") { x = ISLES[a[0]].x + a[1]; z = ISLES[a[0]].z + a[2]; } else { x = a[0]; z = a[1]; } if (!isLand(x, z)) [x, z] = landNear(x, z); const y = groundAt(x, z); const m = new THREE.Mesh(new THREE.SphereGeometry(0.17, 8, 6), new THREE.MeshBasicMaterial({ color: "#7dffd0" })); m.position.set(x, y + 0.55, z); const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.03, 0.5, 4), new THREE.MeshStandardMaterial({ color: "#2f5a38" })); stem.position.set(x, y + 0.25, z); const l = new THREE.PointLight("#4dffc0", 1.2, 4); l.position.set(x, y + 0.7, z); this.scene.add(m, stem, l); this.blooms.push({ x, z, y, m, stem, l, got: false }); }
  }
  spawnSpiders() {
    if (!this.spiderGL) return; const I = ISLES.reed;
    for (let i = 0; i < 7; i++) {
      const x = I.x + Math.cos(i * 0.9) * (5 + (i % 3) * 2), z = I.z + Math.sin(i * 0.9) * (5 + (i % 3) * 2); const c = creature(this.spiderGL, 0.8, "Wolf Spider Armature|Spider walking"); c.play("Wolf Spider Armature|Spider walking"); const y = groundAt(x, z);
      c.root.scale.setScalar(1.9); c.root.position.set(x, y, z); this.scene.add(c.root);
      this.enemies.push({ kind: "spider", x, y, z, yaw: Math.random() * 6, hp: 10, max: 10, rig: c.root, cr: c, st: "wander", t: Math.random() * 6, cd: 1 + Math.random() * 2, r: 0.8, stun: 0, dead: false, deadT: 0, home: [x, z], burn: 0, hurt: 0, wind: 0, hitDone: false, ang: Math.random() * 6 });
    }
  }
  async spawnBeasts() {
    for (const key of ["stalker", "hound"]) {
      const B = BEAST[key], gl = await loadGLB(B.glb).catch(() => null); if (!gl) continue; const m = skClone(gl.scene); fixUV(m); m.updateMatrixWorld(true); const bx = new THREE.Box3().setFromObject(m), sz = bx.getSize(new THREE.Vector3()), k = B.H / sz.y; const inner = new THREE.Group(); inner.add(m); m.scale.setScalar(k); m.updateMatrixWorld(true); const b2 = new THREE.Box3().setFromObject(inner); m.position.set(-(b2.min.x + b2.max.x) / 2, -b2.min.y, -(b2.min.z + b2.max.z) / 2); const w = new THREE.Group(); w.add(inner); this.scene.add(w);
      const mats = []; m.traverse((o) => { if (o.isMesh || o.isSkinnedMesh) { o.castShadow = true; o.frustumCulled = false; o.material = o.material.clone(); o.material.emissive = new THREE.Color(0, 0, 0); mats.push(o.material); } });
      const lair = this.ow[B.lair], x = lair.x, z = lair.z + (key === "hound" ? 0 : 4), y = groundAt(x, z); w.position.set(x, y, z);
      this.enemies.push({ kind: "beast", key, B, x, y, z, yaw: Math.PI, hp: B.hp, max: B.hp, rig: w, inner, mats, st: "sleep", t: 0, cd: 2, r: 2.1, stun: 0, dead: false, deadT: 0, home: [x, z], wind: 0, atk: "", burn: 0, hurt: 0, phase: 1, vuln: 0, dashX: 0, dashZ: 0, hitDone: false, contract: key === "stalker" ? 1 : 2 });
    }
  }
  async spawnGhouls() {
    const gl = await loadGLB("/mirewatch/ghoul.glb").catch(() => null); if (!gl) return;
    const clip = gl.animations[0] ? THREE.AnimationUtils.subclip(gl.animations[0], "idle", 24, 150, 30) : null;
    const at = [["fisher", 6, -4], ["fisher", -5, 6], ["gibbet", 5, 4], ["gibbet", -6, -3], ["cairn", 3, 5]];
    for (const [key, dx, dz] of at) {
      const I = ISLES[key]; let x = I.x + dx, z = I.z + dz; if (!isLand(x, z)) [x, z] = landNear(x, z); const y = groundAt(x, z);
      const m = skClone(gl.scene); fixUV(m); m.updateMatrixWorld(true); const bx = new THREE.Box3().setFromObject(m), sz = bx.getSize(new THREE.Vector3()), k = 1.8 / (sz.y || 1);
      const inner = new THREE.Group(); inner.add(m); m.scale.setScalar(k); m.updateMatrixWorld(true); const b2 = new THREE.Box3().setFromObject(inner); m.position.set(-(b2.min.x + b2.max.x) / 2, -b2.min.y, -(b2.min.z + b2.max.z) / 2);
      const w = new THREE.Group(); w.add(inner); w.position.set(x, y, z); this.scene.add(w);
      const mats = []; m.traverse((o) => { if (o.isMesh || o.isSkinnedMesh) { o.castShadow = true; o.frustumCulled = false; o.material = o.material.clone(); o.material.emissive = new THREE.Color(0, 0, 0); mats.push(o.material); } });
      const mx = new THREE.AnimationMixer(m); if (clip) mx.clipAction(clip).play(); mx.setTime(Math.random() * 4);
      this.enemies.push({ kind: "ghoul", x, y, z, yaw: Math.random() * 6, hp: 45, max: 45, rig: w, inner, mats, mixer: mx, st: "wander", t: Math.random() * 6, cd: 1, r: 0.9, stun: 0, dead: false, deadT: 0, home: [x, z], burn: 0, hurt: 0, wind: 0, hitDone: false });
    }
  }
  ghoulAI(e, dt) {
    const P = this.P; e.t += dt; e.cd -= dt; e.mixer && e.mixer.update(dt * (e.st === "chase" ? 1.6 : 1)); const dx = P.x - e.x, dz = P.z - e.z, d = Math.hypot(dx, dz) || 1, toP = Math.atan2(dx, dz);
    const ok = (x, z) => terrainAt(x, z) > -0.5 && Math.hypot(x - e.home[0], z - e.home[1]) < 34; const mv = (sp) => { const nx = e.x + Math.sin(e.yaw) * sp * dt, nz = e.z + Math.cos(e.yaw) * sp * dt; if (ok(nx, nz)) { e.x = nx; e.z = nz; } else e.yaw += dt * 3; };
    let lean = 0.05;
    if (e.stun > 0) { e.stun -= dt; lean = -0.2; }
    else if (P.dead) { e.st = "wander"; }
    else if (e.st === "wander") { if (d < 18) { e.st = "chase"; this.audio.sfx("roar"); } else { e.yaw += Math.sin(e.t * 0.5) * dt * 0.6; if (Math.sin(e.t * 0.3) > 0.4) mv(0.7); lean = 0.12; } }
    else if (e.st === "chase") { e.yaw += clamp(wrap(toP - e.yaw), -2.6 * dt, 2.6 * dt); lean = 0.28; if (d > 34) e.st = "wander"; else if (d > 1.9) mv(3.0); else if (e.cd <= 0) { e.st = "wind"; e.t = 0; e.hitDone = false; } }
    else if (e.st === "wind") { e.yaw += clamp(wrap(toP - e.yaw), -3 * dt, 3 * dt); lean = -0.25; for (const m of e.mats) m.emissive.setRGB(0.4, 0.03, 0); if (e.t > 0.55) { e.st = "strike"; e.t = 0; for (const m of e.mats) m.emissive.setRGB(0, 0, 0); } }
    else if (e.st === "strike") { lean = 0.55; if (!e.hitDone && e.t > 0.1) { e.hitDone = true; if (d < 2.6) this.hitPlayerFrom(e, 14, false); } if (e.t > 0.45) { e.st = "chase"; e.cd = 1.5; e.t = 0; } }
    e.inner.rotation.x = lerp(e.inner.rotation.x, lean, dt * 8); if (e.st !== "wind") for (const m of e.mats) m.emissive.setRGB(e.hurt > 0 ? 0.35 : 0, e.hurt > 0 ? 0.06 : 0, 0);
    e.y = lerp(e.y, groundAt(e.x, e.z), 0.2); e.rig.position.set(e.x, e.y, e.z); e.rig.rotation.y = e.yaw;
  }
  // ---- save / state --------------------------------------------------------------------------------------------------------------
  reset() {
    for (const e of this.enemies) { if (e.kind === "ghoul") { e.dead = false; e.hp = e.max; e.st = "wander"; e.x = e.home[0]; e.z = e.home[1]; e.rig.visible = true; e.inner.rotation.set(0, 0, 0); e.deadT = 0; } else if (e.kind === "spider") { e.dead = false; e.hp = e.max; e.st = "wander"; e.stun = 0; e.deadT = 0; e.rig.visible = true; e.rig.rotation.set(0, 0, 0); e.x = e.home[0]; e.z = e.home[1]; } else { e.dead = false; e.hp = e.max; e.st = "sleep"; e.x = e.home[0]; e.z = e.home[1]; e.rig.visible = true; e.rig.rotation.set(0, Math.PI, 0); e.inner.rotation.set(0, 0, 0); e.deadT = 0; e.burn = 0; } }
    for (const c of this.clues) { c.found = false; c.g.visible = true; } for (const b of this.blooms) { b.got = false; b.m.visible = b.stem.visible = b.l.visible = true; }
    const P = this.P; Object.assign(P, { dead: false, deadT: 0, atk: -1, roll: -1, inv: 0, stun: 0, ward: 0, oilT: 0, burn: 0, vx: 0, vz: 0, block: false, sta: 100 }); this.dialogue = null; this.foot = []; this.sense = false; this.beastFight = null;
  }
  applySave() {
    const s = this.save, P = this.P; P.hp = clamp(s.hp, 1, 100); P.x = s.pos[0]; P.z = s.pos[1]; P.yaw = s.pos[2]; this.camYaw = P.yaw; P.y = groundAt(P.x, P.z);
    for (const c of this.clues) if (s.clues[c.c].includes(c.i)) { c.found = true; c.g.visible = false; }
    s.taken.forEach((i) => { const b = this.blooms[i]; if (b) { b.got = true; b.m.visible = b.stem.visible = b.l.visible = false; } });
    for (const e of this.enemies) if (e.kind === "beast" && s.dead[e.contract - 1]) { e.dead = true; e.rig.visible = false; }
    if (s.bats >= 5) for (const e of this.enemies) if (e.kind === "spider") { e.dead = true; e.rig.visible = false; }
    this.buildTrail();
  }
  doSave(msg = true) { const s = this.save, P = this.P; s.hp = P.hp; s.pos = [P.x, P.z, P.yaw]; this.onSave(s, this.slot); if (msg) this.toast("Game saved"); }
  contract() { const s = this.save; for (let i = 0; i < 3; i++) if (s.c[i] === 1 || s.c[i] === 2) return i; return -1; }
  buildTrail() { // a trail of tracks from the hamlet to the lair of each tracked beast; visible with Hunter Sense
    for (const o of this.foot) this.scene.remove(o); this.foot = []; const s = this.save;
    [1, 2].forEach((c) => { if (s.c[c] !== 2) return; const key = c === 1 ? "stalker" : "hound", lair = this.ow[BEAST[key].lair]; const sx = c === 1 ? ISLES.reed.x : ISLES.cairn.x, sz = c === 1 ? ISLES.reed.z : ISLES.cairn.z; for (let t = 0.05; t < 0.95; t += 0.045) { const x = lerp(sx, lair.x, t), z = lerp(sz, lair.z, t); const m = new THREE.Mesh(new THREE.CircleGeometry(0.22, 6), new THREE.MeshBasicMaterial({ color: "#ff9a3a", transparent: true, opacity: 0.0, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.position.set(x, Math.max(groundAt(x, z), WATER) + 0.06, z); m.userData.trail = true; this.scene.add(m); this.foot.push(m); } });
  }
  // ---- input -------------------------------------------------------------------------------------------------------------------
  keyHandlers() {
    const dom = this.renderer.domElement;
    const kd = (e) => {
      if (!this.ready || this.mode !== "play" || this.paused) return; if (["Space", "ArrowUp", "ArrowDown", "Tab"].includes(e.code)) e.preventDefault(); if (e.repeat) return; const k = e.code; this.keys[k] = true; this.audio.start();
      if (this.dialogue) { if (k === "KeyE" || k === "Space" || k === "Enter") this.advanceDialogue(); return; }
      if (k === "KeyE") this.interact(); else if (k === "Space") this.doRoll(); else if (k === "KeyJ") this.doAttack(); else if (k === "KeyF") this.castFlame(); else if (k === "KeyQ") this.castWard(); else if (k === "KeyR") this.applyOil(); else if (k === "KeyH") this.usePotion(); else if (k === "KeyV") this.toggleSense(); else if (k === "KeyP") this.doSave();
    };
    const ku = (e) => { this.keys[e.code] = false; };
    const md = (e) => { if (!this.ready || this.mode !== "play" || this.paused) return; this.audio.start(); if (document.pointerLockElement !== dom) { try { dom.requestPointerLock && dom.requestPointerLock(); } catch {} if (!this.dialogue) return; } if (this.dialogue) { this.advanceDialogue(); return; } if (e.button === 0) this.doAttack(); if (e.button === 2) this.keys.Block = true; };
    const mu = (e) => { if (e.button === 2) this.keys.Block = false; };
    const mm = (e) => { if (this.mode !== "play" || this.paused || document.pointerLockElement !== dom) return; this.camYaw -= e.movementX * 0.0032 * this.sens; this.camPitch = clamp(this.camPitch + e.movementY * 0.0026 * this.sens, -0.35, 0.95); };
    const cm = (e) => e.preventDefault(); const bl = () => { this.keys = {}; };
    window.addEventListener("keydown", kd); window.addEventListener("keyup", ku); dom.addEventListener("mousedown", md); window.addEventListener("mouseup", mu); window.addEventListener("mousemove", mm); dom.addEventListener("contextmenu", cm); window.addEventListener("blur", bl);
    this.cleanup = () => { window.removeEventListener("keydown", kd); window.removeEventListener("keyup", ku); dom.removeEventListener("mousedown", md); window.removeEventListener("mouseup", mu); window.removeEventListener("mousemove", mm); dom.removeEventListener("contextmenu", cm); window.removeEventListener("blur", bl); };
    this.ro = new ResizeObserver(() => this.resize()); this.ro.observe(this.mount);
  }
  resize() { const w = this.mount.clientWidth || 960, h = this.mount.clientHeight || 540; this.renderer.setSize(w, h, false); this.post && this.post.setSize(w, h); this.camera.aspect = w / h; this.camera.updateProjectionMatrix(); const pr = Math.min(window.devicePixelRatio || 1, 1.5); this.hud.width = w * pr; this.hud.height = h * pr; this.hpr = pr; this.W = w; this.H = h; }
  dispose() { cancelAnimationFrame(this.raf); this.cleanup && this.cleanup(); this.ro && this.ro.disconnect(); this.audio && this.audio.stop(); try { document.exitPointerLock && document.exitPointerLock(); } catch {} this.scene.traverse((o) => { if (o.geometry) o.geometry.dispose(); }); this.renderer.dispose(); this.renderer.domElement.remove(); this.hud.remove(); }
  begin() { this.mode = "play"; this.audio.start(); this.audio.music("fen"); this.renderer.domElement.focus(); }
  toast(t) { this.toasts.push({ t, life: 3.4 }); if (this.toasts.length > 4) this.toasts.shift(); }
  say(lines, then) { this.dialogue = { lines: Array.isArray(lines) ? lines : [lines], i: 0, then }; this.audio.sfx("talk"); }
  advanceDialogue() { const d = this.dialogue; if (!d) return; d.i++; this.audio.sfx("talk"); if (d.i >= d.lines.length) { this.dialogue = null; d.then && d.then(); } }
  toggleSense() { this.sense = !this.sense; this.audio.sfx("sense"); this.renderer.domElement.style.filter = this.sense ? "saturate(0.3) contrast(1.2) brightness(1.15) sepia(0.25)" : ""; }
  // ---- talking and interacting -----------------------------------------------------------------------------------------------
  nearest() {
    const P = this.P; let best = null, bd = 3.1; const t = (kind, o, x, z, r = 3.1) => { const d = Math.hypot(x - P.x, z - P.z); if (d < Math.min(bd, r)) { bd = d; best = { kind, o }; } };
    for (const n of this.npcs) t("npc", n, n.x, n.z); t("board", null, this.ow.board.x, this.ow.board.z, 3.4); t("lab", null, this.ow.lab.x, this.ow.lab.z, 3.4);
    for (const c of this.clues) if (!c.found && this.save.c[c.c] === 1) t("clue", c, c.x, c.z); for (const b of this.blooms) if (!b.got) t("bloom", b, b.x, b.z, 2.4); return best;
  }
  interact() {
    const n = this.nearest(); if (!n) return; const s = this.save;
    if (n.kind === "bloom") { n.o.got = true; n.o.m.visible = n.o.stem.visible = n.o.l.visible = false; s.blooms++; s.taken.push(this.blooms.indexOf(n.o)); this.audio.sfx("pick"); this.toast(`Marshbloom picked (${s.blooms})`); }
    else if (n.kind === "clue") { const c = n.o; c.found = true; c.g.visible = false; s.clues[c.c].push(c.i); this.audio.sfx("clue"); const left = 3 - s.clues[c.c].length; this.say([c.text, left ? `${left} more sign${left > 1 ? "s" : ""} to find.` : "You have all three signs. The tracks now lead to its lair (press V to see them)."], () => { if (!left) { s.c[c.c] = 2; this.buildTrail(); this.toast("Tracks found: follow them with Hunter Sense (V)"); this.doSave(false); } else this.doSave(false); }); }
    else if (n.kind === "board") this.talkBoard(); else if (n.kind === "lab") this.talkLab(); else if (n.kind === "npc") this.talkNpc(n.o);
  }
  talkBoard() {
    const s = this.save, c = s.c; if (c[0] === 1) return this.say(["CONTRACT: Marsh Spiders. Kill 5 marsh spiders at Reedmoor, west of the hamlet.", `(${s.bats}/5 killed)`]);
    if (c[0] === 3 && c[1] === 0) { c[1] = 1; this.save.hp = this.P.hp; return this.say(["CONTRACT: The Reed Stalker. Reward: 150 coin.", CONTRACTS[1].brief, "Mother Quill can brew you a Beast Oil from three Marshblooms."], () => { this.toast("New contract: The Reed Stalker"); this.doSave(false); }); }
    if (c[1] === 3 && c[2] === 0) { c[2] = 1; return this.say(["CONTRACT: The Three-Mouthed Hound. Reward: 300 coin.", CONTRACTS[2].brief], () => { this.toast("New contract: The Three-Mouthed Hound"); this.doSave(false); }); }
    if (c[2] === 3) return this.say("The board is bare. The fen is quiet. For now."); const i = this.contract(); this.say([`ACTIVE: ${CONTRACTS[i].name}`, c[i] === 1 ? `Find three signs near ${CONTRACTS[i].where}. (${s.clues[i].length}/3)` : `Follow the tracks to ${CONTRACTS[i].where}. Oil your blade first (brew at Mother Quill, press R to apply).`]);
  }
  talkLab() {
    const s = this.save, P = this.P; if (s.blooms >= 3) { s.blooms -= 3; s.oil++; this.audio.sfx("brew"); return this.say(["Mother Quill stirs the pot. Three blooms become one flask of Beast Oil.", "Press R in the field to coat your blade. It lasts about two minutes."], () => this.doSave(false)); }
    s.potions = Math.max(s.potions, 3); P.hp = P.max; this.audio.sfx("drink"); this.say(["Mother Quill tops up your Swallow flasks and binds your wounds.", `Marshblooms: ${s.blooms}/3. Pick glowing blooms around the fen, then bring them here for Beast Oil.`], () => this.doSave(false));
  }
  talkNpc(n) {
    const s = this.save; if (n.id === "reeve") { if (!s.met) { s.met = 1; return this.say(["Reeve Alder: Hunter. Saltreed is not a place you find by accident, so you have come for work.", "Reeve Alder: Read the board. Start with the marsh spiders at Reedmoor. Blades and oils matter little against spiders, but you will want the practice.", "Controls: left click to cut, right click to guard, Space to roll. Press V to see what the fen hides."], () => this.doSave(false)); } return this.say(s.c[2] === 3 ? "Reeve Alder: The fen is yours, hunter. Stay as long as you like." : "Reeve Alder: The board is the work. The rest is your trade."); }
    if (n.id === "quill") return this.talkLab(); if (n.id === "wick") return this.say(s.c[1] === 0 ? "Old Wick: Lamps burn low when the spiders are thick. Do not go near the Drowned Chapel until you are ready." : "Old Wick: A beast hates a wide-open fight. Roll through its attack, then hit it while it is recovering.");
  }
  // ---- actions -------------------------------------------------------------------------------------------------------------------
  doAttack() { const P = this.P; if (P.dead || P.roll >= 0 || P.stun > 0 || P.sta < 8) return; if (P.atk >= 0) { if (P.atk > 0.4) P.queued = true; return; } this.startAtk(); }
  startAtk() { const P = this.P; P.comboN = P.comboT > 0 ? (P.comboN % 3) + 1 : 1; P.atk = 0; P.queued = false; P.hitDone = false; P.sta -= 8; this.audio.sfx("swing"); }
  doRoll() { const P = this.P; if (P.dead || P.roll >= 0 || P.stun > 0 || P.sta < 18) return; const [mx, mz] = this.moveVec(); const f = fwd(P.yaw); P.rx = mx || mz ? mx : f[0]; P.rz = mx || mz ? mz : f[1]; P.roll = 0; P.inv = 0.45; P.atk = -1; P.sta -= 18; this.audio.sfx("roll"); }
  usePotion() { const P = this.P, s = this.save; if (s.potions <= 0 || P.hp >= P.max || P.dead) return; s.potions--; P.hp = Math.min(P.max, P.hp + 45); this.audio.sfx("drink"); this.toast(`Swallow: +45 health (${s.potions} left)`); }
  applyOil() { const P = this.P, s = this.save; if (s.oil <= 0) return this.toast("No Beast Oil. Brew it at Mother Quill's shack."); s.oil--; P.oilT = 120; this.bladeMat.emissive.set("#ff6a1a"); this.audio.sfx("brew"); this.toast("Beast Oil on your blade (2 minutes)"); }
  castFlame() { const P = this.P; if (P.dead || P.flameCd > 0 || P.sta < 35) return; P.flameCd = 3; P.sta -= 35; this.audio.sfx("flame"); const f = fwd(P.yaw); for (let i = 0; i < 22; i++) this.fx.push({ x: P.x + f[0] * (0.8 + Math.random() * 5), y: P.y + 0.9 + Math.random() * 0.8, z: P.z + f[1] * (0.8 + Math.random() * 5), life: 0.5, c: i % 2 ? "#ff7a1a" : "#ffd24a" }); for (const e of this.enemies) { if (e.dead) continue; const dx = e.x - P.x, dz = e.z - P.z, d = Math.hypot(dx, dz); if (d > 6.5 + e.r) continue; if (Math.abs(wrap(Math.atan2(dx, dz) - P.yaw)) > 0.8) continue; this.hurt(e, 30, dx, dz, true); e.burn = 4; } }
  castWard() { const P = this.P; if (P.dead || P.ward > 0 || P.sta < 30) return; P.sta -= 30; P.ward = 7; this.audio.sfx("ward"); this.toast("Ward: the next blow is turned aside"); }
  moveVec() { const k = this.keys; const ax = (k.KeyD ? 1 : 0) - (k.KeyA ? 1 : 0), az = (k.KeyW ? 1 : 0) - (k.KeyS ? 1 : 0); if (!ax && !az) return [0, 0]; const f = fwd(this.camYaw), r = [-f[1], f[0]]; const x = f[0] * az + r[0] * ax, z = f[1] * az + r[1] * ax, m = Math.hypot(x, z); return [x / m, z / m]; }
  hurtPlayer(dmg, fx, fz, big = false) {
    const P = this.P; if (P.dead || P.inv > 0) return; if (P.ward > 0) { P.ward = 0; this.audio.sfx("parry"); this.toast("Ward broken"); P.inv = 0.4; this.shake = 0.3; return; }
    if (P.block && P.parry > 0) { this.audio.sfx("parry"); this.shake = 0.3; return "parry"; } if (P.block) { dmg *= 0.35; P.sta -= 14; this.audio.sfx("parry"); } else this.audio.sfx("hurt");
    P.hp -= dmg; P.inv = 0.5; P.stun = big ? 0.5 : 0.18; P.kx = fx * (big ? 6 : 2.5); P.kz = fz * (big ? 6 : 2.5); this.shake = big ? 0.8 : 0.4; this.flash = 0.35; if (P.atk >= 0 && !P.block) P.atk = -1;
    if (P.hp <= 0) { P.hp = 0; P.dead = true; P.deadT = 0; this.audio.sfx("die"); this.beastFight = null; setTimeout(() => this.onEvent("dead"), 1800); }
    return "hit";
  }
  hurt(e, dmg, dx, dz, fire = false) {
    if (e.dead) return; if (e.kind === "beast") { if (this.P.oilT <= 0 && !fire) { dmg *= 0.3; if (!this.toldOil) { this.toldOil = 1; this.toast("Your plain steel barely scratches it. A hunter oils the blade first."); } } if (e.vuln > 0) dmg *= 1.5; e.hp -= dmg; if (e.st === "sleep") this.wakeBeast(e); } else e.hp -= dmg;
    e.hurt = 0.2; this.shake = Math.max(this.shake, 0.25); this.audio.sfx("hit"); for (let i = 0; i < 6; i++) this.fx.push({ x: e.x + (Math.random() - 0.5), y: (e.y || 0) + 1 + Math.random(), z: e.z + (Math.random() - 0.5), life: 0.35, c: e.kind === "beast" ? "#a8ff6a" : "#8a1a1a" });
    if (e.hp <= 0) this.kill(e); else if (e.kind === "spider" || e.kind === "ghoul") { e.stun = 0.35; }
  }
  kill(e) {
    e.dead = true; e.deadT = 0; this.audio.sfx(e.kind === "beast" ? "die" : "coin"); const s = this.save;
    if (e.kind === "ghoul") { s.coin += 12; this.toast("Ghoul slain (+12 coin)"); }
    else if (e.kind === "spider") { s.bats++; if (s.bats >= 5 && s.c[0] === 1) { s.c[0] = 3; s.coin += 60; this.toast("Contract complete: Marsh Spiders (+60 coin). Read the board."); this.doSave(false); } else if (s.c[0] === 1) this.toast(`Spiders: ${s.bats}/5`); }
    else { s.dead[e.contract - 1] = 1; s.c[e.contract] = 3; const rew = e.contract === 1 ? 150 : 300; s.coin += rew; this.beastFight = null; this.audio.music("fen"); this.toast(`${e.B.name} is dead (+${rew} coin)`); this.doSave(false); if (e.contract === 2) setTimeout(() => this.onEvent("victory"), 3200); }
  }
  wakeBeast(e) { if (e.st !== "sleep") return; e.st = "stalk"; e.t = 0; e.cd = 1.2; this.beastFight = e; this.audio.music("fight"); this.audio.sfx("roar"); this.shake = 0.9; this.toast(e.B.name); }
  // ---- update ---------------------------------------------------------------------------------------------------------------------
  update(dt) {
    this.time += dt; this.save.t += dt; const P = this.P; this.shake = Math.max(0, this.shake - dt * 2); this.flash = Math.max(0, this.flash - dt * 2); P.flameCd = Math.max(0, P.flameCd - dt); P.ward = Math.max(0, P.ward - dt); if (P.oilT > 0) { P.oilT -= dt; if (P.oilT <= 0) this.bladeMat.emissive.set("#000000"); }
    if (P.dead) { P.deadT += dt; } else this.updatePlayer(dt);
    this.updateEnemies(dt); this.updateWorld(dt); for (const t of this.toasts) t.life -= dt; this.toasts = this.toasts.filter((t) => t.life > 0);
    let danger = 0; for (const e of this.enemies) if (!e.dead && e.kind === "beast") danger = Math.max(danger, clamp(1 - (Math.hypot(e.x - P.x, e.z - P.z) - 6) / 40, 0, 1) * (e.st === "sleep" ? 0.55 : 1)); this.audio.setDanger(danger);
    this.prompt = ""; if (!this.dialogue && !P.dead) { const n = this.nearest(); if (n) this.prompt = n.kind === "npc" ? `E: Talk to ${n.o.name}` : n.kind === "board" ? "E: Read the contract board" : n.kind === "lab" ? "E: Mother Quill's workshop (brew, restock)" : n.kind === "clue" ? "E: Investigate" : "E: Pick Marshbloom"; }
  }
  updatePlayer(dt) {
    const P = this.P, k = this.keys; P.inv = Math.max(0, P.inv - dt); P.stun = Math.max(0, P.stun - dt); P.parry = Math.max(0, P.parry - dt); P.comboT = Math.max(0, P.comboT - dt); P.sta = Math.min(100, P.sta + (P.block || P.atk >= 0 ? 6 : 22) * dt);
    if (P.burn > 0) { P.burn -= dt; P.hp -= 3 * dt; }
    const wasB = P.block; P.block = !!k.Block && P.roll < 0 && P.atk < 0 && P.sta > 1; if (P.block && !wasB) P.parry = 0.2;
    let [mx, mz] = this.moveVec(); if (P.stun > 0) { mx = mz = 0; P.x += P.kx * dt; P.z += P.kz * dt; P.kx *= 0.88; P.kz *= 0.88; }
    const wade = terrainAt(P.x, P.z) < WATER - 0.1 && !this.onBoards(P.x, P.z); const top = (P.block ? 2.2 : (k.ShiftLeft || k.ShiftRight) && P.sta > 5 ? 6.2 : 4.4) * (wade ? 0.55 : 1); let spd = 0;
    if (P.roll >= 0 || P.atk >= 0 || P.stun > 0) { P.vx *= 0.85; P.vz *= 0.85; }
    if (P.roll >= 0) { P.roll += dt / 0.5; P.x += P.rx * 8.6 * dt; P.z += P.rz * 8.6 * dt; spd = 1.3; P.yaw = Math.atan2(P.rx, P.rz); if (P.roll >= 1) P.roll = -1; }
    else if (P.atk >= 0) { P.atk += dt / 0.5; const f = fwd(P.yaw); if (P.atk < 0.4) { P.x += f[0] * 1.0 * dt; P.z += f[1] * 1.0 * dt; } if (P.atk > 0.3 && !P.hitDone) { P.hitDone = true; this.swordHit(); } if (P.atk >= 1) { P.atk = -1; P.comboT = 0.55; if (P.queued && P.sta > 8) this.startAtk(); } }
    else {
      const tvx = mx * top, tvz = mz * top, acc = mx || mz ? 12 : 18, dvx = tvx - P.vx, dvz = tvz - P.vz, dl = Math.hypot(dvx, dvz), st = acc * dt; if (dl > st) { P.vx += dvx / dl * st; P.vz += dvz / dl * st; } else { P.vx = tvx; P.vz = tvz; }
      const sp2 = Math.hypot(P.vx, P.vz); if (sp2 > 0.05) { const ty = Math.atan2(P.vx, P.vz), df = wrap(ty - P.yaw), kk = Math.max(0.3, 1 - Math.abs(df) / 3.0), mt = 8 * dt; if (!P.block) P.yaw += clamp(df, -mt, mt); else P.yaw += wrap(this.camYaw - P.yaw) * Math.min(1, dt * 8); P.x += P.vx * kk * dt; P.z += P.vz * kk * dt; spd = sp2 * kk / 4.4; if (top > 5 && sp2 > 4.5) P.sta -= 14 * dt; }
      else if (P.block) P.yaw += wrap(this.camYaw - P.yaw) * Math.min(1, dt * 8);
    }
    // walls and water: never walk into deep water; keep to land and boards
    const ox = P.ox ?? P.x, oz = P.oz ?? P.z; let [nx, nz] = this.walls.push(P.x, P.z, 0.45); if (!walkable(nx, nz)) { if (walkable(nx, oz)) nz = oz; else if (walkable(ox, nz)) nx = ox; else { nx = ox; nz = oz; } } P.x = nx; P.z = nz; P.ox = nx; P.oz = nz;
    P.y = lerp(P.y, groundAt(P.x, P.z) - (wade ? 0.35 : 0), Math.min(1, dt * 16)); P.speed = spd;
    if (P.hp <= 0 && !P.dead) { P.dead = true; P.deadT = 0; this.audio.sfx("die"); setTimeout(() => this.onEvent("dead"), 1800); }
  }
  onBoards(x, z) { return groundAt(x, z) === WALK_Y; }
  swordHit() {
    const P = this.P, f = fwd(P.yaw), base = P.comboN === 3 ? 30 : 20, reach = P.comboN === 3 ? 3.2 : 2.7; let hit = false;
    for (const e of this.enemies) { if (e.dead) continue; const dx = e.x - P.x, dz = e.z - P.z, d = Math.hypot(dx, dz); if (d > reach + e.r) continue; if (Math.abs(wrap(Math.atan2(dx, dz) - P.yaw)) > 1.1 && !(e.kind === "beast" && d < 5)) continue; this.hurt(e, base * (P.oilT > 0 && e.kind === "beast" ? 1 : 1), dx, dz); hit = true; }
    this.audio.sfx(hit ? "slash" : "swing");
  }
  updateEnemies(dt) {
    const P = this.P; for (const e of this.enemies) {
      if (e.dead) { e.deadT += dt; if (e.kind === "beast") { e.inner.rotation.z = Math.min(1.4, e.deadT * 1.2); e.rig.position.y -= dt * 0.15; if (e.deadT > 5) e.rig.visible = false; } else if (e.kind === "ghoul") { e.inner.rotation.x = Math.max(-1.45, -e.deadT * 3); e.rig.position.y -= dt * 0.12; if (e.deadT > 5) e.rig.visible = false; } else { e.rig.position.y -= dt * 3; e.rig.rotation.z += dt * 4; if (e.deadT > 1.5) e.rig.visible = false; } continue; }
      e.hurt = Math.max(0, e.hurt - dt); if (e.burn > 0) { e.burn -= dt; e.hp -= 6 * dt; if (e.hp <= 0) { this.kill(e); continue; } }
      { const far = Math.hypot(e.x - P.x, e.z - P.z) > 85; if (far && this.beastFight !== e && (e.kind === "spider" || e.kind === "ghoul" || e.st === "sleep" || e.st === "stalk")) { e.rig.visible = false; continue; } if (!e.dead) e.rig.visible = true; }
      if (e.kind === "spider") this.spiderAI(e, dt); else if (e.kind === "ghoul") this.ghoulAI(e, dt); else this.beastAI(e, dt);
    }
  }
  spiderAI(e, dt) {
    const P = this.P, c = e.cr; e.t += dt; c.mixer.update(dt); e.cd -= dt; const dx = P.x - e.x, dz = P.z - e.z, d = Math.hypot(dx, dz) || 1; const face = (a, k) => { e.yaw += wrap(a - e.yaw) * Math.min(1, dt * k); };
    const step = (sp, ang) => { const nx = e.x + Math.sin(ang) * sp * dt, nz = e.z + Math.cos(ang) * sp * dt; if (walkable(nx, nz)) { e.x = nx; e.z = nz; } };
    if (e.stun > 0) { e.stun -= dt; e.rig.position.set(e.x, groundAt(e.x, e.z), e.z); e.rig.rotation.set(0, e.yaw + Math.PI, 0); return; }
    if (e.st === "wander") { if (d < 15 && !P.dead) { e.st = "chase"; this.audio.sfx("alert"); } else { e.ang += Math.sin(e.t * 0.4 + e.home[0]) * dt * 0.8; const hx = e.home[0] - e.x, hz = e.home[1] - e.z; const back = Math.hypot(hx, hz) > 9 ? Math.atan2(hx, hz) : e.ang; face(back, 3); step(1.1, e.yaw); c.play("Wolf Spider Armature|Spider walking", { speed: 0.9 }); } }
    else if (e.st === "chase") { if (d > 28 || P.dead) e.st = "wander"; else { face(Math.atan2(dx, dz), 8); if (d > 2.0) { step(5.4, e.yaw); c.play("Wolf Spider Armature|Spider running", { speed: 1.3 }); } else if (e.cd <= 0) { e.st = "wind"; e.wind = 0; e.hitDone = false; c.play("Wolf Spider Armature|Spider walking fast", { speed: 0.4 }); } else c.play("Wolf Spider Armature|Spider walking fast", { speed: 1 }); } }
    else if (e.st === "wind") { e.wind += dt; face(Math.atan2(dx, dz), 6); if (e.wind > 0.5) { e.st = "strike"; e.wind = 0; } }
    else if (e.st === "strike") { e.wind += dt; step(11, e.yaw); if (!e.hitDone && d < 1.9) { e.hitDone = true; this.hurtPlayer(9, dx / d, dz / d); } if (e.wind > 0.4) { e.st = "chase"; e.cd = 1.6 + Math.random() * 1.2; } }
    e.y = lerp(e.y, groundAt(e.x, e.z), Math.min(1, dt * 12)); e.rig.position.set(e.x, e.y, e.z); e.rig.rotation.set(e.st === "wind" ? -0.25 : 0, e.yaw + Math.PI, 0);
  }
  beastAI(e, dt) {
    const P = this.P, B = e.B; e.t += dt; const dx = P.x - e.x, dz = P.z - e.z, d = Math.hypot(dx, dz) || 1, toP = Math.atan2(dx, dz); e.cd -= dt; e.vuln = Math.max(0, e.vuln - dt);
    const bob = Math.sin(this.time * 2) * 0.02;
    if (e.st === "sleep") { if (d < 15 && !P.dead) this.wakeBeast(e); e.inner.scale.y = 1 + bob; e.inner.rotation.x = 0.05; return this.placeBeast(e); }
    if (P.dead) { e.st = "idle"; return this.placeBeast(e); }
    if (e.hp < e.max * 0.5 && e.phase === 1) { e.phase = 2; this.audio.sfx("roar"); this.toast(e.key === "hound" ? "A head falls. The Hound is faster." : "The Stalker is enraged."); this.shake = 0.8; }
    const fast = e.phase === 2 ? 0.7 : 1;
    if (e.st === "stalk" || e.st === "idle") { e.yaw += clamp(wrap(toP - e.yaw), -2.2 * dt, 2.2 * dt); const want = 7; const sp = d > want + 2 ? 4.6 : d < want - 2 ? -2.4 : 0; this.moveBeast(e, Math.sin(e.yaw) * sp * dt, Math.cos(e.yaw) * sp * dt); e.inner.rotation.x = lerp(e.inner.rotation.x, 0.08, dt * 4); if (e.cd <= 0) { const r = Math.random(); e.atk = d < B.reach + 1.2 && r < 0.45 ? "swipe" : r < 0.72 ? "charge" : e.key === "hound" && r < 0.9 ? "triple" : "slam"; if (e.atk === "swipe" && d > B.reach + 1.5) e.atk = "charge"; e.st = "wind"; e.t = 0; e.wind = (e.atk === "slam" ? 1.2 : e.atk === "swipe" ? 0.7 : 0.95) * fast; e.hitDone = false; e.dashX = Math.sin(toP); e.dashZ = Math.cos(toP); this.audio.sfx("swing"); } }
    else if (e.st === "wind") { e.yaw += clamp(wrap(toP - e.yaw), -3 * dt, 3 * dt); e.inner.rotation.x = lerp(e.inner.rotation.x, -0.35, dt * 8); for (const m of e.mats) m.emissive.setRGB(0.5 + Math.sin(e.t * 25) * 0.15, 0.04, 0.0); if (e.t >= e.wind) { e.st = "strike"; e.t = 0; e.dashX = Math.sin(e.yaw); e.dashZ = Math.cos(e.yaw); for (const m of e.mats) m.emissive.setRGB(0, 0, 0); if (e.atk === "slam") { this.audio.sfx("slam"); this.shake = 1.0; for (let i = 0; i < 24; i++) { const a = i / 24 * 6.28; this.fx.push({ x: e.x + Math.cos(a) * 4, y: e.y + 0.4, z: e.z + Math.sin(a) * 4, life: 0.6, c: "#9a8a6a" }); } if (d < 7.2) this.hitPlayerFrom(e, B.dmg * 0.9, true); } } }
    else if (e.st === "strike") {
      const dur = e.atk === "charge" ? 0.8 : e.atk === "triple" ? 1.2 : 0.45; e.inner.rotation.x = lerp(e.inner.rotation.x, 0.3, dt * 10);
      if (e.atk === "charge") { this.moveBeast(e, e.dashX * 15 * dt, e.dashZ * 15 * dt); if (!e.hitDone && d < 3.0) { e.hitDone = true; this.hitPlayerFrom(e, B.dmg * 1.2, true); } }
      else if (e.atk === "swipe") { if (!e.hitDone && e.t > 0.15 && d < B.reach + 0.6 && Math.abs(wrap(toP - e.yaw)) < 1.2) { e.hitDone = true; this.hitPlayerFrom(e, B.dmg, false); } }
      else if (e.atk === "triple") { const n = Math.floor(e.t / 0.4); this.moveBeast(e, Math.sin(e.yaw) * 6 * dt, Math.cos(e.yaw) * 6 * dt); if (n <= 2 && !e["hit" + n] && (e.t % 0.4) > 0.12 && d < B.reach + 0.8) { e["hit" + n] = true; this.hitPlayerFrom(e, B.dmg * 0.55, false); } if (n >= 3) e.t = dur; }
      if (e.t >= dur) { e.st = "recover"; e.t = 0; e.hit0 = e.hit1 = e.hit2 = false; e.vuln = 1.6 * (e.phase === 2 ? 0.8 : 1); }
    } else if (e.st === "recover") { e.inner.rotation.x = lerp(e.inner.rotation.x, 0.25, dt * 5); if (e.t > 1.5 * fast) { e.st = "stalk"; e.cd = (e.phase === 2 ? 0.6 : 1.3) + Math.random() * 0.8; } }
    e.inner.scale.y = 1 + Math.sin(this.time * 3) * 0.015; for (const m of e.mats) if (e.st !== "wind") m.emissive.setRGB(e.hurt > 0 ? 0.35 : (e.burn > 0 ? 0.25 : 0), e.hurt > 0 ? 0.06 : 0, 0);
    this.placeBeast(e);
  }
  moveBeast(e, dx, dz) { let nx = e.x + dx, nz = e.z + dz; const ok = (x, z) => terrainAt(x, z) > -0.5 && Math.hypot(x - e.home[0], z - e.home[1]) < 30; if (!ok(nx, nz)) { if (ok(nx, e.z)) nz = e.z; else if (ok(e.x, nz)) nx = e.x; else { nx = e.x; nz = e.z; } } e.x = nx; e.z = nz; }
  placeBeast(e) { e.y = lerp(e.y, groundAt(e.x, e.z), 0.2); e.rig.position.set(e.x, e.y, e.z); e.rig.rotation.y = e.yaw + (e.B.yawOff || 0); }
  hitPlayerFrom(e, dmg, big) { const P = this.P, dx = P.x - e.x, dz = P.z - e.z, d = Math.hypot(dx, dz) || 1; const r = this.hurtPlayer(dmg, dx / d, dz / d, big); if (r === "parry") { e.st = "recover"; e.t = 0; e.vuln = 2.4; this.toast("Parried! Strike now"); } }
  updateWorld(dt) {
    const P = this.P; this.fen.wt.offset.x += dt * 0.004; this.fen.wt.offset.y += dt * 0.003;
    const pos = this.flies.pts.geometry.attributes.position; for (let i = 0; i < pos.count; i++) { const s = this.flies.seed[i]; pos.setX(i, pos.getX(i) + Math.sin(this.time * 0.6 + s) * dt * 0.6); pos.setY(i, pos.getY(i) + Math.cos(this.time * 0.9 + s) * dt * 0.3); } pos.needsUpdate = true;
    for (const c of this.clues) { if (c.found) continue; c.core.rotation.y = this.time * 2; c.core.position.y = 0.9 + Math.sin(this.time * 2 + c.i) * 0.08; const act = this.save.c[c.c] === 1; c.g.visible = act; c.core.material.opacity = this.sense ? 1 : 0.35; c.core.scale.setScalar(this.sense ? 1.6 : 0.8); }
    for (const b of this.blooms) if (!b.got) { b.m.position.y = b.y + 0.55 + Math.sin(this.time * 2 + b.x) * 0.04; }
    for (const t of this.foot) t.material.opacity = this.sense ? 0.9 : 0;
    for (const n of this.npcs) { const d = Math.hypot(n.x - P.x, n.z - P.z); if (d < 8) n.rig.rotation.y += wrap(Math.atan2(P.x - n.x, P.z - n.z) - n.rig.rotation.y) * Math.min(1, dt * 4); if (n.rig.userData.rig) pose(n.rig.userData.rig, { t: this.time + n.t, speed: 0 }, dt); }
    for (let i = this.fx.length - 1; i >= 0; i--) { const f = this.fx[i]; f.life -= dt; f.y += dt * 1.2; if (f.life <= 0) this.fx.splice(i, 1); }
    this.mist = (this.mist || 0) + dt;
  }
  // ---- camera, drawing -----------------------------------------------------------------------------------------------------------
  place() {
    const P = this.P, cam = this.camera; this.rig.position.set(P.x, P.y, P.z); this.rig.rotation.y = P.yaw;
    const yaw = this.camYaw, cp = this.camPitch, dist = this.camDist, f = fwd(yaw), r = [-f[1], f[0]]; const tx = P.x + r[0] * 0.55, ty = P.y + 1.55, tz = P.z + r[1] * 0.55;
    let cx = tx - f[0] * Math.cos(cp) * dist, cz = tz - f[1] * Math.cos(cp) * dist, cy = ty + Math.sin(cp) * dist; cy = Math.max(cy, groundAt(cx, cz) + 0.7, WATER + 0.5);
    const sh = this.shake * 0.2; cam.position.set(cx + (Math.random() - 0.5) * sh, cy + (Math.random() - 0.5) * sh, cz + (Math.random() - 0.5) * sh); cam.lookAt(tx, ty, tz);
    this.moon.position.set(P.x - 40, 60, P.z - 30); this.moon.target.position.set(P.x, P.y, P.z); this.moon.target.updateMatrixWorld();
    this.scene.fog.density = this.sense ? 0.009 : 0.013;
    const atk = P.atk; this.blade.visible = true; let sw = -0.25, sy = 0.15; if (atk >= 0) { const q = atk, c = P.comboN; const a = q < 0.3 ? -(q / 0.3) * 1.3 : -1.3 + ((q - 0.3) / 0.7) * 3; sw = c === 2 ? 0 : a; sy = c === 2 ? (q < 0.3 ? 1.4 - q * 3 : -1.4 + (q - 0.3) * 4) : 0.1; }
    if (this.bladeInHand) { this.holdInHand(this.blade); } else { this.blade.position.set(0.34, 1.0, 0.12); this.blade.rotation.set(P.block ? -1.2 : sw, P.block ? 0.4 : sy, 0.1); }
    this.rig.visible = !(P.dead && P.deadT > 2);
    pose(this.rig.userData.rig, { t: this.stridePhase(P.speed, this.time), speed: P.speed, atk: atk >= 0 ? atk : -1, atkType: P.comboN === 2 ? 1 : 0, roll: P.roll >= 0 ? 1 : 0, parry: P.block ? 1 : 0, dead: P.dead ? 1 : undefined, stun: P.stun > 0 ? 1 : 0 }, 1 / 60);
    for (const e of this.fxMeshes || []) this.scene.remove(e); if (this.fxPoints) { this.scene.remove(this.fxPoints); this.fxPoints.geometry.dispose(); this.fxPoints = null; }
    if (this.fx.length) { const g = new THREE.BufferGeometry(), pos = new Float32Array(this.fx.length * 3), col = new Float32Array(this.fx.length * 3), cc = new THREE.Color(); this.fx.forEach((p, i) => { pos.set([p.x, p.y, p.z], i * 3); cc.set(p.c || "#fff"); col.set([cc.r, cc.g, cc.b], i * 3); }); g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.BufferAttribute(col, 3)); this.fxPoints = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.32, vertexColors: true, sizeAttenuation: true })); this.scene.add(this.fxPoints); }
  }
  loop(now) {
    this.raf = requestAnimationFrame(this.loop); const dt = Math.min(0.05, (now - this.last) / 1000); this.last = now; if (!this.ready) return;
    try { if (this.mode === "play" && !this.paused) this.update(dt); this.place(); this.render(dt); } catch (e) { this.err = e; console.error("mirewatch", e); }
  }
  render(dt) { if (this.post) this.post.render(dt, this.flash); else this.renderer.render(this.scene, this.camera); this.drawHud(); }
  drawHud() {
    const c = this.hctx, W = this.hud.width, H = this.hud.height, pr = this.hpr || 1; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, W, H); if (this.mode !== "play") return; c.scale(pr, pr); const w = W / pr, h = H / pr, P = this.P, s = this.save;
    const bar = (x, y, bw, bh, v, col, bg = "rgba(0,0,0,.55)") => { c.fillStyle = bg; c.fillRect(x - 2, y - 2, bw + 4, bh + 4); c.fillStyle = col; c.fillRect(x, y, bw * clamp(v, 0, 1), bh); };
    bar(16, 16, 220, 12, P.hp / P.max, P.hp < 30 ? "#e0342a" : "#b8352b"); bar(16, 34, 160, 7, P.sta / 100, "#d8c14a"); c.font = "13px Georgia,serif"; c.fillStyle = "#d9e6dc"; c.textAlign = "left";
    c.fillText(`Swallow x${s.potions} (H)   Oil x${s.oil} (R)   Blooms ${s.blooms}/3   Coin ${s.coin}`, 16, 62); if (P.oilT > 0) { c.fillStyle = "#ff8a3a"; c.fillText(`Blade oiled ${Math.ceil(P.oilT)}s`, 16, 80); } if (P.ward > 0) { c.fillStyle = "#8ad0ff"; c.fillText("Ward up", 16, P.oilT > 0 ? 98 : 80); }
    const ci = this.contract(); c.textAlign = "right"; c.fillStyle = "#e8d9a8"; c.font = "bold 14px Georgia,serif"; c.fillText(ci < 0 ? (s.c[2] === 3 ? "All contracts complete" : "Read the board") : CONTRACTS[ci].name, w - 16, 24); c.font = "12px Georgia,serif"; c.fillStyle = "#cfd9cc"; c.fillText(ci < 0 ? "Notice board in the hamlet" : ci === 0 ? `Spiders ${s.bats}/5 at Reedmoor` : s.c[ci] === 1 ? `Signs ${s.clues[ci].length}/3 near ${CONTRACTS[ci].where}` : `Hunt it at ${CONTRACTS[ci].where}`, w - 16, 42);
    // beast bar
    if (this.beastFight && !this.beastFight.dead) { const e = this.beastFight, bw = Math.min(420, w - 80); c.textAlign = "center"; c.fillStyle = "#f0e0c0"; c.font = "bold 14px Georgia,serif"; c.fillText(e.B.name, w / 2, h - 56); bar(w / 2 - bw / 2, h - 46, bw, 10, e.hp / e.max, e.vuln > 0 ? "#ffd24a" : "#9a2a2a"); }
    // minimap
    const mr = 56, mx = w - mr - 16, my = h - mr - 16; c.save(); c.beginPath(); c.arc(mx, my, mr, 0, 6.3); c.clip(); c.fillStyle = "#0d1816"; c.fillRect(mx - mr, my - mr, mr * 2, mr * 2); const sc = 0.5; for (const k in ISLES) { const I = ISLES[k]; c.fillStyle = "#3a4a38"; c.beginPath(); c.arc(mx + (I.x - P.x) * sc, my + (I.z - P.z) * sc, I.r * sc * 0.8, 0, 6.3); c.fill(); }
    for (const e of this.enemies) if (!e.dead && e.kind === "beast" && this.beastFight === e) { c.fillStyle = "#ff4a3a"; c.beginPath(); c.arc(mx + (e.x - P.x) * sc, my + (e.z - P.z) * sc, 4, 0, 6.3); c.fill(); } for (const q of this.clues) if (!q.found && this.save.c[q.c] === 1) { c.fillStyle = "#ff9a3a"; c.beginPath(); c.arc(mx + (q.x - P.x) * sc, my + (q.z - P.z) * sc, 2.5, 0, 6.3); c.fill(); }
    c.restore(); c.strokeStyle = "rgba(232,217,168,.6)"; c.lineWidth = 2; c.beginPath(); c.arc(mx, my, mr, 0, 6.3); c.stroke(); c.fillStyle = "#fff"; c.beginPath(); const a = this.camYaw; c.moveTo(mx - Math.sin(a) * 0 , my - 6); c.lineTo(mx + 4, my + 4); c.lineTo(mx - 4, my + 4); c.closePath(); c.fill();
    if (this.sense) { c.fillStyle = "rgba(255,154,58,.9)"; c.textAlign = "center"; c.font = "13px Georgia,serif"; c.fillText("HUNTER SENSE", w / 2, 24); }
    if (this.prompt) { c.textAlign = "center"; c.font = "15px Georgia,serif"; c.fillStyle = "rgba(0,0,0,.6)"; const tw = c.measureText(this.prompt).width + 24; c.fillRect(w / 2 - tw / 2, h - 118, tw, 28); c.fillStyle = "#f4ecd0"; c.fillText(this.prompt, w / 2, h - 99); }
    this.toasts.forEach((t, i) => { c.textAlign = "center"; c.font = "14px Georgia,serif"; c.globalAlpha = Math.min(1, t.life); c.fillStyle = "rgba(0,0,0,.55)"; const tw = c.measureText(t.t).width + 24; c.fillRect(w / 2 - tw / 2, 70 + i * 30, tw, 24); c.fillStyle = "#f4ecd0"; c.fillText(t.t, w / 2, 87 + i * 30); c.globalAlpha = 1; });
    if (this.flash > 0) { c.fillStyle = `rgba(160,20,20,${this.flash * 0.5})`; c.fillRect(0, 0, w, h); }
    if (this.dialogue) { const d = this.dialogue, bw = Math.min(720, w - 40), bh = 96, x = w / 2 - bw / 2, y = h - bh - 24; c.fillStyle = "rgba(10,14,14,.88)"; c.fillRect(x, y, bw, bh); c.strokeStyle = "rgba(232,217,168,.5)"; c.strokeRect(x, y, bw, bh); c.textAlign = "left"; c.fillStyle = "#f0e6c8"; c.font = "16px Georgia,serif"; const words = d.lines[d.i].split(" "); let line = "", yy = y + 30; for (const wd of words) { const t = line + wd + " "; if (c.measureText(t).width > bw - 36) { c.fillText(line, x + 18, yy); line = wd + " "; yy += 22; } else line = t; } c.fillText(line, x + 18, yy); c.fillStyle = "#9aa89a"; c.font = "12px Georgia,serif"; c.textAlign = "right"; c.fillText("E / click to continue", x + bw - 14, y + bh - 10); }
    if (this.P.dead) { c.fillStyle = `rgba(0,0,0,${Math.min(0.75, this.P.deadT * 0.4)})`; c.fillRect(0, 0, w, h); }
  }
}
