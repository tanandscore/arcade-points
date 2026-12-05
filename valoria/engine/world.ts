// Valoria Harbor Quarter: procedural Renaissance port city (merged meshes, canvas textures), collision boxes, spires, haystacks, chests, props.
import * as THREE from "three";
import { rng, clamp } from "./util";

export const P = 36, STREETS = [-108, -72, -36, 0, 36, 72, 108], BOUND = 138, SEA_Z = 134;
// real-art images (from the tavern model), loaded before the world is built; every generator falls back to its painted version if one is missing
export let ART: any = {};
export const MAP = { x0: -176, z0: -630, w: 526, h: 795 }; // plan / minimap rectangle (harbor at the south end, Ashwood Hollow in the middle, Cathedral precinct in the north)
export async function loadArt(base: string) {
  const names: Record<string, string> = { plaster: "Plaster", stone: "Stone_01", cobble: "Stone_03", roof: "Roof_tiles_1", wood: "Wood_02", dstone: "dwarf_stone", droof: "dwarf_roof", band: "temple_band", mandala: "temple_mandala" };
  await Promise.all(Object.entries(names).map(([k, f]) => new Promise<void>((res) => { const im = new Image(); im.onload = () => { ART[k] = im; res(); }; im.onerror = () => res(); im.src = base + "tex/" + f + ".jpg"; })));
}
const cv = (w, h, f) => { const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"); f(g, w, h); g.globalCompositeOperation = "multiply"; g.fillStyle = "#aab4d0"; g.fillRect(0, 0, w, h); g.globalCompositeOperation = "source-over"; const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
const noise = (g, w, h, n, a) => { for (let i = 0; i < n; i++) { const v = Math.random() * a; g.fillStyle = `rgba(${Math.random() < 0.5 ? "0,0,0" : "255,255,255"},${v})`; g.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 3, 1 + Math.random() * 3); } };

