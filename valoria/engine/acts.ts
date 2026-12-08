// Valoria Acts II and III: the Ashwood Hollow (forest camp district) and the Sunken Sanctum (cathedral precinct), plus the contract logic
// for the nine new contracts. Built from the project owner's art: the forest cabin diorama, the ornate round temple, the rocky terrain patch,
// and carved-stone / green-tile / ornament textures taken from the dwarf kit and the temple.
import * as THREE from "three";
import { fixLoader } from "./fixuv";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { Builder, ART } from "./world";
import { instance, load } from "./scenery";
import { rng } from "./util";
import { Boss } from "./ai";

export const C = { x: 0, z: -482 };                       // centre of the Sunken Sanctum
export const DAIS = { x0: -13, x1: 13, z0: -575, z1: -555, y: 2.2 };
// [spire id, name, x, z, height]
export const SP: [number, string, number, number, number][] = [
  [3, "Gatewatch Spire", -48, -208, 34], [4, "Millwheel Spire", 74, -250, 36], [5, "Cairn Spire", -100, -310, 34], [6, "Hunter's Spire", 96, -330, 36],
  [11, "Sunless Spire", 0, -395, 38], [12, "Saffron Spire", 206, -222, 34], [13, "Minaret Spire", 322, -236, 38], [14, "Lantern Spire", 262, -334, 36], [7, "Pilgrim Spire", -80, -440, 40], [8, "Censer Spire", 80, -440, 40], [9, "Reliquary Spire", -80, -535, 40], [10, "Choir Spire", 80, -535, 40],
];
export const BEACONS: [number, number][] = [[-130, -225], [130, -215], [-30, -328], [135, -300]];
export const LODGE = { x: 22, z: -232, h: 7 };            // the quartermaster's lodge
export const CABIN = { x: -88, z: -262, s: 1.3 };         // the forest cabin diorama
export const WOODCUTTER = { x: -122, z: -192 };
export const PAVILIONS: [number, number][] = [[-112, -480], [112, -480], [-50, -410], [50, -410], [-50, -570], [50, -570]];
export const BAZ = { x: 263, z: -270, rx: 87, rz: 80 };    // the Saffron Bazaar: market district east of the Hollow
export const T_R = 0.5, T_Y = 3;                          // temple scale and lift

const texOf = (im: any, tint = "#aab4d0", rep = 1) => { const c = document.createElement("canvas"); c.width = c.height = 512; const g = c.getContext("2d")!; g.fillStyle = "#3a3830"; g.fillRect(0, 0, 512, 512); if (im) g.drawImage(im, 0, 0, 512, 512); g.globalCompositeOperation = "multiply"; g.fillStyle = tint; g.fillRect(0, 0, 512, 512); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.repeat.set(rep, rep); return t; };

// distance regions: everything inside a district is hidden (and its lights silenced) while the player is far away, so the harbor never pays for the forest
const REG = (g: any) => g.actRegions || (g.actRegions = { hollow: { x: 0, z: -262, r: 275, objs: [], lights: [], on: true }, sanct: { x: 0, z: -482, r: 290, objs: [], lights: [], on: true }, baz: { x: 263, z: -270, r: 170, objs: [], lights: [], on: true } });
const regAdd = (g: any, k: string, objs: any[], lights: any[] = []) => { const r = REG(g)[k]; r.objs.push(...objs); lights.forEach((l) => r.lights.push([l, l.intensity])); };
export function updateRegions(g: any) { const R = REG(g), P = g.P; for (const k in R) { const r = R[k], on = Math.hypot(P.x - r.x, P.z - r.z) < r.r; if (on !== r.on || r.first == null) { r.on = on; r.first = 1; r.objs.forEach((o: any) => (o.visible = on)); r.lights.forEach(([l, i]: any) => (l.intensity = on ? i : 0)); } } }

