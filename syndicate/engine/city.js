// Builds the visible city and the things that block cars: ground, road ribbons, tunnel shells, the three districts, props.
// Buildings are merged into 500m chunks (one draw call per style per chunk) so they are cheap to draw and are culled by the camera.
import * as THREE from "three";
import { rng, Hash2D, clamp, lerp, smooth, TAU, noise2 } from "./util";
import { terrainH, TRENCH, CORE, DISTRICTS, HALF, SEA_Z, inTrenchVoid } from "./roads";
import { ART, CITY_LIB, PROPS, TREES, libMats, addPrefab, addProp, chooseLib, treeOf } from "./art";
import { roadTexture, roughTexture, buildingTexture, containerTexture, signTexture, glowTexture } from "./textures";

const CHUNK = 500;
const col = (hex) => new THREE.Color(hex);

class Batch {
  constructor() { this.p = []; this.n = []; this.u = []; this.c = []; this.i = []; this.v = 0; }
  vert(x, y, z, nx, ny, nz, u, v, c) { this.p.push(x, y, z); this.n.push(nx, ny, nz); this.u.push(u, v); this.c.push(c.r, c.g, c.b); return this.v++; }
  tri(a, b, c) { this.i.push(a, b, c); }
  quad(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
  // vertical wall quad from (x0,z0) to (x1,z1), between y0 and y1
  wall(x0, z0, x1, z1, y0, y1, c, u0 = 0, u1 = 1, v0 = 0, v1 = 1) {
    const dx = x1 - x0, dz = z1 - z0, l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l;
    const a = this.vert(x0, y0, z0, nx, 0, nz, u0, v0, c), b = this.vert(x1, y0, z1, nx, 0, nz, u1, v0, c), cc = this.vert(x1, y1, z1, nx, 0, nz, u1, v1, c), d = this.vert(x0, y1, z0, nx, 0, nz, u0, v1, c);
    this.quad(a, b, cc, d);
  }
  top(pts, y, c) { const ids = pts.map((p) => this.vert(p[0], y, p[1], 0, 1, 0, 0, 0, c)); this.quad(ids[0], ids[3], ids[2], ids[1]); }
  // box standing on y0. tu/tv = metres covered by one texture tile.
  box(cx, cz, w, d, y0, h, rot, c, tu = 6, tv = 4, roof = null, rc = null) {
    const co = Math.cos(rot), si = Math.sin(rot), hx = w / 2, hz = d / 2, P = [[-hx, -hz], [hx, -hz], [hx, hz], [-hx, hz]].map(([x, z]) => [cx + x * co - z * si, cz + x * si + z * co]);
    const off = ((cx * 7 + cz * 13) % 5) / 5;
    for (let k = 0; k < 4; k++) { const b = P[k], a = P[(k + 1) % 4], l = Math.hypot(b[0] - a[0], b[1] - a[1]); this.wall(a[0], a[1], b[0], b[1], y0, y0 + h, c, off, off + l / tu, 0, h / tv); }
    (roof || this).top(P, y0 + h, rc || c);
  }
  cyl(cx, cz, r, y0, h, c, seg = 10, r2 = r) {
    const ring0 = [], ring1 = [];
    for (let k = 0; k <= seg; k++) { const a = (k / seg) * TAU, nx = Math.cos(a), nz = Math.sin(a); ring0.push(this.vert(cx + nx * r, y0, cz + nz * r, nx, 0, nz, k / seg * 4, 0, c)); ring1.push(this.vert(cx + nx * r2, y0 + h, cz + nz * r2, nx, 0, nz, k / seg * 4, h / 6, c)); }
    for (let k = 0; k < seg; k++) this.quad(ring0[k + 1], ring0[k], ring1[k], ring1[k + 1]);
    const t = this.vert(cx, y0 + h, cz, 0, 1, 0, 0, 0, c), tr = []; for (let k = 0; k <= seg; k++) { const a = (k / seg) * TAU; tr.push(this.vert(cx + Math.cos(a) * r2, y0 + h, cz + Math.sin(a) * r2, 0, 1, 0, 0, 0, c)); } for (let k = 0; k < seg; k++) this.tri(t, tr[k + 1], tr[k]);
  }
  get empty() { return this.v === 0; }
  geometry() { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(this.u, 2)); g.setAttribute("color", new THREE.Float32BufferAttribute(this.c, 3)); g.setIndex(this.v > 65000 ? new THREE.Uint32BufferAttribute(this.i, 1) : new THREE.Uint16BufferAttribute(this.i, 1)); g.computeBoundingSphere(); g.computeBoundingBox(); return g; }
}
export { Batch };

class Chunks { // batches keyed by chunk + material name
  constructor(mats, group) { this.mats = mats; this.group = group; this.m = new Map(); }
  get(x, z, name) { const k = Math.floor(x / CHUNK) + "," + Math.floor(z / CHUNK) + "|" + name; let b = this.m.get(k); if (!b) { b = new Batch(); b.name = name; this.m.set(k, b); } return b; }
  flush() { this.lod = []; let draws = 0, tris = 0; for (const [k, b] of this.m) { if (b.empty) continue; const name = k.slice(k.indexOf("|") + 1), mesh = new THREE.Mesh(b.geometry(), this.mats[name]); mesh.matrixAutoUpdate = false; mesh.userData.chunk = k; { const R2 = name === "trees" ? 1150 : name === "props" ? 700 : 0; if (R2) { const [ix, iz] = k.slice(0, k.indexOf("|")).split(",").map(Number); mesh.userData.lod = { x: (ix + 0.5) * CHUNK, z: (iz + 0.5) * CHUNK, r: R2 + 360 }; (this.lod = this.lod || []).push(mesh); } } this.group.add(mesh); draws++; tris += b.i.length / 3; } this.m.clear(); return { draws, tris }; }
}

