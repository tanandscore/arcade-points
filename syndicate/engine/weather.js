// Golden-hour sky, sun, fog, reflections and the weather: Clear, Overcast and Sun-shower (wet asphalt, rain, rear-tyre spray).
import * as THREE from "three";
import { clamp, lerp } from "./util";

const SKY_V = `varying vec3 vDir; void main(){ vDir = normalize(position); vec4 p = modelViewMatrix * vec4(position,1.0); gl_Position = projectionMatrix * p; gl_Position.z = gl_Position.w * 0.9999; }`;
const SKY_F = `varying vec3 vDir; uniform vec3 top, mid, hor, sunDir, sunCol; uniform float ov, t;
float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
float fbm(vec2 p){ float a=.5, s=0.; for(int i=0;i<4;i++){ s+=a*n(p); p*=2.03; a*=.5; } return s; }
void main(){
  vec3 d = normalize(vDir); float y = clamp(d.y, 0., 1.);
  vec3 c = mix(hor, mid, pow(y, .42)); c = mix(c, top, pow(y, 1.15));
  float sd = max(dot(d, sunDir), 0.);
  vec3 glow = sunCol * (pow(sd, 6.) * .5 + pow(sd, 40.) * .8 + pow(sd, 400.) * 3.0) * (1. - ov * .8);
  c += glow + sunCol * .12 * pow(1. - y, 4.) * (1. - ov);
  if (d.y > 0.0) { vec2 uv = d.xz / (d.y + .28) * .55 + vec2(t * .004, 0.); float cl = smoothstep(.42 - ov * .25, .78, fbm(uv * 1.7)); vec3 cc = mix(vec3(1.0,.72,.5), vec3(.55,.58,.64), ov) * (.55 + .5 * pow(sd, 3.)); cc = mix(cc, sunCol, pow(sd, 6.) * .5 * (1.-ov)); c = mix(c, cc * (.8 + y * .3), cl * (.55 + ov * .4) * smoothstep(0., .2, d.y)); }
  gl_FragColor = vec4(c, 1.);
}`;
export const WEATHERS = {
  clear:    { name: "Golden hour", top: "#3d6fa8", mid: "#c9a98a", hor: "#f3b377", sun: "#ffc27a", sunI: 3.4, hemiS: "#9bb4d6", hemiG: "#4a3f35", hemiI: 1.15, fog: "#e5b98c", fogD: 0.00024, ov: 0.08, wet: 0, rain: 0, exp: 1.0 },
  overcast: { name: "Overcast",    top: "#6d7782", mid: "#8e959c", hor: "#aeb2b4", sun: "#d6d6d0", sunI: 1.2, hemiS: "#aab4be", hemiG: "#454340", hemiI: 1.5, fog: "#a2a7aa", fogD: 0.00042, ov: 0.9, wet: 0.45, rain: 0, exp: 0.95 },
  shower:   { name: "Sun-shower",  top: "#48637f", mid: "#a1948a", hor: "#e1a46f", sun: "#ffbf7c", sunI: 2.5, hemiS: "#8ea4c0", hemiG: "#413a35", hemiI: 1.3, fog: "#c8a487", fogD: 0.00036, ov: 0.5, wet: 1, rain: 1, exp: 0.98 },
};

