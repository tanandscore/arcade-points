// Realistic characters from the supplied art.
//  - Guards: an armoured knight with a real 83-bone skeleton (knight.glb), driven by code so it walks, crouches, climbs, fights.
//  - Kaelen (hero): a hooded assassin sculpt (hero.glb) that has no skeleton, so a skeleton is built for it here and the
//    mesh is skinned to it automatically (nearest-bone weights).
// Both are driven from the same pose values the old cartoon rig used, so the AI and game code did not change.
import * as THREE from "three";
import { fixLoader } from "./fixuv";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { clone as skClone } from "three/examples/jsm/utils/SkeletonUtils.js";

export const humanAssets: any = { knight: null, hero: null, mald: null, noble: null, doctor: null, trav: null, duel: null, maldN: 0, maldMax: 3 };

export async function loadHumanAssets(base: string) {
  const gl = fixLoader(new GLTFLoader()); gl.setMeshoptDecoder(MeshoptDecoder as any);
  const load = (u: string) => new Promise<any>((res, rej) => gl.load(u, res, undefined, rej));
  const [k, h, md] = await Promise.all([load(base + "knight.glb").catch((e) => { console.warn("knight model", e); return null; }), load(base + "hero.glb").catch((e) => { console.warn("hero model", e); return null; }), load(base + "mald.glb").catch((e) => { console.warn("mald model", e); return null; })]);
  const civ = await Promise.all(["civ_noble", "civ_doctor", "civ_traveller", "civ_duelist"].map((n) => load(base + n + ".glb").catch((e) => { console.warn(n, e); return null; })));
  humanAssets.noble = civ[0] ? civ[0].scene : null; humanAssets.doctor = civ[1] ? civ[1].scene : null; humanAssets.trav = civ[2] ? civ[2].scene : null; humanAssets.duel = civ[3] ? civ[3].scene : null;
  humanAssets.mald = md ? md.scene : null; humanAssets.knight = k ? k.scene : null; humanAssets.hero = h ? h.scene : null;
}

const AX = new THREE.Vector3(1, 0, 0), AY = new THREE.Vector3(0, 1, 0), AZ = new THREE.Vector3(0, 0, 1);
const qx = (a: number) => new THREE.Quaternion().setFromAxisAngle(AX, a);
const qy = (a: number) => new THREE.Quaternion().setFromAxisAngle(AY, a);
const qz = (a: number) => new THREE.Quaternion().setFromAxisAngle(AZ, a);
const clampv = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
const tmpQ = new THREE.Quaternion();

// orientation of a node in the model's own space (the product of local rotations from the model root down to the node)
function modelQuat(n: any, top: any, out = new THREE.Quaternion()) { out.identity(); for (let x = n; x && x !== top; x = x.parent) out.premultiply(x.quaternion); return out; }
// make a bone take the model-space orientation R * (its rest orientation), whatever its parent is currently doing
function setW(bone: any, R: THREE.Quaternion, top: any) { modelQuat(bone.parent, top, tmpQ).invert(); bone.quaternion.copy(tmpQ).multiply(R).multiply(bone.userData.restW); }
function noteRest(bones: any[], top: any) { for (const b of bones) if (b) b.userData.restW = modelQuat(b, top); }

// stand-in objects with the same fields the old cartoon rig had, so pose() can keep writing to them
function proxyRig(root: any) {
  const g = () => new THREE.Group();
  const r: any = { hips: g(), torso: null, head: g(), armL: g(), armR: g(), legL: g(), legR: g(), cloak: g(), wp: null, weapon: null, shield: null, root, k: { x: 0, a: 0 } };
  r.hips.position.y = 0.95; return r;
}

// ===================================================================================================================
// KNIGHT (guards, Praetorians, marksmen)
// ===================================================================================================================
const KNIGHT_TINT: any = { watch: [0.55, 0.62, 0.72], marks: [0.42, 0.5, 0.4], praet: [0.62, 0.2, 0.2] };

