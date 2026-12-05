// Route graph + A*, race event definitions and the RaceManager (circuit, sprint, tollbooth time trial, speedtrap, drag).
import * as THREE from "three";
import { clamp, lerp, TAU, wrapPi, fmtTime } from "./util";
import { chevronTexture } from "./textures";

// ------------------------------------------------------------------------------------------------ route path
export class RoutePath {
  constructor(pts, closed = false) { // pts: [{x,z,y}]
    this.closed = closed; const out = []; for (const p of pts) { const l = out[out.length - 1]; if (!l || Math.hypot(p.x - l.x, p.z - l.z) > 1.5) out.push({ x: p.x, z: p.z, y: p.y }); }
    if (closed && Math.hypot(out[0].x - out[out.length - 1].x, out[0].z - out[out.length - 1].z) > 2) out.push({ ...out[0] });
    this.p = out; this.cum = [0]; for (let i = 1; i < out.length; i++) this.cum.push(this.cum[i - 1] + Math.hypot(out[i].x - out[i - 1].x, out[i].z - out[i - 1].z)); this.len = this.cum[this.cum.length - 1]; this.n = out.length;
    for (let i = 0; i < this.n; i++) { const a = out[Math.max(0, i - 2)], b = out[Math.min(this.n - 1, i + 2)]; let tx = b.x - a.x, tz = b.z - a.z; const l = Math.hypot(tx, tz) || 1; out[i].tx = tx / l; out[i].tz = tz / l; }
  }
  idx(s) { let lo = 0, hi = this.n - 1; while (lo < hi - 1) { const m = (lo + hi) >> 1; if (this.cum[m] <= s) lo = m; else hi = m; } return lo; }
  at(s) { if (this.closed) s = ((s % this.len) + this.len) % this.len; else s = clamp(s, 0, this.len); const i = Math.min(this.n - 2, this.idx(s)), a = this.p[i], b = this.p[i + 1], t = (s - this.cum[i]) / Math.max(1e-4, this.cum[i + 1] - this.cum[i]); let tx = lerp(a.tx, b.tx, t), tz = lerp(a.tz, b.tz, t); const l = Math.hypot(tx, tz) || 1; return { x: lerp(a.x, b.x, t), z: lerp(a.z, b.z, t), y: lerp(a.y, b.y, t), tx: tx / l, tz: tz / l, nx: -tz / l, nz: tx / l, s }; }
  project(x, z, hint = 0) { // nearest arc length, searching around the previous value so loops do not snap to the wrong part
    let best = hint, bd = 1e12; const c = this.idx(this.closed ? ((hint % this.len) + this.len) % this.len : clamp(hint, 0, this.len)), W = 40;
    for (let k = -W; k <= W; k++) { let i = c + k; if (this.closed) i = ((i % (this.n - 1)) + (this.n - 1)) % (this.n - 1); else if (i < 0 || i >= this.n) continue; const q = this.p[i], d = (q.x - x) ** 2 + (q.z - z) ** 2; if (d < bd) { bd = d; best = this.cum[i]; } }
    if (this.closed) { const base = Math.floor(hint / this.len) * this.len; let s = best + base; if (s - hint > this.len / 2) s -= this.len; else if (hint - s > this.len / 2) s += this.len; return Math.max(0, s) % (this.len * 1e3); }
    return best;
  }
  lateral(x, z, s) { const q = this.at(s); return (x - q.x) * q.nx + (z - q.z) * q.nz; }
}

