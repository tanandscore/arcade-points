// The road network of New Veridian (4500m x 4500m). Every road is a Catmull-Rom spline that is sampled every ~6m and put into a spatial hash.
// surfaceAt(x, z, y) answers "what is under this point": bridges, trenches, tunnels and open ground all go through the same question,
// which is why overpasses, ramps and jumps work for every vehicle without special cases.
import { Hash2D, clamp, lerp, smooth, TAU, rng } from "./util";

export const MAP = 4500, HALF = 2250, STEP = 6;
const HILL = { x: -900, z: 480, h: 95, s: 380 }, CAPE = { x: -900, z: 1930, h: 16, s: 120 };
export const SEA_Z = 2050;
export const TRENCH = { z: -704, x0: -576, x1: 64, depth: 7, half: 16 };

// natural ground height (before roads)
export function terrainH(x, z) {
  const dh = Math.hypot(x - HILL.x, z - HILL.z), dc = Math.hypot(x - CAPE.x, z - CAPE.z);
  let h = HILL.h * Math.exp(-((dh / HILL.s) ** 2)) + CAPE.h * Math.exp(-((dc / CAPE.s) ** 2));
  const coast = SEA_Z + 40 * Math.sin(x / 260);
  if (z > coast - 60) h -= smooth(coast - 60, coast + 120, z) * 6;
  if (x < -HALF + 60) h -= smooth(-HALF + 60, -HALF - 40, x) * 6; if (x > HALF - 60) h -= smooth(HALF - 60, HALF + 40, x) * 6; if (z < -HALF + 60) h -= smooth(-HALF + 60, -HALF - 40, z) * 6;
  return h;
}
export const isSea = (x, z) => terrainH(x, z) < -1.2;
export const inTrenchVoid = (x, z) => z > TRENCH.z - TRENCH.half && z < TRENCH.z + TRENCH.half && x > TRENCH.x0 && x < TRENCH.x1;

function cr(p0, p1, p2, p3, t) { const t2 = t * t, t3 = t2 * t; return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3); }
// pts: [[x,z,y?],...]; y undefined = draped on the ground
function densify(pts, closed) {
  const n = pts.length, out = [];
  const g = (i) => (closed ? pts[((i % n) + n) % n] : pts[clamp(i, 0, n - 1)]);
  const segs = closed ? n : n - 1;
  for (let i = 0; i < segs; i++) {
    const p0 = g(i - 1), p1 = g(i), p2 = g(i + 1), p3 = g(i + 2);
    for (let k = 0; k < 14; k++) { const t = k / 14; out.push([cr(p0[0], p1[0], p2[0], p3[0], t), cr(p0[1], p1[1], p2[1], p3[1], t), p1[2] === undefined || p2[2] === undefined ? undefined : cr(p0[2] ?? p1[2], p1[2], p2[2], p3[2] ?? p2[2], t)]); }
  }
  if (!closed) out.push(pts[n - 1].slice());
  else out.push(out[0].slice());
  return out;
}
function resample(dense, step) {
  const cum = [0]; for (let i = 1; i < dense.length; i++) cum.push(cum[i - 1] + Math.hypot(dense[i][0] - dense[i - 1][0], dense[i][1] - dense[i - 1][1]));
  const len = cum[cum.length - 1], n = Math.max(2, Math.round(len / step)), out = []; let j = 1;
  for (let i = 0; i <= n; i++) {
    const s = (i / n) * len; while (j < cum.length - 1 && cum[j] < s) j++;
    const a = dense[j - 1], b = dense[j], t = (s - cum[j - 1]) / Math.max(1e-6, cum[j] - cum[j - 1]);
    out.push({ x: lerp(a[0], b[0], t), z: lerp(a[1], b[1], t), y: a[2] === undefined || b[2] === undefined ? undefined : lerp(a[2], b[2], t), s });
  }
  return { out, len };
}

