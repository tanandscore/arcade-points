// @ts-nocheck
// Ardenfall world: rolling terrain, the village of Elmwick, forests, the Hollow Root Temple door and the temple dungeon.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";

export const R = 150; // overworld half-size
export const DUN = { x: 0, z: -700 }; // the dungeon is built far away from the overworld and entered by a door
const noise = (x: number, z: number) => { const s = Math.sin(x * 0.07 + 1.3) * Math.cos(z * 0.06 - 0.7) + 0.5 * Math.sin(x * 0.17 + z * 0.13) + 0.25 * Math.sin(x * 0.41 - z * 0.37); return s; };
export const LAKE = { x: -78, z: 62, r: 30 };
export const heightAt = (x: number, z: number) => {
  const d = Math.hypot(x, z); const plateau = Math.min(1, Math.max(0, (d - 38) / 30)); // flat village green
  let h = noise(x, z) * 3.4 * plateau;
  h += Math.max(0, d - 120) * 0.35; // rim of hills around the valley
  const dl = Math.hypot(x - LAKE.x, z - LAKE.z); if (dl < LAKE.r + 10) h -= Math.max(0, 1 - dl / (LAKE.r + 10)) * 4.4;
  const tz = Math.hypot(x, z + 112); if (tz < 22) h = h * (tz / 22) + 0.6 * (1 - tz / 22); // temple plateau
  return h;
};
export const WATER_Y = -0.9;
// the nearest spot that is dry land (used so camps, chests and enemies never end up in a pond)
export const dry = (x: number, z: number): [number, number] => { for (let r = 0; r < 80; r += 3) for (let k = 0; k < (r ? 12 : 1); k++) { const a = (k / 12) * 6.283, px = x + Math.cos(a) * r, pz = z + Math.sin(a) * r; if (heightAt(px, pz) > 0.2 && Math.hypot(px - LAKE.x, pz - LAKE.z) > LAKE.r + 2) return [px, pz]; } return [x, z]; };

// some models point a texture at a second UV set that their mesh does not have; that breaks the shader, so such textures are moved to the first set
export function fixUV(root: any) {
  root.traverse((n: any) => { if (!n.isMesh && !n.isSkinnedMesh) return; const mats = Array.isArray(n.material) ? n.material : [n.material]; for (const m of mats) for (const k in m) { const t = m[k]; if (t && t.isTexture && t.channel > 0) { const a = t.channel === 1 ? "uv1" : "uv" + t.channel; if (!n.geometry.attributes[a]) { t.channel = 0; t.needsUpdate = true; m.needsUpdate = true; } } } });
}
export function loadGLB(url: string) { const l = new GLTFLoader(); l.setMeshoptDecoder(MeshoptDecoder as any); return new Promise<any>((res, rej) => l.load(url, (g: any) => { try { fixUV(g.scene); } catch {} res(g); }, undefined, rej)); }

// every mesh of a model, with its transform relative to the model root, scaled so the model is `height` tall
function parts(scene: any, height: number, widthCap = 0) {
  scene.updateMatrixWorld(true); const box = new THREE.Box3().setFromObject(scene), sz = box.getSize(new THREE.Vector3());
  let k = height / (sz.y || 1); if (widthCap) k = Math.min(k, widthCap / Math.max(sz.x, sz.z));
  const base = new THREE.Matrix4().makeScale(k, k, k).multiply(new THREE.Matrix4().makeTranslation(-(box.min.x + box.max.x) / 2, -box.min.y, -(box.min.z + box.max.z) / 2));
  const out: any[] = []; scene.traverse((n: any) => { if (n.isMesh) out.push({ geo: n.geometry, mat: n.material, m: base.clone().multiply(n.matrixWorld) }); });
  return { out, size: sz.clone().multiplyScalar(k) };
}
// place copies of a model with one InstancedMesh per sub-mesh (few draw calls for a whole forest)
export function scatter(group: any, scene: any, height: number, spots: any[], widthCap = 0) {
  const { out, size } = parts(scene, height, widthCap); const d = new THREE.Object3D();
  for (const p of out) {
    const im = new THREE.InstancedMesh(p.geo, p.mat, spots.length); im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false;
    spots.forEach((s, i) => { d.position.set(s.x, s.y, s.z); d.rotation.set(0, s.yaw || 0, 0); d.scale.setScalar(s.s || 1); d.updateMatrix(); im.setMatrixAt(i, d.matrix.clone().multiply(p.m)); });
    im.instanceMatrix.needsUpdate = true; group.add(im);
  }
  return size;
}
export function place(scene: any, height: number, x: number, y: number, z: number, yaw = 0, widthCap = 0) {
  const g = new THREE.Group(); const { out, size } = parts(scene, height, widthCap);
  for (const p of out) { const m = new THREE.Mesh(p.geo, p.mat); m.matrixAutoUpdate = false; m.matrix.copy(p.m); m.castShadow = m.receiveShadow = true; g.add(m); }
  g.position.set(x, y, z); g.rotation.y = yaw; return { g, size };
}


