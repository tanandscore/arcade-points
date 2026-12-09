// Valoria characters: code-built hooded hero, guard archetypes, instanced crowd, boss GLB loader, galleon.
import * as THREE from "three";
import { makeKnight, makeSculptHero, humanAssets } from "./rigs";
import { makeActor, pose as actorPose } from "./actor";
import { fixLoader } from "./fixuv";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";

const M = (c, o: any = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.85, metalness: 0, ...o });
const cyl = (r0, r1, h, seg = 8) => new THREE.CylinderGeometry(r0, r1, h, seg);
const limb = (r0, r1, h) => { const g = cyl(r0, r1, h, 7); g.translate(0, -h / 2, 0); return g; };
const mk = (g: any, m: any, p?: any) => { const o = new THREE.Mesh(g, m); o.castShadow = true; if (p) o.position.fromArray(p); return o; };

export const KINDS = {
  hero: { robe: "#33406f", trim: "#7b1d26", hood: "#27315a", skin: "#c99a76", sash: "#9d2430", scale: 1 },
  watch: { robe: "#7d2b25", trim: "#c8a24a", hood: "#6a6f7a", skin: "#c99a76", sash: "#3a3f4a", scale: 1, helm: true },
  marks: { robe: "#2f4a3a", trim: "#8a6a3a", hood: "#2a3d31", skin: "#b88c68", sash: "#4a3a22", scale: 1, bow: true },
  praet: { robe: "#2c3140", trim: "#d3b25a", hood: "#8a909e", skin: "#c99a76", sash: "#7a1d1d", scale: 1.18, helm: true, plate: true },
  official: { robe: "#4a2a5e", trim: "#e0c060", hood: "#3a2050", skin: "#d4a581", sash: "#e0c060", scale: 1, hat: true },
  informant: { robe: "#5a4a32", trim: "#a08a5a", hood: "#4a3c28", skin: "#d4a581", sash: "#6a5a3a", scale: 0.97 },
};

