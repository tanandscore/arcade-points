// @ts-nocheck
// Mirewatch's own model helpers and gnarled swamp trees (kept separate from every other game).
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";

// some models point a texture at a second UV set that their mesh does not have; that breaks the shader, so such textures are moved to the first set
export function fixUV(root: any) {
  root.traverse((n: any) => { if (!n.isMesh && !n.isSkinnedMesh) return; const mats = Array.isArray(n.material) ? n.material : [n.material]; for (const m of mats) for (const k in m) { const t = m[k]; if (t && t.isTexture && t.channel > 0) { const a = t.channel === 1 ? "uv1" : "uv" + t.channel; if (!n.geometry.attributes[a]) { t.channel = 0; t.needsUpdate = true; m.needsUpdate = true; } } } });
}

export function loadGLB(url: string) { const l = new GLTFLoader(); l.setMeshoptDecoder(MeshoptDecoder as any); return new Promise<any>((res, rej) => l.load(url, (g: any) => { try { fixUV(g.scene); } catch {} res(g); }, undefined, rej)); }

// every mesh of a model, with its transform relative to the model root, scaled so the model is `height` tall
function parts(scene: any, height: number, widthCap = 0) {
  scene.updateMatrixWorld(true); const box = new THREE.Box3().setFromObject(scene), sz = box.getSize(new THREE.Vector3());
  let k = height / (sz.y || 1); if (widthCap) k = Math.min(k, widthCap / Math.max(sz.x, sz.z));
  const base = new THREE.Matrix4().makeScale(k, k, k).multiply(new THREE.Matrix4().makeTranslation(-(box.min.x + box.max.x) / 2, -box.min.y, -(box.min.z + box.max.z) / 2));
  const out: any[] = []; scene.traverse((n: any) => { if (n.isMesh) out.push({ geo: n.geometry, mat: n.material, m: base.clone().multiply(n.matrixWorld) }); });
  return { out, size: sz.clone().multiplyScalar(k) };
}
// place copies of a model with one InstancedMesh per sub-mesh (few draw calls for a whole forest)
export function scatter(group: any, scene: any, height: number, spots: any[], widthCap = 0) {
  const { out, size } = parts(scene, height, widthCap); const d = new THREE.Object3D();
  for (const p of out) {
    const im = new THREE.InstancedMesh(p.geo, p.mat, spots.length); im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false;
    spots.forEach((s, i) => { d.position.set(s.x, s.y, s.z); d.rotation.set(0, s.yaw || 0, 0); d.scale.setScalar(s.s || 1); d.updateMatrix(); im.setMatrixAt(i, d.matrix.clone().multiply(p.m)); });
    im.instanceMatrix.needsUpdate = true; group.add(im);
  }
  return size;
}
export function place(scene: any, height: number, x: number, y: number, z: number, yaw = 0, widthCap = 0) {
  const g = new THREE.Group(); const { out, size } = parts(scene, height, widthCap);
  for (const p of out) { const m = new THREE.Mesh(p.geo, p.mat); m.matrixAutoUpdate = false; m.matrix.copy(p.m); m.castShadow = m.receiveShadow = true; g.add(m); }
  g.position.set(x, y, z); g.rotation.y = yaw; return { g, size };
}

// one named piece of a model pack, with its position inside the pack baked in
export function sub(g: any, name: string) {
  g.scene.updateMatrixWorld(true); let n: any = null; g.scene.traverse((o: any) => { if (o.name === name && !n) n = o; }); const grp = new THREE.Group(); if (!n) return grp;
  const c = n.clone(); c.matrixAutoUpdate = false; c.matrix.copy(n.matrixWorld); grp.add(c); return grp;
}

