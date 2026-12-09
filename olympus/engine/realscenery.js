// Real trees for Wrath of Olympus. Loads its own cypress model from public/olympus/trees/.
// If anything fails the game falls back to the old simple trees.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";

export const REAL = { ready: false, failed: false, items: [], atlas: null, promise: null };
// target height (in tiles) for each library tree; the game map is 1 tile = 1 unit and a villager is about 0.8 tall
const GREEK = { tree_realistic: 2.7, tree_gn: 2.5, tree_mango: 2.2, tree_tree2: 2.5, tree_seta_T1: 2.7, tree_seta_T2: 2.7, tree_seta_T10: 3.1, tree_seta_T14: 3.1 };

export function preloadRealScenery() {
  if (REAL.promise) return REAL.promise;
  const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
  const one = (url) => new Promise((res) => loader.load(url, res, undefined, () => res(null)));
  REAL.promise = Promise.all([one("/olympus/trees/cypress.glb")]).then((gs) => {
    const items = [];
    gs.forEach((g, gi) => {
      if (!g) return; g.scene.updateMatrixWorld(true);
      g.scene.traverse((o) => {
        if (!o.isMesh) return;
        const geom = o.geometry.clone(); geom.applyMatrix4(o.matrixWorld); geom.computeBoundingBox(); const bb = geom.boundingBox;
        geom.translate(-(bb.min.x + bb.max.x) / 2, -bb.min.y, -(bb.min.z + bb.max.z) / 2); // stand on the ground, centred
        const h = Math.max(0.0001, bb.max.y - bb.min.y); geom.deleteAttribute("color");
        const src = [].concat(o.material)[0]; const mat = new THREE.MeshStandardMaterial({ map: src.map || null, color: 0xffffff, roughness: 0.9, metalness: 0, side: THREE.DoubleSide, alphaTest: 0.5, emissive: 0xffffff, emissiveMap: src.map || null, emissiveIntensity: 0.32 });
        if (mat.map) mat.map.anisotropy = 4;
        const target = 3.0;
        items.push({ name: o.name, geom, mat, k: target / h, wide: (bb.max.x - bb.min.x) / h });
      });
    });
    REAL.items = items; REAL.ready = items.length > 0; return REAL;
  }).catch((e) => { console.warn("olympus trees failed to load", e); REAL.failed = true; return REAL; });
  return REAL.promise;
}

export function realTreeMaterial() {
  // the atlas is dark and flat under the game light, so lift it with a gentle glow of its own colours and a warmer tint
  const m = new THREE.MeshStandardMaterial({ map: REAL.atlas, color: 0xfff3dc, roughness: 0.9, metalness: 0, side: THREE.DoubleSide, alphaTest: 0.5, emissive: 0xffffff, emissiveMap: REAL.atlas, emissiveIntensity: 0.22 });
  return m;
}