export function makeHuman(kind = "hero", look?: string) {
  { const A = actorHuman(kind, look); if (A) return A; }
  const K = KINDS[kind] || KINDS.hero, root = new THREE.Group(), s = K.scale;
  if (look && (humanAssets as any)[look]) { const r0 = makeSculptHero(s * (look === "noble" ? 0.98 : 1), look); if (r0) return r0; }
  const real = kind === "hero" ? makeSculptHero(1) : kind === "praet" ? ((humanAssets.maldN < humanAssets.maldMax && (humanAssets.maldN++, true) ? makeSculptHero(s / 1.12, "mald", true) : null) || makeKnight(kind, s)) : kind === "watch" || kind === "praet" || kind === "marks" ? makeKnight(kind, s) : null; if (real) return real;
  const robe = M(K.robe), trim = M(K.trim, { metalness: 0.3, roughness: 0.55 }), hood = M(K.hood), skin = M(K.skin, { roughness: 0.7 }), sash = M(K.sash), steel = M("#aab3c0", { metalness: 0.85, roughness: 0.35 });
  const hips = new THREE.Group(); hips.position.y = 0.95; root.add(hips);
  const torso = mk(cyl(0.2, 0.27, 0.62, 10), robe, [0, 0.33, 0]); torso.scale.z = 0.72; hips.add(torso);
  const skirt = mk(cyl(0.27, 0.4, 0.55, 10), robe, [0, -0.1, 0]); skirt.scale.z = 0.8; hips.add(skirt);
  hips.add(mk(cyl(0.285, 0.285, 0.09, 10), sash, [0, 0.03, 0]));
  const head = new THREE.Group(); head.position.set(0, 0.74, 0); hips.add(head);
  head.add(mk(new THREE.SphereGeometry(0.115, 12, 10), skin, [0, 0.05, 0.015]));
  const hd = mk(new THREE.SphereGeometry(0.17, 12, 10), hood, [0, 0.08, -0.025]); hd.scale.set(0.95, 1.05, 1.05); head.add(hd);
  const peak = mk(new THREE.ConeGeometry(0.1, 0.22, 8), hood, [0, 0.21, -0.1]); peak.rotation.x = -0.9; head.add(peak);
  if (kind === "hero") { head.add(mk(new THREE.BoxGeometry(0.2, 0.05, 0.05), M("#050608"), [0, 0.07, 0.115])); }
  else head.children[0].visible = true;
  if (K.helm) { const h = mk(new THREE.SphereGeometry(0.135, 10, 8, 0, Math.PI * 2, 0, Math.PI * 0.55), steel, [0, 0.085, 0]); head.add(h); hd.visible = false; peak.visible = false; head.add(mk(new THREE.BoxGeometry(0.03, 0.14, 0.03), steel, [0, 0.07, 0.12])); }
  if (K.hat) head.add(mk(cyl(0.12, 0.2, 0.1, 10), trim, [0, 0.2, 0]));
  if (K.plate) { const p = mk(cyl(0.24, 0.3, 0.5, 10), steel, [0, 0.3, 0.02]); p.scale.z = 0.75; hips.add(p); for (const sx of [-1, 1]) hips.add(mk(new THREE.SphereGeometry(0.15, 8, 6), steel, [sx * 0.33, 0.58, 0])); }
  const cloak = new THREE.Group(); cloak.position.set(0, 0.62, -0.13); hips.add(cloak);
  const cm = mk(new THREE.BoxGeometry(0.46, 0.95, 0.03), M(K.hood, { side: THREE.DoubleSide }), [0, -0.45, -0.02]); cloak.add(cm);
  const arm = (sx) => { const g = new THREE.Group(); g.position.set(sx * 0.31, 0.58, 0); const up = mk(limb(0.06, 0.05, 0.54), robe); g.add(up); g.add(mk(new THREE.SphereGeometry(0.052, 8, 6), skin, [0, -0.56, 0])); hips.add(g); return g; };
  const armL = arm(-1), armR = arm(1);
  const leg = (sx) => { const g = new THREE.Group(); g.position.set(sx * 0.12, -0.02, 0); g.add(mk(limb(0.09, 0.06, 0.95), M("#2a2420"))); g.add(mk(new THREE.BoxGeometry(0.11, 0.07, 0.25), M("#1a1512"), [0, -0.93, 0.05])); hips.add(g); return g; };
  const legL = leg(-1), legR = leg(1);
  // weapons in right hand (blade points forward when the arm is raised)
  const wp = new THREE.Group(); wp.position.set(0, -0.56, 0.03); armR.add(wp);
  let weapon = null, shield = null;
  if (kind === "hero") { weapon = mk(new THREE.BoxGeometry(0.025, 0.025, 0.36), steel, [0, 0, 0.2]); wp.add(weapon); const w2 = mk(new THREE.BoxGeometry(0.025, 0.025, 0.3), steel, [0, 0, 0.2]); armL.add(w2); w2.position.set(0, -0.56, 0.2); w2.visible = false; root.userData.offhand = w2; wp.add(mk(new THREE.BoxGeometry(0.1, 0.02, 0.02), trim, [0, 0, 0.03])); }
  else if (kind === "marks") { const bow = mk(new THREE.BoxGeometry(0.5, 0.05, 0.05), M("#5a4020"), [0, 0.02, 0.28]); const st = mk(new THREE.BoxGeometry(0.06, 0.06, 0.6), M("#4a3418"), [0, 0, 0.22]); wp.add(bow, st); weapon = st; }
  else if (kind === "praet") { weapon = mk(new THREE.BoxGeometry(0.05, 0.05, 1.1), steel, [0, 0, 0.45]); wp.add(weapon); wp.add(mk(new THREE.ConeGeometry(0.1, 0.3, 4), steel, [0, 0, 1.12])); wp.children[wp.children.length - 1].rotation.x = Math.PI / 2; shield = mk(new THREE.BoxGeometry(0.06, 0.8, 0.55), M("#8a1d1d", { metalness: 0.4 }), [-0.12, -0.35, 0.1]); armL.add(shield); shield.add(mk(new THREE.BoxGeometry(0.07, 0.6, 0.06), trim, [0, 0, 0])); }
  else if (kind === "watch") { weapon = mk(new THREE.BoxGeometry(0.04, 0.03, 0.8), steel, [0, 0, 0.4]); wp.add(weapon); wp.add(mk(new THREE.BoxGeometry(0.2, 0.03, 0.03), trim, [0, 0, 0.03])); }
  root.scale.setScalar(s);
  root.userData.rig = { hips, torso, head, armL, armR, legL, legR, cloak, wp, weapon, shield, root, k: { x: 0, a: 0 } };
  return root;
}

