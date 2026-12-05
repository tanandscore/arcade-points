"use client";
// Real armoured fighters for Starbreak's blade duels (replaces the old box-people).
// Model: /public/starbreak/chars/knight.glb (skeleton + sculpted armour). If it is missing the game falls back to the plain humanoid.
import { THREE, sprite } from "@/threeplay/core";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { clone as skClone } from "three/examples/jsm/utils/SkeletonUtils.js";

// One model per fighter type. map: our joint name -> the model's bone name (after cleaning). flip: model faces -Z.
export const CHAR_MODELS = {
  knight: { file: "knight", flip: true, tintMat: "Guard_Material", hide: ["Spear_Material"], map: { Pelvis: "Pelvis", Spine: "Spine", Torso: "Torso", Neck: "Neck", Head: "Head", UpperarmL: "UpperarmL", UpperarmR: "UpperarmR", ForearmL: "ForearmL", ForearmR: "ForearmR", HandR: "HandR", ThighL: "ThighL", ThighR: "ThighR", LowerLegL: "LowerLegL", LowerLegR: "LowerLegR", FootL: "FootL", FootR: "FootR" } },
  trooper: { file: "sentinel", flip: false, map: { Pelvis: "Hips", Spine: "Spine1", Torso: "Spine2", Neck: "Neck", Head: "Head", UpperarmL: "LeftArm", UpperarmR: "RightArm", ForearmL: "LeftForeArm", ForearmR: "RightForeArm", HandR: "RightHand", ThighL: "LeftUpLeg", ThighR: "RightUpLeg", LowerLegL: "LeftLeg", LowerLegR: "RightLeg", FootL: "LeftFoot", FootR: "RightFoot" } },
  ironknight: { file: "ironknight", flip: false, hide: ["sword", "grip1", "crossguard"], map: { Pelvis: "hips", Spine: "core", Torso: "upperSpine", Neck: "neck", Head: "head", UpperarmL: "upperarm01L", UpperarmR: "upperarm01R", ForearmL: "elbowL", ForearmR: "elbowR", HandR: "wristR", ThighL: "upperlegL", ThighR: "upperlegR", LowerLegL: "kneeL", LowerLegR: "kneeR", FootL: "ankleL", FootR: "ankleR" } },
  raider: { file: "raider", flip: false, map: { Pelvis: "b_MF_Pelvis", Spine: "b_MF_Spine", Torso: "b_MF_Spine", Neck: "b_MF_Neck", Head: "b_MF_Head", UpperarmL: "b_MF_UpperArm_L", UpperarmR: "b_MF_UpperArm_R", ForearmL: "b_MF_Forearm_L", ForearmR: "b_MF_Forearm_R", HandR: "b_MF_Hand_R", ThighL: "b_MF_Thigh_L", ThighR: "b_MF_Thigh_R", LowerLegL: "b_MF_Calf_L", LowerLegR: "b_MF_Calf_R", FootL: "b_MF_Foot_L", FootR: "b_MF_Foot_R" } },
};
const srcs = {}; let ready = null;
export function loadChars() {
  if (ready) return ready;
  const gl = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  ready = Promise.all(Object.entries(CHAR_MODELS).map(([k, d]) => new Promise((res) => gl.load(`/starbreak/chars/${d.file}.glb`, (g) => { srcs[k] = g.scene; res(true); }, undefined, () => res(false)))));
  return ready;
}
export const hasChars = (k = "knight") => !!srcs[k] || !!srcs.knight;
const clean = (n) => n.replace(/^mixamorig:?/, "").replace(/\s+/g, "_").replace(/(_\d+)+$/, "").replace(/^_+|_+$/g, "");

const qG = new THREE.Quaternion(), qW = new THREE.Quaternion(), tmpQ = new THREE.Quaternion(), ax = new THREE.Vector3();
const qa = (x, y, z) => new THREE.Quaternion().setFromAxisAngle(ax.set(x, y, z), 1);
const qx = (a) => new THREE.Quaternion().setFromAxisAngle(ax.set(1, 0, 0), a), qy = (a) => new THREE.Quaternion().setFromAxisAngle(ax.set(0, 1, 0), a), qz = (a) => new THREE.Quaternion().setFromAxisAngle(ax.set(0, 0, 1), a);
const cl = (v, a, b) => Math.max(a, Math.min(b, v));
function modelQuat(n, top, out = new THREE.Quaternion()) { out.identity(); for (let x = n; x && x !== top; x = x.parent) out.premultiply(x.quaternion); return out; }
function setW(bone, R, top) { modelQuat(bone.parent, top, tmpQ).invert(); bone.quaternion.copy(tmpQ).multiply(R).multiply(bone.userData.restW); }

