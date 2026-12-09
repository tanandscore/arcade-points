// @ts-nocheck
// Valoria's own people: real animated character models driven by their own animation clips.
import * as THREE from "three";
import { clone as skClone } from "three/examples/jsm/utils/SkeletonUtils.js";
const procPose = (_r: any, _s: any, _d: number) => {};

const find = (root: any, re: RegExp) => { let b: any = null; root.traverse((o: any) => { if (!b && o.isBone && re.test(o.name)) b = o; }); return b; };

// cfg: height (metres), yawOff (model faces -Z => PI), measure (clip used to size it), clips {idle,walk,run,attack,stun,death}, still (freeze at this time, no clips)
export function makeActor(gl: any, cfg: any) {
  const root = new THREE.Group(), inner = new THREE.Group(); root.add(inner); const g = skClone(gl.scene); inner.add(g); inner.rotation.y = cfg.yawOff || 0;
  g.traverse((m: any) => { if (m.isMesh || m.isSkinnedMesh) { m.frustumCulled = false; m.castShadow = true; m.receiveShadow = true; if (cfg.tint) { m.material = m.material.clone(); m.material.color.multiply(new THREE.Color(cfg.tint)); } } });
  const mixer = new THREE.AnimationMixer(g); const clipOf = (n: string) => n && THREE.AnimationClip.findByName(gl.animations, n);
  const mc = clipOf(cfg.measure) || gl.animations[0]; if (mc) { const a = mixer.clipAction(mc); a.play(); a.time = cfg.still ?? 0; mixer.update(0); }
  g.updateMatrixWorld(true); const bx = new THREE.Box3().setFromObject(g, true), sz = bx.getSize(new THREE.Vector3()); const k = cfg.height / Math.max(sz.y, 1e-6);
  g.scale.setScalar(k); g.position.set(-(bx.min.x + bx.max.x) / 2 * k, -bx.min.y * k, -(bx.min.z + bx.max.z) / 2 * k);
  if (cfg.still !== undefined) { /* frozen pose: leave the mixer at that time */ } else mixer.stopAllAction();
  const act: any = { mixer, inner, cfg, cur: null, mode: "", t: 0, acts: {}, clipOf, deadT: 0 };
  act.hand = find(g, /(hand|wrist).*(r|right)$|(right|r[._-]).*hand|hand[._-]?r|r[._-]?hand|righthand/i) || find(g, /hand/i);
  const D = () => new THREE.Group(), stub = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial());
  root.userData.rig = { __actor: act, handR: act.hand, torso: stub, hips: D(), head: D(), armL: D(), armR: D(), legL: D(), legR: D(), cloak: D(), wp: D(), weapon: null, shield: null, root, k: { x: 0, a: 0 } }; root.userData.offhand = new THREE.Object3D();
  return root;
}
function play(a: any, name: string, o: any = {}) {
  const c = a.clipOf(name); if (!c) return false; const key = name + (o.once ? ":1" : ""); if (a.mode === key && !o.restart) { if (a.cur) a.cur.timeScale = o.speed || 1; return true; } const ac = a.acts[name] || (a.acts[name] = a.mixer.clipAction(c));
  ac.reset(); ac.enabled = true; ac.setLoop(o.once ? THREE.LoopOnce : THREE.LoopRepeat, Infinity); ac.clampWhenFinished = !!o.once; ac.paused = false; ac.timeScale = o.speed || 1; ac.setEffectiveWeight(1);
  if (a.cur && a.cur !== ac) { a.cur.crossFadeTo(ac, o.fade ?? 0.2, false); } ac.play(); a.cur = ac; a.mode = key; return true;
}
// same call as the old procedural pose(): rig is rig.userData.rig, st = {speed, atk, roll, dead, stun ...}
export function pose(rig: any, st: any, dt: number) {
  if (!rig.__actor) return procPose(rig, st, dt); const a = rig.__actor, C = a.cfg.clips || {}; if (a.cfg.still !== undefined) return;
  const sp = st.speed || 0; a.t += dt; const inn = a.inner;
  if (st.dead) { a.deadT += dt; if (!play(a, C.death, { once: true, fade: 0.1 })) inn.rotation.x = Math.max(-1.5, -a.deadT * 3); a.mixer.update(dt); return; } a.deadT = 0; if (!C.death || a.mode !== C.death + ":1") { inn.rotation.x = 0; }
  if (a.mode === (C.death || "") + ":1") a.mode = "";
  if (st.stun && C.stun) { play(a, C.stun, { once: true, fade: 0.05, speed: 1.5 }); a.mixer.update(dt); return; }
  if (st.atk !== undefined && st.atk >= 0 && C.attack) { // scrub the attack clip with the attack progress
    const c = a.clipOf(C.attack), ac = a.acts[C.attack] || (a.acts[C.attack] = a.mixer.clipAction(c)); if (a.mode !== "scrub") { a.mixer.stopAllAction(); ac.reset(); ac.play(); ac.paused = true; a.cur = ac; a.mode = "scrub"; } ac.time = Math.min(c.duration * 0.98, st.atk * c.duration); ac.setEffectiveWeight(1); a.mixer.update(0); return;
  }
  if (a.mode === "scrub") { a.mixer.stopAllAction(); a.mode = ""; a.cur = null; }
  const lean = st.atk !== undefined && st.atk >= 0 ? 0.35 : 0; inn.position.z = lean * 0.4; inn.rotation.x = st.roll ? (a.t * 14) % (Math.PI * 2) : lean * 0.5;
  const run = sp > 0.85 && C.run, walk = sp > 0.08;
  if (run) play(a, C.run, { speed: 0.8 + sp * 0.3 }); else if (walk && C.walk) play(a, C.walk, { speed: 0.6 + sp * 0.7 }); else if (C.idle) play(a, C.idle); else { play(a, C.walk, { speed: 0.001 }); }
  a.mixer.update(dt);
}