const TGT = { hy: 0.95, ty: 0, tz: 0, hx: 0, aLx: 0, aLz: 0, aRx: 0, aRz: 0, lLx: 0, lRx: 0, hdx: 0, rx: 0, cl: 0, ry: 0 };
// pose: st = {t, speed(0..1.3), crouch, climb, air, dive, atk(0..1 or -1), atkType, dead, stun, parry, kick, hide, aim, roll}
// Valoria's own animated people: the Assassin (hero) and the Caped Knight (guards, officials and townsfolk, tinted per role). Loaded once.
export const actors: any = { hero: null, knight: null, woman: null, miner: null, oldman: null, peasant: null };
export async function loadActors(base: string) {
  const gl = fixLoader(new GLTFLoader()); gl.setMeshoptDecoder(MeshoptDecoder as any); const load = (u: string) => new Promise<any>((res, rej) => gl.load(u, res, undefined, rej));
  const [h, k] = await Promise.all([load(base + "chars/assassin.glb").catch((e) => { console.warn("assassin", e); return null; }), load(base + "chars/knight.glb").catch((e) => { console.warn("knight", e); return null; })]);
  actors.hero = h; actors.knight = k;
  for (const n of ["woman", "miner", "oldman", "peasant"]) actors[n] = await load(base + "chars/" + n + ".glb").catch((e) => { console.warn(n, e); return null; });
}
const LOOK_TINT: any = { trav: "#c9b090", duel: "#a08060", doctor: "#90a89a", noble: "#d8c8a0", informant: "#c9b090", watch: "#ffffff", marks: "#8fb08f", praet: "#b8c0d8", official: "#c8a8e0" };
const HERO_CLIPS = { idle: null, walk: "Walking", run: "Running" }, KNIGHT_CLIPS = { idle: "Idle", walk: "Walk", run: "Run" };
function actorHuman(kind: string, look?: string) {
  const K: any = KINDS[kind] || KINDS.hero;
  if (kind === "hero" && actors.hero) return makeActor(actors.hero, { height: 1.82, yawOff: 0, measure: "Walking", clips: HERO_CLIPS });
  if (kind === "informant" || look === "trav" || look === "duel" || look === "doctor") {
    const V: any = { trav: ["woman", 1.66, "Armature|walk", "Armature|idle", "Armature|walk"], duel: ["miner", 1.78, "Armature|Walk", "Armature|Iddle01", "Armature|Walk"], doctor: ["oldman", 1.68, "Armature|ArmatureAction", "Armature|ArmatureAction", "Armature|ArmatureAction"], peasant: ["peasant", 1.72, "Walk cycle", null, "Walk cycle"] };
    const v = V[look && V[look] ? look : "peasant"], gl = actors[v[0]]; if (gl) return makeActor(gl, { height: v[1], yawOff: 0, measure: v[3] || v[2], clips: { idle: v[3], walk: v[2], run: v[4] } });
  }
  if (actors.knight) { const praet = kind === "praet"; return makeActor(actors.knight, { height: praet ? 2.25 : kind === "informant" || look ? 1.78 : 1.9, yawOff: 0, measure: "Idle", clips: KNIGHT_CLIPS, tint: LOOK_TINT[look || kind] }); }
  return null;
}
export function pose(rig, st, dt) { if (rig && rig.__actor) return actorPose(rig, st, dt); return procPose(rig, st, dt); }
function procPose(rig, st, dt) {
  const r = rig, k = 1 - Math.exp(-dt * 16), T: any = {}; const t = st.t; let ph = Math.sin(t * (6 + st.speed * 5)), ph2 = Math.sin(t * (6 + st.speed * 5) + Math.PI);
  const sp = Math.min(1.3, st.speed), amp = sp * 0.9;
  T.hy = 0.95 - (st.crouch ? 0.28 : 0) + Math.abs(ph) * 0.03 * sp; T.hx = st.crouch ? 0.28 : sp > 0.7 ? 0.2 : 0.04; T.hdx = -T.hx * 0.7;
  T.lLx = ph * amp * (st.crouch ? 0.6 : 1) - (st.crouch ? 0.5 : 0); T.lRx = ph2 * amp * (st.crouch ? 0.6 : 1) - (st.crouch ? 0.5 : 0);
  T.aLx = ph2 * amp * 0.8; T.aRx = ph * amp * 0.8; T.aLz = 0.06; T.aRz = -0.06; T.cl = 0.1 + sp * 0.5; T.rx = 0; T.ry = 0;
  if (st.climb) { const c = Math.sin(t * 8) * 0.5; T.hx = 0.1; T.aLx = -2.6 + c; T.aRx = -2.6 - c; T.lLx = -0.5 - c * 0.6; T.lRx = -0.5 + c * 0.6; T.hy = 0.95; T.rx = -0.1; }
  if (st.air) { T.aLx = -2.2; T.aRx = -2.2; T.aLz = 0.5; T.aRz = -0.5; T.lLx = 0.5; T.lRx = -0.5; T.hx = 0.1; T.cl = 1.1; }
  if (st.dive) { T.rx = 1.45; T.aLx = -3.0; T.aRx = -3.0; T.aLz = 0.9; T.aRz = -0.9; T.lLx = 0.2; T.lRx = 0.2; T.hx = -0.2; T.hy = 0.95; T.cl = 1.4; }
  if (st.roll) { T.rx = (t * 22) % (Math.PI * 2); T.hy = 0.6; T.hx = 0.6; T.lLx = -1.2; T.lRx = -1.2; T.aLx = -1.4; T.aRx = -1.4; }
  if (st.aim) { T.aRx = -1.57; T.aRz = 0; T.aLx = -1.45; T.aLz = 0.35; }
  if (st.hide) { T.hy = 0.5; T.hx = 0.5; }
  if (st.limp && !st.air && !st.climb) { T.lRx *= 0.35; T.lLx = T.lLx * 0.75; T.hx += 0.2; T.hy -= 0.04; T.aLx *= 0.4; }
  if (st.slip !== undefined) { const q = st.slip; T.hy = 0.9; T.aLx = -2.5 + Math.sin(t * 9) * 0.3; T.aRx = -2.2 - Math.sin(t * 9) * 0.3; T.aLz = 1.0; T.aRz = -1.0; T.lLx = 0.5; T.lRx = 0.15; T.hx = -0.25; T.cl = 1.2; T.rx = q < 0.2 ? -(q / 0.2) * 1.35 : q < 0.7 ? -1.35 : -1.35 * (1 - (q - 0.7) / 0.3); }
  if (st.parry) { T.aRx = -1.6; T.aRz = 0.5; T.aLx = -1.2; T.hx = 0.1; }
  if (st.stun) { T.hx = 0.35; T.aLx = 0.3; T.aRx = 0.3; T.hdx = 0.5; }
  if (st.kick) { const q = Math.sin(Math.min(1, st.kick) * Math.PI); T.lRx = -1.7 * q; T.hx = -0.15 * q; T.aLx = -0.6; }
  if (st.atk >= 0 && st.atk <= 1) { const q = st.atk, sw = q < 0.35 ? -(q / 0.35) * 1.2 : -1.2 + ((q - 0.35) / 0.65) * 2.9; if (st.atkType === 1) { T.aRx = -1.5 - Math.sin(q * Math.PI) * 0.8; T.aRz = -0.2; T.ry = Math.sin(q * Math.PI) * 0.4; T.hx += 0.1; } else { T.aRx = -1.5 + sw * 0.2 - 0.4; T.aRz = -0.6 + q * 1.2; T.ry = -0.6 + q * 1.1; T.hx += 0.1 * Math.sin(q * Math.PI); } }
  if (r.shield && !st.stun) T.aLx = -0.9;
  const e = (o, p, v) => { o[p] += (v - o[p]) * k; };
  e(r.hips.position, "y", T.hy); e(r.hips.rotation, "x", T.hx); e(r.head.rotation, "x", T.hdx);
  e(r.legL.rotation, "x", T.lLx); e(r.legR.rotation, "x", T.lRx);
  e(r.armL.rotation, "x", T.aLx); e(r.armR.rotation, "x", T.aRx); e(r.armL.rotation, "z", T.aLz); e(r.armR.rotation, "z", T.aRz);
  e(r.cloak.rotation, "x", T.cl); r.hips.rotation.y += (T.ry - r.hips.rotation.y) * k;
  if (st.slip !== undefined) { r.root.rotation.x += (T.rx - r.root.rotation.x) * k; } else if (st.roll || st.dive || st.dead !== undefined) { const tx = st.dead ? -Math.PI / 2 : T.rx; if (st.roll) r.root.rotation.x = T.rx; else r.root.rotation.x += (tx - r.root.rotation.x) * k; } else r.root.rotation.x += (0 - r.root.rotation.x) * k;
  if (st.dead) { r.root.position.y = Math.max(r.root.position.y, 0) ; }
  if (r.sync) r.sync();
}

