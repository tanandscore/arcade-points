// All sound is made live with the Web Audio API: engine (RPM + load), turbo spool and blow-off chirp, tyre screech, wind, Doppler sirens,
// helicopter rotor, radio static and crash sounds. No audio files.
import { clamp, lerp } from "./util";

export class Audio {
  constructor() { this.ctx = null; this.muted = false; this.vol = 0.8; this.sir = []; }
  start() {
    if (this.ctx) { if (this.ctx.state === "suspended") this.ctx.resume(); return true; }
    const AC = typeof window !== "undefined" && (window.AudioContext || window.webkitAudioContext); if (!AC) return false;
    const c = this.ctx = new AC(), m = this.master = c.createGain(); m.gain.value = this.muted ? 0 : this.vol; const comp = c.createDynamicsCompressor(); comp.threshold.value = -14; comp.ratio.value = 4; m.connect(comp); comp.connect(c.destination);
    const nb = c.createBuffer(1, c.sampleRate * 2, c.sampleRate), d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; this.noiseBuf = nb;
    const noise = () => { const s = c.createBufferSource(); s.buffer = nb; s.loop = true; return s; };
    // engine
    const eg = c.createGain(); eg.gain.value = 0; const lp = c.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 600; lp.Q.value = 2.5;
    const ws = c.createWaveShaper(); const cur = new Float32Array(256); for (let i = 0; i < 256; i++) { const x = i / 128 - 1; cur[i] = Math.tanh(x * 2.6); } ws.curve = cur;
    this.o1 = c.createOscillator(); this.o1.type = "sawtooth"; this.o2 = c.createOscillator(); this.o2.type = "square"; this.o3 = c.createOscillator(); this.o3.type = "triangle";
    const g1 = c.createGain(), g2 = c.createGain(), g3 = c.createGain(); g1.gain.value = 0.5; g2.gain.value = 0.22; g3.gain.value = 0.3;
    this.o1.connect(g1); this.o2.connect(g2); this.o3.connect(g3); g1.connect(ws); g2.connect(ws); g3.connect(ws); ws.connect(lp); lp.connect(eg); eg.connect(m); this.eg = eg; this.lp = lp; this.o1.start(); this.o2.start(); this.o3.start();
    const lfo = c.createOscillator(); lfo.frequency.value = 23; const lg = c.createGain(); lg.gain.value = 9; lfo.connect(lg); lg.connect(this.o2.frequency); lfo.start(); this.lfoG = lg;
    // turbo whistle
    this.tb = c.createOscillator(); this.tb.type = "sine"; this.tbg = c.createGain(); this.tbg.gain.value = 0; this.tb.connect(this.tbg); this.tbg.connect(m); this.tb.start();
    // screech and wind
    const sn = noise(), sb = c.createBiquadFilter(); sb.type = "bandpass"; sb.frequency.value = 1700; sb.Q.value = 3.5; this.sg = c.createGain(); this.sg.gain.value = 0; sn.connect(sb); sb.connect(this.sg); this.sg.connect(m); sn.start(); this.sb = sb;
    const wn = noise(), wf = c.createBiquadFilter(); wf.type = "lowpass"; wf.frequency.value = 500; this.wg = c.createGain(); this.wg.gain.value = 0; wn.connect(wf); wf.connect(this.wg); this.wg.connect(m); wn.start(); this.wf = wf;
    // rain
    const rn = noise(), rf = c.createBiquadFilter(); rf.type = "highpass"; rf.frequency.value = 3000; this.rg = c.createGain(); this.rg.gain.value = 0; rn.connect(rf); rf.connect(this.rg); this.rg.connect(m); rn.start();
    // sirens (3 slots)
    for (let i = 0; i < 3; i++) { const o = c.createOscillator(); o.type = "sawtooth"; const f = c.createBiquadFilter(); f.type = "bandpass"; f.frequency.value = 1000; f.Q.value = 1.2; const g = c.createGain(); g.gain.value = 0; const p = c.createStereoPanner ? c.createStereoPanner() : null; o.connect(f); f.connect(g); if (p) { g.connect(p); p.connect(m); } else g.connect(m); o.start(); this.sir.push({ o, g, p, ph: Math.random() * 6 }); }
    // helicopter
    const ho = c.createOscillator(); ho.type = "sawtooth"; ho.frequency.value = 52; const hf = c.createBiquadFilter(); hf.type = "lowpass"; hf.frequency.value = 220; this.hg = c.createGain(); this.hg.gain.value = 0; const hl = c.createOscillator(); hl.frequency.value = 21; const hlg = c.createGain(); hlg.gain.value = 0.5; const hm = c.createGain(); hm.gain.value = 0.5; hl.connect(hlg); hlg.connect(hm.gain); ho.connect(hf); hf.connect(hm); hm.connect(this.hg); this.hg.connect(m); ho.start(); hl.start();
    this.cd = {}; return true;
  }
  setMuted(v) { this.muted = v; if (this.master) this.master.gain.value = v ? 0 : this.vol; }
  burst(type, freq, q, dur, gain, sweep = 0, pan = 0) {
    if (!this.ctx) return; const c = this.ctx, s = c.createBufferSource(); s.buffer = this.noiseBuf; const f = c.createBiquadFilter(); f.type = type; f.frequency.value = freq; f.Q.value = q; if (sweep) f.frequency.exponentialRampToValueAtTime(Math.max(60, freq * sweep), c.currentTime + dur);
    const g = c.createGain(); g.gain.setValueAtTime(gain, c.currentTime); g.gain.exponentialRampToValueAtTime(0.0008, c.currentTime + dur); s.connect(f); f.connect(g); g.connect(this.master); s.start(c.currentTime, Math.random()); s.stop(c.currentTime + dur + 0.05);
  }
  tone(freq, dur, gain, type = "square", slide = 0) { if (!this.ctx) return; const c = this.ctx, o = c.createOscillator(), g = c.createGain(); o.type = type; o.frequency.setValueAtTime(freq, c.currentTime); if (slide) o.frequency.exponentialRampToValueAtTime(Math.max(30, freq * slide), c.currentTime + dur); g.gain.setValueAtTime(gain, c.currentTime); g.gain.exponentialRampToValueAtTime(0.0008, c.currentTime + dur); o.connect(g); g.connect(this.master); o.start(); o.stop(c.currentTime + dur + 0.02); }
  bov() { this.burst("bandpass", 3200, 2, 0.32, 0.22, 0.35); this.tone(2400, 0.2, 0.05, "sine", 0.4); }
  shift() { this.burst("lowpass", 900, 1, 0.09, 0.12); }
  backfire() { this.burst("lowpass", 700, 0.8, 0.14, 0.38); this.burst("bandpass", 2200, 1.4, 0.05, 0.2); }
  crash(k) { k = clamp(k, 0, 1); this.burst("lowpass", 700 + k * 900, 0.7, 0.3 + k * 0.5, 0.35 + k * 0.5); if (k > 0.35) this.burst("highpass", 3200, 0.7, 0.4, 0.2 + k * 0.2); }
  glass() { this.burst("highpass", 4200, 1, 0.5, 0.4); }
  boom() { this.burst("lowpass", 340, 0.9, 1.4, 0.9, 0.3); this.burst("lowpass", 120, 1, 1.8, 0.9, 0.5); }
  siren1() { this.tone(880, 0.12, 0.06, "square"); }
  radio(on = true) { if (!this.ctx) return; this.burst("bandpass", 2600, 1.2, 0.18, 0.16); this.tone(1200, 0.06, 0.035, "square"); setTimeout(() => this.burst("bandpass", 3000, 1.2, 0.12, 0.1), 220); }
  chirp(f = 1100) { this.tone(f, 0.1, 0.06, "triangle"); }
  tick(f = 700) { this.tone(f, 0.05, 0.05, "square"); }
  good() { this.tone(660, 0.1, 0.07, "triangle"); setTimeout(() => this.tone(990, 0.16, 0.07, "triangle"), 90); }
  bad() { this.tone(220, 0.3, 0.09, "sawtooth", 0.6); }
  update(s, dt) { // s: {rpm, thr, boost, skid, speed, nos, wet, sirens:[{d,pan,vr,type}], heli}
    if (!this.ctx) return; const c = this.ctx, t = c.currentTime;
    const f0 = s.rpm / 60 * 4, load = s.thr;
    this.o1.frequency.setTargetAtTime(f0 * 0.5, t, 0.03); this.o2.frequency.setTargetAtTime(f0, t, 0.03); this.o3.frequency.setTargetAtTime(f0 * 2, t, 0.03);
    this.lp.frequency.setTargetAtTime(280 + s.rpm * 0.35 + load * 1600 + (s.nos ? 900 : 0), t, 0.05); this.eg.gain.setTargetAtTime((0.16 + load * 0.2 + (s.nos ? 0.08 : 0)) * (s.engineOn === false ? 0 : 1), t, 0.05);
    this.lfoG.gain.setTargetAtTime(load < 0.1 ? 40 : 8, t, 0.1);
    this.tb.frequency.setTargetAtTime(1500 + s.boost * 3800, t, 0.08); this.tbg.gain.setTargetAtTime(s.boost * 0.018 * (s.thr > 0.3 ? 1 : 0.3), t, 0.12);
    this.sg.gain.setTargetAtTime(clamp(s.skid, 0, 1) * 0.16, t, 0.05); this.sb.frequency.setTargetAtTime(1200 + s.speed * 6, t, 0.1);
    this.wg.gain.setTargetAtTime(clamp(s.speed / 90, 0, 1) ** 1.6 * 0.18 + (s.nos ? 0.04 : 0), t, 0.1); this.wf.frequency.setTargetAtTime(300 + s.speed * 12, t, 0.1);
    this.rg.gain.setTargetAtTime((s.rain || 0) * 0.05, t, 0.4);
    for (let i = 0; i < this.sir.length; i++) { const S = this.sir[i], d = s.sirens && s.sirens[i]; if (!d) { S.g.gain.setTargetAtTime(0, t, 0.1); continue; }
      S.ph += dt * (d.type ? 7.5 : 2.6); const base = d.type ? 900 + Math.sin(S.ph) * 340 : 800 + (Math.sin(S.ph) * 0.5 + 0.5) * 520; const dop = 343 / (343 + clamp(d.vr, -80, 80)); S.o.frequency.setTargetAtTime(base * dop, t, 0.02);
      S.g.gain.setTargetAtTime(clamp(1 - d.d / 320, 0, 1) ** 1.6 * 0.07, t, 0.08); if (S.p) S.p.pan.setTargetAtTime(clamp(d.pan, -1, 1), t, 0.1); }
    this.hg.gain.setTargetAtTime(s.heli ? clamp(1 - s.heli.d / 400, 0, 1) ** 1.3 * 0.5 : 0, t, 0.2);
  }
}
