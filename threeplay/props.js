// Upgrade 164: real 3D props (crates, cargo containers) for the 3D free games. Loads small optimised copies from /props/*.glb once, then hands out clones.
// If a file fails to load the caller keeps its plain placeholder, so a game can never break because of art.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

const cache = {}; let loader = null;
function load(name) {
  if (cache[name]) return cache[name];
  loader = loader || new GLTFLoader();
  cache[name] = new Promise((res) => {
    loader.load(name.startsWith("/") ? name : `/props/${name}.glb`, (g) => {
      const root = g.scene; root.updateMatrixWorld(true);
      const box = new THREE.Box3().setFromObject(root), size = box.getSize(new THREE.Vector3()), c = box.getCenter(new THREE.Vector3());
      const holder = new THREE.Group(); root.position.set(-c.x, -box.min.y, -c.z); holder.add(root);
      holder.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; if (o.material) { o.material.envMapIntensity = 0.5; } } });
      res({ holder, size });
    }, undefined, () => res(null));
  });
  return cache[name];
}
// Puts the named prop into `group`, scaled so its longest side is `target` units, standing on the ground. `clear` (optional) removes the placeholder once the model is ready.
export function putProp(group, name, target, { rotY = 0, clear = null, y = 0 } = {}) {
  load(name).then((m) => {
    if (!m) return;
    const inst = m.holder.clone(true), k = target / Math.max(m.size.x, m.size.y, m.size.z, 1e-6);
    inst.scale.setScalar(k); inst.position.y = y; inst.rotation.y = rotY;
    if (clear) clear();
    group.add(inst);
  });
}

// ---- real maple forest (Upgrade 164) ----------------------------------------------------------------------------------------------------
// Four maple trees (sapling, small, medium, large; about 2,600 triangles each) drawn as instances, so a few hundred trees cost only a handful of draw calls.
// Returns a Group straight away; the trees appear in it once the files have loaded. If loading fails the group stays empty.
export function addMapleForest(hf, { files = null, count = 200, rMin = 150, rMax = 520, height = [9, 17], avoid = () => false, minY = 1.2, maxY = 62, points = null } = {}) {
  const group = new THREE.Group(), kinds = files ? files.map((_, i) => i) : ["sapling", "small", "medium", "large"];
  loader = loader || new GLTFLoader();
  Promise.all(kinds.map((k) => new Promise((res) => loader.load(files ? files[k] : `/props/maple_${k}_lod.glb`, (g) => res(g), undefined, () => res(null))))).then((gls) => {
    const parts = []; // one entry per mesh part per variant, with its geometry already placed upright and centred
    gls.forEach((g, v) => {
      if (!g) return; g.scene.updateMatrixWorld(true);
      const box = new THREE.Box3().setFromObject(g.scene), c = box.getCenter(new THREE.Vector3()), h = Math.max(1e-6, box.max.y - box.min.y);
      g.scene.traverse((o) => { if (!o.isMesh) return; const geo = o.geometry.clone(); geo.applyMatrix4(o.matrixWorld); geo.translate(-c.x, -box.min.y, -c.z); geo.scale(1 / h, 1 / h, 1 / h); parts.push({ v, geo, mat: o.material }); });
    });
    if (!parts.length) return;
    const per = Math.ceil(count / kinds.length) + 8, slots = kinds.map(() => []);
    let placed = 0;
    for (let i = 0; i < count * 8 && placed < count; i++) {
      let x, z; if (points) { const pt = points[placed % points.length]; x = pt[0]; z = pt[1]; } else { const a = Math.random() * Math.PI * 2, r = rMin + Math.random() * (rMax - rMin); x = Math.cos(a) * r; z = Math.sin(a) * r; } const y = hf(x, z);
      if (avoid(x, y, z) || y < minY || y > maxY) continue;
      const v = Math.floor(Math.random() * kinds.length); if (slots[v].length >= per) continue;
      slots[v].push({ x, y: y - 0.2, z, h: height[0] + Math.random() * (height[1] - height[0]), ry: Math.random() * 6.28 }); placed++;
    }
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), p = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
    for (const part of parts) {
      const list = slots[part.v]; if (!list.length) continue;
      const im = new THREE.InstancedMesh(part.geo, part.mat, list.length);
      list.forEach((t, i) => { q.setFromAxisAngle(up, t.ry); sc.setScalar(t.h); p.set(t.x, t.y, t.z); m4.compose(p, q, sc); im.setMatrixAt(i, m4); });
      im.instanceMatrix.needsUpdate = true; im.frustumCulled = false; im.castShadow = false; im.receiveShadow = false; group.add(im);
    }
  });
  return group;
}
