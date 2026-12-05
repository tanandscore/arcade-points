// Heatline art layer: the real 3D cars, buildings, trees and street props that the site already has for Midnight Burn (public/midnightburn/**).
// Nothing is copied: the game reads the same files, so they download once and are cached for both games.
// Buildings, trees and props are poured into the city's chunk meshes (one draw call per chunk and material), cars become one model per vehicle
// (hero, rivals, police) or one InstancedMesh per model part (traffic). Every function has a code-built fallback in the caller, so a failed download never breaks the game.
import * as THREE from "three";
import { CITY_LIB, pickPrefab, PROPS, TREES, pickTree, libMaterial, treesMaterial, propsMaterial, preloadCityLib, preloadProps, preloadTrees } from "@/midnightburn/engine/cityLib";
import { loadCarModel } from "@/midnightburn/engine/carsGlb";

export const ART = { world: false, cars: new Map(), failed: new Set() };
export { CITY_LIB, PROPS, TREES, pickPrefab, pickTree };

// ---------------------------------------------------------------- world art (buildings, trees, props)
export async function loadWorldArt(q, progress = () => {}) {
  try { globalThis.__mbTexCap = q.texCap || 2048; globalThis.__mbLibTier = q.libTier || "md"; } catch {}
  let n = 0; const tick = (p) => p.then((r) => { progress(++n / 3); return r; });
  try { await Promise.all([tick(preloadCityLib()), tick(preloadTrees()), tick(preloadProps())]); } catch (e) { console.warn("world art failed", e); }
  ART.world = !!(CITY_LIB.ready || TREES.ready || PROPS.ready);
  return ART.world;
}
export const libMats = () => ({ lib: libMaterial(null), trees: treesMaterial(null), props: propsMaterial(null) });

// pour one library building into a chunk batch. Its footprint is stretched to the lot, the front turns toward the road.
export function addPrefab(B, it, x, z, yb, yt, rot, w, d, face, mirror, tint) {
  const c = Math.cos(rot), s = Math.sin(rot), sx = (w / it.w) * face * (mirror ? -1 : 1), sz = (d / it.d) * face, sy = (yt - yb) / it.h, P = it.pos, N = it.nor, U = it.uv, n = P.length / 3, base = B.v;
  const col = { r: 0, g: 0, b: 0 };
  for (let k = 0; k < n; k++) {
    const lx = P[k * 3] * sx, lz = P[k * 3 + 2] * sz, ly = P[k * 3 + 1];
    const nx = N[k * 3] * face * (mirror ? -1 : 1), nz = N[k * 3 + 2] * face, dk = (0.66 + 0.34 * Math.min(1, (ly * sy) / 7)) * tint;
    col.r = col.g = col.b = dk;
    B.vert(x + lx * c - lz * s, yb + ly * sy, z + lx * s + lz * c, nx * c - nz * s, N[k * 3 + 1], nx * s + nz * c, U[k * 2], U[k * 2 + 1], col);
  }
  const I = it.idx, m = I.length;
  if (mirror) for (let k = 0; k < m; k += 3) B.i.push(base + I[k], base + I[k + 2], base + I[k + 1]); else for (let k = 0; k < m; k++) B.i.push(base + I[k]);
}
// a tree or prop stood on the ground; k = sideways scale, ky = up scale, (dx,dz) = where its +Z points
export function addProp(B, it, x, y, z, dx, dz, k, ky, tint) {
  const l = Math.hypot(dx, dz) || 1, sn = dx / l, cs = dz / l, P = it.pos, N = it.nor, U = it.uv, n = P.length / 3, base = B.v, col = { r: tint, g: tint, b: tint };
  for (let q = 0; q < n; q++) { const lx = P[q * 3] * k, lz = P[q * 3 + 2] * k, nx = N[q * 3], nz = N[q * 3 + 2]; B.vert(x + lx * cs + lz * sn, y + P[q * 3 + 1] * ky, z - lx * sn + lz * cs, nx * cs + nz * sn, N[q * 3 + 1], -nx * sn + nz * cs, U[q * 2], U[q * 2 + 1], col); }
  const I = it.idx; for (let q = 0; q < I.length; q++) B.i.push(base + I[q]);
}
export const treeOf = (h01) => (TREES.ready ? pickTree(h01) : null);

