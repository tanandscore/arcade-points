"use client";
// Real 3D people and machines shared by the free 3D games (Skyguard, Spellwright, ...).
// People are sculpted models posed by Shadow of Valoria's skinning rig (valoria/engine/rigs.ts makeSculptHero); machines are plain models.
// realFigure() returns proxies (arms, legs, head) the game code poses; the real skeleton follows them every frame.
import { THREE } from "@/threeplay/core";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { humanAssets, makeSculptHero } from "@/valoria/engine/rigs";
import { clone as skClone } from "three/examples/jsm/utils/SkeletonUtils.js";

// every person model the free games use: url, turn (radians, for models sculpted facing sideways), robed (long gowns: legs and arms not driven)
// Entries with `clips` are animated models driven by their own animation clips (animFigure); each such model file belongs to ONE game only.
// yaw: radians to turn a model that does not face +Z. measure: clip used to size it.
export const PEOPLE = {
  sg_hero: { url: "/skyguard/chars/guardian.glb" },
  sg_cult: { url: "/skyguard/chars/cultist.glb", turn: -Math.PI / 2 },
  sg_witch: { url: "/skyguard/chars/sorceress.glb", robed: true },
  sg_queen: { url: "/skyguard/chars/queen.glb", robed: true },
  // Skyguard civilians
  sg_civ: { url: "/skyguard/chars/guardian.glb", tint: "#d8c9a0" },
  sg_civ2: { url: "/skyguard/chars/guardian.glb", tint: "#9db8c8" },
  // Cinderline
  ci_hero: { url: "/cinderline/chars/rogue.glb", clips: { idle: "Character_animated_warrior|Idle", walk: "Character_animated_warrior|Walk", run: "Character_animated_warrior|Run", attack: "Character_animated_warrior|Attack" } },
  ci_raider: { url: "/cinderline/chars/hazmat.glb", clips: { idle: "Zombie_Idle", walk: "Zombie_Walk_Root", run: "Zombie_Walk_Root", attack: "Zombie_Skill" } },
  ci_brute: { url: "/cinderline/chars/orc_brute.glb", clips: { idle: "ANM_IDLE", walk: "ANM_WALK", run: "ANM_RUN", attack: "ANM_ORC_LIGHT_ATTACK", death: "ANM_DEATH" } },
  ci_boss: { url: "/cinderline/chars/orc_warlord.glb", clips: { idle: "Armature|Orc_Ideal", walk: "Armature|Orc_Walk", run: "Armature|Orc_Run", attack: "Armature|Orc_Punch", death: "Armature|Orc_Death" } },
  // Spellwright
  sw_hero: { url: "/spellwright/chars/sorceress.glb", yaw: Math.PI, clips: { idle: "Armature|Idle", walk: "Armature|Run", run: "Armature|Run", attack: "Armature|Attack 1" } },
  sw_duel: { url: "/spellwright/chars/samurai.glb", clips: { idle: "5Idle", walk: "12Walking", run: "9Rurring", attack: "1Attack" } },
  sw_warlock: { url: "/spellwright/chars/samurai.glb", tint: "#8a5cc8", clips: { idle: "6Idle_sword", walk: "13Walking_Sword", run: "10Rurring_sword", attack: "2Combo_1" } },
  sw_imp: { url: "/spellwright/chars/decayed.glb", clips: { idle: "idle", walk: "walk", run: "run", attack: "attack" } },
  // Threefold
  tf_hero: { url: "/threefold/chars/astronaut.glb", clips: { idle: "idle", walk: "moon_walk", run: "moon_walk", attack: "wave" } },
  tf_witch: { url: "/threefold/chars/astronaut.glb", tint: "#d8a8f0", clips: { idle: "idle", walk: "moon_walk", run: "moon_walk", attack: "wave" } },
  tf_mald: { url: "/threefold/chars/astronaut.glb", tint: "#c87a6a", clips: { idle: "floating", walk: "moon_walk", run: "moon_walk", attack: "wave" } },
  tf_cult: { url: "/threefold/chars/astronaut.glb", tint: "#7aa0c8", clips: { idle: "idle", walk: "moon_walk", run: "moon_walk", attack: "wave" } },
  tf_duel: { url: "/threefold/chars/astronaut.glb", tint: "#e0c070", clips: { idle: "idle", walk: "moon_walk", run: "moon_walk", attack: "wave" } },
};
const gltfs = {};
// machines: url, size (longest side, metres), turn
export const MACHINES = {
  drone: { url: "/skyguard/machines/drone.glb", size: 3.4, turn: 0 },
  airship: { url: "/skyguard/machines/zeppelin.glb", size: 58, turn: 0 },
  car: { url: "/skyguard/machines/saba.glb", size: 4.8, turn: Math.PI / 2, ground: true },
  ci_car: { url: "/cinderline/machines/detomaso.glb", size: 4.7, turn: 0, ground: true },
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
  for (const k of people) { const d = PEOPLE[k]; if (!d) continue; if (!loading[k]) loading[k] = new Promise((res) => L().load(d.url, (g) => { if (d.clips) { gltfs[d.url] = gltfs[d.url] || g; gltfs[k] = gltfs[d.url]; res(true); return; } if (d.turn) bakeTurn(g.scene, d.turn); humanAssets[k] = g.scene; res(true); }, undefined, () => res(false))); jobs.push(loading[k]); }
  for (const k of mach) { const d = MACHINES[k]; if (!d) continue; const id = "m:" + k; if (!loading[id]) loading[id] = new Promise((res) => L().load(d.url, (g) => {
    const box = new THREE.Box3().setFromObject(g.scene), sz = box.getSize(new THREE.Vector3()), ctr = box.getCenter(new THREE.Vector3()), k2 = d.size / Math.max(sz.x, sz.y, sz.z);
    const holder = new THREE.Group(), inner = new THREE.Group(); inner.add(g.scene); g.scene.position.sub(ctr); inner.scale.setScalar(k2); inner.rotation.y = d.turn || 0; holder.add(inner);
    if (d.ground) inner.position.y = (sz.y * k2) / 2;
    holder.traverse((n) => { if (n.isMesh) n.castShadow = true; }); machines[k] = holder; res(true); }, undefined, () => res(false))); jobs.push(loading[id]); }
  return Promise.all(jobs);
}
export const machine = (k) => (machines[k] ? skClone(machines[k]) : null);
export const hasPerson = (k) => !!humanAssets[k] || !!gltfs[k];