export function buildActs(g: any) {
  const sc: THREE.Scene = g.scene, T = g.T, R = rng(77), W = g.W;
  const S = (x0: number, z0: number, x1: number, z1: number, y1: number, tag: string, y0 = 0) => { const s = { x0, x1, z0, z1, y0, y1, tag }; g.col.add(s); return s; };
  const mat = (map: any, rough = 0.92) => new THREE.MeshStandardMaterial({ map, roughness: rough });
  const dstone = mat(texOf(ART.dstone, "#b4bcd2")), droof = mat(texOf(ART.droof, "#b0c0b8")), band = mat(texOf(ART.band, "#b8c0d8"), 0.6), mandala = mat(texOf(ART.mandala, "#b8c0d8"), 0.7);
  const mats: any = { dstone, droof, band, mandala, wood: mat(T.wood, 0.9), stone: mat(T.stone), plaza: mat(T.plaza), roof: mat(T.roof, 0.85) };
  const H = new Builder(), CB = new Builder(); const chestSpots: { x: number; y: number; z: number; v: number }[] = [];
  const hayAt = (x: number, z: number, tower: number | null, hide = false) => {
    const hayMat = new THREE.MeshStandardMaterial({ map: T.hay, roughness: 1 }), cartWood = new THREE.MeshStandardMaterial({ map: T.wood }); const gr = new THREE.Group();
    const body = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.9, 2.2), cartWood); body.position.y = 0.55; const pile = new THREE.Mesh(new THREE.SphereGeometry(1.6, 12, 8), hayMat); pile.scale.set(1.1, 0.75, 0.85); pile.position.y = 1.35; pile.castShadow = true; gr.add(body, pile); gr.position.set(x, 0, z); gr.rotation.y = R() * 3; sc.add(gr);
    const h: any = { x, z, r: tower != null ? 3.4 : 2.4, y: 0, mesh: gr }; if (tower != null) h.tower = tower; if (hide) h.hide = true; g.hay.push(h); g.hayBoxes.push({ min: new THREE.Vector3(x - h.r * 0.6, 0, z - h.r * 0.6), max: new THREE.Vector3(x + h.r * 0.6, 1.6, z + h.r * 0.6), isHaystack: true, ref: h });
  };
  const tower = (B: Builder, k: string, id: number, name: string, x: number, z: number, Ht: number) => {
    const s = 6; B.box(k, x - s / 2, 0, z - s / 2, x + s / 2, Ht, z + s / 2, { u: 4, v: 4 }); B.box(k, x - s / 2 - 0.5, Ht, z - s / 2 - 0.5, x + s / 2 + 0.5, Ht + 0.5, z + s / 2 + 0.5, { u: 3, v: 0.5 });
    for (const [dx, dz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) B.box("wood", x + dx * 2.3 - 0.2, Ht + 0.5, z + dz * 2.3 - 0.2, x + dx * 2.3 + 0.2, Ht + 4.2, z + dz * 2.3 + 0.2, { u: 1, v: 2, notop: true });
    B.box("droof", x - 3.2, Ht + 4.2, z - 3.2, x + 3.2, Ht + 4.6, z + 3.2, { u: 3, v: 1 }); B.box("wood", x - 4.2, Ht + 1.6, z - 0.3, x + 4.2, Ht + 1.9, z + 0.3, { u: 2, v: 1 });
    S(x - s / 2, z - s / 2, x + s / 2, z + s / 2, Ht + 0.5, "spire"); g.spires.push({ id, name, x, y: Ht + 0.5, z, h: Ht, done: false }); hayAt(x + 10, z, id);
  };
  const chest = (x: number, y: number, z: number, v = 150 + ((R() * 5) | 0) * 50) => chestSpots.push({ x, y, z, v });

  // ---- outer limits: invisible walls around both districts, and the breach in the old castle wall
  S(-176, -625, -173, -150, 90, "wall"); S(173, -625, 176, -278, 90, "wall"); S(173, -242, 176, -150, 90, "wall"); S(176, -194, 354, -190, 90, "wall"); S(176, -354, 354, -350, 90, "wall"); S(350, -354, 354, -190, 90, "wall"); S(-176, -628, 176, -625, 90, "wall");
  S(-176, -176, -68.5, -116, 29, "gatewall"); S(68.5, -176, 176, -116, 29, "gatewall");

  // ================= ASHWOOD HOLLOW =================
  for (const [id, name, x, z, Ht] of SP) if (id <= 6) tower(H, "stone", id, name, x, z, Ht);
  // the quartermaster's lodge (a long timber hall with a porch)
  { const { x, z, h } = LODGE; H.box("wood", x - 8, 0, z - 6, x + 8, h, z + 6, { u: 4, v: 3.5, top: "droof", tu: 3 }); H.box("wood", x - 8.4, h, z - 6.4, x + 8.4, h + 0.35, z + 6.4, { u: 3, v: 0.4, top: "droof" }); S(x - 8, z - 6, x + 8, z + 6, h + 0.35, "house"); H.box("wood", x - 3, 0, z + 6, x + 3, 0.5, z + 9, { u: 2, v: 1, top: "wood", tu: 2 }); S(x - 3, z + 6, x + 3, z + 9, 0.5, "stoop"); }
  // 14 timber lodges and barns: pairs with a jump gap so rooftop routes work. Each carries one chest.
  const taken: [number, number][] = [[LODGE.x, LODGE.z], [CABIN.x, CABIN.z], [WOODCUTTER.x, WOODCUTTER.z], ...SP.filter((s) => s[0] <= 6).map((s) => [s[2], s[3]] as [number, number]), ...BEACONS, [0, -190], [0, -330]];
  let tries = 0, n = 0;
  while (n < 14 && tries++ < 600) {
    const x = R.range(-145, 140), z = R.range(-345, -195); if (taken.some(([a, b]) => Math.hypot(a - x, b - z) < 26)) continue; if (x > 25 && x < 125 && z < -262 && z > -312) continue; // keep the warden's road clear
    const w = 10 + R.int(0, 2), d = 9 + R.int(0, 2), h = 6 + R.int(0, 3); H.box("wood", x, 0, z, x + w, h, z + d, { u: 4, v: 3.5, top: "droof", tu: 3 }); H.box("wood", x - 0.3, h, z - 0.3, x + w + 0.3, h + 0.3, z + d + 0.3, { u: 3, v: 0.4, top: "droof" }); S(x, z, x + w, z + d, h + 0.3, "house");
    chest(x + w / 2 + R.range(-2, 2), h + 0.3, z + d / 2 + R.range(-2, 2)); taken.push([x, z]); n++;
    if (n % 2 === 1 && n < 14) { // partner lodge across a 3 m gap
      const x2 = x + w + 3, h2 = h + R.int(-1, 1); if (!taken.some(([a, b]) => Math.hypot(a - x2, b - z) < 18) && x2 + w < 160) { H.box("wood", x2, 0, z, x2 + w - 1, h2, z + d, { u: 4, v: 3.5, top: "droof", tu: 3 }); S(x2, z, x2 + w - 1, z + d, h2 + 0.01, "house"); taken.push([x2, z]); }
    }
  }
  // hay carts for hiding, a few torch posts along the track
  [[-20, -250], [40, -215], [-60, -290], [60, -340], [-120, -340], [118, -255]].forEach(([x, z]) => hayAt(x, z, null, true));
  const braz = (x: number, z: number) => { g.lampPos.push([x, 1.9, z]); };
  for (let z = -190; z >= -340; z -= 25) { braz(-6, z); braz(6, z - 12); }
  // beacons: stone pedestal with a fire that burns until it is doused
  g.beacons = BEACONS.map(([x, z]) => {
    H.box("stone", x - 1.4, 0, z - 1.4, x + 1.4, 1.4, z + 1.4, { u: 2, v: 1.4 }); S(x - 1.4, z - 1.4, x + 1.4, z + 1.4, 1.4, "beacon");
    const fl = new THREE.Mesh(new THREE.ConeGeometry(0.8, 2.4, 6), new THREE.MeshBasicMaterial({ color: "#ff9a3a" })); fl.position.set(x, 2.6, z); sc.add(fl); braz(x, z);
    return { x, z, lit: true, mesh: fl };
  });
  // ================= SUNKEN SANCTUM =================
  const cz0 = -368, cz1 = -598, cx = 135;
  { const gp = new THREE.Mesh(new THREE.PlaneGeometry(cx * 2, cz0 - cz1), mats.plaza); mats.plaza.map.repeat.set(cx * 2 / 8, (cz0 - cz1) / 8); gp.rotation.x = -Math.PI / 2; gp.position.set(0, 0.04, (cz0 + cz1) / 2); gp.receiveShadow = true; sc.add(gp); }
  // ring wall with a gate in the south, corner turrets carry chests
  const wall = (x0: number, z0: number, x1: number, z1: number) => { CB.box("dstone", x0, 0, z0, x1, 8, z1, { u: 4, v: 4, top: "band", tu: 4 }); S(x0, z0, x1, z1, 8, "gatewall"); };
  wall(-cx, cz0 - 3, -9, cz0); wall(9, cz0 - 3, cx, cz0); wall(-cx, cz1, cx, cz1 + 3); wall(-cx, cz1, -cx + 3, cz0); wall(cx - 3, cz1, cx, cz0);
  for (const [x, z] of [[-cx + 1.5, cz0 - 1.5], [cx - 1.5, cz0 - 1.5], [-cx + 1.5, cz1 + 1.5], [cx - 1.5, cz1 + 1.5]]) { CB.box("dstone", x - 3, 0, z - 3, x + 3, 12, z + 3, { u: 3, v: 4, top: "droof" }); S(x - 3, z - 3, x + 3, z + 3, 12, "house"); chest(x, 12, z, 300); }
  for (const x of [-9, 9]) { CB.box("dstone", x - 2, 0, cz0 - 4, x + 2, 13, cz0 + 1, { u: 3, v: 4, top: "band" }); S(x - 2, cz0 - 4, x + 2, cz0 + 1, 13, "house"); braz(x, cz0 + 3); }
  for (const [id, name, x, z, Ht] of SP) if (id >= 7 && id <= 11) tower(CB, "dstone", id, name, x, z, Ht);
  // pavilions
  PAVILIONS.forEach(([x, z], i) => { const h = 5 + (i % 3); CB.box("dstone", x - 4.5, 0, z - 4.5, x + 4.5, h, z + 4.5, { u: 4, v: 4, top: "band", tu: 3 }); CB.box("band", x - 5, h, z - 5, x + 5, h + 0.4, z + 5, { u: 3, v: 0.4, top: "band" }); S(x - 4.5, z - 4.5, x + 4.5, z + 4.5, h + 0.4, "house"); chest(x, h + 0.4, z, 350); braz(x + 6, z); });
  // the dais where the final fight happens
  { const d = DAIS; CB.box("band", d.x0, 0, d.z0, d.x1, d.y, d.z1, { u: 4, v: 2.2, top: "plaza", tu: 4 }); S(d.x0, d.z0, d.x1, d.z1, d.y, "dais"); for (const [x, z] of [[d.x0 + 1.5, d.z0 + 1.5], [d.x1 - 1.5, d.z0 + 1.5], [d.x0 + 1.5, d.z1 - 1.5], [d.x1 - 1.5, d.z1 - 1.5]]) { CB.box("dstone", x - 1, d.y, z - 1, x + 1, 14, z + 1, { u: 2, v: 4, notop: false }); S(x - 1, z - 1, x + 1, z + 1, 14, "pillar", d.y); braz(x, z + 2); } }
  // the temple: stepped collision stack that follows the ornate cone
  const cyl = (r: number, y1: number, y0 = 0) => { const q = [[r, 0.45 * r], [0.45 * r, r], [0.78 * r, 0.78 * r]]; for (const [a, b] of q) S(C.x - a, C.z - b, C.x + a, C.z + b, y1, "temple", y0); };
  cyl(40, 20); cyl(36.5, 24); cyl(31.5, 28); cyl(26, 31.5); cyl(20.5, 35);
  const ring = (n: number, r: number, y: number, a0: number, v = 400) => { for (let i = 0; i < n; i++) { const a = a0 + (i / n) * 6.283; chest(C.x + Math.cos(a) * r, y, C.z + Math.sin(a) * r, v); } };
  ring(6, 37.5, 20, 0.3); ring(1, 33, 24, 2.2, 500); ring(1, 28.5, 28, 5.0, 500);
  // ================= SAFFRON BAZAAR =================
  { const BZ = new Builder();
    const stripe = (a: string, b: string) => { const c = document.createElement("canvas"); c.width = 128; c.height = 64; const x = c.getContext("2d")!; for (let i = 0; i < 8; i++) { x.fillStyle = i % 2 ? b : a; x.fillRect(i * 16, 0, 16, 64); } const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t; };
    const cloth = ([["#a8442e", "#e6d2a0"], ["#2f5a78", "#e6d2a0"], ["#b8862e", "#6a2a46"], ["#4a6a3a", "#e6d2a0"]] as string[][]).map(([a, b]) => new THREE.MeshStandardMaterial({ map: stripe(a, b), roughness: 0.95, side: THREE.DoubleSide }));
    const bm: any = { ...mats, wood: mats.wood, awn0: cloth[0], awn1: cloth[1], awn2: cloth[2], awn3: cloth[3] }; T.fac.forEach((t: any, i: number) => { bm["f" + i] = new THREE.MeshStandardMaterial({ map: t, roughness: 0.95 }); });
    const bg = new THREE.Mesh(new THREE.PlaneGeometry(BAZ.rx * 2 + 6, BAZ.rz * 2 + 6), new THREE.MeshStandardMaterial({ map: T.plaza, roughness: 1, color: "#caa87a" })); bg.rotation.x = -Math.PI / 2; bg.position.set(BAZ.x, 0.03, BAZ.z); bg.receiveShadow = true; sc.add(bg); regAdd(g, "baz", [bg]);
    const brazB = (x: number, z: number) => g.lampPos.push([x, 1.9, z]);
    const taken2: [number, number][] = SP.filter((q) => q[0] >= 12).map((q) => [q[2], q[3]] as [number, number]);
    // gate arch at the breach in the east wall
    BZ.box("f2", 168, 0, -280, 180, 14, -274, { u: 2, v: 4 }); BZ.box("f2", 168, 0, -246, 180, 14, -240, { u: 2, v: 4 }); BZ.box("awn0", 168, 11, -274, 180, 12.2, -246, { u: 4, v: 1 }); S(168, -280, 180, -274, 14, "house"); S(168, -246, 180, -240, 14, "house"); S(168, -274, 180, -246, 12.2, "arch", 11); brazB(166, -277); brazB(166, -243);
    // outer wall (visible) so the bazaar feels enclosed
    BZ.box("f4", 176, 0, -354, 354, 9, -350, { u: 12, v: 4 }); BZ.box("f4", 350, 0, -354, 354, 9, -190, { u: 12, v: 4 }); BZ.box("f4", 176, 0, -194, 354, 9, -190, { u: 12, v: 4 });
    // plaster houses on a loose grid, each with an awning ledge and one roof chest in about every other house
    let ci = 0; const cell = 34;
    for (let gx = 0; gx < 5; gx++) for (let gz = 0; gz < 4; gz++) {
      const cx0 = 190 + gx * cell + 17, cz0 = -204 - gz * 39 - 18; if (taken2.some(([a, b]) => Math.hypot(a - cx0, b - cz0) < 22)) continue; if (gx === 2 && (gz === 1 || gz === 2)) continue; if (cx0 < 200 && cz0 > -285 && cz0 < -235) continue; // keep the gate road open
      const w = 17 + R.int(0, 3), d = 15 + R.int(0, 3), h = 7 + R.int(0, 3), x = cx0 - w / 2 + R.range(-2, 2), z = cz0 - d / 2 + R.range(-2, 2), f = "f" + [0, 2, 4, 1][R.int(0, 3)];
      BZ.box(f, x, 0, z, x + w, h, z + d, { u: 4, v: 3.5, top: "stone", tu: 3 }); BZ.box("stone", x - 0.3, h, z - 0.3, x + w + 0.3, h + 0.4, z + d + 0.3, { u: 3, v: 0.4, top: "stone" }); S(x, z, x + w, z + d, h + 0.4, "house");
      const aw = "awn" + R.int(0, 3); BZ.box(aw, x + 1, 3.3, z + d, x + w - 1, 3.55, z + d + 3.6, { u: 3, v: 1, top: aw, tu: 2 }); S(x + 1, z + d, x + w - 1, z + d + 3.6, 3.55, "awning", 3.3);
      if (R.range(0, 1) < 0.5) { const dome = BZ.box("stone", x + w / 2 - 2, h + 0.4, z + d / 2 - 2, x + w / 2 + 2, h + 2.6, z + d / 2 + 2, { u: 2, v: 2 }); void dome; S(x + w / 2 - 2, z + d / 2 - 2, x + w / 2 + 2, z + d / 2 + 2, h + 2.6, "chimney"); }
      if (ci++ % 2 === 0 && ci <= 14) chest(x + w / 2 + R.range(-3, 3), h + 0.4, z + d / 2 + R.range(-3, 3), 300);
    }
    // market stalls with striped roofs (you can run along the roof cloth) around the central square
    for (let i = 0; i < 22; i++) { const x = BAZ.x + R.range(-48, 48), z = BAZ.z + R.range(-34, 34); if (Math.abs(x - BAZ.x) < 8 && Math.abs(z - BAZ.z) < 6) continue; if (taken2.some(([a, b]) => Math.hypot(a - x, b - z) < 12)) continue; if (g.col && false) continue;
      const aw = "awn" + (i % 4), w = 4.4, d = 3.4; for (const [dx, dz] of [[0, 0], [w - 0.3, 0], [0, d - 0.3], [w - 0.3, d - 0.3]]) BZ.box("wood", x + dx, 0, z + dz, x + dx + 0.3, 3.2, z + dz + 0.3, { u: 1, v: 3, notop: true }); BZ.box(aw, x - 0.5, 3.2, z - 0.5, x + w + 0.5, 3.45, z + d + 0.5, { u: 3, v: 1, top: aw, tu: 2 }); BZ.box("wood", x + 0.3, 0, z + 0.2, x + w - 0.3, 1.0, z + 1.2, { u: 3, v: 1, top: "wood" });
      S(x - 0.5, z - 0.5, x + w + 0.5, z + d + 0.5, 3.45, "awning", 3.2); S(x + 0.3, z + 0.2, x + w - 0.3, z + 1.2, 1.0, "crate"); taken2.push([x, z]); if (i % 3 === 0) brazB(x + w / 2, z + d + 1.5); }
    // central square: a well with a chest
    BZ.box("stone", BAZ.x - 2.2, 0, BAZ.z - 2.2, BAZ.x + 2.2, 1.2, BAZ.z + 2.2, { u: 2, v: 1.2 }); S(BAZ.x - 2.2, BAZ.z - 2.2, BAZ.x + 2.2, BAZ.z + 2.2, 1.2, "well"); chest(BAZ.x, 1.2, BAZ.z, 450); brazB(BAZ.x - 6, BAZ.z); brazB(BAZ.x + 6, BAZ.z);
    for (const [id, name, x, z, Ht] of SP) if (id >= 12) tower(BZ, "f2", id, name, x, z, Ht);
    // hanging carpets on tower faces and a few hay-cart hides
    [[236, -300], [300, -205], [338, -300]].forEach(([x, z]) => hayAt(x, z, null, true));
    const bmesh = BZ.mesh(bm); sc.add(bmesh); regAdd(g, "baz", [bmesh]); }
  // ---- merged meshes
  const hm = H.mesh(mats); sc.add(hm); const cm = CB.mesh(mats); sc.add(cm); regAdd(g, "hollow", [hm]); regAdd(g, "sanct", [cm]);
  // ---- chests: ids continue after the harbor's eight
  const chestMat = new THREE.MeshStandardMaterial({ color: "#7a4a1a", roughness: 0.7, metalness: 0.1 }), gold = new THREE.MeshStandardMaterial({ color: "#e2b04a", emissive: "#6a4a10", emissiveIntensity: 0.6 });
  for (const c of chestSpots) { const gr = new THREE.Group(); const b = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.5, 0.6), chestMat), l = new THREE.Mesh(new THREE.BoxGeometry(0.92, 0.2, 0.62), gold); l.position.y = 0.35; b.position.y = 0.25; gr.add(b, l); gr.position.set(c.x, c.y, c.z); sc.add(gr); g.chests.push({ x: c.x, y: c.y, z: c.z, got: false, v: c.v, mesh: gr }); }
  g.actWalls = [hm, cm]; g.spires.sort((a: any, b: any) => a.id - b.id);
}