export function makeKnight(kind: string, scale: number) {
  const src = humanAssets.knight; if (!src) return null;
  const m = skClone(src) as any; const model = new THREE.Group(); model.rotation.y = Math.PI; model.add(m); const wrap = new THREE.Group(); wrap.add(model);
  m.updateMatrixWorld(true);
  const B: any = {}; m.traverse((n: any) => { if (n.isBone) B[n.name.replace(/_\d+$/, "")] = n; });
  const need = ["Pelvis", "Spine", "Torso", "Neck", "Head", "UpperarmL", "UpperarmR", "ForearmL", "ForearmR", "HandR", "ThighL", "ThighR", "LowerLegL", "LowerLegR", "FootL", "FootR"];
  if (need.some((k) => !B[k])) return null;
  noteRest(Object.values(B), m);
  // per-guard materials (the telegraph glow must not light every guard), tinted per kind
  const tint = KNIGHT_TINT[kind] || KNIGHT_TINT.watch; let body: any = null, spear: any = null; const box = new THREE.Box3();
  m.traverse((n: any) => { if (!n.isMesh) return; n.castShadow = true; n.frustumCulled = false; n.material = n.material.clone(); const nm = n.material.name; if (nm === "Spear_Material") spear = n; else { if (nm === "Guard_Material") { body = n; n.material.color.setRGB(tint[0], tint[1], tint[2]); n.material.metalness = Math.min(0.85, (n.material.metalness || 0.5)); n.material.roughness = Math.max(0.5, n.material.roughness || 0.6); n.material.emissive = new THREE.Color(0, 0, 0); } box.expandByObject(n); } });
  const hgt = box.max.y - box.min.y || 1.9; const s = (1.82 * scale) / hgt; wrap.scale.setScalar(s);
  const rest = { x: 0, y: -box.min.y }; model.position.y = rest.y; // feet on the ground
  const r = proxyRig(wrap); r.torso = { material: body ? body.material : { emissive: new THREE.Color() } };
  const side: any = {}; for (const k of ["UpperarmL", "UpperarmR"]) { const p = new THREE.Vector3(); B[k].getWorldPosition(p); m.worldToLocal(p); side[k] = p.x < 0 ? 1 : -1; } // +1: lowers with positive Z
  // spear: pull it out of the scene and carry it in the right hand
  const wp = new THREE.Object3D(); B.HandR.add(wp); r.wp = wp; r.weapon = new THREE.Object3D(); let ownMarks = false;
  if (spear) {
    const sb = new THREE.Box3().setFromObject(spear), g = new THREE.Vector3((sb.min.x + sb.max.x) / 2, sb.min.y + (sb.max.y - sb.min.y) * 0.4, (sb.min.z + sb.max.z) / 2);
    const sw = spear.matrixWorld.clone(); spear.removeFromParent(); wp.add(spear); spear.matrixAutoUpdate = false; spear.matrix.copy(new THREE.Matrix4().makeTranslation(-g.x, -g.y, -g.z).multiply(sw)); r.weapon = spear;
    if (kind === "marks") { spear.visible = false; ownMarks = true; }
  }
  if (ownMarks) { const bowM = new THREE.MeshStandardMaterial({ color: "#3a2a18", roughness: 0.8 }); const bow = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.05, 0.62), bowM), arm = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.04, 0.05), bowM); bow.position.set(0, 0, 0.3); arm.position.set(0, 0, 0.45); const g2 = new THREE.Group(); g2.add(bow, arm); g2.scale.setScalar(1 / s); wp.add(g2); r.weapon = g2; }
  const hasSpear = !!spear && kind !== "marks";
  const L = (k: string) => B[k + "L"], R = (k: string) => B[k + "R"];
  const legs = [[L("Thigh"), L("LowerLeg"), L("Foot"), "legL"], [R("Thigh"), R("LowerLeg"), R("Foot"), "legR"]];
  const arms = [[L("Upperarm"), L("Forearm"), L("Shoulder_Pad"), "armL"], [R("Upperarm"), R("Forearm"), R("Shoulder_Pad"), "armR"]];
  const names = Object.keys(B); const pad = (k: string) => B[names.find((n) => n.startsWith("Shoulder_Pad") && n.endsWith(k)) as string];
  arms[0][2] = pad("L"); arms[1][2] = pad("R");
  const thighArm = [B[names.find((n) => n.startsWith("Thigh_Armor") && n.endsWith("L")) as string], B[names.find((n) => n.startsWith("Thigh_Armor") && n.endsWith("R")) as string]];
  const FW = -1; // this model faces -z; the wrapper turns it round, so a forward swing is a negative angle about x in its own space
  r.sync = () => {
    const hx = r.hips.rotation.x, ry = r.hips.rotation.y, hdx = r.head.rotation.x, drop = Math.max(0, 0.95 - r.hips.position.y), crouch = drop > 0.08;
    model.position.y = rest.y - (drop * 0.92) / s; // lower the whole body when crouching; the bent knees below keep the feet planted
    const a = drop > 0.01 ? Math.acos(clampv(1 - drop / 0.9, 0.3, 1)) : 0;
    setW(B.Pelvis, qx(0), m);
    setW(B.Spine, qy(ry * 0.4).multiply(qx(-hx * 0.4)), m); setW(B.Torso, qy(ry).multiply(qx(-hx)), m);
    setW(B.Neck, qy(ry).multiply(qx(-(hx + hdx) * 0.5)), m); setW(B.Head, qy(ry).multiply(qx(-(hx + hdx))), m);
    for (let i = 0; i < 2; i++) {
      const [th, sh, ft, key] = legs[i] as any[]; const sw = r[key].rotation.x + (crouch ? 0.5 : 0);
      const pt = -sw * 0.8 + a, kn = 2 * a + Math.max(0, sw) * 1.1 + Math.max(0, -sw) * 0.25;
      setW(th, qx(pt), m); setW(sh, qx(pt - kn), m); setW(ft, qx(0), m); if (thighArm[i]) setW(thighArm[i], qx(pt * 0.6), m);
      const [up, fo, pd, ak] = arms[i] as any[]; const A = r[ak], swing = -A.rotation.x, splay = Math.abs(A.rotation.z), sg = side[i === 0 ? "UpperarmL" : "UpperarmR"];
      const low = (1.3 - splay * 1.3) * sg, tw = clampv(swing, -2.6, 3.0), flex = swing > 0.9 ? 0.15 : 0.3 + Math.min(0.5, Math.abs(r.legL.rotation.x) * 0.5);
      setW(up, qx(tw).multiply(qz(low)), m); setW(fo, qx(tw + (hasSpear && i === 1 && swing < 0.5 ? 0.9 : flex)).multiply(qz(low)), m); if (pd) setW(pd, qx(tw * 0.3).multiply(qz(low * 0.35)), m);
    }
    if (hasSpear || ownMarks) { const f = clampv((-r.armR.rotation.x - 0.4) / 1.1, 0, 1); modelQuat(wp.parent, m, tmpQ).invert(); wp.quaternion.copy(tmpQ).multiply(qx(-Math.PI / 2 * f - 0.1 * (1 - f))); }
  };
  r.sync();
  const root = new THREE.Group(); root.add(wrap); root.userData.rig = r; r.root = root;
  return root;
}

