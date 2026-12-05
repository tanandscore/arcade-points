// Every vehicle is built from code. The hero cars are extruded side-profile bodies with flared arches, wheels, rotors, wing and stripes.
// Traffic and police use one merged geometry per kind (rendered with InstancedMesh for traffic) so a busy street stays cheap.
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { clamp, lerp, TAU } from "./util";
import { carReady, modelFor, buildGlbHero, poseGlbWheels, buildGlbPolice, shadowTexture } from "./art";

// side profiles: x = forward (metres), y = up. width is the body width.
export const PROFILES = {
  gt:     { name: "Veloce GT", len: 4.78, wid: 1.92, wb: 2.72, pts: [[-2.32, .24], [2.30, .24], [2.42, .52], [2.05, .74], [1.0, .9], [.42, 1.29], [-.72, 1.31], [-1.55, 1.02], [-2.12, .98], [-2.40, .76]], cab: [[.98, .92], [.42, 1.27], [-.72, 1.29], [-1.52, 1.01], [-1.5, .94], [.95, .9]], hood: [[2.0, .76], [1.0, .91], [.98, .91]], wing: 1 },
  wedge:  { name: "Lumen RS", len: 4.55, wid: 1.98, wb: 2.6, pts: [[-2.2, .22], [2.25, .22], [2.35, .46], [1.7, .66], [.62, 1.02], [.2, 1.18], [-.8, 1.2], [-1.7, 1.0], [-2.2, .92], [-2.28, .62]], cab: [[.6, 1.0], [.2, 1.16], [-.8, 1.18], [-1.4, 1.03], [-1.4, .96], [.58, .96]], hood: [[1.7, .68], [.64, 1.03]], wing: 2 },
  muscle: { name: "Bastion V8", len: 4.95, wid: 1.96, wb: 2.84, pts: [[-2.48, .26], [2.46, .26], [2.52, .6], [2.1, .84], [.8, .95], [.2, 1.36], [-.7, 1.38], [-1.5, 1.06], [-2.3, 1.02], [-2.5, .8]], cab: [[.78, .97], [.2, 1.34], [-.7, 1.36], [-1.48, 1.07], [-1.45, .99], [.75, .95]], hood: [[2.1, .86], [.8, .96]], wing: 3 },
};
const PAINT = { gloss: [0.12, 0.2, 1, 0.04], metallic: [0.88, 0.3, 1, 0.04], pearl: [0.55, 0.22, 1, 0.03], matte: [0.15, 0.78, 0, 0.5] };

function extrude(pts, width, bevel = 0.07, scale = 1) {
  const sh = new THREE.Shape(); pts.forEach((p, i) => (i ? sh.lineTo(p[0], p[1]) : sh.moveTo(p[0], p[1]))); sh.closePath();
  const g = new THREE.ExtrudeGeometry(sh, { depth: width - bevel * 2, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 3, curveSegments: 4 });
  g.translate(0, 0, -(width - bevel * 2) / 2); g.rotateY(-Math.PI / 2); if (scale !== 1) g.scale(1, scale, 1); return g;
}
const mesh = (g, m) => { const o = new THREE.Mesh(g, m); return o; };
const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); return o; };

export function makePaint(cfg) {
  const [met, rough, cc, ccr] = PAINT[cfg.finish || "gloss"];
  const m = new THREE.MeshPhysicalMaterial({ color: new THREE.Color(cfg.color || "#1b3ea8"), metalness: met, roughness: rough, clearcoat: cc, clearcoatRoughness: ccr, envMapIntensity: 1.25 });
  if (cfg.finish === "pearl") { m.iridescence = 0.9; m.iridescenceIOR = 1.6; m.sheen = 0.6; m.sheenColor = new THREE.Color(cfg.color2 || "#ffdcf0"); }
  return m;
}

