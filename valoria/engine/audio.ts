// Valoria sound: all procedural Web Audio, no audio files.
//  - a generative dark score (drone, choir pad, music box, tolling bell, strings, war drums) that follows how hunted you are
//  - night ambience (wind, sea, creaks, drips, crows, distant dogs)
//  - a small vocal synth so characters grunt, gasp, cry out and die (jump, land, hurt, slip, fall)
// It can also run on an OfflineAudioContext (start(ctx), then sched(seconds)) so the score can be rendered to a WAV preview.
const VOW: Record<string, number[]> = { ah: [800, 1150, 2800], oh: [500, 900, 2600], eh: [550, 1800, 2500], ee: [300, 2200, 3000], uh: [600, 1000, 2400], oo: [330, 800, 2500] };
// D natural minor / phrygian colours. Chords as MIDI notes.
const CHORDS = [[38, 50, 57, 62, 65], [34, 46, 53, 58, 62], [43, 55, 58, 62, 67], [33, 45, 52, 57, 61], [38, 50, 57, 62, 65], [36, 48, 55, 58, 63]];
const mtof = (m: number) => 440 * Math.pow(2, (m - 69) / 12);
const BOX = [74, 77, 79, 81, 84, 86, 89, 91]; // music box scale (D minor pentatonic-ish with the flat sixth for unease)

export class Sound {
  ctx: any; vol: any; music: any; tense: any; master: any; noise: any; mus: any; rev: any; revIn: any; comp: any; amb: any; offline: any;
  drone: any; wind: any; mt: any; chordI: any; nextChord: any; nextBox: any; nextBell: any; nextAmb: any; nextBeat: any; beatN: any; strings: any; lowhp: any; nextHeart: any; _gull: any;
  constructor() { this.ctx = null; this.vol = 0.7; this.music = 0.5; this.tense = 0; this.chordI = 0; this.beatN = 0; this.lowhp = 0; this.offline = false; }