// models and trees (async, loaded after the world is up)
export async function loadActScenery(g: any, base: string) {
  const gl = fixLoader(new GLTFLoader()); gl.setMeshoptDecoder(MeshoptDecoder as any); const sc: THREE.Scene = g.scene, R = rng(93), f = g.q.pr <= 1 ? 0.5 : 1, dark = new THREE.Color(0.24, 0.25, 0.3);
  const jobs: Promise<any>[] = [];
  // cabin diorama (modern props were removed from the file): lift so the cabin floor sits at ground level
  jobs.push(load(gl, base + "hollow_cabin.glb").then((m) => {
    const s = CABIN.s, root = m.scene; root.scale.setScalar(s); root.position.set(CABIN.x, -7 * s, CABIN.z); root.rotation.y = 0.4;
    root.traverse((o: any) => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = false; const mm = o.material; if (mm && mm.color) mm.color.multiplyScalar(/leaf|leaves|foliage|willow/.test(mm.name || "") ? 0.3 : 1.0); if (/leaf|leaves|foliage|willow/.test(mm.name || "")) { mm.alphaTest = 0.45; mm.side = THREE.DoubleSide; } if (mm && mm.emissive) { mm.emissive.set(0.3, 0.3, 0.34); if (mm.map) mm.emissiveMap = mm.map; mm.needsUpdate = true; } } });
    sc.add(root); regAdd(g, "hollow", [root]); const q = new THREE.Vector3(); root.updateMatrixWorld(true);
    // two blocks so the cabin can be climbed: measured from the model: house body x -10..-1, z -5..5 (model space), outlook x 4..7
    const rot = (mx: number, mz: number) => { const c = Math.cos(0.4), sn = Math.sin(0.4); return [CABIN.x + (mx * c + mz * sn) * s, CABIN.z + (-mx * sn + mz * c) * s]; };
    const [hx, hz] = rot(-5.5, 0); const hw = 7.2 * s; g.col.add({ x0: hx - hw, x1: hx + hw, z0: hz - hw, z1: hz + hw, y0: 0, y1: 7 * s, tag: "house" }); const [ox, oz] = rot(5.5, 6.5); g.col.add({ x0: ox - 2.2 * s, x1: ox + 2.2 * s, z0: oz - 2.2 * s, z1: oz + 2.2 * s, y0: 0, y1: 5.2 * s, tag: "house" });
    const L = new THREE.PointLight("#ffb070", 8, 34, 1.5); L.position.set(hx + 4, 4.5, hz + 8); sc.add(L); regAdd(g, "hollow", [], [L]); void q;
  }).catch((e) => console.warn("cabin", e)));
  // the temple
  jobs.push(load(gl, base + "sanctum.glb").then((m) => {
    const root = m.scene; root.scale.setScalar(T_R); root.position.set(C.x, T_Y, C.z);
    root.traverse((o: any) => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = false; const mm = o.material; if (mm && mm.color && !/emit/.test(mm.name || "")) mm.color.multiplyScalar(0.8); } });
    sc.add(root); regAdd(g, "sanct", [root]); const L1 = new THREE.PointLight("#9fb4ff", 6, 60, 1.5); L1.position.set(C.x, 16, C.z + 50); sc.add(L1);
    const L2 = new THREE.PointLight("#8a6bff", 6, 44, 1.5); L2.position.set(0, 6, DAIS.z0 + 10); sc.add(L2); regAdd(g, "sanct", [], [L1, L2]);
  }).catch((e) => console.warn("sanctum", e)));
  // rocky outcrops
  const rocks: [number, number, number, number][] = [[-135, -215, 1.2, 0.5], [60, -190, 1.1, 2], [-20, -300, 1.3, 4], [128, -345, 1.2, 1], [-125, -330, 1.1, 3]];
  jobs.push(load(gl, base + "outcrop.glb").then((m) => { regAdd(g, "hollow", instance(sc, m.scene, rocks.map(([x, z, s, r]) => [x, z, s, r]), new THREE.Color(0.35, 0.36, 0.42), { shadow: false })); for (const [x, z, s] of rocks) g.col.add({ x0: x - 3.6 * s, x1: x + 3.6 * s, z0: z - 3.6 * s, z1: z + 3.6 * s, y0: 0, y1: 1.9 * s, tag: "rock" }); }).catch((e) => console.warn("outcrop", e)));
  // trees through the Hollow and around the Sanctum
  const tall = ["T5_md", "T9_md", "T13_md"], broad = ["T1_md", "T3_md"];
  const place = (n: number, xr: [number, number], zr: [number, number], a: number, b: number) => { const o: number[][] = []; for (let i = 0; i < n; i++) o.push([R.range(xr[0], xr[1]) * (R() < 0.5 ? -1 : 1), R.range(zr[0], zr[1]), R.range(a, b), R.range(0, 6.28)]); return o; };
  const per = tall.map(() => [] as number[][]); place(Math.round(14 * f), [8, 160], [-350, -190], 1, 1.6).forEach((s, i) => per[i % 3].push(s)); place(Math.round(10 * f), [138, 168], [-598, -370], 1, 1.5).forEach((s, i) => per[i % 3].push(s));
  tall.forEach((nm, i) => jobs.push(load(gl, base + nm + ".glb").then((m) => { const hs = per[i].filter((q) => q[1] > -360), ss = per[i].filter((q) => q[1] <= -360); if (hs.length) regAdd(g, "hollow", instance(sc, m.scene, hs, dark, { shadow: false })); if (ss.length) regAdd(g, "sanct", instance(sc, m.scene, ss, dark, { shadow: false })); }).catch(() => {})));
  const bsp = place(Math.round(30 * f), [10, 165], [-352, -188], 1, 1.7); bsp.push(...place(Math.round(10 * f), [140, 170], [-600, -370], 1, 1.7));
  broad.forEach((nm, i) => jobs.push(load(gl, base + nm + ".glb").then((m) => { const a = bsp.filter((_, k) => k % 2 === i), hs = a.filter((q) => q[1] > -360), ss = a.filter((q) => q[1] <= -360); if (hs.length) regAdd(g, "hollow", instance(sc, m.scene, hs, dark)); if (ss.length) regAdd(g, "sanct", instance(sc, m.scene, ss, dark)); }).catch(() => {})));
  await Promise.all(jobs);
}