export class RoadNetwork {
  constructor() { this.roads = []; this.byId = {}; this.hash = new Hash2D(24); this.junctions = []; }
  add(def) {
    const r = { kind: "street", hw: 8, lanes: 2, div: false, closed: false, tunnel: null, bridge: false, speed: 80, ...def };
    const d = densify(r.pts, r.closed), { out, len } = resample(d, STEP);
    r.len = len; r.n = out.length; r.samples = out;
    for (let i = 0; i < out.length; i++) {
      const p = out[i], q = out[Math.min(out.length - 1, i + 1)], o = out[Math.max(0, i - 1)];
      let tx = q.x - o.x, tz = q.z - o.z; const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l;
      p.tx = tx; p.tz = tz; p.nx = -tz; p.nz = tx; p.road = r; p.i = i;
      p.drape = p.y === undefined; if (p.drape) p.y = terrainH(p.x, p.z) + 0.12;
    }
    if (r.closed) { const f = out[0], l = out[out.length - 1]; l.x = f.x; l.z = f.z; l.y = f.y; }
    r.samples.forEach((p) => this.hash.add(p.x, p.z, p));
    this.roads.push(r); this.byId[r.id] = r; return r;
  }
  // point on a road at arc length s (wraps on closed roads)
  at(road, s) {
    const r = typeof road === "string" ? this.byId[road] : road, L = r.len;
    if (r.closed) s = ((s % L) + L) % L; else s = clamp(s, 0, L);
    const f = s / L * (r.n - 1), i = Math.min(r.n - 2, Math.floor(f)), t = f - i, a = r.samples[i], b = r.samples[i + 1];
    let tx = lerp(a.tx, b.tx, t), tz = lerp(a.tz, b.tz, t); const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l;
    return { x: lerp(a.x, b.x, t), y: lerp(a.y, b.y, t), z: lerp(a.z, b.z, t), tx, tz, nx: -tz, nz: tx, s };
  }
  // nearest sample of any road (for spawning, minimap etc.)
  nearest(x, z, r = 60) { let best = null, bd = 1e9; this.hash.query(x, z, r, (p) => { const d = (p.x - x) ** 2 + (p.z - z) ** 2; if (d < bd) { bd = d; best = p; } }); return best ? { p: best, d: Math.sqrt(bd) } : null; }
  // the highest drivable surface that is not above y+1.3
  surfaceAt(x, z, y = 1e4) {
    let best = -1e9, onRoad = null, tun = false, lat = 0;
    this.hash.query(x, z, 14, (p) => {
      const dx = x - p.x, dz = z - p.z, l = dx * p.tx + dz * p.tz, d = dx * p.nx + dz * p.nz, hw = p.road.hw + 1.6;
      if (Math.abs(d) > hw || Math.abs(l) > STEP * 0.62) return;
      const q = p.road.samples[Math.min(p.road.n - 1, p.i + 1)], o = p.road.samples[Math.max(0, p.i - 1)], sl = l > 0 ? (q.y - p.y) / STEP : (p.y - o.y) / STEP;
      let py = p.y + sl * l; if (p.drape) py = terrainH(x, z) + 0.12;
      if (py > y + 1.3 || py <= best) return;
      best = py; onRoad = p.road; lat = d; tun = !!(p.road.tunnel && p.s >= p.road.tunnel[0] && p.s <= p.road.tunnel[1]);
    });
    const th = inTrenchVoid(x, z) ? -999 : terrainH(x, z);
    if (th <= y + 1.3 && th > best) { best = th; onRoad = null; tun = false; }
    if (best < -500) best = -TRENCH.depth - 0.5;
    return { y: best, road: onRoad, lat, tunnel: tun };
  }
  // where do two roads cross? (flat distance test on samples; used to put barriers on side streets)
  findJunctions() {
    const list = [], seen = new Set();
    for (const r of this.roads) for (const p of r.samples) {
      this.hash.query(p.x, p.z, 10, (q) => {
        if (q.road === r) return; if (Math.hypot(p.x - q.x, p.z - q.z) > 7 || Math.abs(p.y - q.y) > 3) return;
        if (Math.abs(p.tx * q.tx + p.tz * q.tz) > 0.8) return;
        const k = Math.round(p.x / 30) + ":" + Math.round(p.z / 30); if (seen.has(k)) return; seen.add(k); list.push({ x: p.x, z: p.z, y: p.y, a: p, b: q });
      });
    }
    this.junctions = list; return list;
  }
}

