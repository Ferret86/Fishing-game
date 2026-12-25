/** Everything is synthesised at runtime: waves, gulls, footsteps, tackle, and a small generative ukulele tune. */
const N = (m) => 440 * 2 ** ((m - 69) / 12);
export class Sound {
  constructor(vol) { this.vol = vol; this.on = false; }
  start() {
    if (this.on) { this.c.resume?.(); return; } const C = window.AudioContext || window.webkitAudioContext; if (!C) return; const c = (this.c = new C()); this.on = true;
    this.master = c.createDynamicsCompressor(); this.master.connect(c.destination); this.sfx = c.createGain(); this.mus = c.createGain(); this.sfx.connect(this.master);
    const dl = c.createDelay(1), fb = c.createGain(), wet = c.createGain(); dl.delayTime.value = .27; fb.gain.value = .28; wet.gain.value = .25; this.mus.connect(this.master); this.mus.connect(dl); dl.connect(fb); fb.connect(dl); dl.connect(wet); wet.connect(this.master);
    const len = c.sampleRate * 4, b = (this.noise = c.createBuffer(1, len, c.sampleRate)), d = b.getChannelData(0); let p = 0; for (let i = 0; i < len; i++) { const w = Math.random() * 2 - 1; p = p * .97 + w * .03; d[i] = p * 6 * .5 + w * .12; }
    const sea = (f, g, r) => { const s = c.createBufferSource(); s.buffer = b; s.loop = true; const q = c.createBiquadFilter(); q.type = 'lowpass'; q.frequency.value = f; const a = c.createGain(); a.gain.value = g; const l = c.createOscillator(), la = c.createGain(); l.frequency.value = r; la.gain.value = g * .6; l.connect(la); la.connect(a.gain); s.connect(q); q.connect(a); a.connect(this.sfx); s.start(0, Math.random() * 3); l.start(); return { a, q }; };
    this.sea = sea(620, .10, .11); this.lap = sea(1500, .025, .23); this.eng = this.engine(); this.reel = null; this.setVol(); this.next = c.currentTime + .6; this.bar = 0; this.seq = setInterval(() => this.schedule(), 120); this.gullT = 3;
  }
  setVol() { if (!this.on) return; const g = (p, v) => p.gain.setTargetAtTime(v, this.c.currentTime, .1); g(this.sfx, this.vol.sfx); g(this.mus, this.vol.music * .5); }
  engine() { const c = this.c, o = c.createOscillator(), o2 = c.createOscillator(), g = c.createGain(), f = c.createBiquadFilter(); o.type = 'sawtooth'; o2.type = 'square'; o.frequency.value = 38; o2.frequency.value = 19.3; f.type = 'lowpass'; f.frequency.value = 180; g.gain.value = 0; o.connect(f); o2.connect(f); f.connect(g); g.connect(this.sfx); o.start(); o2.start(); return { o, o2, g, f }; }
  setEngine(v) { if (!this.on) return; const n = this.c.currentTime, e = this.eng; e.g.gain.setTargetAtTime(v > 0 ? .05 + v * .09 : 0, n, .2); e.o.frequency.setTargetAtTime(34 + v * 34, n, .25); e.o2.frequency.setTargetAtTime(17 + v * 17, n, .25); e.f.frequency.setTargetAtTime(150 + v * 260, n, .2); }
  tone(f, d, { type = 'sine', g = .2, to = f, a = .005, at = 0, out = this.sfx } = {}) { if (!this.on) return; const c = this.c, n = c.currentTime + at, o = c.createOscillator(), v = c.createGain(); o.type = type; o.frequency.setValueAtTime(f, n); o.frequency.exponentialRampToValueAtTime(Math.max(20, to), n + d); v.gain.setValueAtTime(0, n); v.gain.linearRampToValueAtTime(g, n + a); v.gain.exponentialRampToValueAtTime(.0001, n + d); o.connect(v); v.connect(out); o.start(n); o.stop(n + d + .05); }
  hiss(d, { f = 1200, q = 1, g = .3, to = f, type = 'bandpass', at = 0, a = .004 } = {}) { if (!this.on) return; const c = this.c, n = c.currentTime + at, s = c.createBufferSource(), b = c.createBiquadFilter(), v = c.createGain(); s.buffer = this.noise; b.type = type; b.Q.value = q; b.frequency.setValueAtTime(f, n); b.frequency.exponentialRampToValueAtTime(to, n + d); v.gain.setValueAtTime(0, n); v.gain.linearRampToValueAtTime(g, n + a); v.gain.exponentialRampToValueAtTime(.0001, n + d); s.connect(b); b.connect(v); v.connect(this.sfx); s.start(n, Math.random() * 3, d + .1); }
  step(m) { const r = .9 + Math.random() * .25; if (m === 'wood') { this.tone(150 * r, .09, { g: .16, to: 85, type: 'triangle' }); this.hiss(.05, { f: 700 * r, g: .16 }); } else if (m === 'stone') this.hiss(.06, { f: 1900 * r, g: .16, q: 1.4 }); else this.hiss(.11, { f: (m === 'sand' ? 900 : 2600) * r, g: .13, q: .6 }); }
  whoosh() { this.hiss(.34, { f: 500, to: 2600, g: .5, q: 1.2, a: .1 }); }
  plop() { this.tone(520, .16, { to: 150, g: .3 }); this.hiss(.25, { f: 900, to: 350, g: .3 }); }
  splash(k = 1) { this.hiss(.55 * k, { f: 1500, to: 350, g: .55 * k, q: .5 }); this.tone(260, .22, { to: 90, g: .2 * k }); this.hiss(.5, { f: 3200, to: 900, g: .16, at: .06 }); }
  nib() { this.tone(640, .08, { to: 430, g: .14 }); }
  bite() { [79, 86, 91].forEach((m, i) => this.tone(N(m), .3, { type: 'triangle', g: .22, at: i * .055 })); this.splash(.6); }
  click(p = 1) { this.tone(1500 * p, .022, { type: 'square', g: .035, to: 900 }); }
  rope() { this.hiss(.16, { f: 420 + Math.random() * 160, to: 300, g: .14, q: 1.6, a: .04 }); }
  oar() { this.hiss(.5, { f: 520, to: 260, g: .20, q: .8, a: .10 }); this.tone(120, .10, { g: .05, to: 80, type: 'triangle', at: .02 }); }
  creak() { this.tone(92 + Math.random() * 30, .22, { type: 'sawtooth', g: .04, to: 140 }); }
  snap() { this.tone(1800, .09, { type: 'square', g: .14, to: 160 }); this.hiss(.2, { f: 3000, to: 800, g: .4 }); [64, 60, 55].forEach((m, i) => this.tone(N(m), .3, { type: 'triangle', g: .16, at: .1 + i * .13 })); }
  fanfare(r) { const s = [[67, 71, 74, 79], [67, 71, 74, 79, 83], [67, 74, 79, 83, 86, 91], [67, 71, 74, 79, 83, 86, 91, 95]][r]; s.forEach((m, i) => { this.pluck(m, i * .085, .34); this.pluck(m - 12, i * .085, .16); }); }
  bell(k) { for (const [m, g, d] of [[79, .10, 2.6], [86.3, .05, 1.7], [94.6, .03, .9]]) this.tone(N(m), d, { g: g * k }); }
  coin() { this.tone(N(88), .10, { type: 'square', g: .06 }); this.tone(N(95), .28, { type: 'square', g: .06, at: .07 }); }
  ui() { this.tone(720, .05, { type: 'triangle', g: .10, to: 900 }); }
  talk(k) { const b = { maren: 330, bruno: 150, pip: 560 }[k] || 300; this.tone(b * (.85 + Math.random() * .4), .06, { type: 'triangle', g: .08, to: b * (.8 + Math.random() * .4) }); }
  purr() { for (let i = 0; i < 26; i++) this.hiss(.03, { f: 170, g: .5, at: i * .042, q: 2 }); }
  gull() { const k = 2 + ((Math.random() * 3) | 0), b = 1050 + Math.random() * 350; for (let i = 0; i < k; i++) { this.tone(b * 1.25, .26, { type: 'sawtooth', g: .018, to: b * .72, at: i * .30, a: .05 }); this.tone(b * 1.26, .26, { g: .03, to: b * .73, at: i * .30, a: .05 }); } }
  /** sheep, duck and seal, k = how loud, p = pitch */
  baa(k = 1, p = 1) { const b = (300 + Math.random() * 60) * p; for (let i = 0; i < 8; i++) { this.tone(b * (i % 2 ? 1.05 : .97), .10, { type: 'sawtooth', g: .030 * k * (1 - i * .08), to: b * .94, at: i * .075, a: .02 }); this.tone(b * 2.02, .09, { g: .018 * k, at: i * .075, a: .02 }); } }
  quack(k = 1) { for (let i = 0; i < 3; i++) this.tone(430 - i * 20, .11, { type: 'sawtooth', g: .035 * k, to: 290, at: i * .17, a: .008 }); }
  bark(k = 1) { for (let i = 0; i < 3; i++) { this.tone(250, .22, { type: 'sawtooth', g: .045 * k, to: 165, at: i * .34, a: .03 }); this.hiss(.18, { f: 620, to: 380, g: .10 * k, at: i * .34, a: .03 }); } }
  pluck(m, at = 0, g = .22) { this.tone(N(m), .9, { type: 'triangle', g, at, out: this.mus }); this.tone(N(m) * 2.003, .35, { g: g * .35, at, out: this.mus }); this.tone(N(m) * 3, .10, { type: 'square', g: g * .06, at, out: this.mus }); }
  schedule() {
    const c = this.c; if (c.state !== 'running') return; const beat = 60 / (this.night ? 74 : 92); if (this.next < c.currentTime) this.next = c.currentTime + .1;
    while (this.next < c.currentTime + .5) {
      const prog = this.night ? [[52, 59, 64, 67], [48, 55, 64, 67], [55, 59, 62, 67], [50, 57, 62, 66]] : [[55, 62, 67, 71], [52, 59, 67, 71], [48, 60, 64, 67], [50, 57, 62, 66], [55, 62, 67, 74], [48, 60, 64, 72], [50, 57, 66, 69], [55, 59, 67, 71]], ch = prog[this.bar % prog.length], t0 = this.next - c.currentTime, rest = (this.bar >> 3) % 4 === 3;
      if (!rest) { [[0, 0], [1.5, 1], [2, 2], [2.5, 3], [3.5, 2]].forEach(([b, i]) => this.pluck(ch[i], t0 + b * beat, .15)); const sc = [67, 69, 71, 74, 76, 79, 81]; this.mel ??= 3; for (const b of [0, 1, 1.5, 2.5, 3]) if (Math.random() < (this.night ? .3 : .52)) { this.mel = Math.max(0, Math.min(6, this.mel + ((Math.random() * 5) | 0) - 2)); this.pluck(sc[this.mel] + (this.night ? 0 : 0), t0 + b * beat + Math.random() * .012, .13); } }
      for (const m of [ch[0], ch[2]]) this.tone(N(m), beat * 4.2, { g: .028, a: beat, at: t0, out: this.mus, type: 'triangle' });
      this.bar++; this.next += beat * 4;
    }
  }
  tick(dt) { if (!this.on) return; if ((this.gullT -= dt) < 0) { this.gullT = 7 + Math.random() * 16; if (!this.night) this.gull(); } }
}
