// Shadow of Valoria: engine core. Third-person parkour, social stealth, combat, contracts, saves. One THREE scene, ~1 draw call per material for the city.
import * as THREE from "three";
import { fixUV } from "./fixuv";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { clamp, lerp, wrapPi, rng, Bus } from "./util";
import { updateRegions, buildActs, loadActScenery, actsGuards, startAct, advanceAct, markersAct, updateAct, huntKill, interactAct, promptAct, summonArchon } from "./acts";
import { makeTextures, buildWorld, Colliders, SEA_Z, loadArt, MAP } from "./world";
import { makeHuman, pose, Crowd, loadBoss, buildShip } from "./chars";
import { Guard, Boss, Npc, newCitizen, updateCitizen } from "./ai";
import { Sound } from "./audio";
import { Hud } from "./hud";
import { ParkourAndStealthCore } from "./parkour";
import { loadHumanAssets, humanAssets } from "./rigs";
import { loadActors } from "./chars";
import { loadScenery, addAtmosphere } from "./scenery";
import { CONTRACTS, GEAR, gearStat, writeSlot, newSave, ACT_LISTS } from "./campaign";

const BASE = "/valoria/";
const SPAWN = [0, 0.05, 119, Math.PI];
const QUAL = { low: { pr: 1, shadow: 0, crowd: 10, far: 260 }, med: { pr: 1.25, shadow: 1, crowd: 14, far: 340 }, high: { pr: 1.75, shadow: 1, crowd: 18, far: 420 } };
const keyAxis = (k, a, b) => (k[a] ? 1 : 0) - (k[b] ? 1 : 0);

