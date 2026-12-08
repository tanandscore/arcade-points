// @ts-nocheck
// ARDENFALL: Chime of the Lost Vale. Third-person lock-on sword adventure: village, overworld, temple dungeon, boss.
import * as THREE from "three";
import { makeActor, pose } from "./actor";
import { buildTerrain, buildOverworld, buildDungeon, heightAt, Walls, loadGLB, place, makeCrate, R, DUN, WATER_Y, LAKE, fixUV, dry } from "./world";
import { Audio } from "./audio";
import { creature } from "./fauna";
import { makePost } from "./postfx";
import { QUEST, newSave, SONGS } from "./campaign";

const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
const wrap = (a) => { while (a > Math.PI) a -= Math.PI * 2; while (a < -Math.PI) a += Math.PI * 2; return a; };
const rng = (s = 7) => () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
const QUAL = { low: { pr: 1, shadow: 0 }, med: { pr: 1.25, shadow: 1 }, high: { pr: 1.75, shadow: 1 } };
const fwd = (yaw) => [Math.sin(yaw), Math.cos(yaw)];

export class Game {
  constructor(mount, { save, slot = 0, quality = "med", onSave, onEvent }) {
    this.mount = mount; this.save = save || newSave(); this.slot = slot; this.onSave = onSave || (() => {}); this.onEvent = onEvent || (() => {}); this.q = QUAL[quality] || QUAL.med; this.qname = quality;
    if (typeof location !== "undefined" && /[?&]qa/.test(location.search)) (window as any).__ardenfall = this;
    this.keys = {}; this.mode = "menu"; this.paused = false; this.time = 0; this.toasts = []; this.dialogue = null; this.enemies = []; this.npcs = []; this.arrows = []; this.fx = []; this.pickups = []; this.chests = [];
    this.camYaw = Math.PI; this.camPitch = 0.3; this.camDist = 6.2; this.sens = 1; this.lock = null; this.songBuf = []; this.songUI = 0; this.where = "world"; this.shake = 0; this.flash = 0; this.hitStop = 0; this.rnd = rng(11); this.err = null;
  }
  async init(progress = () => {}) {
    const step = (p, t) => { progress(p, t); return new Promise((r) => setTimeout(r, 0)); };
    const r = (this.renderer = new THREE.WebGLRenderer({ antialias: this.q.pr <= 1.25, powerPreference: "high-performance" })); r.setPixelRatio(Math.min(window.devicePixelRatio || 1, this.q.pr)); r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.05;
    if (this.q.shadow) { r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; }
    this.mount.appendChild(r.domElement); r.domElement.style.cssText = "position:absolute;inset:0;width:100%;height:100%;display:block;outline:0"; r.domElement.tabIndex = 0;
    this.hud = document.createElement("canvas"); this.hud.style.cssText = "position:absolute;inset:0;width:100%;height:100%;pointer-events:none"; this.mount.appendChild(this.hud); this.hctx = this.hud.getContext("2d");
    const sc = (this.scene = new THREE.Scene()); sc.background = new THREE.Color("#9ccbe6"); sc.fog = new THREE.Fog("#a9d0e6", 60, 260);
    this.camera = new THREE.PerspectiveCamera(60, 16 / 9, 0.1, 520);
    this.hemi = new THREE.HemisphereLight("#cfe8ff", "#5b6a3a", 1.5); sc.add(this.hemi);
    this.sun = new THREE.DirectionalLight("#fff1d0", 3.0); this.sun.position.set(40, 60, 25); sc.add(this.sun, this.sun.target);
    if (this.q.shadow) { const s = this.sun.shadow; this.sun.castShadow = true; s.mapSize.set(2048, 2048); const c = s.camera; c.left = c.bottom = -42; c.right = c.top = 42; c.near = 1; c.far = 180; s.bias = -0.0005; s.normalBias = 0.05; }
    await step(0.05, "Waking the characters"); this.kingGL = await loadGLB("/ardenfall/armoredking.glb").catch(() => null); this.knightGL = await loadGLB("/ardenfall/calibur.glb").catch(() => null); this.npcGL = {}; for (const n of ["overlord", "fantasywarrior", "soulkeeper"]) this.npcGL[n] = await loadGLB("/ardenfall/" + n + ".glb").catch(() => null);
    this.audio = new Audio(); this.walls = new Walls();
    await step(0.15, "Shaping the valley"); buildTerrain(sc);
    this.ow = await buildOverworld(sc, this.walls, this.rnd, progress);
    await step(0.65, "Building the temple"); this.crate = { scene: makeCrate() }; this.dun = buildDungeon(sc, this.walls, this.crate);
    await step(0.72, "Meeting the villagers");
    // the hero: the real traveller sculpt, with a sword and shield carried on it
    this.rig = makeActor(this.kingGL, { height: 1.85, yawOff: Math.PI, measure: "WALK_player_Root", clips: { idle: "FIGHTIDLE_Root", walk: "WALK_player_Root", run: "run_player_Root" } }); this.rig.userData.rig.handR = null; sc.add(this.rig); this.rig.traverse((o) => { if (o.isMesh) o.castShadow = true; });
    this.sword = this.makeSword(); this.shield = this.makeShield(); this.rig.add(this.shield); { const hb = this.rig.userData.rig.handR; if (hb) { hb.add(this.sword); this.swordInHand = true; } else this.rig.add(this.sword); }
    this.P = { x: 2, z: 10, y: heightAt(2, 10), yaw: Math.PI, vy: 0, hp: 6, speed: 0, atk: -1, combo: 0, comboT: 0, queued: false, hitDone: false, block: false, roll: -1, rx: 0, rz: 0, inv: 0, stun: 0, dead: false, shootT: 0, ground: true, parry: 0 };
    this.spawnNpcs(); this.spawnEnemies(); this.spawnChests();
    await step(0.85, "Lighting the torches");
    this.bearGL = await loadGLB("/ardenfall/bear.glb").catch(() => null); this.elkGL = await loadGLB("/ardenfall/elk.glb").catch(() => null); this.spawnBears(); this.spawnHerd(); this.boss = null; this.bossGLB = loadGLB("/ardenfall/lavabeast.glb").catch(() => null);
    await step(0.93, "Waking the Emberjaw"); await this.spawnBoss(); this.resize(); if (this.q.shadow) { try { this.post = makePost(this.renderer, this.scene, this.camera, { bloom: 0.35, threshold: 0.9, vig: 0.4, grain: 0.02, tint: [1.02, 1.0, 0.97], sat: 1.12, contrast: 1.06 }); this.post.setSize(this.W, this.H); } catch (e) { console.error(e); this.post = null; } } this.applySave(); this.keyHandlers(); this.place(); this.render(0); progress(1, "Ready"); this.ready = true; this.last = performance.now(); this.loop = this.loop.bind(this); this.raf = requestAnimationFrame(this.loop);
  }
  // ---- props -----------------------------------------------------------------------------------------------------------------
  makeSword() { const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: "#dfe6ee", metalness: 0.9, roughness: 0.25 }), gold = new THREE.MeshStandardMaterial({ color: "#c9a24a", metalness: 0.7, roughness: 0.4 }); const b = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.015, 0.95), m); b.position.z = 0.55; const gd = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.04, 0.05), gold); gd.position.z = 0.07; const gr = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.16, 6), new THREE.MeshStandardMaterial({ color: "#5a3a22" })); gr.rotation.x = Math.PI / 2; g.add(b, gd, gr); g.traverse((o) => (o.castShadow = true)); g.visible = false; return g; }
  makeShield() { const g = new THREE.Group(); const body = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.3, 0.07, 18), new THREE.MeshStandardMaterial({ color: "#2a5aa8", metalness: 0.3, roughness: 0.5 })); body.rotation.z = Math.PI / 2; const rim = new THREE.Mesh(new THREE.TorusGeometry(0.33, 0.025, 6, 20), new THREE.MeshStandardMaterial({ color: "#c9a24a", metalness: 0.8, roughness: 0.35 })); rim.rotation.y = Math.PI / 2; const boss = new THREE.Mesh(new THREE.SphereGeometry(0.08, 8, 6), new THREE.MeshStandardMaterial({ color: "#c9a24a", metalness: 0.8, roughness: 0.3 })); boss.position.x = 0.05; g.add(body, rim, boss); g.visible = false; return g; }
  spawnNpcs() {
    const sc = this.scene, add = (look, name, x, z, yaw, lines) => { const NP = { noble: ["overlord", 1.9, 0], duel: ["fantasywarrior", 1.8, 0], doctor: ["soulkeeper", 1.7, 0], trav: ["fantasywarrior", 1.7, 0] }[look] || ["overlord", 1.8, 0]; const gl = this.npcGL[NP[0]]; if (!gl) return; const rg = makeActor(gl, { height: NP[1], yawOff: NP[2], still: 0 }); rg.position.set(x, heightAt(x, z), z); rg.rotation.y = yaw; sc.add(rg); fixUV(rg); this.npcs.push({ name, look, x, z, y: heightAt(x, z), yaw, rig: rg, lines, t: Math.random() * 6 }); };
    add("noble", "Elder Maren", 0, -6, 0, "elder"); add("duel", "Tobin the Merchant", 9, 5, -2.2, "merchant"); add("doctor", "Healer Ysolde", -9, 8, 2.2, "healer"); add("trav", "Piper", -26, 30, 0.8, "piper");
  }
  spawnEnemies() {
    const camps = this.ow.camps; this.camps = camps;
    for (const c of camps) for (let i = 0; i < 3; i++) { const a = (i / 3) * 6.28 + 0.7; this.addKnight(c.x + Math.cos(a) * 5, c.z + Math.sin(a) * 5, { camp: c, home: [c.x, c.z] }); }
    for (const [x, z] of [[40, 40], [-50, -70], [30, -90]]) this.addKnight(x, z, { home: [x, z] });
    const d = this.dun, r0 = d.rooms[1], r2 = d.rooms[2];
    for (const [dx, dz] of [[-6, 4], [6, -4], [0, -9]]) this.addKnight(DUN.x + dx, r0.cz + dz, { dun: 1, home: [DUN.x + dx, r0.cz + dz] });
    for (const [dx, dz] of [[-6, -4], [6, 4]]) this.addKnight(DUN.x + dx, r2.cz + dz, { dun: 2, home: [DUN.x + dx, r2.cz + dz] });
  }
  addKnight(x, z, o = {}) { if (!o.dun) [x, z] = dry(x, z); if (!this.knightGL) return; const rg = makeActor(this.knightGL, { height: 2.0, yawOff: 0, measure: "Idle", clips: { idle: "Idle", walk: "Walk", attack: "Attack1", stun: "Stun", death: "Death" } }); const y = o.dun ? 0 : heightAt(x, z); rg.position.set(x, y, z); fixUV(rg); this.scene.add(rg); rg.traverse((m) => { if (m.isMesh) m.castShadow = true; }); this.enemies.push({ kind: "knight", x, y, z, yaw: Math.random() * 6, hp: 4, max: 4, rig: rg, st: "idle", t: 0, windup: 0, cd: 1 + Math.random(), r: 0.5, atk: -1, hitDone: false, stun: 0, hurt: 0, dead: false, home: [x, z], camp: o.camp, dun: o.dun || 0, speed: 0 }); }
  // ---- wildlife: brown bears that guard the forest, and a herd of elk -------------------------------------------------------
  spawnBears() {
    if (!this.bearGL) return;
    for (const [x0, z0] of [[-48, -62], [92, 18], [-24, 104], [22, -66], [-104, -2]]) {
      const [x, z] = dry(x0, z0); const c = creature(this.bearGL, 1.9, "Stand_Idle_01"); c.play("Stand_Idle_01"); const y = heightAt(x, z); c.root.position.set(x, y, z); this.scene.add(c.root);
      this.enemies.push({ kind: "bear", x, y, z, yaw: Math.random() * 6, hp: 6, max: 6, rig: c.root, cr: c, st: "idle", t: 0, windup: 0, cd: 1 + Math.random(), r: 1.0, stun: 0, hurt: 0, dead: false, hitDone: false, home: [x, z], dun: 0, speed: 0, kx: 0, kz: 0 });
    }
  }
  spawnHerd() {
    this.herd = []; if (!this.elkGL) return;
    for (const [x0, z0] of [[60, -90], [70, -80], [52, -78], [-90, 48], [-100, 40], [30, 60], [40, 70]]) {
      const [x, z] = dry(x0, z0); const c = creature(this.elkGL, 2.1, "Stand_Breathing_01"); c.play("Stand_Eating_01"); const y = heightAt(x, z); c.root.position.set(x, y, z); this.scene.add(c.root);
      this.herd.push({ x, y, z, yaw: Math.random() * 6, cr: c, st: "graze", t: Math.random() * 8, home: [x, z], tx: x, tz: z });
    }
  }
  updateHerd(dt) {
    const P = this.P; for (const h of this.herd || []) {
      h.cr.root.visible = this.where === "world"; if (this.where !== "world") continue; const dx = P.x - h.x, dz = P.z - h.z, d = Math.hypot(dx, dz);
      if (d > 85) { h.cr.root.visible = false; continue; } h.t -= dt; h.cr.mixer.update(dt);
      if (d < 11 && h.st !== "flee") { h.st = "flee"; h.t = 3.2; const a = Math.atan2(-dx, -dz) + (Math.random() - 0.5) * 0.8; h.tx = h.x + Math.sin(a) * 26; h.tz = h.z + Math.cos(a) * 26; }
      if (h.st === "flee") { const tx = h.tx - h.x, tz = h.tz - h.z, td = Math.hypot(tx, tz) || 1; h.yaw += wrap(Math.atan2(tx, tz) - h.yaw) * Math.min(1, dt * 6); h.x += Math.sin(h.yaw) * 7.5 * dt; h.z += Math.cos(h.yaw) * 7.5 * dt; h.cr.play("Run", { speed: 1 }); if (h.t <= 0 || td < 2) { h.st = "graze"; h.t = 4 + Math.random() * 6; } }
      else if (h.st === "graze") { h.cr.play(Math.sin(h.home[0] + this.time * 0.13) > 0 ? "Stand_Eating_01" : "Stand_Breathing_01"); if (h.t <= 0) { h.st = "wander"; h.t = 3 + Math.random() * 3; const a = Math.random() * 6.3; h.tx = h.home[0] + Math.cos(a) * 9; h.tz = h.home[1] + Math.sin(a) * 9; } }
      else { const tx = h.tx - h.x, tz = h.tz - h.z, td = Math.hypot(tx, tz) || 1; h.yaw += wrap(Math.atan2(tx, tz) - h.yaw) * Math.min(1, dt * 3); h.x += Math.sin(h.yaw) * 1.3 * dt; h.z += Math.cos(h.yaw) * 1.3 * dt; h.cr.play("WalkSlow"); if (h.t <= 0 || td < 1.5) { h.st = "graze"; h.t = 5 + Math.random() * 7; } }
      const [nx, nz] = this.walls.push(h.x, h.z, 0.8); h.x = nx; h.z = nz; if (Math.hypot(h.x - LAKE.x, h.z - LAKE.z) < LAKE.r + 2) { h.x -= Math.sin(h.yaw) * 2; h.z -= Math.cos(h.yaw) * 2; h.st = "graze"; }
      h.y = lerp(h.y, heightAt(h.x, h.z), Math.min(1, dt * 8)); h.cr.root.position.set(h.x, h.y, h.z); h.cr.root.rotation.y = h.yaw;
    }
  }
  spawnChests() {
    const o = this.ow, d = this.dun, add = (id, x, z, item, y) => { const g = new THREE.Group(); const body = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.7, 0.75), new THREE.MeshStandardMaterial({ color: "#7a4a22", roughness: 0.8 })), lid = new THREE.Mesh(new THREE.BoxGeometry(1.12, 0.22, 0.77), new THREE.MeshStandardMaterial({ color: "#8d5a2a" })), band = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.74, 0.8), new THREE.MeshStandardMaterial({ color: "#c9a24a", metalness: 0.7, roughness: 0.4 })); body.position.y = 0.35; lid.position.y = 0.8; g.add(body, lid, band); g.position.set(x, y, z); g.traverse((m) => (m.castShadow = true)); this.scene.add(g); this.walls.add(x - 0.6, z - 0.45, x + 0.6, z + 0.45, "chest"); this.chests.push({ id, x, z, y, item, open: false, lid, g, dun: id === "key" || id === "bow" }); };
    add("sword", o.cabin.x + 5.5, o.cabin.z + 1, "sword", heightAt(o.cabin.x + 5.5, o.cabin.z + 1));
    this.camps.forEach((c, i) => add("shard" + i, c.x, c.z, "shard" + i, heightAt(c.x, c.z)));
    for (const [id, x0, z0, it] of [["heart0", LAKE.x + 34, LAKE.z - 6, "heart"], ["heart1", 108, 20, "heart"], ["gems0", -52, -92, "gems"], ["gems1", 12, 120, "gems"]]) { const [x, z] = dry(x0, z0); add(id, x, z, it, heightAt(x, z)); }
    add("key", d.keyChest.x, d.keyChest.z, "key", 0); add("bow", d.bowChest.x, d.bowChest.z, "bow", 0);
  }
  // ---- save --------------------------------------------------------------------------------------------------------------
  reset() {
    // back to a clean world, so another save slot (or a new game) can be applied on top
    for (const e of this.enemies) { if (e.kind === "boss") { this.scene.remove(e.rig); } else { e.dead = false; if (e.cr) { e.cr.play("Stand_Idle_01", { restart: true }); } e.gone = false; e.hp = e.max; e.st = "idle"; e.stun = 0; e.x = e.home[0]; e.z = e.home[1]; e.rig.visible = true; e.rig.rotation.x = 0; } }
    this.enemies = this.enemies.filter((e) => e.kind === "knight" || e.kind === "bear"); this.boss = null; this.bossLoading = false;
    for (const c of this.chests) { c.open = false; c.lid.rotation.x = 0; c.lid.position.set(0, 0.8, 0); }
    for (const d of this.dun.doors) { d.open = false; d.box.on = true; d.mesh.position.y = 2.5; } this.ow.templeDoor.on = true; this.gateOpen = false; this.dun.target.hit = false; this.dun.target.mesh.material.emissive.set("#5a3a05");
    for (const c of this.dun.crates) { this.scene.remove(c.mesh); c.box.on = false; } this.dun.crates = []; for (const a of this.arrows) this.scene.remove(a.mesh); this.arrows = []; this.pickups = []; this.fx = []; this.lock = null; this.dialogue = null; this.songUI = 0;
    const P = this.P; P.dead = false; P.atk = -1; P.roll = -1; P.inv = 0; P.stun = 0; P.block = false;
    this.spawnBoss();
  }
  applySave() {
    const s = this.save, P = this.P; P.hp = clamp(s.hp, 1, s.maxHp); P.x = s.pos[0]; P.z = s.pos[1]; this.where = s.where || "world"; P.y = this.where === "world" ? heightAt(P.x, P.z) : 0; P.yaw = s.pos[2]; this.camYaw = P.yaw; this.timeOfDay = s.tod ?? 0.3;
    for (const c of this.chests) if (s.chests.includes(c.id)) { c.open = true; c.lid.rotation.x = -1.1; c.lid.position.set(0, 0.95, -0.3); }
    for (let i = 0; i < this.camps.length; i++) if (s.shards[i]) for (const e of this.enemies) if (e.camp === this.camps[i]) this.killSilent(e);
    if (s.gate) this.openGate(true); this.dun.doors.forEach((d, i) => { if (s.doors[i]) this.openDoor(d, true); });
    if (s.bossDead) for (const e of this.enemies) if (e.dun === 3) this.killSilent(e);
    if (s.dunCleared) for (const e of this.enemies) if (e.dun) this.killSilent(e);
    this.syncActors();
  }
  doSave(msg = true) { const s = this.save, P = this.P; s.hp = P.hp; s.pos = [P.x, P.z, P.yaw]; s.where = this.where; s.tod = this.timeOfDay; s.t = (s.t || 0); this.onSave(s, this.slot); if (msg) this.toast("Game saved"); }
  killSilent(e) { e.dead = true; e.rig.visible = false; e.gone = true; }
  syncActors() { }
  // ---- input -------------------------------------------------------------------------------------------------------------
  keyHandlers() {
    const dom = this.renderer.domElement;
    const kd = (e) => {
      if (!this.ready) return; const k = e.code; if (["Space", "Tab", "ArrowUp", "ArrowDown"].includes(k)) e.preventDefault(); this.keys[k] = true; this.audio.start();
      if (this.mode !== "play") return;
      if (this.dialogue) { if (k === "KeyE" || k === "Space" || k === "Enter") this.advanceDialogue(); return; }
      if (this.songUI > 0) { const n = { Digit1: 1, Digit2: 2, Digit3: 3, Digit4: 4 }[k]; if (n) this.playNote(n); if (k === "KeyC" || k === "Escape") this.songUI = 0; return; }
      if (k === "KeyE") this.interact(); else if (k === "Space") this.doRoll(); else if (k === "KeyJ") this.doAttack(); else if (k === "KeyQ" || k === "Tab" || k === "KeyZ") this.toggleLock(); else if (k === "KeyF") this.fireArrow(); else if (k === "KeyC") { if (this.save.items.chime) { this.songUI = 6; this.songBuf = []; } else this.toast("You need the Chime first"); } else if (k === "KeyH") this.usePotion(); else if (k === "KeyP") this.doSave();
    };
    const ku = (e) => { this.keys[e.code] = false; };
    const md = (e) => { if (!this.ready || this.mode !== "play" || this.paused) return; this.audio.start(); if (document.pointerLockElement !== dom) { try { dom.requestPointerLock && dom.requestPointerLock(); } catch {} if (!this.dialogue && !this.songUI) return; } if (this.dialogue) { this.advanceDialogue(); return; } if (this.songUI) return; if (e.button === 0) this.doAttack(); if (e.button === 1) { e.preventDefault(); this.toggleLock(); } if (e.button === 2) this.keys.Block = true; };
    const mu = (e) => { if (e.button === 2) this.keys.Block = false; };
    const mm = (e) => { if (this.mode !== "play" || this.paused || document.pointerLockElement !== dom) return; this.camYaw -= e.movementX * 0.0032 * this.sens; this.camPitch = clamp(this.camPitch + e.movementY * 0.0026 * this.sens, -0.5, 1.1); };
    const cm = (e) => e.preventDefault(); const bl = () => { this.keys = {}; };
    window.addEventListener("keydown", kd); window.addEventListener("keyup", ku); dom.addEventListener("mousedown", md); window.addEventListener("mouseup", mu); window.addEventListener("mousemove", mm); dom.addEventListener("contextmenu", cm); window.addEventListener("blur", bl);
    this.cleanup = () => { window.removeEventListener("keydown", kd); window.removeEventListener("keyup", ku); dom.removeEventListener("mousedown", md); window.removeEventListener("mouseup", mu); window.removeEventListener("mousemove", mm); dom.removeEventListener("contextmenu", cm); window.removeEventListener("blur", bl); };
    this.ro = new ResizeObserver(() => this.resize()); this.ro.observe(this.mount);
  }
  resize() { const w = this.mount.clientWidth || 960, h = this.mount.clientHeight || 540; this.renderer.setSize(w, h, false); this.post && this.post.setSize(w, h); this.camera.aspect = w / h; this.camera.updateProjectionMatrix(); const pr = Math.min(window.devicePixelRatio || 1, 1.5); this.hud.width = w * pr; this.hud.height = h * pr; this.hpr = pr; this.W = w; this.H = h; }
  dispose() { cancelAnimationFrame(this.raf); this.cleanup && this.cleanup(); this.ro && this.ro.disconnect(); this.audio && this.audio.stop(); try { document.exitPointerLock && document.exitPointerLock(); } catch {} this.scene.traverse((o) => { if (o.geometry) o.geometry.dispose(); }); this.renderer.dispose(); this.renderer.domElement.remove(); this.hud.remove(); }
  begin() { this.mode = "play"; this.audio.start(); this.audio.music(this.where === "dungeon" ? "dungeon" : "world"); this.renderer.domElement.focus(); }
  toast(t) { this.toasts.push({ t, life: 3.2 }); if (this.toasts.length > 4) this.toasts.shift(); }
  // ---- actions -----------------------------------------------------------------------------------------------------------
  doAttack() { const P = this.P; if (P.dead || P.roll >= 0 || P.stun > 0 || !this.save.items.sword) { if (!this.save.items.sword && !P.dead) this.toast("You have no sword yet. Look for the cabin chest."); return; } if (P.atk >= 0) { if (P.atk > 0.45) P.queued = true; return; } this.startAtk(); }
  startAtk() { const P = this.P; P.atk = 0; P.hitDone = false; P.queued = false; P.comboN = P.comboT > 0 ? (P.comboN + 1) % 3 : 0; this.audio.sfx("swing"); }
  doRoll() { const P = this.P; if (P.dead || P.roll >= 0 || P.stun > 0 || P.atk > 0.3) return; const [mx, mz] = this.moveVec(); const m = Math.hypot(mx, mz); if (m > 0.1) { P.rx = mx / m; P.rz = mz / m; } else { const f = fwd(P.yaw); P.rx = -f[0]; P.rz = -f[1]; } P.roll = 0; P.inv = 0.5; P.atk = -1; this.audio.sfx("roll"); }
  toggleLock() { if (this.lock) { this.lock = null; return; } this.lock = this.nearestEnemy(22, true); if (!this.lock) this.toast("Nothing to lock on to"); }
  nearestEnemy(range, front) { let best = null, bd = range; for (const e of this.enemies) { if (e.dead || (e.dun ? this.where !== "dungeon" : this.where !== "world") && e.dun !== 3) continue; if (this.where === "dungeon" && !e.dun) continue; const d = Math.hypot(e.x - this.P.x, e.z - this.P.z); if (d < bd) { const a = Math.abs(wrap(Math.atan2(e.x - this.P.x, e.z - this.P.z) - this.camYaw)); if (front && a > 1.4) continue; bd = d; best = e; } } return best; }
  fireArrow() { const s = this.save, P = this.P; if (!s.items.bow) return this.toast("You have no bow"); if (s.arrows <= 0) return this.toast("Out of arrows"); if (P.shootT > 0 || P.dead) return; s.arrows--; P.shootT = 0.45; let dx, dz, dy = 0; if (this.lock && !this.lock.dead) { dx = this.lock.x - P.x; dz = this.lock.z - P.z; dy = (this.lock.y + 1.1 - (P.y + 1.3)) / Math.max(1, Math.hypot(dx, dz)); } else {
      const f = fwd(this.camYaw); dx = f[0]; dz = f[1]; const cd = new THREE.Vector3(); this.camera.getWorldDirection(cd); const horiz = Math.hypot(cd.x, cd.z) || 1; dy = cd.y / horiz;
      const t = this.where === "dungeon" ? this.dun.target : null; if (t && !t.hit) { const tx = t.x - P.x, tz = t.z - P.z, td = Math.hypot(tx, tz); if (td < 22 && Math.abs(wrap(Math.atan2(tx, tz) - this.camYaw)) < 0.45) { dx = tx; dz = tz; dy = (t.y - (P.y + 1.3)) / td; } }
    } const m = Math.hypot(dx, dz) || 1; const mesh = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.9, 5), new THREE.MeshStandardMaterial({ color: "#d9c9a0" })); mesh.geometry.rotateX(Math.PI / 2); this.scene.add(mesh); const a = { x: P.x, y: P.y + 1.3, z: P.z, vx: (dx / m) * 38, vz: (dz / m) * 38, vy: dy * 38, mesh, life: 1.6 }; P.yaw = Math.atan2(dx, dz); this.arrows.push(a); this.audio.sfx("bow"); }
  usePotion() { const s = this.save, P = this.P; if (s.potions <= 0) return this.toast("No potions"); if (P.hp >= s.maxHp) return; s.potions--; P.hp = s.maxHp; this.audio.sfx("heal"); this.toast("Potion used"); }
  playNote(n) { this.songBuf.push(n); this.songUI = 6; this.audio.note(n); if (this.songBuf.length > 3) this.songBuf.shift(); const b = this.songBuf.join(""); for (const [k, song] of Object.entries(SONGS)) if (b === song.seq.join("")) { if (!this.save.songs.includes(k)) continue; this.songBuf = []; this.songUI = 1.2; this.castSong(k); } }
  castSong(k) {
    if (k === "dawn") { this.timeOfDay = 0.28; this.toast("Dawn Song: the sun rises"); } else if (k === "dusk") { this.timeOfDay = 0.78; this.toast("Dusk Song: night falls"); } else if (k === "gate") {
      const t = this.ow.temple; if (this.where === "world" && Math.hypot(this.P.x - t.x, this.P.z - t.z) < 24) { if (!this.save.gate) { this.save.gate = true; this.openGate(false); this.doSave(false); } } else this.toast("The Gate Song echoes, but nothing answers here");
    }
  }
  openGate(instant) { const b = this.ow.templeDoor; b.on = false; this.gateOpen = true; if (!instant) { this.toast("The temple gate opens"); this.audio.sfx("door"); this.shake = 0.5; } }
  openDoor(d, instant) { d.open = true; d.box.on = false; d.mesh.position.y = 7.2; if (!instant) { this.audio.sfx("door"); this.shake = 0.4; this.toast("A door opens"); } }
  // ---- interaction -------------------------------------------------------------------------------------------------------
  prompt() {
    const P = this.P; if (this.where === "world") {
      for (const n of this.npcs) if (Math.hypot(n.x - P.x, n.z - P.z) < 3.2) return { t: "Talk to " + n.name, act: () => this.talk(n) };
      const t = this.ow.temple; if (this.save.gate && Math.hypot(P.x - t.x, P.z - (t.z - 4)) < 5) return { t: "Enter the Hollow Root Temple", act: () => this.enterDungeon() };
    } else { const d = this.dun; if (Math.hypot(P.x - d.exit.x, P.z - d.exit.z) < 3.5) return { t: "Leave the temple", act: () => this.leaveDungeon() }; for (const dr of d.doors) if (!dr.open && dr.kind === "key" && Math.abs(P.z - dr.z) < 3.5 && Math.abs(P.x - DUN.x) < 4) return { t: this.save.items.key ? "Unlock the door" : "Locked. It needs a small key", act: () => { if (this.save.items.key) { this.save.items.key = 0; this.openDoor(dr, false); this.save.doors[1] = 1; } else this.toast("It needs a small key"); } }; }
    for (const c of this.chests) if (!c.open && Math.hypot(c.x - P.x, c.z - P.z) < 2.4 && !!c.dun === (this.where === "dungeon")) return { t: "Open the chest", act: () => this.openChest(c) };
    return null;
  }
  interact() { const p = this.prompt(); if (p) p.act(); }
  openChest(c) {
    c.open = true; c.lid.rotation.x = -1.1; c.lid.position.set(0, 0.95, -0.3); this.save.chests.push(c.id); const s = this.save; this.audio.sfx("chest");
    const it = c.item; if (it === "sword") { s.items.sword = 1; s.items.shield = 1; this.toast("You found the Hearthblade and the Oak Shield"); if (s.q === QUEST.CABIN) s.q = QUEST.RETURN1; } else if (it.startsWith("shard")) { const i = +it.slice(5); s.shards[i] = 1; this.toast(`Chime Shard ${s.shards.filter(Boolean).length} of 3`); if (s.shards.filter(Boolean).length === 3 && s.q === QUEST.SHARDS) s.q = QUEST.RETURN2; } else if (it === "heart") { s.maxHp += 2; this.P.hp = s.maxHp; this.toast("Heart Charm: one more heart"); } else if (it === "gems") { s.gems += 40; this.toast("40 gems"); } else if (it === "key") { s.items.key = 1; this.toast("You found a small key"); } else if (it === "bow") { s.items.bow = 1; s.arrows = Math.max(s.arrows, 20); this.toast("Hunter's Bow. Press F to shoot. Try the golden target."); }
    this.doSave(false);
  }
  talk(n) {
    const s = this.save, q = s.q; let lines = [];
    if (n.lines === "elder") {
      if (q === QUEST.START) { lines = ["Ah, you are awake. Elmwick needs you, traveller.", "The Chime of Ardenfall has broken. Without it, the Hollow Root Temple stays sealed and the Emberjaw sleeps badly.", "My old Hearthblade lies in the chest by the cabin to the west. Take it, and the Oak Shield with it."]; s.q = QUEST.CABIN; }
      else if (q === QUEST.CABIN) lines = ["The cabin is west of the green. The chest is by the door."];
      else if (q === QUEST.RETURN1) { lines = ["Good. The blade still knows a good hand.", "Three knight camps hold the shards of the Chime: Briar Hollow to the east, Ashen Ford to the west and Greywatch to the south.", "Press Q to lock on to an enemy, hold right mouse to guard and Space to roll. Bring me all three shards."]; s.q = QUEST.SHARDS; }
      else if (q === QUEST.SHARDS) lines = [`Shards found: ${s.shards.filter(Boolean).length} of 3. Briar Hollow, Ashen Ford and Greywatch.`];
      else if (q === QUEST.RETURN2) { lines = ["All three! Give them here...", "There. The Chime sings again. Take it. Press C, then the number keys 1 to 4, to play a song.", "The Gate Song is two, four, one. Play it near the temple door in the north. The Dawn Song is one, two, three. The Dusk Song is three, two, one.", "Be careful. The Emberjaw wakes when the gate opens."]; s.items.chime = 1; s.songs = ["dawn", "dusk", "gate"]; s.q = QUEST.GATE; }
      else if (q === QUEST.GATE) lines = ["The Gate Song: two, four, one. Press C near the temple door in the north."];
      else if (q === QUEST.DUNGEON) lines = ["Three rooms, a key and a golden target. Then the Emberjaw. You can do this."];
      else lines = ["The valley sleeps easily again. Thank you, traveller. The Chime will keep playing.", "More of Ardenfall is waiting. This is the first chapter."];
    } else if (n.lines === "merchant") { lines = ["Welcome! Tobin's potions and arrows, fair prices.", s.gems >= 20 ? "I'll sell you a potion for 20 gems. Press E again to buy one." : "A potion is 20 gems. Come back when your purse is heavier."]; if (this.shopAsk === n && s.gems >= 20) { s.gems -= 20; s.potions++; this.toast("Bought a potion"); lines = ["Thank you!"]; this.shopAsk = null; } else this.shopAsk = n; if (s.gems >= 10 && s.items.bow && this.shopAsk === n && lines.length === 2) { /* arrows offered below */ } }
    else if (n.lines === "healer") { if (!s.healed) { s.healed = 1; this.P.hp = s.maxHp; lines = ["You look tired. Let me mend that for you.", "Come to me whenever you are hurt, the first time is free. After that, bring a potion."]; this.audio.sfx("heal"); } else { this.P.hp = Math.max(this.P.hp, Math.min(s.maxHp, this.P.hp + 2)); lines = ["Take a breath. There. A little better."]; } }
    else if (n.lines === "piper") lines = ["I come here for the quiet, and for the lake.", "They say the knights stole the Chime shards. Press Q to lock on, then use your roll to get behind them.", q >= QUEST.RETURN2 ? "I hear the Chime from here. It sounds like home." : "Listen for the Chime when it is whole."];
    this.dialogue = { name: n.name, lines, i: 0, n }; this.audio.sfx("talk");
  }
  advanceDialogue() { const d = this.dialogue; if (!d) return; d.i++; if (d.i >= d.lines.length) { this.dialogue = null; this.doSave(false); } else this.audio.sfx("talk"); }
  enterDungeon() { this.where = "dungeon"; const d = this.dun; this.P.x = d.exit.x; this.P.z = d.exit.z - 2; this.P.y = 0; this.P.yaw = Math.PI; this.camYaw = Math.PI; this.lock = null; this.audio.music("dungeon"); this.save.q = Math.max(this.save.q, QUEST.DUNGEON); this.toast("Hollow Root Temple"); this.doSave(false); }
  leaveDungeon() { this.where = "world"; const t = this.ow.temple; this.P.x = t.x; this.P.z = t.z - 6; this.P.y = heightAt(t.x, t.z - 6); this.P.yaw = 0; this.camYaw = 0; this.lock = null; this.audio.music("world"); this.doSave(false); }
  // ---- update ------------------------------------------------------------------------------------------------------------
  moveVec() { const k = this.keys; const ax = (k.KeyD ? 1 : 0) - (k.KeyA ? 1 : 0), az = (k.KeyW ? 1 : 0) - (k.KeyS ? 1 : 0); if (!ax && !az) return [0, 0]; const f = fwd(this.camYaw), r = [-f[1], f[0]]; let x = f[0] * az + r[0] * ax, z = f[1] * az + r[1] * ax; const m = Math.hypot(x, z); return [x / m, z / m]; }
  groundAt(x, z) { return this.where === "world" ? Math.max(heightAt(x, z), WATER_Y - 1.2) : 0; }
  hurtPlayer(dmg, fx, fz, src) {
    const P = this.P, s = this.save; if (P.dead || P.inv > 0) return; const f = fwd(P.yaw); const fromFront = (fx - P.x) * f[0] + (fz - P.z) * f[1] > 0;
    if (this.keys.Block && P.roll < 0 && fromFront && s.items.shield && P.atk < 0) { if (P.parry > 0 && src && src.kind === "knight") { src.stun = 1.4; src.windup = 0; src.atk = -1; this.audio.sfx("parry"); this.toast("Parried!"); this.flash = 0.15; this.hitStop = 0.08; return; } this.audio.sfx("block"); const d = Math.hypot(P.x - fx, P.z - fz) || 1; P.x += ((P.x - fx) / d) * 0.6; P.z += ((P.z - fz) / d) * 0.6; this.shake = 0.15; return; }
    P.hp -= dmg; P.inv = 0.9; P.stun = 0.3; P.atk = -1; this.shake = 0.35; this.flash = 0.35; this.audio.sfx("hurt"); const d = Math.hypot(P.x - fx, P.z - fz) || 1; P.kx = (P.x - fx) / d * 6; P.kz = (P.z - fz) / d * 6;
    if (P.hp <= 0) { P.hp = 0; P.dead = true; P.deadT = 0; this.audio.sfx("die"); this.lock = null; }
  }
  hurtEnemy(e, dmg, kx, kz) {
    if (e.dead) return; e.hp -= dmg; e.hurt = 0.25; e.stun = Math.max(e.stun, e.kind === "boss" ? 0 : 0.5); e.windup = 0; e.atk = -1; this.audio.sfx("hit"); this.hitStop = 0.05; this.shake = Math.max(this.shake, 0.18); const d = Math.hypot(kx, kz) || 1; if (e.kind !== "boss") { e.kx = kx / d * 5; e.kz = kz / d * 5; }
    for (let i = 0; i < 6; i++) this.fx.push({ x: e.x, y: e.y + 1.2, z: e.z, vx: (Math.random() - 0.5) * 4, vy: Math.random() * 3 + 1, vz: (Math.random() - 0.5) * 4, life: 0.5, c: e.kind === "boss" ? "#ff7a2a" : "#ffe9a0" });
    if (e.hp <= 0) this.killEnemy(e);
  }
  killEnemy(e) {
    e.dead = true; e.deadT = 0; if (this.lock === e) this.lock = null; this.audio.sfx("die2"); const drop = (x, z, v) => this.pickups.push({ x, z, y: e.y, v, t: 0 }); if (e.kind === "boss") { this.bossDefeated(); return; }
    const r = Math.random(); if (r < 0.5) drop(e.x, e.z, 1); else if (r < 0.62) drop(e.x, e.z, 5); else if (r < 0.74) drop(e.x, e.z, -1); // -1 is a heart
    if (e.dun && !this.enemies.some((q) => !q.dead && q.dun === e.dun && q.kind === "knight")) { this.toast("The room falls quiet"); }
  }
  bossDefeated() { const s = this.save; s.bossDead = 1; s.q = QUEST.DONE; s.maxHp += 2; this.P.hp = s.maxHp; s.dunCleared = 1; this.toast("The Emberjaw is defeated! A new Heart Charm"); this.flash = 0.8; this.shake = 0.9; this.doSave(false); this.onEvent("victory"); }
  update(dt) {
    const P = this.P, s = this.save, k = this.keys; this.time += dt; s.t = (s.t || 0) + dt; this.timeOfDay = (this.timeOfDay + dt / 900) % 1;
    if (this.hitStop > 0) { this.hitStop -= dt; dt *= 0.1; }
    for (const t of this.toasts) t.life -= dt; this.toasts = this.toasts.filter((t) => t.life > 0); this.shake = Math.max(0, this.shake - dt * 1.5); this.flash = Math.max(0, this.flash - dt);
    if (this.songUI > 0 && this.songUI < 5) this.songUI -= dt; if (P.dead) { P.deadT += dt; if (P.deadT > 2.4) this.respawn(); }
    if (!P.dead && !this.dialogue && this.songUI < 5) this.updatePlayer(dt); this.updateEnemies(dt); this.updateHerd(dt); this.updateNpcs(dt); this.updateArrows(dt); this.updatePickups(dt); this.updateWorldBits(dt);
    if (this.where === "world" && Math.floor(this.time * 2) % 40 === 0 && Math.abs((this.time * 2) % 1) < dt * 2 && !this.autosaved) { this.autosaved = true; this.doSave(false); } if (Math.floor(this.time) % 25 === 1) this.autosaved = false;
  }
  respawn() { const P = this.P, s = this.save; P.dead = false; P.hp = s.maxHp; P.inv = 2; if (this.where === "dungeon") { const d = this.dun; P.x = d.exit.x; P.z = d.exit.z - 2; if (this.boss && !this.boss.dead) { this.boss.hp = this.boss.max; this.boss.st = "sleep"; } } else { P.x = 2; P.z = 10; P.y = heightAt(2, 10); } this.audio.music(this.where === "dungeon" ? "dungeon" : "world"); this.toast("You wake with your strength restored"); }
  updatePlayer(dt) {
    const P = this.P, s = this.save, k = this.keys; P.inv = Math.max(0, P.inv - dt); P.stun = Math.max(0, P.stun - dt); P.shootT = Math.max(0, P.shootT - dt); P.comboT = Math.max(0, P.comboT - dt); P.parry = Math.max(0, P.parry - dt);
    const wasBlock = P.block; P.block = !!k.Block && s.items.shield && P.roll < 0 && P.atk < 0; if (P.block && !wasBlock) P.parry = 0.22; if (k.KeyK && !P.block && s.items.shield) { P.block = true; k.Block = true; } if (!k.Block) P.block = false;
    // lock-on
    if (this.lock && (this.lock.dead || Math.hypot(this.lock.x - P.x, this.lock.z - P.z) > 28 || (this.lock.dun ? this.where !== "dungeon" : this.where !== "world" && this.lock.kind !== "boss"))) this.lock = null;
    let [mx, mz] = this.moveVec(); let spd = 0; const runS = 5.6;
    if (P.stun > 0) { mx = mz = 0; P.x += (P.kx || 0) * dt; P.z += (P.kz || 0) * dt; P.kx *= 0.9; P.kz *= 0.9; }
    if (P.roll >= 0 || P.atk >= 0 || P.stun > 0) { P.vx = (P.vx || 0) * 0.85; P.vz = (P.vz || 0) * 0.85; }
    if (P.roll >= 0) { P.roll += dt / 0.55; P.x += P.rx * 9.5 * dt; P.z += P.rz * 9.5 * dt; spd = 1.3; if (P.roll >= 1) { P.roll = -1; } P.yaw = Math.atan2(P.rx, P.rz); }
    else if (P.atk >= 0) { P.atk += dt / 0.42; const f = fwd(P.yaw); if (P.atk < 0.4) { P.x += f[0] * 1.2 * dt; P.z += f[1] * 1.2 * dt; } if (P.atk > 0.28 && !P.hitDone) { P.hitDone = true; this.swordHit(); } if (P.atk >= 1) { P.atk = -1; P.comboT = 0.5; if (P.queued) this.startAtk(); } }
    else {
      // natural walking: the body speeds up and slows down, turns at a human rate, and the feet follow the real speed
      const top = P.block ? 2.3 : 4.7; const tvx = mx * top, tvz = mz * top; const acc = (mx || mz) ? 13 : 20; P.vx = P.vx || 0; P.vz = P.vz || 0;
      const dvx = tvx - P.vx, dvz = tvz - P.vz, dl = Math.hypot(dvx, dvz), step = acc * dt; if (dl > step) { P.vx += dvx / dl * step; P.vz += dvz / dl * step; } else { P.vx = tvx; P.vz = tvz; }
      const sp2 = Math.hypot(P.vx, P.vz);
      if (sp2 > 0.05) { let k2 = 1; if (!this.lock && !P.block) { const ty = Math.atan2(P.vx, P.vz), df = wrap(ty - P.yaw); k2 = Math.max(0.35, 1 - Math.abs(df) / 3.2); const mt = 8 * dt; P.yaw += Math.max(-mt, Math.min(mt, df)); } P.x += P.vx * k2 * dt; P.z += P.vz * k2 * dt; spd = (sp2 * k2) / 4.7; }
      if (this.lock) { const ty = Math.atan2(this.lock.x - P.x, this.lock.z - P.z); P.yaw += wrap(ty - P.yaw) * Math.min(1, dt * 9); } if (!this.lock && P.block) { P.yaw += wrap(this.camYaw - P.yaw) * Math.min(1, dt * 8); }
    }
    const [nx, nz] = this.walls.push(P.x, P.z, 0.45); P.x = nx; P.z = nz;
    if (this.where === "world") { const lim = R * 1.05; const d = Math.hypot(P.x, P.z); if (d > lim) { P.x *= lim / d; P.z *= lim / d; } if (P.x - this.ow.templeDoor.x0 > -99 && !this.gateOpen && Math.abs(P.x) < 4 && P.z < this.ow.templeDoor.z1 + 0.4 && P.z > this.ow.templeDoor.z0 - 0.4) P.z = this.ow.templeDoor.z1 + 0.5; }
    else { const r = this.dun.rooms; const xl = DUN.x - 12.5, xr = DUN.x + 12.5; P.x = clamp(P.x, xl, xr); P.z = clamp(P.z, r[3].z0 + 0.8, r[0].z1 - 0.8); }
    P.y = lerp(P.y, this.groundAt(P.x, P.z), Math.min(1, dt * 18)); if (this.where === "world" && P.y < WATER_Y - 0.1) { /* wading */ }
    P.speed = spd; this.crateStep(dt); if (this.where === "world") { this.waterFx(dt); }
    if (P.hp > 0 && this.where === "world" && P.y < WATER_Y - 0.9 && !P.stun) { P.hp -= 0; }
  }
  swordHit() {
    const P = this.P, f = fwd(P.yaw), dmg = P.comboN === 2 ? 2 : 1; const reach = P.comboN === 2 ? 3.1 : 2.6; let hit = false;
    for (const e of this.enemies) { if (e.dead) continue; if (this.where === "dungeon" ? !e.dun : e.dun) continue; const dx = e.x - P.x, dz = e.z - P.z, d = Math.hypot(dx, dz); if (d > reach + (e.kind === "boss" ? 2.5 : 0)) continue; const a = Math.abs(wrap(Math.atan2(dx, dz) - P.yaw)); if (a > 1.05 && !(e.kind === "boss" && d < 5)) continue; this.hurtEnemy(e, dmg, dx, dz); hit = true; }
    if (this.where === "dungeon" && this.dun.target && !this.dun.target.hit) { /* swords do not trigger the golden target; arrows do */ }
    this.audio.sfx(hit ? "slash" : "swing2");
  }
  crateStep(dt) {
    if (this.where !== "dungeon") return; const P = this.P;
    for (const c of this.dun.crates) { const h = 0.9; const ox = P.x - c.x, oz = P.z - c.z; const px = h + 0.45 - Math.abs(ox), pz = h + 0.45 - Math.abs(oz); if (px > 0 && pz > 0) { let dx = 0, dz = 0; if (px < pz) dx = Math.sign(-ox) * -1 * Math.min(px, 0.1) * 0 + (ox > 0 ? -1 : 1) * Math.min(px, 0.12); else dz = (oz > 0 ? -1 : 1) * Math.min(pz, 0.12); const nx = c.x + dx, nz = c.z + dz; c.box.on = false; const blocked = this.walls.blocked(nx + h * Math.sign(dx || 0), nz + h * Math.sign(dz || 0), 0.1) || this.dun.crates.some((o) => o !== c && Math.abs(o.x - nx) < 1.8 && Math.abs(o.z - nz) < 1.8); c.box.on = true; if (!blocked) { c.x = nx; c.z = nz; c.mesh.position.set(c.x, 0, c.z); c.box.x0 = c.x - h; c.box.x1 = c.x + h; c.box.z0 = c.z - h; c.box.z1 = c.z + h; } } }
    let all = true; for (const pl of this.dun.plates) { const on = this.dun.crates.some((c) => Math.hypot(c.x - pl.x, c.z - pl.z) < 1.5) || Math.hypot(P.x - pl.x, P.z - pl.z) < 1.2; if (on !== pl.on) { pl.on = on; pl.mesh.position.y = on ? 0.02 : 0.06; pl.mesh.material.emissive.set(on ? "#3a8a3a" : "#2a1a05"); this.audio.sfx("plate"); } all = all && pl.on; }
    const d0 = this.dun.doors[0]; if (all && !d0.open) { this.openDoor(d0, false); this.save.doors[0] = 1; this.doSave(false); }
  }
  waterFx() { }
  updateEnemies(dt) {
    const P = this.P; let aggro = 0;
    for (const e of this.enemies) {
      if (e.gone) continue; const here = this.where === "dungeon" ? e.dun > 0 : !e.dun; e.rig.visible = here && !e.dead || (e.dead && e.deadT < 2.5 && here);
      if (!here) continue;
      if (e.dead) { e.deadT += dt; if (e.kind === "knight") pose(e.rig.userData.rig, { t: this.time, speed: 0, dead: 1 }, dt); else if (e.kind === "bear") { if (e.deadT === dt) e.cr.play("Death_Stand_R01", { loop: false, fade: 0.1 }); e.cr.mixer.update(dt); } else { e.rig.position.y -= dt * 2; e.rig.rotation.z += dt * 3; } if (e.deadT > 3) e.rig.visible = false; continue; }
      e.hurt = Math.max(0, e.hurt - dt); const dx = P.x - e.x, dz = P.z - e.z, d = Math.hypot(dx, dz);
      if (d > 80 && e.st !== "chase" && e.st !== "windup" && e.st !== "strike") { e.rig.visible = false; continue; }
      if (e.kind === "knight") this.knightAI(e, dt, dx, dz, d); else if (e.kind === "bear") this.bearAI(e, dt, dx, dz, d); else if (e.kind === "boss") this.bossAI(e, dt, dx, dz, d);
      if (e.st === "chase" || e.st === "windup" || e.st === "strike") aggro++;
      if (e.kx || e.kz) { e.x += (e.kx || 0) * dt; e.z += (e.kz || 0) * dt; e.kx *= 0.88; e.kz *= 0.88; }
      { const [nx, nz] = this.walls.push(e.x, e.z, e.r); e.x = nx; e.z = nz; e.y = lerp(e.y, this.groundAt(e.x, e.z), Math.min(1, dt * 14)); }
      e.rig.position.set(e.x, e.y, e.z); if (e.kind !== "boss") e.rig.rotation.y = e.yaw;
    }
    this.aggro = aggro;
  }
  knightAI(e, dt, dx, dz, d) {
    const P = this.P; const rig = e.rig.userData.rig; e.t += dt; e.stun = Math.max(0, e.stun - dt); e.cd -= dt; const sees = d < 15 && !P.dead; let speed = 0;
    if (e.stun > 0) { pose(rig, { t: this.time, speed: 0, stun: 1 }, dt); return; }
    if (e.st === "idle" || e.st === "return") { if (sees && (d < 11 || e.st === "chase")) { e.st = "chase"; this.audio.sfx("alert"); } else { const hx = e.home[0] - e.x, hz = e.home[1] - e.z, hd = Math.hypot(hx, hz); if (hd > 1.5) { e.x += (hx / hd) * 1.7 * dt; e.z += (hz / hd) * 1.7 * dt; e.yaw += wrap(Math.atan2(hx, hz) - e.yaw) * Math.min(1, dt * 6); speed = 0.45; } else e.yaw += Math.sin(this.time * 0.4 + e.home[0]) * dt * 0.4; } }
    else if (e.st === "chase") { if (d > 24 || P.dead) e.st = "return"; else { e.yaw += wrap(Math.atan2(dx, dz) - e.yaw) * Math.min(1, dt * 7); if (d > 2.2) { e.x += (dx / d) * 3.4 * dt; e.z += (dz / d) * 3.4 * dt; speed = 0.95; } else if (e.cd <= 0) { e.st = "windup"; e.windup = 0; e.hitDone = false; } else speed = 0; } }
    else if (e.st === "windup") { e.windup += dt; e.yaw += wrap(Math.atan2(dx, dz) - e.yaw) * Math.min(1, dt * 3); if (e.windup > 0.7) { e.st = "strike"; e.windup = 0; } }
    else if (e.st === "strike") { e.windup += dt; if (e.windup > 0.12 && !e.hitDone) { e.hitDone = true; const a = Math.abs(wrap(Math.atan2(dx, dz) - e.yaw)); if (d < 2.9 && a < 1.0) this.hurtPlayer(2, e.x, e.z, e); } if (e.windup > 0.5) { e.st = "chase"; e.cd = 1.1 + Math.random() * 0.9; } }
    const q = e.st === "windup" ? e.windup / 0.7 * 0.3 : e.st === "strike" ? 0.3 + e.windup / 0.5 * 0.7 : -1;
    const tm = rig.torso && rig.torso.material; if (tm && tm.emissive) tm.emissive.setRGB(e.st === "windup" ? 0.55 : e.hurt > 0 ? 0.5 : 0, e.hurt > 0 ? 0.4 : 0, 0);
    pose(rig, { t: this.time + e.x, speed, atk: q, atkType: 0 }, dt);
  }
  bearAI(e, dt, dx, dz, d) {
    const P = this.P, c = e.cr; e.t += dt; e.cd -= dt; e.stun = Math.max(0, e.stun - dt); c.mixer.update(dt);
    if (e.stun > 0) { c.play("Hit_Stand_F01", { fade: 0.08, speed: 1.6 }); return; }
    const sees = d < 16 && !P.dead;
    if (e.st === "idle" || e.st === "return") {
      if (sees && d < 13) { e.st = "chase"; this.audio.sfx("alert"); c.play("Run"); }
      else { const hx = e.home[0] - e.x, hz = e.home[1] - e.z, hd = Math.hypot(hx, hz); if (hd > 2) { e.x += (hx / hd) * 2.0 * dt; e.z += (hz / hd) * 2.0 * dt; e.yaw += wrap(Math.atan2(hx, hz) - e.yaw) * Math.min(1, dt * 5); c.play("Walk"); } else { c.play(Math.sin(e.t * 0.2 + e.home[0]) > 0.4 ? "Stand_Idle_02" : "Stand_Idle_01"); } }
    } else if (e.st === "chase") {
      if (d > 30 || P.dead) { e.st = "return"; return; }
      e.yaw += wrap(Math.atan2(dx, dz) - e.yaw) * Math.min(1, dt * 6);
      if (d > 2.6) { e.x += (dx / d) * 6.2 * dt; e.z += (dz / d) * 6.2 * dt; c.play("Run"); } else if (e.cd <= 0) { e.st = "windup"; e.windup = 0; e.hitDone = false; c.play("StandAngry_Breathing_01", { fade: 0.1 }); } else c.play("Stand_Idle_01");
    } else if (e.st === "windup") {
      e.windup += dt; e.yaw += wrap(Math.atan2(dx, dz) - e.yaw) * Math.min(1, dt * 4); if (e.windup > 0.55) { e.st = "strike"; e.windup = 0; c.play("Attack_Run_01_AttackF", { restart: true, loop: false, fade: 0.05, speed: 1.5 }); }
    } else if (e.st === "strike") {
      e.windup += dt; if (e.windup > 0.35 && !e.hitDone) { e.hitDone = true; const a = Math.abs(wrap(Math.atan2(dx, dz) - e.yaw)); if (d < 3.4 && a < 1.1) this.hurtPlayer(2, e.x, e.z, e); } if (e.windup > 1.0) { e.st = "chase"; e.cd = 1.2 + Math.random(); }
    }
  }
  // ---- boss: the Emberjaw -----------------------------------------------------------------------------------------------------
  async spawnBoss() {
    if (this.boss || this.bossLoading) return; this.bossLoading = true; const gl = await this.bossGLB; if (!gl) return; const g = gl.scene; g.traverse((m) => { if (m.isMesh || m.isSkinnedMesh) { const o = m.material; const nm = new THREE.MeshStandardMaterial({ map: o.map || null, normalMap: o.normalMap || null, roughness: 0.78, metalness: 0.08, side: THREE.DoubleSide, emissive: new THREE.Color("#2a0d03"), emissiveMap: o.map || null, emissiveIntensity: 0.55 }); if (nm.map) nm.map.colorSpace = THREE.SRGBColorSpace; m.material = nm; m.frustumCulled = false; m.castShadow = true; } }); g.updateMatrixWorld(true); const bx = new THREE.Box3().setFromObject(g), sz = bx.getSize(new THREE.Vector3()), k = 6.2 / Math.max(sz.y, 0.001); const w = new THREE.Group(); const inner = new THREE.Group(); inner.add(g); g.position.set(-(bx.min.x + bx.max.x) / 2, -bx.min.y, -(bx.min.z + bx.max.z) / 2); inner.scale.setScalar(k); w.add(inner);
    const rm = this.dun.rooms[3]; const e = { kind: "boss", x: DUN.x, y: 0, z: rm.cz - 8, yaw: 0, hp: 40, max: 40, rig: w, inner, st: "sleep", t: 0, cd: 2, r: 2.4, stun: 0, hurt: 0, dead: false, dun: 3, phase: 1, mixer: new THREE.AnimationMixer(g), wind: 0, home: [DUN.x, rm.cz - 8] }; if (gl.animations[0]) { const a = e.mixer.clipAction(gl.animations[0]); a.play(); a.paused = false; e.mixer.timeScale = 0.35; } this.scene.add(w); w.visible = false; this.boss = e; this.enemies.push(e); this.bossLoading = false;
    if (this.save.bossDead) this.killSilent(e);
  }
  bossAI(e, dt, dx, dz, d) {
    const P = this.P; e.t += dt; e.cd -= dt; e.mixer && e.mixer.update(dt * (e.st === "windup" ? 0.3 : 1)); e.hurtFlash = e.hurt;
    if (e.st === "sleep") { if (this.where === "dungeon" && P.z < this.dun.rooms[3].z1 - 4) { e.st = "wake"; e.t = 0; this.audio.music("boss"); this.toast("The Emberjaw wakes"); this.shake = 0.8; this.audio.sfx("roar"); } return; }
    if (e.st === "wake") { if (e.t > 2) { e.st = "chase"; } return; }
    const frac = e.hp / e.max; e.phase = frac < 0.33 ? 3 : frac < 0.66 ? 2 : 1; e.yaw += wrap(Math.atan2(dx, dz) - e.yaw) * Math.min(1, dt * (e.st === "chase" ? 2.5 : 0.8)); e.inner.rotation.y = 0; e.rig.rotation.y = e.yaw + Math.PI;
    if (e.st === "chase") { if (d > 5) { e.x += (dx / d) * 3.4 * dt; e.z += (dz / d) * 3.4 * dt; } if (e.cd <= 0) { const r = Math.random(); if (e.phase >= 2 && r < 0.35) e.st = "slam"; else if (e.phase >= 3 && r < 0.6) e.st = "summon"; else e.st = "windup"; e.t = 0; e.hitDone = false; } }
    else if (e.st === "windup") { if (e.t > 0.95) { e.st = "strike"; e.t = 0; } }
    else if (e.st === "strike") { if (e.t > 0.15 && !e.hitDone) { e.hitDone = true; const a = Math.abs(wrap(Math.atan2(dx, dz) - e.yaw)); if (d < 6.2 && a < 1.2) this.hurtPlayer(2, e.x, e.z, e); this.shake = 0.5; this.audio.sfx("slam"); } if (e.t > 0.6) { e.st = "chase"; e.cd = 1.6; } }
    else if (e.st === "slam") { if (e.t > 1.1 && !e.hitDone) { e.hitDone = true; this.shake = 0.9; this.audio.sfx("slam"); for (let i = 0; i < 24; i++) { const a = i / 24 * 6.28; this.fx.push({ x: e.x + Math.cos(a) * 3, y: 0.3, z: e.z + Math.sin(a) * 3, vx: Math.cos(a) * 10, vy: 1.5, vz: Math.sin(a) * 10, life: 0.9, c: "#ff6a1a" }); } if (d < 9 && P.y < 0.6 && P.roll < 0) this.hurtPlayer(2, e.x, e.z, e); } if (e.t > 1.7) { e.st = "chase"; e.cd = 2; } }
    else if (e.st === "summon") { if (e.t > 0.9 && !e.hitDone) { e.hitDone = true; const live = this.enemies.filter((q) => !q.dead && q.kind === "knight" && q.dun === 3).length; for (let i = live; i < 2; i++) this.addKnight(clamp(e.x + (i * 2 - 1) * 5, DUN.x - 12, DUN.x + 12), e.z + 4, { dun: 3, home: [e.x + (i * 2 - 1) * 5, e.z + 4] }); this.audio.sfx("roar"); } if (e.t > 1.6) { e.st = "chase"; e.cd = 2.4; } }
    e.x = clamp(e.x, DUN.x - 14, DUN.x + 14); e.z = clamp(e.z, this.dun.rooms[3].z0 + 3, this.dun.rooms[3].z1 - 3);
    const tint = e.hurt > 0 ? 1.4 : e.st === "windup" || e.st === "slam" ? 1.25 : 1; e.inner.traverse((m) => { if (m.isMesh && m.material && m.material.emissive) { if (!m.material.userData.base) m.material.userData.base = m.material.emissive.clone(); m.material.emissive.copy(m.material.userData.base); if (tint > 1) m.material.emissive.addScalar(tint - 1); } });
  }
  updateNpcs(dt) { for (const n of this.npcs) { n.rig.visible = this.where === "world"; if (this.where !== "world") continue; const d = Math.hypot(n.x - this.P.x, n.z - this.P.z); if (d < 9) n.yaw = Math.atan2(this.P.x - n.x, this.P.z - n.z); n.rig.rotation.y += wrap(n.yaw - n.rig.rotation.y) * Math.min(1, dt * 5); pose(n.rig.userData.rig, { t: this.time + n.t, speed: 0 }, dt); } }
  updateArrows(dt) {
    for (const a of this.arrows) {
      a.life -= dt; a.x += a.vx * dt; a.y += a.vy * dt; a.z += a.vz * dt; a.vy -= 3 * dt; a.mesh.position.set(a.x, a.y, a.z); a.mesh.rotation.y = Math.atan2(a.vx, a.vz); a.mesh.rotation.x = -Math.atan2(a.vy, Math.hypot(a.vx, a.vz));
      for (const e of this.enemies) { if (e.dead || (this.where === "dungeon" ? !e.dun : e.dun)) continue; const hy = e.kind === "boss" ? 2.4 : 1; if (Math.hypot(e.x - a.x, e.z - a.z) < (e.kind === "boss" ? 2.6 : 0.8) && Math.abs(e.y + hy - a.y) < (e.kind === "boss" ? 3.2 : 1.5)) { this.hurtEnemy(e, 1, a.vx, a.vz); a.life = 0; } }
      if (this.where === "dungeon" && !this.dun.target.hit) { const t = this.dun.target; if (Math.hypot(a.x - t.x, a.z - t.z) < 1.3 && Math.abs(a.y - t.y) < 1.4) { t.hit = true; t.mesh.material.emissive.set("#3aff6a"); this.audio.sfx("chime"); this.openDoor(this.dun.doors[2], false); this.save.doors[2] = 1; this.doSave(false); a.life = 0; } }
      if (this.walls.blocked(a.x, a.z, 0.05) && a.y < 6) a.life = 0; if (this.where === "world" && a.y < this.groundAt(a.x, a.z)) a.life = 0;
    }
    for (const a of this.arrows) if (a.life <= 0) this.scene.remove(a.mesh); this.arrows = this.arrows.filter((a) => a.life > 0);
  }
  updatePickups(dt) {
    const P = this.P; for (const p of this.pickups) { p.t += dt; if (Math.hypot(p.x - P.x, p.z - P.z) < 1.4) { p.got = true; if (p.v === -1) { P.hp = Math.min(this.save.maxHp, P.hp + 2); this.audio.sfx("heal"); } else { this.save.gems += p.v; this.audio.sfx("gem"); } } if (p.t > 25) p.got = true; } this.pickups = this.pickups.filter((p) => !p.got);
    for (let i = this.fx.length - 1; i >= 0; i--) { const f = this.fx[i]; f.life -= dt; f.x += f.vx * dt; f.y += f.vy * dt; f.z += f.vz * dt; f.vy -= 9 * dt; if (f.life <= 0) this.fx.splice(i, 1); }
  }
  updateWorldBits(dt) {
    for (const t of this.dun.torches) { t.L.intensity = 70 + Math.sin(this.time * 9 + t.ph) * 8 + Math.sin(this.time * 23 + t.ph * 2) * 4; t.f.scale.setScalar(1 + Math.sin(this.time * 14 + t.ph) * 0.15); }
    if (this.where === "dungeon" && !this.boss) this.spawnBoss(); if (this.boss && this.boss.rig) this.boss.rig.visible = this.where === "dungeon" && this.boss.st !== "sleep" && !this.boss.gone || (this.where === "dungeon" && !this.boss.gone && this.boss.st === "sleep");
    if (this.where === "dungeon" && !this.dun.crates.length) this.spawnCrates();
    // chest lids, pickups bob
    for (const c of this.chests) c.g.visible = !!c.dun === (this.where === "dungeon");
    this.dun.group.visible = this.where === "dungeon" || true;
    // lock-on retarget on death
    if (!this.lock && this.keys.KeyQ === undefined) { }
  }
  spawnCrates() {
    const d = this.dun, r = d.rooms[0]; const sizeSrc = this.crate.scene; for (const [dx, dz] of [[-5, 3], [5, 6]]) { const { g } = place(sizeSrc, 1.8, DUN.x + dx, 0, r.cz + dz, 0, 1.8); this.scene.add(g); const h = 0.9; const box = this.walls.add(DUN.x + dx - h, r.cz + dz - h, DUN.x + dx + h, r.cz + dz + h, "crate"); d.crates.push({ x: DUN.x + dx, z: r.cz + dz, mesh: g, box }); }
  }
  // ---- camera, lights, render ------------------------------------------------------------------------------------------------
  place() {
    const P = this.P, cam = this.camera; this.rig.position.set(P.x, P.y, P.z); this.rig.rotation.y = P.yaw;
    let yaw = this.camYaw; if (this.lock && !this.lock.dead) { const ty = Math.atan2(this.lock.x - P.x, this.lock.z - P.z); this.camYaw += wrap(ty - this.camYaw) * 0.08; yaw = this.camYaw; }
    const dist = this.where === "dungeon" ? 5 : this.camDist, tx = P.x, ty = P.y + 1.55, tz = P.z; const f = fwd(yaw); const cp = this.camPitch + (this.lock ? 0.05 : 0);
    let cx = tx - f[0] * Math.cos(cp) * dist, cz = tz - f[1] * Math.cos(cp) * dist, cy = ty + Math.sin(cp) * dist;
    if (this.where === "world") cy = Math.max(cy, heightAt(cx, cz) + 0.8); else { cx = clamp(cx, DUN.x - 12, DUN.x + 12); cz = clamp(cz, this.dun.rooms[3].z0 + 0.8, this.dun.rooms[0].z1 - 0.8); cy = clamp(cy, 1, 6.2); }
    const sh = this.shake * 0.25; cam.position.set(cx + (Math.random() - 0.5) * sh, cy + (Math.random() - 0.5) * sh, cz + (Math.random() - 0.5) * sh); cam.lookAt(tx, ty, tz);
    // sun follows the player; the sky follows the time of day
    const tod = this.timeOfDay, day = Math.max(0, Math.sin((tod - 0.05) * Math.PI * 2 * 0.5 + 0) ) ; const sunA = tod * Math.PI * 2; const dayF = clamp(Math.sin(sunA - Math.PI / 2 * 0.0 + 0.3) * 1.2 + 0.25, 0, 1);
    const dun = this.where === "dungeon"; this.sun.intensity = dun ? 0.0 : 0.35 + dayF * 2.7; this.hemi.intensity = dun ? 1.5 : 0.35 + dayF * 1.2; this.sun.position.set(P.x + Math.cos(sunA) * 60, 25 + Math.sin(sunA) * 55, P.z + 25); this.sun.target.position.set(P.x, P.y, P.z); this.sun.target.updateMatrixWorld();
    const sky = new THREE.Color().lerpColors(new THREE.Color("#0b1030"), new THREE.Color("#9ccbe6"), dayF); if (dayF < 0.5 && dayF > 0.05) sky.lerp(new THREE.Color("#e08a5a"), (0.5 - dayF) * 0.4); this.scene.background.copy(dun ? new THREE.Color("#0a0806") : sky); this.scene.fog.color.copy(dun ? new THREE.Color("#0a0806") : sky); this.scene.fog.near = dun ? 8 : 60; this.scene.fog.far = dun ? 55 : 260;
    // gear on the hero's hand: sword (right) and shield (left), carried by the body rig
    const s = this.save, sw = this.sword, sh2 = this.shield, rg = this.rig.userData.rig; sw.visible = !!s.items.sword; sh2.visible = !!s.items.shield;
    const atk = this.P.atk; let swing = -0.2, sy = 0; if (atk >= 0) { const q = atk, c = this.P.comboN; const a = q < 0.3 ? -(q / 0.3) * 1.2 : -1.2 + ((q - 0.3) / 0.7) * 2.8; swing = c === 1 ? 0 : a; sy = c === 1 ? (q < 0.3 ? 1.4 - q * 3 : -1.4 + (q - 0.3) * 4) : 0; if (c === 2) swing = q < 0.3 ? -2 : -2 + (q - 0.3) * 6; }
    if (this.swordInHand) this.holdInHand(sw); else { sw.position.set(0.34, 1.0, 0.12); sw.rotation.set(swing, sy, 0); } if (!this.swordInHand && atk < 0) { sw.rotation.set(-0.15 - (this.P.block ? 0.5 : 0), 0.15, 0.1); sw.position.set(0.36, 0.95, 0.15); }
    sh2.position.set(-0.36, 1.05, 0.2 + (this.P.block ? 0.2 : 0)); sh2.rotation.set(0, this.P.block ? 0.1 : 0.5, 0); if (this.P.block) sh2.position.set(-0.12, 1.2, 0.42);
    this.rig.visible = !(this.P.dead && this.P.deadT > 1.8);
    pose(rg, { t: this.stridePhase(this.P.speed, this.time), speed: this.P.speed, atk: atk >= 0 ? atk : -1, atkType: this.P.comboN === 1 ? 1 : 0, roll: this.P.roll >= 0 ? 1 : 0, parry: this.P.block ? 1 : 0, dead: this.P.dead ? 1 : undefined, stun: this.P.stun > 0 ? 1 : 0 }, 1 / 60);
    for (const e of this.fxMeshes || []) this.scene.remove(e);
    if (this.fxPoints) { this.scene.remove(this.fxPoints); this.fxPoints.geometry.dispose(); this.fxPoints = null; }
    const pts = [...this.fx, ...this.pickups.map((p) => ({ x: p.x, y: p.y + 0.7 + Math.sin(p.t * 4) * 0.12, z: p.z, c: p.v === -1 ? "#ff4a6a" : p.v === 5 ? "#4aa3ff" : "#5de37a" }))];
    if (pts.length) { const g = new THREE.BufferGeometry(), pos = new Float32Array(pts.length * 3), col = new Float32Array(pts.length * 3), cc = new THREE.Color(); pts.forEach((p, i) => { pos.set([p.x, p.y, p.z], i * 3); cc.set(p.c || "#fff"); col.set([cc.r, cc.g, cc.b], i * 3); }); g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.BufferAttribute(col, 3)); this.fxPoints = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.28, vertexColors: true, sizeAttenuation: true })); this.scene.add(this.fxPoints); }
  }
  loop(now) {
    this.raf = requestAnimationFrame(this.loop); const dt = Math.min(0.05, (now - this.last) / 1000); this.last = now; if (!this.ready) return;
    try { if (this.mode === "play" && !this.paused) { this.update(dt); this.audio.tense(clamp(this.aggro / 3, 0, 1)); } this.place(); this.render(dt); } catch (e) { this.err = e; console.error("ardenfall", e); }
  }
  stridePhase(sp, time) { const dt = Math.min(0.1, Math.max(0, time - (this._lt ?? time))); this._lt = time; this._ph = (this._ph || 0) + sp * 4.7 * 4.2 * dt; const f = 6 + Math.min(1.3, sp) * 5; return sp < 0.05 ? time : this._ph / f; }
  holdInHand(o) { const hb = this.rig.userData.rig.handR; hb.getWorldScale(this._v || (this._v = new THREE.Vector3())); const k = 1 / (this._v.x || 1); o.scale.setScalar(k); o.position.set(0, -0.05 * k, 0.03 * k); o.rotation.set(-0.35, 0, 0); }
  render(dt) { if (this.post) this.post.render(dt, this.flash || 0); else this.renderer.render(this.scene, this.camera); this.drawHud(); }
  // ---- HUD ---------------------------------------------------------------------------------------------------------------------
  objective() { const q = this.save.q, s = this.save; return ({ [QUEST.START]: "Talk to Elder Maren in the village", [QUEST.CABIN]: "Find the Hearthblade in the cabin chest (west of the green)", [QUEST.RETURN1]: "Return to Elder Maren", [QUEST.SHARDS]: `Recover the Chime Shards (${s.shards.filter(Boolean).length}/3): Briar Hollow, Ashen Ford, Greywatch`, [QUEST.RETURN2]: "Bring the shards to Elder Maren", [QUEST.GATE]: "Play the Gate Song (C, then 2 4 1) near the temple in the north", [QUEST.DUNGEON]: this.bossHint(), [QUEST.DONE]: "Chapter One complete. Explore, or find the heart charms" })[q] || ""; }
  bossHint() { const d = this.dun; if (!d.doors[0].open) return "Push both crates onto the plates"; if (!d.doors[1].open) return this.save.items.key ? "Unlock the door with the small key" : "Defeat the knights and find the small key"; if (!d.doors[2].open) return this.save.items.bow ? "Shoot the golden target with the bow (F)" : "Find the Hunter's Bow"; return "Defeat the Emberjaw"; }
  targetPos() { const q = this.save.q, s = this.save; if (this.where === "dungeon") { const d = this.dun; if (!d.doors[0].open) return [DUN.x, d.rooms[0].cz - 9]; if (!d.doors[1].open) return s.items.key ? [DUN.x, d.rooms[1].z0 + 1] : [d.keyChest.x, d.keyChest.z]; if (!d.doors[2].open) return s.items.bow ? [DUN.x, d.rooms[2].z0 + 2] : [d.bowChest.x, d.bowChest.z]; return [DUN.x, d.rooms[3].cz]; } if (q === QUEST.START || q === QUEST.RETURN1 || q === QUEST.RETURN2) return [0, -6]; if (q === QUEST.CABIN) return [this.ow.cabin.x + 5.5, this.ow.cabin.z + 1]; if (q === QUEST.SHARDS) { const i = s.shards.findIndex((v) => !v); const c = this.camps[i < 0 ? 0 : i]; return [c.x, c.z]; } if (q === QUEST.GATE || q === QUEST.DUNGEON) return [0, -112]; return null; }
  drawHud() {
    const c = this.hctx, pr = this.hpr, W = this.W, H = this.H, P = this.P, s = this.save; c.setTransform(pr, 0, 0, pr, 0, 0); c.clearRect(0, 0, W, H); c.textBaseline = "alphabetic";
    if (this.mode !== "play") return; const u = H / 540; c.font = `700 ${14 * u}px "Cormorant Garamond",Georgia,serif`;
    // hearts
    const hearts = s.maxHp / 2; for (let i = 0; i < hearts; i++) { const x = 20 * u + (i % 10) * 26 * u, y = 26 * u + Math.floor(i / 10) * 26 * u; const v = clamp(P.hp - i * 2, 0, 2); this.heart(c, x, y, 10 * u, v); }
    c.fillStyle = "#5de37a"; c.beginPath(); c.moveTo(24 * u, 80 * u); c.lineTo(32 * u, 90 * u); c.lineTo(24 * u, 100 * u); c.lineTo(16 * u, 90 * u); c.fill(); c.fillStyle = "#fff"; c.font = `700 ${16 * u}px Georgia,serif`; c.fillText(String(s.gems), 42 * u, 96 * u);
    let ix = 20 * u, iy = 124 * u; const chip = (t, col) => { c.fillStyle = "rgba(10,12,18,.62)"; c.fillRect(ix, iy - 15 * u, 86 * u, 21 * u); c.fillStyle = col; c.font = `700 ${13 * u}px Georgia,serif`; c.fillText(t, ix + 7 * u, iy); iy += 25 * u; };
    if (s.items.bow) chip(`Bow  F   ${s.arrows}`, "#e8d9a8"); if (s.potions) chip(`Potion  H   ${s.potions}`, "#ff8aa0"); if (s.items.key) chip("Small key", "#ffd24a"); if (s.items.chime) chip("Chime  C", "#7fe0ff");
    // objective
    const ob = this.objective(); if (ob) { c.font = `700 ${14 * u}px Georgia,serif`; const w = c.measureText(ob).width + 30 * u; c.fillStyle = "rgba(10,12,18,.62)"; c.fillRect(W / 2 - w / 2, 12 * u, w, 26 * u); c.fillStyle = "#f6e7b8"; c.textAlign = "center"; c.fillText(ob, W / 2, 30 * u); c.textAlign = "left"; }
    // minimap
    this.minimap(c, W - 84 * u, 90 * u, 66 * u);
    // lock reticle + boss bar
    if (this.lock && !this.lock.dead) { const v = new THREE.Vector3(this.lock.x, this.lock.y + (this.lock.kind === "boss" ? 4.5 : 2.3), this.lock.z).project(this.camera); if (v.z < 1) { const x = (v.x * 0.5 + 0.5) * W, y = (-v.y * 0.5 + 0.5) * H; c.fillStyle = "#ffd24a"; c.beginPath(); c.moveTo(x, y + 12 * u); c.lineTo(x - 10 * u, y - 4 * u); c.lineTo(x + 10 * u, y - 4 * u); c.fill(); } }
    const b = this.boss; if (b && !b.dead && b.st !== "sleep" && this.where === "dungeon") { const bw = W * 0.5; c.fillStyle = "rgba(0,0,0,.6)"; c.fillRect(W / 2 - bw / 2, H - 46 * u, bw, 14 * u); c.fillStyle = "#e0482a"; c.fillRect(W / 2 - bw / 2 + 2, H - 44 * u, (bw - 4) * (b.hp / b.max), 10 * u); c.fillStyle = "#f6e7b8"; c.font = `700 ${14 * u}px Georgia,serif`; c.textAlign = "center"; c.fillText("The Emberjaw", W / 2, H - 52 * u); c.textAlign = "left"; }
    // prompt
    const pr2 = !this.dialogue && !P.dead ? this.prompt() : null; if (pr2) { c.font = `700 ${16 * u}px Georgia,serif`; c.textAlign = "center"; const w = c.measureText(pr2.t).width + 56 * u; c.fillStyle = "rgba(10,12,18,.7)"; c.fillRect(W / 2 - w / 2, H * 0.72, w, 30 * u); c.fillStyle = "#f6e7b8"; c.fillText("E   " + pr2.t, W / 2, H * 0.72 + 21 * u); c.textAlign = "left"; }
    // toasts
    this.toasts.forEach((t, i) => { c.globalAlpha = Math.min(1, t.life); c.font = `700 ${15 * u}px Georgia,serif`; c.textAlign = "center"; c.fillStyle = "#fff"; c.fillText(t.t, W / 2, H * 0.3 + i * 22 * u); c.globalAlpha = 1; c.textAlign = "left"; });
    // song UI
    if (this.songUI > 0) { c.fillStyle = "rgba(10,12,22,.78)"; c.fillRect(W / 2 - 150 * u, H - 120 * u, 300 * u, 68 * u); c.textAlign = "center"; c.fillStyle = "#7fe0ff"; c.font = `700 ${14 * u}px Georgia,serif`; c.fillText("Chime: press 1  2  3  4", W / 2, H - 100 * u); c.fillStyle = "#fff"; c.font = `700 ${22 * u}px Georgia,serif`; c.fillText(this.songBuf.join("   ") || "...", W / 2, H - 68 * u); c.textAlign = "left"; }
    // dialogue
    if (this.dialogue) { const d = this.dialogue; c.fillStyle = "rgba(14,12,20,.88)"; c.fillRect(W * 0.12, H - 140 * u, W * 0.76, 112 * u); c.strokeStyle = "#c9a24a"; c.strokeRect(W * 0.12, H - 140 * u, W * 0.76, 112 * u); c.fillStyle = "#c9a24a"; c.font = `700 ${15 * u}px Georgia,serif`; c.fillText(d.name, W * 0.12 + 16 * u, H - 116 * u); c.fillStyle = "#f6efdc"; c.font = `${17 * u}px Georgia,serif`; this.wrapText(c, d.lines[d.i], W * 0.12 + 16 * u, H - 90 * u, W * 0.76 - 32 * u, 22 * u); c.fillStyle = "#9a8a60"; c.font = `${12 * u}px Georgia,serif`; c.fillText("E / click to continue", W * 0.88 - 130 * u, H - 38 * u); }
    // damage flash / death
    if (this.flash > 0) { c.fillStyle = `rgba(255,60,50,${Math.min(0.4, this.flash)})`; c.fillRect(0, 0, W, H); } if (P.dead) { c.fillStyle = `rgba(0,0,0,${Math.min(0.85, P.deadT / 2)})`; c.fillRect(0, 0, W, H); c.fillStyle = "#e8d9a8"; c.font = `700 ${34 * u}px Georgia,serif`; c.textAlign = "center"; c.fillText("You fall", W / 2, H / 2); c.textAlign = "left"; }
  }
  heart(c, x, y, r, v) { const path = () => { c.beginPath(); c.moveTo(x, y + r * 0.9); c.bezierCurveTo(x - r * 1.6, y - r * 0.2, x - r * 0.7, y - r * 1.3, x, y - r * 0.35); c.bezierCurveTo(x + r * 0.7, y - r * 1.3, x + r * 1.6, y - r * 0.2, x, y + r * 0.9); }; c.fillStyle = "rgba(0,0,0,.55)"; path(); c.fill(); if (v > 0) { c.save(); path(); c.clip(); c.fillStyle = "#e0314a"; c.fillRect(x - r * 1.7, y - r * 1.4, r * 3.4 * (v / 2), r * 3); c.restore(); } c.strokeStyle = "#fff"; c.lineWidth = 1; path(); c.stroke(); }
  wrapText(c, text, x, y, mw, lh) { const words = String(text).split(" "); let line = ""; for (const w of words) { const t = line + w + " "; if (c.measureText(t).width > mw && line) { c.fillText(line, x, y); line = w + " "; y += lh; } else line = t; } c.fillText(line, x, y); }
  minimap(c, cx, cy, r) {
    c.save(); c.beginPath(); c.arc(cx, cy, r, 0, 6.3); c.clip(); c.fillStyle = this.where === "dungeon" ? "#1a1612" : "#2b4a2a"; c.fillRect(cx - r, cy - r, r * 2, r * 2); const P = this.P, sc = this.where === "dungeon" ? 1.6 : 0.55, yaw = this.camYaw; const tr = (x, z) => { const dx = x - P.x, dz = z - P.z; const fx = Math.sin(yaw), fz = Math.cos(yaw); const fwdD = dx * fx + dz * fz, rightD = dx * fz - dz * fx; return [cx + rightD * sc * -1 * -1 * -1, cy - fwdD * sc]; };
    if (this.where === "world") { c.fillStyle = "#2f7fa0"; const [lx, lz] = tr(LAKE.x, LAKE.z); c.beginPath(); c.arc(lx, lz, LAKE.r * sc, 0, 6.3); c.fill(); c.fillStyle = "#b49a72"; const [vx, vz] = tr(0, 0); c.beginPath(); c.arc(vx, vz, 20 * sc, 0, 6.3); c.fill(); const [tx, tz] = tr(0, -112); c.fillStyle = "#8a8a98"; c.fillRect(tx - 6, tz - 6, 12, 12); }
    for (const e of this.enemies) { if (e.dead || (this.where === "dungeon" ? !e.dun : e.dun)) continue; const [x, z] = tr(e.x, e.z); c.fillStyle = e.kind === "boss" ? "#ff7a2a" : "#e0314a"; c.fillRect(x - 2, z - 2, 4, 4); }
    for (const n of this.npcs) { if (this.where !== "world") break; const [x, z] = tr(n.x, n.z); c.fillStyle = "#ffd24a"; c.fillRect(x - 2, z - 2, 4, 4); }
    const t = this.targetPos(); if (t) { let [x, z] = tr(t[0], t[1]); const dx = x - cx, dz = z - cy, d = Math.hypot(dx, dz); if (d > r - 6) { x = cx + (dx / d) * (r - 6); z = cy + (dz / d) * (r - 6); } c.fillStyle = "#7fe0ff"; c.beginPath(); c.arc(x, z, 4, 0, 6.3); c.fill(); }
    c.restore(); c.strokeStyle = "#c9a24a"; c.lineWidth = 2; c.beginPath(); c.arc(cx, cy, r, 0, 6.3); c.stroke(); c.fillStyle = "#fff"; c.beginPath(); c.moveTo(cx, cy - 6); c.lineTo(cx - 4, cy + 4); c.lineTo(cx + 4, cy + 4); c.fill();
  }
}