export function actsGuards(g: any, add: (...a: any[]) => any) {
  const L = (a: number[][]) => a.map((p) => [p[0], p[1]]);
  // Hollow: hunters walking the track and camps
  add("watch", -20, -200, 0, { route: L([[-20, -200], [-20, -340]]) }); add("watch", 20, -340, 0, { route: L([[20, -340], [20, -205]]) }); add("watch", -120, -280, 0, { route: L([[-130, -250], [-110, -330]]) }); add("watch", 120, -270, 0, { route: L([[125, -330], [115, -220]]) });
  add("watch", 0, -290, 0, { route: L([[-60, -290], [60, -290]]) }); add("watch", -70, -215, 0, { route: L([[-70, -215], [-70, -275], [-30, -275]]) });
  add("praet", 30, -250, 0, { route: L([[30, -250], [90, -250]]) });
  for (const [x, z] of [[-130, -255], [112, -296]]) add("marks", x, z, 0, { yaw: R6() });
  // Saffron Bazaar
  add("watch", 200, -270, 0, { route: L([[200, -270], [320, -270]]) }); add("watch", 320, -262, 0, { route: L([[320, -262], [210, -262]]) }); add("watch", 262, -210, 0, { route: L([[230, -215], [300, -215]]) }); add("watch", 262, -330, 0, { route: L([[300, -325], [225, -325]]) }); add("praet", 262, -300, 0, { route: L([[235, -300], [295, -300]]) }); for (const [x, z] of [[190, -205], [335, -340]]) add("marks", x, z, 0, { yaw: R6() });
  // Sanctum courtyard
  add("watch", -60, -380, 0, { route: L([[-60, -380], [60, -380]]) }); add("watch", 60, -385, 0, { route: L([[60, -385], [-60, -385]]) }); add("watch", -100, -420, 0, { route: L([[-100, -420], [-100, -540]]) }); add("watch", 100, -540, 0, { route: L([[100, -540], [100, -420]]) });
  add("watch", -75, -590, 0, { route: L([[-75, -590], [75, -590]]) }); add("watch", 0, -450, 0, { route: L([[-30, -450], [-30, -520]]) }); add("watch", 0, -520, 0, { route: L([[30, -520], [30, -450]]) });
  add("praet", 0, -430, 0, { route: L([[-58, -430], [58, -430]]) }); add("praet", 0, -535, 0, { route: L([[58, -535], [-58, -535]]) }); add("praet", -58, -482, 0, { route: L([[-58, -460], [-58, -505]]) });
  for (const [x, z] of [[-90, -455], [90, -520]]) add("marks", x, z, 0, { yaw: R6() });
}
const R6 = () => Math.random() * 6;