// ------------------------------------------------------------------------------------------------ road graph
export class RoadGraph {
  constructor(net) {
    this.net = net; this.adj = new Map(); const add = (a, b, c) => { let l = this.adj.get(a); if (!l) { l = []; this.adj.set(a, l); } l.push({ to: b, cost: c }); };
    for (const r of net.roads) { if (r.id === "strip") continue; const S = r.samples, n = S.length; for (let i = 0; i < n - 1; i += 2) { const a = S[i], b = S[Math.min(n - 1, i + 2)]; const c = Math.hypot(a.x - b.x, a.z - b.z); add(a, b, c); add(b, a, c); } if (r.closed) { const a = S[n - 1], b = S[0]; if (a !== b) { add(a, b, 1); add(b, a, 1); } } }
    for (const r of net.roads) { if (r.id === "strip") continue; for (let i = 0; i < r.samples.length; i += 2) { const p = r.samples[i]; net.hash.query(p.x, p.z, 10, (q) => { if (q.road === r || q.i % 2 || Math.hypot(p.x - q.x, p.z - q.z) > 9 || Math.abs(p.y - q.y) > 3.2 || q.road.id === "strip") return; add(p, q, 14); }); } }
    // road ends: join to the nearest other road within 45 m (tunnel mouths, dead-end spurs)
    for (const r of net.roads) { if (r.id === "strip" || r.closed) continue; for (const e of [r.samples[0], r.samples[r.n - 1]]) { let best = null, bd = 1e9; net.hash.query(e.x, e.z, 48, (q) => { if (q.road === r || q.i % 2 || q.road.id === "strip" || Math.abs(q.y - e.y) > 7) return; const d = Math.hypot(q.x - e.x, q.z - e.z); if (d < bd) { bd = d; best = q; } }); if (best && bd < 46) { const a = e.i % 2 ? r.samples[Math.max(0, e.i - 1)] : e; add(a, best, bd + 4); add(best, a, bd + 4); } } }
    this.nodes = [...this.adj.keys()];
  }
  wp(w) { if (typeof w[0] === "string") { const r = this.net.byId[w[0]], p = this.net.at(r, w[1] > 1 ? w[1] : r.len * w[1]); return [p.x, p.z]; } return w; }
  snap(x, z) { const q = this.net.nearest(x, z, 120); if (!q) return null; let p = q.p; if (p.i % 2) p = p.road.samples[Math.min(p.road.n - 1, p.i + 1)]; if (!this.adj.has(p)) p = p.road.samples[Math.max(0, p.i - 1)]; return p; }
  path(a, b) { // A*
    if (!a || !b) return null; const g = new Map([[a, 0]]), from = new Map(), open = [[0, a]], done = new Set(); const h = (n) => Math.hypot(n.x - b.x, n.z - b.z);
    while (open.length) { let bi = 0; for (let i = 1; i < open.length; i++) if (open[i][0] < open[bi][0]) bi = i; const [, cur] = open[bi]; open[bi] = open[open.length - 1]; open.pop(); if (cur === b) break; if (done.has(cur)) continue; done.add(cur);
      for (const e of this.adj.get(cur) || []) { const ng = g.get(cur) + e.cost; if (ng < (g.get(e.to) ?? 1e12)) { g.set(e.to, ng); from.set(e.to, cur); open.push([ng + h(e.to), e.to]); } } }
    if (!from.has(b) && a !== b) return null; const out = []; let c = b; while (c) { out.push(c); c = from.get(c); } out.reverse(); const pts = []; for (let i = 0; i < out.length; i++) { const p = out[i]; if (i > 0) { const q = out[i - 1], d = Math.hypot(p.x - q.x, p.z - q.z), k = Math.ceil(d / 5); if (p.road === q.road && Math.abs(p.i - q.i) <= 2 && d < 16) { for (let j = 1; j < k; j++) { const t = j / k; pts.push({ x: lerp(q.x, p.x, t), z: lerp(q.z, p.z, t), y: lerp(q.y, p.y, t) }); } } else for (let j = 1; j < k; j++) { const t = j / k; pts.push({ x: lerp(q.x, p.x, t), z: lerp(q.z, p.z, t), y: lerp(q.y, p.y, t) }); } } pts.push({ x: p.x, z: p.z, y: p.y }); } return pts;
  }
  despur(pts) { // cut out dead-end out-and-back spurs that A* makes when a waypoint snaps onto a spur
    for (let pass = 0; pass < 4; pass++) { let cut = false; for (let i = 0; i < pts.length - 6; i++) { for (let j = Math.min(pts.length - 1, i + 160); j > i + 6; j--) { if (Math.hypot(pts[i].x - pts[j].x, pts[i].z - pts[j].z) < 5 && Math.abs(pts[i].y - pts[j].y) < 3) { pts.splice(i + 1, j - i); cut = true; break; } } } if (!cut) break; } return pts; }
  route(wps, closed) { let all = []; const sn = wps.map((w) => { const q = this.wp(w); return this.snap(q[0], q[1]); }); const pairs = sn.length - 1 + (closed ? 1 : 0); for (let i = 0; i < pairs; i++) { const seg = this.path(sn[i], sn[(i + 1) % sn.length]); if (!seg) return null; all = all.concat(seg); } return new RoutePath(closed ? all : this.despur(all), closed); }
}