// one named piece of a model pack, with its position inside the pack baked in
export function sub(g: any, name: string) {
  g.scene.updateMatrixWorld(true); let n: any = null; g.scene.traverse((o: any) => { if (o.name === name && !n) n = o; }); const grp = new THREE.Group(); if (!n) return grp;
  const c = n.clone(); c.matrixAutoUpdate = false; c.matrix.copy(n.matrixWorld); grp.add(c); return grp;
}
// a wooden crate for the temple puzzle, built from the plank photo
export function makeCrate() {
  const t = new THREE.TextureLoader().load("/ardenfall/tex/brown_planks_03.jpg"); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace;
  const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ map: t, color: "#c8a070", roughness: 0.9 }), dk = new THREE.MeshStandardMaterial({ color: "#3a2a1a", roughness: 0.8 });
  const b = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), m); b.position.y = 0.5; g.add(b);
  for (const [x, z] of [[-0.5, -0.5], [0.5, -0.5], [-0.5, 0.5], [0.5, 0.5]]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.1, 1.04, 0.1), dk); p.position.set(x, 0.5, z); g.add(p); }
  for (const y of [0.04, 0.96]) { const r = new THREE.Mesh(new THREE.BoxGeometry(1.04, 0.08, 1.04), dk); r.position.y = y; g.add(r); }
  return g;
}

function canvasTex(w: number, draw: (c: CanvasRenderingContext2D, w: number) => void, rep = 1) {
  const cv = document.createElement("canvas"); cv.width = cv.height = w; draw(cv.getContext("2d")!, w); const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
export function makeGrass(rep = 70) {
  return canvasTex(256, (c, w) => {
    c.fillStyle = "#4e7a34"; c.fillRect(0, 0, w, w);
    for (let i = 0; i < 2600; i++) { const g = 60 + Math.random() * 80; c.fillStyle = `rgba(${g * 0.55 | 0},${g + 40 | 0},${g * 0.3 | 0},${0.25 + Math.random() * 0.3})`; const x = Math.random() * w, y = Math.random() * w; c.fillRect(x, y, 1.5, 2 + Math.random() * 4); }
    for (let i = 0; i < 90; i++) { c.fillStyle = ["#e8d86a", "#f2f2f0", "#d9708c"][i % 3]; c.fillRect(Math.random() * w, Math.random() * w, 2, 2); }
  }, rep);
}
const stoneTex = (rep: number) => { const t = new THREE.TextureLoader().load("/ardenfall/tex/castle_brick_07.jpg"); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.colorSpace = THREE.SRGBColorSpace; return t; };
const woodTex = (rep: number) => { const t = new THREE.TextureLoader().load("/ardenfall/tex/brown_planks_03.jpg"); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.colorSpace = THREE.SRGBColorSpace; return t; };

export function buildTerrain(scene: any) {
  const N = 180, S = R * 2.2; const g = new THREE.PlaneGeometry(S, S, N, N); g.rotateX(-Math.PI / 2);
  const p = g.attributes.position, col = new Float32Array(p.count * 3), c = new THREE.Color();
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i), h = heightAt(x, z); p.setY(i, h);
    const dl = Math.hypot(x - LAKE.x, z - LAKE.z); const slope = Math.abs(heightAt(x + 2, z) - h) + Math.abs(heightAt(x, z + 2) - h);
    if (h < WATER_Y + 0.5) c.set("#9a8a62"); else if (slope > 2.6 || h > 9) c.set("#6f6a62"); else { c.set("#ffffff"); const dd = Math.hypot(x, z); if (dd < 12 && Math.abs(Math.sin(x * 0.4) * 2 + z) < 99) c.lerp(new THREE.Color("#c4b08a"), Math.max(0, 1 - dd / 12) * 0.9); }
    // dirt paths: from the village green to the temple (north) and to the camps
    const path = (ax, az, bx, bz) => { const dx = bx - ax, dz = bz - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz))); return Math.hypot(x - (ax + dx * t), z - (az + dz * t)); };
    const dp = Math.min(path(0, 0, 0, -105), path(0, 0, 70, -40), path(0, 0, -70, -30), path(0, 0, 40, 80)); if (dp < 2.2 && h > WATER_Y + 0.3) c.lerp(new THREE.Color("#b49a72"), 0.85 * (1 - dp / 2.2));
    col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
  }
  g.setAttribute("color", new THREE.BufferAttribute(col, 3)); g.computeVertexNormals();
  const tex = new THREE.TextureLoader().load("/ardenfall/tex/leafy_grass.jpg"); tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8; tex.repeat.set(S / 6, S / 6);
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: tex, vertexColors: true, roughness: 0.95 })); m.receiveShadow = true; scene.add(m);
  const wa = new THREE.Mesh(new THREE.PlaneGeometry(S, S), new THREE.MeshStandardMaterial({ color: "#2f7fa0", transparent: true, opacity: 0.78, roughness: 0.15, metalness: 0.2 })); wa.rotation.x = -Math.PI / 2; wa.position.y = WATER_Y; scene.add(wa);
  return { terrain: m, water: wa };
}