// ---- crowd: real sculpted townsfolk (the king-robed noble is kept for officials; the crowd uses the traveller, duelist and doctor) --------------------
export class Crowd { n: any; list: any; rigs: any; scene: any; lastT: any; looks: any;
  constructor(scene, n) { this.n = n; this.list = []; this.rigs = []; this.scene = scene; this.lastT = 0; this.looks = ["trav", "duel", "doctor", "trav", "duel", "trav", "doctor", "duel"]; }
  add(c) { const i = this.list.length; if (i >= this.n) return null; c.look = this.looks[i % this.looks.length]; c.ph = c.ph || Math.random() * 6; this.list.push(c); return c; }
  make(i) { const c = this.list[i]; const r = makeHuman("informant", c.look) as any; if (r) { r.visible = false; r.userData.look = c.look; this.scene.add(r); } return (this.rigs[i] = r || null); }
  update(t) {
    const L = this.list, dt = Math.min(0.1, Math.max(0.001, t - this.lastT)); this.lastT = t; const cam = (this.scene as any).userData.cam;
    for (let i = 0; i < L.length; i++) {
      const c = L[i]; let r = this.rigs[i]; if (r === undefined) r = this.make(i); if (!r) continue;
      const d = cam ? Math.hypot(c.x - cam.x, c.z - cam.z) : 0; const vis = d < 68; if (r.visible !== vis) r.visible = vis; if (!vis) continue;
      r.position.set(c.x, (c.y || 0) + (c.dead ? 0.12 : 0), c.z); r.rotation.y = c.yaw || 0;
      pose(r.userData.rig, { t: t + c.ph, speed: Math.min(1.3, (c.speed || 0) / 1.5), dead: c.dead ? 1 : undefined }, dt);
    }
  }
}