// ------------------------------------------------------------------------------------------------ the event book
const C = { x: -250, z: -704, p: 103 };
export const EVENTS = {
  coreLoop: { id: "coreLoop", name: "Glass Canyon Circuit", type: "circuit", laps: 3, desc: "Three laps of the Financial Core. Tight, glassy, unforgiving.", wps: [[C.x - 2 * C.p, C.z - 2 * C.p], [C.x + 2 * C.p, C.z - 2 * C.p], [C.x + 2 * C.p, C.z + 2 * C.p], [C.x - 2 * C.p, C.z + 2 * C.p]] },
  foundry: { id: "foundry", name: "Foundry Figure-Eight", type: "circuit", laps: 3, desc: "Cross over yourself on the raised bridge, three times.", road: "eight" },
  belt: { id: "belt", name: "Beltway Marathon", type: "circuit", laps: 1, desc: "One full lap of the 10 km Outer Beltway.", road: "belt" },
  harborHigh: { id: "harborHigh", name: "Docks to Observatory", type: "sprint", desc: "From the harbour front up the switchbacks to the Observatory.", wps: [["foundry", 0.5], ["tunE", 0.99], ["tunE", 0.01], ["switch", 0.5], ["switch", 0.97]] },
  coreBelt: { id: "coreBelt", name: "Skyline Sprint", type: "sprint", desc: "Out of the Core, onto the Beltway, through the interchange.", wps: [["accN", 0.97], ["accN", 0.04], ["belt", 8700]] },
  tunnelRun: { id: "tunnelRun", name: "Tunnel Vision", type: "sprint", desc: "Highland coast to the dual-bore tunnel and out the far side.", wps: [[-1480, 20], [-1320, 130], [-900, 480], [-500, 830]] },
  strip: { id: "strip", name: "Drag Strip Duel", type: "drag", desc: "A quarter-mile (and a bit). Launch, shift, nitrous.", road: "strip" },
  toll: { id: "toll", name: "Tollbooth Time Trial", type: "toll", desc: "Hit every tollbooth on the Beltway before the clock runs out.", free: true },
  trap: { id: "trap", name: "Speedtrap Alley", type: "trap", desc: "Average 200 km/h through six Beltway radar gantries.", free: true },
};
export const RIVAL_EVENTS = { circuit: ["coreLoop", "foundry"], sprint: ["harborHigh", "coreBelt", "tunnelRun"], drag: ["strip"] };