  start(ext?: any) {
    if (this.ctx) { this.ctx.resume && this.ctx.resume(); return; }
    let c = ext;
    if (!c) { const C = window.AudioContext || (window as any).webkitAudioContext; if (!C) return; c = new C(); } else this.offline = true;
    this.ctx = c;
    this.comp = c.createDynamicsCompressor(); this.comp.threshold.value = -16; this.comp.ratio.value = 4; this.comp.attack.value = 0.01; this.comp.release.value = 0.25;
    this.master = c.createGain(); this.master.gain.value = this.vol; this.master.connect(this.comp); this.comp.connect(c.destination);
    const nb = c.createBuffer(1, c.sampleRate * 2, c.sampleRate), d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; this.noise = nb;
    // cathedral-sized reverb from decaying noise
    const len = Math.floor(c.sampleRate * 4.2), ir = c.createBuffer(2, len, c.sampleRate);
    for (let ch = 0; ch < 2; ch++) { const a = ir.getChannelData(ch); let lp = 0; for (let i = 0; i < len; i++) { const e = Math.pow(1 - i / len, 2.6); lp += (Math.random() * 2 - 1 - lp) * (0.25 + 0.5 * (1 - i / len)); a[i] = lp * e; } }
    const cv = c.createConvolver(); cv.buffer = ir; this.revIn = c.createGain(); this.revIn.gain.value = 1; this.revIn.connect(cv); this.rev = c.createGain(); this.rev.gain.value = 0.55; cv.connect(this.rev); this.rev.connect(this.master);
    // music bus
    this.mus = c.createGain(); this.mus.gain.value = this.music * 0.9; this.mus.connect(this.master); const ms = c.createGain(); ms.gain.value = 0.7; this.mus.connect(ms); ms.connect(this.revIn);
    this.amb = c.createGain(); this.amb.gain.value = 1; this.amb.connect(this.master); const as = c.createGain(); as.gain.value = 0.25; this.amb.connect(as); as.connect(this.revIn);
    // sub drone: two detuned saws + a fifth, slowly breathing filter
    const dl = c.createBiquadFilter(); dl.type = "lowpass"; dl.frequency.value = 160; dl.Q.value = 4; const dg = c.createGain(); dg.gain.value = 0.34; dl.connect(dg); dg.connect(this.mus); this.drone = { dl, dg };
    [[36.71, -6], [36.71, 7], [55, 0], [73.42, 3]].forEach(([f, det], i) => { const o = c.createOscillator(); o.type = i === 3 ? "triangle" : "sawtooth"; o.frequency.value = f; o.detune.value = det; const g = c.createGain(); g.gain.value = i === 2 ? 0.28 : 0.4; o.connect(g); g.connect(dl); o.start(); });
    const lfo = c.createOscillator(), lg = c.createGain(); lfo.frequency.value = 0.07; lg.gain.value = 60; lfo.connect(lg); lg.connect(dl.frequency); lfo.start();
    // wind bed: noise through a band filter whose centre wanders
    const ws = c.createBufferSource(); ws.buffer = this.noise; ws.loop = true; const wf = c.createBiquadFilter(); wf.type = "bandpass"; wf.frequency.value = 380; wf.Q.value = 1.4; const wg = c.createGain(); wg.gain.value = 0.11; ws.connect(wf); wf.connect(wg); wg.connect(this.amb); ws.start();
    const wl = c.createOscillator(), wlg = c.createGain(); wl.frequency.value = 0.11; wlg.gain.value = 220; wl.connect(wlg); wlg.connect(wf.frequency); wl.start();
    const wl2 = c.createOscillator(), wlg2 = c.createGain(); wl2.frequency.value = 0.043; wlg2.gain.value = 0.05; wl2.connect(wlg2); wlg2.connect(wg.gain); wl2.start(); this.wind = { wf, wg };
    // sea wash
    const ss = c.createBufferSource(); ss.buffer = this.noise; ss.loop = true; ss.playbackRate.value = 0.5; const sf = c.createBiquadFilter(); sf.type = "lowpass"; sf.frequency.value = 420; const sg = c.createGain(); sg.gain.value = 0.05; ss.connect(sf); sf.connect(sg); sg.connect(this.amb); ss.start(); this._gull = sg;
    const sl = c.createOscillator(), slg = c.createGain(); sl.frequency.value = 0.09; slg.gain.value = 0.03; sl.connect(slg); slg.connect(sg.gain); sl.start();
    // tension strings: a stacked minor-second cluster with tremolo, silent until hunted
    const sb = c.createGain(); sb.gain.value = 0; sb.connect(this.mus); this.strings = sb;
    [[293.7, 0], [311.1, 4], [440, -5], [466.2, 3], [587.3, 0]].forEach(([f, det]) => { const o = c.createOscillator(); o.type = "sawtooth"; o.frequency.value = f; o.detune.value = det; const lp = c.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 1700; lp.Q.value = 0.8; const g = c.createGain(); g.gain.value = 0.045; o.connect(lp); lp.connect(g); g.connect(sb); o.start(); });
    const tr = c.createOscillator(), trg = c.createGain(); tr.frequency.value = 6.2; trg.gain.value = 0.35; tr.connect(trg); trg.connect(sb.gain); tr.start();
    const t0 = c.currentTime + 0.15; this.mt = t0; this.nextChord = t0; this.nextBox = t0 + 5; this.nextBell = t0 + 11; this.nextAmb = t0 + 3; this.nextBeat = t0; this.nextHeart = t0;
  }
  setVol(v: number) { this.vol = v; if (this.master) this.master.gain.value = v; }
  setMusic(v: number) { this.music = v; if (this.mus) this.mus.gain.value = v * 0.9; }