// ===================================================================================================================
// HERO: skin a skeleton-less sculpt
// ===================================================================================================================
export function makeSculptHero(scale: number, key = "hero", flip = false) {
  const src = humanAssets[key]; if (!src) return null;
  const inst = src.clone(true) as any; inst.updateMatrixWorld(true);
  // bounding box in the sculpt's own space
  const box = new THREE.Box3().setFromObject(inst), H0 = box.max.y - box.min.y, k = (1.82 * scale) / H0;
  const cx = (box.min.x + box.max.x) / 2 + 0.06 * 0, cz = (box.min.z + box.max.z) / 2;
  const H = 1.82 * scale; const hv = (f: number) => f * H;
  // joint positions (as fractions of the body height). The sculpt stands with the arms hanging a little outward.
  const J: any = { hip: [0, 0.52, 0.0], chest: [0, 0.72, 0], neck: [0, 0.83, 0], headTop: [0, 0.96, 0.0] };
  const side = (s: number) => ({ th: [s * 0.055, 0.51, 0], kn: [s * 0.06, 0.285, 0.015], an: [s * 0.062, 0.045, 0], to: [s * 0.062, 0.0, 0.07], sh: [s * 0.11, 0.80, 0], el: [s * 0.17, 0.63, 0.0], wr: [s * 0.21, 0.47, 0.03], hd: [s * 0.225, 0.40, 0.04] });
  const SL = side(-1), SR = side(1);
  const P = (a: number[]) => new THREE.Vector3(hv(a[0]), hv(a[1]), hv(a[2]));
  // bones
  const mk = (name: string, parent: any, at: number[], parentAt: number[] | null) => { const b = new THREE.Bone(); b.name = name; const p = P(at); if (parent) b.position.copy(p).sub(P(parentAt as number[])); else b.position.copy(p); if (parent) parent.add(b); b.userData.restW = new THREE.Quaternion(); return b; };
  const root = mk("pelvis", null, J.hip, null), spine = mk("spine", root, J.chest, J.hip), neck = mk("neck", spine, J.neck, J.chest), head = mk("head", neck, J.headTop, J.neck);
  const bonesArr: any[] = [root, spine, neck, head]; const idx: any = { pelvis: 0, spine: 1, neck: 2, head: 3 };
  const limb = (S: any, tag: string) => {
    const th = mk("thigh" + tag, root, S.th, J.hip), kn = mk("shin" + tag, th, S.kn, S.th), an = mk("foot" + tag, kn, S.an, S.kn);
    const sh = mk("upperarm" + tag, spine, S.sh, J.chest), el = mk("forearm" + tag, sh, S.el, S.sh), wr = mk("hand" + tag, el, S.wr, S.el);
    for (const [n, b] of [["thigh", th], ["shin", kn], ["foot", an], ["upper", sh], ["fore", el], ["hand", wr]] as any[]) { idx[n + tag] = bonesArr.length; bonesArr.push(b); }
    return { th, kn, an, sh, el, wr };
  };
  const bl = limb(SL, "L"), br = limb(SR, "R");
  root.updateMatrixWorld(true);
  const skel = new THREE.Skeleton(bonesArr);
  // capsule segments: [bone index, from, to, weight scale]
  const seg = (b: string, a: number[], c: number[], w = 1) => ({ b: idx[b], a: P(a), c: P(c), w });
  const segs = [seg("pelvis", J.hip, [0, 0.56, 0]), seg("spine", [0, 0.56, 0], J.chest), seg("spine", J.chest, [0, 0.81, 0], 1), seg("neck", [0, 0.81, 0], [0, 0.865, 0], 1), seg("head", [0, 0.865, 0], J.headTop),
    ...[[SL, "L"], [SR, "R"]].flatMap(([S, t]: any) => [seg("thigh" + t, S.th, S.kn), seg("shin" + t, S.kn, S.an), seg("foot" + t, S.an, S.to), seg("upper" + t, S.sh, S.el), seg("fore" + t, S.el, S.wr), seg("hand" + t, S.wr, S.hd)])];
  const sd = (p: THREE.Vector3, a: THREE.Vector3, c: THREE.Vector3) => { const ab = c.clone().sub(a), t = clampv(p.clone().sub(a).dot(ab) / Math.max(1e-9, ab.lengthSq()), 0, 1); return p.distanceTo(a.clone().addScaledVector(ab, t)); };
  const out = new THREE.Group(); const skinned: any[] = [];
  inst.traverse((n: any) => {
    if (!n.isMesh) return; const g = n.geometry.clone(); for (const nm of ["position", "normal"]) { const at = g.attributes[nm]; if (at && (at.normalized || !(at.array instanceof Float32Array))) { const f = new Float32Array(at.count * 3); for (let i = 0; i < at.count; i++) { f[i * 3] = at.getX(i); f[i * 3 + 1] = at.getY(i); f[i * 3 + 2] = at.getZ(i); } g.setAttribute(nm, new THREE.BufferAttribute(f, 3)); } } for (const nm of ["tangent", "uv1", "uv2"]) g.deleteAttribute(nm); g.applyMatrix4(n.matrixWorld); g.translate(-cx, -box.min.y, -cz); if (flip) g.rotateY(Math.PI); g.scale(k, k, k);
    const pos = g.attributes.position, cnt = pos.count, si = new Uint16Array(cnt * 4), sw = new Float32Array(cnt * 4), v = new THREE.Vector3();
    const sig = 0.045 * H, ds: number[] = new Array(segs.length);
    for (let i = 0; i < cnt; i++) {
      v.fromBufferAttribute(pos, i); for (let s = 0; s < segs.length; s++) ds[s] = sd(v, segs[s].a, segs[s].c);
      // best four segments
      const order = ds.map((d, s) => [d, s]).sort((a, b) => a[0] - b[0]).slice(0, 4); let tot = 0; const ws: number[] = [];
      for (const [d] of order) { const w = Math.exp(-Math.pow(d / sig, 1.4)) + 1e-4; ws.push(w); tot += w; }
      for (let q = 0; q < 4; q++) { si[i * 4 + q] = segs[order[q][1]].b; sw[i * 4 + q] = ws[q] / tot; }
    }
    g.setAttribute("skinIndex", new THREE.Uint16BufferAttribute(si, 4)); g.setAttribute("skinWeight", new THREE.Float32BufferAttribute(sw, 4));
    const mat = n.material.clone(); for (const k in mat) { const t = mat[k]; if (t && t.isTexture && t.channel > 0) t.channel = 0; } mat.needsUpdate = true; mat.side = THREE.DoubleSide; if (mat.metalness !== undefined) mat.metalness = Math.min(mat.metalness, 0.35); if (mat.roughness !== undefined) mat.roughness = Math.max(0.65, mat.roughness); if (key !== "hero" && mat.map) { mat.emissiveMap = mat.map; mat.emissive = new THREE.Color(1, 1, 1); mat.emissiveIntensity = 0.55; mat.metalness = 0.15; }
    const sm = new THREE.SkinnedMesh(g, mat); sm.castShadow = true; sm.frustumCulled = false; sm.add(root); sm.bind(skel, new THREE.Matrix4()); skinned.push(sm); out.add(sm);
  });
  if (!skinned.length) return null;
  out.updateMatrixWorld(true);
  const wrap = new THREE.Group(); wrap.add(out); const r = proxyRig(wrap); r.torso = { material: skinned[0].material }; r.wp = new THREE.Object3D(); r.weapon = new THREE.Object3D();
  const top = out; // bones live under the first skinned mesh; model space = that mesh's space
  const arm = [[bl.sh, bl.el, "armL"], [br.sh, br.el, "armR"]] as any[], leg = [[bl.th, bl.kn, bl.an, "legL"], [br.th, br.kn, br.an, "legR"]] as any[];
  const FW = 1, home = root.position.clone();
  const sm0 = root.parent; // the mesh that actually holds the bones (multi-part sculpts: the last one), so body turns are not cancelled
  r.sync = () => {
    const hx = r.hips.rotation.x, ry = r.hips.rotation.y, hdx = r.head.rotation.x, drop = Math.max(0, 0.95 - r.hips.position.y), crouch = drop > 0.08;
    const a = drop > 0.01 ? Math.acos(clampv(1 - drop / 0.9, 0.3, 1)) : 0;
    root.position.y = home.y - drop * 0.92; setW(root, qx(0), sm0);
    setW(spine, qy(ry * 0.5).multiply(qx(hx * 0.5)), sm0); setW(neck, qx((hx + hdx) * 0.4), sm0); setW(head, qy(ry * 0.5).multiply(qx(hx + hdx)), sm0);
    for (let i = 0; i < 2; i++) {
      const [th, kn, an, key] = leg[i]; const sw = r[key].rotation.x + (crouch ? 0.5 : 0);
      const pt = sw * 0.75 * FW - a, kv = 2 * a + Math.max(0, sw) * 1.1 + Math.max(0, -sw) * 0.25;
      // forward is +z for this model, so a swing forward is a negative angle about x
      setW(th, qx(sw * 0.75 - a * 0 + (-a)), sm0); setW(kn, qx(sw * 0.75 - a + kv), sm0); setW(an, qx(0), sm0);
      const [up, fo, ak] = arm[i]; const A = r[ak], swing = A.rotation.x, splay = A.rotation.z, sg = i === 0 ? 1 : -1;
      const inw = 0.24 * sg - splay * 1.1 * sg, flex = swing < -0.9 ? -0.1 : -0.3 - Math.min(0.5, Math.abs(r.legL.rotation.x) * 0.5);
      setW(up, qx(swing * 0.9).multiply(qz(inw)), sm0); setW(fo, qx(swing * 0.9 + flex).multiply(qz(inw * 0.6)), sm0);
    }
  };
  r.handR = br.wr; r.handL = bl.wr;
  r.sync();
  const rootG = new THREE.Group(); rootG.add(wrap); rootG.userData.rig = r; rootG.userData.offhand = new THREE.Object3D(); r.root = rootG;
  return rootG;
}
