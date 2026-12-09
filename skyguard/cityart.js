"use client";
// Skyguard's own buildings: "Low-poly City Buildings" by smooth998 (CC BY 4.0), public/skyguard/city/lowpolycity.glb.
// Each building in the pack is one mesh. They are stretched to fit the lots and drawn as instances (one draw call per kind).
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

export function makeCityPack(url, opt = {}) {
const SKY = { ready: false, parts: [] };
let loading = null;
function loadSkyBuildings() {
  if (loading) return loading;
  loading = new Promise((res) => {
    const to = setTimeout(() => res(false), 15000);
    new GLTFLoader().load(url, (gl) => {
      try {
        gl.scene.updateMatrixWorld(true);
        gl.scene.traverse((m) => {
          if (!m.isMesh) return;
          if (opt.keep && !opt.keep.test(m.name)) return; const g = m.geometry.clone(); g.applyMatrix4(m.matrixWorld); if (opt.norm) g.scale(opt.norm, opt.norm, opt.norm); g.computeBoundingBox(); const b = g.boundingBox, sz = b.getSize(new THREE.Vector3());
          if (!opt.keep && (sz.y < 0.3 || sz.y > 9 || Math.max(sz.x, sz.z) > 4 || sz.y < Math.max(sz.x, sz.z) * 0.9)) return; // keep real buildings, skip ground slabs and props
          g.translate(-(b.min.x + b.max.x) / 2, -b.min.y, -(b.min.z + b.max.z) / 2); g.computeBoundingBox();
          const mat = m.material.clone(); if (mat.map) { mat.emissiveMap = mat.map; mat.emissive = new THREE.Color(0xffffff); } mat.roughness = 0.75; mat.metalness = 0.05;
          SKY.parts.push({ g, mat, w: sz.x, d: sz.z, h: sz.y });
        });
        SKY.parts.sort((a, b) => a.h - b.h); SKY.ready = SKY.parts.length > 3;
      } catch { SKY.ready = false; }
      clearTimeout(to); res(SKY.ready);
    }, undefined, () => { clearTimeout(to); res(false); });
  });
  return loading;
}

// collects placements; finish() adds one InstancedMesh per kind of building
class SkyBuildings {
  constructor() { this.m = SKY.parts.map(() => []); this.v = 0; }
  // fit one building to a lot (w x d), wanted height h. Returns the size it really took.
  add(cx, cz, w, d, h, r, rot = 0) {
    const P = SKY.parts, want = h == null ? 40 : h;
    let best = 0, bs = 1e9; for (let t = 0; t < 4; t++) { const k = Math.floor(r() * P.length), s = Math.abs(Math.log((want / P[k].h) / 28)) + Math.abs(Math.log(P[k].w / P[k].d)) * 0.3; if (s < bs) { bs = s; best = k; } }
    const p = P[best], s = want / p.h, sx = Math.min(w / p.w, s * 1.7), sz = Math.min(d / p.d, s * 1.7);
    const mt = new THREE.Matrix4().compose(new THREE.Vector3(cx, 0, cz), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), rot + (r() < 0.5 ? 0 : Math.PI)), new THREE.Vector3(sx, s, sz));
    this.m[best].push(mt); this.v++; return { w: p.w * sx, d: p.d * sz, h: want };
  }
  finish(scene, night) {
    this.m.forEach((arr, i) => { if (!arr.length) return; const p = SKY.parts[i], im = new THREE.InstancedMesh(p.g, p.mat, arr.length); arr.forEach((mt, k) => im.setMatrixAt(k, mt)); p.mat.emissiveIntensity = night ? 0.5 : 0; im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false; scene.add(im); });
  }
}
return { SKY, loadSkyBuildings, SkyBuildings };
}

const DEFAULT = makeCityPack("/skyguard/city/lowpolycity.glb");
export const SKY = DEFAULT.SKY, loadSkyBuildings = DEFAULT.loadSkyBuildings, SkyBuildings = DEFAULT.SkyBuildings;