// ---------------------------------------------------------------- cars
// the hero cars: the game's three body classes, and which real model stands in for each (and rivals' extras)
export const HERO_MODELS = {
  gt: ["gt3r", "gt3rs", "m4", "gtr", "m3", "porsche930"],
  wedge: ["elise", "racer01", "furai", "n74", "phoenix"],
  muscle: ["cutlass", "zis", "m2drift"],
};
export const modelFor = (body, idx = 0) => { const l = HERO_MODELS[body] || HERO_MODELS.gt; return l[Math.abs(idx) % l.length]; };
export const MODEL_NAMES = { gt3r: "Veloce GT-R", gt3rs: "Veloce RS", m4: "Kestrel S4", gtr: "Meteor R", m3: "Kestrel S3", porsche930: "Rennsport 930", elise: "Stinger Seven", racer01: "Wraith 01", furai: "Furia X", n74: "Thunder 74", phoenix: "Phoenix 455", cutlass: "Brute 70", zis: "Sovereign", m2drift: "Kaze Drift" };
export const carLabel = (body, rank = 0) => MODEL_NAMES[modelFor(body, rank ? 15 - rank : 0)] || "Street car";
export const POLICE_MODELS = { patrol: ["policesedan"], interceptor: ["cop71"], federal: ["cop80"], suv: ["gsuv", true], swat: ["gwagon", true], rhino: ["roadtruck", true] };
export const TRAFFIC_MODELS = { sedan: ["gsedan", "gcompact", "gcoupe", "gsport", "taxi"], hatch: ["ghatch", "gcompact"], suv: ["gsuv", "gwagon", "goffroad", "gpickup"], van: ["gvan", "ambulance"], truck: ["roadtruck", "garbage"], bus: ["citybus", "schoolbus"] };

export function loadCar(file) {
  if (ART.failed.has(file)) return Promise.resolve(null);
  return loadCarModel(file).then((t) => { ART.cars.set(file, t); return t; }).catch((e) => { console.warn("car failed", file, e); ART.failed.add(file); return null; });
}
export const loadCars = (files, progress = () => {}) => { let n = 0; const u = [...new Set(files)]; return Promise.all(u.map((f) => loadCar(f).then((t) => { progress(++n / u.length); return t; }))); };
export const carReady = (file) => ART.cars.get(file) || null;

const role = (m) => (m && m.name ? m.name.split("__")[0] : "other");
// the model's own forward is +X; the game's is +Z. Length is scaled to `len`, the car stands on the ground, centred.
function fitModel(tpl, len, dark) {
  const root = new THREE.Group(), model = tpl.scene.clone(true), P = tpl.profile, k = len / Math.max(1, P.xmax - P.xmin);
  model.scale.setScalar(k); model.position.x = -((P.xmin + P.xmax) / 2) * k; root.add(model); root.rotation.y = -Math.PI / 2;
  return { root, model, k, top: P.ymax * k, halfW: P.halfW * k };
}
function findWheels(model) {
  const w = []; for (const id of ["FL", "FR", "RL", "RR"]) { let st = null, sp = null; model.traverse((o) => { if (o.name === "steer_" + id) st = o; if (o.name === "spin_" + id) sp = o; }); if (st) w.push({ piv: st, spin: sp || st, front: id[0] === "F", right: id[1] === "R" }); }
  return w;
}
let _sh = null;
export function shadowTexture() { if (_sh) return _sh; const c = document.createElement("canvas"); c.width = c.height = 64; const g = c.getContext("2d"), gr = g.createRadialGradient(32, 32, 4, 32, 32, 32); gr.addColorStop(0, "rgba(0,0,0,.75)"); gr.addColorStop(0.7, "rgba(0,0,0,.28)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); _sh = new THREE.CanvasTexture(c); return _sh; }
const shadowPlane = (w, l) => { const sh = new THREE.Mesh(new THREE.PlaneGeometry(w * 1.9, l * 1.3), new THREE.MeshBasicMaterial({ map: shadowTexture(), transparent: true, depthWrite: false, opacity: 0.85, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 })); sh.rotation.x = -Math.PI / 2; sh.position.y = 0.04; return sh; };

// a hero car (player or rival) from a real model. Returns the same object shape the code-built hero had, so posing, damage and the garage keep working.
export function buildGlbHero(file, cfg, P, makePaint) {
  const tpl = carReady(file); if (!tpl) return null;
  const group = new THREE.Group(), car = new THREE.Group(); group.add(car);
  const fit = fitModel(tpl, P.len); car.add(fit.root);
  const paint = makePaint(cfg.paint || {}), W = P.wid;
  const glass = new THREE.MeshPhysicalMaterial({ color: new THREE.Color(cfg.tint === 2 ? "#020305" : cfg.tint === 1 ? "#0a1018" : "#16222e"), metalness: 0.9, roughness: 0.04, envMapIntensity: 1.6 });
  const tailM = new THREE.MeshBasicMaterial({ color: 0x7a0a0a }), headM = new THREE.MeshBasicMaterial({ color: 0xfff3d0 }), discM = new THREE.MeshBasicMaterial({ color: 0x888888 });
  fit.model.traverse((o) => {
    if (!o.isMesh || o.userData.hidden) return; const r = role(o.material), nm = o.material && o.material.name || "";
    if (r === "paint") o.material = paint;
    else if (r === "glass") { if (!/head|light|lamp|turn|signal|blink|rev|brake|tail/i.test(nm)) { o.material = glass; o.renderOrder = 3; } }
    else if (r === "taillight") o.material = tailM;
    else if (r === "headlight") o.material = headM;
    o.frustumCulled = false;
  });
  const wheels = findWheels(fit.model);
  const flame = new THREE.Group(); flame.visible = false;
  for (const s of [-1, 1]) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.1, 1.2, 8, 1, true), new THREE.MeshBasicMaterial({ color: 0xff8a2a, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })); f.rotation.x = -Math.PI / 2; f.position.set(s * W * 0.28, 0.42, -P.len / 2 - 0.6); flame.add(f); }
  group.add(flame);
  const shadow = shadowPlane(W, P.len); group.add(shadow);
  const dummy = new THREE.Object3D(); dummy.visible = true;
  return { group, car, body: dummy, parts: {}, wheels, glb: true, paint, glass, tailM, headM, discM, flame, shadow, cfg, P, wingG: new THREE.Group(), kitG: new THREE.Group(), windshield: dummy, detached: {}, cracked: false };
}
export function poseGlbWheels(api, v) {
  for (const w of api.wheels) { if (w.front) w.piv.rotation.y = -(v.steerS || 0); w.spin.rotation.z = -(v.wheelRot || 0); }
}