  // ---- low-level helpers
  tone(f: number, d: number, type: any = "sine", g = 0.2, when = 0, slide = 0, bus?: any) {
    if (!this.ctx) return; const c = this.ctx, o = c.createOscillator(), gn = c.createGain(), t = c.currentTime + when;
    o.type = type; o.frequency.setValueAtTime(f, t); if (slide) o.frequency.exponentialRampToValueAtTime(Math.max(20, f * slide), t + d);
    gn.gain.setValueAtTime(0.0001, t); gn.gain.linearRampToValueAtTime(g, t + 0.008); gn.gain.exponentialRampToValueAtTime(0.0001, t + d);
    o.connect(gn); gn.connect(bus || this.master); o.start(t); o.stop(t + d + 0.05);
  }
  burst(d: number, f: number, q: number, g: number, when = 0, type: any = "bandpass", bus?: any, f2?: number) {
    if (!this.ctx) return; const c = this.ctx, s = c.createBufferSource(), fl = c.createBiquadFilter(), gn = c.createGain(), t = c.currentTime + when;
    s.buffer = this.noise; fl.type = type; fl.frequency.setValueAtTime(f, t); if (f2) fl.frequency.exponentialRampToValueAtTime(Math.max(40, f2), t + d); fl.Q.value = q;
    gn.gain.setValueAtTime(g, t); gn.gain.exponentialRampToValueAtTime(0.0001, t + d); s.connect(fl); fl.connect(gn); gn.connect(bus || this.master); s.start(t, Math.random()); s.stop(t + d + 0.05);
  }
  // abs-time versions for the music scheduler
  _tone(f: number, at: number, d: number, type: any, g: number, bus: any, att = 0.01, f2 = 0, det = 0) {
    const c = this.ctx, o = c.createOscillator(), gn = c.createGain(); o.type = type; o.frequency.setValueAtTime(f, at); if (f2) o.frequency.linearRampToValueAtTime(f2, at + d); o.detune.value = det;
    gn.gain.setValueAtTime(0.0001, at); gn.gain.linearRampToValueAtTime(g, at + att); gn.gain.setTargetAtTime(0.0001, at + att + d * 0.4, d * 0.28);
    o.connect(gn); gn.connect(bus); o.start(at); o.stop(at + d + 0.4);
  }
  _noise(at: number, d: number, f: number, q: number, g: number, bus: any, type: any = "bandpass", f2 = 0) {
    const c = this.ctx, s = c.createBufferSource(), fl = c.createBiquadFilter(), gn = c.createGain(); s.buffer = this.noise; fl.type = type; fl.frequency.setValueAtTime(f, at); if (f2) fl.frequency.linearRampToValueAtTime(f2, at + d); fl.Q.value = q;
    gn.gain.setValueAtTime(0.0001, at); gn.gain.linearRampToValueAtTime(g, at + d * 0.3); gn.gain.exponentialRampToValueAtTime(0.0001, at + d); s.connect(fl); fl.connect(gn); gn.connect(bus); s.start(at, Math.random()); s.stop(at + d + 0.1);
  }