// ------------------------------------------------------------------------------------------------ the city layout
export const DISTRICTS = {
  core: { name: "Financial Core", x: -250, z: -704, color: "#8fa4c8" },
  harbor: { name: "Harbor & Foundry", x: 560, z: 1350, color: "#d49a52" },
  highland: { name: "Highland University", x: HILL.x, z: HILL.z, color: "#74b86a" },
};
export const CORE = { cx: -250, cz: -704, pitch: 103, n: 4 };

export function beltR(a) { return 1560 + 120 * Math.sin(2 * a + 0.6) + 90 * Math.sin(3 * a + 1.9); }
export function beltPoint(a) { const r = beltR(a); return [Math.cos(a) * r, Math.sin(a) * r]; }
const beltY = (a) => 5 + 3.5 * Math.sin(3 * a + 0.4) + 2.5 * Math.sin(5 * a + 2.1);

export function buildNetwork() {
  const N = new RoadNetwork();
  // ---- Outer Beltway: 4 lane divided superhighway
  const bp = []; for (let i = 0; i < 40; i++) { const a = (i / 40) * TAU; const [x, z] = beltPoint(a); bp.push([x, z, Math.max(3.2, beltY(a))]); }
  N.add({ id: "belt", name: "Outer Beltway", kind: "highway", hw: 11, lanes: 4, div: true, closed: true, pts: bp, speed: 160 });
  const belt = N.byId.belt;
  // ---- Interchanges: an access road flies over the beltway, with four slip ramps
  const IX = [{ a: -Math.PI / 2, id: "N" }, { a: 0, id: "E" }, { a: Math.PI / 2, id: "S" }, { a: Math.PI, id: "W" }];
  const ixInfo = {};
  for (const ix of IX) {
    const [bx, bz] = beltPoint(ix.a), dir = [Math.cos(ix.a), Math.sin(ix.a)], nr = N.nearest(bx, bz, 40).p, by = nr.y + 9.5;
    const inner = [ix.a === -Math.PI / 2 ? [-250, -1170] : ix.a === 0 ? [800, 150] : ix.a === Math.PI / 2 ? [540, 1180] : [-1330, 130]];
    const px = (d) => [bx + dir[0] * d, bz + dir[1] * d];
    const innerEnd = inner[0], pts = [];
    pts.push([...px(260), 0.5], [...px(150), by * 0.55], [...px(60), by], [...px(0), by], [...px(-60), by], [...px(-150), by * 0.55]);
    const mid = [lerp(bx, innerEnd[0], 0.55), lerp(bz, innerEnd[1], 0.55)]; pts.push([...mid, undefined]); pts.push([innerEnd[0], innerEnd[1], undefined]);
    // convert undefined y of last points to ground-draped but smooth in from the ramp
    const r = N.add({ id: "acc" + ix.id, name: "Access " + ix.id, kind: "street4", hw: 9, lanes: 4, pts: pts.map((p, i) => (i >= pts.length - 2 ? [p[0], p[1]] : p)), speed: 110 });
    ixInfo[ix.id] = { bx, bz, by, dir, nr };
    // slip ramps (two per side): beltway edge -> access road
    for (const side of [1, -1]) for (const fwd of [1, -1]) {
      const t = [nr.tx, nr.tz], n = [nr.nx, nr.nz];
      const sx = bx + t[0] * 170 * fwd + n[0] * 8 * side * 0, sz = bz + t[1] * 170 * fwd + n[1] * 8 * side * 0;
      const ex = bx + dir[0] * 150 * -side * 0 + dir[0] * 90 * side + t[0] * 20 * fwd, ez = bz + dir[1] * 90 * side + t[1] * 20 * fwd;
      const sNear = N.nearest(sx, sz, 40).p;
      const aEnd = N.nearest(ex, ez, 30); const ey = aEnd ? aEnd.p.y : by * 0.6;
      N.add({ id: `ramp${ix.id}${side}${fwd}`, name: "Slip ramp", kind: "ramp", hw: 5, lanes: 1, pts: [[sx + n[0] * 13 * side, sz + n[1] * 13 * side, sNear.y], [lerp(sx, ex, 0.5) + n[0] * 22 * side, lerp(sz, ez, 0.5) + n[1] * 22 * side, lerp(sNear.y, ey, 0.5)], [ex, ez, ey]], speed: 70 });
    }
  }
  // ---- Financial Core: grid (9 x 9 streets) with a sunken expressway trench on the middle east-west street
  const { cx, cz, pitch, n } = CORE;
  for (let k = -n; k <= n; k++) {
    N.add({ id: "coreV" + k, name: "Avenue " + (k + n + 1), kind: "street2", hw: 8, lanes: 2, pts: [[cx + k * pitch, cz - n * pitch - 40, 0], [cx + k * pitch, cz + n * pitch + 40, 0]], speed: 70 });
    if (k === 0) continue;
    N.add({ id: "coreH" + k, name: "Street " + (k + n + 1), kind: "street2", hw: 8, lanes: 2, pts: [[cx - n * pitch - 40, cz + k * pitch, 0], [cx + n * pitch + 40, cz + k * pitch, 0]], speed: 70 });
  }
  // trench expressway: slopes down at x -576..-480, flat to -40, up to 64..160 (ramps stay inside the cut)
  const T = TRENCH, tp = [[cx - n * pitch - 40, T.z, 0], [T.x0 - 30, T.z, 0], [T.x0 + 40, T.z, 0], [T.x0 + 90, T.z, -T.depth], [T.x1 - 90, T.z, -T.depth], [T.x1 - 40, T.z, 0], [T.x1 + 30, T.z, 0], [cx + n * pitch + 40, T.z, 0]];
  N.add({ id: "trench", name: "Core Expressway", kind: "highway2", hw: 11, lanes: 4, div: true, pts: tp, speed: 140 });
  // alley shortcuts through the blocks
  const R = rng(7);
  for (let i = 0; i < 6; i++) { const bx = cx + (R.int(-n + 1, n - 1)) * pitch + pitch / 2, bz = cz + (R.int(1, n - 1) * (i % 2 ? 1 : -1)) * pitch - pitch / 2; N.add({ id: "alley" + i, name: "Back alley", kind: "alley", hw: 4.2, lanes: 1, pts: [[bx, bz - pitch * 0.5 + 9, 0], [bx, bz + pitch * 0.5 - 9, 0]], speed: 40 }); }
  // ---- Harbor & Foundry: figure-eight with a steel bridge over the crossing, docks road, quay
  const H = DISTRICTS.harbor, fp = [], A = 360;
  for (let i = 0; i < 32; i++) { const t = (i / 32) * TAU, d = 1 + Math.sin(t) ** 2, y = 8.2 * smooth(0.55, 0.15, Math.abs(Math.sin(t - Math.PI / 2 + 0.0) * 0 + Math.cos(t)) ); fp.push([H.x + (A * Math.cos(t)) / d * 1.25, H.z + (A * Math.sin(t) * Math.cos(t)) / d * 1.2, i < 16 ? 0.4 + 7.8 * smooth(0.75, 0.0, Math.abs(Math.cos(t))) : 0.4]); }
  N.add({ id: "eight", name: "Foundry Loop", kind: "street4", hw: 9, lanes: 4, closed: true, pts: fp, speed: 100 });
  const dk = []; for (let i = 0; i <= 12; i++) { const x = -300 + i * 160; dk.push([x, 1905 + 18 * Math.sin(i * 0.9)]); }
  N.add({ id: "docks", name: "Dockside Drive", kind: "street4", hw: 10, lanes: 4, pts: dk, speed: 110 });
  N.add({ id: "quay", name: "Quay Road", kind: "street2", hw: 8, lanes: 2, pts: [[200, 1820], [320, 1600], [470, 1500], [H.x - 100, H.z + 120]], speed: 80 });
  N.add({ id: "foundry", name: "Foundry Road", kind: "street2", hw: 8, lanes: 2, pts: [[H.x + 330, H.z - 40], [H.x + 560, 1260], [H.x + 620, 1100], [820, 960]], speed: 80 });
  // ---- Highland: switchback climb, parkway S-curves, observatory ring, lighthouse loop
  const sw = [], from = [-420, 760], top = [HILL.x + 10, HILL.z + 20];
  for (let i = 0; i <= 10; i++) { const t = i / 10, x = lerp(from[0], top[0], t), z = lerp(from[1], top[1], t), side = i % 2 ? 1 : -1, w = Math.sin(t * Math.PI) * 190 + 40; sw.push([x + 0.55 * side * w, z + 0.83 * side * w * 0.9]); }
  N.add({ id: "switch", name: "Switchback Hill Road", kind: "street2", hw: 7, lanes: 2, pts: sw, speed: 70 });
  const pk = []; for (let i = 0; i <= 14; i++) pk.push([-1500 + i * 60 + 70 * Math.sin(i * 1.2), 860 + i * 25 + 95 * Math.sin(i * 0.8 + 1)]);
  N.add({ id: "parkway", name: "Forest Parkway", kind: "street2", hw: 7.5, lanes: 2, pts: pk, speed: 80 });
  const ob = []; for (let i = 0; i < 12; i++) { const a = (i / 12) * TAU; ob.push([top[0] + Math.cos(a) * 58, top[1] + Math.sin(a) * 58]); }
  N.add({ id: "obs", name: "Observatory Ring", kind: "street2", hw: 7, lanes: 2, closed: true, pts: ob, speed: 50 });
  const lh = []; for (let i = 0; i < 14; i++) { const a = (i / 14) * TAU; lh.push([CAPE.x + Math.cos(a) * 190, CAPE.z - 90 + Math.sin(a) * 120 ]); }
  N.add({ id: "lighthouse", name: "Lighthouse Loop", kind: "street2", hw: 7.5, lanes: 2, closed: true, pts: lh, speed: 80 });
  N.add({ id: "coastal", name: "Coast Road", kind: "street2", hw: 8, lanes: 2, pts: [[-300, 1905], [-520, 1900], [-760, 1830], [CAPE.x + 190, CAPE.z - 90]], speed: 90 });
  // ---- Mountain tunnel (dual bore) under the hill: beltway west -> south-east side
  const tA = [-1330, 130], tB = [-500, 830], gA = terrainH(...tA) + 0.5, gB = terrainH(...tB) + 0.5;
  const tun = (id, off) => { const dx = tB[0] - tA[0], dz = tB[1] - tA[1], l = Math.hypot(dx, dz), nx = -dz / l, nz = dx / l; const pts = []; for (let i = 0; i <= 8; i++) { const t = i / 8; pts.push([lerp(tA[0], tB[0], t) + nx * off, lerp(tA[1], tB[1], t) + nz * off, lerp(gA, gB, t) * (1 - 0) ]); } return N.add({ id, name: "Hillcrest Tunnel", kind: "tunnel", hw: 5.2, lanes: 2, pts, speed: 110, bridge: false }); };
  const t1 = tun("tunA", -7.5), t2 = tun("tunB", 7.5);
  for (const t of [t1, t2]) { const s0 = t.len * 0.1, s1 = t.len * 0.9; t.tunnel = [s0, s1]; }
  // connectors
  N.add({ id: "tunW", name: "Hillcrest Approach", kind: "street4", hw: 9, lanes: 4, pts: [[-1490, 0], [-1420, 70], [tA[0] - 10, tA[1] - 8]], speed: 100 });
  N.add({ id: "tunE", name: "Hillcrest Exit", kind: "street4", hw: 9, lanes: 4, pts: [[tB[0] + 10, tB[1] + 8], [-380, 920], [-120, 1040], [260, 1200], [H.x - 140, H.z]], speed: 100 });
  N.add({ id: "artA", name: "Core Arterial", kind: "street4", hw: 9, lanes: 4, pts: [[cx, cz + 4 * pitch + 40], [-120, -200], [100, 150], [300, 600], [460, 1000], [H.x - 120, H.z - 100]], speed: 100 });
  N.add({ id: "artB", name: "University Arterial", kind: "street4", hw: 9, lanes: 4, pts: [[cx - 4 * pitch - 40, cz + 90], [-760, -250], [-860, 100], [-760, 420], [-420, 760]], speed: 100 });
  N.add({ id: "artC", name: "East Link", kind: "street4", hw: 9, lanes: 4, pts: [[800, 150], [700, 80], [540, -200], [cx + 4 * pitch + 40, cz - 40]], speed: 100 });
  N.add({ id: "strip", name: "Drag Strip", kind: "street4", hw: 9, lanes: 4, pts: [[1930, -1000, 0.5], [1930, -500, 0.5], [1930, 0, 0.5], [1930, 500, 0.5]], speed: 200 });
  N.findJunctions();
  // tunnel portals are where the ground meets the road: find first/last drivable sample where ground height <= road y + 1
  return N;
}
