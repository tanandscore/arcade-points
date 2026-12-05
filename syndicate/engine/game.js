// HEATLINE: orchestration. Fixed 60 Hz physics with render interpolation, Speedbreaker bullet time, chase camera,
// pursuit / race / free-roam state, HUD data, audio, adaptive resolution and the API the React host drives.
import * as THREE from "three";
import { clamp, lerp, TAU, wrapPi, smooth, Bus, rng } from "./util";
import { buildNetwork } from "./roads";
import { makeMaterials, buildCity } from "./city";
import { Weather } from "./weather";
import { makeComposer, Particles, Skids } from "./fx";
import { Audio } from "./audio";
import { PhysicsWorld, Vehicle } from "./physics";
import { loadWorldArt, loadCars, loadCar, modelFor, POLICE_MODELS, TRAFFIC_MODELS } from "./art";
import { buildHeroCar, poseHero, applyLivery, detachPanel, repairAll, PROFILES } from "./vehicles";
import { Traffic } from "./traffic";
import { PursuitBreakers } from "./breakers";
import { PursuitDirector, AIRacer } from "./ai";
import { RaceManager, EVENTS, RoutePath } from "./modes";
import { Hud } from "./hud";
import { RIVALS, rivalByRank, specFor, progress } from "./ladder";
import { writeSave, totalScore } from "./save";