export class Weather {
  constructor(scene, renderer, mats, quality) {
    this.scene = scene; this.renderer = renderer; this.mats = mats; this.mode = "clear"; this.cur = { ...WEATHERS.clear }; this.t = 0; this.q = quality;
    this.sunDir = new THREE.Vector3(-0.62, 0.2, -0.76).normalize();
    this.skyMat = new THREE.ShaderMaterial({ vertexShader: SKY_V, fragmentShader: SKY_F, side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { top: { value: new THREE.Color() }, mid: { value: new THREE.Color() }, hor: { value: new THREE.Color() }, sunDir: { value: this.sunDir }, sunCol: { value: new THREE.Color() }, ov: { value: 0 }, t: { value: 0 } } });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(6000, 32, 16), this.skyMat); this.sky.frustumCulled = false; this.sky.renderOrder = -10; scene.add(this.sky);
    this.sun = new THREE.DirectionalLight(0xffc27a, 3.4); this.sun.position.copy(this.sunDir).multiplyScalar(500); scene.add(this.sun); scene.add(this.sun.target);
    this.hemi = new THREE.HemisphereLight(0x9bb4d6, 0x4a3f35, 1.15); scene.add(this.hemi);
    scene.fog = new THREE.FogExp2(0xe5b98c, 0.00024);
    this.pmrem = new THREE.PMREMGenerator(renderer); this.envT = 0; this.target = WEATHERS.clear; this.k = 1; this.from = { ...WEATHERS.clear };
    // rain: line segments that follow the camera
    const N = quality.rain || 500, pos = new Float32Array(N * 6); this.rainN = N; this.rainPos = pos; for (let i = 0; i < N; i++) { const x = (Math.random() - 0.5) * 60, y = Math.random() * 30, z = (Math.random() - 0.5) * 60; pos.set([x, y, z, x, y - 0.8, z], i * 6); }
    const rg = new THREE.BufferGeometry(); rg.setAttribute("position", new THREE.BufferAttribute(pos, 3)); this.rain = new THREE.LineSegments(rg, new THREE.LineBasicMaterial({ color: 0xbfd0e0, transparent: true, opacity: 0.35, depthWrite: false })); this.rain.frustumCulled = false; this.rain.visible = false; scene.add(this.rain);
    this.setMode("clear", true);
  }
  setMode(m, instant) { this.mode = m; this.from = { ...this.cur }; this.target = WEATHERS[m]; this.k = instant ? 1 : 0; if (instant) this.apply(1); }
  cycle() { const order = ["clear", "overcast", "shower"]; this.setMode(order[(order.indexOf(this.mode) + 1) % 3]); return this.mode; }
  apply(k) {
    const a = this.from, b = this.target, c = (x, y) => new THREE.Color(x).lerp(new THREE.Color(y), k);
    const u = this.skyMat.uniforms; u.top.value.copy(c(a.top, b.top)); u.mid.value.copy(c(a.mid, b.mid)); u.hor.value.copy(c(a.hor, b.hor)); u.sunCol.value.copy(c(a.sun, b.sun)); u.ov.value = lerp(a.ov, b.ov, k);
    this.sun.color.copy(u.sunCol.value); this.sun.intensity = lerp(a.sunI, b.sunI, k); this.hemi.color.copy(c(a.hemiS, b.hemiS)); this.hemi.groundColor.copy(c(a.hemiG, b.hemiG)); this.hemi.intensity = lerp(a.hemiI, b.hemiI, k);
    this.scene.fog.color.copy(c(a.fog, b.fog)); this.scene.fog.density = lerp(a.fogD, b.fogD, k); this.wet = lerp(a.wet, b.wet, k); this.rainK = lerp(a.rain, b.rain, k); this.exposure = lerp(a.exp, b.exp, k); this.cur = { ...b, wet: this.wet, rain: this.rainK, exp: this.exposure };
    for (const key in this.mats.roads) { const m = this.mats.roads[key]; m.roughness = lerp(0.92, 0.38, this.wet); m.envMapIntensity = lerp(0.25, 1.35, this.wet); m.color.setScalar(lerp(1, 0.72, this.wet)); }
    this.rain.visible = this.rainK > 0.05; this.rain.material.opacity = 0.38 * this.rainK; this.envT = 0; // rebuild reflections soon
  }
  buildEnv() { // reflection probe from the sky only (cheap, built once per weather change)
    const sc = new THREE.Scene(); const s = new THREE.Mesh(new THREE.SphereGeometry(100, 24, 12), this.skyMat); sc.add(s); const rt = this.pmrem.fromScene(sc, 0, 1, 500); if (this.scene.environment && this.scene.environment.dispose) this.scene.environment.dispose(); this.scene.environment = rt.texture; this.envBuilt = true;
  }
  update(dt, cam, speed = 0) {
    this.t += dt; this.skyMat.uniforms.t.value = this.t;
    if (this.k < 1) { this.k = Math.min(1, this.k + dt / 4); this.apply(this.k); }
    if (!this.envBuilt || (this.envT !== null && (this.envT += dt) > 0.4 && this.k >= 1)) { this.buildEnv(); this.envT = null; }
    this.sky.position.copy(cam.position); this.sun.position.copy(cam.position).addScaledVector(this.sunDir, 500); this.sun.target.position.copy(cam.position); this.sun.target.updateMatrixWorld();
    if (this.rain.visible) { const p = this.rainPos, n = this.rainN, cx = cam.position.x, cy = cam.position.y, cz = cam.position.z; for (let i = 0; i < n; i++) { const k = i * 6; p[k + 1] -= (24 + speed * 0.1) * dt; p[k + 4] = p[k + 1] - 0.9; if (p[k + 1] < cy - 6) { const x = cx + (Math.random() - 0.5) * 60, z = cz + (Math.random() - 0.5) * 60, y = cy + 10 + Math.random() * 14; p[k] = p[k + 3] = x; p[k + 2] = p[k + 5] = z; p[k + 1] = y; p[k + 4] = y - 0.9; } } this.rain.geometry.attributes.position.needsUpdate = true; }
  }
  sunScreen(cam) { const v = this.sunDir.clone().multiplyScalar(1000).add(cam.position).project(cam); const dot = new THREE.Vector3(); cam.getWorldDirection(dot); return { x: v.x, y: v.y, front: dot.dot(this.sunDir) > 0.05, strength: 1 - this.cur.ov }; }
}