export class Solids { // things a car can hit: oriented boxes in a spatial hash
  constructor() { this.h = new Hash2D(32); this.list = []; }
  addBox(cx, cz, w, d, rot = 0, tag = "building", height = 30, y0 = 0) {
    const o = { x: cx, z: cz, hx: w / 2, hz: d / 2, c: Math.cos(rot), s: Math.sin(rot), tag, height, y0, alive: true }; this.list.push(o);
    const r = Math.hypot(o.hx, o.hz); const c0 = Math.floor((cx - r) / 32), c1 = Math.floor((cx + r) / 32), z0 = Math.floor((cz - r) / 32), z1 = Math.floor((cz + r) / 32);
    for (let i = c0; i <= c1; i++) for (let j = z0; j <= z1; j++) this.h.add(i * 32 + 1, j * 32 + 1, o); return o;
  }
  // push a circle out of boxes; returns list of hits {nx,nz,depth,o}
  collide(x, z, r, y, out) {
    out.length = 0;
    this.h.query(x, z, r + 2, (o) => {
      if (!o.alive) return; if (y > o.y0 + o.height + 1.2 || y < o.y0 - 2.6) return;
      const dx = x - o.x, dz = z - o.z, lx = dx * o.c + dz * o.s, lz = -dx * o.s + dz * o.c, cx = clamp(lx, -o.hx, o.hx), cz = clamp(lz, -o.hz, o.hz);
      let ex = lx - cx, ez = lz - cz, d2 = ex * ex + ez * ez;
      if (d2 > r * r) return;
      let nx, nz, depth;
      if (d2 > 1e-6) { const d = Math.sqrt(d2); nx = ex / d; nz = ez / d; depth = r - d; }
      else { const px = o.hx - Math.abs(lx), pz = o.hz - Math.abs(lz); if (px < pz) { nx = Math.sign(lx) || 1; nz = 0; depth = px + r; } else { nx = 0; nz = Math.sign(lz) || 1; depth = pz + r; } }
      out.push({ nx: nx * o.c - nz * o.s, nz: nx * o.s + nz * o.c, depth, o });
    });
    return out;
  }
}

export function makeMaterials(quality) {
  const aniso = quality.aniso || 8, rough = roughTexture(), M = {};
  M.roads = {}; M.rough = rough;
  M.concrete = new THREE.MeshLambertMaterial({ vertexColors: true });
  M.roof = new THREE.MeshLambertMaterial({ vertexColors: true });
  M.ground = new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 2 });
  for (const s of ["glass", "concrete", "brick", "metal"]) M["b_" + s] = new THREE.MeshLambertMaterial({ map: buildingTexture(s, aniso), vertexColors: true });
  M.solid = new THREE.MeshLambertMaterial({ vertexColors: true });
  M.emis = new THREE.MeshBasicMaterial({ vertexColors: true });
  if (ART.world) Object.assign(M, libMats());
  M.sea = new THREE.MeshStandardMaterial({ color: 0x3b5870, roughness: 0.12, metalness: 0.0, envMapIntensity: 1.0 });
  M.sign = {};
  M.roadFor = (r) => { const key = `${r.kind}|${r.hw}|${r.lanes}|${r.div ? 1 : 0}`; if (!M.roads[key]) { const t = roadTexture(r.kind, r.hw, r.lanes, r.div, aniso); M.roads[key] = new THREE.MeshStandardMaterial({ map: t, roughnessMap: rough, roughness: 0.92, metalness: 0.0, envMapIntensity: 0.25 }); } return M.roads[key]; };
  return M;
}

const zoneColor = (x, z) => {
  const dh = Math.hypot(x - DISTRICTS.highland.x, z - DISTRICTS.highland.z), dc = Math.hypot(x - CORE.cx, z - CORE.cz), dH = Math.hypot(x - DISTRICTS.harbor.x, z - DISTRICTS.harbor.z);
  const n = noise2(x / 90, z / 90, 4) * 0.5 + noise2(x / 23, z / 23, 8) * 0.5;
  let c = col("#76865a"); c.offsetHSL(0, 0, (n - 0.5) * 0.1);
  const mix = (hex, k) => c.lerp(col(hex), clamp(k, 0, 1));
  mix("#8a8c88", 1 - dc / 620); mix("#74706a", 1 - dH / 650); mix("#58783f", 1 - dh / 560 + (terrainH(x, z) > 10 ? 0.2 : 0));
  if (z > SEA_Z - 120) mix("#bba984", (z - (SEA_Z - 120)) / 90);
  return c;
};