// o: { model, tint:[r,g,b] (knight only), rifle, blade (hex), emissive, height }
export function makeKnightFighter(o = {}) {
  let key = o.model || "knight"; if (!srcs[key]) key = "knight"; const D = CHAR_MODELS[key], src = srcs[key]; if (!src) return null;
  const m = skClone(src), model = new THREE.Group(); model.rotation.y = D.flip ? Math.PI : 0; model.add(m); const F = D.flip ? 1 : -1;
  const wrap = new THREE.Group(); wrap.add(model); m.updateMatrixWorld(true);
  const raw = {}; m.traverse((n) => { if (n.isBone) { const k = clean(n.name); if (!raw[k]) raw[k] = n; } });
  m.traverse((n) => { if (!n.isBone && !n.isMesh && n !== m) { const k = clean(n.name); if (!raw[k]) raw[k] = n; } }); // some models hang armour pieces on plain joint nodes
  const B = {}; for (const [ours, theirs] of Object.entries(D.map)) B[ours] = raw[theirs];
  const need = ["Pelvis", "Spine", "Torso", "Neck", "Head", "UpperarmL", "UpperarmR", "ForearmL", "ForearmR", "HandR", "ThighL", "ThighR", "LowerLegL", "LowerLegR", "FootL", "FootR"];
  if (need.some((k) => !B[k])) return null;
  for (const b of Object.values(raw)) b.userData.restW = modelQuat(b, m);
  const tint = o.tint || [0.6, 0.62, 0.7]; let spear = null; const box = new THREE.Box3();
  m.traverse((n) => {
    if (!n.isMesh) return; n.castShadow = true; n.frustumCulled = false; n.material = n.material.clone(); const nm = n.material.name;
    if ((D.hide || []).includes(nm)) { n.visible = false; spear = n; }
    else { if (o.tint && nm === D.tintMat) { n.material.color.setRGB(tint[0], tint[1], tint[2]); n.material.metalness = Math.min(0.8, n.material.metalness || 0.5); n.material.roughness = Math.max(0.45, n.material.roughness || 0.6); n.material.emissive = new THREE.Color(o.emissive || 0x000000); n.material.emissiveIntensity = o.emissive ? 0.12 : 0; } box.expandByObject(n); }
  });
  if (spear) spear.visible = false;
  const hgt = box.max.y - box.min.y || 1.9, s = (o.height || 1.85) / hgt; wrap.scale.setScalar(s); model.position.y = -box.min.y;
  const side = {}; for (const k of ["UpperarmL", "UpperarmR"]) { const p = new THREE.Vector3(); B[k].getWorldPosition(p); m.worldToLocal(p); side[k] = p.x < 0 ? 1 : -1; }
  // proxies the duel code poses (same names as the old humanoid)
  const arm = new THREE.Group(), arm2 = new THREE.Group(), legs = [new THREE.Group(), new THREE.Group()], head = new THREE.Group(), body = new THREE.Group();
  const g = new THREE.Group(); g.add(wrap);
  // weapon holder in the right hand; scaled back to metres
  const wp = new THREE.Object3D(); B.HandR.add(wp); const hold = new THREE.Group(); wp.add(hold); g.updateMatrixWorld(true); { const ws = new THREE.Vector3(); wp.getWorldScale(ws); hold.scale.setScalar(1 / (ws.x || 1)); }
  hold.rotation.set(0, 0, 0);
  const L = (k) => B[k + "L"], R = (k) => B[k + "R"];
  const legB = [[L("Thigh"), L("LowerLeg"), L("Foot")], [R("Thigh"), R("LowerLeg"), R("Foot")]], armB = [[L("Upperarm"), L("Forearm")], [R("Upperarm"), R("Forearm")]], A = [arm2, arm];
  const sync = () => {
    wrap.rotation.y = body.rotation.y; wrap.rotation.x = body.rotation.x;
    setW(B.Pelvis, qx(0), m); setW(B.Spine, qx(0), m); setW(B.Torso, qx(0), m); setW(B.Neck, qx(0), m); setW(B.Head, qx(0), m);
    for (let i = 0; i < 2; i++) {
      const [th, sh, ft] = legB[i], sw = legs[i].rotation.x, pt = -sw * 0.8, kn = Math.max(0, sw) * 1.1 + Math.max(0, -sw) * 0.25;
      setW(th, qx(pt * F), m); setW(sh, qx((pt - kn) * F), m); setW(ft, qx(0), m);
      const [up, fo] = armB[i], a = A[i], swing = -a.rotation.x, splay = Math.abs(a.rotation.z), sg = side[i === 0 ? "UpperarmL" : "UpperarmR"];
      const low = (1.3 - splay * 1.3) * sg, tw = cl(swing, -2.6, 3.0);
      setW(up, qx(tw * F).multiply(qz(low)), m); setW(fo, qx((tw + 0.3) * F).multiply(qz(low)), m);
    }
    // aim the weapon in body space (hand bones point different ways in every model)
    g.updateMatrixWorld(true); g.getWorldQuaternion(qG).invert(); wp.getWorldQuaternion(qW);
    const sw = -arm.rotation.x, tgt = qy(wrap.rotation.y).multiply(qy(-arm.rotation.z * 0.8)).multiply(qx(-(sw - 0.7)));
    hold.quaternion.copy(qW.premultiply(qG).invert()).multiply(tgt);
  };
  g.userData = { body, arm, arm2, legs, hold, head, tip: null, blade: null, glow: null, sync, real: true, scaleK: s };
  // weapon
  const addMat = (c, ei) => new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: ei, roughness: 0.4 });
  if (o.rifle) {
    const r = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.12, 0.9), new THREE.MeshStandardMaterial({ color: 0x2a2d38, metalness: 0.7, roughness: 0.4 })); r.position.set(0, 0, 0.3); hold.add(r);
    const tip = new THREE.Object3D(); tip.position.set(0, 0, 0.8); hold.add(tip); g.userData.tip = tip; const gl = sprite(0xff3a2a, 0.5, 0.0); tip.add(gl); g.userData.glow = gl;
  } else {
    const c = o.blade ?? 0x6fd0ff;
    const hilt = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.3, 6), new THREE.MeshStandardMaterial({ color: 0x2a2d38, metalness: 0.8 })); hilt.rotation.x = Math.PI / 2; hold.add(hilt);
    const blade = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1.25, 8), addMat(c, 3.5)); blade.rotation.x = Math.PI / 2; blade.position.set(0, 0, 0.78); hold.add(blade); g.userData.blade = blade;
    const gl = sprite(c, 1.8, 0.7); gl.position.set(0, 0, 0.8); hold.add(gl); g.userData.glow = gl; const tip = new THREE.Object3D(); tip.position.set(0, 0, 1.4); hold.add(tip); g.userData.tip = tip;
  }
  sync();
  return g;
}