// ================================================ contract logic ================================================
const near = (g: any, o: { x: number; z: number }, r: number) => Math.hypot(g.P.x - o.x, g.P.z - o.z) < r;
const ADV0: Record<string, number> = { docks: 0, clerk: 1, cassian: 2, hollowgate: 3, warden: 4, beacons: 5, confessor: 10, archon: 11, ascent: 7 };
const ASC = [7, 8, 9];
const itemMesh = (g: any, x: number, y: number, z: number, color = "#ffe9a0") => { const m = new THREE.Mesh(new THREE.OctahedronGeometry(0.35), new THREE.MeshBasicMaterial({ color })); m.position.set(x, y + 0.9, z); g.scene.add(m); (g.tempObjs = g.tempObjs || []).push(m); const L = new THREE.PointLight(color, 1.6, 7, 2); L.position.copy(m.position); g.scene.add(L); g.tempObjs.push(L); return m; };

export function startAct(g: any, id: string) {
  const A: any = g.act = {}; g.quietT = 0;
  if (id === "hollowgate") {
    A.item = { x: LODGE.x, z: LODGE.z + 12, y: 0.5, got: false }; A.item.mesh = itemMesh(g, A.item.x, 0.5, A.item.z);
    for (const [dx, dz] of [[-10, 8], [10, 10], [0, 14]]) g.tempG("watch", LODGE.x + dx, LODGE.z + dz, 0, { route: [[LODGE.x + dx, LODGE.z + dz], [LODGE.x + dx + 4, LODGE.z + dz + 3], [LODGE.x + dx - 3, LODGE.z + dz + 4]] });
    g.tempG("marks", LODGE.x + 2, LODGE.z - 2, LODGE.h + 0.35, { yaw: 0 }); g.tempG("praet", LODGE.x - 14, LODGE.z - 8, 0, { yaw: 1 });
  }
  if (id === "warden") {
    const r = [[40, -272], [110, -272], [110, -306], [40, -306]];
    A.boss = g.tempN("official", "brenn", 40, -272, 0, { hp: 40, route: r, spd: 1.5, name: "Warden Rook", look: "trav" }); A.boss.ledger = false;
    g.tempG("watch", 38, -274, 0, { escort: A.boss, off: [-1.8, -1.2], route: r }); g.tempG("marks", 42, -274, 0, { escort: A.boss, off: [1.8, -1.2], route: r });
  }
  if (id === "beacons") { g.beacons.forEach((b: any) => { b.lit = true; b.mesh.visible = true; }); A.n = 0; for (const [x, z] of BEACONS) { g.tempG("watch", x + 4, z + 3, 0, { route: [[x + 4, z + 3], [x - 4, z + 4], [x - 3, z - 4]] }); g.tempG("watch", x - 5, z - 2, 0, { yaw: 2 }); } }
  if (id === "heirloom") { const p = g.col.list.filter((s: any) => s.tag === "house" && s.z1 < -200 && s.z0 > -345 && s.y1 > 6 && Math.abs(s.x0) > 40)[4] || { x0: 60, x1: 70, z0: -300, z1: -290, y1: 8 }; A.item = { x: (p.x0 + p.x1) / 2, z: (p.z0 + p.z1) / 2, y: p.y1, got: false }; A.item.mesh = itemMesh(g, A.item.x, p.y1, A.item.z, "#ffc9e0"); A.wood = g.tempN("informant", "courier", WOODCUTTER.x, WOODCUTTER.z, 0, { hp: 30, name: "Old woodcutter", yaw: 1 }); A.wood.route = null; g.tempG("watch", A.item.x - 12, A.item.z, 0, { route: [[A.item.x - 12, A.item.z], [A.item.x - 12, A.item.z + 10]] }); g.tempG("watch", A.item.x + 12, A.item.z + 4, 0, { yaw: 3 }); }
  if (id === "hunt") { A.n = 0; for (const [x, z] of [[-60, -240], [60, -215], [-90, -320], [100, -280], [20, -335], [-130, -300]]) g.tempG(A.n++ % 2 ? "marks" : "watch", x, z, 0, { yaw: R6(), route: A.n % 2 ? null : [[x, z], [x + 8, z + 6], [x - 4, z + 9]] }); A.n = 0; }
  if (id === "confessor") {
    const r: number[][] = []; for (let i = 0; i < 10; i++) { const a = (i / 10) * 6.283; r.push([C.x + Math.cos(a) * 54, C.z + Math.sin(a) * 54]); }
    A.boss = g.tempN("official", "brenn", r[0][0], r[0][1], 0, { hp: 45, route: r, spd: 1.4, name: "Confessor Maren", look: "doctor" });
    g.tempG("praet", r[0][0] - 1.8, r[0][1] - 1, 0, { escort: A.boss, off: [-1.8, -1.2], route: r }); g.tempG("praet", r[0][0] + 1.8, r[0][1] - 1, 0, { escort: A.boss, off: [1.8, -1.2], route: r });
  }
  if (id === "archon") { A.arming = true; spawnArchon(g); }
  if (id === "bellrun") { A.rr = { t: 0, on: false, n: 0 }; A.flags = PAVILIONS.slice(0, 5).map(([x, z], i) => { const y = 5 + (i % 3) + 0.4; const f = new THREE.Group(), pole = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 3, 6), new THREE.MeshBasicMaterial({ color: "#c9b99a" })); pole.position.y = 1.5; const cl = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 0.8), new THREE.MeshBasicMaterial({ color: "#d94a6a", side: THREE.DoubleSide })); cl.position.set(0.75, 2.5, 0); f.add(pole, cl); f.position.set(x, y, z); g.scene.add(f); (g.tempObjs = g.tempObjs || []).push(f); return { x, y, z, got: false, mesh: f }; }); }
}