  // ---- the score ---------------------------------------------------------------------------------------------------
  update(dt: number, tense: number, near: number, hp = 1) {
    if (!this.ctx) return; this.tense += (tense - this.tense) * Math.min(1, dt * 0.8); const t = this.ctx.currentTime;
    this.strings.gain.setTargetAtTime(Math.max(0, this.tense - 0.15) * 0.9, t, 0.6);
    this.drone.dl.frequency.setTargetAtTime(150 + this.tense * 320, t, 0.8); this.drone.dg.gain.setTargetAtTime(0.3 + this.tense * 0.22, t, 0.8);
    this._gull.gain.setTargetAtTime(0.04 + (near || 0) * 0.1, t, 0.5);
    this.wind.wg.gain.setTargetAtTime(0.1 - this.tense * 0.04, t, 1);
    this.lowhp = hp < 0.35 ? 1 - hp / 0.35 : 0;
    this.sched(t + 1.6);
  }
  sched(until: number) {
    const c = this.ctx; if (!c) return; const T = this.tense;
    // choir pad: slow chord changes, formant-filtered saws
    while (this.nextChord < until) {
      const at = this.nextChord, ch = CHORDS[this.chordI % CHORDS.length], len = 9 + (this.chordI % 2) * 2;
      ch.forEach((m, i) => this._pad(mtof(m), at + i * 0.35, len + 2.5, 0.05 - i * 0.004));
      this._choirLead(mtof(ch[3] + 12), at + 1.2, len - 1);
      this.chordI++; this.nextChord = at + len;
    }
    // music box: lonely pentatonic plinks, slightly out of tune, reverb-drenched
    while (this.nextBox < until) {
      const at = this.nextBox, n = 2 + ((Math.random() * 4) | 0); let k = (Math.random() * BOX.length) | 0;
      for (let i = 0; i < n; i++) { k = Math.max(0, Math.min(BOX.length - 1, k + ((Math.random() * 5) | 0) - 2)); const f = mtof(BOX[k]); this._tone(f, at + i * 0.42, 1.8, "sine", 0.045, this.mus, 0.004, 0, (Math.random() - 0.5) * 18); this._tone(f * 2.76, at + i * 0.42, 0.5, "sine", 0.012, this.mus, 0.002); }
      this.nextBox = at + (T > 0.4 ? 14 : 6) + Math.random() * 10;
    }
    // distant tolling bell with its minor-third ghost
    while (this.nextBell < until) {
      const at = this.nextBell, n = 1 + ((Math.random() * 3) | 0); for (let i = 0; i < n; i++) this._bell(at + i * 3.4, 0.5 + Math.random() * 0.2);
      this.nextBell = at + 22 + Math.random() * 25;
    }
    // night ambience events
    while (this.nextAmb < until) { const at = this.nextAmb; this._ambEvent(at); this.nextAmb = at + (T > 0.3 ? 9 : 3.5) + Math.random() * 7; }
    // drums: heartbeat when wary, war drums when hunted
    if (T > 0.25) {
      while (this.nextBeat < until) {
        const at = this.nextBeat, hunted = T > 0.75, bpm = hunted ? 148 : 78 + T * 30, step = 60 / bpm, n = this.beatN++ % (hunted ? 8 : 4);
        const acc = hunted ? (n === 0 ? 1 : n % 2 === 0 ? 0.65 : 0.4) : (n === 0 ? 1 : n === 1 ? 0.55 : 0);
        if (acc > 0) { this._drum(at, 52 + (hunted && n === 4 ? 6 : 0), 0.9 * acc * (0.4 + T * 0.6)); if (hunted && n % 2 === 1) this._noise(at, 0.1, 1800, 1.5, 0.06, this.mus); }
        this.nextBeat = at + (hunted ? step / 2 : step);
      }
    } else this.nextBeat = Math.max(this.nextBeat, c.currentTime);
    // your own heartbeat when badly hurt
    if (this.lowhp > 0) { while (this.nextHeart < until) { const at = this.nextHeart; this._drum(at, 46, 0.55 * this.lowhp, this.amb); this._drum(at + 0.28, 42, 0.38 * this.lowhp, this.amb); this.nextHeart = at + 1.15 - this.lowhp * 0.4; } } else this.nextHeart = Math.max(this.nextHeart, c.currentTime);
  }
  _pad(f: number, at: number, d: number, g: number) {
    const c = this.ctx, o = c.createOscillator(), o2 = c.createOscillator(), gn = c.createGain(); o.type = "sawtooth"; o2.type = "sawtooth"; o.frequency.value = f; o2.frequency.value = f; o.detune.value = -9; o2.detune.value = 10;
    const f1 = c.createBiquadFilter(), f2 = c.createBiquadFilter(); f1.type = f2.type = "bandpass"; f1.frequency.value = 520; f2.frequency.value = 1050; f1.Q.value = f2.Q.value = 3.5;
    const lp = c.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 1400;
    gn.gain.setValueAtTime(0.0001, at); gn.gain.linearRampToValueAtTime(g, at + d * 0.38); gn.gain.linearRampToValueAtTime(g * 0.85, at + d * 0.7); gn.gain.linearRampToValueAtTime(0.0001, at + d);
    o.connect(f1); o2.connect(f1); o.connect(f2); o2.connect(f2); f1.connect(lp); f2.connect(lp); lp.connect(gn); gn.connect(this.mus); o.start(at); o2.start(at); o.stop(at + d + 0.2); o2.stop(at + d + 0.2);
  }
  _choirLead(f: number, at: number, d: number) {
    const c = this.ctx; for (const [det, vol] of [[-14, 0.5], [0, 0.7], [13, 0.5]] as [number, number][]) {
      const o = c.createOscillator(); o.type = "sawtooth"; o.frequency.setValueAtTime(f * 0.992, at); o.frequency.linearRampToValueAtTime(f, at + 1.2); o.detune.value = det;
      const v = c.createOscillator(), vg = c.createGain(); v.frequency.value = 4.6 + Math.random(); vg.gain.value = 7; v.connect(vg); vg.connect(o.detune); v.start(at); v.stop(at + d + 0.2);
      const fa = c.createBiquadFilter(), fb = c.createBiquadFilter(); fa.type = fb.type = "bandpass"; fa.frequency.value = 650; fb.frequency.value = 1100; fa.Q.value = fb.Q.value = 5;
      const gn = c.createGain(); gn.gain.setValueAtTime(0.0001, at); gn.gain.linearRampToValueAtTime(0.03 * vol, at + 2.4); gn.gain.linearRampToValueAtTime(0.0001, at + d);
      o.connect(fa); o.connect(fb); fa.connect(gn); fb.connect(gn); gn.connect(this.mus); o.start(at); o.stop(at + d + 0.2);
    }
  }
  _bell(at: number, g: number) { [[110, 1], [220, 0.7], [276, 0.5], [330, 0.35], [441, 0.22], [660, 0.12]].forEach(([f, a], i) => this._tone(f * (1 + i * 0.002), at, 6 - i * 0.7, "sine", g * 0.09 * a, this.mus, 0.004)); }
  _drum(at: number, f: number, g: number, bus?: any) {
    const c = this.ctx, o = c.createOscillator(), gn = c.createGain(); o.type = "sine"; o.frequency.setValueAtTime(f * 2.6, at); o.frequency.exponentialRampToValueAtTime(f, at + 0.09);
    gn.gain.setValueAtTime(g * 0.8, at); gn.gain.exponentialRampToValueAtTime(0.0001, at + 0.5); o.connect(gn); gn.connect(bus || this.mus); o.start(at); o.stop(at + 0.55);
    this._noise(at, 0.12, 140, 0.9, g * 0.3, bus || this.mus, "lowpass");
  }
  _ambEvent(at: number) {
    const r = Math.random(), c = this.ctx;
    if (r < 0.2) { // wood creak
      const o = c.createOscillator(), gn = c.createGain(), f = 180 + Math.random() * 120; o.type = "sawtooth"; o.frequency.setValueAtTime(f, at); o.frequency.linearRampToValueAtTime(f * (0.8 + Math.random() * 0.5), at + 0.7);
      const bp = c.createBiquadFilter(); bp.type = "bandpass"; bp.frequency.value = 520; bp.Q.value = 8; gn.gain.setValueAtTime(0.0001, at); gn.gain.linearRampToValueAtTime(0.03, at + 0.15); gn.gain.linearRampToValueAtTime(0.0001, at + 0.75); o.connect(bp); bp.connect(gn); gn.connect(this.amb); o.start(at); o.stop(at + 0.8);
    } else if (r < 0.4) { // drip, with echo
      const f = 900 + Math.random() * 700; for (let i = 0; i < 3; i++) this._tone(f, at + i * 0.23, 0.12, "sine", 0.05 / (i + 1), this.amb, 0.002, f * 0.6);
    } else if (r < 0.58) { // crow
      const f = 520 + Math.random() * 120, n = 2 + ((Math.random() * 2) | 0); for (let i = 0; i < n; i++) this._tone(f, at + i * 0.32, 0.22, "sawtooth", 0.03, this.amb, 0.01, f * 0.7);
    } else if (r < 0.72) { // distant dog howl
      const f = 330 + Math.random() * 60; this._tone(f * 0.8, at, 2.6, "triangle", 0.035, this.amb, 0.6, f * 1.35); this._tone(f * 1.6, at, 2.6, "sine", 0.012, this.amb, 0.6, f * 2.7);
    } else if (r < 0.88) { // whispering breath through stone
      this._noise(at, 2.2, 1900, 5, 0.035, this.mus, "bandpass", 2600); this._noise(at + 0.5, 2.0, 2400, 6, 0.025, this.mus, "bandpass", 1500);
    } else { // shutter bang / far door
      this._drum(at, 90, 0.4, this.amb); this._noise(at, 0.2, 700, 1.2, 0.08, this.amb);
    }
  }
  gull() {}