const STEP = 1 / 60;
const QUALITY = {
  low: { aniso: 4, rain: 250, bloom: 0.22, dpr: 0.75, traffic: 16, label: "Low", texCap: 1024, libTier: "md", libHi: false, treeN: 0.5, trafficModels: 10 },
  med: { aniso: 8, rain: 500, bloom: 0.3, dpr: 1.0, traffic: 26, label: "Medium", texCap: 2048, libTier: "md", libHi: true, treeN: 0.8, trafficModels: 14 },
  high: { aniso: 16, rain: 800, bloom: 0.34, dpr: 1.5, traffic: 34, label: "High", texCap: 2048, libTier: "md", libHi: true, treeN: 1, trafficModels: 18 },
};
const BODY = (id) => PROFILES[id] || PROFILES.gt;
export class Game {
  constructor(host, opts) {
    this.host = host; this.opts = opts; this.save = opts.save; this.bus = new Bus(); this.keys = {}; this.mode = "loading"; this.paused = false; this.ts = 1; this.tsT = 1; this.acc = 0; this.last = 0; this.time = 0; this.dead = false;
    this.sb = 0; this.sbOn = 0; this.rac = []; this.debris = []; this.fps = 60; this.ft = 16; this.slow = 0; this.shiftFlash = 0; this.hitFlash = 0; this.camYaw = 0; this.camMode = this.save.settings.cam || 0; this.dprNow = 1; this.frames = 0; this.hitches = []; this.msg = null; this.drift = 0; this.lastRepair = 0; this.nmCool = 0;
    this.pad = null; this.steerIn = 0; this.spawnPt = null; this.doneRace = null;
  }
  get q() { const s = this.save.settings.quality; return QUALITY[s === "auto" ? this.autoQ || "med" : s] || QUALITY.med; }
  async init(progress = () => {}) {
    const wait = () => new Promise((r) => setTimeout(r, 0)), P = async (n, t) => { progress(n, t); await wait(); };
    const q = this.q, host = this.host; await P(0.05, "Setting up renderer");
    const R = (this.renderer = new THREE.WebGLRenderer({ antialias: false, powerPreference: "high-performance", stencil: false }));
    this.dprMax = Math.min(window.devicePixelRatio || 1, q.dpr); this.dprNow = this.dprMax; R.setPixelRatio(this.dprNow); R.setClearColor(0x000000); host.appendChild(R.domElement); R.domElement.style.cssText = "position:absolute;inset:0;width:100%;height:100%;display:block";
    this.hudCv = document.createElement("canvas"); this.hudCv.style.cssText = "position:absolute;inset:0;pointer-events:none"; host.appendChild(this.hudCv);
    const S = (this.scene = new THREE.Scene()); this.camera = new THREE.PerspectiveCamera(65, 1.6, 0.4, 6500);
    await P(0.15, "Mapping New Veridian"); this.net = buildNetwork(); this.net.findJunctions();
    await P(0.2, "Loading real buildings, trees and props"); await loadWorldArt(q, (f) => progress(0.2 + 0.1 * f, "Loading real buildings, trees and props"));
    await P(0.3, "Raising the skyline"); this.mats = makeMaterials(q); const city = (this.city = buildCity(this.net, q, this.mats)); S.add(city.root); this.info = city.info;
    await P(0.5, "Painting the sky"); this.weather = new Weather(S, R, this.mats, q); this.weather.setMode(this.save.settings.weather || "clear", true);
    this.world = new PhysicsWorld(this.net, city.solids); this.world.onEvent = (e) => this.onWorldEvent(e); this.fx = new Particles(S, q.rain ? 700 : 400); this.skids = new Skids(S); this.audio = new Audio(); this.audio.vol = this.save.settings.vol ?? 0.8; this.audio.muted = !!this.save.settings.mute;
    await P(0.55, "Loading cars"); { const sv0 = this.save, b0 = sv0.garage.car, bid = b0.split(":")[0], rk0 = +b0.split(":")[1] || 0; await loadCars([modelFor(bid, rk0 ? 15 - rk0 : 0), ...Object.values(POLICE_MODELS).map((x) => x[0]), ...Object.values(TRAFFIC_MODELS).flat().slice(0, q.trafficModels || 14)], (f) => progress(0.55 + 0.08 * f, "Loading cars")); }
    await P(0.62, "Building cars"); this.buildPlayer();
    this.traffic = new Traffic(S, this.world, this.net, q.traffic); this.breakers = new PursuitBreakers(S, this.net, city.solids, this.fx, this.audio);
    this.hud = new Hud(this.hudCv, this.net, this.info);
    this.director = new PursuitDirector({ scene: S, world: this.world, net: this.net, info: this.info, solids: city.solids, audio: this.audio, fx: this.fx, hooks: this.hooks() });
    this.races = new RaceManager({ scene: S, net: this.net, info: this.info, solids: city.solids });
    await P(0.8, "Setting up post-processing"); this.fxc = makeComposer(R, S, this.camera, q); this.resize();
    // spawn at the safehouse: a road in the Financial Core
    const sp = this.net.nearest(-250, -1100, 200); const p = sp.p; this.spawnPt = { x: p.x, z: p.z, y: p.y, h: Math.atan2(p.tx, p.tz) }; this.placePlayer(this.spawnPt);
    await P(0.9, "Compiling shaders"); try { this.traffic.update(0.016, this.player, null); this.traffic.render(1); R.compile(S, this.camera); this.fxc.comp.render(0.01); } catch (e) {}
    this.attach(); await P(1, "Ready"); this.mode = "menu"; this.camYaw = 0.6; this.last = performance.now(); this.raf = requestAnimationFrame((t) => this.frame(t));
  }
  hooks() {
    const g = this, H = () => g.hud, rad = (t, w) => { H().radio(t, w); g.audio.radio(); };
    return {
      stat: (k, n) => { const st = g.save.stats; st[k] = (st[k] || 0) + n; },
      onStart: (why) => { H().toast("PURSUIT", "bad", 2400, true); H().toast(why, "heat", 2400); rad("All units, suspect fleeing. " + why + ".", "DISPATCH"); g.audio.bad(); },
      onHeat: (h) => { if (h > 1) { H().toast("HEAT " + h, "heat", 2400, true); rad(["", "", "Interceptors rolling. Heat two.", "Heavy units inbound. Authorised to ram.", "Federal units and air support, scrambling.", "Tactical teams deployed. Take them off the road."][h], "DISPATCH"); } },
      onBounty: (n, why) => { if (n >= 100) H().toast(why + "  +" + Math.round(n), "cash", 1600); },
      onWreck: () => { H().toast("COP CAR WRECKED", "good", 1800); g.sb = Math.min(1, g.sb + 0.15); },
      onRoadblock: () => rad("Roadblock set ahead. Hold the line.", "DISPATCH"), onSpikes: () => rad("Spike strip deployed up ahead.", "DISPATCH"), onHeli: () => rad("Air support is on station. Eyes on target.", "AIR-1"),
      onEvadeStart: () => { H().toast("EVADING", "heat", 1800); rad("Lost visual. Widen the search.", "DISPATCH"); },
      onSpotted: () => { H().toast("SPOTTED", "bad", 1400); rad("Visual re-established!", "DISPATCH"); },
      onEvade: (r) => g.pursuitWon(r),
      onBusted: (r) => g.busted(r),
    };
  }
  buildPlayer() {
    const sv = this.save, body = sv.garage.car, bodyId = body.split(":")[0], lv = { ...(sv.garage.liveryBy && sv.garage.liveryBy[body] || sv.garage.livery) }; this.bodyId = bodyId;
    if (this.heroApi) { this.scene.remove(this.heroApi.group); }
    const rk = +body.split(":")[1] || 0; this.heroApi = buildHeroCar({ body: bodyId, model: modelFor(bodyId, rk ? 15 - rk : 0), ...lv }); this.scene.add(this.heroApi.group); this.heroApi.group.traverse((o) => { o.frustumCulled = false; });
    const P = BODY(bodyId); if (!this.player) { this.player = new Vehicle({ team: "player", kind: "hero", len: P.len, wid: P.wid, spec: specFor(sv, bodyId) }); this.world.add(this.player); } else { this.player.spec = { ...this.player.spec, ...specFor(sv, bodyId) }; this.player.mass = this.player.spec.mass; this.player.len = P.len; this.player.wid = P.wid; }
  }
  async prepRace(rank) { const ranks = [rank, Math.min(15, rank + 1), Math.max(1, rank - 1)]; const files = ranks.map((r) => { const rv = rivalByRank(r) || RIVALS[0]; return modelFor(rv.body, 15 - rv.rank); }); try { await Promise.race([loadCars(files), new Promise((r) => setTimeout(r, 9000))]); } catch (e) {} }
  async ensureCar(id) { const [b, r] = id.split(":"); await loadCar(modelFor(b, r ? 15 - +r : 0)); }
  refreshCar() { this.buildPlayer(); this.player.dmg = 0; this.player.nos = 100; }
  placePlayer(pt) { const v = this.player; v.place(pt.x, pt.z, pt.h, pt.y); v.dmg = 0; v.wreck = false; v.disabled = 0; v.tire = 0; v.ghost = 0; v.parked = false; v.vx = v.vz = 0; v.gear = 1; this.camYaw = pt.h; repairAll(this.heroApi); this.hud && (this.hud.toasts.length = 0); this.snapCam = true; }
  resetToRoad() { const v = this.player, q = this.net.nearest(v.x, v.z, 90); if (!q) return this.placePlayer(this.spawnPt); const p = q.p, fwd = v.fwdSpeed >= 0 ? 1 : -1, h = Math.atan2(p.tx, p.tz), hf = Math.abs(wrapPi(v.h - h)) < Math.PI / 2 ? h : h + Math.PI; this.placePlayer({ x: p.x + p.nx * 2, z: p.z + p.nz * 2, y: p.y, h: hf }); this.hud.toast("Back on the road", "good", 1200); }
  // ------------------------------------------------------------------------------------------ input
  attach() {
    const kd = (e) => { if (["INPUT", "TEXTAREA", "SELECT"].includes(e.target.tagName)) return; const k = e.code; if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "Space"].includes(k) || ((k === "Tab" || k === "AltLeft") && this.mode !== "menu")) e.preventDefault(); if (e.repeat) return; this.keys[k] = true; this.onKey(k); };
    const ku = (e) => { this.keys[e.code] = false; }; this._kd = kd; this._ku = ku; this._rs = () => this.resize(); this._blur = () => { this.keys = {}; };
    window.addEventListener("keydown", kd); window.addEventListener("keyup", ku); window.addEventListener("resize", this._rs); window.addEventListener("blur", this._blur);
    this._rz = new ResizeObserver(() => this.resize()); this._rz.observe(this.host);
  }
  onKey(k) {
    if (this.mode === "menu") return; this.audio.start && this.audio.start();
    if (k === "Escape" || k === "KeyP") { this.bus.emit("pause"); return; }
    if (k === "KeyC") { this.camMode = (this.camMode + 1) % 3; this.save.settings.cam = this.camMode; this.hud.toast(["Chase camera", "Far camera", "Hood camera"][this.camMode], "good", 900); }
    if (k === "KeyR") { if (this.mode === "roam" || this.mode === "race") this.resetToRoad(); }
    if (k === "KeyM") { this.save.settings.mute = !this.save.settings.mute; this.audio.setMuted(this.save.settings.mute); }
    if (k === "KeyQ" || k === "Tab") this.speedbreaker();
    if (k === "KeyG" && this.mode !== "menu") { const m = ["clear", "overcast", "shower"], n = m[(m.indexOf(this.save.settings.weather) + 1) % 3]; this.setWeather(n); this.hud.toast({ clear: "Golden hour", overcast: "Golden overcast", shower: "Sun shower" }[n], "good", 1200); }
    if (this.mode === "race" && this.race && this.race.ev.type === "drag" && !this.race.done) { if (k === "KeyA" || k === "ArrowLeft") this.race.lane = Math.max(0, this.race.lane - 1); if (k === "KeyD" || k === "ArrowRight") this.race.lane = Math.min(3, this.race.lane + 1); }
    if (k === "KeyV") { this.camMode = 2; this.save.settings.cam = 2; this.hud.toast("Hood camera", "good", 900); }
    if (k === "KeyE") this.player.ctrl.up = true; if (k === "KeyF") this.player.ctrl.down = true;
    if (k === "KeyH") this.debugOn = !this.debugOn;
  }
  speedbreaker() { if (this.mode !== "roam" && this.mode !== "race") return; if (this.sb >= 1 && this.sbOn <= 0) { this.sbOn = 5; this.sb = 1; this.audio.boom && this.audio.tone(90, 0.5, 0.2, "sine", -0.5); this.hud.toast("SPEEDBREAKER", "heat", 1400, true); } }
  readInput(dt) {
    const k = this.keys, c = this.player.ctrl; let thr = (k.KeyW || k.ArrowUp) ? 1 : 0, brk = (k.KeyS || k.ArrowDown) ? 1 : 0, st = ((k.KeyD || k.ArrowRight) ? 1 : 0) - ((k.KeyA || k.ArrowLeft) ? 1 : 0), hand = k.Space ? 1 : 0, nos = (k.ShiftLeft || k.ShiftRight || k.KeyN || k.AltLeft || k.AltRight) ? 1 : 0;
    const gp = (navigator.getGamepads && navigator.getGamepads()[0]); if (gp) { const ax = gp.axes[0] || 0; if (Math.abs(ax) > 0.12) st += ax; thr = Math.max(thr, gp.buttons[7]?.value || 0); brk = Math.max(brk, gp.buttons[6]?.value || 0); if (gp.buttons[1]?.pressed) hand = 1; if (gp.buttons[0]?.pressed) nos = 1; const p5 = !!gp.buttons[5]?.pressed, p3 = !!gp.buttons[3]?.pressed, p9 = !!gp.buttons[9]?.pressed, p2 = !!gp.buttons[2]?.pressed; if (p5 && !this._p5) this.speedbreaker(); if (p3 && !this._p3) this.onKey("KeyC"); if (p9 && !this._p9) this.bus.emit("pause"); if (p2 && !this._p2) this.onKey("KeyR"); this._p5 = p5; this._p3 = p3; this._p9 = p9; this._p2 = p2; }
    const sp = this.player.speed, rate = lerp(9, 5, smooth(10, 60, sp)), tgt = clamp(st, -1, 1); this.steerIn += clamp(tgt - this.steerIn, -dt * rate * (tgt === 0 ? 1.6 : 1), dt * rate * (tgt === 0 ? 1.6 : 1));
    c.throttle = thr; c.brake = brk; c.steer = this.steerIn; c.hand = hand; c.nos = nos;
    const R = this.race; if (this.mode === "race" && R && R.ev.type === "drag" && R.paths && !R.done) { const P = R.paths[R.lane == null ? 1 : R.lane], q = P.at(P.project(this.player.x, this.player.z, R.pS || 0) + 10 + sp * 0.3), ang = wrapPi(Math.atan2(q.x - this.player.x, q.z - this.player.z) - this.player.h); c.steer = clamp(-ang * 1.9 * (1 + 8 / (6 + sp)), -1, 1); }
    if (!this.player.spec.auto) { c.up = c.up || false; c.down = c.down || false; }
  }
  // ------------------------------------------------------------------------------------------ events from the physics world
  onWorldEvent(e) {
    const pl = this.player, fx = this.fx;
    if (e.k === "wall") { const v = e.v; if (v === pl) { this.audio.crash(clamp(e.speed / 22, 0, 1)); this.hitFlash = clamp(e.speed / 30, 0.1, 0.6); fx.sparks(pl.x, pl.y + 0.6, pl.z, pl.vx, pl.vz, 10 + (e.speed | 0)); if (e.speed > 7 && Math.random() < 0.5) this.shed(); pl.dmg = Math.min(100, pl.dmg); if (e.speed > 8) this.cameraShake = Math.max(this.cameraShake || 0, e.speed / 40); } else if (v.team === "cop" || v.team === "rival") fx.sparks(v.x, v.y + 0.6, v.z, v.vx, v.vz, 6); }
    else if (e.k === "car") { const a = e.a, b = e.b, pc = a === pl || b === pl; if (e.speed > 2) { fx.sparks(e.x, (a.y + b.y) / 2 + 0.6, e.z, 0, 0, 6 + (e.speed | 0)); if (pc) { this.audio.crash(clamp(e.speed / 20, 0, 1)); if (e.speed > 6) this.audio.glass(); this.hitFlash = clamp(e.speed / 35, 0.08, 0.5); this.cameraShake = Math.max(this.cameraShake || 0, e.speed / 45); if (e.speed > 6 && Math.random() < 0.6) this.shed(); } } this.director && this.director.onCar(e);
      const o = a === pl ? b : b === pl ? a : null; if (o) { if (o.team === "traffic" && e.speed > 3 && this.director.active) this.director.addBounty(60 + e.speed * 5, "Property damage"); if (o.team === "cop" && this.sbOn > 0) o.dmg = Math.min(100, o.dmg + e.speed * 2.2); if (o.team === "traffic") this.save.stats.infractions += 0; } }
    else if (e.k === "spike") { if (e.v === pl) { this.hud.toast("TIRES SHREDDED", "bad", 2000, true); this.audio.bad(); this.audio.burst("highpass", 3800, 1, 0.3, 0.3); } }
  }
  shed() { const dmg = this.player.dmg, n = dmg > 80 ? ["hood", "bumperF", "doorL", "doorR", "trunk"] : dmg > 45 ? ["bumperF", "doorL", "doorR"] : ["bumperF"]; const name = n[Math.floor(Math.random() * n.length)]; const d = detachPanel(this.heroApi, name, this.scene, this.player, this.debris); if (d) this.audio.glass(); }
  // ------------------------------------------------------------------------------------------ modes
  startRoam(pt) { this.mode = "roam"; this.paused = false; this.hud.toasts.length = 0; this.races.end(); this.director.reset(); this.traffic.count = this.q.traffic; this.audio.start(); if (pt) this.placePlayer(pt); this.save.seen = true; this.hudMsg(null); }
  toMenu() { if (this.mode === "race") this.abortRace(true); this.director.reset(); this.mode = "menu"; this.audio.update({ rpm: 800, thr: 0, boost: 0, skid: 0, speed: 0, nos: false, sirens: [], engineOn: false }, 0.016); }
  hudMsg(m) { this.msg = m; }
  startRace(evId, rivalRank, challenge = true) {
    const ev = EVENTS[evId]; if (!ev) return false; const rival = rivalByRank(rivalRank) || RIVALS[0]; this.cleanupRace(); this.director.reset(); this.breakers.resetAll(); for (const c of this.traffic.cars.slice()) this.traffic.remove(c); this.traffic.count = ev.type === "drag" ? 0 : 8;
    const r = this.races.begin(ev, rival, this.player, this.rac); if (!r) return false; r.challenge = challenge; this.race = r; this.mode = "race"; this.paused = false; this.doneRace = null; this.audio.start(); this.sbOn = 0;
    const setup = [];
    if (r.path) {
      const P = r.path; let starts; if (ev.type === "drag") { const R2 = this.net.byId.strip; const pts = []; for (const p of R2.samples) { if (p.s > 460) break; pts.push({ x: p.x, z: p.z, y: p.y }); } r.paths = [0, 1, 2, 3].map((i) => { const off = [-6.75, -2.25, 2.25, 6.75][i]; return new RoutePath(pts.map((p, k) => { const q = R2.samples[Math.min(k, R2.samples.length - 1)]; return { x: p.x + q.nx * off, z: p.z + q.nz * off, y: p.y }; }), false); }); r.path = r.paths[1]; r.len = r.path.len; r.lane = 1; r.total = r.len; starts = [{ s: 14, lat: 0, p: r.paths[1] }, { s: 14, lat: 0, p: r.paths[2] }]; }
      else { const n = 4; starts = []; for (let i = 0; i < n; i++) starts.push({ s: 6 + Math.floor(i / 2) * 11, lat: i % 2 ? 3.6 : -3.6, p: P }); if (P.closed) starts.forEach((a) => { a.s += 4; }); }
      const opp = ev.type === "drag" ? [rival] : [rival, RIVALS.find((x) => x.rank === Math.min(15, rival.rank + 1)) || RIVALS[0], RIVALS.find((x) => x.rank === Math.max(1, rival.rank - 1)) || RIVALS[0]];
      const pi = ev.type === "drag" ? 0 : 1, grid = starts.slice(); const pg = grid.splice(pi, 1)[0]; const q = (P0) => P0.at(pg.s); const pp = pg.p.at(pg.s); this.player.place(pp.x + pp.nx * pg.lat, pp.z + pp.nz * pg.lat, Math.atan2(pp.tx, pp.tz), pp.y + 0.2); this.player.parked = true; this.player.dmg = 0; this.player.nos = 100; this.player.disabled = 0; this.player.tire = 0; this.camYaw = this.player.h; this.snapCam = true; repairAll(this.heroApi); this.player.gear = 1; this.player.blown = false; this.player.heat = 0; this.player.dragHeat = ev.type === "drag"; if (ev.type === "drag") { this._dragAuto = this.player.spec.auto; this.player.spec.auto = false; this.hud.toast("MANUAL GEARBOX  E up, F down", "heat", 3200); this.spawnCross(r); }
      this.rac = opp.map((rv, i) => { const gs = grid[i], gp = gs.p.at(gs.s); const body = rv.body, Pf = BODY(body), perf = rv.perf; const v = new Vehicle({ team: "rival", kind: "hero", len: Pf.len, wid: Pf.wid, x: gp.x + gp.nx * gs.lat, z: gp.z + gp.nz * gs.lat, y: gp.y + 0.2, h: Math.atan2(gp.tx, gp.tz), spec: { mass: { gt: 1500, wedge: 1380, muscle: 1700 }[body], accel: 0.92 + 0.16 * perf, top: 0.9 + 0.12 * perf, grip: 0.96 + 0.1 * perf, nos: 1, auto: true } }); v.parked = true; this.world.add(v); const api = buildHeroCar({ body, model: modelFor(body, 15 - rv.rank), paint: rv.paint, stripe: { on: i === 0 }, rims: { style: i % 3, color: "#c9ccd2" } }); api.group.traverse((o) => { o.frustumCulled = false; }); this.scene.add(api.group); const ai = new AIRacer(v, gs.p, rv, { s0: gs.s }); ai.api = api; ai.name = rv.name; ai.prog = gs.s; return ai; });
      const vs = this.rac.map((a) => a.v); this.rac.forEach((a) => { a.others = vs; });
    }
    else { // toll / trap: free-roam on the beltway
      const t0 = this.info.tollbooths[0], p = this.net.at(this.net.byId.belt, ev.type === "trap" ? 0 : Math.max(0, t0.s - 520)); this.placePlayer({ x: p.x + p.nx * 4, z: p.z + p.nz * 4, y: p.y + 0.2, h: Math.atan2(p.tx, p.tz) }); this.player.parked = false; this.rac = []; r.t = -2.6;
    }
    this.hud.toast(ev.name, "good", 2600, true); this.hudMsg(null); return true;
  }
  spawnCross(r) {
    this.crossCars = [0.28, 0.4, 0.55, 0.7, 0.84].map((f, i) => { const s = r.len * f, p = r.paths[1].at(s), h = Math.atan2(p.nx, p.nz) * (i % 2 ? 1 : 1) + (i % 2 ? Math.PI : 0); const v = new Vehicle({ team: "traffic", kind: "hero", len: 4.6, wid: 2.0, x: p.x, z: p.z, y: p.y + 0.2, h, spec: { mass: 2400, accel: 1, top: 1, grip: 1, auto: true } }); v.parked = true; this.world.add(v); const m = new THREE.Mesh(new THREE.BoxGeometry(2.0, 1.8, 4.6), new THREE.MeshStandardMaterial({ color: i % 2 ? "#e9ecef" : "#d4a017", roughness: 0.6 })); m.position.y = 0.9; const grp = new THREE.Group(); grp.add(m); this.scene.add(grp); return { v, grp, s, p, dir: i % 2 ? 1 : -1, t: -1 }; });
  }
  updateCross(dt, r) {
    const pl = this.player; for (const c of this.crossCars || []) { const prog = r.pS || 0; if (c.t < 0 && c.s - prog < 120 && c.s - prog > -10) c.t = 0; if (c.t >= 0) c.t += dt; const u = c.t < 0 ? 0 : Math.min(1, c.t / 4.2), lat = (c.dir * (-1) * 11) + c.dir * 22 * u * -1; const px = c.p.x + c.p.nx * (c.t < 0 ? -c.dir * 13 : -c.dir * 13 + c.dir * 26 * u), pz = c.p.z + c.p.nz * (c.t < 0 ? -c.dir * 13 : -c.dir * 13 + c.dir * 26 * u); c.v.x = px; c.v.z = pz; c.v.vx = c.v.vz = 0; c.grp.position.set(px, c.p.y, pz); c.grp.rotation.y = c.v.h; }
  }
  cleanupRace() { for (const c of this.crossCars || []) { this.world.remove(c.v); this.scene.remove(c.grp); } this.crossCars = []; if (this._dragAuto !== undefined) { this.player.spec.auto = this._dragAuto; this._dragAuto = undefined; } this.player.dragHeat = false; this.player.blown = false; this.player.heat = 0; for (const a of this.rac) { this.world.remove(a.v); this.scene.remove(a.api.group); } this.rac = []; this.race = null; }
  abortRace(silent) { this.races.end(); this.cleanupRace(); this.player.parked = false; if (!silent) this.mode = "roam"; this.traffic.count = this.q.traffic; this.doneRace = null; }
  endRace(back = true) { this.races.end(); this.cleanupRace(); this.player.parked = false; this.traffic.count = this.q.traffic; this.mode = back ? "roam" : "menu"; this.doneRace = null; if (back) { this.director.reset(); this.resetToRoad(); } }
  raceFinished(res) {
    const sv = this.save, r = this.race, rival = r.rival; sv.stats.races++; let cash = 0, bounty = 0;
    if (res.win) { if (res.type === "circuit" || res.type === "sprint" || res.type === "drag") sv.stats.raceWins++; cash = Math.round(rival.reward * (r.challenge ? 1 : 0.35)); }
    else cash = Math.round((rival.reward || 10000) * (r.challenge ? 0.05 : 0.04) * (res.type === "toll" || res.type === "trap" ? 3 : 1) * (res.place ? 1 : 1));
    if (res.type === "toll" || res.type === "trap") cash = res.win ? 12000 + (res.type === "trap" ? Math.round(res.avg * 10) : 0) : 1500; sv.cash += cash; const key = r.ev.id; const bestK = res.time || 0; if (res.win && res.time && (!sv.best[key] || res.time < sv.best[key])) { sv.best[key] = res.time; res.record = true; }
    const prog = progress(sv, rival), canBeat = r.challenge && res.win && sv.rival === rival.rank && prog.ready; res.cash = cash; res.beat = canBeat; res.rival = rival; res.challenge = r.challenge;
    if (canBeat) { sv.beaten.push(rival.rank); sv.rival = Math.max(0, rival.rank - 1); sv.wins++; }
    this.player.parked = false; this.doneRace = res; this.persist(); this.bus.emit("raceResult", res); this.audio.good();
  }
  pursuitWon(r) {
    const sv = this.save, bounty = Math.round(r.bounty), cash = Math.round(bounty * 0.3); sv.stats.evaded++; sv.stats.bounty += bounty; sv.bounty = sv.stats.bounty; sv.cash += cash; sv.stats.longestPursuit = Math.max(sv.stats.longestPursuit, r.time); if (r.time < 120) sv.stats.evadeFast++; this.sb = Math.min(1, this.sb + 0.3);
    this.hud.toast("YOU LOST THEM", "good", 3200, true); this.hud.toast("Bounty +" + bounty.toLocaleString() + "   Cash +" + cash.toLocaleString(), "cash", 3200); this.hud.radio("Suspect has escaped. Stand down all units.", "DISPATCH"); this.audio.good(); this.persist(); this.bus.emit("evaded", { bounty, cash, time: r.time, heat: r.maxHeat });
  }
  busted(r) {
    const sv = this.save, fine = Math.min(sv.cash, Math.round(1500 + r.bounty * 0.12)); sv.cash -= fine; sv.stats.busts++; sv.stats.infractions++; sv.stats.strikes++; sv.stats.costToState += Math.round(this.player.dmg * 80);
    let impounded = false, usedJail = false; if (sv.stats.strikes >= 3) { if (sv.passes.impound > 0) { sv.passes.impound--; } else { impounded = true; const owned = sv.garage.owned; if (owned.length > 1) { const lost = sv.garage.car; sv.garage.owned = owned.filter((x) => x !== lost); sv.garage.car = sv.garage.owned[0]; } } sv.stats.strikes = 0; }
    else if (sv.passes.jail > 0 && sv.stats.strikes >= 2 && false) { usedJail = true; }
    this.mode = "busted"; this.audio.bad(); this.persist(); this.bus.emit("busted", { fine, time: r.time, bounty: r.bounty, strikes: sv.stats.strikes, impounded, heat: r.heat });
  }
  afterBusted() { this.director.reset(); this.refreshCar(); this.mode = "roam"; this.traffic.count = this.q.traffic; this.placePlayer(this.spawnPt); }
  persist() { this.save.bounty = this.save.stats.bounty; writeSave(this.save); this.opts.onSave && this.opts.onSave(); }
  // ------------------------------------------------------------------------------------------ frame loop
  frame(now) {
    if (this.dead) return; this.raf = requestAnimationFrame((t) => this.frame(t));
    let dt = Math.min(0.1, (now - this.last) / 1000); this.last = now; if (dt <= 0) return; this.ft += (dt * 1000 - this.ft) * 0.06; this.frames++; this.hitches.push(dt); if (this.hitches.length > 600) this.hitches.shift(); this.adapt(dt);
    const run = !this.paused && (this.mode === "roam" || this.mode === "race");
    if (this.sbOn > 0 && run) { this.sbOn -= dt; if (this.sbOn <= 0) { this.sbOn = 0; this.sb = 0; } }
    const tsT = this.sbOn > 0 ? 0.35 : 1; this.ts += (tsT - this.ts) * Math.min(1, dt * (tsT < this.ts ? 10 : 4));
    if (run) { this.acc += dt * this.ts; let n = 0; while (this.acc >= STEP && n < 6) { this.tick(STEP); this.acc -= STEP; n++; } if (n === 6) this.acc = 0; }
    this.render(dt, run ? this.acc / STEP : 1, run);
  }
  adapt(dt) { this.adT = (this.adT || 0) + dt; if (this.adT < 1.6) return; this.adT = 0; let ch = 0; if (this.ft > 22 && this.dprNow > 0.55) { this.dprNow = Math.max(0.55, this.dprNow - 0.1); ch = 1; } else if (this.ft < 11.5 && this.dprNow < this.dprMax) { this.dprNow = Math.min(this.dprMax, this.dprNow + 0.05); ch = 1; } if (ch) { this.renderer.setPixelRatio(this.dprNow); this.fxc.comp.setPixelRatio(this.dprNow); this.resize(); } }
  resize() { if (!this.renderer) return; const w = this.host.clientWidth || 800, h = this.host.clientHeight || 500; this.renderer.setSize(w, h, false); this.camera.aspect = w / h; this.camera.updateProjectionMatrix(); this.fxc.resize(w, h); this.hud.resize(w, h, Math.min(2, window.devicePixelRatio || 1)); }
  tick(dt) {
    this.time += dt; const pl = this.player, r = this.race, W = this.world, g = this;
    pl.ctrl.up = pl.ctrl.up && !pl.spec.auto ? pl.ctrl.up : false; this.readInput(dt); pl.massMul = this.sbOn > 0 ? 2.2 : 1; pl.gripMul = this.sbOn > 0 ? 1.1 : 1;
    if (this.mode === "race" && r) {
      if (!r.go) { pl.parked = true; } const hooks = {
        onGo: () => { pl.parked = false; for (const a of g.rac) a.v.parked = false; g.audio.chirp(1600); g.hud.toast("GO", "good", 700, true); },
        onLap: (n, t) => g.hud.toast("LAP " + n, "good", 1600, true), onGate: (n, b) => { g.hud.toast("GATE " + n + "  +" + b + "s", "cash", 1500); g.audio.good(); }, onTrap: (k) => { g.hud.toast(Math.round(k) + " km/h", k > 200 ? "good" : "heat", 1700, true); g.audio.tick(1400); },
        onFinish: (res) => g.raceFinished(res) };
      this.races.update(dt, pl, this.rac, hooks); if (r.ev.type === "drag") { this.updateCross(dt, r); if (pl.blown && !r.done) { if (!r.blownT) this.hud.toast("ENGINE BLOWN", "bad", 2600, true); r.blownT = (r.blownT || 0) + dt; if (r.blownT > 3.5) { r.place = Math.max(2, r.place); this.races.finish(r, this.rac, hooks); } } } for (const a of this.rac) a.update(dt, r.prog || 0, r.total, r.go);
      if (r.done && !r.finishAt) { r.finishAt = this.time; }
      if (r.done) { for (const a of this.rac) { if (!a.finished) a.finished = true; } pl.ctrl.throttle = 0; pl.ctrl.brake = 0.4; pl.ctrl.nos = 0; pl.ctrl.steer *= 0.5; }
    }
    if (this.mode === "roam" || this.mode === "race") {
      this.traffic.update(dt, pl, { nearMiss: (c, d) => { if (this.nmCool > 0) return; this.nmCool = 0.35; this.save.stats.nearMisses++; this.player.nos = Math.min(100, this.player.nos + 8); this.sb = Math.min(1, this.sb + 0.05); this.hud.toast("NEAR MISS", "good", 1100); this.director.addBounty(120, "Near miss"); } });
      this.nmCool -= dt; this.director.update(dt, pl, this.time, { noPatrol: this.mode === "race", noCops: this.mode === "race" });
      this.breakers.update(dt, pl, this.director.cops, { onBreaker: (b, n) => { g.save.stats.breakers++; g.sb = Math.min(1, g.sb + 0.25); g.hud.toast("PURSUIT BREAKER", "heat", 2400, true); g.hud.toast(b.name + " down" + (n ? ", " + n + " cop" + (n > 1 ? "s" : "") + " out" : ""), "good", 2400); g.director.addBounty(1500 + n * 700, "Pursuit breaker"); } }, this.mode === "roam" && this.director.active);
    }
    W.wet = this.weather.cur ? this.weather.cur.wet || 0 : 0; W.step(dt);
    // player events
    for (const e of pl.ev) { if (e.k === "shift") { this.audio.shift(); this.shiftFlash = 0.25; this.shiftQ = e.q || null; this.shiftQT = 1.2; if (e.perfect) { this.perfectT = 0.8; this.sb = Math.min(1, this.sb + 0.012); } } else if (e.k === "bov") this.audio.bov(); else if (e.k === "land") { if (e.v > 4) { pl.nos = Math.min(100, pl.nos + 12); this.hud.toast("LANDING  +12 NITROUS", "good", 1300); } this.audio.crash(0.2); this.fx.dust(pl.x, pl.y, pl.z, 10); } }
    for (const v of W.vehicles) v.ev.length = 0;
    // drift, stats, radar, repair
    const st = this.save.stats; st.distance += pl.speed * dt; if (pl.speed * 3.6 > st.topSpeed) st.topSpeed = pl.speed * 3.6;
    if (pl.drifting && pl.ground) { this.drift += pl.speed * dt; this.sb = Math.min(1, this.sb + pl.speed * dt * 0.00009); if (this.director.active) this.director.addBounty(pl.speed * dt * 0.8, "Drift"); } else if (this.drift > 0 && pl.driftT <= 0.01) { if (this.drift > 80) { st.drift += this.drift; this.hud.toast("DRIFT  " + Math.round(this.drift) + " m", "good", 1400); } this.drift = 0; }
    if (this.mode === "roam") {
      for (const gx of this.info.speedGantries) { gx.cd = (gx.cd || 0) - dt; if (gx.cd > 0) continue; if (Math.abs(gx.x - pl.x) < 13 && Math.abs(gx.z - pl.z) < 13 && Math.abs(gx.y - pl.y) < 8 && pl.speed > 20) { gx.cd = 8; const k = pl.speed * 3.6; this.hud.toast("SPEED TRAP  " + Math.round(k) + " km/h", k > st.radarMax ? "good" : "heat", 1900, true); if (k > st.radarMax) st.radarMax = k; this.audio.tick(1300); this.sb = Math.min(1, this.sb + 0.05); if (this.director.active) this.director.addBounty(300 + k, "Speed trap"); } }
      if (!this.director.active) for (const h of this.info.hide) { if ((h.kind === "Gas station" || h.kind === "Parking garage") && pl.dmg > 0 && Math.hypot(pl.x - h.x, pl.z - h.z) < h.r) { pl.dmg = Math.max(0, pl.dmg - 22 * dt); if (pl.dmg <= 0.5) { pl.dmg = 0; repairAll(this.heroApi); } if (this.time - this.lastRepair > 3) { this.lastRepair = this.time; this.hud.toast("Repairing...", "good", 1500); } } }
    }
    if (pl.dmg >= 100 && this.mode !== "busted" && !(this.director.active && this.director.state !== "COOLDOWN")) { pl.disabled = 2.6; pl.dmg = 62; this.hud.toast("WRECKED", "bad", 1800, true); }
    if (pl.y < -25) this.resetToRoad();
    this.cameraShake = (this.cameraShake || 0) * Math.pow(0.02, dt);
  }
  shiftTimers(dt) { this.shiftQT = Math.max(0, (this.shiftQT || 0) - dt); this.shiftFlash = Math.max(0, this.shiftFlash - dt); this.perfectT = Math.max(0, (this.perfectT || 0) - dt); }
  // ------------------------------------------------------------------------------------------ render
  render(dt, alpha, run) {
    const pl = this.player, cam = this.camera, A = this.heroApi; this.shiftTimers(dt); pl.pose(run ? alpha : 1); pl.latG = clamp(pl.yr * pl.fwdSpeed / 9.81, -1.5, 1.5);
    poseHero(A, pl, dt); A.group.visible = !(this.camMode === 2 && (this.mode === "roam" || this.mode === "race"));
    const racing = this.mode === "race" || this.mode === "roam" || this.mode === "busted";
    for (const a of this.rac) { a.v.pose(alpha); poseHero(a.api, a.v, dt); }
    if ((this.frames & 7) === 0) this.city.updateLod(pl.x, pl.z); this.director.root.visible = racing; if (racing) { this.traffic.render(alpha); this.director.render(alpha, this.time); } else for (const k in this.traffic.inst) this.traffic.inst[k].count = 0;
    if (this.mode === "menu") this.menuCam(dt, pl); else this.chaseCam(dt, pl);
    this.weather.update(dt, cam, pl.speed); this.fx.update(dt); this.emitFx(dt, pl, run); this.updateDebris(dt);
    const U = this.fxc.grade.uniforms; this.focus = (this.focus || 0) + ((this.sbOn > 0 ? 1 : 0) - (this.focus || 0)) * Math.min(1, dt * 5); this.nosK = (this.nosK || 0) + ((pl.nosOn ? 1 : 0) - (this.nosK || 0)) * Math.min(1, dt * 6);
    U.speed.value = clamp(pl.speed / 95, 0, 1.15) * (this.mode === "menu" ? 0 : 1); U.nos.value = this.nosK; U.focus.value = this.focus; U.wet.value = this.weather.cur ? this.weather.cur.wet || 0 : 0; U.flash.value = Math.max(0, U.flash.value - dt * 3); if (this.hitFlash > 0.05) { U.flash.value = Math.min(0.5, this.hitFlash); } U.t.value = this.time;
    if (this.mode === "roam" || this.mode === "race") this.audio.update({ rpm: pl.rpm, thr: pl.ctrl.throttle, boost: pl.boost, skid: pl.skid * (pl.ground ? 1 : 0), speed: pl.speed, nos: pl.nosOn, wet: U.wet.value, rain: this.weather.mode === "shower" ? 1 : 0, sirens: this.director.sirens(pl), heli: this.director.heliInfo(pl), engineOn: !this.paused }, dt);
    const S = this.hudState(pl); this.hitFlash = 0; this.hud.draw(S, dt); this.fxc.comp.render(dt);
  }
  menuCam(dt, pl) {
    const gar = this.menuView === "garage"; this.menuA = (this.menuA || 0.6) + dt * (gar ? 0.28 : 0.13); const cam = this.camera, a = this.menuA, D = gar ? 11.5 : 8.6, wide = (cam.aspect || 1.6) > 1.3, K = gar || !wide ? 0 : 2.5;
    cam.position.set(pl.rx + Math.sin(a) * D, pl.ry + (gar ? 1.35 : 1.9), pl.rz + Math.cos(a) * D); cam.lookAt(pl.rx - Math.cos(a) * K, pl.ry + 0.62, pl.rz + Math.sin(a) * K); cam.fov += ((gar ? 34 : 36) - cam.fov) * Math.min(1, dt * 3); cam.updateProjectionMatrix();
  }
  chaseCam(dt, pl) {
    const cam = this.camera, sp = pl.speed, vy = sp > 6 && pl.fwdSpeed > -1 ? Math.atan2(pl.vx, pl.vz) : pl.rh, tgt = pl.rh + wrapPi(vy - pl.rh) * 0.5 * smooth(6, 24, sp);
    if (this.snapCam) { this.camYaw = tgt; this.snapCam = false; this.camY = null; } this.camYaw += wrapPi(tgt - this.camYaw) * Math.min(1, dt * (sp < 4 ? 1.0 : 5.5));
    const m = this.camMode, yaw = m === 2 ? pl.rh : this.camYaw, D = [6.3, 9.6, 0][m] + sp * 0.013 + (pl.nosOn ? 0.9 : 0), Hh = [1.85, 2.9, 1.2][m] + sp * 0.002;
    let bx, bz, by; if (m === 2) { bx = pl.rx + Math.sin(pl.rh) * 0.5; bz = pl.rz + Math.cos(pl.rh) * 0.5; by = pl.ry + Hh; } else { bx = pl.rx - Math.sin(yaw) * D; bz = pl.rz - Math.cos(yaw) * D; by = pl.ry + Hh; const gy = this.net.surfaceAt(bx, bz, pl.ry + 3).y + 0.85; if (this.camY == null) this.camY = Math.max(by, gy); this.camY += (by - this.camY) * Math.min(1, dt * 7); by = Math.max(this.camY, gy); }
    const sh = (this.cameraShake || 0) * 0.25 + clamp((sp - 70) / 40, 0, 1) * 0.015 + (pl.nosOn ? 0.03 : 0); cam.position.set(bx + (Math.random() - 0.5) * sh, by + (Math.random() - 0.5) * sh, bz + (Math.random() - 0.5) * sh);
    const look = m === 2 ? 30 : 7, ly = m === 2 ? pl.ry + 1.2 : pl.ry + 1.15 + (this.camY != null ? 0 : 0); cam.lookAt(pl.rx + Math.sin(yaw) * look, ly - (m === 2 ? 0.2 : 0), pl.rz + Math.cos(yaw) * look);
    if (m === 2) cam.rotateZ(-pl.roll * 0.4); const fov = 64 + 22 * Math.min(1, sp / 88.9) + (pl.nosOn ? 10 : 0) - (this.sbOn > 0 ? 5 : 0) + (m === 2 ? 6 : 0); cam.fov += (fov - cam.fov) * Math.min(1, dt * 3); cam.updateProjectionMatrix();
  }
  emitFx(dt, pl, run) {
    if (!run) return; const wp = pl.wheelPts(), fx = Math.sin(pl.h), fz = Math.cos(pl.h), wet = this.weather.cur ? this.weather.cur.wet || 0 : 0;
    if (pl.skid > 0.3 && pl.ground) { for (const i of [2, 3]) { this.skids.add("pl" + i, wp[i][0], pl.y + 0.03, wp[i][1], fx, fz, 0.26); if (Math.random() < 0.5) this.fx.smoke(wp[i][0], pl.y, wp[i][1], pl.vx, pl.vz, 1); } } else { this.skids.break("pl2"); this.skids.break("pl3"); }
    if (wet > 0.3 && pl.speed > 18 && pl.ground && Math.random() < 0.7) { this.fx.spray(wp[2][0], pl.y, wp[2][1], pl.vx, pl.vz); this.fx.spray(wp[3][0], pl.y, wp[3][1], pl.vx, pl.vz); }
    if (pl.dmg > 60 && Math.random() < 0.5) this.fx.smoke(pl.x + fx * 1.8, pl.y + 0.9, pl.z + fz * 1.8, pl.vx * 0.5, pl.vz * 0.5, 1);
    if (pl.nosOn) { for (const s of [-0.5, 0.5]) this.fx.flame(pl.x - fx * 2.5 - fz * s, pl.y + 0.4, pl.z - fz * 2.5 + fx * s, -fx * 8, 0.3, -fz * 8); }
    for (const a of this.rac) { const v = a.v; if (v.skid > 0.4 && Math.random() < 0.4) this.fx.smoke(v.x - Math.sin(v.h) * 1.6, v.y, v.z - Math.cos(v.h) * 1.6, v.vx, v.vz, 1); }
  }
  updateDebris(dt) { for (let i = this.debris.length - 1; i >= 0; i--) { const d = this.debris[i]; d.life -= dt; d.vy -= 22 * dt; d.m.position.x += d.vx * dt; d.m.position.y += d.vy * dt; d.m.position.z += d.vz * dt; d.m.rotation.x += d.wx * dt; d.m.rotation.y += d.wy * dt; d.m.rotation.z += d.wz * dt; const gy = this.net.surfaceAt(d.m.position.x, d.m.position.z, d.m.position.y + 1).y + 0.2; if (d.m.position.y < gy) { d.m.position.y = gy; d.vy = Math.abs(d.vy) * 0.25; d.vx *= 0.6; d.vz *= 0.6; d.wx *= 0.5; d.wy *= 0.5; d.wz *= 0.5; } if (d.life <= 0) { this.scene.remove(d.m); this.debris.splice(i, 1); } } }
  hudState(pl) {
    const D = this.director, r = this.race, mode = this.mode, S = { hud: (mode === "roam" || mode === "race" || mode === "busted") && this.save.settings.hud !== false, speed: pl.speed * 3.6, unit: this.save.settings.unit, rpm: pl.rpm, gear: pl.fwdSpeed < -0.5 ? 0 : pl.gear, nos: pl.nos, nosOn: pl.nosOn, sb: this.sb, sbOn: this.sbOn > 0, shiftFlash: this.shiftFlash > 0, perfect: this.perfectT > 0, shiftQ: this.shiftQT > 0 ? this.shiftQ : null, temp: this.race && this.race.ev.type === "drag" ? pl.heat : -1, lane: this.race && this.race.ev.type === "drag" ? this.race.lane : -1, bounty: this.save.stats.bounty, dmg: pl.dmg, hitFlash: this.hitFlash, speedBreak: 1 - this.ts, pl: { x: pl.rx, z: pl.rz, h: pl.rh }, district: pl.road && pl.road.name, flare: this.weather.sunScreen(this.camera), msg: this.msg, unit_: 0 };
    if (D.active || D.state === "COOLDOWN") S.pursuit = { state: D.state, heat: D.heat, bounty: D.bounty, time: D.timeInPursuit, cool: D.cool, hidden: D.hidden }; else S.pursuit = { state: "FREE_ROAM" };
    S.cops = D.cops.filter((c) => !c.dead && !c.patrol && !c.block).map((c) => ({ x: c.v.x, z: c.v.z })); S.heli = D.heli; S.breakers = D.active ? this.breakers.list : null; S.racers = this.rac.map((a) => ({ x: a.v.x, z: a.v.z }));
    if (r && mode === "race") { S.route = r.path; S.cps = r.cps ? r.cps.slice(r.cp, r.cp + 2) : null; S.race = { t: r.t, type: r.type, place: r.place, count: this.rac.length + 1, time: r.time, lap: r.lap, laps: r.laps, len: r.len, pS: r.pS, wrong: r.wrong, finished: r.done, win: r.win, remain: r.remain, cp: r.cp, cpTotal: r.cps ? r.cps.length : 0, avg: r.speeds && r.speeds.length ? r.score / r.speeds.length : 0 }; }
    if (this.debugOn) { const h = [...this.hitches].sort((a, b) => a - b), med = h[h.length >> 1] || 0.016, bad = this.hitches.filter((x) => x > med * 1.6).length; S.debug = `${Math.round(1000 / this.ft)} fps  ${this.ft.toFixed(1)} ms  dpr ${this.dprNow.toFixed(2)}\nhitches ${bad}/${this.hitches.length}  draws ${this.renderer.info.render.calls}\ntris ${(this.renderer.info.render.triangles / 1000) | 0}k  cars ${this.world.vehicles.length}`; }
    return S;
  }
  setWeather(m) { this.weather.setMode(m); this.save.settings.weather = m; }
  setVolume(v) { this.save.settings.vol = v; this.audio.vol = v; if (this.audio.master && !this.audio.muted) this.audio.master.gain.value = v; }
  dispose() { this.dead = true; cancelAnimationFrame(this.raf); window.removeEventListener("keydown", this._kd); window.removeEventListener("keyup", this._ku); window.removeEventListener("resize", this._rs); window.removeEventListener("blur", this._blur); this._rz && this._rz.disconnect(); try { this.audio.ctx && this.audio.ctx.close(); } catch (e) {} try { this.renderer.dispose(); this.renderer.forceContextLoss(); } catch (e) {} this.host.innerHTML = ""; }
}