// police unit from a real model + a flashing light bar (same return shape as the code-built one)
export function buildGlbPolice(kind, K) {
  const spec = POLICE_MODELS[kind]; if (!spec) return null; const tpl = carReady(spec[0]); if (!tpl) return null;
  const g = new THREE.Group(), fit = fitModel(tpl, K.len); g.add(fit.root);
  if (spec[1]) { const dark = new THREE.Color(kind === "rhino" ? 0x2a2d31 : 0x1c2026); const cache = new Map(); fit.model.traverse((o) => { if (!o.isMesh) return; const r = role(o.material); if (r === "other" || r === "paint") { let m = cache.get(o.material); if (!m) { m = o.material.clone(); m.color.copy(dark); m.metalness = 0.5; m.roughness = 0.4; cache.set(o.material, m); } o.material = m; } }); }
  fit.model.traverse((o) => { o.frustumCulled = false; });
  const top = fit.top, bw = K.wid * 0.3, zc = kind === "swat" || kind === "rhino" ? 0.3 : -0.1;
  const red = new THREE.Mesh(new THREE.BoxGeometry(bw, 0.12, 0.3), new THREE.MeshBasicMaterial({ color: 0xff2020 })), blue = new THREE.Mesh(new THREE.BoxGeometry(bw, 0.12, 0.3), new THREE.MeshBasicMaterial({ color: 0x2060ff }));
  red.position.set(-K.wid * 0.17, top + 0.04, zc); blue.position.set(K.wid * 0.17, top + 0.04, zc); const bar = new THREE.Group(); bar.add(red, blue); g.add(bar);
  g.add(shadowPlane(K.wid, K.len));
  return { group: g, body: fit.root, red, blue, mat: { color: new THREE.Color() }, kind, glb: true, wheels: findWheels(fit.model) };
}

// traffic: one InstancedMesh per part of each model; geometry is baked into the game's frame (forward +Z), scaled to the kind's length
export function bakeTraffic(file, len, scene, count) {
  const tpl = carReady(file); if (!tpl) return null;
  const fit = fitModel(tpl, len); fit.root.updateMatrixWorld(true);
  const parts = [];
  fit.root.traverse((o) => {
    if (!o.isMesh || o.userData.hidden || !o.visible || !o.geometry) return;
    const r = role(o.material); if (r === "plate") return;
    const g = o.geometry.clone(); g.applyMatrix4(o.matrixWorld); g.computeBoundingSphere();
    const im = new THREE.InstancedMesh(g, o.material, count); im.count = 0; im.frustumCulled = false; scene.add(im); parts.push(im);
  });
  return parts;
}

// pick a library building for a lot: the footprint is scaled evenly (windows stay square), the height may vary a little
export function chooseLib(classes, h01, maxW, maxD, hk = 1) {
  if (!CITY_LIB.ready) return null; const L = CITY_LIB.items.filter((it) => classes.indexOf(it.cls) >= 0); if (!L.length) return null;
  const it = L[Math.floor(h01 * L.length) % L.length], s = Math.max(0.7, Math.min(1.75, Math.min(maxW / it.w, maxD / it.d)));
  return { it, s, w: it.w * s, d: it.d * s, h: it.h * s * hk };
}