// a real person, `height` metres tall, facing +Z. arms[0]/legs[0] are on -X (the figure's right); a negative rotation.x swings a limb forward.
export function realFigure(key, height, opt = {}) {
  if (PEOPLE[key] && PEOPLE[key].clips) return animFigure(key, height, opt);
  if (!humanAssets[key]) return null;
  let fig = null; try { fig = makeSculptHero(height / 1.82, key, false); } catch (e) { fig = null; } if (!fig) return null;
  const robed = PEOPLE[key] && PEOPLE[key].robed && !opt.arms, robedLegs = PEOPLE[key] && PEOPLE[key].robed;
  const r = fig.userData.rig, g = new THREE.Group(), body = new THREE.Group(); g.add(body); body.add(fig);
  let sm = null; fig.traverse((n) => { if (!n.isSkinnedMesh) return; if (!sm) sm = n; const ge = n.geometry, uv = ge.attributes.uv; // some sculpts carry an AO map that wants a second UV set
    if (uv) { if (!ge.attributes.uv1) ge.setAttribute("uv1", uv); if (!ge.attributes.uv2) ge.setAttribute("uv2", uv); } else { const m = n.material; m.aoMap = null; m.lightMap = null; m.needsUpdate = true; } });
  if (PEOPLE[key] && PEOPLE[key].tint) fig.traverse((n) => { if ((n.isMesh || n.isSkinnedMesh) && n.material && n.material.color) { n.material = n.material.clone(); n.material.color.multiply(new THREE.Color(PEOPLE[key].tint)); } });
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

// an animated person driven by its own clips. Same proxy API as realFigure; idle / walk / run follow how fast the figure really moves,
// and the attack clip plays while the game swings the arm proxies forward (arms[i].rotation.x below -0.8).
function animFigure(key, height, opt = {}) {
  const d = PEOPLE[key], gl = gltfs[key]; if (!gl) return null; const C = d.clips;
  const g = new THREE.Group(), body = new THREE.Group(), inner = new THREE.Group(); g.add(body); body.add(inner); inner.rotation.y = d.yaw || 0;
  const m = skClone(gl.scene); inner.add(m); const tint = opt.tint || d.tint;
  let sm = null; m.traverse((n) => { if (!n.isMesh && !n.isSkinnedMesh) return; if (n.isSkinnedMesh && !sm) sm = n; n.frustumCulled = false; n.castShadow = true; n.receiveShadow = true;
    if (tint) { n.material = n.material.clone(); n.material.color.multiply(new THREE.Color(tint)); } });
  { m.updateMatrixWorld(true); const hide = []; m.traverse((n) => { if (!n.isMesh || n.isSkinnedMesh) return; const b = new THREE.Box3().setFromObject(n), z = b.getSize(new THREE.Vector3()); if (z.y < 0.06 * Math.max(z.x, z.z) && Math.max(z.x, z.z) > 0.5) hide.push(n); }); hide.forEach((n) => { n.visible = false; }); } // baked ground slabs
  const mixer = new THREE.AnimationMixer(m), clipOf = (n) => n && THREE.AnimationClip.findByName(gl.animations, n);
  const mc = clipOf(C.idle) || gl.animations[0]; if (mc) { mixer.clipAction(mc).play(); mixer.update(0); }
  m.updateMatrixWorld(true); const bx = new THREE.Box3().setFromObject(m, true), sz = bx.getSize(new THREE.Vector3()), k = height / Math.max(sz.y, 1e-6);
  m.scale.setScalar(k); m.position.set(-(bx.min.x + bx.max.x) / 2 * k, -bx.min.y * k, -(bx.min.z + bx.max.z) / 2 * k); mixer.stopAllAction();
  let hand = null; m.traverse((n) => { if (!hand && n.isBone && /(hand|wrist).*(r|right)$|(right|r[._-]).*hand|hand[._-]?r|r[._-]?hand|righthand/i.test(n.name)) hand = n; });
  const dummy = () => new THREE.Group(), arms = [dummy(), dummy()], legs = [dummy(), dummy()], head = dummy(), acts = {};
  let cur = null, mode = "", t0 = 0; const last = new THREE.Vector3(), now = new THREE.Vector3(); let init = false, sp = 0;
  const play = (name, speed = 1) => { const c = clipOf(name); if (!c) return false; if (mode === name) { cur.timeScale = speed; return true; } const a = acts[name] || (acts[name] = mixer.clipAction(c));
    a.reset(); a.enabled = true; a.setLoop(THREE.LoopRepeat, Infinity); a.timeScale = speed; a.setEffectiveWeight(1); if (cur && cur !== a) cur.crossFadeTo(a, 0.2, false); a.play(); cur = a; mode = name; return true; };
  const pre = [() => { const t = performance.now() / 1000, dt = Math.min(0.1, t - t0 || 0.016); t0 = t; if (dt < 0.002) return; g.getWorldPosition(now); if (!init) { last.copy(now); init = true; }
    const v = Math.hypot(now.x - last.x, now.z - last.z) / dt; last.copy(now); sp += (Math.min(v, 14) - sp) * Math.min(1, dt * 8);
    const swing = !opt.noSwing && (arms[0].rotation.x < -0.8 || arms[1].rotation.x < -0.8);
    if (swing && C.attack && clipOf(C.attack)) play(C.attack, 1.2); else if (sp > 4.5 && C.run && clipOf(C.run)) play(C.run, 0.7 + sp * 0.06); else if (sp > 0.35 && C.walk && clipOf(C.walk)) play(C.walk, 0.6 + sp * 0.25); else play(C.idle || C.walk);
    mixer.update(dt); }];
  const hooks = [], r = { armR: arms[0], armL: arms[1], legR: legs[0], legL: legs[1], head, sync() {} };
  if (sm) sm.onBeforeRender = () => { try { for (const h of pre) h(); for (const h of hooks) h(); } catch (e) {} };
  const holdInHand = (obj) => { if (!hand) { body.add(obj); return; } const ws = new THREE.Vector3(); g.updateMatrixWorld(true); hand.getWorldScale(ws); const wrap = new THREE.Group(); wrap.scale.setScalar(1 / (ws.x || 1)); wrap.add(obj); hand.add(wrap); return wrap; };
  return { g, body, r, sm, hooks, pre, holdInHand, arms, legs, head, hand };
}