export async function spawnArchon(g: any) {
  if (g.boss || g.bossLoading) return; g.bossLoading = true; const m = await g.bossP; if (!m || !g.cur || g.cur.id !== "archon") { g.bossLoading = false; return; }
  m.scale.setScalar(1.18); const d = DAIS;
  const b = g.boss = new Boss(g, m, 0, d.z0 + 8, d.y, { name: "High Archon Severin", hp: 760, dmg: 1.25, spd: 1.08, reach: 4.2, arena: [d.x0 + 1.5, d.x1 - 1.5, d.z0 + 1.5, d.z1 - 1.5], tint: "#aab6ff", glow: "#7a5bff" });
  g.guards.push(b); (g.temp = g.temp || []).push(b); g.tempG("praet", -9, d.z1 + 5, 0, { yaw: 0 }); g.tempG("praet", 9, d.z1 + 5, 0, { yaw: 0 }); g.tempG("marks", -9, d.z1 + 12, 8, { yaw: 0 }); g.bus.emit("bossReady");
}
export function summonArchon(g: any) { g.toast("The Archon calls his Praetorians!"); g.sound.boss(); for (const [x, z] of [[-8, DAIS.z0 + 3], [8, DAIS.z0 + 3], [0, DAIS.z1 - 3]]) { const gd = g.tempG("praet", x, z, DAIS.y, { yaw: 0 }); gd.state = "combat"; gd.aware = 1; } }