export class RaceManager {
  constructor(o) { Object.assign(this, o); this.graph = new RoadGraph(this.net); this.cache = {}; this.root = new THREE.Group(); this.scene.add(this.root); this.race = null; this.chev = null; this.postGeo = new THREE.CylinderGeometry(0.5, 0.5, 70, 8, 1, true); this.postMat = new THREE.MeshBasicMaterial({ color: 0x66e0ff, transparent: true, opacity: 0.32, depthWrite: false, blending: THREE.AdditiveBlending }); this.posts = []; this.barriers = []; this.chevMat = null; }
  pathFor(ev) {
    if (this.cache[ev.id]) return this.cache[ev.id]; let P = null;
    if (ev.road) { const r = this.net.byId[ev.road]; P = new RoutePath(r.samples.map((p) => ({ x: p.x, z: p.z, y: p.y })), !!r.closed); }
    else if (ev.wps) P = this.graph.route(ev.wps, ev.type === "circuit");
    return (this.cache[ev.id] = P);
  }
  begin(ev, rival, player, racers) {
    this.end(); const info = this.info; const r = { ev, rival, type: ev.type, state: "grid", t: -3.6, go: false, time: 0, laps: ev.laps || 1, lap: 1, lapTimes: [], bestLap: 0, place: 1, done: false, win: false, cp: 0, score: 0, msg: null, bonus: 0, hits: 0, finishT: 0, speeds: [], cps: [], limit: 0, wrong: 0, total: 0, started: performance.now() };
    if (ev.type === "toll") { r.cps = info.tollbooths.map((t) => ({ x: t.x, z: t.z, y: t.y, r: 26, tx: t.tx, tz: t.tz })); r.limit = 24; r.total = r.cps.length; }
    else if (ev.type === "trap") { r.cps = info.speedGantries.slice(0, 6).map((t) => ({ x: t.x, z: t.z, y: t.y, r: 22, tx: t.tx, tz: t.tz })); r.total = r.cps.length; r.limit = 0; }
    else { r.path = this.pathFor(ev); if (!r.path) return null; r.len = r.path.len; r.total = ev.type === "circuit" ? r.len * r.laps : r.len; r.pS = 0; r.prog = 0; this.buildBarriers(r.path); }
    this.race = r; this.makePosts(r); return r;
  }
  end() { const r = this.race; this.race = null; for (const b of this.barriers) { b.alive = false; } this.barriers = []; if (this.chev) { this.root.remove(this.chev); this.chev.dispose(); this.chev = null; } for (const p of this.posts) p.visible = false; }
  // chevron barrier walls across side streets near the route so nobody can shortcut
  buildBarriers(path) {
    const seen = new Set(), list = [], routeRoads = new Set(); for (let s = 0; s < path.len; s += 12) { const q = path.at(s); this.net.hash.query(q.x, q.z, 3, (p) => routeRoads.add(p.road)); }
    for (let s = 0; s < path.len; s += 10) { const q = path.at(s); this.net.hash.query(q.x, q.z, 30, (p) => { if (routeRoads.has(p.road) || p.road.id === "strip") return; const d = Math.hypot(p.x - q.x, p.z - q.z); if (d < 16 || d > 30 || Math.abs(p.y - q.y) > 6) return; const k = p.road.id + ":" + Math.round(p.s / 40); if (seen.has(k)) return; seen.add(k); list.push(p); }); if (list.length > 90) break; }
    if (!list.length) return; const geo = new THREE.BoxGeometry(1, 1.2, 0.5), tex = chevronTexture(); this.chevMat = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.7, emissive: 0x331a00, emissiveIntensity: 0.4 }); const im = new THREE.InstancedMesh(geo, this.chevMat, list.length), m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), e = new THREE.Euler();
    list.forEach((p, i) => { const w = p.road.hw * 2 + 1.2, ang = Math.atan2(p.tx, p.tz) + Math.PI / 2; e.set(0, -Math.atan2(p.tz, p.tx) + Math.PI / 2 * 0 + (Math.PI / 2) * 0, 0); q4.setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.atan2(p.nx, p.nz)); m4.compose(new THREE.Vector3(p.x, p.y + 0.6, p.z), q4, new THREE.Vector3(w, 1, 1)); im.setMatrixAt(i, m4); const o = this.solids.addBox(p.x, p.z, w, 1.0, Math.atan2(p.nz, p.nx) * -1 + Math.PI / 2 * 0 + 0, "barrier", 1.4, p.y - 0.4); o.c = Math.cos(Math.atan2(p.nx, p.nz) - Math.PI / 2 * 0); o.s = Math.sin(Math.atan2(p.nx, p.nz) - Math.PI / 2 * 0); this.barriers.push(o); });
    im.frustumCulled = false; this.root.add(im); this.chev = im;
  }
  makePosts(r) { while (this.posts.length < 6) { const m = new THREE.Mesh(this.postGeo, this.postMat); m.visible = false; m.frustumCulled = false; this.root.add(m); this.posts.push(m); } }
  update(dt, pl, racers, hooks) {
    const r = this.race; if (!r || r.done) return; r.t += dt; const wasGo = r.go;
    if (!r.go && r.t >= 0) { r.go = true; hooks.onGo && hooks.onGo(); }
    if (r.go) r.time = r.t;
    if (r.path) {
      const P = r.path; r.pS = P.project(pl.x, pl.z, r.pS); if (P.closed) { const lapNo = Math.floor(r.pS / P.len); if (lapNo + 1 > r.lap && lapNo + 1 <= r.laps + 1) { const lt = r.time - (r.lapMark || 0); r.lapTimes.push(lt); r.bestLap = r.bestLap ? Math.min(r.bestLap, lt) : lt; r.lapMark = r.time; r.lap = lapNo + 1; if (r.lap <= r.laps) hooks.onLap && hooks.onLap(r.lap, lt); } }
      r.prog = r.pS; const lat = P.lateral(pl.x, pl.z, r.pS), q = P.at(r.pS); r.wrong = (pl.vx * q.tx + pl.vz * q.tz < -3 && r.go && pl.speed > 8) ? r.wrong + dt : 0; r.lat = lat;
      // standings
      let ahead = 0; for (const a of racers) { if (a.finished || a.prog > r.prog) ahead++; } r.place = ahead + 1;
      for (const a of racers) a.rp = a.prog;
      const total = r.total, finish = P.closed ? r.pS >= P.len * r.laps : r.pS >= P.len - 12;
      if (finish && r.go) this.finish(r, racers, hooks);
      this.updatePosts(r, pl);
    } else if (r.type === "toll" || r.type === "trap") {
      const c = r.cps[r.cp]; if (c) { if (r.type === "toll" && r.t < 0) {} const d = Math.hypot(pl.x - c.x, pl.z - c.z); if (d < c.r && Math.abs(pl.y - c.y) < 8 && r.go) { r.cp++; if (r.type === "toll") { r.limit += 40; hooks.onGate && hooks.onGate(r.cp, 40); } else { const kmh = pl.speed * 3.6; r.speeds.push(kmh); r.score += kmh; hooks.onTrap && hooks.onTrap(kmh); } if (r.cp >= r.cps.length) { r.done = true; r.win = r.type === "toll" ? true : r.score / r.cps.length > 200; hooks.onFinish && hooks.onFinish(this.result(r, racers)); } } }
      if (r.type === "toll" && r.go) { r.remain = r.limit - r.t; if (r.remain <= 0) { r.done = true; r.win = false; hooks.onFinish && hooks.onFinish(this.result(r, racers)); } }
      this.updatePosts(r, pl);
    }
  }
  updatePosts(r, pl) {
    const P = this.posts; for (const m of P) m.visible = false;
    if (r.path) { const base = r.pS + 60; for (let i = 0; i < 5; i++) { let s = base + i * 110; if (!r.path.closed && s > r.path.len - 6) { s = r.path.len; if (i > 0 && s === (this.lastE)) break; } const q = r.path.at(s), m = P[i]; m.visible = true; m.position.set(q.x, q.y + 30, q.z); m.material.opacity = 0.32; if (!r.path.closed && s >= r.path.len) break; } }
    else { for (let i = 0; i < 2; i++) { const c = r.cps[r.cp + i]; if (!c) break; const m = P[i]; m.visible = true; m.position.set(c.x, c.y + 30, c.z); } }
  }
  finish(r, racers, hooks) { r.done = true; r.finishT = r.time; r.win = r.place === 1; hooks.onFinish && hooks.onFinish(this.result(r, racers)); }
  result(r, racers) { return { ev: r.ev, rival: r.rival, type: r.type, place: r.place, win: r.win, time: r.time, lapTimes: r.lapTimes, bestLap: r.bestLap, cps: r.cp, total: r.cps.length, score: r.score, avg: r.speeds.length ? r.score / r.speeds.length : 0 }; }
}