  // ---- vocal synth ----------------------------------------------------------------------------------------------------
  // source (saw, optional growl) -> three formant filters; breath noise; pitch glides f0 -> f1
  voice(o: { vow2?: string; f0: number; f1?: number; dur: number; vow?: string; g?: number; breath?: number; vib?: number; when?: number; att?: number; rough?: number; wet?: number }) {
    if (!this.ctx) return; const c = this.ctx, t = c.currentTime + (o.when || 0), d = o.dur, g = o.g ?? 0.2, vf = VOW[o.vow || "ah"], f1 = o.f1 ?? o.f0, att = o.att ?? 0.02;
    const src = c.createOscillator(); src.type = "sawtooth"; src.frequency.setValueAtTime(o.f0, t); src.frequency.exponentialRampToValueAtTime(Math.max(30, f1), t + d);
    if (o.vib) { const v = c.createOscillator(), vg = c.createGain(); v.frequency.value = 5.5; vg.gain.value = o.f0 * o.vib; v.connect(vg); vg.connect(src.frequency); v.start(t); v.stop(t + d + 0.1); }
    const mix = c.createGain(); mix.gain.value = 1;
    if (o.rough) { const r = c.createOscillator(), rg = c.createGain(), am = c.createGain(); r.frequency.value = 55; rg.gain.value = o.rough * 0.5; am.gain.value = 1 - o.rough * 0.5; r.connect(rg); rg.connect(am.gain); src.connect(am); am.connect(mix); r.start(t); r.stop(t + d + 0.1); } else src.connect(mix);
    const env = c.createGain(); env.gain.setValueAtTime(0.0001, t); env.gain.linearRampToValueAtTime(g, t + att); env.gain.setTargetAtTime(0.0001, t + Math.max(att, d * 0.55), d * 0.18);
    const vf2 = o.vow2 ? VOW[o.vow2] : null; vf.forEach((f, i) => { const bp = c.createBiquadFilter(); bp.type = "bandpass"; bp.frequency.setValueAtTime(f, t); if (vf2) bp.frequency.linearRampToValueAtTime(vf2[i], t + d * 0.9); bp.Q.value = 10 - i * 2; const fg = c.createGain(); fg.gain.value = [1, 0.6, 0.25][i]; mix.connect(bp); bp.connect(fg); fg.connect(env); });
    const thr = c.createBiquadFilter(); thr.type = "lowpass"; thr.frequency.value = 3800; env.connect(thr); thr.connect(this.master); if (o.wet !== 0) { const ws = c.createGain(); ws.gain.value = o.wet ?? 0.25; env.connect(ws); ws.connect(this.revIn); }
    src.start(t); src.stop(t + d + 0.2);
    if (o.breath) this.burst(d * 0.9, vf[1], 1.5, o.breath * g, o.when || 0, "bandpass");
  }
  inhale(g = 0.12, when = 0) { this.burst(0.28, 1200, 0.8, g, when, "bandpass", undefined, 2800); }
  vJump() { this.voice({ f0: 125, f1: 165, dur: 0.16, vow: "uh", g: 0.13, breath: 0.6, att: 0.015, wet: 0.1 }); }
  vEffort() { this.voice({ f0: 105, f1: 90, dur: 0.22, vow: "uh", g: 0.14, breath: 0.8, wet: 0.12 }); }
  vLand(h = 3) { const k = Math.min(1, h / 12); this.voice({ f0: 110 - k * 20, f1: 70, dur: 0.14 + k * 0.2, vow: "uh", g: 0.1 + k * 0.14, breath: 0.9, rough: k * 0.5 }); if (k > 0.55) this.voice({ f0: 95, f1: 62, dur: 0.5, vow: "oh", g: 0.12, when: 0.18, rough: 0.5, wet: 0.35 }); }
  vHurt(heavy = false) { this.voice({ f0: 200, f1: 120, dur: heavy ? 0.7 : 0.38, vow: "ah", vow2: "uh", g: heavy ? 0.28 : 0.22, breath: 0.4, rough: 0.4, vib: 0.015, att: 0.012 }); if (heavy) this.voice({ f0: 130, f1: 80, dur: 0.6, vow: "oh", g: 0.14, when: 0.5, rough: 0.6, wet: 0.4 }); }
  vDie() { this.inhale(0.14); this.voice({ f0: 170, f1: 55, dur: 1.5, vow: "ah", vow2: "oo", g: 0.26, rough: 0.7, vib: 0.02, when: 0.2, wet: 0.5 }); this.burst(1.4, 500, 1, 0.1, 0.5, "bandpass", undefined, 150); }
  // slipping on wet stone: startled "whoa!" that rises, the fall, an "oof", then a groan
  vSlip() {
    this.voice({ f0: 150, f1: 290, dur: 0.38, vow: "oh", vow2: "ah", g: 0.22, vib: 0.02, att: 0.02 });
    this.burst(0.5, 700, 0.6, 0.18, 0.4, "lowpass"); this.tone(62, 0.4, "sine", 0.42, 0.4, 0.5);
    this.voice({ f0: 120, f1: 70, dur: 0.22, vow: "uh", g: 0.22, breath: 1, when: 0.45, rough: 0.5 });
    this.voice({ f0: 140, f1: 95, dur: 0.9, vow: "oh", g: 0.12, when: 1.1, rough: 0.5, vib: 0.02, wet: 0.4 });
  }
  vGasp() { this.inhale(0.16); this.voice({ f0: 180, f1: 230, dur: 0.2, vow: "ah", g: 0.1, when: 0.18, breath: 0.8 }); }
  // guards: lower voices
  gAlert() { this.voice({ f0: 120, f1: 175, dur: 0.5, vow: "eh", vow2: "oh", g: 0.2, rough: 0.35, att: 0.03 }); this.voice({ f0: 175, f1: 130, dur: 0.3, vow: "oh", g: 0.14, when: 0.5, rough: 0.35 }); }
  gHurt() { this.voice({ f0: 105, f1: 65, dur: 0.4, vow: "ah", g: 0.2, breath: 0.5, rough: 0.6 }); }
  gDie() { this.voice({ f0: 110, f1: 45, dur: 1.1, vow: "oh", g: 0.2, rough: 0.7, wet: 0.45 }); }
  gGrunt() { this.voice({ f0: 90, f1: 70, dur: 0.18, vow: "uh", g: 0.14, breath: 0.8, rough: 0.5 }); }