// ---- boss GLBs ------------------------------------------------------------------------------------------------------
const loader = fixLoader(new GLTFLoader()); loader.setMeshoptDecoder(MeshoptDecoder);
export function loadBoss(url, height = 3.4) {
  return new Promise((res, rej) => loader.load(url, (g) => {
    const m = g.scene, box = new THREE.Box3().setFromObject(m), sz = box.getSize(new THREE.Vector3()), c = box.getCenter(new THREE.Vector3());
    const s = height / sz.y; const w = new THREE.Group(); m.position.set(-c.x, -box.min.y, -c.z); const inner = new THREE.Group(); inner.add(m); inner.scale.setScalar(s); w.add(inner);
    const iron = new THREE.MeshStandardMaterial({ color: "#5a4a50", metalness: 0.62, roughness: 0.42 }), ironVC = new THREE.MeshStandardMaterial({ color: "#ffffff", vertexColors: true, metalness: 0.4, roughness: 0.5 });
    m.traverse((o: any) => { if (o.isMesh) { o.castShadow = true; o.frustumCulled = false; const mat = o.material; if (mat && mat.map) { mat.roughness = Math.max(mat.roughness ?? 0.6, 0.5); mat.metalness = 0.3; mat.color.set("#6e5c60"); } else o.material = o.geometry.attributes.color ? ironVC : iron; } });
    w.userData.size = sz.clone().multiplyScalar(s); w.userData.inner = inner; res(w);
  }, undefined, rej));
}

