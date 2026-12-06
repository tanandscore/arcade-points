// @ts-nocheck
// Mirewatch sound: all procedural. A low cold drone, wind, frogs and insects; a pulse when a beast is near.
const mtof = (m: number) => 440 * Math.pow(2, (m - 69) / 12);
export class Audio {
  ctx: any = null; master: any; vol = 0.7; musicVol = 0.5; noise: any; timer: any = null; mode = "fen"; danger = 0; next = 0; step = 0; wind: any;
  start() {
    if (this.ctx) { this.ctx.resume && this.ctx.resume(); return; } const C = (window as any).AudioContext || (window as any).webkitAudioContext; if (!C) return; const c = (this.ctx = new C());
    this.master = c.createGain(); this.master.gain.value = this.vol; const comp = c.createDynamicsCompressor(); this.master.connect(comp); comp.connect(c.destination);
    const nb = c.createBuffer(1, c.sampleRate * 2, c.sampleRate), d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; this.noise = nb;
    const src = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(); src.buffer = nb; src.loop = true; f.type = "lowpass"; f.frequency.value = 380; g.gain.value = 0.05 * this.musicVol * 2; src.connect(f); f.connect(g); g.connect(this.master); src.start(); this.wind = g;
    this.next = c.currentTime + 0.3; this.timer = setInterval(() => this.sched(), 250);
  }
  stop() { clearInterval(this.timer); try { this.ctx && this.ctx.close(); } catch {} this.ctx = null; }
  setVol(v: number, m: number) { this.vol = v; this.musicVol = m; if (this.master) this.master.gain.value = v; if (this.wind) this.wind.gain.value = 0.05 * m * 2; }
  music(m: string) { this.mode = m; } setDanger(v: number) { this.danger = v; }
  tone(f: number, t: number, dur: number, type = "sine", g = 0.1, att = 0.05) { const c = this.ctx, o = c.createOscillator(), a = c.createGain(); o.type = type; o.frequency.value = f; a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g * (this.musicVol + 0.2), t + att); a.gain.exponentialRampToValueAtTime(0.0005, t + dur); o.connect(a); a.connect(this.master); o.start(t); o.stop(t + dur + 0.05); }
  hit(t: number, dur: number, g: number, fc: number, type = "bandpass") { const c = this.ctx, s = c.createBufferSource(), f = c.createBiquadFilter(), a = c.createGain(); s.buffer = this.noise; f.type = type; f.frequency.value = fc; a.gain.setValueAtTime(g, t); a.gain.exponentialRampToValueAtTime(0.0005, t + dur); s.connect(f); f.connect(a); a.connect(this.master); s.start(t); s.stop(t + dur + 0.05); }
  sched() {
    const c = this.ctx; if (!c) return; while (this.next < c.currentTime + 0.7) {
      const t = this.next, st = this.step++; const slow = this.mode === "fight" ? 0.5 : 1.0;
      if (st % 16 === 0) { this.tone(mtof(33), t, 7, "sawtooth", 0.03, 1.2); this.tone(mtof(40), t, 7, "sine", 0.05, 1.2); }
      if (this.mode === "fen" && Math.random() < 0.3) this.tone(mtof(57 + [0, 3, 7, 10][(Math.random() * 4) | 0]), t, 2.5, "sine", 0.025, 0.3);
      if (Math.random() < 0.12) this.hit(t, 0.07, 0.05, 2400 + Math.random() * 900); // frogs and insects
      if (this.mode === "fight" || this.danger > 0.4) { this.tone(mtof(28), t, 0.35, "sine", 0.18 * (0.4 + this.danger), 0.005); if (st % 2) this.hit(t, 0.1, 0.05, 160, "lowpass"); }
      this.next += 0.5 * slow;
    }
  }
  sfx(n: string) {
    if (!this.ctx) return; const c = this.ctx, t = c.currentTime;
    switch (n) {
      case "swing": this.hit(t, 0.15, 0.2, 1500); break; case "slash": this.hit(t, 0.12, 0.32, 2600); this.tone(190, t, 0.1, "square", 0.05, 0.003); break;
      case "hit": this.hit(t, 0.16, 0.4, 800); this.tone(110, t, 0.2, "sine", 0.3, 0.003); break; case "roll": this.hit(t, 0.35, 0.1, 500, "lowpass"); break;
      case "parry": this.tone(900, t, 0.35, "triangle", 0.25, 0.003); this.hit(t, 0.1, 0.3, 4200); break; case "hurt": this.tone(190, t, 0.3, "sawtooth", 0.2, 0.01); break;
      case "flame": this.hit(t, 0.7, 0.35, 1100); this.tone(120, t, 0.6, "sawtooth", 0.15, 0.02); break; case "ward": this.tone(520, t, 0.8, "sine", 0.2, 0.02); this.tone(780, t + 0.05, 0.8, "sine", 0.12, 0.02); break;
      case "clue": [0, 0.12, 0.24].forEach((d, i) => this.tone(mtof(72 + i * 5), t + d, 0.7, "triangle", 0.15, 0.01)); break; case "pick": this.tone(mtof(84), t, 0.15, "sine", 0.15, 0.005); break;
      case "brew": [0, 0.15, 0.3, 0.45].forEach((d, i) => this.tone(mtof(60 + i * 4), t + d, 0.5, "sine", 0.15, 0.01)); break; case "drink": this.hit(t, 0.4, 0.12, 700, "lowpass"); break;
      case "roar": this.tone(80, t, 1.5, "sawtooth", 0.3, 0.1); this.tone(55, t, 1.7, "sawtooth", 0.25, 0.1); this.hit(t, 1.3, 0.25, 350); break; case "slam": this.hit(t, 0.5, 0.5, 190, "lowpass"); this.tone(50, t, 0.6, "sine", 0.5, 0.005); break;
      case "die": this.tone(70, t, 2, "sawtooth", 0.25, 0.05); this.hit(t, 1.5, 0.2, 300); break; case "coin": this.tone(mtof(88), t, 0.2, "sine", 0.12, 0.003); this.tone(mtof(95), t + 0.07, 0.25, "sine", 0.1, 0.003); break;
      case "talk": this.tone(mtof(62 + ((Math.random() * 5) | 0)), t, 0.08, "triangle", 0.09, 0.003); break; case "sense": this.tone(mtof(52), t, 0.6, "sine", 0.18, 0.1); break;
    }
  }
}