export class Walls {
  boxes: any[] = []; add(x0: number, z0: number, x1: number, z1: number, tag = "") { const b = { x0, z0, x1, z1, tag, on: true }; this.boxes.push(b); return b; }
  push(x: number, z: number, r: number) {
    for (const b of this.boxes) {
      if (!b.on) continue; const cx = Math.max(b.x0, Math.min(x, b.x1)), cz = Math.max(b.z0, Math.min(z, b.z1)), dx = x - cx, dz = z - cz, d = Math.hypot(dx, dz);
      if (d < r) { if (d > 1e-5) { x = cx + (dx / d) * r; z = cz + (dz / d) * r; } else { const l = x - b.x0, rr = b.x1 - x, t = z - b.z0, bo = b.z1 - z, m = Math.min(l, rr, t, bo); if (m === l) x = b.x0 - r; else if (m === rr) x = b.x1 + r; else if (m === t) z = b.z0 - r; else z = b.z1 + r; } }
    }
    return [x, z];
  }
  blocked(x: number, z: number, r = 0.2) { for (const b of this.boxes) if (b.on && x > b.x0 - r && x < b.x1 + r && z > b.z0 - r && z < b.z1 + r) return true; return false; }
}

// gnarled, leafless fen trees: a crooked trunk with forked branches, one merged mesh per variant, wrapped in a real bark photo
function rng(seed: number) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
export function makeFenTree(seed: number, height = 9) {
  const r = rng(seed * 7919 + 13), geos: any[] = [];
  const limb = (base: THREE.Vector3, dir: THREE.Vector3, len: number, rad: number, depth: number) => {
    const segs = 3 + (depth === 0 ? 2 : 0); let p = base.clone(), d = dir.clone();
    for (let i = 0; i < segs; i++) {
      const l = len / segs, r0 = rad * (1 - i / segs * 0.55), r1 = rad * (1 - (i + 1) / segs * 0.55);
      d.add(new THREE.Vector3((r() - 0.5) * 0.5, (r() - 0.5) * 0.18, (r() - 0.5) * 0.5)).normalize();
      const g = new THREE.CylinderGeometry(Math.max(0.012, r1), r0, l, 6, 1, true); g.translate(0, l / 2, 0);
      const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d); g.applyQuaternion(q); g.translate(p.x, p.y, p.z);
      const uv = g.attributes.uv; for (let k = 0; k < uv.count; k++) uv.setXY(k, uv.getX(k) * 1.2, uv.getY(k) * Math.max(1, l * 1.4));
      geos.push(g); p = p.clone().add(d.clone().multiplyScalar(l));
      if (depth < 3 && i >= 1 && r() < 0.8) { const n = depth === 0 ? 2 : 1; for (let b = 0; b < n; b++) { const a = r() * 6.283, nd = d.clone().multiplyScalar(0.55).add(new THREE.Vector3(Math.cos(a), 0.25 + r() * 0.5, Math.sin(a))).normalize(); limb(p.clone(), nd, len * (0.5 + r() * 0.25), r1 * 0.72, depth + 1); } }
    }
    if (depth < 3 && r() < 0.7) { const a = r() * 6.283; limb(p.clone(), d.clone().add(new THREE.Vector3(Math.cos(a) * 0.8, 0.2, Math.sin(a) * 0.8)).normalize(), len * 0.55, rad * 0.4, depth + 1); }
  };
  limb(new THREE.Vector3(0, -0.2, 0), new THREE.Vector3((r() - 0.5) * 0.3, 1, (r() - 0.5) * 0.3).normalize(), height * 0.62, 0.42 + r() * 0.12, 0);
  // buttress roots
  for (let i = 0; i < 4; i++) { const a = i / 4 * 6.283 + r(); const g = new THREE.ConeGeometry(0.2, 1.0, 5, 1, true); g.translate(0, 0.5, 0); g.rotateZ(1.25); g.rotateY(a); g.translate(Math.cos(a) * 0.2, 0.15, -Math.sin(a) * 0.2); geos.push(g); }
  const geo = mergeGeometries(geos.map((g) => (g.index ? g.toNonIndexed() : g)), false); geo.computeVertexNormals(); return geo;
}