export function buildHeroCar(cfg = {}) {
  { const mf = cfg.model || modelFor(cfg.body || "gt", 0); if (carReady(mf)) { const a = buildGlbHero(mf, cfg, PROFILES[cfg.body || "gt"], makePaint); if (a) return a; } }
  const P = PROFILES[cfg.body || "gt"], group = new THREE.Group(), car = new THREE.Group(); group.add(car);
  const paint = makePaint(cfg.paint || {}), W = P.wid;
  const glass = new THREE.MeshPhysicalMaterial({ color: new THREE.Color(cfg.tint === 2 ? "#020305" : cfg.tint === 1 ? "#0a1018" : "#16222e"), metalness: 0.9, roughness: 0.04, envMapIntensity: 1.6 });
  const black = new THREE.MeshStandardMaterial({ color: 0x0b0c0e, roughness: 0.6, metalness: 0.2 }), carbon = new THREE.MeshStandardMaterial({ color: 0x15171a, roughness: 0.35, metalness: 0.6 });
  const chrome = new THREE.MeshStandardMaterial({ color: 0xc9ccd2, roughness: 0.18, metalness: 1, envMapIntensity: 1.4 });
  const stripeBlue = new THREE.MeshStandardMaterial({ color: new THREE.Color(cfg.stripe && cfg.stripe.color || "#1e63e0"), roughness: 0.3, metalness: 0.2, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  const stripeSilver = new THREE.MeshStandardMaterial({ color: 0xc8ccd4, roughness: 0.25, metalness: 0.8, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  const headM = new THREE.MeshBasicMaterial({ color: 0xfff3d0 }), tailM = new THREE.MeshBasicMaterial({ color: 0x7a0a0a });
  const parts = {}, put = (name, o, detach = false) => { o.name = name; car.add(o); if (detach) parts[name] = o; return o; };
  // body, shell, glass
  const body = put("body", mesh(extrude(P.pts, W, 0.1), paint));
  const cabPts = P.cab.map(([x, y]) => [x, y]); const side = (s) => { const sh = new THREE.Shape(); cabPts.forEach((p, i) => (i ? sh.lineTo(p[0], p[1]) : sh.moveTo(p[0], p[1]))); const g = new THREE.ShapeGeometry(sh); g.scale(0.94, 1.0, 1); g.translate(0.05, 0.015, 0); g.rotateY(-Math.PI / 2); g.translate(s * (W / 2 + 0.005), 0, 0); return mesh(g, glass); };
  const winL = put("winL", side(-1)), winR = put("winR", side(1)); winL.rotation.y = 0; winR.rotation.y = Math.PI; winR.position.x = 0; winL.position.x = 0; winR.position.set(0, 0, 0);
  // windshield and rear glass slabs
  const ws = put("windshield", box(W * 0.8, 0.02, 0.9, glass)); ws.position.set(0, 1.1, 0.72); ws.rotation.x = -(Math.atan2(1.29 - 0.9, 0.98 - 0.42)) ; ws.scale.set(1, 1, 1); ws.geometry = new THREE.BoxGeometry(W * 0.8, 0.02, Math.hypot(0.56, 0.38) * 1.02);
  const rw = put("rearGlass", box(W * 0.76, 0.02, 0.9, glass)); rw.position.set(0, 1.17, -1.14); rw.rotation.x = Math.atan2(1.31 - 1.02, 0.83) * 1; 
  // flared arches (wide body)
  const wheelZ = [P.wb / 2, -P.wb / 2], archR = 0.57, wx = W / 2 + 0.07;
  const arch = (() => { const sh = new THREE.Shape(); sh.absarc(0, 0, archR, 0, Math.PI, false); const hole = new THREE.Path(); hole.absarc(0, 0, archR - 0.17, 0, Math.PI, true); sh.holes.push(hole); return new THREE.ExtrudeGeometry(sh, { depth: 0.28, bevelEnabled: true, bevelThickness: 0.04, bevelSize: 0.04, bevelSegments: 2, curveSegments: 14 }); })();
  const wheels = [];
  const rimStyle = cfg.rims && cfg.rims.style || 0, rimCol = new THREE.Color(cfg.rims && cfg.rims.color || "#c9ccd2");
  const rimM = new THREE.MeshStandardMaterial({ color: rimCol, roughness: 0.2, metalness: 1, envMapIntensity: 1.5 }), tyreM = new THREE.MeshStandardMaterial({ color: 0x101113, roughness: 0.92 });
  const discM = new THREE.MeshStandardMaterial({ color: 0x8b8e93, roughness: 0.4, metalness: 0.9, emissive: 0xff3b00, emissiveIntensity: 0 });
  for (let i = 0; i < 4; i++) {
    const fr = i < 2, right = i % 2 === 1, z = fr ? wheelZ[0] : wheelZ[1], x = right ? 1 : -1;
    const piv = new THREE.Group(); piv.position.set(x * (W / 2 + 0.0), 0.36, z); const spin = new THREE.Group(); piv.add(spin);
    const tg = new THREE.CylinderGeometry(0.355, 0.355, 0.3, 28); tg.rotateZ(Math.PI / 2); spin.add(mesh(tg, tyreM));
    const wall = new THREE.CylinderGeometry(0.27, 0.27, 0.31, 24); wall.rotateZ(Math.PI / 2); spin.add(mesh(wall, rimM));
    const dish = new THREE.CylinderGeometry(0.2, 0.2, 0.32, 20); dish.rotateZ(Math.PI / 2); const dm = mesh(dish, black); dm.position.x = x * 0.0; spin.add(dm);
    const spokes = rimStyle === 1 ? 10 : 5;
    for (let k = 0; k < spokes; k++) { const sp = box(0.06, rimStyle === 1 ? 0.5 : 0.52, rimStyle === 1 ? 0.03 : 0.07, rimM, x * 0.16, 0, 0); sp.rotation.x = (k / spokes) * Math.PI; spin.add(sp); }
    const cap = new THREE.CylinderGeometry(0.06, 0.06, 0.34, 10); cap.rotateZ(Math.PI / 2); spin.add(mesh(cap, chrome));
    const disc = new THREE.CylinderGeometry(0.235, 0.235, 0.03, 24); disc.rotateZ(Math.PI / 2); const dsc = mesh(disc, discM); dsc.position.x = -x * 0.08; spin.add(dsc);
    const cal = box(0.07, 0.17, 0.11, new THREE.MeshStandardMaterial({ color: 0xc41414, roughness: 0.4 }), -x * 0.1, 0.12, 0); piv.add(cal);
    car.add(piv); wheels.push({ piv, spin, front: fr, right });
    const fl = mesh(arch, paint); fl.position.set(x * (W / 2 - 0.02) - (right ? 0.0 : 0.28), 0.36, z); fl.name = "flare"; car.add(fl);
  }
  // hood vents, side exits, splitter, diffuser, mirrors, door lines
  const hv = P.hood; const hoodSlab = put("hood", (() => { const g = new THREE.BoxGeometry(W * 0.86, 0.025, Math.abs(hv[0][0] - hv[hv.length - 1][0])); const m = mesh(g, paint); m.position.set(0, (hv[0][1] + hv[hv.length - 1][1]) / 2 + 0.03, (hv[0][0] + hv[hv.length - 1][0]) / 2); m.rotation.x = -Math.atan2(hv[hv.length - 1][1] - hv[0][1], Math.abs(hv[0][0] - hv[hv.length - 1][0])) * -1; return m; })(), true);
  for (const s of [-1, 1]) { const v = box(0.22, 0.02, 0.5, black); v.position.set(s * 0.36, (hv[0][1] + hv[hv.length - 1][1]) / 2 + 0.06, hv[0][0] * 0.82 + hv[hv.length - 1][0] * 0.18); v.rotation.x = hoodSlab.rotation.x; car.add(v); const ex = new THREE.CylinderGeometry(0.06, 0.06, 0.5, 10); ex.rotateX(Math.PI / 2); const e = mesh(ex, chrome); e.position.set(s * (W / 2 + 0.03), 0.2, -0.2); car.add(e); const mir = box(0.08, 0.08, 0.2, paint, s * (W / 2 + 0.12), 0.98, 0.68); car.add(mir); }
  const frontB = put("bumperF", box(W * 0.98, 0.22, 0.34, paint, 0, 0.36, P.pts[2][0] - 0.1), true); const splitter = box(W * 1.02, 0.03, 0.36, carbon, 0, 0.2, P.pts[2][0] + 0.02); car.add(splitter);
  const grille = box(W * 0.5, 0.1, 0.03, black, 0, 0.42, P.pts[2][0] + 0.09); car.add(grille);
  const trunk = put("trunk", box(W * 0.86, 0.025, 0.6, paint, 0, P.pts[7][1] + 0.025, P.pts[7][0] + 0.32), true);
  const diff = box(W * 0.8, 0.12, 0.3, carbon, 0, 0.3, P.pts[9][0] + 0.0); car.add(diff);
  // doors (thin slabs on the sides so they can fly off)
  for (const s of [-1, 1]) put(s < 0 ? "doorL" : "doorR", box(0.03, 0.46, 1.25, paint, s * (W / 2 + 0.02), 0.62, 0.0), true);
  // lights
  for (const s of [-1, 1]) { const hl = box(0.38, 0.1, 0.08, headM, s * 0.6, P.pts[2][1] + 0.1, P.pts[2][0] - 0.06); hl.rotation.x = 0.35; car.add(hl); }
  const tail = box(W * 0.84, 0.09, 0.05, tailM, 0, P.pts[9][1] + 0.12, P.pts[9][0] - 0.01); car.add(tail);
  // stripes: a wide blue stripe edged in silver, run over bonnet, roof and tail
  const stripeOn = !cfg.stripe || cfg.stripe.on !== false;
  if (stripeOn) { const blue = mesh(extrude(P.pts, 0.34, 0.02, 1.012), stripeBlue), sl = mesh(extrude(P.pts, 0.07, 0.01, 1.015), stripeSilver), sr = sl.clone(); sl.position.x = -0.27; sr.position.x = 0.27; car.add(blue, sl, sr); }
  // rear wing
  const wingTop = box(W * 0.98, 0.04, 0.34, carbon, 0, 1.38, -2.05); const wingKind = cfg.wing ?? P.wing;
  const wingG = new THREE.Group(); wingG.name = "wing";
  if (wingKind > 0) { const tall = wingKind === 3 ? 0.2 : wingKind === 2 ? 0.0 : 0.1; wingTop.position.y = 1.3 + tall; wingG.add(wingTop); if (wingKind !== 2) for (const s of [-1, 1]) { wingG.add(box(0.06, 0.34 + tall, 0.2, carbon, s * W * 0.32, 1.14 + tall / 2, -2.05)); wingG.add(box(0.03, 0.2, 0.4, carbon, s * W * 0.5, 1.34 + tall, -2.05)); } if (wingKind === 2) { wingTop.scale.set(1, 1.5, 0.7); wingTop.position.set(0, 1.02, -2.28); } }
  car.add(wingG);
  const kitG = new THREE.Group(); kitG.name = "kit"; if ((cfg.kit || 0) >= 1) { for (const s of [-1, 1]) kitG.add(box(0.1, 0.14, 2.2, carbon, s * (W / 2 + 0.07), 0.28, 0)); } if ((cfg.kit || 0) >= 2) { kitG.add(box(W * 1.04, 0.05, 0.5, carbon, 0, 0.17, P.pts[2][0] + 0.1)); } car.add(kitG);
  // brake glow, tail glow sprite, nos flames
  const flame = new THREE.Group(); flame.visible = false; for (const s of [-1, 1]) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.1, 1.2, 8, 1, true), new THREE.MeshBasicMaterial({ color: 0xff8a2a, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false })); f.rotation.x = -Math.PI / 2; f.position.set(s * (W / 2 + 0.03), 0.2, -2.6 - 0.2); flame.add(f); } car.add(flame);
  const shadow = new THREE.Mesh(new THREE.PlaneGeometry(W * 1.9, P.len * 1.3), new THREE.MeshBasicMaterial({ map: shadowTex(), transparent: true, depthWrite: false, opacity: 0.85, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 })); shadow.rotation.x = -Math.PI / 2; shadow.position.y = 0.04; group.add(shadow);
  car.position.y = 0.0; // car local origin = ground contact; body bottom at 0.24
  const api = { group, car, body, parts, wheels, paint, glass, tailM, headM, discM, flame, shadow, cfg, P, wingG, kitG, windshield: ws, detached: {}, cracked: false };
  return api;
}
let _sh = null;
function shadowTex() { if (_sh) return _sh; const c = document.createElement("canvas"); c.width = c.height = 64; const g = c.getContext("2d"), gr = g.createRadialGradient(32, 32, 4, 32, 32, 32); gr.addColorStop(0, "rgba(0,0,0,.75)"); gr.addColorStop(0.7, "rgba(0,0,0,.35)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); _sh = new THREE.CanvasTexture(c); return _sh; }

// per-frame pose from physics state
export function poseHero(api, v, dt, alpha = 1) {
  const g = api.group, car = api.car;
  g.position.set(v.rx ?? v.x, (v.ry ?? v.y), v.rz ?? v.z); g.rotation.set(0, v.rh ?? v.h, 0, "YXZ");
  const sq = v.ground ? Math.sin((v.bump || 0) * 9) * 0.01 : 0;
  car.rotation.set(-(v.pitch || 0) * 0.9 + (v.lonG || 0) * 0.02, 0, (v.roll || 0) * 0.9 + (v.latG || 0) * 0.022, "XYZ"); car.position.y = 0.0 + sq;
  if (api.glb) poseGlbWheels(api, v); else api.wheels.forEach((w, i) => { w.spin.rotation.x = (v.wheelRot || 0); if (w.front) w.piv.rotation.y = (v.steerS || 0) * -1.0; });
  if (!api.glb) api.discM.emissiveIntensity = clamp((v.brakeHeat || 0) * 1.6, 0, 1.4);
  api.tailM.color.setHex(v.ctrl && v.ctrl.brake > 0.1 ? 0xff2a1a : 0x7a0a0a);
  api.flame.visible = !!v.nosOn || (v.backfire || 0) > 0; if (api.flame.visible) { const s = 0.7 + Math.random() * 0.6; api.flame.scale.set(1, 1, s * (v.nosOn ? 1.5 : 0.8)); }
}
export function applyLivery(api, cfg) {
  const m = api.paint; const [met, rough, cc, ccr] = PAINT[cfg.paint && cfg.paint.finish || "gloss"]; m.color.set(cfg.paint && cfg.paint.color || "#1b3ea8"); m.metalness = met; m.roughness = rough; m.clearcoat = cc; m.clearcoatRoughness = ccr;
  if (m.iridescence !== undefined) m.iridescence = (cfg.paint && cfg.paint.finish) === "pearl" ? 0.9 : 0; m.needsUpdate = true;
  api.glass.color.set(cfg.tint === 2 ? "#020305" : cfg.tint === 1 ? "#0a1018" : "#16222e");
}
export function detachPanel(api, name, scene, v, debris) {
  const p = api.parts[name]; if (!p || api.detached[name] || !p.visible) return null; api.detached[name] = true; p.visible = false;
  const m = p.clone(); m.material = p.material; scene.add(m); p.getWorldPosition(m.position); m.quaternion.setFromRotationMatrix(p.matrixWorld);
  const s = Math.max(6, v.speed * 0.6); const d = { m, vx: v.vx * 0.8 + (Math.random() - 0.5) * 6, vy: 4 + Math.random() * 6, vz: v.vz * 0.8 + (Math.random() - 0.5) * 6, wx: (Math.random() - 0.5) * 10, wy: (Math.random() - 0.5) * 10, wz: (Math.random() - 0.5) * 10, life: 6 };
  debris.push(d); return d;
}
export function repairAll(api) { for (const k in api.parts) api.parts[k].visible = true; api.detached = {}; api.cracked = false; api.windshield.visible = true; }

// ------------------------------------------------------------------------------------------------ traffic + police shapes (merged, vertex coloured)
const KINDS = {
  sedan:  { len: 4.5, wid: 1.8, prof: [[-2.25, .3], [2.25, .3], [2.3, .62], [1.85, .86], [.95, .95], [.5, 1.42], [-1.0, 1.42], [-1.7, 1.0], [-2.2, .96], [-2.3, .66]], wb: 2.7 },
  hatch:  { len: 3.9, wid: 1.74, prof: [[-1.95, .3], [1.95, .3], [2.0, .62], [1.5, .84], [.75, .92], [.3, 1.46], [-1.25, 1.5], [-1.9, 1.0], [-1.98, .6]], wb: 2.4 },
  suv:    { len: 4.9, wid: 1.95, prof: [[-2.45, .38], [2.45, .38], [2.5, .8], [2.1, 1.05], [1.0, 1.12], [.6, 1.78], [-1.9, 1.8], [-2.45, 1.4]], wb: 2.9 },
  van:    { len: 5.3, wid: 2.0, prof: [[-2.65, .35], [2.65, .35], [2.7, .75], [2.2, 1.1], [1.3, 1.3], [.9, 1.95], [-2.6, 2.1]], wb: 3.2 },
  truck:  { len: 7.2, wid: 2.4, prof: [[-3.6, .5], [3.6, .5], [3.6, 1.5], [3.2, 1.8], [2.6, 2.2], [2.0, 2.3], [1.8, 1.5], [1.5, 1.5], [1.5, 3.3], [-3.6, 3.3]], wb: 4.8 },
  bus:    { len: 10.8, wid: 2.55, prof: [[-5.4, .45], [5.4, .45], [5.5, 1.0], [5.2, 3.0], [5.0, 3.3], [-5.3, 3.3], [-5.45, 1.2]], wb: 6.2 },
  patrol: { len: 4.7, wid: 1.86, prof: [[-2.35, .3], [2.35, .3], [2.42, .64], [1.95, .88], [.95, .97], [.5, 1.45], [-1.0, 1.45], [-1.75, 1.02], [-2.3, .98], [-2.4, .68]], wb: 2.8 },
  interceptor: { len: 4.7, wid: 1.92, prof: [[-2.35, .26], [2.35, .26], [2.46, .56], [2.0, .78], [1.0, .93], [.4, 1.33], [-.8, 1.34], [-1.6, 1.04], [-2.2, 1.0], [-2.42, .74]], wb: 2.7 },
  swat:   { len: 5.2, wid: 2.1, prof: [[-2.6, .4], [2.6, .4], [2.66, .9], [2.2, 1.2], [1.2, 1.3], [.7, 2.0], [-2.6, 2.1]], wb: 3.1 },
  federal: { len: 4.8, wid: 1.96, prof: [[-2.4, .24], [2.4, .24], [2.5, .54], [2.05, .76], [1.0, .9], [.4, 1.3], [-.9, 1.32], [-1.7, 1.02], [-2.3, .98], [-2.5, .72]], wb: 2.75 },
  rhino:  { len: 6.4, wid: 2.6, prof: [[-3.2, .5], [3.2, .5], [3.3, 1.2], [2.9, 1.8], [2.2, 2.2], [1.4, 2.4], [1.0, 3.0], [-3.2, 3.0]], wb: 4.0 },
};
export const VEH_KINDS = KINDS;
const cGeo = (g, c) => { const n = g.attributes.position.count, a = new Float32Array(n * 3); const col = new THREE.Color(c); for (let i = 0; i < n; i++) { a[i * 3] = col.r; a[i * 3 + 1] = col.g; a[i * 3 + 2] = col.b; } g.setAttribute("color", new THREE.BufferAttribute(a, 3)); return g.index ? g.toNonIndexed() : g; };
export function vehicleGeometry(kind, opt = {}) {
  const K = KINDS[kind], parts = [], W = K.wid;
  const body = cGeo(extrude(K.prof, W, 0.06), opt.body || "#ffffff"); parts.push(body);
  const top = K.prof.reduce((a, p) => Math.max(a, p[1]), 0);
  // windows: a dark band slightly outside the body over the cabin region
  const cabY0 = kind === "bus" ? 1.45 : kind === "truck" ? 1.9 : top * 0.68, cabY1 = top - 0.04;
  if (kind === "bus") for (const s of [-1, 1]) { const g = new THREE.BoxGeometry(0.03, 0.9, K.len * 0.86); g.translate(s * (W / 2 + 0.01), 2.3, 0); parts.push(cGeo(g, "#14202c")); }
  else if (kind !== "truck") { const xs = K.prof.filter((p) => p[1] > cabY0 - 0.1).map((p) => p[0]); const x0 = Math.min(...xs) + 0.1, x1 = Math.max(...xs) - 0.12; for (const s of [-1, 1]) { const g = new THREE.BoxGeometry(0.03, cabY1 - cabY0, x1 - x0); g.translate(s * (W / 2 + 0.01), (cabY0 + cabY1) / 2, (x0 + x1) / 2); parts.push(cGeo(g, "#16222e")); } }
  else { const g = new THREE.BoxGeometry(W + 0.02, 0.6, 1.0); g.translate(0, 2.0, 2.15); parts.push(cGeo(g, "#16222e")); }
  // wheels
  const wr = kind === "bus" || kind === "truck" || kind === "rhino" ? 0.5 : kind === "suv" || kind === "swat" ? 0.4 : 0.34, wz = [K.wb / 2, -K.wb / 2];
  for (const z of wz) for (const s of [-1, 1]) { const g = new THREE.CylinderGeometry(wr, wr, 0.26, 12); g.rotateZ(Math.PI / 2); g.translate(s * (W / 2 - 0.05), wr, z); parts.push(cGeo(g, "#101113")); const r = new THREE.CylinderGeometry(wr * 0.62, wr * 0.62, 0.28, 10); r.rotateZ(Math.PI / 2); r.translate(s * (W / 2 - 0.05), wr, z); parts.push(cGeo(r, "#8e9298")); }
  // lights
  const fy = K.prof[2][1], fx = K.prof[2][0];
  for (const s of [-1, 1]) { const g = new THREE.BoxGeometry(0.32, 0.12, 0.06); g.translate(s * W * 0.32, fy - 0.1, fx); parts.push(cGeo(g, "#fff4d0")); const t = new THREE.BoxGeometry(0.28, 0.1, 0.06); t.translate(s * W * 0.34, K.prof[K.prof.length - 1][1] + 0.12, -K.len / 2); parts.push(cGeo(t, "#b01818")); }
  if (kind === "truck") { const g = new THREE.BoxGeometry(W - 0.1, 1.8, 4.6); g.translate(0, 2.4, -1.0); parts.push(cGeo(g, "#e8e8e8")); }
  if (kind === "patrol" || kind === "interceptor" || kind === "federal") { const w = new THREE.BoxGeometry(0.03, 0.45, 1.3); for (const s of [-1, 1]) { const d = w.clone(); d.translate(s * (W / 2 + 0.012), 0.66, 0.0); parts.push(cGeo(d, "#f2f2f2")); } }
  if (kind === "swat" || kind === "rhino") { const g = new THREE.BoxGeometry(W + 0.2, 0.5, 0.35); g.translate(0, 0.75, K.len / 2 + 0.1); parts.push(cGeo(g, "#202428")); const t = new THREE.BoxGeometry(1.4, 0.5, 1.6); t.translate(0, top + 0.25, -0.4); parts.push(cGeo(t, "#2a2f34")); }
  const merged = mergeGeometries(parts.map((p) => (p.index ? p.toNonIndexed() : p)), false); merged.computeBoundingSphere(); return merged;
}
export function lightbarGeometry(kind) { const K = KINDS[kind], top = K.prof.reduce((a, p) => Math.max(a, p[1]), 0), g = new THREE.BoxGeometry(K.wid * 0.62, 0.12, 0.34); g.translate(0, top + 0.08, kind === "swat" || kind === "rhino" ? 1.2 : 0.0); return g; }

// police mesh (individual, so the light bar can flash)
export function buildPoliceMesh(kind) {
  { const K0 = KINDS[kind in KINDS ? kind : "patrol"], gm = buildGlbPolice(kind in KINDS ? kind : "patrol", K0); if (gm) return gm; }
  const colors = { patrol: "#1c2430", interceptor: "#141414", suv: "#202428", federal: "#101820", swat: "#26292c", rhino: "#1e2124" };
  const geo = vehicleGeometry(kind in KINDS ? kind : "patrol"), mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.4, metalness: 0.5, envMapIntensity: 1.0 });
  const body = new THREE.Mesh(geo, mat); mat.color.set(colors[kind] || "#1c2430");
  const g = new THREE.Group(); g.add(body);
  const bar = new THREE.Group(), K = KINDS[kind || "patrol"], top = K.prof.reduce((a, p) => Math.max(a, p[1]), 0);
  const red = new THREE.Mesh(new THREE.BoxGeometry(K.wid * 0.3, 0.12, 0.3), new THREE.MeshBasicMaterial({ color: 0xff2020 })), blue = new THREE.Mesh(new THREE.BoxGeometry(K.wid * 0.3, 0.12, 0.3), new THREE.MeshBasicMaterial({ color: 0x2060ff }));
  red.position.set(-K.wid * 0.17, top + 0.08, kind === "swat" || kind === "rhino" ? 1.2 : 0); blue.position.set(K.wid * 0.17, top + 0.08, red.position.z); bar.add(red, blue); g.add(bar);
  const sh = new THREE.Mesh(new THREE.PlaneGeometry(K.wid * 1.8, K.len * 1.25), new THREE.MeshBasicMaterial({ map: shadowTex(), transparent: true, depthWrite: false, opacity: 0.85, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 })); sh.rotation.x = -Math.PI / 2; sh.position.y = 0.04; g.add(sh);
  return { group: g, body, red, blue, mat, kind };
}
export function buildHeli() {
  const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: 0x1a1f26, roughness: 0.5, metalness: 0.4 });
  const cab = new THREE.Mesh(new THREE.SphereGeometry(1.4, 12, 8), m); cab.scale.set(1, 0.9, 1.6); g.add(cab);
  const tail = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.3, 4.4), m); tail.position.set(0, 0.2, -3.4); g.add(tail);
  const fin = new THREE.Mesh(new THREE.BoxGeometry(0.1, 1.2, 0.8), m); fin.position.set(0, 0.7, -5.4); g.add(fin);
  const rotor = new THREE.Group(); for (let i = 0; i < 2; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(9.5, 0.04, 0.3), new THREE.MeshBasicMaterial({ color: 0x0c0c0c })); b.rotation.y = i * Math.PI / 2; rotor.add(b); } rotor.position.y = 1.5; g.add(rotor);
  const beam = new THREE.Mesh(new THREE.ConeGeometry(14, 120, 16, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff3c8, transparent: true, opacity: 0.16, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide })); beam.geometry.translate(0, -60, 0); g.add(beam);
  const light = new THREE.Mesh(new THREE.SphereGeometry(0.25, 8, 6), new THREE.MeshBasicMaterial({ color: 0xfff5d0 })); light.position.set(0, -1.1, 1.4); g.add(light);
  return { group: g, rotor, beam };
}