// one wall tile = 4 m wide x 3.5 m tall: stone plinth is not drawn, shuttered window + plaster
function facade(base, shutter, lit = false) { return cv(256, 224, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h); if (ART.plaster) { g.globalCompositeOperation = "multiply"; g.drawImage(ART.plaster, 0, 0, w, h); g.globalCompositeOperation = "source-over"; g.fillStyle = "rgba(255,255,255,0.12)"; g.fillRect(0, 0, w, h); } noise(g, w, h, 2200, 0.1); g.fillStyle = "rgba(0,0,0,0.12)"; g.fillRect(0, h - 10, w, 10); const wx = 88, wy = 40, ww = 80, wh = 116; g.fillStyle = "#22262c"; g.fillRect(wx - 6, wy - 6, ww + 12, wh + 12); g.fillStyle = "#e8d9b0"; g.fillRect(wx - 10, wy - 12, ww + 20, 8); const gl = g.createLinearGradient(0, wy, 0, wy + wh); if (lit) { gl.addColorStop(0, "#f0b45a"); gl.addColorStop(1, "#9a4a1c"); } else { gl.addColorStop(0, "#41566e"); gl.addColorStop(1, "#1f2c3c"); } g.fillStyle = gl; g.fillRect(wx, wy, ww, wh); g.fillStyle = "#f2c878"; g.globalAlpha = 0.5; g.fillRect(wx + 6, wy + 10, 28, 40); g.globalAlpha = 1; g.fillStyle = shutter; g.fillRect(wx - 26, wy, 22, wh); g.fillRect(wx + ww + 4, wy, 22, wh); g.fillStyle = "rgba(0,0,0,0.25)"; for (let i = 0; i < 9; i++) { g.fillRect(wx - 26, wy + 6 + i * 12, 22, 2); g.fillRect(wx + ww + 4, wy + 6 + i * 12, 22, 2); } g.fillStyle = "#222"; g.fillRect(wx, wy + wh / 2 - 1, ww, 3); g.fillRect(wx + ww / 2 - 1, wy, 3, wh); }); }
const stoneTex = () => cv(512, 512, (g, w, h) => { if (ART.stone) { g.drawImage(ART.stone, 0, 0, w, h); return; }
  g.fillStyle = "#4a463f"; g.fillRect(0, 0, w, h); let row = 0;
  for (let y = 0; y < h; y += 28 + (row % 3) * 4, row++) { const rh = 28 + (row % 3) * 4; let x = -((row * 37) % 70); while (x < w) { const bw = 46 + Math.random() * 56, v = 120 + Math.random() * 62, t = Math.random() * 10; g.fillStyle = `rgb(${v + t},${v - 4},${v - 16 - t})`; g.fillRect(x + 2, y + 2, bw - 4, rh - 4); g.fillStyle = "rgba(255,255,255,0.07)"; g.fillRect(x + 2, y + 2, bw - 4, 3); g.fillStyle = "rgba(0,0,0,0.22)"; g.fillRect(x + 2, y + rh - 5, bw - 4, 3); x += bw; } }
  for (let i = 0; i < 55; i++) { const x = Math.random() * w, ln = 40 + Math.random() * 160, gr = g.createLinearGradient(x, 0, x, ln); gr.addColorStop(0, "rgba(10,12,16,0.35)"); gr.addColorStop(1, "rgba(10,12,16,0)"); g.fillStyle = gr; g.fillRect(x, Math.random() * h * 0.5, 4 + Math.random() * 10, ln); }
  for (let i = 0; i < 18; i++) { const x = Math.random() * w, y = Math.random() * h, r = 20 + Math.random() * 50, gr = g.createRadialGradient(x, y, 2, x, y, r); gr.addColorStop(0, "rgba(40,66,36,0.32)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
  noise(g, w, h, 5000, 0.14);
});
const roofTex = () => cv(256, 256, (g, w, h) => { if (ART.roof) { g.drawImage(ART.roof, 0, 0, w, h);  return; } g.fillStyle = "#6a2f1e"; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 16) for (let x = (y / 16) % 2 ? -12 : 0; x < w; x += 24) { const v = Math.random() * 40; g.fillStyle = `rgb(${150 + v},${64 + v * 0.5},${40 + v * 0.3})`; g.beginPath(); g.arc(x + 12, y + 2, 12, 0, Math.PI); g.fill(); g.fillStyle = "rgba(0,0,0,0.22)"; g.fillRect(x, y + 13, 24, 3); } });
const cobbleTex = () => cv(256, 256, (g, w, h) => { if (ART.cobble) { g.drawImage(ART.cobble, 0, 0, w, h);  return; } g.fillStyle = "#615c55"; g.fillRect(0, 0, w, h); for (let i = 0; i < 260; i++) { const x = Math.random() * w, y = Math.random() * h, v = 80 + Math.random() * 60; g.fillStyle = `rgb(${v},${v - 4},${v - 10})`; g.beginPath(); g.ellipse(x, y, 9 + Math.random() * 6, 7 + Math.random() * 4, Math.random() * 3, 0, 6.3); g.fill(); } noise(g, w, h, 1500, 0.12); });
const plazaTex = () => cv(512, 512, (g, w, h) => {
  g.fillStyle = "#3b3a3a"; g.fillRect(0, 0, w, h);
  // irregular worn flagstones, darker grout, moss and damp patches
  for (let y = 0; y < h; y += 64) { let x = -Math.random() * 60; while (x < w) { const sw = 50 + Math.random() * 70, v = 82 + Math.random() * 46; g.fillStyle = `rgb(${v},${v - 3},${v - 8})`; g.fillRect(x + 2, y + 2, sw - 4, 60); g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(x + 2, y + 56, sw - 4, 6); g.fillStyle = "rgba(255,255,255,0.06)"; g.fillRect(x + 2, y + 2, sw - 4, 3); x += sw; } }
  for (let i = 0; i < 40; i++) { const x = Math.random() * w, y = Math.random() * h, r = 14 + Math.random() * 40; const gr = g.createRadialGradient(x, y, 2, x, y, r); const moss = Math.random() < 0.5; gr.addColorStop(0, moss ? "rgba(40,70,40,0.35)" : "rgba(10,15,25,0.4)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2); }
  g.strokeStyle = "rgba(0,0,0,0.5)"; g.lineWidth = 1; for (let i = 0; i < 26; i++) { let x = Math.random() * w, y = Math.random() * h; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 5; k++) { x += (Math.random() - 0.5) * 30; y += (Math.random() - 0.5) * 30; g.lineTo(x, y); } g.stroke(); }
  noise(g, w, h, 5000, 0.12);
});
const woodTex = () => cv(128, 128, (g, w, h) => { if (ART.wood) { g.drawImage(ART.wood, 0, 0, w, h);  return; } g.fillStyle = "#6b4a2c"; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 16) { g.fillStyle = `rgb(${90 + Math.random() * 30},${60 + Math.random() * 20},${30})`; g.fillRect(0, y + 1, w, 14); g.fillStyle = "rgba(0,0,0,0.3)"; g.fillRect(0, y, w, 1); } noise(g, w, h, 600, 0.12); });
const hayTex = () => cv(128, 128, (g, w, h) => { g.fillStyle = "#c9a649"; g.fillRect(0, 0, w, h); for (let i = 0; i < 900; i++) { g.strokeStyle = `rgba(${120 + Math.random() * 100},${90 + Math.random() * 80},30,0.7)`; g.beginPath(); const x = Math.random() * w, y = Math.random() * h; g.moveTo(x, y); g.lineTo(x + Math.random() * 14 - 7, y + Math.random() * 14 - 7); g.stroke(); } });

export function makeTextures() {
  const T: any = { stone: stoneTex(), roof: roofTex(), cobble: cobbleTex(), plaza: plazaTex(), wood: woodTex(), hay: hayTex() };
  const fac = [["#d9b98a", "#3f6a58"], ["#d9a08a", "#2f4f78"], ["#e7dcc0", "#7a3a2a"], ["#bfc79a", "#4a3a5a"], ["#cfa66a", "#2e5a50"]]; T.fac = fac.map(([a, b], i) => facade(a, b, i % 2 === 0)); return T;
}

// merged box builder: uv in world metres so textures never stretch
export class Builder { m: any; 
  constructor() { this.m = {}; }
  get(k) { return this.m[k] || (this.m[k] = { p: [], n: [], u: [], i: [] }); }
  quad(k, a, b, c, d, nx, ny, nz, ua, va, ub, vb) { const o = this.get(k), s = o.p.length / 3; o.p.push(...a, ...b, ...c, ...d); for (let i = 0; i < 4; i++) o.n.push(nx, ny, nz); o.u.push(ua, va, ub, va, ub, vb, ua, vb); o.i.push(s, s + 1, s + 2, s, s + 2, s + 3); }
  box(k, x0, y0, z0, x1, y1, z1, o: any = {}) { const U = o.u || 4, V = o.v || 3.5, side = o.side || k, top = o.top || k;
    const sx = (x1 - x0) / U, sz = (z1 - z0) / U, sy = (y1 - y0) / V, ox = o.ox || 0;
    this.quad(side, [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], 0, 0, 1, 0, 0, sx, sy);
    this.quad(side, [x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], 0, 0, -1, 0, 0, sx, sy);
    this.quad(side, [x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], 1, 0, 0, 0, 0, sz, sy);
    this.quad(side, [x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], -1, 0, 0, 0, 0, sz, sy);
    if (!o.notop) this.quad(top, [x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], 0, 1, 0, 0, 0, (x1 - x0) / (o.tu || 3), (z1 - z0) / (o.tu || 3)); }
  mesh(mats) { const g = new THREE.Group(); for (const k in this.m) { const o = this.m[k], bg = new THREE.BufferGeometry(); bg.setAttribute("position", new THREE.Float32BufferAttribute(o.p, 3)); bg.setAttribute("normal", new THREE.Float32BufferAttribute(o.n, 3)); bg.setAttribute("uv", new THREE.Float32BufferAttribute(o.u, 2)); bg.setIndex(o.i); const me = new THREE.Mesh(bg, mats[k]); me.castShadow = me.receiveShadow = true; g.add(me); } return g; }
}

export function buildWorld(scene, T, seed = 7) {
  const R = rng(seed), B = new Builder(), solids = [], spires = [], hay = [], chests = [], posters = [], props = [], plots = [], lamps = [];
  const SPIRE_AT: [string, number, number, number, number][] = [["Dockwatch Spire", 61.5, 82.5, 72.5, 82.5], ["Millhouse Spire", -97.5, 25.5, -108, 25.5], ["Customs Spire", 97.5, -25.5, 108, -25.5]];
  const mats = { stone: new THREE.MeshStandardMaterial({ map: T.stone, roughness: 0.92 }), roof: new THREE.MeshStandardMaterial({ map: T.roof, roughness: 0.85 }), wood: new THREE.MeshStandardMaterial({ map: T.wood, roughness: 0.9 }), plaza: new THREE.MeshStandardMaterial({ map: T.plaza, roughness: 0.9 }), cobble: new THREE.MeshStandardMaterial({ map: T.cobble, roughness: 1 }) };
  T.fac.forEach((t, i) => { mats["f" + i] = new THREE.MeshStandardMaterial({ map: t, roughness: 0.95 }); });
  const solid = (x0, z0, x1, z1, y1, tag, y0 = 0) => { const s = { x0, x1, z0, z1, y0, y1, tag }; solids.push(s); return s; };
  // ---- blocks of terraced houses (2 x 2 plots with 2 m alleys so rooftop jumps work)
  for (let bx = 0; bx < 6; bx++) for (let bz = 0; bz < 6; bz++) {
    if ((bx === 2 || bx === 3) && (bz === 2 || bz === 3)) continue;           // central plaza
    const cx = (bx - 2.5) * P, cz = (bz - 2.5) * P, warehouse = bz === 5;
    for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) {
      const x0 = cx - 14 + a * 15, z0 = cz - 14 + b * 15, x1 = x0 + 13, z1 = z0 + 13;
      if (SPIRE_AT.some(([, sx, sz]) => sx > x0 && sx < x1 && sz > z0 && sz < z1)) continue;
      const h = warehouse ? 8 + R.int(0, 1) * 3 : 9 + R.int(0, 2) * 3, f = "f" + R.int(0, 4);
      B.box(warehouse ? "stone" : f, x0, 0, z0, x1, h, z1, { top: "roof", tu: 3 }); B.box("stone", x0 - 0.25, h, z0 - 0.25, x1 + 0.25, h + 0.35, z1 + 0.25, { notop: false, top: "roof", u: 2, v: 0.4 });
      solid(x0, z0, x1, z1, h + 0.35, "house"); plots.push({ x0, z0, x1, z1, h });
      if (R.range(0, 1) < 0.5) { const px = x0 + R.range(2, 8), pz = z0 + R.range(2, 8); B.box("stone", px, h + 0.35, pz, px + 1.4, h + 2.6, pz + 1.4, { u: 1.4, v: 2 }); solid(px, pz, px + 1.4, pz + 1.4, h + 2.6, "chimney"); }
      if (R.range(0, 1) < 0.35) { props.push({ k: "garden", x: x0 + 6.5, z: z0 + 6.5, y: h + 0.35 }); }
      if (R.range(0, 1) < 0.5) lamps.push([x0 + 6.5, h + 0.4, z1 + 0.4]);
    }
  }
  // ---- ground
  const gm = new THREE.Mesh(new THREE.PlaneGeometry(330, 330), new THREE.MeshStandardMaterial({ map: T.cobble, roughness: 1 })); T.cobble.repeat.set(330 / 5, 330 / 5); gm.rotation.x = -Math.PI / 2; gm.position.set(0, 0, 0); gm.receiveShadow = true; scene.add(gm);
  const pz = new THREE.Mesh(new THREE.PlaneGeometry(64, 64), mats.plaza); T.plaza.repeat.set(8, 8); pz.rotation.x = -Math.PI / 2; pz.position.y = 0.03; pz.receiveShadow = true; scene.add(pz);
  // ---- fountain + market stalls in the plaza
  B.box("stone", -4, 0, -4, 4, 0.9, 4, { u: 2, v: 1 }); B.box("stone", -1, 0.9, -1, 1, 3.2, 1, { u: 1, v: 1 }); B.box("stone", -2, 3.2, -2, 2, 3.6, 2, { u: 2, v: 1 }); solid(-4, -4, 4, 4, 0.9, "fountain");
  const stall = (x, z, c) => { B.box("wood", x, 0, z, x + 3.2, 1.0, z + 2, { u: 1, v: 1 }); for (const [dx, dz] of [[0, 0], [3, 0], [0, 1.8], [3, 1.8]]) B.box("wood", x + dx, 1, z + dz, x + dx + 0.2, 2.8, z + dz + 0.2, { u: 1, v: 2, notop: true }); B.box("f" + c, x - 0.3, 2.8, z - 0.3, x + 3.5, 3.0, z + 2.3, { u: 4, v: 1, top: "f" + c }); solid(x, z, x + 3.2, z + 2, 1.0, "stall"); };
  [[-26, -20, 0], [-26, -6, 1], [-26, 8, 3], [22, -22, 2], [22, -8, 4], [22, 6, 0], [-12, 22, 1], [4, 22, 2]].forEach(([x, z, c]) => stall(x, z, c));
  // ---- quay, piers, harbour wall
  B.box("stone", -138, 0, 108 + 4, 138, 0.5, SEA_Z, { u: 3, v: 1, top: "plaza", tu: 4 }); solid(-138, 112, 138, SEA_Z, 0.5, "quay");
  for (const px of [-90, -30, 30, 66]) { B.box("wood", px - 3, 0, SEA_Z, px + 3, 0.5, SEA_Z + 40, { u: 2, v: 1, top: "wood", tu: 2 }); solid(px - 3, SEA_Z, px + 3, SEA_Z + 40, 0.5, "pier"); }
  // ---- sync spires (bell towers) with perch beam
  SPIRE_AT.forEach(([name, x, z, hx, hz], i) => { const s = 6, H = 38; B.box("stone", x - s / 2, 0, z - s / 2, x + s / 2, H, z + s / 2, { u: 2.6, v: 3.5 }); B.box("stone", x - s / 2 - 0.5, H, z - s / 2 - 0.5, x + s / 2 + 0.5, H + 0.5, z + s / 2 + 0.5, { u: 3, v: 0.5 }); for (const [dx, dz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) B.box("wood", x + dx * 2.3 - 0.2, H + 0.5, z + dz * 2.3 - 0.2, x + dx * 2.3 + 0.2, H + 4.2, z + dz * 2.3 + 0.2, { u: 1, v: 2, notop: true }); B.box("roof", x - 3.2, H + 4.2, z - 3.2, x + 3.2, H + 4.6, z + 3.2, { u: 3, v: 1 }); B.box("wood", x - 4.2, H + 1.6, z - 0.3, x + 4.2, H + 1.9, z + 0.3, { u: 2, v: 1 });
    solid(x - s / 2, z - s / 2, x + s / 2, z + s / 2, H + 0.5, "spire"); spires.push({ id: i, name, x, y: H + 0.5, z, h: H, done: false });
    hay.push({ x: hx, z: hz, r: 3.4, y: 0, tower: i }); });
  // ---- scattered haystacks / straw carts (landing + hiding)
  [[-104, 118], [-54, -36], [-72, 54], [36, 54], [72, -18], [-18, 72], [18, -72], [90, 18], [-108, -18], [54, -90], [-36, 90], [0, 54]].forEach(([x, z]) => hay.push({ x: x + 4, z: z + 4, r: 2.4, y: 0, hide: true }));
  // ---- treasure chests (rooftops and alley dead ends)
  const pick = (n) => { const out = []; const pool = plots.slice().sort(() => R() - 0.5); for (let i = 0; i < n && i < pool.length; i++) { const p = pool[i]; out.push({ x: (p.x0 + p.x1) / 2 + R.range(-3, 3), z: (p.z0 + p.z1) / 2 + R.range(-3, 3), y: p.h + 0.35, got: false, v: 100 + R.int(0, 4) * 50 }); } return out; };
  chests.push(...pick(8));
  // ---- wanted posters on house walls near plaza streets
  [[-18, -36 + 0.2, 0], [18, -36 + 0.2, 0], [-54, 18, 1], [54, 18, 3]].forEach(([x, z, i]) => posters.push({ x, y: 1.8, z: z + (i === 0 ? 0 : 0), torn: false }));
  const city = B.mesh(mats); scene.add(city);
  // ---- props: rooftop gardens (soft foliage), lamps, laundry
  const gardenMat = new THREE.MeshStandardMaterial({ color: "#3e6b2e", roughness: 1 }), pot = new THREE.MeshStandardMaterial({ color: "#8a4a2a" });
  for (const p of props) { const g = new THREE.Mesh(new THREE.BoxGeometry(3.4, 0.9, 1.4), gardenMat); g.position.set(p.x, p.y + 0.45, p.z); g.castShadow = true; scene.add(g); const t = new THREE.Mesh(new THREE.BoxGeometry(3.6, 0.3, 1.6), pot); t.position.set(p.x, p.y + 0.15, p.z); scene.add(t); }
  const hayMat = new THREE.MeshStandardMaterial({ map: T.hay, roughness: 1 }), cartWood = new THREE.MeshStandardMaterial({ map: T.wood });
  for (const h of hay) { const g = new THREE.Group(); const body = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.9, 2.2), cartWood); body.position.y = 0.55; const pile = new THREE.Mesh(new THREE.SphereGeometry(1.6, 12, 8), hayMat); pile.scale.set(1.1, 0.75, 0.85); pile.position.y = 1.35; pile.castShadow = true; g.add(body, pile); g.position.set(h.x, 0, h.z); g.rotation.y = R() * 3; scene.add(g); h.mesh = g; }
  const chestMat = new THREE.MeshStandardMaterial({ color: "#7a4a1a", roughness: 0.7, metalness: 0.1 }), gold = new THREE.MeshStandardMaterial({ color: "#e2b04a", emissive: "#6a4a10", emissiveIntensity: 0.6 });
  for (const c of chests) { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.5, 0.6), chestMat), l = new THREE.Mesh(new THREE.BoxGeometry(0.92, 0.2, 0.62), gold); l.position.y = 0.35; b.position.y = 0.25; g.add(b, l); g.position.set(c.x, c.y, c.z); scene.add(g); c.mesh = g; }
  const postM = new THREE.MeshStandardMaterial({ color: "#e8d9b0", emissive: "#3a2a10", emissiveIntensity: 0.5 });
  for (const w of posters) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.6), postM); m.position.set(w.x, w.y + 0.8, w.z + 0.05); scene.add(m); w.mesh = m; }
  const lampM = new THREE.MeshBasicMaterial({ color: "#ffc66a" }), lg = new THREE.SphereGeometry(0.22, 6, 6), lamp = new THREE.InstancedMesh(lg, lampM, lamps.length); lamps.forEach((l, i) => { const m = new THREE.Matrix4().setPosition(l[0], l[1] + 1.2, l[2]); lamp.setMatrixAt(i, m); }); scene.add(lamp);
  // ---- sea, sky
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(900, 520, 60, 40), new THREE.ShaderMaterial({ uniforms: { t: { value: 0 }, c1: { value: new THREE.Color("#06141f") }, c2: { value: new THREE.Color("#46607f") } }, vertexShader: "uniform float t; varying vec3 vp; varying float h; void main(){ vec3 p=position; h=sin(p.x*0.06+t*1.1)*0.18+sin(p.y*0.09+t*0.8)*0.14; p.z+=h; vp=(modelMatrix*vec4(p,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(p,1.);}", fragmentShader: "uniform vec3 c1; uniform vec3 c2; uniform float t; varying vec3 vp; varying float h; void main(){ float f=clamp(0.5+h*1.6+sin(vp.x*0.5+t*2.)*0.08,0.,1.); vec3 col=mix(c1,c2,pow(f,3.)*0.55); float d=distance(vp,cameraPosition); col=mix(col,vec3(0.04,0.055,0.08),clamp(d/700.-0.1,0.,1.)); gl_FragColor=vec4(col,1.);}" }));
  sea.rotation.x = -Math.PI / 2; sea.position.set(0, -0.8, SEA_Z + 240); scene.add(sea);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(1500, 24, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, vertexShader: "varying vec3 d; void main(){ d=normalize(position); gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.);}", fragmentShader: "varying vec3 d; float hs(vec3 p){ return fract(sin(dot(floor(p*520.),vec3(12.9898,78.233,37.719)))*43758.5453); } void main(){ float h=clamp(d.y,0.,1.); vec3 hor=vec3(0.30,0.14,0.17), mid=vec3(0.09,0.09,0.20), top=vec3(0.014,0.016,0.075); vec3 c=mix(hor,mid,smoothstep(0.0,0.22,h)); c=mix(c,top,smoothstep(0.18,0.7,h)); c+=vec3(0.22,0.10,0.04)*pow(max(1.-h*3.,0.),2.)*0.5; vec3 md=normalize(vec3(-0.45,0.34,0.82)); float m=dot(d,md); c+=vec3(0.55,0.65,0.85)*smoothstep(0.9993,0.9997,m); c+=vec3(0.30,0.26,0.42)*pow(max(m,0.),40.)*0.9; float s=step(0.9982,hs(d)); c+=vec3(0.8,0.85,1.)*s*smoothstep(0.1,0.5,h)*0.8; float cl=sin(d.x*6.+d.z*3.)*sin(d.z*5.-d.x*2.)*0.5+0.5; c=mix(c,hor*0.9+vec3(0.02,0.03,0.07),cl*0.3*smoothstep(0.05,0.5,h)*(1.-smoothstep(0.5,0.9,h))); gl_FragColor=vec4(c,1.);}" }));
  scene.add(sky);
  // ---- bounds as solid walls so nothing leaves the quarter
  return { solids, spires, hay, chests, posters, plots, sea, sky, city, solid, lamps };
}