export function advanceAct(g: any) {
  const id = g.cur && g.cur.id; if (!id || !g.cur) return; const st = g.cur.step, sp = g.spires;
  if (id === "ascent") { if (st < 3 && sp[ASC[st]] && sp[ASC[st]].done) g.setStep(st + 1); return; }
  if (st === 0 && ADV0[id] != null && sp[ADV0[id]] && sp[ADV0[id]].done && id !== "docks" && id !== "clerk" && id !== "cassian") g.setStep(1);
}

export function markersAct(g: any, id: string, st: number, m: any[]) {
  const sp = g.spires, A = g.act || {};
  if (id === "hollowgate") { if (st === 0) m.push({ x: sp[3].x, z: sp[3].z, y: 0, label: "Gatewatch Spire" }); else if (st === 1 && A.item && !A.item.got) m.push({ x: A.item.x, z: A.item.z, y: 1, label: "Route map" }); else if (st === 2) m.push({ x: 0, z: -140, y: 0, label: "North gate" }); }
  if (id === "warden") { if (st === 0) m.push({ x: sp[4].x, z: sp[4].z, y: 0, label: "Millwheel Spire" }); else if (st === 1 && A.boss) m.push({ x: A.boss.x, z: A.boss.z, y: 2, label: "Warden Rook", live: A.boss }); else if (st === 2 && A.boss) m.push({ x: A.boss.x, z: A.boss.z, y: 0.5, label: "Take the signet" }); else if (st === 3) m.push({ x: 0, z: -140, y: 0, label: "Leave the Hollow" }); }
  if (id === "beacons") { if (st === 0) m.push({ x: sp[5].x, z: sp[5].z, y: 0, label: "Cairn Spire" }); else if (st === 1) g.beacons.forEach((b: any, i: number) => { if (b.lit) m.push({ x: b.x, z: b.z, y: 3, label: "Beacon " + (i + 1) }); }); else if (st === 2) m.push({ x: 0, z: -190, y: 0, label: "Hollow road" }); }
  if (id === "heirloom") { if (st === 0 && A.item && !A.item.got) m.push({ x: A.item.x, z: A.item.z, y: A.item.y + 1, label: "Locket" }); else if (st === 1 && A.wood) m.push({ x: A.wood.x, z: A.wood.z, y: 2, label: "Old woodcutter" }); }
  if (id === "hunt") m.push({ x: 0, z: -270, y: 0, label: "The Hollow" });
  if (id === "ascent") { if (st < 3) m.push({ x: sp[ASC[st]].x, z: sp[ASC[st]].z, y: 0, label: sp[ASC[st]].name }); else m.push({ x: C.x, z: C.z - 40, y: 20, label: "Sanctum terrace" }); }
  if (id === "confessor") { if (st === 0) m.push({ x: sp[10].x, z: sp[10].z, y: 0, label: "Choir Spire" }); else if (st === 1 && A.boss) m.push({ x: A.boss.x, z: A.boss.z, y: 2, label: "Confessor Maren", live: A.boss }); else if (st === 2 && A.boss) m.push({ x: A.boss.x, z: A.boss.z, y: 0.5, label: "Take the key" }); else if (st === 3) m.push({ x: 0, z: -372, y: 0, label: "Leave the Sanctum" }); }
  if (id === "archon") { if (st === 0) m.push({ x: sp[11].x, z: sp[11].z, y: 0, label: "Sunless Spire" }); else if (st === 1) m.push({ x: 0, z: (DAIS.z0 + DAIS.z1) / 2, y: 3, label: "The dais" }); else if (st === 2 && g.boss) m.push({ x: g.boss.x, z: g.boss.z, y: 4, label: "High Archon Severin", live: g.boss }); }
  if (id === "bellrun" && A.flags) for (const f of A.flags) if (!f.got) m.push({ x: f.x, z: f.z, y: f.y + 3, label: "Flag" });
}

