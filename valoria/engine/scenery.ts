// Valoria scenery: real art placed around the night city: a dead-leaf forest ring, plaza-edge trees, outskirts tavern houses, forest-floor ground.
// Models come from the project owner's art packs (trees_set_a, house with timber frame), shrunk to run in a browser.
import * as THREE from "three";
import { fixLoader } from "./fixuv";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { rng } from "./util";
import { STREETS } from "./world";

export const load = (gl: any, url: string) => new Promise<any>((res, rej) => gl.load(url, res, undefined, rej));

// instance every mesh of a loaded model at the given placements ([x, z, scale, rotY])
export function instance(scene: THREE.Scene, root: any, spots: number[][], tint: THREE.Color, opts: { shadow?: boolean } = {}) {
  root.updateMatrixWorld(true); const out: any[] = [];
  root.traverse((o: any) => {
    if (!o.isMesh) return; const geo = o.geometry; if (!geo.attributes.normal) geo.computeVertexNormals();
    const mat = o.material.clone(); const nm = (o.material.name || "").toLowerCase(); const leafy = /leaf|leaves|llp|twig|billboard|ivy/.test(nm); mat.color = (mat.color || new THREE.Color(1, 1, 1)).clone().multiply(leafy ? new THREE.Color(0.11, 0.095, 0.085) : tint); if (leafy && mat.map) mat.map.colorSpace = THREE.SRGBColorSpace;
    if (/leaf|leaves|llp|twig|billboard|ivy/.test(nm) || (mat.map && mat.map.format === THREE.RGBAFormat && /leaf|llp|twig/.test(nm))) { mat.alphaTest = 0.45; mat.side = THREE.DoubleSide; mat.transparent = false; }
    mat.roughness = 1; mat.metalness = 0;
    // one InstancedMesh per 64 m cell so the camera can skip whole patches of forest
    const cells = new Map<string, number[][]>(); for (const sp of spots) { const k = Math.floor(sp[0] / 64) + "," + Math.floor(sp[1] / 64); let a = cells.get(k); if (!a) cells.set(k, (a = [])); a.push(sp); }
    for (const arr of cells.values()) {
      const im = new THREE.InstancedMesh(geo, mat, arr.length); im.castShadow = !!opts.shadow; im.receiveShadow = false;
      const m = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), sc2 = new THREE.Vector3(), e = new THREE.Euler();
      arr.forEach(([x, z, sc3, ry], i) => { e.set(0, ry, 0); q.setFromEuler(e); p.set(x, 0, z); sc2.setScalar(sc3); m.compose(p, q, sc2); m.multiply(o.matrixWorld); im.setMatrixAt(i, m); });
      im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); im.frustumCulled = true; scene.add(im); out.push(im);
    }
  });
  return out;
}

