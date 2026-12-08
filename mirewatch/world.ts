// @ts-nocheck
// MIREWATCH world: a black fen. Mud islands in dark water, plank boardwalks, stilt huts, drowned ruins, fog and fireflies.
import * as THREE from "three";
import { loadGLB, scatter, place, sub, Walls, makeFenTree } from "./assets";

export const R = 175; export const WATER = -0.3; export const DEEP = -0.75;
// islands: x, z, radius, height
export const ISLES = {
  hamlet: { x: 0, z: 0, r: 36, h: 1.7, name: "Saltreed" },
  chapel: { x: -108, z: -78, r: 28, h: 1.6, name: "The Drowned Chapel" },
  hollow: { x: 104, z: -104, r: 30, h: 1.6, name: "Bone Hollow" },
  reed: { x: -62, z: -18, r: 16, h: 1.4, name: "Reedmoor" },
  fisher: { x: 62, z: 38, r: 15, h: 1.4, name: "Fisher's Rest" },
  gibbet: { x: -34, z: 84, r: 16, h: 1.4, name: "Gibbet Point" },
  cairn: { x: 78, z: -46, r: 14, h: 1.4, name: "The Cairns" },
  cart: { x: -118, z: 34, r: 14, h: 1.4, name: "Broken Cart" },
  well: { x: 24, z: -116, r: 14, h: 1.4, name: "Hollow Well" },
  bog: { x: 52, z: 118, r: 15, h: 1.4, name: "Bogmother's Rise" },
};
const LIST = Object.values(ISLES);
const hash = (x: number, z: number) => { const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453; return s - Math.floor(s); };
const noise = (x: number, z: number) => { const xi = Math.floor(x), zi = Math.floor(z), xf = x - xi, zf = z - zi; const u = xf * xf * (3 - 2 * xf), v = zf * zf * (3 - 2 * zf); const a = hash(xi, zi), b = hash(xi + 1, zi), c = hash(xi, zi + 1), d = hash(xi + 1, zi + 1); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v; };
export function terrainAt(x: number, z: number) {
  let h = -1.3 + (noise(x * 0.05, z * 0.05) - 0.5) * 0.5;
  for (const i of LIST) { const d = Math.hypot(x - i.x, z - i.z) + (noise(x * 0.09 + 5, z * 0.09) - 0.5) * 7; if (d < i.r) { const t = 1 - d / i.r; h += i.h * Math.min(1, t * 2.2) * (0.75 + 0.25 * noise(x * 0.2, z * 0.2)) + 0.35 * t; } }
  return h;
}
// boardwalks: pairs of island names. Each is a straight plank path between island edges.
export const WALKS: [any, any][] = [["hamlet", "reed"], ["hamlet", "fisher"], ["hamlet", "gibbet"], ["hamlet", "cairn"], ["hamlet", "well"], ["reed", "chapel"], ["reed", "cart"], ["cairn", "hollow"], ["fisher", "bog"], ["well", "hollow"]].map(([a, b]) => [ISLES[a], ISLES[b]]);
export const WALK_Y = 0.55; export const WALK_W = 1.25;
const segs: any[] = WALKS.map(([a, b]) => { const dx = b.x - a.x, dz = b.z - a.z, L = Math.hypot(dx, dz), ux = dx / L, uz = dz / L; return { x0: a.x + ux * (a.r - 4), z0: a.z + uz * (a.r - 4), x1: b.x - ux * (b.r - 4), z1: b.z - uz * (b.r - 4), ux, uz }; });
export function onWalk(x: number, z: number) {
  for (const s of segs) { const dx = s.x1 - s.x0, dz = s.z1 - s.z0, L2 = dx * dx + dz * dz; let t = ((x - s.x0) * dx + (z - s.z0) * dz) / L2; if (t < 0 || t > 1) continue; const px = s.x0 + dx * t, pz = s.z0 + dz * t; if (Math.hypot(x - px, z - pz) < WALK_W) return true; } return false;
}
export const groundAt = (x: number, z: number) => { const t = terrainAt(x, z); return onWalk(x, z) && t < WALK_Y + 0.2 ? WALK_Y : t; };
export const walkable = (x: number, z: number) => Math.hypot(x, z) < R - 6 && (onWalk(x, z) || terrainAt(x, z) > DEEP);
export const isLand = (x: number, z: number) => terrainAt(x, z) > 0.1;
export function landNear(x: number, z: number): [number, number] { for (let r = 0; r < 60; r += 2) for (let k = 0; k < (r ? 12 : 1); k++) { const a = k / 12 * 6.283, px = x + Math.cos(a) * r, pz = z + Math.sin(a) * r; if (isLand(px, pz)) return [px, pz]; } return [x, z]; }