// ---- galleon ------------------------------------------------------------------------------------------------------------
export function buildShip(scene, solid, T) {
  const g = new THREE.Group(), X0 = 69, X1 = 81, Z0 = 140, Z1 = 176, hullM = M("#4a2f1c", { roughness: 0.8 }), deckM = new THREE.MeshStandardMaterial({ map: T.wood, roughness: 0.9 }), goldM = M("#c9a24a", { metalness: 0.5, roughness: 0.4 }), sailM = M("#e8dcc0", { side: THREE.DoubleSide, roughness: 1 });
  T.wood.wrapS = T.wood.wrapT = THREE.RepeatWrapping;
  const box = (m, x0, y0, z0, x1, y1, z1) => { const b = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), m); b.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); b.castShadow = b.receiveShadow = true; g.add(b); return b; };
  box(hullM, X0, -2.2, Z0 + 4, X1, 1.1, Z1); box(hullM, X0 + 2, -2.2, Z0, X1 - 2, 1.1, Z0 + 4); box(hullM, X0 + 4, -1.6, Z0 - 3, X1 - 4, 1.1, Z0);
  const deck = box(deckM, X0 + 0.1, 1.1, Z0 - 2, X1 - 0.1, 1.15, Z1 - 0.1); deck.material = deckM; T.wood.repeat.set(3, 9);
  solid(X0, Z0 + 2, X1, Z1, 1.15, "ship"); solid(X0 + 3, Z0 - 2, X1 - 3, Z0 + 2, 1.15, "ship");
  box(hullM, X1 - 0.5, 1.15, Z0 + 2, X1, 2.4, Z1); solid(X1 - 0.5, Z0 + 2, X1, Z1, 2.4, "rail");
  box(hullM, X0, 1.15, Z0 + 2, X0 + 0.5, 2.4, 151); solid(X0, Z0 + 2, X0 + 0.5, 151, 2.4, "rail"); box(hullM, X0, 1.15, 159, X0 + 0.5, 2.4, Z1); solid(X0, 159, X0 + 0.5, Z1, 2.4, "rail");
  box(hullM, X0, 1.15, Z1 - 0.5, X1, 2.4, Z1); solid(X0, Z1 - 0.5, X1, Z1, 2.4, "rail");
  box(hullM, X0 + 0.5, 1.15, 168, X1 - 0.5, 3.6, Z1 - 0.5); solid(X0 + 0.5, 168, X1 - 0.5, Z1 - 0.5, 3.6, "castle"); box(goldM, X0 + 0.5, 3.6, 168, X1 - 0.5, 3.75, 168.4);
  for (const [mz, h] of [[152, 22], [162, 26]]) { const mast = new THREE.Mesh(cyl(0.28, 0.35, h, 8), M("#3a2614")); mast.position.set(75, h / 2 + 1.15, mz); mast.castShadow = true; g.add(mast); solid(74.7, mz - 0.3, 75.3, mz + 0.3, 8, "mast");
    for (const [yy, w] of [[h * 0.45, 9], [h * 0.8, 7]]) { const sail = new THREE.Mesh(new THREE.PlaneGeometry(w, 6.5, 8, 4), sailM); const p = sail.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.cos((p.getX(i) / w) * Math.PI) * 0.9); sail.position.set(75, yy + 1.15, mz + 0.5); g.add(sail); const yard = new THREE.Mesh(cyl(0.1, 0.1, w + 1, 6), M("#3a2614")); yard.rotation.z = Math.PI / 2; yard.position.set(75, yy + 1.15 + 3.2, mz + 0.5); g.add(yard); } }
  for (const [cx, cz] of [[72, 146], [78, 156], [72, 165], [78, 148]]) { box(M("#6b4a2c"), cx - 0.7, 1.15, cz - 0.7, cx + 0.7, 2.2, cz + 0.7); solid(cx - 0.7, cz - 0.7, cx + 0.7, cz + 0.7, 2.2, "crate"); }
  for (const [lx, lz] of [[70, 140], [80, 140], [70, 175], [80, 175], [75, 168]]) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.25, 8, 6), new THREE.MeshBasicMaterial({ color: "#ffc66a" })); l.position.set(lx, 3.4, lz); g.add(l); const pl = new THREE.PointLight("#ffb55a", 0.9, 16, 2); pl.position.copy(l.position); g.add(pl); }
  scene.add(g); g.userData.deckY = 1.15; return g;
}