export async function loadScenery(game: any, base: string) {
  const gl = fixLoader(new GLTFLoader()); gl.setMeshoptDecoder(MeshoptDecoder as any); const sc: THREE.Scene = game.scene, R = rng(41), W = game.W;
  const dark = new THREE.Color(0.24, 0.25, 0.3), f = game.q.pr <= 1 ? 0.5 : 1;
  // ---- forest floor: dark leaf litter and moss outside the streets
  const c = document.createElement("canvas"); c.width = c.height = 256; const g = c.getContext("2d")!; g.fillStyle = "#1c1a14"; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 2600; i++) { const v = 34 + Math.random() * 44; g.fillStyle = Math.random() < 0.18 ? `rgb(${v * 0.6},${v * 0.9},${v * 0.5})` : `rgb(${v * 1.3},${v},${v * 0.6})`; g.beginPath(); g.ellipse(Math.random() * 256, Math.random() * 256, 2 + Math.random() * 5, 1 + Math.random() * 3, Math.random() * 3, 0, 7); g.fill(); }
  const ft = new THREE.CanvasTexture(c); ft.wrapS = ft.wrapT = THREE.RepeatWrapping; ft.colorSpace = THREE.SRGBColorSpace; ft.repeat.set(60, 60);
  const fm = new THREE.MeshStandardMaterial({ map: ft, roughness: 1, color: new THREE.Color(0.7, 0.75, 0.85) }); fm.polygonOffset = true; fm.polygonOffsetFactor = -2;
  const strips: [number, number, number, number][] = [[-165, -400, -100, 400], [100, -400, 165, 400], [-165, -400, 165, -100]];
  for (const [x0, z0, x1, z1] of strips) { const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), fm); m.rotation.x = -Math.PI / 2; m.position.set((x0 + x1) / 2, 0.02, (z0 + z1) / 2); m.receiveShadow = true; sc.add(m); }
  const outer = new THREE.Mesh(new THREE.PlaneGeometry(2400, 2400), new THREE.MeshStandardMaterial({ map: ft, roughness: 1, color: new THREE.Color(0.5, 0.55, 0.65) })); outer.rotation.x = -Math.PI / 2; outer.position.set(0, -0.05, -300); sc.add(outer);


  // ---- street lanterns: iron posts at crossings and along the quay. The nearest few also cast a flickering light (game.updateLamps).
  const posts: number[][] = [];
  for (const sx of STREETS) for (const sz of STREETS) if (Math.abs(sx) <= 72 && Math.abs(sz) <= 108) posts.push([sx + 3.6, 1.9, sz + 3.6]);
  for (let x = -72; x <= 72; x += 18) posts.push([x, 1.9, 112.5]);
  const postM = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.07, 0.1, 3.2, 6).translate(0, 1.6, 0), new THREE.MeshStandardMaterial({ color: "#15161a", roughness: 0.6, metalness: 0.6 }), posts.length);
  const bulbM = new THREE.InstancedMesh(new THREE.SphereGeometry(0.2, 8, 6), new THREE.MeshBasicMaterial({ color: "#ffb15e" }), posts.length);
  const capM = new THREE.InstancedMesh(new THREE.ConeGeometry(0.3, 0.25, 6), new THREE.MeshStandardMaterial({ color: "#15161a", roughness: 0.6, metalness: 0.6 }), posts.length);
  const mm = new THREE.Matrix4(); posts.forEach(([x, , z], i) => { mm.setPosition(x, 0, z); postM.setMatrixAt(i, mm); mm.setPosition(x, 3.3, z); bulbM.setMatrixAt(i, mm); mm.setPosition(x, 3.68, z); capM.setMatrixAt(i, mm); game.lampPos.push([x, 2.0, z]); });
  postM.frustumCulled = bulbM.frustumCulled = capM.frustumCulled = false; sc.add(postM, bulbM, capM);

  // ---- trees: tall autumn trees near the city, broad canopies deeper in
  const tall = ["T5_md", "T9_md", "T13_md"], broad = ["T1_md", "T3_md"];
  const place = (n: number, xr: [number, number], zr: [number, number], sMin: number, sMax: number) => { const a: number[][] = []; for (let i = 0; i < n; i++) { let x = R.range(xr[0], xr[1]), z = R.range(zr[0], zr[1]); if (R.range(0, 1) < 0.5) x = -x; a.push([x, z, R.range(sMin, sMax), R.range(0, 6.28)]); } return a; };
  const jobs: Promise<any>[] = [];
  const per = tall.map(() => [] as number[][]);
  place(Math.round(10 * f), [102, 150], [-150, 98], 0.9, 1.5).forEach((s, i) => per[i % 3].push(s));
  place(Math.round(4 * f), [0, 150], [-160, -104], 0.9, 1.4).forEach((s, i) => { s[0] = R.range(-150, 150); per[i % 3].push(s); });
  const plazaTrees: number[][] = [[-30, -29, 1.0, 1], [30, -30, 1.1, 2], [-31, 30, 1.0, 3], [31, 29, 1.05, 4], [-30, 0.5, 0.95, 5], [30, 1, 1.0, 6]];
  plazaTrees.forEach((s, i) => per[i % 3].push(s));
  tall.forEach((n, i) => jobs.push(load(gl, base + n + ".glb").then((m) => instance(sc, m.scene, per[i], dark, { shadow: false })).catch((e) => console.warn("tree", n, e))));
  const bsp = place(Math.round(44 * f), [104, 160], [-160, 100], 0.9, 1.7); bsp.push(...place(Math.round(12 * f), [0, 150], [-160, -106], 0.9, 1.6).map((s) => { s[0] = R.range(-150, 150); return s; }));
  broad.forEach((n, i) => jobs.push(load(gl, base + n + ".glb").then((m) => instance(sc, m.scene, bsp.filter((_, k) => k % 2 === i), dark)).catch((e) => console.warn("tree", n, e))));
  // trunks you can bump into (and climb) for the plaza trees
  for (const [x, z] of plazaTrees) { const s = { x0: x - 0.45, x1: x + 0.45, z0: z - 0.45, z1: z + 0.45, y0: 0, y1: 5, tag: "tree" }; W.solids.push(s); game.col.add(s); }

  // ---- outskirts tavern houses (timber frame). The model's origin sits on its yard slab; footprint ~24 x 25.
  const hs: number[][] = [[-128, -40, 1, 0.5], [-130, 30, 1, 0.2], [128, -60, 1, 3.4], [126, 20, 1, 2.9]];
  jobs.push(load(gl, base + "house.glb").then((m) => {
    instance(sc, m.scene, hs, new THREE.Color(0.7, 0.72, 0.82), { shadow: true });
    for (const [x, z, , ry] of hs) { // one climbable block per house body so parkour works
      const hw = 9, c = Math.cos(ry), s = Math.sin(ry); const half = Math.abs(c) * hw + Math.abs(s) * hw; const so = { x0: x - half, x1: x + half, z0: z - half, z1: z + half, y0: 0, y1: 8.5, tag: "house" }; W.solids.push(so); game.col.add(so);
    }
    // a warm window glow beside every house
    for (const [x, z] of hs) { const L = new THREE.PointLight("#ff9a55", 3, 16, 1.7); L.position.set(x + 2, 3, z + 10); sc.add(L); }
  }).catch((e) => console.warn("house", e)));
  await Promise.all(jobs);
}