export function updateAct(g: any, id: string, dt: number) {
  advanceAct(g); const c = g.cur, P = g.P, st = c.step, A = g.act || (g.act = {}), calm = () => { const busy = g.guards.some((o: any) => !o.dead && (o.state === "combat" || o.state === "search")); g.quietT = busy ? 0 : g.quietT + dt; return g.quietT > 6; };
  if (id === "hollowgate") { if (st === 1 && A.item && !A.item.got) A.item.mesh.rotation.y += dt * 2; if (st === 2 && P.z > -146 && Math.abs(P.x) < 70) g.setStep(3); }
  if (id === "warden") { if (st === 1 && A.boss && A.boss.dead) g.setStep(2, "Take Rook's signet"); if (st === 3 && calm() && Math.hypot(P.x - A.boss.x, P.z - A.boss.z) > 40) g.setStep(4); if (st === 3 && P.z > -146) g.setStep(4); }
  if (id === "beacons") { if (st === 2 && P.z > -200 && Math.abs(P.x) < 80) g.setStep(3); }
  if (id === "heirloom") { if (st === 0 && A.item && !A.item.got) A.item.mesh.rotation.y += dt * 2; if (A.wood && A.wood.dead) return g.failContract("The woodcutter died."); }
  if (id === "ascent") { if (st === 3 && P.y > 19 && Math.hypot(P.x - C.x, P.z - C.z) < 44) g.setStep(4); }
  if (id === "confessor") { if (st === 1 && A.boss && A.boss.dead) g.setStep(2, "Take the Sanctum Key"); if (st === 3 && calm() && Math.hypot(P.x - A.boss.x, P.z - A.boss.z) > 45) g.setStep(4); if (st === 3 && P.z > -366) g.setStep(4); }
  if (id === "archon") {
    if (st === 1 && P.x > DAIS.x0 && P.x < DAIS.x1 && P.z > DAIS.z0 && P.z < DAIS.z1 && P.y > 1.4) { g.setStep(2, "High Archon Severin awaits"); if (g.boss) { g.boss.active = true; g.boss.state = "combat"; g.sound.boss(); g.bus.emit("bossFight"); g.bossT = 0; } }
    if (st === 2 && g.boss && g.boss.dead) { g.save.stats.archon = 1; g.setStep(3); } if (st === 2 && !g.boss) spawnArchon(g);
  }
  if (id === "bellrun" && A.flags) { const r = A.rr; if (r.on) { r.t += dt; if (r.t > 120) return g.failContract("Out of time."); } for (const f of A.flags) { f.mesh.rotation.y += dt; if (!f.got && Math.hypot(P.x - f.x, P.z - f.z) < 1.8 && Math.abs(P.y - f.y) < 1.6) { f.got = true; f.mesh.visible = false; g.sound.pick(); r.on = true; r.n++; g.toast(`Flag ${r.n} / 5`); if (r.n >= 5) return g.completeContract(); g.setMarkers(); } } }
}

export function huntKill(g: any, k: any, how: string) { const A = g.act; if (!A || !g.cur || g.cur.id !== "hunt" || k.role || k.z > -185) return; if (["stealth", "poison", "air", "ledge", "hay", "knife"].includes(how)) { A.n++; g.toast(`Hunter ${A.n} / 5`); if (A.n >= 5) g.completeContract(); } }

export function interactAct(g: any): boolean {
  const A = g.act, id = g.cur && g.cur.id; if (!A || !id) return false;
  if (A.item && !A.item.got && near(g, A.item, 2.6) && Math.abs(g.P.y - A.item.y) < 2.5) { A.item.got = true; A.item.mesh.visible = false; g.sound.pick(); g.toast(id === "hollowgate" ? "Route map stolen" : "Locket recovered"); g.setStep(id === "hollowgate" ? 2 : 1); return true; }
  if (id === "heirloom" && g.cur.step === 1 && A.wood && near(g, A.wood, 3)) { g.sound.pick(); g.toast("The woodcutter weeps: 'Thank you.'"); g.completeContract(); return true; }
  if (id === "beacons" && g.cur.step === 1) for (const b of g.beacons) if (b.lit && near(g, b, 3.2)) { b.lit = false; b.mesh.visible = false; g.sound.thud(0.3); A.n++; g.toast(`Beacon doused ${A.n} / 4`); if (A.n >= 4) g.setStep(2); else g.setMarkers(); return true; }
  if ((id === "warden" && g.cur.step === 2) || (id === "confessor" && g.cur.step === 2)) { const b = A.boss; if (b && b.dead && !b.looted && near(g, b, 2.6)) { b.looted = true; g.sound.pick(); g.toast(id === "warden" ? "You take Rook's signet" : "You take the Sanctum Key"); g.setStep(3); return true; } }
  return false;
}
export function promptAct(g: any): string {
  const A = g.act, id = g.cur && g.cur.id; if (!A || !id) return "";
  if (A.item && !A.item.got && near(g, A.item, 2.6) && Math.abs(g.P.y - A.item.y) < 2.5) return id === "hollowgate" ? "[E] Take the route map" : "[E] Take the locket";
  if (id === "heirloom" && g.cur.step === 1 && A.wood && near(g, A.wood, 3)) return "[E] Give the woodcutter his locket";
  if (id === "beacons" && g.cur.step === 1) for (const b of g.beacons) if (b.lit && near(g, b, 3.2)) return "[E] Douse the beacon";
  if ((id === "warden" || id === "confessor") && g.cur.step === 2 && A.boss && A.boss.dead && !A.boss.looted && near(g, A.boss, 2.6)) return id === "warden" ? "[E] Take Rook's signet" : "[E] Take the Sanctum Key";
  return "";
}
