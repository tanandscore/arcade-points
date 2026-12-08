// @ts-nocheck
// Ardenfall creatures: real animated models (a brown bear and a herd of elk) with clip crossfading.
import * as THREE from "three";
import { clone as skClone } from "three/examples/jsm/utils/SkeletonUtils.js";

export function creature(gl: any, height: number, measure: string) {
  const g = skClone(gl.scene); const w = new THREE.Group(); w.add(g);
  g.traverse((m: any) => { if (m.isMesh || m.isSkinnedMesh) { m.frustumCulled = false; m.castShadow = true; m.receiveShadow = true; } });
  const mixer = new THREE.AnimationMixer(g); const acts: any = {}; let cur: any = null;
  const clip = (n: string) => THREE.AnimationClip.findByName(gl.animations, n);
  const mc = clip(measure); if (mc) { const a = mixer.clipAction(mc); a.play(); mixer.update(0); }
  g.updateMatrixWorld(true); const bx = new THREE.Box3().setFromObject(g, true), sz = bx.getSize(new THREE.Vector3()); const k = height / Math.max(sz.y, 1e-6);
  g.scale.setScalar(k); g.position.set(-(bx.min.x + bx.max.x) / 2 * k, -bx.min.y * k, -(bx.min.z + bx.max.z) / 2 * k); mixer.stopAllAction();
  const play = (name: string, o: any = {}) => {
    const c = clip(name); if (!c) return null; const loop = o.loop !== false; const a = acts[name] || (acts[name] = mixer.clipAction(c));
    if (a === cur && !o.restart) return a;
    a.reset(); a.enabled = true; a.setLoop(loop ? THREE.LoopRepeat : THREE.LoopOnce, Infinity); a.clampWhenFinished = !loop; a.timeScale = o.speed || 1; a.setEffectiveWeight(1);
    if (cur && cur !== a) cur.crossFadeTo(a, o.fade ?? 0.2, false); a.play(); cur = a; return a;
  };
  return { root: w, mixer, play, size: sz.clone().multiplyScalar(k), dur: (n: string) => (clip(n) ? clip(n).duration : 1) };
}