// ---- colliders: axis-aligned boxes in a flat list; circles (trees) are boxes too, which is cheap and good enough ----
export class Walls {
  boxes: any[] = []; add(x0: number, z0: number, x1: number, z1: number, tag = "") { const b = { x0, z0, x1, z1, tag, on: true }; this.boxes.push(b); return b; }
  push(x: number, z: number, r: number) {
    for (const b of this.boxes) {
      if (!b.on) continue; const cx = Math.max(b.x0, Math.min(x, b.x1)), cz = Math.max(b.z0, Math.min(z, b.z1)), dx = x - cx, dz = z - cz, d = Math.hypot(dx, dz);
      if (d < r) { if (d > 1e-5) { x = cx + (dx / d) * r; z = cz + (dz / d) * r; } else { const l = x - b.x0, rr = b.x1 - x, t = z - b.z0, bo = b.z1 - z, m = Math.min(l, rr, t, bo); if (m === l) x = b.x0 - r; else if (m === rr) x = b.x1 + r; else if (m === t) z = b.z0 - r; else z = b.z1 + r; } }
    }
    return [x, z];
  }
  blocked(x: number, z: number, r = 0.2) { for (const b of this.boxes) if (b.on && x > b.x0 - r && x < b.x1 + r && z > b.z0 - r && z < b.z1 + r) return true; return false; }
}