// collision grid ----------------------------------------------------------------------------
export class Colliders { list: any; c: any; m: any; _s: any; 
  constructor(list, cell = 16) { this.list = list; this.c = cell; this.m = new Map(); list.forEach((s, i) => { for (let x = Math.floor(s.x0 / cell); x <= Math.floor(s.x1 / cell); x++) for (let z = Math.floor(s.z0 / cell); z <= Math.floor(s.z1 / cell); z++) { const k = x * 4096 + z; let a = this.m.get(k); if (!a) this.m.set(k, a = []); a.push(s); } }); }
  add(s) { this.list.push(s); const cell = this.c; for (let x = Math.floor(s.x0 / cell); x <= Math.floor(s.x1 / cell); x++) for (let z = Math.floor(s.z0 / cell); z <= Math.floor(s.z1 / cell); z++) { const k = x * 4096 + z; let a = this.m.get(k); if (!a) this.m.set(k, a = []); a.push(s); } }
  near(x, z, r, cb) { const c = this.c, seen = this._s || (this._s = new Set()); seen.clear(); for (let ix = Math.floor((x - r) / c); ix <= Math.floor((x + r) / c); ix++) for (let iz = Math.floor((z - r) / c); iz <= Math.floor((z + r) / c); iz++) { const a = this.m.get(ix * 4096 + iz); if (!a) continue; for (const s of a) { if (seen.has(s)) continue; seen.add(s); cb(s); } } }
  // top of the highest solid under a circle whose feet are at fy (only those we can stand on: top <= fy + step)
  groundAt(x, z, r, fy, step = 0.55) { let g = 0; this.near(x, z, r, (s) => { if (x + r > s.x0 && x - r < s.x1 && z + r > s.z0 && z - r < s.z1 && s.y1 <= fy + step && s.y1 > g && (s.y0 || 0) < fy + 0.2) g = s.y1; }); return g; }
  // line of sight at eye height: any solid whose body spans that height blocks it
  blocked(ax, ay, az, bx, by, bz) { const d = Math.hypot(bx - ax, bz - az), n = Math.max(2, Math.ceil(d / 1.2)); for (let i = 1; i < n; i++) { const t = i / n, x = ax + (bx - ax) * t, y = ay + (by - ay) * t, z = az + (bz - az) * t; let hit = false; this.near(x, z, 0.1, (s) => { if (x > s.x0 && x < s.x1 && z > s.z0 && z < s.z1 && y < s.y1 && y > (s.y0 || 0) && s.tag !== "stall" && s.tag !== "fountain") hit = true; }); if (hit) return true; } return false; }
}