export class Game {
  unityPort?: {bind():void;close():void};
   heroLight: any; _fxT: any; atmo: any; scenP: any; slipYaw: any; lampPos: any; lampLights: any; pk: any; pkBoxes: any; hayBoxes: any; jumpReq: any; noLock: any; sprintLock: any; mount: any; save: any; slot: any; onSave: any; bus: any; q: any; qname: any; R: any; keys: any; mode: any; paused: any; time: any; sense: any; focus: any; guards: any; npcs: any; bolts: any; fx: any; smokes: any; toasts: any; banner: any; emblem: any; tens: any; shakeA: any; sens: any; fogReveal: any; cur: any; steps: any; markers: any; alertT: any; alertCool: any; reinforceT: any; quietT: any; sound: any; dispose_: any; camYaw: any; camPitch: any; camDist: any; lastPrompt: any; hasLock: any; fpsA: any; stats: any; renderer: any; hudCanvas: any; hctx: any; scene: any; camera: any; hemi: any; sun: any; T: any; W: any; hay: any; chests: any; posters: any; spires: any; plots: any; solids: any; ship: any; col: any; baseY: any; rig: any; crowd: any; citizens: any; P: any; bossP: any; kitP: any; ready: any; last: any; raf: any; kit: any; kitSize: any; fire: any; safehouse: any; flags: any; flagMeshes: any; plan: any; planS: any; fogCv: any; fogCtx: any; hud: any; world: any; heralds: any; boss: any; bossLoading: any; tempObjs: any; temp: any; red: any; cap: any; showMap: any; vp: any; mapZ: any; mapC: any; cp: any; courierT: any; cageB: any; pia: any; brenn: any; bossArm: any; courier: any; tax: any; rr: any; bossT: any; dmgFlash: any; hudPr: any; dead: any; _sm: any; usedMed: any; camShake: any; err: any; autoT: any; status: any; fogT: any; camD: any; 
  constructor(mount, { save, slot = 0, quality = "med", onSave }) {
    this.mount = mount; this.save = save; this.slot = slot; this.onSave = onSave || (() => {}); this.bus = new Bus(); this.q = QUAL[quality] || QUAL.med; this.qname = quality; this.R = rng(11);
    this.keys = {}; this.mode = "menu"; this.paused = false; this.time = 0; this.sense = false; this.focus = 1; this.guards = []; this.npcs = []; this.bolts = []; this.fx = []; this.smokes = []; this.toasts = []; this.banner = null; this.emblem = 0; this.tens = 0; this.shakeA = 0; this.sens = 1; this.fogReveal = []; this.cur = null; this.steps = null; this.markers = []; this.alertT = 0; this.alertCool = 0; this.reinforceT = 20; this.quietT = 0; this.sound = new Sound(); this.dispose_ = []; this.camYaw = Math.PI; this.camPitch = 0.28; this.camDist = 5.6; this.lastPrompt = ""; this.hasLock = false; this.fpsA = 60; this.stats = { fps: 60 };
  }
  get P_() { return this.P; }
  async init(progress: (p: number, t: string) => void = () => {}) {
    const step = (p: number, t: string) => { progress(p, t); return new Promise((r) => setTimeout(r, 0)); };
    let preview=new URLSearchParams(location.search).get("unity")==="1";
    if(preview){
      try {
        for(let i=0;i<3;i++){
          const key="shadow_of_valoria_slot_"+i;
          const save=localStorage.getItem(key);
          const backup=key+"_before_unity";
          if(save!==null && localStorage.getItem(backup)===null)localStorage.setItem(backup,save);
        }
        const {openValoria}=await import("./unity");
        if(this.dead)return;
        this.unityPort=await openValoria(this,n=>progress(n*.35,"Opening Unity"));
        if(this.dead){this.unityPort.close();return;}
        const report=progress;
        progress=(n,msg)=>report(.35+n*.65,msg);
      } catch(error) {
        if(this.dead)return;
        console.warn("Valoria Unity preview unavailable",error);
        preview=false;
        progress(0,"Unity unavailable · Opening classic Valoria");
      }
    }
    const r = this.renderer = new THREE.WebGLRenderer({ alpha:preview, antialias: this.q.pr <= 1.25, powerPreference: "high-performance" }); r.setPixelRatio(Math.min(window.devicePixelRatio || 1, this.q.pr)); r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.22;
    if (this.q.shadow) { r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; }
    this.mount.appendChild(r.domElement); r.domElement.style.cssText = "position:absolute;inset:0;width:100%;height:100%;display:block;outline:0"; r.domElement.tabIndex = 0;
    this.hudCanvas = document.createElement("canvas"); this.hudCanvas.style.cssText = "position:absolute;inset:0;width:100%;height:100%;pointer-events:none"; this.mount.appendChild(this.hudCanvas); this.hctx = this.hudCanvas.getContext("2d");
    const sc = this.scene = new THREE.Scene(); sc.fog = new THREE.FogExp2("#1d1626", 0.0105); sc.background = new THREE.Color("#1d1626");
    await step(0.05, "Loading characters"); await loadActors(BASE); humanAssets.maldMax = this.qname === "high" ? 4 : this.qname === "med" ? 2 : 0; humanAssets.maldN = 0;
    this.camera = new THREE.PerspectiveCamera(62, 16 / 9, 0.1, 1600);
    this.hemi = new THREE.HemisphereLight("#8b86c8", "#55403a", 1.75); sc.add(this.hemi); const fill = new THREE.DirectionalLight("#e09a78", 0.85); fill.position.set(60, 40, -80); sc.add(fill);
    this.sun = new THREE.DirectionalLight("#d4cdf4", 3.0); this.sun.position.set(-50, 18, 80); sc.add(this.sun); sc.add(this.sun.target);
    if (this.q.shadow) { const s = this.sun.shadow; this.sun.castShadow = true; s.mapSize.set(2048, 2048); const c = s.camera; c.left = c.bottom = -48; c.right = c.top = 48; c.near = 1; c.far = 260; s.bias = -0.0006; s.normalBias = 0.05; }
    await step(0.06, "Raising the harbor");
    await loadArt(BASE); this.T = makeTextures(); const W = this.W = buildWorld(sc, this.T); this.hay = W.hay; this.chests = W.chests; this.posters = W.posters; this.spires = W.spires; this.plots = W.plots; this.solids = W.solids;
    const solid = (x0, z0, x1, z1, y1, tag) => W.solid(x0, z0, x1, z1, y1, tag);
    solid(-142, -150, -139, 190, 90, "wall"); solid(139, -150, 142, 190, 90, "wall"); solid(-142, 186, 142, 190, 90, "wall");
    await step(0.2, "Rigging the galleon"); this.ship = buildShip(sc, solid, this.T);
    this.col = new Colliders(this.solids); this.baseY = (x, z) => (z > SEA_Z ? -60 : 0); this.pk = new ParkourAndStealthCore(); this.pk.baseY = this.baseY; this.lampPos = W.lamps || []; this.lampLights = []; for (let i = 0; i < 6; i++) { const L = new THREE.PointLight("#ff9a4a", 0, 17, 1.6); sc.add(L); this.lampLights.push(L); } this.pkBoxes = []; this.jumpReq = false; this.hayBoxes = this.hay.map((h) => ({ min: new THREE.Vector3(h.x - h.r * 0.6, 0, h.z - h.r * 0.6), max: new THREE.Vector3(h.x + h.r * 0.6, 1.6, h.z + h.r * 0.6), isHaystack: true, ref: h }));
    // build rig for Kaelen
    this.rig = makeHuman("hero"); sc.add(this.rig); this.heroLight = new THREE.PointLight("#a9bfff", 9, 11, 1.6); sc.add(this.heroLight); this.rig.traverse((o) => { if (o.isMesh) o.castShadow = true; });
    await step(0.3, "Waking the city"); this.crowd = new Crowd(sc, this.q.crowd); this.citizens = []; for (let i = 0; i < this.q.crowd; i++) { const c = this.crowd.add(newCitizen(this.R)); if (c) this.citizens.push(c); }
    this.P = { slipT: 0, limpT: 0, slipCool: 0, x: -2, y: 0.5, z: 115, vy: 0, yaw: Math.PI, hp: 100, max: 100, mode: "ground", onGround: true, crouch: false, sprint: false, vx: 0, vz: 0, hidden: null, hideT: 0, blended: false, smoked: false, parryT: 0, atkT: -1, atkType: 0, kickT: 0, iframes: 0, rollT: 0, rollX: 0, rollZ: 0, dead: false, lock: null, peak: 0, climb: null, vault: null, dive: null, hurtT: 0, speedN: 0, stepT: 0, climbHold: 0, diveT: 0 };
    this.applyGear(); this.P.hp = clamp(this.save.hp || this.P.max, 1, this.P.max);
    await step(0.45, "Posting the guard"); this.spawnWorldGuards(); this.spawnSpecials();
    await step(0.6, "Hanging the bells"); buildActs(this); this.addExtras();
    this.keyHandlers(); this.resize(); this.syncFromSave();
    this.bossP = loadBoss(BASE + "boss_vane.glb", 3.6).catch((e) => { console.warn("boss model", e); return null; });
    this.kitP = this.loadKit().catch((e) => { console.warn("castle kit", e); }); addAtmosphere(this); this.scenP = Promise.all([loadScenery(this, BASE), loadActScenery(this, BASE)]).catch((e) => { console.warn("scenery", e); });
    await step(0.8, "Lighting the lamps");
    await Promise.race([Promise.all([this.kitP, this.scenP]), new Promise((r) => setTimeout(r, 9000))]);
    this.placeCamera(1); this.render(0); progress(1, "Ready"); this.ready = true; this.last = performance.now(); this.loop = this.loop.bind(this); if(this.unityPort)this.unityPort.bind(); else this.raf = requestAnimationFrame(this.loop);
  }
  // ---- extras: castle landmark wall, safehouse props, flags -----------------------------------------------------------------------
  async loadKit() {
    // the castle landmark wall: built from simple blocks (the earlier wall model had a non-commercial licence), dressed in the real limestone texture
    const parts: any[] = []; const add = (w: number, h: number, d: number, x: number, y: number, z: number) => { const b = new THREE.BoxGeometry(w, h, d); b.translate(x, y + h / 2, z); parts.push(b); };
    const L = 46, H = 10, T = 3.2;
    add(L, H, T, 0, 0, 0); add(L, 0.6, T + 0.6, 0, H, 0); // curtain wall + walkway lip
    for (let x = -L / 2 + 0.9; x <= L / 2 - 0.9; x += 2.2) add(1.2, 1.5, T + 0.6, x, H + 0.6, 0); // merlons
    for (const sx of [-1, 1]) { add(7, H + 5, 7, sx * (L / 2 + 2.5), 0, 0); for (let k = 0; k < 4; k++) { const a = k * Math.PI / 2; add(1.5, 1.6, 1.5, sx * (L / 2 + 2.5) + Math.cos(a) * 2.8, H + 5, Math.sin(a) * 2.8); } }
    add(6, 6.5, T + 1.4, 0, 0, 0.1); // gate block (darker arch is the texture)
    const m = mergeGeometries(parts); m.computeBoundingBox(); const bb = m.boundingBox, sz = bb.getSize(new THREE.Vector3());
    const mat = new THREE.MeshStandardMaterial({ color: "#c9b99a", roughness: 0.95, map: this.T.stone }); this.T.stone.repeat.set(1, 1);
    mat.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace("#include <uv_vertex>", "#include <uv_vertex>\n vMapUv = vec2(position.x + position.z, position.y) * 0.18;"); };
    const n = 3, im = new THREE.InstancedMesh(m, mat, n); im.castShadow = im.receiveShadow = true; const d = new THREE.Object3D();
    for (let i = 0; i < n; i++) { if (i === 1) { im.setMatrixAt(i, new THREE.Matrix4().makeScale(0, 0, 0)); continue; } d.position.set((i - 1) * (sz.x - 0.5), -0.2, -146); d.rotation.set(0, 0, 0); d.updateMatrix(); im.setMatrixAt(i, d.matrix); }
    this.scene.add(im); this.kit = im; this.kitSize = sz;
  }
  updateLamps() {
    const P = this.P, ls = this.lampPos, near: [number, number][] = [];
    for (let i = 0; i < ls.length; i++) { const l = ls[i], d = (l[0] - P.x) ** 2 + (l[2] - P.z) ** 2; if (d < 900) near.push([d, i]); }
    near.sort((a, b) => a[0] - b[0]);
    for (let k = 0; k < this.lampLights.length; k++) {
      const L = this.lampLights[k], n = near[k];
      if (!n) { L.intensity = 0; continue; }
      const l = ls[n[1]]; L.position.set(l[0], l[1] + 1.3, l[2]);
      L.intensity = 3.2 + Math.sin(this.time * 7 + n[1]) * 0.35 + Math.sin(this.time * 19 + n[1] * 3) * 0.2;
    }
  }
  addExtras() {
    const sc = this.scene, wood = new THREE.MeshStandardMaterial({ map: this.T.wood }), flagM = new THREE.MeshStandardMaterial({ color: "#9d2430", side: THREE.DoubleSide });
    // safehouse (Order forge) on the west quay: awning, anvil, banner
    const sx = -4, sz = 119; const aw = new THREE.Mesh(new THREE.BoxGeometry(7, 0.2, 5), flagM); aw.position.set(sx, 3.2, sz); aw.castShadow = true; this.scene.add(aw);
    for (const [dx, dz] of [[-3.3, -2.3], [3.3, -2.3], [-3.3, 2.3], [3.3, 2.3]]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.2, 3.2, 0.2), wood); p.position.set(sx + dx, 1.6, sz + dz); this.scene.add(p); }
    const an = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.7, 0.5), new THREE.MeshStandardMaterial({ color: "#2c2f36", metalness: 0.7, roughness: 0.4 })); an.position.set(sx, 0.35, sz); this.scene.add(an);
    const fire = new THREE.PointLight("#ff8a3a", 1.4, 14, 2); fire.position.set(sx, 1.2, sz + 1); this.scene.add(fire); this.fire = fire; fire.distance = 18; fire.intensity = 2.2;
    this.safehouse = { x: sx, z: sz, r: 6 }; this.W.solid(sx - 0.5, sz - 0.3, sx + 0.5, sz + 0.3, 0.7, "anvil");
    // rooftop flags (side contract)
    this.flags = []; const want = [[-54, -72], [-18, -54], [18, -90], [54, -54], [90, -90]]; this.flagMeshes = [];
    for (const [fx, fz] of want) { let best = null, bd = 1e9; for (const p of this.plots) { const d = Math.hypot((p.x0 + p.x1) / 2 - fx, (p.z0 + p.z1) / 2 - fz); if (d < bd) { bd = d; best = p; } } const x = (best.x0 + best.x1) / 2, z = (best.z0 + best.z1) / 2, y = best.h + 0.35; const f = new THREE.Group(); const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 3, 6), wood); pole.position.y = 1.5; const cl = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 0.8), new THREE.MeshStandardMaterial({ color: "#2a9d8f", side: THREE.DoubleSide, emissive: "#0a4a44" })); cl.position.set(0.75, 2.5, 0); f.add(pole, cl); f.position.set(x, y, z); f.visible = false; this.scene.add(f); this.flags.push({ x, y, z, got: false, mesh: f }); }
    // plan canvas for the minimap
    const S = 3, cv = document.createElement("canvas"); cv.width = MAP.w * S; cv.height = MAP.h * S; const c = cv.getContext("2d"); c.fillStyle = "#3a3126"; c.fillRect(0, 0, cv.width, cv.height); const px = (x) => (x - MAP.x0) * S, pz = (z) => (z - MAP.z0) * S;
    c.fillStyle = "#6a5a44"; for (const s of this.solids) { if (s.tag === "wall") continue; c.fillStyle = s.tag === "quay" ? "#5d6a74" : s.tag === "pier" || s.tag === "ship" ? "#6a4a2c" : s.tag === "spire" ? "#d3b25a" : "#8a7458"; c.fillRect(px(s.x0), pz(s.z0), (s.x1 - s.x0) * S, (s.z1 - s.z0) * S); }
    c.fillStyle = "#1c3a52"; c.fillRect(0, pz(SEA_Z), cv.width, cv.height); c.fillStyle = "#6a4a2c"; for (const s of this.solids) if (s.tag === "pier" || s.tag === "ship") c.fillRect(px(s.x0), pz(s.z0), (s.x1 - s.x0) * S, (s.z1 - s.z0) * S);
    this.plan = cv; this.planS = S; const fg = document.createElement("canvas"); fg.width = cv.width / 2; fg.height = cv.height / 2; this.fogCv = fg; const fc = fg.getContext("2d"); fc.fillStyle = "#0b0a08"; fc.fillRect(0, 0, fg.width, fg.height); this.fogCtx = fc; this.hud = new Hud(this);
  }
  revealAt(x, z, r) { const c = this.fogCtx, s = this.planS / 2; c.globalCompositeOperation = "destination-out"; const g = c.createRadialGradient((x - MAP.x0) * s, (z - MAP.z0) * s, r * s * 0.6, (x - MAP.x0) * s, (z - MAP.z0) * s, r * s); g.addColorStop(0, "rgba(0,0,0,1)"); g.addColorStop(1, "rgba(0,0,0,0)"); c.fillStyle = g; c.beginPath(); c.arc((x - MAP.x0) * s, (z - MAP.z0) * s, r * s, 0, 6.3); c.fill(); c.globalCompositeOperation = "source-over"; }
  // ---- population -------------------------------------------------------------------------------------------------------------
  nearestPlot(x, z) { let best = null, bd = 1e9; for (const p of this.plots) { const d = Math.hypot((p.x0 + p.x1) / 2 - x, (p.z0 + p.z1) / 2 - z); if (d < bd) { bd = d; best = p; } } return best; }
  addGuard(kind: any, x: number, z: number, y?: number, o?: any) { const gd = new Guard(this, kind, x, z, y, o); this.guards.push(gd); return gd; }
  spawnWorldGuards() { humanAssets.maldN = 0;
    const L = (a) => a.map((p) => [p[0], p[1]]); this.world = [];
    const add = (...a: any[]) => { const gd = (this.addGuard as any).apply(this, a); this.world.push(gd); return gd; };
    add("watch", -29, -29, 0, { route: L([[-29, -29], [29, -29], [29, 29], [-29, 29]]) }); add("watch", 29, 29, 0, { route: L([[29, 29], [-29, 29], [-29, -29], [29, -29]]) });
    add("watch", 36, -80, 0, { route: L([[36, -80], [36, 80]]) }); add("watch", 36, 70, 0, { route: L([[36, 70], [36, -70]]) });
    add("watch", -100, -36, 0, { route: L([[-100, -36], [100, -36]]) }); add("watch", 100, 72, 0, { route: L([[100, 72], [-100, 72]]) }); add("watch", -72, 20, 0, { route: L([[-72, -80], [-72, 80]]) });
    add("watch", -60, 122, 0, { route: L([[-60, 122], [70, 122]]) }); add("watch", 90, 122, 0, { route: L([[90, 122], [-30, 122]]) });
    add("praet", -36, 0, 0, { route: L([[-36, -20], [-36, 20]]) }); add("praet", 36, 6, 0, { route: L([[36, 25], [36, -25]]) });
    for (const [x, z] of [[54, -18], [-54, 18], [-18, 90], [72, -72]]) { const p = this.nearestPlot(x, z); add("marks", (p.x0 + p.x1) / 2, (p.z0 + p.z1) / 2, p.h + 0.35, { yaw: Math.random() * 6 }); }
    add("watch", 0, 112, 0, { yaw: 0 });
    actsGuards(this, add);
  }
  spawnSpecials() {
    const sc = this.scene; this.heralds = []; for (const [x, z, yaw] of [[-8, 18, Math.PI], [10, -16, 0]]) { const n = new Npc(this, "official", "herald", x, z, 0, { yaw, name: "Herald" }); n.rig.scale.setScalar(1.02); this.npcs.push(n); this.heralds.push(n); }
  }
  clearTemp() { this.boss = null; this.bossLoading = false; for (const o of this.tempObjs || []) this.scene.remove(o); this.tempObjs = []; for (const a of this.temp || []) { a.dispose(); const i = this.guards.indexOf(a); if (i >= 0) this.guards.splice(i, 1); const j = this.npcs.indexOf(a); if (j >= 0) this.npcs.splice(j, 1); } this.temp = []; }
  tempG(...a: any[]) { const g = (this.addGuard as any).apply(this, a); (this.temp = this.temp || []).push(g); return g; }
  tempN(...a: any[]) { const n = new (Npc as any)(this, ...a); this.npcs.push(n); (this.temp = this.temp || []).push(n); return n; }
  // ---- gear / save -------------------------------------------------------------------------------------------------------------
  applyGear() { const a = gearStat(this.save, "armor"); const was = this.P.max; this.P.max = a.hp; this.red = a.red; if (this.P.hp > this.P.max) this.P.hp = this.P.max; this.cap = gearStat(this.save, "pouch").cap; for (const k in this.save.inv) this.save.inv[k] = Math.min(this.save.inv[k], this.cap); }
  syncFromSave() {
    const s = this.save; this.spires.forEach((sp, i) => { sp.done = !!s.spires[i]; if (sp.done) this.revealAt(sp.x, sp.z, 95); }); this.chests.forEach((c, i) => { c.got = s.chests.includes(i); if (c.got) c.mesh.visible = false; });
    this.P.x = s.pos[0]; this.P.y = s.pos[1]; this.P.z = s.pos[2]; this.P.yaw = s.pos[3]; this.camYaw = s.pos[3]; this.revealAt(this.P.x, this.P.z, 40); this.revealAt(0, 118, 55);
    this.cur = null; if (s.active && !s.done[s.active]) this.startContract(s.active, s.step, true);
  }
  loadSave(save, slot) {
    this.save = save; this.slot = slot; this.clearTemp(); for (const gd of this.guards) gd.dispose(); this.guards = []; for (const n of this.npcs) n.dispose(); this.npcs = []; this.spawnWorldGuards(); this.spawnSpecials();
    this.chests.forEach((c) => { c.got = false; c.seen = false; c.mesh.visible = true; }); this.posters.forEach((w) => { w.torn = false; w.mesh.visible = true; }); this.spires.forEach((s) => (s.done = false)); this.flags.forEach((f) => { f.got = false; f.mesh.visible = false; });
    const fc = this.fogCtx; fc.globalCompositeOperation = "source-over"; fc.fillStyle = "#0b0a08"; fc.fillRect(0, 0, this.fogCv.width, this.fogCv.height); this.revealAt(0, 118, 55);
    const P = this.P; P.dead = false; P.mode = "ground"; P.vy = 0; P.hidden = null; P.climb = null; P.vault = null; P.dive = null; P.lock = null; P.onGround = true; P.rollT = 0; this.sense = false; this.focus = 1; this.showMap = false; this.bolts.forEach((b) => this.scene.remove(b.m)); this.bolts = []; this.cur = null; this.markers = []; this.toasts = []; this.banner = null; this.mode = "menu";
    this.applyGear(); P.hp = clamp(save.hp || P.max, 1, P.max); this.syncFromSave(); this.spires.forEach((sp, i) => { if (save.spires[i]) for (const c of this.chests) if (Math.hypot(c.x - sp.x, c.z - sp.z) < 100) c.seen = true; });
  }
  checkpoint(msg?: string) { const s = this.save, P = this.P; s.pos = [P.x, Math.max(0.05, this.col.groundAt(P.x, P.z, 0.3, P.y + 0.5, 0.6)), P.z, P.yaw]; s.hp = P.hp; s.notor = Math.round(s.notor); if (msg) s.lastMilestone = msg; this.persist(); }
  checkpointAt(x: number, z: number, msg?: string) { const s = this.save; s.pos = [x, 0.05, z, this.P.yaw]; s.hp = this.P.hp; if (msg) s.lastMilestone = msg; this.persist(); this.cp = { x, z }; }
  persist() { const ok = writeSlot(this.slot, this.save); this.onSave(ok); }
  milestone(text) { this.emblem = 4; this.persist(); this.bus.emit("milestone", text); }
  // ---- contracts -------------------------------------------------------------------------------------------------------------------
  startContract(id, step = 0, silent) {
    const c = CONTRACTS[id]; if (!c) return; this.clearTemp(); this.cur = { id, step: 0 }; this.save.active = id; this.markers = []; this.courierT = 0; const s = this.save; s.side[id] = s.side[id] || { started: true };
    if (!silent) this.banner = { t: 4, title: c.name.toUpperCase(), sub: "NEW CONTRACT" };
    if (!silent) { const act = c.act || 1; if ((act === 2 && this.P.z > -150) || (act === 3 && this.P.z > -352)) { const z = act === 2 ? -120 : -356; Object.assign(this.P, { x: 0, z, y: 0.5, vx: 0, vz: 0, vy: 0, onGround: true, mode: "ground", hidden: null, climb: null }); this.toast("You travel north to the contract site"); } }
    const sp = this.spires; this.cur.step = step;
    if (id === "docks") {
      const cage = { x: 97, z: 124 }; this.cageB = new THREE.Mesh(new THREE.BoxGeometry(2.4, 2.4, 2.4), new THREE.MeshBasicMaterial({ color: "#c9a24a", wireframe: true })); this.cageB.position.set(cage.x, 1.3, cage.z); this.scene.add(this.cageB); (this.tempObjs = this.tempObjs || []).push(this.cageB);
      this.pia = this.tempN("informant", "pia", cage.x, cage.z, 0, { hp: 60, caged: true, name: "Pia Marlowe", yaw: 3 });
      for (const [dx, dz, y] of [[-3.5, -2, 0], [3.5, 2, 0], [0, 4.5, 0], [-6, 5, 0]]) this.tempG("watch", cage.x + dx, cage.z + dz, 0, { yaw: Math.random() * 6, route: dx > 0 ? [[cage.x + dx, cage.z + dz], [cage.x + dx - 3, cage.z + dz + 3], [cage.x + dx + 3, cage.z + dz - 1]] : null });
      const p = this.nearestPlot(98, 100); this.tempG("marks", (p.x0 + p.x1) / 2, (p.z0 + p.z1) / 2, p.h + 0.35, { yaw: 0 });
    }
    if (id === "clerk") {
      const loop = [[-24, -26], [24, -26], [26, 24], [-24, 26]], r = loop.map((p) => [p[0] * 0.9, p[1] * 0.9]);
      this.brenn = this.tempN("official", "brenn", -24, -26, 0, { hp: 30, route: r, spd: 1.45, name: "Ottavio Brenn" }); this.brenn.ledger = true;
      this.tempG("watch", -24, -28, 0, { escort: this.brenn, off: [-1.8, -1.2], route: r }); this.tempG("watch", -22, -28, 0, { escort: this.brenn, off: [1.8, -1.2], route: r });
    }
    if (id === "cassian") { this.bossArm = true; this.spawnBoss(); }
    if (id === "courier") { const r = [[36, -96], [36, 108], [-100, 108], [-100, 120]]; this.courier = this.tempN("informant", "courier", 36, -96, 0, { hp: 25, route: r, spd: 3.3, flee: true, loop: false, name: "Concordat Courier" }); this.courier.flag = "courier"; }
    if (id === "tax") { const r = [[18, 2], [24, 14], [12, 22], [-4, 12]]; this.tax = this.tempN("official", "tax", 18, 2, 0, { hp: 30, route: r, spd: 1.2, name: "Garrick Vell" }); this.tempG("watch", 16, 0, 0, { escort: this.tax, off: [-1.6, -1], route: r }); this.flags.forEach((f) => (f.got = false)); }
    if (id === "rooftop") { this.rr = { t: 0, on: false, n: 0 }; this.flags.forEach((f) => { f.got = false; f.mesh.visible = true; }); }
    if (["hollowgate", "warden", "beacons", "heirloom", "hunt", "ascent", "confessor", "archon", "bellrun"].includes(id)) startAct(this, id);
    this.setMarkers(); this.advanceIfDone();
  }
  async spawnBoss() { if (this.boss || this.bossLoading) return; this.bossLoading = true; const m = await this.bossP; if (!m || !this.cur || this.cur.id !== "cassian") return; const b = this.boss = new Boss(this, m, 75, 168, 1.15); this.guards.push(b); (this.temp = this.temp || []).push(b); this.tempG("watch", 72, 150, 1.15, { route: [[72, 150], [78, 150], [78, 160], [72, 160]] }); this.tempG("watch", 78, 146, 1.15, { yaw: 3 }); this.tempG("praet", 75, 158, 1.15, { yaw: 3.1 }); this.tempG("marks", 75, 172, 3.6, { yaw: 3.1 }); this.bus.emit("bossReady"); }
  summonDeck(b?: any) { if (b && b.opts && b.opts.arena && b.S.name !== "Magistrate Cassian Vane") return summonArchon(this); this.toast("Vane calls his guard!"); this.sound.boss(); for (const [x, z] of [[72, 160], [78, 162]]) { const gd = this.tempG("watch", x, z, 1.15, { yaw: 3 }); gd.state = "combat"; gd.aware = 1; } }
  stepText() { const c = this.cur && CONTRACTS[this.cur.id]; return c ? c.steps[Math.min(this.cur.step, c.steps.length - 1)] : null; }
  setStep(n: number, text?: string) { if (!this.cur) return; const c = CONTRACTS[this.cur.id]; this.cur.step = n; this.save.step = n; if (n >= c.steps.length) return this.completeContract(); this.banner = { t: 3, title: c.steps[n].toUpperCase(), sub: text || "OBJECTIVE" }; this.setMarkers(); this.checkpoint(c.name); this.milestone(c.name); }
  setMarkers() {
    const id = this.cur && this.cur.id, st = this.cur ? this.cur.step : 0, m = []; const sp = this.spires;
    if (id === "docks") { if (st === 0) m.push({ x: sp[0].x, z: sp[0].z, y: 0, label: "Dockwatch Spire" }); else if (st === 1 && this.pia) m.push({ x: this.pia.x, z: this.pia.z, y: 1, label: "Pia Marlowe" }); else if (st === 2) m.push({ x: -100, z: 122, y: 0.5, label: "Safe cart" }); }
    if (id === "clerk") { if (st === 0) m.push({ x: sp[1].x, z: sp[1].z, y: 0, label: "Millhouse Spire" }); else if (st === 1 && this.brenn) m.push({ x: this.brenn.x, z: this.brenn.z, y: 2, label: "Ottavio Brenn", live: this.brenn }); else if (st === 2 && this.brenn) m.push({ x: this.brenn.x, z: this.brenn.z, y: 0.5, label: "Take the ledger" }); else if (st === 3) m.push({ x: -100, z: 120, y: 0, label: "Leave the quarter" }); }
    if (id === "cassian") { if (st === 0) m.push({ x: sp[2].x, z: sp[2].z, y: 0, label: "Customs Spire" }); else if (st === 1) m.push({ x: 72, z: 146, y: 1, label: "The Cassian" }); else if (st === 2 && this.boss) m.push({ x: this.boss.x, z: this.boss.z, y: 3, label: "Magistrate Vane", live: this.boss }); }
    if (id === "courier") { if (this.courier && !this.courier.dead) m.push({ x: this.courier.x, z: this.courier.z, y: 2, label: "Courier", live: this.courier }); else if (this.courier) m.push({ x: this.courier.x, z: this.courier.z, y: 0.5, label: "Sealed orders" }); }
    if (id === "tax" && this.tax) m.push({ x: this.tax.x, z: this.tax.z, y: 2, label: "Garrick Vell", live: this.tax });
    if (id === "rooftop") for (const f of this.flags) if (!f.got) m.push({ x: f.x, z: f.z, y: f.y + 3, label: "Flag" });
    markersAct(this, id, st, m); this.markers = m;
  }
  advanceIfDone() { const id = this.cur && this.cur.id; if (!id) return; if ((id === "docks" && this.cur.step === 0 && this.spires[0].done) || (id === "clerk" && this.cur.step === 0 && this.spires[1].done) || (id === "cassian" && this.cur.step === 0 && this.spires[2].done)) this.setStep(1); advanceAct(this); }
  completeContract(failed?: any) {
    const c = CONTRACTS[this.cur.id], s = this.save; this.save.done[c.id] = true; s.gold += c.reward; s.active = null; this.cur.step = 99; this.markers = []; this.sound.win(); this.banner = { t: 5, title: "CONTRACT COMPLETE", sub: c.name.toUpperCase() + "  +" + c.reward + " florins" };
    const was = this.cur.id; this.cur = null; this.clearTemp(); this.boss = null; this.checkpoint("Contract complete: " + c.name); this.milestone(c.name); this.bus.emit("contractDone", was);
    if (!c.side) for (let a = 1; a <= 3; a++) if (ACT_LISTS[a - 1].includes(c.id) && ACT_LISTS[a - 1].every((k) => s.done[k])) this.bus.emit(c.id === "archon" ? "gameDone" : "actDone", a);
  }
  failContract(why) { if (!this.cur) return; this.banner = { t: 4, title: "CONTRACT FAILED", sub: why }; this.sound.fail(); const id = this.cur.id; this.save.active = null; this.cur = null; this.markers = []; this.clearTemp(); this.boss = null; this.bus.emit("contractFail", id); }
  updateContract(dt) {
    const c = this.cur, P = this.P; if (!c) return; const id = c.id, st = c.step, near = (o, r) => Math.hypot(P.x - o.x, P.z - o.z) < r;
    if (["hollowgate", "warden", "beacons", "heirloom", "hunt", "ascent", "confessor", "archon", "bellrun"].includes(id)) return updateAct(this, id, dt);
    if (id === "docks") { if (st === 1 && this.pia && this.pia.dead) return this.failContract("Pia Marlowe died."); if (st === 2 && this.pia) { if (this.pia.dead) return this.failContract("Pia Marlowe died."); for (const gd of this.guards) if (gd.state === "combat" && !gd.dead && Math.hypot(gd.x - this.pia.x, gd.z - this.pia.z) < 1.9) { this.pia.hp -= 9 * dt; if (this.pia.hp <= 0) { this.pia.dead = true; } } if (near({ x: -100, z: 122 }, 10) && Math.hypot(this.pia.x + 100, this.pia.z - 122) < 4.5) { this.pia.follow = false; this.setStep(3); } } }
    if (id === "clerk") { if (st === 1 && this.brenn && this.brenn.dead) { this.setStep(2, "Take the Ashen Ledger"); } if (st === 3) { const busy = this.guards.some((g) => !g.dead && (g.state === "combat" || g.state === "search")); this.quietT = busy ? 0 : this.quietT + dt; if (this.quietT > 6 && Math.hypot(P.x - this.brenn.x, P.z - this.brenn.z) > 40) this.setStep(4); } }
    if (id === "cassian") { if (st === 1 && P.x > 69 && P.x < 81 && P.z > 141 && P.y > 0.9) { this.setStep(2, "Magistrate Vane awaits"); if (this.boss) { this.boss.active = true; this.boss.state = "combat"; this.sound.boss(); this.bus.emit("bossFight"); this.bossT = 0; } } if (st === 2 && this.boss && this.boss.dead) { this.save.stats.vane = 1; this.setStep(3); } if (st === 2 && !this.boss) this.spawnBoss(); }
    if (id === "courier") { const cr = this.courier; if (cr && !cr.dead && cr.arrived) return this.failContract("The courier escaped."); if (cr && cr.dead && !cr.looted) this.markers = [{ x: cr.x, z: cr.z, y: 0.5, label: "Sealed orders" }]; if (cr && !cr.dead) { this.markers = [{ x: cr.x, z: cr.z, y: 2, label: "Courier" }]; } }
    if (id === "tax") { if (this.tax && this.tax.dead) { this.save.notor = 0; this.setStep(1); } if (this.tax && !this.tax.dead) this.markers = [{ x: this.tax.x, z: this.tax.z, y: 2, label: "Garrick Vell" }]; }
    if (id === "rooftop") { const r = this.rr; if (r.on) { r.t += dt; if (r.t > 90) return this.failContract("Out of time."); } for (const f of this.flags) if (!f.got && Math.hypot(P.x - f.x, P.z - f.z) < 1.6 && Math.abs(P.y - f.y) < 1.5) { f.got = true; f.mesh.visible = false; this.sound.pick(); r.on = true; r.n++; this.toast(`Flag ${r.n} / 5`); if (r.n >= 5) { this.completeContract(); this.flags.forEach((q) => (q.mesh.visible = false)); return; } this.setMarkers(); } }
  }
  // ---- progress feeds --------------------------------------------------------------------------------------------------------------------
  toast(t, dur = 2.6) { this.toasts.push({ t: dur, text: t }); if (this.toasts.length > 4) this.toasts.shift(); }
  addNotor(n) { const s = this.save; const was = s.notor; s.notor = clamp(s.notor + n, 0, 100); if (n > 0 && (was < 50 && s.notor >= 50)) this.toast("Notoriety 50%: guards are watching closely"); if (n > 0 && was < 80 && s.notor >= 80) this.toast("Notoriety 80%: reinforcements incoming"); }
  shake(a) { this.shakeA = Math.max(this.shakeA, a); }
  onAlert(src) {
    if (this.alertCool <= 0) { this.addNotor(8); this.alertCool = 15; this.save.stats.seen++; this.toast("SPOTTED"); this.sound.alert(); }
    for (const g of this.guards) if (g !== src && !g.dead && !g.isBoss && Math.hypot(g.x - src.x, g.z - src.z) < 26) g.alarm(this.P.x, this.P.z);
    for (const c of this.citizens) if (Math.hypot(c.x - src.x, c.z - src.z) < 22) c.panic = 5 + Math.random() * 3;
    for (const n of this.npcs) if (!n.dead && n.role !== "herald" && Math.hypot(n.x - src.x, n.z - src.z) < 22) n.panic = 5;
  }
  onKill(g, how) {
    const s = this.save, st = s.stats; if (g.role === "pia") return; if (g.role && !g.kind.startsWith("watch")) { if (g.role === "herald") { this.addNotor(30); } this.sound.thud(0.2); }
    else { st.kills++; if (how === "stealth" || how === "poison" || how === "air" || how === "ledge" || how === "hay" || how === "knife") st.silent++; }
    const seen = this.guards.some((o) => o !== g && !o.dead && o.seeing && o.aware > 0.3); if (seen && g.kind !== "boss" && !g.role) this.addNotor(6);
    huntKill(this, g, how); if (g.isBoss) { this.sound.win(); this.toast(g.S.name + " has fallen"); this.shake(1); }
  }
  slip() {
    const P = this.P; P.slipT = 1.3; P.slipCool = 12; P.limpT = 9; const dmg = 7 + ((Math.random() * 5) | 0); P.hp -= dmg; P.hurtT = 0.5; this.dmgFlash = 0.4; this.sound.vSlip(); this.shake(0.55);
    this.toast("You slipped on the wet stones: injured, you are limping"); this.guardsNear(14, (g) => g.hear(P.x, P.z, 0.03)); if (P.hp <= 0) this.die();
  }
  hurtPlayer(d, src) { const P = this.P; if (P.dead || P.iframes > 0) return; d *= 1 - (this.red || 0); P.hp -= d; P.hurtT = 0.5; if (d >= 20) { this.sound.vHurt(true); this.sound.thud(0.25); } else this.sound.hurt(); this.shake(0.35); this.dmgFlash = 0.5; if (P.hp <= 0) this.die(); }
  die() { const P = this.P; P.dead = true; P.hp = 0; this.save.stats.deaths++; this.mode = "dead"; this.sense = false; this.sound.vDie(); if (document.pointerLockElement) document.exitPointerLock(); this.bus.emit("dead"); }
  respawn() {
    const P = this.P, s = this.save; P.dead = false; P.hp = P.max; P.mode = "ground"; P.vy = 0; P.hidden = null; P.climb = null; P.vault = null; P.dive = null; this.mode = "play"; this.paused = false;
    const cp = s.pos; P.x = cp[0]; P.y = cp[1]; P.z = cp[2]; P.yaw = cp[3]; this.camYaw = cp[3];
    this.bolts.length = 0; for (const g of this.guards) { if (g.dead || g.isBoss) continue; g.aware = 0; g.state = g.route ? "patrol" : "idle"; g.atk = null; g.last = null; }
    if (this.cur) { const id = this.cur.id, st = this.cur.step; this.startContract(id, st, true); if (id === "cassian" && st >= 2) { this.cur.step = 1; } }
    s.notor = Math.max(0, s.notor - 25); this.toast("Synchronization restored");
  }
  // ---- input ------------------------------------------------------------------------------------------------------------------------------
  keyHandlers() {
    const el = this.renderer.domElement;
    const kd = (e) => {
      if (this.showMap && this.mode === "play") { const c = e.code, M = this.mapC || (this.mapC = [this.P.x, this.P.z]), st = 28 / (this.mapZ || 1); if (c === "KeyM" || c === "Escape") { this.showMap = false; this.paused = false; this.last = performance.now(); } else if (c === "Equal" || c === "NumpadAdd") this.mapZ = clamp((this.mapZ || 1) * 1.35, 1, 6); else if (c === "Minus" || c === "NumpadSubtract") this.mapZ = clamp((this.mapZ || 1) / 1.35, 1, 6); else if (c === "ArrowLeft" || c === "KeyA") M[0] -= st; else if (c === "ArrowRight" || c === "KeyD") M[0] += st; else if (c === "ArrowUp" || c === "KeyW") M[1] -= st; else if (c === "ArrowDown" || c === "KeyS") M[1] += st; else if (c === "KeyC") { M[0] = this.P.x; M[1] = this.P.z; } if (c.startsWith("Arrow")) e.preventDefault(); return; }
      if (this.mode !== "play" || this.paused) return; const c = e.code; if (["Tab", "Space", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"].includes(c)) e.preventDefault(); if (e.repeat) return; this.keys[c] = true; this.sound.start();
      if (c === "ShiftLeft" || c === "ShiftRight") this.keys.Shift = true;
      if (c === "Space") this.pressJump(); else if (c === "KeyE") this.interact(); else if (c === "KeyV") this.toggleSense(); else if (c === "KeyQ") this.smoke(); else if (c === "KeyR") this.knife(); else if (c === "KeyH") this.heal(); else if (c === "KeyF") this.dart(); else if (c === "Tab") this.lockOn(); else if (c === "KeyC") { this.P.crouch = !this.P.crouch; } else if (c === "KeyM") { this.showMap = true; this.paused = true; this.keys = {}; this.mapZ = 1; this.mapC = [MAP.x0 + MAP.w / 2, MAP.z0 + MAP.h / 2]; }
    };
    const ku = (e) => { this.keys[e.code] = false; if (e.code === "ShiftLeft" || e.code === "ShiftRight") this.keys.Shift = this.keys.ShiftLeft || this.keys.ShiftRight || false; };
    const mm = (e) => { if (document.pointerLockElement !== el || this.mode !== "play" || this.paused) return; this.camYaw -= e.movementX * 0.0022 * this.sens; this.camPitch = clamp(this.camPitch + e.movementY * 0.0020 * this.sens, -0.45, 1.2); };
    const md = (e) => { if (this.mode !== "play" || this.paused) return; this.sound.start(); if (document.pointerLockElement !== el && !this.noLock) { try { el.requestPointerLock(); } catch {} } if (e.button === 0) this.attack(); else if (e.button === 2) this.parry(); else if (e.button === 1) { e.preventDefault(); this.lockOn(); } };
    const pl = () => { if (document.pointerLockElement !== el && this.mode === "play" && !this.paused && !this.noLock) { this.bus.emit("pause"); } };
    const cm = (e) => e.preventDefault(); const rs = () => this.resize(); const vis = () => { if (document.hidden && this.mode === "play") this.bus.emit("pause"); };
    window.addEventListener("keydown", kd); window.addEventListener("keyup", ku); document.addEventListener("mousemove", mm); el.addEventListener("mousedown", md); el.addEventListener("contextmenu", cm); document.addEventListener("pointerlockchange", pl); window.addEventListener("resize", rs); document.addEventListener("visibilitychange", vis); window.addEventListener("blur", () => { this.keys = {}; });
    this.dispose_.push(() => { window.removeEventListener("keydown", kd); window.removeEventListener("keyup", ku); document.removeEventListener("mousemove", mm); el.removeEventListener("mousedown", md); el.removeEventListener("contextmenu", cm); document.removeEventListener("pointerlockchange", pl); window.removeEventListener("resize", rs); document.removeEventListener("visibilitychange", vis); });
  }
  resize() { const w = this.mount.clientWidth || 1280, h = this.mount.clientHeight || 720; this.renderer.setSize(w, h, false); const pr = Math.min(window.devicePixelRatio || 1, 1.5); this.hudCanvas.width = Math.round(w * pr); this.hudCanvas.height = Math.round(h * pr); this.hudPr = pr; this.camera.aspect = w / h; this.camera.updateProjectionMatrix(); }
  dispose() { this.unityPort?.close(); cancelAnimationFrame(this.raf); this.dead = true; this.dispose_.forEach((f) => f()); try { if (document.pointerLockElement) document.exitPointerLock(); } catch {} this.sound.dispose(); try { this.renderer.dispose(); this.renderer.domElement.remove(); this.hudCanvas.remove(); } catch {} }
  begin() { this.mode = "play"; this.paused = false; this.sound.start(); this.last = performance.now(); try { this.renderer.domElement.focus(); } catch {} }
  setPaused(p) { this.paused = p; if (p) { this.keys = {}; try { if (document.pointerLockElement) document.exitPointerLock(); } catch {} } else { this.last = performance.now(); try { this.renderer.domElement.focus(); } catch {} } }
  // ---- player actions ---------------------------------------------------------------------------------------------------------------------------------
  inCombat() { return this.guards.some((g) => !g.dead && g.state === "combat" && Math.hypot(g.x - this.P.x, g.z - this.P.z) < 11); }
  pressJump() {
    const P = this.P; if (P.dead || P.rollT > 0) return;
    if (P.hidden) { this.exitHide(); return; }
    if (P.mode === "ground" && this.inCombat() && P.onGround) { this.dodge(); return; }
    this.jumpReq = true; // the parkour core handles jumping, wall leaps and the Spire Dive
  }
  dodge() { const P = this.P, f = this.camYaw, ix = keyAxis(this.keys, "KeyW", "KeyS"), iz = keyAxis(this.keys, "KeyD", "KeyA"); let dx = Math.sin(f) * ix - Math.cos(f) * iz, dz = Math.cos(f) * ix + Math.sin(f) * iz; if (!ix && !iz) { dx = -Math.sin(P.yaw); dz = -Math.cos(P.yaw); } const l = Math.hypot(dx, dz) || 1; P.rollX = (dx / l) * 8.2; P.rollZ = (dz / l) * 8.2; P.rollT = 0.42; P.iframes = 0.38; P.crouch = false; this.sound.burst(0.2, 900, 0.5, 0.1, 0, "lowpass"); }
  nearestHay(x, z, r) { let b = null, bd = r; for (const h of this.hay) { const d = Math.hypot(h.x - x, h.z - z); if (d < bd) { bd = d; b = h; } } return b; }
  exitHide() { const P = this.P; if (!P.hidden) return; P.hidden = null; P.hideT = 0; this.sound.hay(); }
  toggleSense() { if (this.P.dead) return; if (this.sense) { this.sense = false; this.sound.chrono(false); } else if (this.focus > 0.15) { this.sense = true; this.sound.chrono(true); } }
  lockOn() { const P = this.P; if (P.lock) { P.lock = null; return; } let best = null, bd = 28; for (const g of this.guards) { if (g.dead || (g.isBoss && !g.active)) continue; const d = Math.hypot(g.x - P.x, g.z - P.z); const a = Math.abs(wrapPi(Math.atan2(g.x - P.x, g.z - P.z) - this.camYaw)); if (d < bd && a < 1.2 && (g.state === "combat" || g.isBoss || d < 12)) { bd = d; best = g; } } P.lock = best; }
  smoke() { const s = this.save; if (s.inv.smoke <= 0 || this.P.dead) return this.toast("No smoke bombs"); s.inv.smoke--; this.sound.smoke(); const P = this.P; const z = { x: P.x + Math.sin(P.yaw) * 0.6, z: P.z + Math.cos(P.yaw) * 0.6, y: P.y, t: 7.5, r: 4.4, puffs: [] }; for (let i = 0; i < 12; i++) { const sp = new THREE.Sprite(this.smokeMat()); sp.position.set(z.x + (Math.random() - 0.5) * 3, z.y + 0.6 + Math.random() * 1.8, z.z + (Math.random() - 0.5) * 3); sp.scale.setScalar(2.4 + Math.random() * 2); sp.userData.s = sp.scale.x; this.scene.add(sp); z.puffs.push(sp); } this.smokes.push(z); for (const g of this.guards) if (!g.dead && !g.isBoss && Math.hypot(g.x - z.x, g.z - z.z) < z.r) { g.stunFor(1.4); g.counterable = false; g.aware = Math.min(g.aware, 0.3); g.state = "search"; g.searchT = 6; } }
  smokeMat() { if (!this._sm) { const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d"), gr = x.createRadialGradient(32, 32, 4, 32, 32, 32); gr.addColorStop(0, "rgba(220,215,205,0.75)"); gr.addColorStop(1, "rgba(220,215,205,0)"); x.fillStyle = gr; x.fillRect(0, 0, 64, 64); this._sm = new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }); } return this._sm.clone(); }
  heal() { const s = this.save, P = this.P; if (s.inv.med <= 0) return this.toast("No medicine"); if (P.hp >= P.max - 1) return this.toast("Already healthy"); s.inv.med--; P.limpT = 0; P.hp = Math.min(P.max, P.hp + 55); this.sound.tone(520, 0.4, "triangle", 0.12, 0, 1.6); this.toast("+55 health"); this.usedMed = true; }
  aimTarget(maxD, cone) { const P = this.P; if (P.lock && !P.lock.dead) return P.lock; let best = null, bs = 1e9; for (const g of this.guards) { if (g.dead || (g.isBoss && !g.active)) continue; const dx = g.x - P.x, dz = g.z - P.z, d = Math.hypot(dx, dz); if (d > maxD) continue; const a = Math.abs(wrapPi(Math.atan2(dx, dz) - this.camYaw)); if (a > cone) continue; if (this.col.blocked(P.x, P.y + 1.3, P.z, g.x, g.y + 1.2, g.z)) continue; const sc = a * 20 + d; if (sc < bs) { bs = sc; best = g; } } return best; }
  knife() { const s = this.save, P = this.P; if (P.dead) return; if (s.inv.knives <= 0) return this.toast("No throwing knives"); s.inv.knives--; const t = this.aimTarget(30, 0.28); this.sound.throwk(); P.atkT = 0; P.atkType = 1; const ax = P.x, ay = P.y + 1.3, az = P.z; if (t) { this.lineFx(ax, ay, az, t.x, t.y + 1.3, t.z, "#dfe6ee"); const unaware = t.aware < 0.75 && t.state !== "combat"; if (t.isBoss) t.hurt(26, "knife"); else if (unaware && !t.armored) t.kill("knife"); else t.hurt(unaware ? 80 : 36, "knife"); } else this.lineFx(ax, ay, az, ax + Math.sin(this.camYaw) * 18, ay, az + Math.cos(this.camYaw) * 18, "#dfe6ee"); }
  dart() { const s = this.save, P = this.P; if (P.dead) return; if (s.inv.dart <= 0) return this.toast("No poison darts"); const t = this.aimTarget(24, 0.25); if (!t || t.isBoss) return this.toast(t ? "Vane is immune" : "No target"); s.inv.dart--; this.sound.throwk(); P.atkT = 0; P.atkType = 1; this.lineFx(P.x, P.y + 1.3, P.z, t.x, t.y + 1.3, t.z, "#7bff9a"); if (t.armored && t.hp > 90) t.hp -= 30; t.poison = 3.2; t.aware = Math.min(t.aware, 0.5); t.state = "patrol"; t.atk = null; t.last = null; this.toast("Poisoned: silent in 3 seconds"); }
  lineFx(ax, ay, az, bx, by, bz, color) { const g = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(ax, ay, az), new THREE.Vector3(bx, by, bz)]); const l = new THREE.Line(g, new THREE.LineBasicMaterial({ color, transparent: true })); this.scene.add(l); this.fx.push({ o: l, t: 0.18 }); }
  parry() { const P = this.P; if (P.dead || P.parryT > 0 || P.atkT >= 0 || P.mode !== "ground") return; P.parryT = gearStat(this.save, "rapier").par; P.parryCool = 0.2; }
  enemyStrike(src, dmg, inReach, kind) {
    const P = this.P; if (!inReach || P.dead) return; if (P.iframes > 0) { this.toast("Dodged"); return; }
    const dx = src.x - P.x, dz = src.z - P.z, front = Math.abs(wrapPi(Math.atan2(dx, dz) - P.yaw)) < 1.4;
    if (P.parryT > 0 && front && Math.hypot(dx, dz) < 4.6) { src.stunFor(kind === "boss" ? 2.0 : 1.7); this.sound.clash(); this.save.stats.parries++; this.toast("PARRY: counter now"); this.focus = Math.min(1, this.focus + 0.25); P.parryT = 0; this.shake(0.25); return; }
    this.hurtPlayer(dmg, src);
  }
  fireBolt(src) { const P = this.P; this.sound.bolt(); const sx = src.x, sy = src.y + 1.5, sz = src.z, lead = 0.25, tx = P.x + P.vx * lead, tz = P.z + P.vz * lead, ty = P.y + 1.1; const d = Math.hypot(tx - sx, ty - sy, tz - sz) || 1; const m = new THREE.Mesh(new THREE.SphereGeometry(0.1, 6, 5), new THREE.MeshBasicMaterial({ color: "#ffd24a" })); m.position.set(sx, sy, sz); this.scene.add(m); this.bolts.push({ m, vx: ((tx - sx) / d) * 36, vy: ((ty - sy) / d) * 36, vz: ((tz - sz) / d) * 36, life: 2 }); }
  facingGuard(g, tol = 1.2) { return Math.abs(wrapPi(Math.atan2(this.P.x - g.x, this.P.z - g.z) - g.yaw)) < tol; }
  guardsNear(r: number, fn: (g: any, d?: number) => void) { const P = this.P; for (const g of this.guards) { if (g.dead || (g.isBoss && !g.active)) continue; const d = Math.hypot(g.x - P.x, g.z - P.z); if (d < r) fn(g, d); } }
  takedown(g, how, noise) { const P = this.P, stl = gearStat(this.save, "stiletto"); P.atkT = 0; P.atkType = 1; P.parryT = 0; this.sound.stab(); const ang = Math.atan2(g.x - P.x, g.z - P.z); P.yaw = ang; if (how === "stealth" || how === "ledge") { P.x += (g.x - Math.sin(ang) * 0.9 - P.x) * 0.8; P.z += (g.z - Math.cos(ang) * 0.9 - P.z) * 0.8; }
    if (g.armored && !(g.stun > 0) && how !== "hay" && how !== "air") { g.hurt(70 * stl.dmg, how); this.toast("Armor: break his guard first"); } else if (g.isBoss) g.hurt(30 * stl.dmg, how); else g.kill(how);
    if (noise) this.guardsNear(noise, (o) => { if (o !== g) o.hear(P.x, P.z, 0.55); }); }
  attack() {
    const P = this.P, stl = gearStat(this.save, "stiletto"), rap = gearStat(this.save, "rapier"); if (P.dead || P.atkT >= 0 || P.vault || P.rollT > 0 || P.mode === "dive") return;
    // 1) counter-kill any stunned enemy in front
    let tgt = null, td = 3; this.guardsNear(3.2, (g, d) => { if (g.counterable && g.stun > 0 && d < td && Math.abs(wrapPi(Math.atan2(g.x - P.x, g.z - P.z) - P.yaw)) < 1.5) { tgt = g; td = d; } });
    if (tgt) { P.atkT = 0; P.atkType = 0; P.yaw = Math.atan2(tgt.x - P.x, tgt.z - P.z); this.sound.clash(); this.sound.stab(); if (tgt.isBoss) tgt.hurt(95 * rap.dmg, "counter"); else if (tgt.armored && this.save.gear.rapier < 2) tgt.hurt(100, "counter"); else tgt.kill("counter"); this.shake(0.3); this.toast("COUNTER"); return; }
    const reach = stl.reach;
    // 2) hay ambush
    if (P.hidden) { let b = null; this.guardsNear(2.8, (g, d) => { if (!b && !g.isBoss) b = g; }); if (b) { this.takedown(b, "hay", 0); this.exitHide(); return; } }
    // 3) aerial
    if (P.mode === "air" && P.vy < 0) { let b = null; this.guardsNear(3.2, (g, d) => { if (!b && !g.isBoss && P.y - g.y > 1.6 && P.y - g.y < 16 && g.aware < 0.95) b = g; }); if (b) { P.x = b.x; P.z = b.z; P.y = b.y + 0.2; P.vy = 0; P.mode = "ground"; P.onGround = true; this.takedown(b, "air", 0); this.toast("Aerial assassination"); return; } }
    // 4) ledge pull
    if (P.mode === "climb") { let b = null; this.guardsNear(2.8, (g) => { if (!b && !g.isBoss && Math.abs(g.y + 1 - P.y) < 3 && g.aware < 0.8) b = g; }); if (b) { this.takedown(b, "ledge", 0); this.toast("Ledge assassination"); return; } return; }
    // 5) ground stealth (low profile when slow, high profile when sprinting)
    let sb = null, sd = reach + 0.2; this.guardsNear(reach + 1.2, (g, d) => { if (g.isBoss || g.dead) return; const unaware = g.state !== "combat" && g.aware < 0.8 && !(g.stun > 0); if (unaware && !this.facingGuard(g, 1.25) && d < sd && Math.abs(g.y - P.y) < 1.5) { sd = d; sb = g; } });
    if (sb) { const hi = P.sprint; this.takedown(sb, "stealth", hi ? 10 : 0); this.toast(hi ? "High-profile takedown" : "Low-profile takedown"); return; }
    // 6) open combat strike
    P.atkT = 0; P.atkType = 0; this.sound.slash(); P.parryT = 0; const dmg = 20 * stl.dmg * (1 + (rap.dmg - 1) * 0.5); P.pendingHit = { t: 0.16, dmg };
    let lockT = P.lock && !P.lock.dead ? P.lock : null; if (lockT) P.yaw = Math.atan2(lockT.x - P.x, lockT.z - P.z);
  }
  resolveHit() { const P = this.P, ph = P.pendingHit; P.pendingHit = null; let hit = false; this.guardsNear(2.7, (g, d) => { const a = Math.abs(wrapPi(Math.atan2(g.x - P.x, g.z - P.z) - P.yaw)); if (a < 1.1 && Math.abs(g.y - P.y) < 2) { const unaware = g.state !== "combat" && g.aware < 0.8; hit = true; this.sound.stab(); if (g.armored && !(g.stun > 0) && !g.isBoss) g.hurt(ph.dmg * 0.55, "melee"); else g.hurt(ph.dmg * (unaware ? 3 : 1), "melee"); this.shake(0.12); } }); for (const n of this.npcs) if (!n.dead && n.role !== "pia" && Math.hypot(n.x - P.x, n.z - P.z) < 2.3 && Math.abs(wrapPi(Math.atan2(n.x - P.x, n.z - P.z) - P.yaw)) < 1.3) { n.hurt(ph.dmg * 3); hit = true; this.sound.stab(); if (n.dead) this.toast(n.name + " is dead"); } if (!hit) P.atkT = Math.max(P.atkT, 0.05); }
  kick() { const P = this.P; if (P.kickT > 0 || P.dead || P.mode !== "ground") return false; let b = null, bd = 2.6; this.guardsNear(2.8, (g, d) => { if (d < bd && Math.abs(wrapPi(Math.atan2(g.x - P.x, g.z - P.z) - P.yaw)) < 1.2) { bd = d; b = g; } }); if (!b) return false; P.kickT = 0.5; P.yaw = Math.atan2(b.x - P.x, b.z - P.z); this.sound.thud(0.35); if (b.isBoss) { if (b.atk && b.atk.type === "swing" && b.atk.t > 0.78) b.stunFor(1.2); else this.toast("Vane shrugs off the kick"); } else { b.stunFor(2.1); b.hurt(8, "kick"); this.toast("Guard broken"); } return true; }
  interact() {
    const P = this.P; if (P.dead) return; const s = this.save, near = (o, r) => Math.hypot(P.x - o.x, P.z - o.z) < r;
    if (P.hidden && P.hidden.hide) return this.exitHide();
    // spire synchronize
    for (const sp of this.spires) if (!sp.done && P.y > sp.h - 0.5 && Math.hypot(P.x - sp.x, P.z - sp.z) < 4.2) { sp.done = true; s.spires[sp.id] = true; this.revealAt(sp.x, sp.z, 100); this.sound.sync(); this.emblem = 4.5; this.banner = { t: 4.5, title: "BELL TOWER SYNCHRONIZED", sub: sp.name.toUpperCase() }; this.vp = { t: 0, dur: 4.2, x: sp.x, y: sp.y, z: sp.z, a0: this.camYaw }; P.crouch = false; this.camShake = 0; for (const c of this.chests) if (Math.hypot(c.x - sp.x, c.z - sp.z) < 100) c.seen = true; this.checkpointAt(this.hayFor(sp).x, this.hayFor(sp).z, sp.name); this.advanceIfDone(); this.setMarkers(); this.bus.emit("spire", sp.id); return; }
    // free informant
    if (this.pia && !this.pia.dead && this.pia.caged && near(this.pia, 3)) { this.pia.caged = false; this.pia.follow = true; this.sound.pick(); this.toast("Pia: 'Keep moving, I'll follow.'"); if (this.cageB) this.cageB.visible = false; this.setStep(2); return; }
    // loot bodies for plot items
    if (this.brenn && this.brenn.dead && !this.brenn.looted && near(this.brenn, 2.6)) { this.brenn.looted = true; s.stats.ledgers++; this.sound.pick(); this.toast("You take the Ashen Ledger"); this.setStep(3); return; }
    if (this.courier && this.courier.dead && !this.courier.looted && near(this.courier, 2.6)) { this.courier.looted = true; this.sound.pick(); this.toast("Sealed Concordat orders recovered"); this.completeContract(); return; }
    if (interactAct(this)) return;
    // chests
    for (const [i, c] of this.chests.entries()) if (!c.got && Math.hypot(P.x - c.x, P.z - c.z) < 2.2 && Math.abs(P.y - c.y) < 2) { c.got = true; c.mesh.visible = false; s.chests.push(i); s.gold += c.v; this.sound.chest(); this.toast(`Chest: +${c.v} florins`); if (s.inv.knives < this.cap && Math.random() < 0.6) { s.inv.knives++; this.toast("+1 throwing knife"); } this.persist(); return; }
    for (const w of this.posters) if (!w.torn && Math.hypot(P.x - w.x, P.z - w.z) < 2.6) { w.torn = true; w.mesh.visible = false; s.stats.posters++; this.addNotor(-12); this.sound.burst(0.2, 3500, 1, 0.14); this.toast("Wanted poster torn down"); return; }
    for (const h of this.heralds) if (!h.dead && near(h, 2.8)) { if (s.notor <= 0) return this.toast("No one is looking for you"); if (s.gold < 120) return this.toast("A bribe costs 120 florins"); s.gold -= 120; this.addNotor(-25); this.sound.chest(); this.toast("The herald forgets your face: -25% Notoriety"); return; }
    // hide in cart
    for (const h of this.hay) if (h.hide && near(h, h.r + 0.8) && P.mode === "ground") { P.hidden = h; P.x = h.x; P.z = h.z; P.hideT = 0; this.sound.hay(); this.toast("Hidden. Press E or Space to leave."); return; }
    if (this.safehouse && near(this.safehouse, 6)) { this.bus.emit("forge"); return; }
    this.kick();
  }
  hayFor(sp) { return this.hay.find((h) => h.tower === sp.id) || { x: sp.x + 6, z: sp.z }; }
  prompt() {
    const P = this.P, s = this.save, near = (o, r) => Math.hypot(P.x - o.x, P.z - o.z) < r; if (P.dead || P.mode === "dive") return "";
    if (P.hidden && P.hidden.hide) return "[E] Leave hiding   [LMB] Ambush a nearby guard";
    for (const sp of this.spires) if (!sp.done && P.y > sp.h - 0.5 && Math.hypot(P.x - sp.x, P.z - sp.z) < 4.2) return "[E] Synchronize the Bell Tower";
    if (this.pia && this.pia.caged && !this.pia.dead && near(this.pia, 3)) return "[E] Free Pia Marlowe";
    if (this.brenn && this.brenn.dead && !this.brenn.looted && near(this.brenn, 2.6)) return "[E] Take the Ashen Ledger";
    if (this.courier && this.courier.dead && !this.courier.looted && near(this.courier, 2.6)) return "[E] Take the sealed orders";
    { const ap = promptAct(this); if (ap) return ap; }
    for (const c of this.chests) if (!c.got && Math.hypot(P.x - c.x, P.z - c.z) < 2.2 && Math.abs(P.y - c.y) < 2) return "[E] Open chest";
    for (const w of this.posters) if (!w.torn && Math.hypot(P.x - w.x, P.z - w.z) < 2.6) return "[E] Tear down wanted poster";
    for (const h of this.heralds) if (!h.dead && near(h, 2.8)) return s.notor > 0 ? "[E] Bribe the herald (120 florins)" : "";
    for (const h of this.hay) if (h.hide && near(h, h.r + 0.8) && P.mode === "ground" && !P.hidden) return "[E] Hide in the hay cart";
    if (this.safehouse && near(this.safehouse, 6) && !this.guards.some((g) => g.state === "combat")) return "[E] Order forge and safehouse";
    if (P.mode === "ground" && P.y > 20 && this.nearestHay(P.x, P.z, 55)) return "[Shift+Space] Spire Dive";
    let k: any = false; this.guardsNear(2.6, (g) => { if (g.counterable && g.stun > 0) k = "[LMB] Counter-kill"; }); if (k) return k;
    this.guardsNear(2.8, (g) => { if (!k && g.state === "combat" && !g.dead && !g.isBoss) k = "[E] Guard-break kick"; }); return k || "";
  }
  // ---- main loop ----------------------------------------------------------------------------------------------------------------------------------------------
  loop(now) {
    if (this.dead) return; if(!this.unityPort)this.raf = requestAnimationFrame(this.loop); let dt = Math.min(0.05, (now - this.last) / 1000); this.last = now; this.fpsA += (1 / Math.max(dt, 0.001) - this.fpsA) * 0.05; this.stats.fps = this.fpsA;
    try { if (this.mode === "play" && !this.paused) this.update(dt); else if (this.mode === "menu") this.menuCam(dt); this.render(dt); } catch (e) { console.error(e); this.err = e; }
  }
  menuCam(dt) { this.time += dt; if ((this._fxT = (this._fxT || 0) + dt) > 0.7) { this._fxT = 0; fixUV(this.scene); } const a = this.time * 0.07; this.camera.position.set(Math.sin(a) * 38, 22, 105 + Math.cos(a) * 14); this.camera.lookAt(0, 6, 128); this.rig.visible = false; this.crowd.update(this.time); }
  update(dt) {
    const P = this.P, s = this.save; this.time += dt; s.playtime += dt; if ((this._fxT = (this._fxT || 0) + dt) > 0.7) { this._fxT = 0; fixUV(this.scene); } this.rig.visible = true; this.alertCool -= dt;
    const slow = this.sense ? 0.42 : 1, gdt = dt * slow;
    if (this.sense) { this.focus -= dt * 0.17; if (this.focus <= 0) { this.focus = 0; this.sense = false; this.sound.chrono(false); } } else this.focus = Math.min(1, this.focus + dt * 0.14);
    if (this.vp) { this.vp.t += dt; if (this.vp.t >= this.vp.dur || P.dead) { this.camYaw = this.vp.a0; this.vp = null; } } else this.updatePlayer(dt); this.updateGuards(gdt); this.updateWorld(gdt); this.updateContract(dt); this.updateStatus(dt); this.placeCamera(dt); this.fxUpdate(dt);
    let tense = 0, n = 0; for (const g of this.guards) { if (g.dead) continue; if (g.state === "combat") tense = 1; else if (g.state === "search" || g.state === "sus") tense = Math.max(tense, 0.4); } this.tens = tense; this.sound.update(dt, tense, clamp((P.z - 100) / 30, 0, 1), P.hp / P.max); this.lastPrompt = this.prompt();
    if (s.notor >= 70) { this.reinforceT -= dt; if (this.reinforceT <= 0) { this.reinforceT = 28; const live = this.guards.filter((g) => !g.dead && g.reinf).length; if (live < 4) { const a = this.R() * 6.28, g = this.addGuard("watch", (P.x > 176 ? clamp(P.x + Math.cos(a) * 40, 190, 340) : clamp(P.x + Math.cos(a) * 40, P.z < -180 ? -128 : -125, P.z < -180 ? 128 : 125)), (P.x > 176 ? clamp(P.z + Math.sin(a) * 40, -345, -200) : P.z < -360 ? clamp(P.z + Math.sin(a) * 40, -592, -374) : P.z < -180 ? clamp(P.z + Math.sin(a) * 40, -345, -190) : clamp(P.z + Math.sin(a) * 40, -125, 110)), 0, { yaw: a + 3 }); g.reinf = true; g.alarm(P.x, P.z); } } }
    for (let i = this.toasts.length - 1; i >= 0; i--) { this.toasts[i].t -= dt; if (this.toasts[i].t <= 0) this.toasts.splice(i, 1); } if (this.banner) { this.banner.t -= dt; if (this.banner.t <= 0) this.banner = null; } this.emblem = Math.max(0, this.emblem - dt); this.dmgFlash = Math.max(0, (this.dmgFlash || 0) - dt);
    this.shakeA = Math.max(0, this.shakeA - dt * 1.6); this.autoT = (this.autoT || 0) + dt; if (this.autoT > 90) { this.autoT = 0; if (!this.guards.some((g) => g.state === "combat")) { this.checkpoint(); } }
  }
  updatePlayer(dt) {
    const P = this.P, k = this.keys; const sub = Math.ceil(dt / 0.02); const sdt = dt / sub;
    P.parryT = Math.max(0, P.parryT - dt); P.iframes = Math.max(0, P.iframes - dt); P.hurtT = Math.max(0, P.hurtT - dt); P.limpT = Math.max(0, (P.limpT || 0) - dt); P.slipCool = Math.max(0, (P.slipCool || 0) - dt); P.kickT = Math.max(0, P.kickT - dt);
    if (P.atkT >= 0) { P.atkT += dt / 0.45; if (P.pendingHit) { P.pendingHit.t -= dt; if (P.pendingHit.t <= 0) this.resolveHit(); } if (P.atkT >= 1) { P.atkT = -1; P.pendingHit = null; } }
    for (let i = 0; i < sub; i++) this.stepPlayer(sdt);
  }
  stepPlayer(dt) {
    const P = this.P, k = this.keys, R = 0.36; if (P.dead) return;
    const ix = keyAxis(k, "KeyW", "KeyS") + keyAxis(k, "ArrowUp", "ArrowDown"), iz = keyAxis(k, "KeyD", "KeyA") + keyAxis(k, "ArrowRight", "ArrowLeft"); const f = this.camYaw;
    const ml = Math.hypot(ix, iz), moving = ml > 0.1; P.sprint = !!k.Shift && moving && !P.crouch && P.mode !== "climb";
    // hidden in a cart / hay
    if (P.hidden) { P.hideT += dt; P.vx = P.vz = 0; if (P.hidden.hide) { if (moving && P.hideT > 0.35) this.exitHide(); } else if (P.hideT > 0.7) this.exitHide(); return; }
    // roll
    if (P.rollT > 0) { P.rollT -= dt; this.moveCollide(P.rollX * dt, P.rollZ * dt, R); P.vx = P.rollX; P.vz = P.rollZ; const gh = this.groundH(P); if (P.y <= gh + 0.05 || P.onGround) { P.y = gh; } else P.vy -= 26 * dt, P.y = Math.max(gh, P.y + P.vy * dt); return; }
    if (P.y < -3) { this.drown(); return; }
    // slipping on wet stone: no control, slide, lie there, get up
    if (P.slipT > 0) { P.slipT -= dt; this.moveCollide(P.vx * dt, P.vz * dt, R); const dk = Math.max(0, 1 - 2.4 * dt); P.vx *= dk; P.vz *= dk; P.y = this.groundH(P); P.vy = 0; P.mode = "ground"; P.onGround = true; P.speedN = 0; P.sprint = false; return; }
    // ---- movement: ParkourAndStealthCore (engine/parkour.ts) ----
    const pk = this.pk, prev = P.mode, ox = P.x, oz = P.z;
    pk.pos.set(P.x, P.y, P.z); pk.vel.set(P.vx, P.vy, P.vz); pk.yaw = P.yaw;
    pk.state = P.mode === "climb" ? "CLIMB" : P.mode === "air" ? "AIR" : P.mode === "dive" ? "SPIRE_DIVE" : P.sprint ? "SPRINT" : "WALK";
    const lockOn = P.lock && !P.lock.dead; if (P.lock && P.lock.dead) P.lock = null;
    const lockYaw = lockOn ? Math.atan2(P.lock.x - P.x, P.lock.z - P.z) : undefined;
    const jump = this.jumpReq; this.jumpReq = false;
    const hz = P.mode === "ground" && P.y > 20 ? this.nearestHay(P.x, P.z, 55) : null; pk.diveTarget = hz ? { x: hz.x, z: hz.z } : null;
    const still = !!this.sprintLock;
    const drop = P.mode === "climb" && !!k.KeyC; if (drop) k.KeyC = false;
    const res = pk.step(dt, { fwd: still ? 0 : ix, right: still ? 0 : -iz, sprint: !!k.Shift, jump, drop, crouch: P.crouch, lockYaw }, f, this.boxesNear(), []);
    P.x = pk.pos.x; P.y = pk.pos.y; P.z = pk.pos.z; P.vx = pk.vel.x; P.vy = pk.vel.y; P.yaw = pk.yaw;
    const st = pk.state; P.mode = st === "CLIMB" ? "climb" : st === "AIR" ? "air" : st === "SPIRE_DIVE" ? "dive" : "ground"; P.onGround = P.mode === "ground" || st === "HIDING";
    if (P.limpT > 0 && P.mode === "ground") { P.x = ox + (P.x - ox) * 0.68; P.z = oz + (P.z - oz) * 0.68; P.vx *= 0.68; P.vz *= 0.68; }
    // sprinting hard round a sharp corner on wet cobbles can send you down
    const yr = Math.abs(wrapPi(P.yaw - (this.slipYaw ?? P.yaw))) / Math.max(dt, 0.001); this.slipYaw = P.yaw;
    if (P.mode === "ground" && prev === "ground" && P.sprint && Math.hypot(P.vx, P.vz) > 8.5 && yr > 6 && (P.slipCool || 0) <= 0 && !P.hidden && !P.lock && Math.random() < 0.1) { this.slip(); return; }
    P.climbN = P.mode === "climb" ? ix : 0; P.climb = null;
    if (P.mode === "ground" || P.mode === "climb") P.peak = P.y; else P.peak = Math.max(P.peak, P.y);
    if (res.startedDive) { this.sound.burst(0.5, 1500, 0.4, 0.12, 0, "lowpass"); this.sound.voice({ f0: 150, f1: 240, dur: 0.7, vow: "ah", g: 0.2, vib: 0.02 }); this.toast("Spire Dive!"); this.save.stats.dives++; }
    if (prev === "climb" && P.mode === "ground" && jump === false) { this.sound.step(true); this.sound.vEffort(); }
    if (jump && P.mode === "air" && prev === "ground") { this.sound.step(true); this.sound.vJump(); }
    if (res.hay) { const h = res.hay.ref; P.mode = "ground"; P.onGround = true; P.vx = P.vz = P.vy = 0; P.hidden = h; P.hideT = 0; this.sound.hay(); this.shake(0.3); this.toast(prev === "dive" ? "Safe landing" : "Landed in the hay"); }
    else if (prev !== "ground" && prev !== "climb" && P.mode === "ground") { const fall = P.peak - P.y; if (res.hardFallDamage > 0) { this.sound.thud(0.4); this.shake(Math.min(1, fall / 20)); this.save.stats.falls++; P.limpT = Math.max(P.limpT || 0, 10); this.toast("Hard landing: injured, you are limping"); this.hurtPlayer(res.hardFallDamage, null); } else if (fall > 2) { this.sound.thud(0.12 + Math.min(0.2, fall * 0.02)); this.sound.vLand(fall); } P.peak = P.y; }
    if (P.mode === "ground") { const sp = Math.hypot(P.vx, P.vz); P.stepT -= dt * sp * 0.52; if (P.stepT < 0 && sp > 0.8) { P.stepT = 1; this.sound.step(P.sprint, false); if (P.limpT > 0 && Math.random() < 0.18) this.sound.vEffort(); if (P.sprint) this.guardsNear(7, (g) => g.hear(P.x, P.z, 0.012)); } }
    else if (P.mode === "climb") { P.stepT -= dt * Math.abs(ix) * 1.5; if (P.stepT < 0) { P.stepT = 1; this.sound.step(false, true); } }
    P.speedN = Math.hypot(P.vx, P.vz) / 9.5;
  }
  // collision boxes near the player, in the form the parkour core expects (converted once per solid)
  boxesNear() {
    const P = this.P, out = this.pkBoxes; out.length = 0;
    this.col.near(P.x, P.z, 5, (s) => { out.push(s._wb || (s._wb = { min: new THREE.Vector3(s.x0, s.y0 || 0, s.z0), max: new THREE.Vector3(s.x1, s.y1, s.z1), climbable: true, isSyncPerch: s.tag === "spire" })); });
    for (const b of this.hayBoxes) out.push(b);
    return out;
  }
  drown() { const P = this.P; this.toast("You fell into the sea"); this.hurtPlayer(25, null); const cp = this.save.pos; P.x = cp[0]; P.y = cp[1]; P.z = cp[2]; P.vy = 0; P.onGround = true; P.mode = "ground"; }
  groundH(P) { const base = this.baseY(P.x, P.z); const g = this.col.groundAt(P.x, P.z, 0.3, P.y + (P.onGround ? 0.1 : 0.0), P.onGround ? 0.58 : 0.3); return Math.max(base, g); }
  moveCollide(dx, dz, r) { const P = this.P, steps = Math.max(1, Math.ceil(Math.hypot(dx, dz) / 0.25)); let hit = null; for (let i = 0; i < steps; i++) { P.x += dx / steps; P.z += dz / steps; const h = this.pushOut(P, r); if (h) hit = h; } return hit; }
  pushOut(P, r) {
    let hit = null; const feet = P.y, step = P.onGround ? 0.58 : 0.18;
    this.col.near(P.x, P.z, r + 1, (s) => { if (s.y1 <= feet + step || (s.y0 || 0) >= feet + 1.7) return; const cx = clamp(P.x, s.x0, s.x1), cz = clamp(P.z, s.z0, s.z1); let dx = P.x - cx, dz = P.z - cz; const d2 = dx * dx + dz * dz; if (d2 >= r * r) return;
      if (d2 > 1e-6) { const d = Math.sqrt(d2); dx /= d; dz /= d; P.x += dx * (r - d); P.z += dz * (r - d); } else { const l = P.x - s.x0, rr = s.x1 - P.x, t = P.z - s.z0, b = s.z1 - P.z, m = Math.min(l, rr, t, b); if (m === l) { dx = -1; dz = 0; P.x = s.x0 - r; } else if (m === rr) { dx = 1; dz = 0; P.x = s.x1 + r; } else if (m === t) { dx = 0; dz = -1; P.z = s.z0 - r; } else { dx = 0; dz = 1; P.z = s.z1 + r; } }
      if (!hit || s.y1 > hit.s.y1) hit = { s, nx: dx, nz: dz }; });
    return hit;
  }
  updateStatus(dt) {
    const P = this.P; let blended = false, n = 0; for (const c of this.citizens) { if (c.dead) continue; const d = Math.hypot(c.x - P.x, c.z - P.z); if (d < 4 && Math.abs(P.y) < 2) n++; } blended = n >= 2 && !P.sprint && P.mode === "ground";
    let sm = false; for (const z of this.smokes) if (z.t > 0 && Math.hypot(z.x - P.x, z.z - P.z) < z.r && Math.abs(P.y - z.y) < 3) sm = true; P.smoked = sm; P.blended = blended || sm; this.status = P.hidden ? "HIDDEN" : sm ? "IN SMOKE" : blended ? "BLENDED" : P.crouch ? "SNEAKING" : "";
    // auto check: citizens flee near sprinting alerted combat
    if (this.sense) this.save.stats.chrono = (this.save.stats.chrono || 0) + dt;
  }
  updateGuards(dt) { for (const g of this.guards) g.update(dt); for (const n of this.npcs) n.update(dt); for (const g of this.guards) if (g.state === "combat" && g.aware > 0.95) { } }
  updateWorld(dt) {
    const P = this.P; for (const c of this.citizens) updateCitizen(c, dt, this, this.R); this.crowd.update(this.time);
    for (const z of this.smokes) { z.t -= dt; for (const sp of z.puffs) { const k = 1 - z.t / 7.5; sp.scale.setScalar(sp.userData.s * (1 + k * 0.8)); sp.material.opacity = Math.max(0, Math.min(1, z.t / 2.5)); sp.position.y += dt * 0.08; } if (z.t <= 0) { z.puffs.forEach((p) => { this.scene.remove(p); p.material.dispose(); }); z.dead = true; } } this.smokes = this.smokes.filter((z) => !z.dead);
    for (let i = this.bolts.length - 1; i >= 0; i--) { const b = this.bolts[i]; b.life -= dt; b.m.position.x += b.vx * dt; b.m.position.y += b.vy * dt; b.m.position.z += b.vz * dt; const m = b.m.position; let rm = b.life <= 0 || this.col.blocked(m.x, m.y, m.z, m.x, m.y, m.z) || m.y < 0; if (!rm && Math.hypot(m.x - P.x, m.z - P.z) < 0.55 && m.y > P.y && m.y < P.y + 1.9 && !P.dead) { rm = true; if (P.iframes > 0) this.toast("Dodged"); else if (P.parryT > 0) { this.sound.clash(); this.toast("Bolt deflected"); } else this.hurtPlayer(20, null); } if (rm) { this.scene.remove(b.m); this.bolts.splice(i, 1); } }
    const sh = this.sun; sh.position.set(P.x - 40, P.y + 22, P.z + 70); sh.target.position.set(P.x, P.y, P.z); sh.target.updateMatrixWorld();
    this.W.sea.material.uniforms.t.value = this.time; this.W.sky.position.copy(this.camera.position);
    for (const sp of this.spires) { }
    for (const c of this.chests) if (!c.got) c.mesh.rotation.y += dt * 0.5; updateRegions(this); this.updateLamps(); if (this.atmo) this.atmo.update(dt, this.time); if (this.fire) this.fire.intensity = 1.3 + Math.sin(this.time * 9) * 0.25 + Math.sin(this.time * 23) * 0.15;
    for (const f of this.flags) if (f.mesh.visible) f.mesh.rotation.y += dt;
    // discovered sections of the minimap
    this.fogT = (this.fogT || 0) + dt; if (this.fogT > 0.6) { this.fogT = 0; this.revealAt(P.x, P.z, 22); }
  }
  fxUpdate(dt) { for (let i = this.fx.length - 1; i >= 0; i--) { const f = this.fx[i]; f.t -= dt; if (f.t <= 0) { this.scene.remove(f.o); f.o.geometry.dispose(); this.fx.splice(i, 1); } } }
  placeCamera(dt) {
    const P = this.P, cam = this.camera, rig = this.rig; const lock = P.lock && !P.lock.dead ? P.lock : null; if (lock) { this.camYaw += clamp(wrapPi(Math.atan2(lock.x - P.x, lock.z - P.z) - this.camYaw), -2.2 * dt, 2.2 * dt); }
    const hy = P.y + (P.crouch ? 1.15 : 1.55), fx = Math.sin(this.camYaw), fz = Math.cos(this.camYaw), rx = -Math.cos(this.camYaw), rz = Math.sin(this.camYaw); const dist = (P.mode === "climb" ? 5.8 : 5.4) + (P.sprint ? 0.5 : 0), cp = this.camPitch;
    const tx = P.x + rx * 0.55, ty = hy, tz = P.z + rz * 0.55; let d = dist; const hx = -fx * Math.cos(cp), hyv = Math.sin(cp), hz = -fz * Math.cos(cp);
    for (let t = 0.6; t <= dist; t += 0.35) { const x = tx + hx * t, y = ty + hyv * t, z = tz + hz * t; let hit = y < 0.3; this.col.near(x, z, 0.5, (s) => { if (x > s.x0 - 0.25 && x < s.x1 + 0.25 && z > s.z0 - 0.25 && z < s.z1 + 0.25 && y < s.y1 + 0.2 && y > (s.y0 || 0) - 0.2 && s.tag !== "wall") hit = true; }); if (hit) { d = Math.max(2.8, t - 0.5); break; } }
    this.camD = this.camD == null ? d : this.camD + (d - this.camD) * (d < this.camD ? 0.6 : Math.min(1, dt * 4)); const cx = tx + hx * this.camD, cy = ty + hyv * this.camD, cz = tz + hz * this.camD;
    const sa = this.shakeA * 0.12; cam.position.set(cx + (Math.random() - 0.5) * sa, Math.max(0.4, cy) + (Math.random() - 0.5) * sa, cz + (Math.random() - 0.5) * sa); cam.lookAt(tx, ty + 0.1, tz);
    (this.scene.userData.cam = this.scene.userData.cam || { x: 0, z: 0 }).x = cam.position.x; this.scene.userData.cam.z = cam.position.z;
    if (this.vp) { const v = this.vp, q = clamp(v.t / v.dur, 0, 1), e = q * q * (3 - 2 * q), a = v.a0 + Math.PI + e * 2.6, rad = 7 + e * 26, hh = v.y + 2.4 + e * 16; cam.position.set(v.x + Math.sin(a) * rad, hh, v.z + Math.cos(a) * rad); cam.lookAt(v.x, v.y + 1.2 - e * 4, v.z); }
    const wantFov = (P.sprint ? 70 : 62) - (this.sense ? 6 : 0); cam.fov += (wantFov - cam.fov) * Math.min(1, dt * 5); cam.updateProjectionMatrix();
    rig.position.set(P.x, P.y, P.z); rig.rotation.y = P.yaw; if (this.heroLight) this.heroLight.position.set(P.x - Math.sin(this.camYaw) * 1.2 - Math.cos(this.camYaw) * 0.6, P.y + 2.6, P.z - Math.cos(this.camYaw) * 1.2 + Math.sin(this.camYaw) * 0.6); const roll = P.rollT > 0; rig.visible = !(P.hidden && P.hidden.hide);
    const climbing = P.mode === "climb", air = P.mode === "air" && P.vy < -2, dive = P.mode === "dive";
    pose(rig.userData.rig, { t: this.time, speed: climbing ? 0 : P.speedN, crouch: P.crouch, climb: climbing && (P.climbN || 0) !== 0 ? true : climbing, air: air || (P.mode === "air" && P.vy > 0 && !climbing), dive, roll, atk: P.atkT, atkType: P.atkType, parry: P.parryT > 0, kick: P.kickT > 0 ? 1 - P.kickT / 0.5 : 0, hide: !!P.hidden, dead: P.dead ? 1 : undefined, slip: P.slipT > 0 ? 1 - P.slipT / 1.3 : undefined, limp: P.limpT > 0 }, dt || 0.016);
    if (P.dead) rig.position.y += 0.1; if (this.sense) this.sun.intensity = 1.6; else this.sun.intensity += (3.0 - this.sun.intensity) * 0.1;
  }
  render(dt) {
    if (!this.renderer) return; this.renderer.render(this.scene, this.camera);
    if (this.hud && this.hctx) { const c = this.hctx; c.setTransform(this.hudPr, 0, 0, this.hudPr, 0, 0); this.hud.draw(c, this.hudCanvas.width / this.hudPr, this.hudCanvas.height / this.hudPr, dt || 0.016); }
  }
}