// ---- the overworld: village, forests, rocks, camps, temple ----
export async function buildOverworld(scene: any, walls: Walls, rnd: () => number, progress: (p: number, t: string) => void) {
  const out: any = { camps: [], chests: [], signs: [], trees: 0 }; const grp = new THREE.Group(); scene.add(grp);
  progress(0.3, "Planting the forest");
  const [oaks, farm, ruins, tavern, stones, barn] = await Promise.all([loadGLB("/ardenfall/oaks.glb"), loadGLB("/ardenfall/thatched.glb"), loadGLB("/ardenfall/ruins.glb"), loadGLB("/ardenfall/bridge.glb"), loadGLB("/ardenfall/rocks_stone.glb"), loadGLB("/ardenfall/barn.glb")]);
  const maple1 = { scene: sub(oaks, "treelarge") }, maple2 = { scene: sub(oaks, "Treemedium") }, maple3 = { scene: sub(oaks, "Treesmall") }; const house = { scene: farm.scene }, gate = { scene: sub(ruins, "castle_entrance") }, tower = { scene: sub(ruins, "tower_1") }, tower2 = { scene: sub(ruins, "tower_2") }, bridge = { scene: tavern.scene };
  // trees: kept off the village green, the paths and the lake
  const spots: any[][] = [[], [], []]; const keep = (x: number, z: number) => { const d = Math.hypot(x, z); if (d < 34 || Math.hypot(x - LAKE.x, z - LAKE.z) < LAKE.r + 3) return false; if (Math.abs(x) < 4 && z < 0 && z > -112) return false; if (Math.hypot(x, z + 112) < 26) return false; return heightAt(x, z) > WATER_Y + 0.5; };
  for (let i = 0; i < 520; i++) { const x = (rnd() - 0.5) * R * 2.05, z = (rnd() - 0.5) * R * 2.05; if (!keep(x, z)) continue; const k = rnd() < 0.5 ? 0 : rnd() < 0.6 ? 1 : 2; const s = 0.8 + rnd() * 0.6; spots[k].push({ x, y: heightAt(x, z) - 0.1, z, yaw: rnd() * 6.3, s }); walls.add(x - 0.5 * s, z - 0.5 * s, x + 0.5 * s, z + 0.5 * s, "tree"); out.trees++; }
  scatter(grp, maple1.scene, 12, spots[0], 11); scatter(grp, maple2.scene, 9, spots[1], 8); scatter(grp, maple3.scene, 6, spots[2], 6);
  progress(0.4, "Raising Elmwick");
  const hs = [[-18, -12, 0.5], [18, -14, -0.4], [-20, 14, -2.5]]; out.houses = [];
  for (const [x, z, yaw] of hs) { const { g, size } = place(house.scene, 7, x, heightAt(x, z), z, yaw, 24); grp.add(g); const hw = Math.max(size.x, size.z) / 2 * 0.7; walls.add(x - hw, z - hw, x + hw, z + hw, "house"); out.houses.push({ x, z, yaw }); }
  { const x = -34, z = -22; const { g, size } = place(bridge.scene, 3.4, x, heightAt(x, z) - 0.3, z, 0.4, 14); grp.add(g); walls.add(x - 4, z - 1.2, x + 4, z + 1.2, "cabin"); out.cabin = { x, z }; }
  // the temple gate to the north
  { const x = 0, z = -122; const gz = heightAt(x, -112) - 0.1; const { g, size } = place(gate.scene, 14, x, gz, z, 0, 22); grp.add(g); const t1 = place(tower.scene, 22, x - size.x / 2 - 3, heightAt(x, -112) - 0.1, z, 0, 8); const t2 = place(tower2.scene, 22, x + size.x / 2 + 3, heightAt(x, -112) - 0.1, z, 0, 8); grp.add(t1.g, t2.g);
    out.temple = { x, z: -112 }; walls.add(x - size.x / 2, z - 6, x - 4, z + 6, "temple"); walls.add(x + 4, z - 6, x + size.x / 2, z + 6, "temple"); out.templeDoor = walls.add(x - 4, z + 5, x + 4, z + 7, "templedoor"); }
  progress(0.55, "Scattering stones");
  const rs: any[] = []; for (let i = 0; i < 70; i++) { const x = (rnd() - 0.5) * R * 2, z = (rnd() - 0.5) * R * 2; if (!keep(x, z) && Math.hypot(x, z) > 40) continue; if (Math.hypot(x, z) < 34) continue; rs.push({ x, y: heightAt(x, z) - 0.15, z, yaw: rnd() * 6.3, s: 0.6 + rnd() * 1.1 }); walls.add(x - 1.2, z - 1.2, x + 1.2, z + 1.2, "rock"); }
  { const names = ["Mid_1", "Mid_2", "Big_3", "Mid_3", "Big_4"]; const hs2 = [2.2, 2.0, 3.4, 2.1, 3.0]; names.forEach((nm, k) => scatter(grp, sub(stones, nm), hs2[k], rs.filter((_, i) => i % names.length === k), 4.2)); }
  for (const [x, z, yaw] of [[30, -28, 0.3], [-32, 26, 2.6]]) { const { g, size } = place(barn.scene, 5.4, x, heightAt(x, z), z, yaw, 11); grp.add(g); const hw = Math.max(size.x, size.z) / 2 * 0.8; walls.add(x - hw, z - hw, x + hw, z + hw, "house"); }
  // three knight camps, each guarding one Chime shard
  out.camps = [["Briar Hollow", 78, -44], ["Ashen Ford", -82, -34], ["Greywatch", 46, 92]].map(([name, x, z], i) => { const [dx, dz] = dry(x, z); return { x: dx, z: dz, name, shard: i }; });
  return out;
}