export function buildCity(net, quality, mats) {
  const root = new THREE.Group(), solids = new Solids(), info = { hide: [], garages: [], tollbooths: [], speedGantries: [], stats: {}, lights: [] };
  const ch = new Chunks({ roof: mats.roof, concrete: mats.concrete, solid: mats.solid, emis: mats.emis, b_glass: mats.b_glass, b_concrete: mats.b_concrete, b_brick: mats.b_brick, b_metal: mats.b_metal, lib: mats.lib, trees: mats.trees, props: mats.props }, root);
  const LIBON = !!(mats.lib && CITY_LIB.ready), TREEON = !!(mats.trees && TREES.ready), PROPON = !!(mats.props && PROPS.ready);
  const libBuilding = (x, z, w, d, classes, rot, opts = {}) => {
    if (!LIBON) return null; const c = chooseLib(classes, R(), w, d, 0.9 + R() * 0.35); if (!c) return null; const y0 = opts.y0 ?? terrainH(x, z) - 0.2;
    const nr = net.nearest(x, z, 170); let face = 1; if (nr) { const cs = Math.cos(rot), sn = Math.sin(rot); face = (nr.p.x - x) * -sn + (nr.p.z - z) * cs >= 0 ? 1 : -1; }
    const it = quality.libHi && !opts.lo ? c.it : c.it.lo || c.it; addPrefab(ch.get(x, z, "lib"), it, x, z, y0, y0 + c.h, rot, c.w, c.d, face, R() < 0.5, 0.88 + R() * 0.24);
    solids.addBox(x, z, c.w * 0.92, c.d * 0.92, rot, "building", c.h, y0 - 1); return c; };
  const R = rng(2026);
  let draws = 0, tris = 0;

  // ------------------------------------------------ ground (32m grid, trench slot cut out)
  { const G = 32, N = Math.round(2 * 2240 / G), b = new Batch(), idx = (i, j) => j * (N + 1) + i;
    for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) { const x = -2240 + i * G, z = -2240 + j * G, y = terrainH(x, z) - 0.1; b.vert(x, y, z, 0, 1, 0, 0, 0, zoneColor(x, z)); }
    // smooth normals from heights
    for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) { const x = -2240 + i * G, z = -2240 + j * G, hx = terrainH(x + G, z) - terrainH(x - G, z), hz = terrainH(x, z + G) - terrainH(x, z - G), l = Math.hypot(hx, 2 * G, hz), k = idx(i, j) * 3; b.n[k] = -hx / l; b.n[k + 1] = 2 * G / l; b.n[k + 2] = -hz / l; }
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const cx = -2240 + (i + 0.5) * G, cz = -2240 + (j + 0.5) * G; if (inTrenchVoid(cx, cz)) continue; b.i.push(idx(i, j), idx(i, j + 1), idx(i + 1, j + 1), idx(i, j), idx(i + 1, j + 1), idx(i + 1, j)); }
    const m = new THREE.Mesh(b.geometry(), mats.ground); m.matrixAutoUpdate = false; root.add(m); draws++; tris += b.i.length / 3;
    const far = new THREE.Mesh(new THREE.PlaneGeometry(40000, 40000), new THREE.MeshBasicMaterial({ color: 0x6d7a63, fog: true })); far.rotation.x = -Math.PI / 2; far.position.y = -6; root.add(far);
    const sea = new THREE.Mesh(new THREE.PlaneGeometry(40000, 40000), mats.sea); sea.rotation.x = -Math.PI / 2; sea.position.y = -1.5; root.add(sea); info.sea = sea; draws += 2; }

  // ------------------------------------------------ roads
  const cs = new THREE.Color(0x77736c), cd = new THREE.Color(0x8a8780), ce = new THREE.Color(0x5c5750);
  for (const r of net.roads) {
    const mat = mats.roadFor(r), key = `road${r.kind}|${r.hw}|${r.lanes}|${r.div ? 1 : 0}`; ch.mats[key] = mat;
    const S = r.samples, tunnelS = r.tunnel;
    for (let i = 0; i < S.length - 1; i++) {
      const a = S[i], b = S[i + 1], inTun = tunnelS && a.s >= tunnelS[0] && a.s <= tunnelS[1];
      const hw = r.hw, bt = ch.get((a.x + b.x) / 2, (a.z + b.z) / 2, key), wh = new THREE.Color(1, 1, 1);
      const vy = (p, side) => (p.drape ? terrainH(p.x + p.nx * side * hw, p.z + p.nz * side * hw) + 0.12 : p.y);
      const ax0 = a.x - a.nx * hw, az0 = a.z - a.nz * hw, ax1 = a.x + a.nx * hw, az1 = a.z + a.nz * hw, bx0 = b.x - b.nx * hw, bz0 = b.z - b.nz * hw, bx1 = b.x + b.nx * hw, bz1 = b.z + b.nz * hw;
      const v0 = a.s / 16, v1 = b.s / 16;
      const q0 = bt.vert(ax0, vy(a, -1), az0, 0, 1, 0, 0, v0, wh), q1 = bt.vert(ax1, vy(a, 1), az1, 0, 1, 0, 1, v0, wh), q2 = bt.vert(bx1, vy(b, 1), bz1, 0, 1, 0, 1, v1, wh), q3 = bt.vert(bx0, vy(b, -1), bz0, 0, 1, 0, 0, v1, wh);
      bt.quad(q0, q1, q2, q3);
      if (!a.drape && !inTun && r.kind !== "alley") { // embankment skirts so elevated roads have thickness
        const sk = ch.get((a.x + b.x) / 2, (a.z + b.z) / 2, "concrete"), dp = Math.min(3.2, Math.max(1.2, a.y + 1.2));
        if (a.y > 0.4 || r.bridge) { sk.wall(bx0, bz0, ax0, az0, vy(b, -1) - dp, vy(b, -1), cs); sk.wall(ax1, az1, bx1, bz1, vy(a, 1) - dp, vy(b, 1), cs); }
      }
      if (r.div && !inTun) { // concrete divider
        const dv = ch.get((a.x + b.x) / 2, (a.z + b.z) / 2, "concrete"), w = 0.5, ya = a.y, yb = b.y, h = 0.85, ca = cd;
        const L = [[a.x - a.nx * w, a.z - a.nz * w], [b.x - b.nx * w, b.z - b.nz * w]], Rr = [[a.x + a.nx * w, a.z + a.nz * w], [b.x + b.nx * w, b.z + b.nz * w]];
        dv.wall(L[1][0], L[1][1], L[0][0], L[0][1], yb, ya + h, ca); dv.wall(Rr[0][0], Rr[0][1], Rr[1][0], Rr[1][1], ya, yb + h, ca);
        const t0 = dv.vert(L[0][0], ya + h, L[0][1], 0, 1, 0, 0, 0, ca), t1 = dv.vert(Rr[0][0], ya + h, Rr[0][1], 0, 1, 0, 0, 0, ca), t2 = dv.vert(Rr[1][0], yb + h, Rr[1][1], 0, 1, 0, 0, 0, ca), t3 = dv.vert(L[1][0], yb + h, L[1][1], 0, 1, 0, 0, 0, ca); dv.quad(t0, t1, t2, t3);
      }
    }
  }
  // trench: retaining walls and floor edge, both sides, plus wall tops
  { const T = TRENCH, ca = new THREE.Color(0x6c6a64), cb = new THREE.Color(0x4a4843);
    const prof = (x) => { const t = net.byId.trench; const p = net.nearest(x, T.z, 12); return p ? Math.min(0, p.p.y) : 0; };
    for (let x = T.x0; x < T.x1; x += 8) { const y0 = Math.min(prof(x), prof(x + 8)), y1 = 0.0;
      for (const sgn of [-1, 1]) { const z = T.z + sgn * T.half, b = ch.get(x, z, "concrete"); sgn < 0 ? b.wall(x, z, x + 8, z, y0 - 0.5, 0, ca) : b.wall(x + 8, z, x, z, y0 - 0.5, 0, ca); const cap = ch.get(x, z, "concrete"); const zz = z + sgn * 0.8; cap.wall(x, zz, x + 8, zz, 0, 1.0, cb); cap.wall(x + 8, zz, x, zz, 0, 1.0, cb);
        solids.addBox(x + 4, z + sgn * 0.4, 8, 0.8, 0, "wall", 6, y0 - 1); } }
    // vertical end walls of the cut (where the slot meets the ground) are the ramps themselves; nothing else needed
  }
  // tunnels: arched shell with lights
  for (const id of ["tunA", "tunB"]) {
    const r = net.byId[id], S = r.samples, [s0, s1] = r.tunnel, cc = new THREE.Color(0xd2cdbf), cl = new THREE.Color(0xfff0c8), L = ch.get(r.samples[0].x, r.samples[0].z, "concrete");
    const ring = (p, hw, hgt) => { const pts = []; const K = 12; for (let k = 0; k <= K; k++) { const a = Math.PI * (1 - k / K); pts.push([Math.cos(a) * (hw + 0.7), Math.sin(a) * hgt + 0.4]); } return pts.map(([u, v]) => [p.x + p.nx * u, p.y + v, p.z + p.nz * u]); };
    let prev = null;
    for (let i = 0; i < S.length; i++) { const p = S[i]; if (p.s < s0 || p.s > s1) { prev = null; continue; } const cur = ring(p, r.hw, 5.2); if (prev) { const bt = ch.get(p.x, p.z, "concrete"); for (let k = 0; k < cur.length - 1; k++) { const a = prev[k], b = prev[k + 1], c2 = cur[k + 1], d = cur[k]; const n = [0, -1, 0]; const i0 = bt.vert(a[0], a[1], a[2], 0, -1, 0, 0, 0, cc), i1 = bt.vert(b[0], b[1], b[2], 0, -1, 0, 0, 0, cc), i2 = bt.vert(c2[0], c2[1], c2[2], 0, -1, 0, 0, 0, cc), i3 = bt.vert(d[0], d[1], d[2], 0, -1, 0, 0, 0, cc); bt.quad(i0, i3, i2, i1); bt.quad(i0, i1, i2, i3); } }
      prev = cur;
      { const ang = Math.atan2(p.tz, p.tx); for (const sd of [-1, 1]) solids.addBox(p.x + p.nx * sd * (r.hw + 1.0), p.z + p.nz * sd * (r.hw + 1.0), 7.2, 1.2, ang, "wall", 8, p.y - 1.5); }
      { const e = ch.get(p.x, p.z, "emis"); const w = 1.1, y = p.y + 5.5; const i0 = e.vert(p.x - p.nx * w, y, p.z - p.nz * w, 0, -1, 0, 0, 0, cl), i1 = e.vert(p.x + p.nx * w, y, p.z + p.nz * w, 0, -1, 0, 0, 0, cl), i2 = e.vert(p.x + p.nx * w + p.tx * 3.2, y, p.z + p.nz * w + p.tz * 3.2, 0, -1, 0, 0, 0, cl), i3 = e.vert(p.x - p.nx * w + p.tx * 3.2, y, p.z - p.nz * w + p.tz * 3.2, 0, -1, 0, 0, 0, cl); e.quad(i0, i1, i2, i3); e.quad(i0, i3, i2, i1); }
    }
  }
  const free = (x, z, rad) => { let ok = true; net.hash.query(x, z, rad + 14, (p) => { if (ok && Math.hypot(p.x - x, p.z - z) < p.road.hw + rad + 2 && !(p.road.id === "tunA" || p.road.id === "tunB")) ok = false; }); return ok; };
  const wallStyles = ["glass", "concrete", "brick"];
  const pickCol = (style) => style === "glass" ? col(R.pick(["#c8d6e6", "#b6c9d8", "#d6dde4", "#aab9c6", "#e2d4bd"])) : style === "brick" ? col(R.pick(["#ffffff", "#e8d6cc", "#f2e2d8"])) : col(R.pick(["#ffffff", "#ece6da", "#d9d3c6"]));

  // ------------------------------------------------ Financial Core: 8x8 blocks of 85m, stepped towers, garages, plazas
  { const { cx, cz, pitch, n } = CORE; let g = 0;
    for (let i = -n; i < n; i++) for (let j = -n; j < n; j++) {
      let bx = cx + (i + 0.5) * pitch, bz = cz + (j + 0.5) * pitch, w = 85, d = 85;
      if (bx > TRENCH.x0 - 30 && bx < TRENCH.x1 + 30 && (j === -1 || j === 0)) { d = 66; bz += (j === -1 ? -9 : 9); }
      const dc = Math.hypot(bx - cx, bz - cz) / (n * pitch), r = R();
      const roofB = ch.get(bx, bz, "roof");
      if (r < 0.1) { // plaza with trees later
        info.plazas = info.plazas || []; info.plazas.push([bx, bz]); const b = ch.get(bx, bz, "solid"); b.box(bx, bz, 40, 40, 0, 0.5, 0, col("#6f8f58"), 4, 4); continue; }
      if (r < 0.2 && g < 4 && dc > 0.25) { // multi-storey parking garage: open ground floor with columns => a cooldown hiding spot
        g++; const b = ch.get(bx, bz, "b_concrete"), gw = w - 8, gd = d - 8; b.box(bx, bz, gw, gd, 4.2, 15, 0, col("#e8e2d6"), 8, 3.6, roofB, col("#6a6862"));
        for (let ix = -3; ix <= 3; ix++) for (let iz = -3; iz <= 3; iz++) { const px = bx + ix * gw / 6.2, pz = bz + iz * gd / 6.2; const cb = ch.get(px, pz, "concrete"); cb.box(px, pz, 1.4, 1.4, 0, 4.4, 0, col("#9c978c"), 2, 2, cb); if (Math.abs(ix) === 3 || Math.abs(iz) === 3) solids.addBox(px, pz, 1.6, 1.6, 0, "column", 5); else solids.addBox(px, pz, 1.4, 1.4, 0, "column", 5); }
        info.hide.push({ x: bx, z: bz, r: Math.min(gw, gd) * 0.45, kind: "Parking garage" }); info.garages.push({ x: bx, z: bz }); continue; }
      if (dc < 0.95 && R() < 0.78) { const c = libBuilding(bx, bz, w * 0.86, d * 0.86, dc < 0.5 ? ["tower"] : ["mid"], R() < 0.5 ? 0 : Math.PI / 2); if (c) { info.stats.libBuildings = (info.stats.libBuildings || 0) + 1; continue; } }
      const style = dc < 0.55 && r > 0.6 ? "glass" : R.pick(wallStyles), hMax = lerp(200, 55, clamp(dc, 0, 1)) * (0.7 + R() * 0.45);
      const bB = ch.get(bx, bz, "b_" + style);
      if (r < 0.62) { // stepped tower
        let tw = w * 0.74, td = d * 0.74, y = 0; const tiers = 3;
        for (let t = 0; t < tiers; t++) { const h = hMax * (t === 0 ? 0.5 : t === 1 ? 0.32 : 0.18); bB.box(bx, bz, tw, td, y, h, 0, pickCol(style), style === "glass" ? 6 : 8, style === "glass" ? 4 : 4, roofB, col("#55534d")); y += h; tw *= 0.66; td *= 0.66; }
        if (R() < 0.5) { const sp = ch.get(bx, bz, "solid"); sp.cyl(bx, bz, 0.5, y, 14 + R() * 18, col("#cfd2d6"), 5, 0.2); }
        solids.addBox(bx, bz, w * 0.74, d * 0.74, 0, "building", hMax);
      } else { // two mid-rise blocks
        for (let k = 0; k < 2; k++) { const ox = k ? 21 : -21, hh = hMax * (0.45 + R() * 0.35); bB.box(bx + ox, bz, 36, d * 0.82, 0, hh, 0, pickCol(style), 7, 4, roofB, col("#5a5852")); solids.addBox(bx + ox, bz, 36, d * 0.82, 0, "building", hh); }
      }
    }
    // gas stations with drive-through canopies on the edge of the core
    for (const [gx, gz] of [[cx - 4 * pitch - 80, cz + 3 * pitch], [cx + 4 * pitch + 95, cz - 2 * pitch], [cx + 80, cz + 4 * pitch + 95]]) {
      if (!free(gx, gz, 14)) continue; const b = ch.get(gx, gz, "solid"), rf = ch.get(gx, gz, "roof");
      b.box(gx, gz, 24, 14, 5.4, 0.9, 0, col("#d8d4c8"), 4, 4, rf, col("#d8d4c8")); for (const [px, pz] of [[-10, -5], [10, -5], [-10, 5], [10, 5]]) { b.box(gx + px, gz + pz, 0.8, 0.8, 0, 5.4, 0, col("#e2dfd8"), 2, 2); solids.addBox(gx + px, gz + pz, 1.0, 1.0, 0, "post", 6); }
      b.box(gx - 20, gz, 9, 8, 0, 3.6, 0, col("#c93a2c"), 4, 3.6, rf, col("#9d2c20")); solids.addBox(gx - 20, gz, 9, 8, 0, "building", 4);
      for (const px of [-5, 5]) { b.box(gx + px, gz, 0.8, 1.6, 0, 1.2, 0, col("#1e3a8a"), 2, 2); } info.hide.push({ x: gx, z: gz, r: 10, kind: "Gas station" });
    }
  }

  // ------------------------------------------------ Harbor & Foundry: warehouses, container yards, refinery, cranes, bridge trusses
  { const H = DISTRICTS.harbor;
    const warehouse = (x, z, w, d, rot) => { const b = ch.get(x, z, R() < 0.5 ? "b_brick" : "b_metal"), rf = ch.get(x, z, "roof"), h = 9 + R() * 5; b.box(x, z, w, d, 0, h, rot, col(R.pick(["#ffffff", "#e8d8cc", "#d6d6d0"])), 8, 5, rf, col("#6a6d70")); solids.addBox(x, z, w, d, rot, "building", h);
      for (let k = -2; k <= 2; k++) { const sx = x + Math.cos(rot) * k * w / 5, sz = z + Math.sin(rot) * k * w / 5; rf.box(sx, sz, w / 5 * 0.5, d, h, 2.2, rot, col("#7b7e82"), 4, 4, rf); } };
    let placed = 0; for (let t = 0; t < 700 && placed < 38; t++) { const x = R.range(180, 1300), z = R.range(980, 1780); if (!free(x, z, 30)) continue; if (Math.hypot(x - H.x, z - H.z) < 120) continue; const w = R.range(40, 80), d = R.range(24, 40); if (!free(x + w / 2, z, 20) || !free(x - w / 2, z, 20)) continue; warehouse(x, z, w, d, 0); placed++; }
    // container yards (stacks of 40ft boxes in 6 colours)
    const ccols = ["#c0392b", "#2c6fbb", "#e0a21a", "#2f8f5b", "#d5d5cf", "#8a4a28", "#6a3a8a"]; info.stats.containers = 0;
    for (let yard = 0; yard < 4; yard++) { const yx = 880 + (yard % 2) * 190, yz = 1500 + Math.floor(yard / 2) * 150; for (let a = 0; a < 5; a++) for (let b2 = 0; b2 < 4; b2++) { const x = yx + a * 15, z = yz + b2 * 7.5; if (!free(x, z, 8)) continue; const st = R.int(1, 4); for (let s = 0; s < st; s++) { const bb = ch.get(x, z, "solid"); bb.box(x, z, 12.2, 2.5, s * 2.6, 2.6, 0, col(R.pick(ccols)), 4, 2.6); } solids.addBox(x, z, 12.2, 2.5, 0, "container", st * 2.6); info.stats.containers += st; } }
    // refinery tanks and pipe racks
    for (let i = 0; i < 9; i++) { const x = 190 + (i % 3) * 48, z = 1640 + Math.floor(i / 3) * 46; if (!free(x, z, 22)) continue; const b = ch.get(x, z, "solid"); b.cyl(x, z, 18, 0, 16 + (i % 2) * 5, col(i % 2 ? "#cfcdc5" : "#b9bcc0"), 14); solids.addBox(x, z, 30, 30, 0, "tank", 18); }
    for (let i = 0; i < 6; i++) { const x = 180 + i * 28, z = 1620; const b = ch.get(x, z, "solid"); b.box(x, z, 24, 1.2, 6, 1.2, 0, col("#9a6a3a"), 4, 4); }
    // harbour cranes on the quay
    for (let i = 0; i < 4; i++) { const x = 40 + i * 330, z = 1968, b = ch.get(x, z, "solid"); for (const [px, pz] of [[-9, -6], [9, -6], [-9, 6], [9, 6]]) { b.box(x + px, z + pz, 1.4, 1.4, 0, 34, 0, col("#d8892a"), 4, 4); solids.addBox(x + px, z + pz, 1.6, 1.6, 0, "crane", 36); } b.box(x, z, 28, 3, 34, 3, 0, col("#d8892a"), 4, 4); b.box(x, z - 28, 3, 56, 36, 2.4, 0, col("#e0a040"), 4, 4); }
    // bridge trusses on the figure-eight crossing (raised deck)
    { const e = net.byId.eight; for (let i = 0; i < e.n - 1; i += 1) { const p = e.samples[i]; if (p.y < 6 || p.y > 20) continue; if (i % 2) continue; const b = ch.get(p.x, p.z, "solid"); for (const s of [-1, 1]) { const px = p.x + p.nx * s * (e.hw + 0.8), pz = p.z + p.nz * s * (e.hw + 0.8); b.box(px, pz, 0.7, 0.7, p.y, 5.2, Math.atan2(p.tz, p.tx), col("#4e6a86"), 2, 2); b.box(px + p.tx * 3, pz + p.tz * 3, 0.5, 6.6, p.y + 5.2, 0.5, Math.atan2(p.tz, p.tx), col("#4e6a86"), 2, 2); } } }
  }

  // ------------------------------------------------ Highland University: brick halls, observatory dome, lighthouse
  { const HL = DISTRICTS.highland, hallN = 14;
    for (let t = 0, p = 0; t < 400 && p < hallN; t++) { const x = R.range(-560, -220), z = R.range(560, 900); if (!free(x, z, 24) || terrainH(x, z) > 14) continue; const b = ch.get(x, z, R() < 0.6 ? "b_brick" : "b_concrete"), rf = ch.get(x, z, "roof"), w = R.range(28, 44), d = R.range(16, 24), h = R.range(10, 22), rot = R.pick([0, Math.PI / 2]); b.box(x, z, w, d, terrainH(x, z) - 0.2, h, rot, pickCol("brick"), 8, 5, rf, col("#5b4b44")); solids.addBox(x, z, rot ? d : w, rot ? w : d, 0, "building", h, terrainH(x, z) - 1); p++; }
    const top = [HL.x + 10, HL.z + 20], ty = terrainH(top[0], top[1]); const b = ch.get(top[0], top[1], "solid");
    b.cyl(top[0], top[1], 11, ty - 1, 9, col("#e6e2d6"), 16); const dome = new THREE.Mesh(new THREE.SphereGeometry(11.5, 18, 10, 0, TAU, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0xd9d6cd, roughness: 0.4, metalness: 0.4 })); dome.position.set(top[0], ty + 8, top[1]); root.add(dome); info.dome = dome; solids.addBox(top[0], top[1], 21, 21, 0, "building", 20, ty - 1);
    const L = [-900, 1840], ly = terrainH(L[0], L[1]); for (let k = 0; k < 6; k++) b.cyl(L[0], L[1], 6 - k * 0.45, ly + k * 6, 6, col(k % 2 ? "#f0eee8" : "#c93a2c"), 12, 6 - (k + 1) * 0.45);
    b.cyl(L[0], L[1], 3.4, ly + 36, 3.2, col("#fff3c0"), 10); const rf2 = ch.get(L[0], L[1], "roof"); rf2.cyl(L[0], L[1], 4.4, ly + 39.2, 0.6, col("#2a2a2a"), 10); solids.addBox(L[0], L[1], 11, 11, 0, "lighthouse", 40, ly - 1);
    const beam = new THREE.Mesh(new THREE.ConeGeometry(36, 400, 14, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff0b0, transparent: true, opacity: 0.1, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide })); beam.geometry.translate(0, -200, 0); beam.rotation.z = Math.PI / 2; const bg = new THREE.Group(); bg.add(beam); bg.position.set(L[0], ly + 37.5, L[1]); root.add(bg); info.beam = bg;
    info.hide.push({ x: -1320, z: 120, r: 30, kind: "Tunnel mouth" });
  }
  // underpasses: the trench and the bridge decks are hiding spots, too
  info.hide.push({ x: -250, z: -704, r: 14, kind: "Underpass" }, { x: -420, z: -704, r: 40, kind: "Trench" });
  for (let i = 0; i < 2; i++) { const a = net.byId.alley0 || null; }
  for (const id of ["alley0", "alley1", "alley2", "alley3", "alley4", "alley5"]) { const r = net.byId[id]; if (!r) continue; const p = net.at(r, r.len / 2); info.hide.push({ x: p.x, z: p.z, r: 14, kind: "Back alley" }); }

  // ------------------------------------------------ filler buildings so the gaps between districts are not empty
  { let placed = 0; const zone = (x, z) => Math.hypot(x - CORE.cx, z - CORE.cz) < 620 || Math.hypot(x - DISTRICTS.harbor.x, z - DISTRICTS.harbor.z) < 560 || Math.hypot(x - DISTRICTS.highland.x, z - DISTRICTS.highland.z) < 470;
    for (let t = 0; t < 4000 && placed < 520; t++) { const a = R() * TAU, rr = R.range(250, 2000), x = Math.cos(a) * rr, z = Math.sin(a) * rr; if (z > 1700 || zone(x, z) || terrainH(x, z) < 0 || terrainH(x, z) > 6 || !free(x, z, 26)) continue; const w = R.range(14, 42), d = R.range(14, 32), h = R.range(7, 26), rot = R.pick([0, Math.PI / 2]); if (R() < 0.45 && libBuilding(x, z, w, d, ["mid"], rot, { lo: true })) { placed++; continue; } const st = R.pick(["b_concrete", "b_brick", "b_metal", "b_glass"]), b = ch.get(x, z, st), rf = ch.get(x, z, "roof"); b.box(x, z, w, d, 0, h, rot, pickCol(st.slice(2)), 8, 4.2, rf, col("#5a5a58")); solids.addBox(x, z, rot ? d : w, rot ? w : d, rot, "building", h); placed++; }
    info.stats.fillers = placed; }

  // ------------------------------------------------ street furniture: lamps, gantries, tollbooths
  { const lampGeo = (() => { const b = new Batch(), c1 = col("#4b4f55"), c2 = col("#ffd9a0"); b.box(0, 0, 0.28, 0.28, 0, 9, 0, c1, 1, 1); b.box(0, 1.1, 0.2, 2.4, 9, 0.2, 0, c1, 1, 1); b.box(0, 2.2, 0.7, 1.2, 8.8, 0.3, 0, c2, 1, 1); return b.geometry(); })();
    const pos = []; for (const r of net.roads) { if (!["highway", "highway2", "street4", "street2"].includes(r.kind)) continue; const gap = r.kind.startsWith("highway") ? 120 : 96; for (let s = 20; s < r.len - 10; s += gap) { const p = net.at(r, s); if (r.tunnel && s > r.tunnel[0] - 20 && s < r.tunnel[1] + 20) continue; const side = (Math.round(s / gap) % 2) ? 1 : -1, x = p.x + p.nx * side * (r.hw + 1.5), z = p.z + p.nz * side * (r.hw + 1.5); if (inTrenchVoid(x, z)) continue; pos.push([x, p.y, z, Math.atan2(p.tz, p.tx) + (side > 0 ? 0 : Math.PI), -p.nx * side, -p.nz * side]); } }
    if (PROPON) { let li = 0; for (const p of pos) { const lp = PROPS.lamps[li++ % PROPS.lamps.length], k = 9.2 / lp.h; addProp(ch.get(p[0], p[2], "props"), lp.lo || lp, p[0], p[1] - 0.1, p[2], p[4], p[5], k, k, 0.95); } info.stats.lamps = pos.length; }
    else {     const im = new THREE.InstancedMesh(lampGeo, mats.solid, pos.length), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
    pos.forEach((p, i) => { e.set(0, -p[3] + Math.PI / 2, 0); q.setFromEuler(e); m4.compose(new THREE.Vector3(p[0], p[1], p[2]), q, new THREE.Vector3(1, 1, 1)); im.setMatrixAt(i, m4); }); im.instanceMatrix.needsUpdate = true; im.frustumCulled = false; root.add(im); info.stats.lamps = pos.length; tris += pos.length * 36; draws++; }
    // overhead highway gantries every 650m + 4 toll plazas
    const belt = net.byId.belt, signs = [["NEW VERIDIAN", "FINANCIAL CORE"], ["HARBOR", "FOUNDRY"], ["HIGHLAND", "OBSERVATORY"], ["EXIT 3", "1 KM"], ["BELTWAY", "RING ROAD"]];
    let k = 0; for (let s = 400; s < belt.len - 100; s += 650) { const p = net.at(belt, s), gb = ch.get(p.x, p.z, "solid"), ang = Math.atan2(p.tz, p.tx), y = p.y; for (const sd of [-1, 1]) { const px = p.x + p.nx * sd * (belt.hw + 1.4), pz = p.z + p.nz * sd * (belt.hw + 1.4); gb.box(px, pz, 0.9, 0.9, y, 8.2, ang, col("#8f949a"), 2, 2); solids.addBox(px, pz, 1.1, 1.1, 0, "post", y + 9); }
      gb.box(p.x, p.z, 0.8, belt.hw * 2 + 3.4, y + 8.2, 0.8, ang + Math.PI / 2, col("#8f949a"), 2, 2); const sg = new THREE.Mesh(new THREE.PlaneGeometry(14, 3.6), new THREE.MeshLambertMaterial({ map: signTexture(signs[k % signs.length]) })); sg.position.set(p.x + p.nx * -belt.hw * 0.5, y + 6.6, p.z + p.nz * -belt.hw * 0.5); sg.rotation.y = -Math.atan2(p.tz, p.tx) + Math.PI / 2 + Math.PI; sg.rotation.y = Math.atan2(p.tx, p.tz); root.add(sg); const sg2 = sg.clone(); sg2.position.set(p.x + p.nx * belt.hw * 0.5, y + 6.6, p.z + p.nz * belt.hw * 0.5); root.add(sg2); info.speedGantries.push({ x: p.x, z: p.z, y, s, tx: p.tx, tz: p.tz }); k++; }
    for (let i = 0; i < 4; i++) { const s = belt.len * (0.05 + i * 0.25) + 220, p = net.at(belt, s), b = ch.get(p.x, p.z, "solid"), rf = ch.get(p.x, p.z, "roof"), ang = Math.atan2(p.tz, p.tx), y = p.y;
      rf.box(p.x, p.z, 18, belt.hw * 2 + 6, y + 6.4, 0.9, ang, col("#2d6e5a"), 4, 4, rf, col("#2d6e5a")); const toll = { x: p.x, z: p.z, y, s, tx: p.tx, tz: p.tz, nx: p.nx, nz: p.nz, id: i }; info.tollbooths.push(toll);
      for (const lat of [-4.5, 4.5, -belt.hw - 1.4, belt.hw + 1.4]) { const px = p.x + p.nx * lat, pz = p.z + p.nz * lat; b.box(px, pz, 6.5, 1.8, y, 3, ang, col("#d8d6cc"), 3, 3, rf, col("#c43a2c")); solids.addBox(px, pz, 6.5, 1.8, ang, "booth", y + 3, y - 1); } }
  }
  // trees: the site's real trees (sakura, oaks, maples ...), poured into the chunks. Hills and parkways get the most, plazas a few.
  if (TREEON) {
    const lo = (it) => it.lo || it, pickT = () => treeOf(R()), tcount = { n: 0 }, TN = quality.treeN ?? 1;
    const put = (x, z, sc) => { const it = pickT(); if (!it) return; const h = terrainH(x, z); if (h < -0.2) return; const k = sc * (7 / Math.max(5, it.h)) * (1.1 + R() * 0.7) * (it.h > 11 ? 0.9 : 1.15); addProp(ch.get(x, z, "trees"), lo(it), x, h - 0.15, z, Math.sin(R() * TAU), Math.cos(R() * TAU), k, k, 0.82 + R() * 0.3); tcount.n++; };
    // the hills and the Highland forest
    for (let t = 0, got = 0; t < 12000 && got < 480 * TN; t++) { const x = R.range(-1500, 100), z = R.range(-100, 1800), h = terrainH(x, z); if (h < 5 && R() > 0.16) continue; if (h < -0.2 || !free(x, z, 7)) continue; if (Math.hypot(x - DISTRICTS.highland.x, z - DISTRICTS.highland.z) > 700 && R() > 0.2) continue; put(x, z, 1.15); got++; }
    // parkways: a row on both sides of the Highland roads
    for (const r of net.roads) { if (!["street2", "street4"].includes(r.kind)) continue; const gap = 30; for (let s2 = 15; s2 < r.len - 10; s2 += gap) { const p = net.at(r, s2); if (Math.hypot(p.x - DISTRICTS.highland.x, p.z - DISTRICTS.highland.z) > 760) continue; for (const sd of [-1, 1]) { if (R() > 0.42 * TN) continue; const x = p.x + p.nx * sd * (r.hw + 5 + R() * 4), z = p.z + p.nz * sd * (r.hw + 5 + R() * 4); if (inTrenchVoid(x, z) || !free(x, z, 3)) continue; put(x, z, 0.9); } } }
    // plazas in the Financial Core
    for (const [px, pz] of info.plazas || []) for (let k = 0; k < 4; k++) { const x = px + R.range(-17, 17), z = pz + R.range(-17, 17); put(x, z, 0.7); }
    info.stats.trees = tcount.n;
  } else {
  { const pine = (() => { const b = new Batch(), g = new THREE.Color(1, 1, 1); b.cyl(0, 0, 0.35, 0, 2.2, col("#4a3524"), 5); for (let k = 0; k < 3; k++) b.cyl(0, 0, 3.1 - k * 0.8, 1.8 + k * 2.2, 3.2, col("#ffffff"), 7, 0.2); return b.geometry(); })();
    const pos = []; for (let t = 0; t < 9000 && pos.length < 1300; t++) { const x = R.range(-1500, 100), z = R.range(-100, 1800), h = terrainH(x, z); if (h < 5 && R() > 0.18) continue; if (h < -0.2 || !free(x, z, 6)) continue; if (Math.hypot(x - DISTRICTS.highland.x, z - DISTRICTS.highland.z) > 700 && R() > 0.2) continue; pos.push([x, h, z, R.range(0.8, 1.7)]); }
    const im = new THREE.InstancedMesh(pine, new THREE.MeshLambertMaterial({ vertexColors: true }), pos.length), m4 = new THREE.Matrix4(), c = new THREE.Color();
    pos.forEach((p, i) => { m4.compose(new THREE.Vector3(p[0], p[1] - 0.3, p[2]), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), R() * TAU), new THREE.Vector3(p[3], p[3] * (0.9 + R() * 0.5), p[3])); im.setMatrixAt(i, m4); c.setHSL(0.27 + R() * 0.05, 0.4, 0.2 + R() * 0.1); im.setColorAt(i, c); }); im.instanceMatrix.needsUpdate = true; im.frustumCulled = false; root.add(im); info.stats.trees = pos.length; tris += pos.length * 50; draws++; }
  }
  const f = ch.flush(); info.stats.draws = draws + f.draws; info.stats.chunks = f.draws;
  const lodMeshes = ch.lod || [];
  const updateLod = (px, pz) => { for (const m of lodMeshes) { const l = m.userData.lod; m.visible = (l.x - px) ** 2 + (l.z - pz) ** 2 < l.r * l.r; } };
  return { root, solids, info, updateLod };
}
