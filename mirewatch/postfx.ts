// @ts-nocheck
// Shared screen effects for the big 3D adventures: glow (bloom), a gentle colour grade, vignette and film grain.
import * as THREE from "three";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { ShaderPass } from "three/examples/jsm/postprocessing/ShaderPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
const GRADE = {
  uniforms: { tDiffuse: { value: null }, time: { value: 0 }, vig: { value: 0.55 }, grain: { value: 0.035 }, tint: { value: new THREE.Vector3(1, 1, 1) }, sat: { value: 1.05 }, contrast: { value: 1.08 }, hurt: { value: 0 } },
  vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }",
  fragmentShader: `uniform sampler2D tDiffuse; uniform float time, vig, grain, sat, contrast, hurt; uniform vec3 tint; varying vec2 vUv;
  float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233))) * 43758.5453); }
  void main(){ vec3 c = texture2D(tDiffuse, vUv).rgb * tint; float l = dot(c, vec3(0.2126,0.7152,0.0722)); c = mix(vec3(l), c, sat); c = (c - 0.5) * contrast + 0.5; c = max(c, 0.0);
    vec2 d = vUv - 0.5; float v = smoothstep(0.85, 0.2, length(d) * (0.9 + vig * 0.5)); c *= mix(1.0 - vig, 1.0, v);
    c += (h(vUv * 900.0 + time) - 0.5) * grain * (0.4 + c); c = mix(c, c * vec3(1.4, 0.35, 0.3), hurt * smoothstep(0.2, 0.9, length(d) * 1.6)); gl_FragColor = vec4(max(c, 0.0), 1.0); }`,
};
export function makePost(renderer, scene, camera, o = {}) {
  const size = renderer.getSize(new THREE.Vector2()); const rt = new THREE.WebGLRenderTarget(size.x, size.y, { type: THREE.HalfFloatType, samples: 4 });
  const comp = new EffectComposer(renderer, rt); comp.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(size.x, size.y), o.bloom ?? 0.5, 0.65, o.threshold ?? 0.85); comp.addPass(bloom);
  const grade = new ShaderPass(GRADE); grade.uniforms.vig.value = o.vig ?? 0.55; grade.uniforms.grain.value = o.grain ?? 0.03; if (o.tint) grade.uniforms.tint.value.set(...o.tint); if (o.sat) grade.uniforms.sat.value = o.sat; if (o.contrast) grade.uniforms.contrast.value = o.contrast; comp.addPass(new OutputPass()); comp.addPass(grade);
  return { comp, bloom, grade, render(dt, hurt = 0) { grade.uniforms.time.value = (grade.uniforms.time.value + dt * 60) % 1000; grade.uniforms.hurt.value = hurt; comp.render(dt); }, setSize(w, h) { comp.setSize(w, h); }, dispose() { comp.dispose && comp.dispose(); } };
}