  // ---- sound effects (existing API) ------------------------------------------------------------------------------------------
  step(run: boolean, hay?: boolean, wet = true) {
    const v = 0.85 + Math.random() * 0.3; this.burst(0.06, (hay ? 420 : 1100 + Math.random() * 500) * v, 1.2, run ? 0.14 : 0.06); this.tone(75 * v, 0.07, "sine", run ? 0.08 : 0.03);
    if (wet && !hay && Math.random() < 0.3) this.burst(0.09, 2600, 0.8, 0.025, 0.03);
  }
  stab() { this.burst(0.12, 2800, 2, 0.22); this.tone(180, 0.16, "sawtooth", 0.12, 0, 0.4); }
  slash() { this.burst(0.16, 2200, 1.5, 0.16, 0, "bandpass", undefined, 5200); }
  clash() { [1180, 1730, 2410, 3150].forEach((f, i) => this.tone(f, 0.5 - i * 0.07, "triangle", 0.1)); this.burst(0.08, 5000, 1, 0.2); }
  hurt() { this.vHurt(false); this.tone(70, 0.2, "sine", 0.22, 0, 0.5); this.burst(0.1, 500, 0.8, 0.14); }
  thud(g = 0.3) { this.tone(70, 0.3, "sine", g, 0, 0.5); this.burst(0.12, 300, 0.7, g * 0.5, 0, "lowpass"); }
  hay() { this.burst(0.45, 900, 0.5, 0.25, 0, "lowpass"); this.burst(0.3, 3000, 0.7, 0.08); }
  bell(n = 1) { for (let k = 0; k < n; k++) [220, 440, 550, 660, 880].forEach((f, i) => this.tone(f * (1 + i * 0.003), 3 - i * 0.4, "sine", 0.14 / (i + 1), k * 0.9)); }
  sync() { this.bell(3); [262, 311, 392, 466].forEach((f, i) => this.tone(f, 1.6, "triangle", 0.09, 0.4 + i * 0.12, 1, this.revIn)); }
  alert() { this.tone(520, 0.12, "square", 0.1); this.tone(780, 0.28, "square", 0.1, 0.12); this.gAlert(); }
  notice() { this.tone(400, 0.2, "triangle", 0.1, 0, 1.6); this.voice({ f0: 115, f1: 135, dur: 0.22, vow: "eh", g: 0.08, breath: 1 }); }
  chest() { [660, 880, 1100, 1320].forEach((f, i) => this.tone(f, 0.25, "triangle", 0.1, i * 0.07)); }
  pick() { this.tone(900, 0.1, "triangle", 0.1); this.tone(1200, 0.14, "triangle", 0.1, 0.07); }
  fail() { this.tone(110, 1.2, "sawtooth", 0.14, 0, 0.5); this.tone(116, 1.2, "sawtooth", 0.12, 0, 0.5); }
  chrono(on: boolean) { this.tone(on ? 200 : 400, 0.5, "sine", 0.18, 0, on ? 3 : 0.5); }
  smoke() { this.burst(0.7, 1200, 0.4, 0.22, 0, "lowpass"); }
  throwk() { this.burst(0.1, 4200, 2, 0.14); }
  bolt() { this.burst(0.1, 2200, 2, 0.14); this.tone(260, 0.12, "square", 0.08, 0, 0.5); }
  boss() { this.tone(55, 1.5, "sawtooth", 0.25, 0, 0.6); this.tone(82, 1.5, "sawtooth", 0.2, 0.05, 0.6); this.gAlert(); }
  win() { [392, 466, 587, 698].forEach((f, i) => this.tone(f, 1.6, "triangle", 0.12, i * 0.2, 1, this.revIn)); }
  dispose() { try { this.ctx && !this.offline && this.ctx.close(); } catch {} this.ctx = null; }
}
