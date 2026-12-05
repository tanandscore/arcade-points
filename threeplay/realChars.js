"use client";
// Real 3D people and machines shared by the free 3D games (Skyguard, Spellwright, ...).
// People are sculpted models posed by Shadow of Valoria's skinning rig (valoria/engine/rigs.ts makeSculptHero); machines are plain models.
// realFigure() returns proxies (arms, legs, head) the game code poses; the real skeleton follows them every frame.
import { THREE } from "@/threeplay/core";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { humanAssets, makeSculptHero } from "@/valoria/engine/rigs";

// every person model the free games use: url, turn (radians, for models sculpted facing sideways), robed (long gowns: legs and arms not driven)
export const PEOPLE = {
  sg_hero: { url: "/skyguard/chars/guardian.glb" },
  sg_cult: { url: "/skyguard/chars/cultist.glb", turn: -Math.PI / 2 },
  sg_witch: { url: "/skyguard/chars/sorceress.glb", robed: true },
  sg_queen: { url: "/skyguard/chars/queen.glb", robed: true },
  sg_civ: { url: "/valoria/civ_traveller.glb" },
  sg_civ2: { url: "/valoria/civ_noble.glb" },
  v_doctor: { url: "/valoria/civ_doctor.glb", robed: true },
  v_duel: { url: "/valoria/civ_duelist.glb" },
  v_mald: { url: "/valoria/mald.glb" },
  v_hero: { url: "/valoria/hero.glb" },
};
// machines: url, size (longest side, metres), turn
export const MACHINES = {
  drone: { url: "/starbreak/ships/cb1.glb", size: 3.4, turn: -Math.PI / 2 },
  airship: { url: "/starbreak/ships/mothership.glb", size: 58, turn: Math.PI / 2 },
  car: { url: "/games/nightrun/cars/gt3r_lo.glb", size: 4.8, turn: 0, ground: true },
};
const machines = {}, loading = {};
let loader = null;
const L = () => loader || (loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder));
function bakeTurn(scene, t) {
  const m = new THREE.Matrix4().makeRotationY(t); scene.updateMatrixWorld(true);
  scene.traverse((n) => { if (n.isMesh) { n.geometry = n.geometry.clone(); n.geometry.applyMatrix4(new THREE.Matrix4().copy(n.matrixWorld)); n.geometry.applyMatrix4(m); } });
  scene.traverse((n) => { if (n !== scene) { n.position.set(0, 0, 0); n.quaternion.identity(); n.scale.set(1, 1, 1); } });
  scene.position.set(0, 0, 0); scene.quaternion.identity(); scene.scale.set(1, 1, 1); scene.updateMatrixWorld(true);
}
// load the listed people and machines (each file once per page). Resolves when all have loaded or failed.
export function loadReal(people = [], mach = []) {
  const jobs = [];
  for (const k of people) { const d = PEOPLE[k]; if (!d) continue; if (!loading[k]) loading[k] = new Promise((res) => L().load(d.url, (g) => { if (d.turn) bakeTurn(g.scene, d.turn); humanAssets[k] = g.scene; res(true); }, undefined, () => res(false))); jobs.push(loading[k]); }
  for (const k of mach) { const d = MACHINES[k]; if (!d) continue; const id = "m:" + k; if (!loading[id]) loading[id] = new Promise((res) => L().load(d.url, (g) => {
    const box = new THREE.Box3().setFromObject(g.scene), sz = box.getSize(new THREE.Vector3()), ctr = box.getCenter(new THREE.Vector3()), k2 = d.size / Math.max(sz.x, sz.y, sz.z);
    const holder = new THREE.Group(), inner = new THREE.Group(); inner.add(g.scene); g.scene.position.sub(ctr); inner.scale.setScalar(k2); inner.rotation.y = d.turn || 0; holder.add(inner);
    if (d.ground) inner.position.y = (sz.y * k2) / 2;
    holder.traverse((n) => { if (n.isMesh) n.castShadow = true; }); machines[k] = holder; res(true); }, undefined, () => res(false))); jobs.push(loading[id]); }
  return Promise.all(jobs);
}
export const machine = (k) => (machines[k] ? machines[k].clone(true) : null);
export const hasPerson = (k) => !!humanAssets[k];

// a real person, `height` metres tall, facing +Z. arms[0]/legs[0] are on -X (the figure's right); a negative rotation.x swings a limb forward.
export function realFigure(key, height, opt = {}) {
  if (!humanAssets[key]) return null;
  let fig = null; try { fig = makeSculptHero(height / 1.82, key, false); } catch (e) { fig = null; } if (!fig) return null;
  const robed = PEOPLE[key] && PEOPLE[key].robed && !opt.arms, robedLegs = PEOPLE[key] && PEOPLE[key].robed;
  const r = fig.userData.rig, g = new THREE.Group(), body = new THREE.Group(); g.add(body); body.add(fig);
  let sm = null; fig.traverse((n) => { if (!n.isSkinnedMesh) return; if (!sm) sm = n; const ge = n.geometry, uv = ge.attributes.uv; // some sculpts carry an AO map that wants a second UV set
    if (uv) { if (!ge.attributes.uv1) ge.setAttribute("uv1", uv); if (!ge.attributes.uv2) ge.setAttribute("uv2", uv); } else { const m = n.material; m.aoMap = null; m.lightMap = null; m.needsUpdate = true; } });
  const hooks = [], pre = []; if (sm) sm.onBeforeRender = () => { try { for (const h of pre) h(); r.sync(); for (const h of hooks) h(); } catch (e) {} }; // pose follows the proxies every frame
  // autoWalk: games that only slide a figure around get a walk cycle from how fast it actually moves
  if (opt.autoWalk && !robedLegs) { const last = new THREE.Vector3(), now = new THREE.Vector3(); let t0 = 0, ph = 0, init = false;
    pre.push(() => { const t = performance.now() / 1000, dt = Math.min(0.1, t - t0 || 0.016); t0 = t; g.getWorldPosition(now); if (!init) { last.copy(now); init = true; }
      const sp = Math.hypot(now.x - last.x, now.z - last.z) / dt; last.copy(now); ph += dt * Math.min(9, 2 + sp * 1.6); const a = Math.min(0.75, sp * 0.16) * Math.sin(ph);
      r.legR.rotation.x = a; r.legL.rotation.x = -a; }); }
  let hand = null; fig.traverse((n) => { if (n.isBone && n.name === "handR") hand = n; });
  const dummy = () => new THREE.Group();
  // something held in the right hand, kept pointing where the body faces whatever way the hand bone is turned
  const holdInHand = (obj) => { if (!hand) { body.add(obj); return; } const ws = new THREE.Vector3(); g.updateMatrixWorld(true); hand.getWorldScale(ws); const wrap = new THREE.Group(); wrap.scale.setScalar(1 / (ws.x || 1)); wrap.add(obj); hand.add(wrap);
    const qG = new THREE.Quaternion(), qH = new THREE.Quaternion(); hooks.push(() => { g.updateMatrixWorld(true); g.getWorldQuaternion(qG).invert(); hand.getWorldQuaternion(qH); wrap.quaternion.copy(qH.premultiply(qG).invert()); }); return wrap; };
  return { g, body, r, sm, hooks, pre, holdInHand, arms: robed ? [dummy(), dummy()] : [r.armR, r.armL], legs: robedLegs || opt.autoWalk ? [dummy(), dummy()] : [r.legR, r.legL], head: r.head, hand };
}