function noiseTex(rep: number, base: [number, number, number], vary: number, seed = 1) {
  const w = 256, cv = document.createElement("canvas"); cv.width = cv.height = w; const c = cv.getContext("2d")!; const im = c.createImageData(w, w);
  for (let y = 0; y < w; y++) for (let x = 0; x < w; x++) { const n = noise(x * 0.06 + seed, y * 0.06) * 0.6 + noise(x * 0.22, y * 0.22 + seed) * 0.3 + hash(x, y) * 0.1, k = 1 + (n - 0.5) * vary, i = (y * w + x) * 4; im.data[i] = base[0] * k; im.data[i + 1] = base[1] * k; im.data[i + 2] = base[2] * k; im.data[i + 3] = 255; }
  c.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
export function buildFen(scene: any) {
  const g = new THREE.Group(); scene.add(g); const N = 190, S = R * 2.1; const geo = new THREE.PlaneGeometry(S, S, N, N); geo.rotateX(-Math.PI / 2); const p = geo.attributes.position, col = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), h = terrainAt(x, z); p.setY(i, h); const t = Math.max(0, Math.min(1, (h + 0.5) / 2)); const m = noise(x * 0.3, z * 0.3); col[i * 3] = 0.22 + t * 0.16 + m * 0.05; col[i * 3 + 1] = 0.22 + t * 0.2 + m * 0.05; col[i * 3 + 2] = 0.15 + t * 0.07; }
  geo.setAttribute("color", new THREE.BufferAttribute(col, 3)); geo.computeVertexNormals();
  const mudTex = new THREE.TextureLoader().load("/mirewatch/tex/mud.jpg"); mudTex.wrapS = mudTex.wrapT = THREE.RepeatWrapping; mudTex.repeat.set(55, 55); mudTex.colorSpace = THREE.SRGBColorSpace; mudTex.anisotropy = 8;
  const mud = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: mudTex, color: "#b4bcab", vertexColors: true, roughness: 1, metalness: 0 })); mud.receiveShadow = true; g.add(mud);
  const wt = noiseTex(30, [60, 90, 88], 0.5, 9); const water = new THREE.Mesh(new THREE.PlaneGeometry(S * 1.6, S * 1.6), new THREE.MeshStandardMaterial({ color: "#2b4a48", map: wt, roughness: 0.18, metalness: 0.55, transparent: true, opacity: 0.9 })); water.rotation.x = -Math.PI / 2; water.position.y = WATER; g.add(water);
  return { mud, water, wt };
}
export async function buildPlace(scene: any, walls: Walls, rnd: () => number, progress: (p: number, t: string) => void) {
  const out: any = { huts: [], lamps: [], blooms: [], clues: [] }; const grp = new THREE.Group(); scene.add(grp);
  const woodTex = new THREE.TextureLoader().load("/mirewatch/tex/brown_planks_07.jpg"); woodTex.wrapS = woodTex.wrapT = THREE.RepeatWrapping; woodTex.colorSpace = THREE.SRGBColorSpace; woodTex.anisotropy = 4; const woodMat = new THREE.MeshStandardMaterial({ map: woodTex, color: "#9a8570", roughness: 0.92 }), darkWood = new THREE.MeshStandardMaterial({ color: "#2e2218", roughness: 1 });
  // boardwalk planks (instanced) and posts
  { const planks: any[] = [], posts: any[] = []; for (const s of segs) { const dx = s.x1 - s.x0, dz = s.z1 - s.z0, L = Math.hypot(dx, dz), yaw = Math.atan2(dx, dz); for (let d = 0; d < L; d += 0.62) { planks.push([s.x0 + s.ux * d, s.z0 + s.uz * d, yaw]); } for (let d = 0; d < L; d += 6) for (const sd of [-1, 1]) posts.push([s.x0 + s.ux * d - s.uz * sd * (WALK_W - 0.1), s.z0 + s.uz * d + s.ux * sd * (WALK_W - 0.1)]); }
    const pm = new THREE.InstancedMesh(new THREE.BoxGeometry(WALK_W * 2, 0.12, 0.56), woodMat, planks.length), d = new THREE.Object3D(); planks.forEach((q, i) => { d.position.set(q[0], WALK_Y - 0.06, q[1]); d.rotation.set(0, q[2], 0); d.scale.set(1, 1, 1); d.updateMatrix(); pm.setMatrixAt(i, d.matrix); }); pm.castShadow = pm.receiveShadow = true; grp.add(pm);
    const po = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.1, 0.13, 2.4, 6), darkWood, posts.length); posts.forEach((q, i) => { d.position.set(q[0], WALK_Y - 0.5, q[1]); d.rotation.set(0, 0, 0); d.updateMatrix(); po.setMatrixAt(i, d.matrix); }); po.castShadow = true; grp.add(po); }
  progress(0.3, "Raising the stilt huts");
  const [tav, ruins, graves, tombs, stilt, cliff] = await Promise.all([loadGLB("/mirewatch/tavern.glb"), loadGLB("/mirewatch/ruins.glb"), loadGLB("/mirewatch/graves.glb"), loadGLB("/mirewatch/tombs.glb"), loadGLB("/mirewatch/fishhut.glb"), loadGLB("/mirewatch/cliff.glb")]);
  const house = { scene: stilt.scene }, cabin = { scene: tav.scene }, sanctum = { scene: sub(ruins, "castle_wall_door") };
  // the fen's own trees: crooked, leafless, wrapped in willow bark
  const barkT = new THREE.TextureLoader().load("/mirewatch/tex/bark_willow.jpg"); barkT.wrapS = barkT.wrapT = THREE.RepeatWrapping; barkT.colorSpace = THREE.SRGBColorSpace; const barkM = new THREE.MeshStandardMaterial({ map: barkT, color: "#8d8a7a", roughness: 1, side: THREE.DoubleSide });
  const mkTree = (seed: number) => { const gp = new THREE.Group(); const m = new THREE.Mesh(makeFenTree(seed, 10), barkM); gp.add(m); return { scene: gp }; }; const m1 = mkTree(1), m2 = mkTree(2), m3 = mkTree(3), m4 = mkTree(4);
  // huts on stilts around the hamlet
  const huts = [[-14, -12, 0.6], [14, -14, -0.5], [-18, 11, -2.4], [19, 9, 2.5], [0, 22, 3.1]];
  for (const [x, z, yaw] of huts) { const y = terrainAt(x, z) - 0.15; const { g, size } = place(house.scene, 5.2, x, y, z, yaw, 9); grp.add(g); const hw = Math.max(size.x, size.z) / 2 * 0.9; walls.add(x - hw, z - hw, x + hw, z + hw, "hut"); out.huts.push({ x, z, yaw }); }
  { const x = -26, z = -26; const { g } = place(cabin.scene, 5.2, x, terrainAt(x, z) - 0.05, z, 0.5, 8); grp.add(g); walls.add(x - 3.6, z - 3.6, x + 3.6, z + 3.6, "lab"); out.lab = { x: x + 4, z: z + 4 }; }
  // trees (greyed maples), reeds
  const spots: any[][] = [[], [], []]; for (let i = 0; i < 700; i++) { const x = (rnd() - 0.5) * R * 2, z = (rnd() - 0.5) * R * 2; const h = terrainAt(x, z); if (h < 0.35) continue; if (Math.hypot(x, z) < 30) continue; if (onWalk(x, z) || segs.some((s) => { const dx = s.x1 - s.x0, dz = s.z1 - s.z0; const t = Math.max(0, Math.min(1, ((x - s.x0) * dx + (z - s.z0) * dz) / (dx * dx + dz * dz))); return Math.hypot(x - s.x0 - dx * t, z - s.z0 - dz * t) < 4; })) continue; if (Math.hypot(x - ISLES.chapel.x, z - ISLES.chapel.z) < 12 || Math.hypot(x - ISLES.hollow.x, z - ISLES.hollow.z) < 12) continue; const k = rnd() < 0.4 ? 0 : rnd() < 0.6 ? 1 : 2, s = 0.8 + rnd() * 0.5; spots[k].push({ x, y: h - 0.1, z, yaw: rnd() * 6.3, s }); walls.add(x - 0.45 * s, z - 0.45 * s, x + 0.45 * s, z + 0.45 * s, "tree"); }
  { const A = [[], [], [], []]; for (const k of [0, 1, 2]) for (const q of spots[k]) A[(Math.floor(q.x * 3.1 + q.z * 1.7) & 3 + 4) % 4].push(q); scatter(grp, m1.scene, 9, A[0], 9); scatter(grp, m2.scene, 11, A[1], 10); scatter(grp, m3.scene, 8, A[2], 8); scatter(grp, m4.scene, 10, A[3], 9); }
  { const reeds = new THREE.InstancedMesh(new THREE.ConeGeometry(0.035, 1.7, 4), new THREE.MeshStandardMaterial({ color: "#6d7a3c", roughness: 1 }), 2400), d = new THREE.Object3D(); let n = 0; for (let i = 0; i < 9000 && n < 2400; i++) { const x = (rnd() - 0.5) * R * 2, z = (rnd() - 0.5) * R * 2, h = terrainAt(x, z); if (h < -0.5 || h > 0.3 || onWalk(x, z)) continue; d.position.set(x, h + 0.7, z); d.rotation.set((rnd() - 0.5) * 0.3, rnd() * 6, (rnd() - 0.5) * 0.3); d.scale.setScalar(0.7 + rnd() * 0.8); d.updateMatrix(); reeds.setMatrixAt(n++, d.matrix); } reeds.count = n; grp.add(reeds); }
  progress(0.55, "Sinking the ruins");
  // lairs: the drowned chapel and the bone hollow
  { const c = ISLES.chapel, { g, size } = place(sanctum.scene, 13, c.x, terrainAt(c.x, c.z) - 0.4, c.z + 4, 0.3, 30); grp.add(g); out.chapel = { x: c.x, z: c.z - 6 }; walls.add(c.x - size.x / 2, c.z + 4 - 3, c.x - 4, c.z + 4 + 3, "ruin"); walls.add(c.x + 4, c.z + 4 - 3, c.x + size.x / 2, c.z + 4 + 3, "ruin"); }
  { const c = ISLES.hollow; const rs: any[] = []; for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283, rr = 15 + hash(i, 3) * 3, x = c.x + Math.cos(a) * rr, z = c.z + Math.sin(a) * rr; rs.push({ x, y: terrainAt(x, z) - 0.2, z, yaw: a, s: 0.9 + hash(i, 9) * 0.9 }); walls.add(x - 1.4, z - 1.4, x + 1.4, z + 1.4, "rock"); } scatter(grp, cliff.scene, 7, rs.filter((_, i) => i % 2 === 0), 6); scatter(grp, sub(graves, "Grave3"), 2.4, rs.filter((_, i) => i % 2 === 1), 3); const { g } = place(sub(ruins, "tower_2"), 11, c.x - 12, terrainAt(c.x - 12, c.z + 8), c.z + 8, 2.2, 5); grp.add(g); walls.add(c.x - 16, c.z + 4, c.x - 8, c.z + 12, "ruin"); out.hollow = { x: c.x, z: c.z }; }
  { const gs: any[] = [], gs2: any[] = []; for (let i = 0; i < 60 && gs.length + gs2.length < 22; i++) { const a = hash(i, 11) * 6.283, rr = 26 + hash(i, 12) * 8, x = Math.cos(a) * rr - 20, z = Math.sin(a) * rr + 26, h = terrainAt(x, z); if (h < 0.4 || onWalk(x, z)) continue; (i % 3 ? gs : gs2).push({ x, y: h - 0.05, z, yaw: hash(i, 13) * 6.283, s: 0.8 + hash(i, 14) * 0.5 }); walls.add(x - 0.5, z - 0.5, x + 0.5, z + 0.5, "grave"); } scatter(grp, sub(graves, "Grave1"), 1.1, gs, 1.6); scatter(grp, sub(graves, "Grave3"), 1.7, gs2, 1.0); if (gs.length) scatter(grp, sub(tombs, "tumolo_low"), 1.5, gs2.slice(0, 3).map((q) => ({ ...q, x: q.x + 2.2 })), 2.6); }
  // lamps along the hamlet boardwalk ends
  for (const [x, z] of [[8, -3], [-8, 4], [0, 14], [-4, -18], [12, 16]]) { const y = terrainAt(x, z); const post = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.08, 2.4, 6), darkWood); post.position.set(x, y + 1.2, z); const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.16, 8, 6), new THREE.MeshBasicMaterial({ color: "#ffcf7a" })); bulb.position.set(x, y + 2.5, z); grp.add(post, bulb); out.lamps.push({ x, y: y + 2.5, z }); }
  // notice board
  { const x = 6, z = 8, y = terrainAt(x, z); const b = new THREE.Mesh(new THREE.BoxGeometry(1.6, 1.2, 0.12), woodMat); b.position.set(x, y + 1.6, z); const l1 = new THREE.Mesh(new THREE.BoxGeometry(0.12, 1.8, 0.12), darkWood), l2 = l1.clone(); l1.position.set(x - 0.7, y + 0.9, z); l2.position.set(x + 0.7, y + 0.9, z); grp.add(b, l1, l2); out.board = { x, z }; walls.add(x - 0.9, z - 0.2, x + 0.9, z + 0.2, "board"); }
  return out;
}
export function makeFlies(scene: any) {
  const n = 260, pos = new Float32Array(n * 3), seed: number[] = []; for (let i = 0; i < n; i++) { const x = (hash(i, 1) - 0.5) * 300, z = (hash(i, 2) - 0.5) * 300; pos.set([x, terrainAt(x, z) + 0.6 + hash(i, 3) * 2.2, z], i * 3); seed.push(hash(i, 4) * 6.28); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); const c = document.createElement("canvas"); c.width = c.height = 32; const x = c.getContext("2d")!, gr = x.createRadialGradient(16, 16, 0, 16, 16, 16); gr.addColorStop(0, "rgba(255,255,200,1)"); gr.addColorStop(1, "rgba(255,255,200,0)"); x.fillStyle = gr; x.fillRect(0, 0, 32, 32);
  const pts = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.45, map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: "#c8ff8a" })); pts.frustumCulled = false; scene.add(pts); return { pts, seed };
}
export { loadGLB, place, scatter, Walls };
