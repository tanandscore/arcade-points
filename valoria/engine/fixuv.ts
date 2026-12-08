// @ts-nocheck
// Some models point a texture at a second UV set their mesh does not have; that breaks the shader (the model turns invisible
// on real graphics cards). Move such textures to the first UV set as each model loads.
export function fixUV(root: any) {
  root.traverse((n: any) => { if (!n.isMesh && !n.isSkinnedMesh) return; const mats = Array.isArray(n.material) ? n.material : [n.material]; for (const m of mats) for (const k in m) { const t = m[k]; if (t && t.isTexture && t.channel > 0) { const a = t.channel === 1 ? "uv1" : "uv" + t.channel; if (!n.geometry.attributes[a]) { t.channel = 0; t.needsUpdate = true; m.needsUpdate = true; } } } });
}
export function fixLoader(l: any) {
  const old = l.load.bind(l);
  l.load = (url: string, ok: any, prog: any, err: any) => old(url, (g: any) => { try { fixUV(g.scene); } catch {} ok && ok(g); }, prog, err);
  return l;
}
