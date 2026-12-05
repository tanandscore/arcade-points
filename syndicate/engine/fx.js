// Post-processing (golden-hour bleach bypass, bloom, speed blur, vignette, Speedbreaker desaturation) and object-pooled particles.
import * as THREE from "three";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { ShaderPass } from "three/examples/jsm/postprocessing/ShaderPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { clamp, lerp } from "./util";
import { glowTexture, skidTexture } from "./textures";

const GradeShader = {
  uniforms: { tDiffuse: { value: null }, speed: { value: 0 }, nos: { value: 0 }, focus: { value: 0 }, vig: { value: 0.35 }, bleach: { value: 0.35 }, wet: { value: 0 }, flash: { value: 0 }, t: { value: 0 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float speed, nos, focus, vig, bleach, wet, flash, t; varying vec2 vUv;
  float luma(vec3 c){ return dot(c, vec3(.299,.587,.114)); }
  void main(){
    vec2 d = vUv - .5; float r = length(d); vec3 c;
    float blur = (speed * .018 + nos * .035) * smoothstep(.12, .7, r);
    if (blur > .0005) { c = vec3(0.); for (int i = 0; i < 6; i++) { float k = float(i) / 5.; c += texture2D(tDiffuse, .5 + d * (1. - blur * k * 2.2)).rgb; } c /= 6.; } else c = texture2D(tDiffuse, vUv).rgb;
    c = clamp(c, 0., 1.); float L = luma(c);
    // bleach bypass: overlay the grey image on the colour image (high contrast, desaturated)
    vec3 bp = vec3(L); vec3 lo = 2. * c * bp, hi = 1. - 2. * (1. - c) * (1. - bp); vec3 ov = mix(lo, hi, step(.5, L)); c = mix(c, ov, bleach);
    // golden split-tone: warm highlights, cool steel shadows
    c = mix(c, c * vec3(1.08, 1.0, .88) + vec3(.012, .006, 0.), smoothstep(.35, .9, L) * .6); c = mix(c, c * vec3(.9, .98, 1.1), (1. - smoothstep(.0, .35, L)) * .5);
    // Speedbreaker: desaturate, push contrast, cold tint
    float g = luma(c); c = mix(c, vec3(g) * vec3(.9, 1.0, 1.15), focus * .75); c = mix(c, (c - .5) * 1.2 + .5, focus * .5);
    c *= 1. - vig * smoothstep(.35, .95, r * (1. + speed * .25));
    c += flash * vec3(1., .5, .4) * smoothstep(.3, .9, r);
    gl_FragColor = vec4(max(c, 0.), 1.);
  }`,
};
export function makeComposer(renderer, scene, camera, q) {
  const size = renderer.getSize(new THREE.Vector2()), comp = new EffectComposer(renderer);
  comp.setPixelRatio(renderer.getPixelRatio()); comp.setSize(size.x, size.y);
  comp.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(Math.floor(size.x * 0.5), Math.floor(size.y * 0.5)), q.bloom ?? 0.32, 0.55, 0.88); comp.addPass(bloom);
  const grade = new ShaderPass(GradeShader); comp.addPass(grade); comp.addPass(new OutputPass());
  return { comp, bloom, grade, resize(w, h) { comp.setSize(w, h); bloom.resolution.set(Math.floor(w * 0.5), Math.floor(h * 0.5)); } };
}

export class Particles { // one pooled Points object per kind: smoke, sparks, spray, glass
  constructor(scene, cap = 700) {
    this.cap = cap; this.i = 0; this.p = new Float32Array(cap * 3); this.c = new Float32Array(cap * 3); this.s = new Float32Array(cap); this.life = new Float32Array(cap); this.vel = new Float32Array(cap * 3); this.max = new Float32Array(cap); this.grav = new Float32Array(cap); this.col0 = new Float32Array(cap * 3); this.size0 = new Float32Array(cap); this.grow = new Float32Array(cap);
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(this.p, 3)); g.setAttribute("color", new THREE.BufferAttribute(this.c, 3)); g.setAttribute("size", new THREE.BufferAttribute(this.s, 1));
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, vertexColors: true, uniforms: { map: { value: glowTexture(255, 255, 255) }, scale: { value: 600 } },
      vertexShader: `attribute float size; varying vec3 vC; varying float vA; uniform float scale; void main(){ vC = color; vec4 mv = modelViewMatrix * vec4(position,1.0); gl_PointSize = size * scale / max(1., -mv.z); gl_Position = projectionMatrix * mv; vA = step(.01, size); }`,
      fragmentShader: `uniform sampler2D map; varying vec3 vC; varying float vA; void main(){ vec4 t = texture2D(map, gl_PointCoord); gl_FragColor = vec4(vC, t.a * vA); }` });
    this.pts = new THREE.Points(g, m); this.pts.frustumCulled = false; scene.add(this.pts); this.geo = g; this.mat = m;
  }
  emit(x, y, z, vx, vy, vz, life, size, grow, r, g, b, grav = 0) { const k = this.i++ % this.cap, k3 = k * 3; this.p[k3] = x; this.p[k3 + 1] = y; this.p[k3 + 2] = z; this.vel[k3] = vx; this.vel[k3 + 1] = vy; this.vel[k3 + 2] = vz; this.life[k] = life; this.max[k] = life; this.size0[k] = size; this.grow[k] = grow; this.col0[k3] = r; this.col0[k3 + 1] = g; this.col0[k3 + 2] = b; this.grav[k] = grav; }
  smoke(x, y, z, vx, vz, amt = 1) { for (let n = 0; n < amt; n++) this.emit(x + (Math.random() - 0.5) * 0.5, y + 0.1, z + (Math.random() - 0.5) * 0.5, vx * 0.15 + (Math.random() - 0.5) * 1.2, 0.8 + Math.random(), vz * 0.15 + (Math.random() - 0.5) * 1.2, 1.1 + Math.random() * 0.8, 0.9, 2.6, 0.78, 0.78, 0.8, -0.5); }
  spray(x, y, z, vx, vz) { this.emit(x + (Math.random() - 0.5) * 0.4, y + 0.1, z + (Math.random() - 0.5) * 0.4, vx * 0.2 + (Math.random() - 0.5) * 1.5, 1.5 + Math.random() * 2, vz * 0.2 + (Math.random() - 0.5) * 1.5, 0.7, 0.55, 1.4, 0.8, 0.88, 0.95, 4); }
  sparks(x, y, z, vx, vz, n = 8) { for (let i = 0; i < n; i++) this.emit(x, y, z, vx * 0.3 + (Math.random() - 0.5) * 9, 1 + Math.random() * 5, vz * 0.3 + (Math.random() - 0.5) * 9, 0.35 + Math.random() * 0.35, 0.28, -0.1, 1, 0.78, 0.35, 14); }
  glass(x, y, z, vx, vz, n = 14) { for (let i = 0; i < n; i++) this.emit(x + (Math.random() - 0.5) * 1.2, y + Math.random() * 0.5, z + (Math.random() - 0.5) * 1.2, vx * 0.4 + (Math.random() - 0.5) * 7, 2 + Math.random() * 5, vz * 0.4 + (Math.random() - 0.5) * 7, 1 + Math.random() * 0.6, 0.22, 0, 0.75, 0.9, 1, 16); }
  flame(x, y, z, vx, vy, vz) { this.emit(x, y, z, vx, vy, vz, 0.28, 0.55, -0.5, 1, 0.55, 0.15, 0); }
  boom(x, y, z, n = 40) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, s = 4 + Math.random() * 14; this.emit(x, y + 1, z, Math.cos(a) * s, 2 + Math.random() * 10, Math.sin(a) * s, 0.8 + Math.random() * 1.2, 1.6, 4, i % 3 ? 0.35 : 1, i % 3 ? 0.35 : 0.6, i % 3 ? 0.35 : 0.2, 6); } }
  dust(x, y, z, n = 30, col = [0.7, 0.66, 0.6]) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, s = 2 + Math.random() * 8; this.emit(x + (Math.random() - 0.5) * 12, y + Math.random() * 6, z + (Math.random() - 0.5) * 12, Math.cos(a) * s * 0.4, 1 + Math.random() * 3, Math.sin(a) * s * 0.4, 2 + Math.random() * 2.5, 3, 5, col[0], col[1], col[2], -0.4); } }
  update(dt) {
    const n = this.cap, p = this.p, v = this.vel, l = this.life;
    for (let k = 0; k < n; k++) {
      if (l[k] <= 0) { this.s[k] = 0; continue; } l[k] -= dt; const k3 = k * 3, f = clamp(l[k] / this.max[k], 0, 1);
      v[k3 + 1] -= this.grav[k] * dt; p[k3] += v[k3] * dt; p[k3 + 1] += v[k3 + 1] * dt; p[k3 + 2] += v[k3 + 2] * dt;
      this.s[k] = Math.max(0, this.size0[k] + this.grow[k] * (1 - f)) * (f < 0.3 ? f / 0.3 : 1); const a = f;
      this.c[k3] = this.col0[k3] * (0.4 + 0.6 * a); this.c[k3 + 1] = this.col0[k3 + 1] * (0.4 + 0.6 * a); this.c[k3 + 2] = this.col0[k3 + 2] * (0.4 + 0.6 * a);
    }
    this.geo.attributes.position.needsUpdate = this.geo.attributes.color.needsUpdate = this.geo.attributes.size.needsUpdate = true;
  }
}

// tyre skid marks: a ring buffer of quads on the road
export class Skids {
  constructor(scene, cap = 900) { this.cap = cap; this.i = 0; const pos = new Float32Array(cap * 4 * 3), idx = []; for (let k = 0; k < cap; k++) idx.push(k * 4, k * 4 + 1, k * 4 + 2, k * 4, k * 4 + 2, k * 4 + 3); const uv = new Float32Array(cap * 8); for (let k = 0; k < cap; k++) uv.set([0, 0, 1, 0, 1, 1, 0, 1], k * 8);
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.BufferAttribute(uv, 2)); g.setIndex(idx); this.pos = pos; this.geo = g;
    this.mesh = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: skidTexture(), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6 })); this.mesh.frustumCulled = false; scene.add(this.mesh); this.last = new Map(); }
  add(key, x, y, z, fx, fz, w = 0.26) { const L = this.last.get(key); this.last.set(key, [x, y, z]); if (!L) return; const dx = x - L[0], dz = z - L[2], l = Math.hypot(dx, dz); if (l < 0.05 || l > 6) return; const nx = -dz / l * w, nz = dx / l * w, k = (this.i++ % this.cap) * 12; const p = this.pos; p.set([L[0] - nx, L[1] + 0.03, L[2] - nz, L[0] + nx, L[1] + 0.03, L[2] + nz, x + nx, y + 0.03, z + nz, x - nx, y + 0.03, z - nz], k); this.geo.attributes.position.needsUpdate = true; }
  break(key) { this.last.delete(key); }
}