// ---- atmosphere: drifting ground mist and ravens circling over the plaza -------------------------------------------------------
export function addAtmosphere(game: any) {
  const sc: THREE.Scene = game.scene;
  const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d")!; const gr = g.createRadialGradient(64, 64, 4, 64, 64, 62);
  gr.addColorStop(0, "rgba(150,165,195,0.55)"); gr.addColorStop(0.5, "rgba(120,135,165,0.22)"); gr.addColorStop(1, "rgba(100,115,145,0)"); g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const mats = [0, 1, 2].map(() => new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, opacity: 0.12, fog: false }));
  const mist: any[] = [];
  for (let i = 0; i < 26; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), mats[i % 3]); m.rotation.x = -Math.PI / 2; m.renderOrder = 5; sc.add(m); mist.push({ m, x: 0, z: 0, s: 14 + Math.random() * 16, h: 0.35 + Math.random() * 1.1, sp: 0.15 + Math.random() * 0.35, a: Math.random() * 6.28, ph: Math.random() * 9 }); }
  const reset = (o: any, P: any, first = false) => { const r = first ? Math.random() * 38 : 34 + Math.random() * 6, a = Math.random() * 6.28; o.x = P.x + Math.cos(a) * r; o.z = P.z + Math.sin(a) * r; };
  let init = false;
  // ravens: dark body + two wing triangles that flap
  const bodyG = new THREE.ConeGeometry(0.09, 0.5, 5).rotateX(Math.PI / 2), wingG = new THREE.BufferGeometry();
  wingG.setAttribute("position", new THREE.Float32BufferAttribute([0, 0, 0.12, 0.7, 0, -0.05, 0, 0, -0.2], 3)); wingG.computeVertexNormals();
  const bm = new THREE.MeshBasicMaterial({ color: "#0a0a0d", side: THREE.DoubleSide }); const ravens: any[] = [];
  for (let i = 0; i < 7; i++) {
    const grp = new THREE.Group(), body = new THREE.Mesh(bodyG, bm), wl = new THREE.Mesh(wingG, bm), wr = new THREE.Mesh(wingG, bm); wr.scale.x = -1; grp.add(body, wl, wr); grp.scale.setScalar(1.5); sc.add(grp);
    ravens.push({ grp, wl, wr, r: 14 + Math.random() * 20, h: 22 + Math.random() * 16, sp: (0.25 + Math.random() * 0.2) * (i % 2 ? 1 : -1), a: Math.random() * 6.28, ph: Math.random() * 6, cx: -12 + Math.random() * 24, cz: -12 + Math.random() * 24 });
  }
  let caw = 6;
  game.atmo = {
    update(dt: number, t: number) {
      const P = game.P;
      for (const o of mist) {
        if (!init) reset(o, P, true);
        o.x += Math.cos(o.a) * o.sp * dt; o.z += Math.sin(o.a) * o.sp * dt; if (Math.hypot(o.x - P.x, o.z - P.z) > 42) reset(o, P);
        o.m.position.set(o.x, o.h + Math.sin(t * 0.3 + o.ph) * 0.15, o.z); o.m.scale.set(o.s, o.s, 1);
      }
      init = true;
      for (const r of ravens) {
        r.a += r.sp * dt; const x = r.cx + Math.cos(r.a) * r.r, z = r.cz + Math.sin(r.a) * r.r, y = r.h + Math.sin(t * 0.7 + r.ph) * 1.5;
        r.grp.position.set(x, y, z); r.grp.rotation.y = -r.a + (r.sp > 0 ? 0 : Math.PI) + (r.sp > 0 ? 0 : 0);
        const f = Math.sin(t * 7 + r.ph) * 0.6; r.wl.rotation.z = f; r.wr.rotation.z = -f;
      }
      caw -= dt; if (caw < 0) { caw = 7 + Math.random() * 12; if (game.sound && game.sound._ambEvent && game.sound.ctx && Math.hypot(game.P.x, game.P.z) < 70) { const s = game.sound, c0 = s.ctx.currentTime; const f = 560 + Math.random() * 100; for (let i = 0; i < 2 + ((Math.random() * 2) | 0); i++) s._tone(f, c0 + 0.05 + i * 0.3, 0.2, "sawtooth", 0.035, s.amb, 0.01, f * 0.7); } }
    },
  };
}