// ---- the dungeon: Hollow Root Temple. Four rooms in a line along -z, doors between them ----
export function buildDungeon(scene: any, walls: Walls, crate: any) {
  const o = DUN; const g = new THREE.Group(); scene.add(g);
  const stone = new THREE.MeshStandardMaterial({ map: stoneTex(3), color: "#9a9288", roughness: 0.95 }), floor = new THREE.MeshStandardMaterial({ map: stoneTex(5), color: "#7a746c", roughness: 0.9 }), wood = new THREE.MeshStandardMaterial({ map: woodTex(1), color: "#9a7a52" });
  const W = 26, H = 7, ROOM = 30; const info: any = { rooms: [], doors: [], plates: [], crates: [], torches: [], chest: null, key: null, target: null, bossDoor: null };
  const mk = (geo: any, mat: any, x: number, y: number, z: number) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; g.add(m); return m; };
  for (let i = 0; i < 4; i++) {
    const cz = o.z - i * ROOM, w = i === 3 ? 34 : W; const z0 = cz - ROOM / 2, z1 = cz + ROOM / 2;
    mk(new THREE.BoxGeometry(w, 0.6, ROOM), floor, o.x, -0.3, cz); mk(new THREE.BoxGeometry(w, 0.6, ROOM), stone, o.x, H + 0.3, cz);
    for (const s of [-1, 1]) { mk(new THREE.BoxGeometry(1.2, H, ROOM), stone, o.x + s * (w / 2 + 0.6), H / 2, cz); walls.add(o.x + s * w / 2 + (s > 0 ? 0 : -1.2), z0, o.x + s * w / 2 + (s > 0 ? 1.2 : 0), z1, "dwall"); }
    for (const t of [-1, 1]) for (let k = 0; k < 2; k++) { const tx = o.x + t * (w / 2 - 1), tz = cz + (k ? 8 : -8); mk(new THREE.BoxGeometry(1.2, H, 1.2), stone, tx, H / 2, tz); const L = new THREE.PointLight("#ff9a4a", 70, 30, 1.4); L.position.set(tx - t * 0.8, 3.2, tz); g.add(L); const f = mk(new THREE.SphereGeometry(0.24, 8, 6), new THREE.MeshBasicMaterial({ color: "#ffb45a" }), tx - t * 0.8, 3.2, tz); info.torches.push({ L, f, ph: Math.random() * 6 }); }
    info.rooms.push({ cz, z0, z1, w });
    // north/south walls with a doorway (6 wide, 5 tall)
    for (const [zz, sgn] of [[z0, -1], [z1, 1]]) { const edge = zz; const isOuter = (i === 0 && sgn === 1) || (i === 3 && sgn === -1); if (isOuter) { mk(new THREE.BoxGeometry(w + 2.4, H, 1.2), stone, o.x, H / 2, edge + sgn * 0.6); walls.add(o.x - w / 2 - 1.2, edge + (sgn > 0 ? 0 : -1.2), o.x + w / 2 + 1.2, edge + (sgn > 0 ? 1.2 : 0), "dwall"); continue; }
      const lw = (w - 6) / 2; for (const s of [-1, 1]) { mk(new THREE.BoxGeometry(lw, H, 1.2), stone, o.x + s * (3 + lw / 2), H / 2, edge); walls.add(o.x + s * (3 + lw / 2) - lw / 2, edge - 0.6, o.x + s * (3 + lw / 2) + lw / 2, edge + 0.6, "dwall"); } mk(new THREE.BoxGeometry(6, H - 5, 1.2), stone, o.x, 5 + (H - 5) / 2, edge); }
  }
  // doors between rooms 0-1 (opened by crate plates), 1-2 (small key), 2-3 (boss door, opened after the target is hit)
  const doorAt = (i: number, kind: string) => { const z = info.rooms[i].z0; const m = mk(new THREE.BoxGeometry(6, 5, 0.9), wood, o.x, 2.5, z); const b = walls.add(o.x - 3, z - 0.5, o.x + 3, z + 0.5, "door"); const d = { mesh: m, box: b, kind, open: false, z }; info.doors.push(d); return d; };
  doorAt(0, "plates"); doorAt(1, "key"); doorAt(2, "target");
  // entry: doorway back to the overworld at the south end of room 0 (a glowing exit)
  info.exit = { x: o.x, z: info.rooms[0].z1 - 2 };
  // room 0: two plates and two crates
  { const r = info.rooms[0]; for (const [dx, dz] of [[-7, -9], [7, -9]]) { const p = mk(new THREE.BoxGeometry(2.6, 0.12, 2.6), new THREE.MeshStandardMaterial({ color: "#6a5a3a", emissive: "#2a1a05" }), o.x + dx, 0.06, r.cz + dz); info.plates.push({ x: o.x + dx, z: r.cz + dz, mesh: p, on: false }); } }
  // room 1: the chest with the small key, kept behind a gap guarded by knights; room 2: bow chest + target; room 3: boss arena
  info.keyChest = { x: o.x + 9, z: info.rooms[1].cz - 6, open: false }; info.bowChest = { x: o.x - 9, z: info.rooms[2].cz + 4, open: false };
  info.target = { x: o.x, y: 3.2, z: info.rooms[2].z0 + 2.2, hit: false, mesh: mk(new THREE.CylinderGeometry(1.1, 1.1, 0.25, 20), new THREE.MeshStandardMaterial({ color: "#c9a24a", emissive: "#5a3a05" }), o.x, 3.2, info.rooms[2].z0 + 2.2) };
  info.target.mesh.rotation.x = Math.PI / 2; info.group = g;
  return info;
}
