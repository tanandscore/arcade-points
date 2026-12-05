"use client";
// Starbreak ship roster and real 3D ship art.
// Real models live in /public/starbreak/ships/*.glb. If a file is missing the game keeps its plain placeholder ship, so art can never break a level.
import { THREE } from "@/threeplay/core";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";

// The ships you can fly. Ember is free; the others are bought in the Hangar with Credits.
export const SHIPS = {
  ember: { id: "ember", name: "Ember", role: "All-rounder", cost: 0, art: "fleet", desc: "A patched-together fighter that does everything well. Balanced shields, hull and speed.", hull: 100, shield: 100, speed: 75, boost: 135, turn: 1, missiles: 6, cd: 0.11, dmg: 1 },
  lancer: { id: "lancer", name: "Lancer", role: "Interceptor", cost: 700, art: "lancer", desc: "Fast and nimble with quick-firing lasers, but thin armor. For pilots who never get hit.", hull: 75, shield: 80, speed: 88, boost: 165, turn: 1.3, missiles: 4, cd: 0.085, dmg: 0.9 },
  bulwark: { id: "bulwark", name: "Bulwark", role: "Heavy gunship", cost: 1100, art: "bulwark", desc: "Slow to turn but very tough, with heavy lasers and a big missile rack. Built to take a beating.", hull: 170, shield: 150, speed: 64, boost: 112, turn: 0.78, missiles: 9, cd: 0.14, dmg: 1.3 },
};
export const SHIP_ORDER = ["ember", "lancer", "bulwark"];

// model key -> file, how big the ship should be (longest side, in game units), and which way the model's nose points (radians turned around Y so it faces +Z).
export const ART = {
  fleet: { file: "ember", size: 9, rotY: 0 },
  lancer: { file: "lancer", size: 8.5, rotY: 0 },
  bulwark: { file: "bulwark", size: 11, rotY: 0 },
  raider: { file: "cb1", size: 8, rotY: -Math.PI / 2 },
  transport: { file: "cargo", size: 20, rotY: 0 },
  ark: { file: "ark", size: 60, rotY: Math.PI },
  cruiser: { file: "mothership", size: 300, rotY: 0 },
  dread: { file: "platypus", size: 520, rotY: 0 },
  relay: { file: "relay", size: 28, rotY: 0 },
};

let loader = null; const cache = {}, loaded = {}; let ready = null;
function loadOne(key) {
  if (cache[key]) return cache[key];
  const a = ART[key]; loader = loader || new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  cache[key] = new Promise((res) => {
    loader.load(`/starbreak/ships/${a.file}.glb`, (g) => {
      const root = g.scene; root.updateMatrixWorld(true);
      const box = new THREE.Box3().setFromObject(root), size = box.getSize(new THREE.Vector3()), c = box.getCenter(new THREE.Vector3());
      const k = a.size / Math.max(size.x, size.y, size.z, 1e-6), holder = new THREE.Group(), inner = new THREE.Group();
      root.position.set(-c.x, -c.y, -c.z); inner.add(root); inner.scale.setScalar(k); inner.rotation.y = a.rotY || 0; holder.add(inner);
      holder.traverse((o) => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = false; if (o.material) { o.material.envMapIntensity = 0.9; if (o.material.metalness !== undefined && o.material.metalness > 0.9) o.material.metalness = 0.85; } } });
      loaded[key] = true; res({ holder, k });
    }, undefined, () => res(null));
  });
  return cache[key];
}
// Load every ship model once (called while the loading screen shows). Never rejects.
export function loadShipArt(keys = Object.keys(ART)) { ready = ready || Promise.all(keys.map(loadOne)).then(() => true).catch(() => true); return ready; }
export const hasArt = (key) => !!loaded[key];
// Replace the plain placeholder in `group` with the real model when it is ready. `hide` lists child meshes to remove.
export function useArt(group, key, { clear = true } = {}) {
  loadOne(key).then((m) => {
    if (!m) return;
    if (clear) for (const ch of [...group.children]) { group.remove(ch); }
    const inst = m.holder.clone(true); group.add(inst); group.userData.art = true;
  });
}
