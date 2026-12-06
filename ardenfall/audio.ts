// @ts-nocheck
// Ardenfall sound: all procedural Web Audio (no files). A gentle pentatonic score that changes for the world, the temple and the boss.
const mtof = (m: number) => 440 * Math.pow(2, (m - 69) / 12);
const SCALE = [62, 64, 67, 69, 71, 74, 76, 79]; // D major pentatonic-ish
const NOTES = { 1: 74, 2: 79, 3: 83, 4: 86 }; // the four chime notes
export class Audio {
  ctx: any = null; master: any; musBus: any; mode = "world"; vol = 0.7; musicVol = 0.5; next = 0; step = 0; noise: any; tenseV = 0; timer: any = null;
  start() {
    if (this.ctx) { this.ctx.resume && this.ctx.resume(); return; } const C = (window as any).AudioContext || (window as any).webkitAudioContext; if (!C) return; const c = (this.ctx = new C());
    this.master = c.createGain(); this.master.gain.value = this.vol; const comp = c.createDynamicsCompressor(); this.master.connect(comp); comp.connect(c.destination);
    this.musBus = c.createGain(); this.musBus.gain.value = this.musicVol * 0.5; this.musBus.connect(this.master);
    const nb = c.createBuffer(1, c.sampleRate, c.sampleRate), d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; this.noise = nb;
    this.next = c.currentTime + 0.3; this.timer = setInterval(() => this.sched(), 200);
  }
  stop() { clearInterval(this.timer); try { this.ctx && this.ctx.close(); } catch {} this.ctx = null; }
  setVol(v: number, m: number) { this.vol = v; this.musicVol = m; if (this.master) this.master.gain.value = v; if (this.musBus) this.musBus.gain.value = m * 0.5; }
  music(m: string) { this.mode = m; }
  tense(v: number) { this.tenseV = v; }
  tone(f: number, t: number, dur: number, type = "sine", g = 0.12, bus = this.musBus, att = 0.02) { const c = this.ctx, o = c.createOscillator(), a = c.createGain(); o.type = type; o.frequency.value = f; a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g, t + att); a.gain.exponentialRampToValueAtTime(0.0005, t + dur); o.connect(a); a.connect(bus); o.start(t); o.stop(t + dur + 0.05); }
  sched() {
    const c = this.ctx; if (!c) return; while (this.next < c.currentTime + 0.6) {
      const t = this.next, m = this.mode, st = this.step++; const bpm = m === "boss" ? 132 : m === "dungeon" ? 64 : 78 + this.tenseV * 24, beat = 60 / bpm;
      if (m === "world") { const root = [50, 55, 52, 57][Math.floor(st / 8) % 4]; if (st % 8 === 0) { this.tone(mtof(root), t, beat * 8, "triangle", 0.1); this.tone(mtof(root + 7), t, beat * 8, "sine", 0.05); } if (Math.random() < 0.7) this.tone(mtof(SCALE[(st * 3 + (st >> 2)) % SCALE.length] + (Math.floor(st / 8) % 4 === 2 ? -2 : 0)), t, beat * 2, "triangle", 0.07); }
      else if (m === "dungeon") { if (st % 8 === 0) { this.tone(mtof(38), t, beat * 8, "sawtooth", 0.035); this.tone(mtof(45), t, beat * 8, "sine", 0.06); } if (st % 4 === 2 && Math.random() < 0.6) this.tone(mtof(SCALE[(Math.random() * 4) | 0] - 12), t, beat * 3, "sine", 0.06); }
      else { if (st % 2 === 0) this.tone(mtof(38 + [0, 0, 3, 5][(st >> 1) % 4]), t, beat * 1.6, "sawtooth", 0.07); this.noiseHit(t, 0.08, st % 4 === 0 ? 0.18 : 0.07, 220); if (st % 4 === 0) this.tone(mtof(26), t, 0.3, "sine", 0.25); if (st % 8 === 4) this.tone(mtof(SCALE[(st * 5) % SCALE.length] - 5), t, beat, "square", 0.04); }
      this.next += beat * (m === "boss" ? 1 : 1);
    }
  }
  noiseHit(t: number, dur: number, g: number, fc = 1800, type = "bandpass") { const c = this.ctx, s = c.createBufferSource(), f = c.createBiquadFilter(), a = c.createGain(); s.buffer = this.noise; f.type = type; f.frequency.value = fc; a.gain.setValueAtTime(g, t); a.gain.exponentialRampToValueAtTime(0.0005, t + dur); s.connect(f); f.connect(a); a.connect(this.master); s.start(t); s.stop(t + dur + 0.05); }
  note(n: number) { if (!this.ctx) return; const t = this.ctx.currentTime; this.tone(mtof(NOTES[n]), t, 1.4, "sine", 0.25, this.master, 0.005); this.tone(mtof(NOTES[n]) * 2, t, 0.9, "triangle", 0.06, this.master, 0.005); }
  sfx(name: string) {
    if (!this.ctx) return; const c = this.ctx, t = c.currentTime, M = this.master;
    switch (name) {
      case "swing": case "swing2": this.noiseHit(t, 0.16, 0.22, 1400); break;
      case "slash": this.noiseHit(t, 0.12, 0.3, 2400); this.tone(180, t, 0.12, "square", 0.08, M); break;
      case "hit": this.noiseHit(t, 0.14, 0.38, 900); this.tone(120, t, 0.18, "sine", 0.3, M); break;
      case "roll": this.noiseHit(t, 0.35, 0.12, 500, "lowpass"); break;
      case "block": this.noiseHit(t, 0.1, 0.3, 3200); this.tone(520, t, 0.15, "triangle", 0.15, M); break;
      case "parry": this.tone(880, t, 0.4, "triangle", 0.25, M); this.tone(1320, t + 0.05, 0.4, "sine", 0.15, M); this.noiseHit(t, 0.12, 0.35, 4200); break;
      case "hurt": this.tone(200, t, 0.3, "sawtooth", 0.2, M); this.tone(150, t + 0.05, 0.3, "sawtooth", 0.15, M); break;
      case "die": this.tone(260, t, 1.2, "sawtooth", 0.2, M); this.tone(130, t + 0.1, 1.4, "sine", 0.25, M); break;
      case "die2": this.tone(160, t, 0.5, "sawtooth", 0.15, M); this.noiseHit(t, 0.4, 0.2, 500); break;
      case "bow": this.noiseHit(t, 0.12, 0.2, 2800); this.tone(300, t, 0.12, "triangle", 0.1, M); break;
      case "chest": [0, 0.1, 0.2, 0.32].forEach((d, i) => this.tone(mtof(72 + [0, 4, 7, 12][i]), t + d, 0.6, "triangle", 0.18, M)); break;
      case "door": this.noiseHit(t, 1.0, 0.25, 160, "lowpass"); this.tone(70, t, 1, "sawtooth", 0.1, M); break;
      case "plate": this.tone(180, t, 0.2, "square", 0.1, M); break;
      case "chime": [0, 0.12, 0.24].forEach((d, i) => this.tone(mtof(79 + i * 4), t + d, 0.9, "sine", 0.2, M)); break;
      case "gem": this.tone(mtof(88), t, 0.15, "sine", 0.15, M); break;
      case "heal": [0, 0.08, 0.16].forEach((d, i) => this.tone(mtof(76 + i * 3), t + d, 0.5, "sine", 0.12, M)); break;
      case "talk": this.tone(mtof(70 + (Math.random() * 6) | 0), t, 0.08, "triangle", 0.1, M); break;
      case "alert": this.tone(mtof(60), t, 0.2, "square", 0.1, M); break;
      case "slam": this.noiseHit(t, 0.5, 0.5, 200, "lowpass"); this.tone(50, t, 0.6, "sine", 0.5, M); break;
      case "roar": this.tone(90, t, 1.4, "sawtooth", 0.25, M, 0.1); this.tone(60, t, 1.6, "sawtooth", 0.2, M, 0.1); this.noiseHit(t, 1.2, 0.2, 400); break;
    }
  }
}
