import * as THREE from 'three'; import { Rig, knuckles } from './rig.js'; import { PaintedMaterial } from '../render/PaintedMaterial.js';
const V = THREE.Vector3, { clamp, damp, lerp } = THREE.MathUtils, sin = Math.sin, cos = Math.cos, up = new V(0, 1, 0);
export const angDiff = (a, b) => { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return d; };
/** A villager or the player: procedural walk/run/idle/sit/talk/fish/carry poses, blinking, gaze. */
export class Actor {
  constructor(gltf, faces = {}, scale = 1, hero = false) {
    this.o = new THREE.Group(); this.m = gltf.scene; this.o.add(this.m); PaintedMaterial.adopt(this.m, { body: { wrap: .3 }, bodyR: { wrap: .3 }, face: { wrap: .42 }, front: { wrap: .42 }, blonde_body: { wrap: .3 }, blonde_face: { wrap: .42 } }); this.m.traverse((o) => { if (o.isMesh) { o.frustumCulled = false; const l = [].concat(o.material); for (const m of l) if (/(^|_)face$/.test(m.name)) this.face = m; } });
    if (hero) knuckles(this.m); this.rig = new Rig(this.m); this.o.scale.setScalar(scale); this.faces = { base: this.face?.map, ...faces }; this.t = Math.random() * 9; this.phase = 0; this.speed = 0; this.yaw = 0; this.mode = 'idle'; this.blinkT = 2; this.look = null; this.lx = this.ly = 0; this.angler = { tw: 0, lean: 0, hip: [0, 0, 0], open: 1 }; this.fingers = { L: null, R: null }; this.legW = 0; this.feet = null; this.stoop = 0; this.talk = 0; this.step = null; this.happy = false; this.tilt = 0; this.wide = 0; this.pose = {};
    const ra = this.rig.rest, A = ra.armL.wp, B = ra.foreL.wp, C = ra.handL.wp; this.az = -(Math.atan2(B.x - A.x, A.y - B.y) - .17); this.fz = -(Math.atan2(C.x - B.x, B.y - C.y) - Math.atan2(B.x - A.x, A.y - B.y)) - .04;
    if (scale < .9) this.rig.b.head.scale.setScalar(1.24);
  }
  setFace(k) { this.faceK = k; const m = this.faces[k] || this.faces.base; if (this.face && this.face.map !== m) this.face.map = m; }
  update(dt, cam) {
    const r = this.rig, t = (this.t += dt), sp = this.speed, wk = clamp(sp / 1.2, 0, 1), rn = clamp((sp - 2.4) / 1.8, 0, 1); r.clear();
    // relaxed arms out of the A-pose
    r.both('arm', .04, 0, this.az + this.wide * .09); r.both('fore', -.22, 0, this.fz); r.both('fing', .02, 0, -.35); r.both('thumb', -.1, 0, -.15);
    const br = sin(t * 1.7); r.add('chest', .012 * br); r.both('clav', 0, 0, .015 * br); r.add('hair1', .02 * sin(t * 1.3), 0, .03 * sin(t * .9)); r.add('hair2', .03 * sin(t * 1.5), 0, .05 * sin(t * 1.1));
    if (this.mode === 'sit') { r.both('thigh', -1.45, .10, .05); r.both('shin', 1.35 + .10 * sin(t * 1.4)); r.both('foot', .1); r.add('spine', .06); r.both('arm', -.35, 0, .02); r.both('fore', -.75, 0, -.25); r.hipT.y = -.42 / 1; }
    else {
      const st = lerp(1.38, 2.55, rn); this.phase += dt * sp / st * Math.PI * 2; const p = this.phase, A = lerp(.46, .80, rn) * wk, K = lerp(.85, 1.55, rn) * wk;
      for (const [S, o, s] of [['L', 0, 1], ['R', Math.PI, -1]]) { const x = p + o; r.add('thigh' + S, -A * sin(x) - .10 * wk - .22 * rn); r.add('shin' + S, K * Math.max(0, cos(x + .25)) ** 1.2 + .12 * wk + .16 * rn); r.add('foot' + S, -.32 * wk * sin(x) * (sin(x) > 0 ? 1 : .2) + .30 * wk * Math.max(0, cos(x - .9))); r.add('toe' + S, -.35 * wk * Math.max(0, -sin(x + .4)) * 1); r.add('arm' + S, lerp(.40, .78, rn) * wk * sin(x) + .1 * rn, 0, s * -.02); r.add('fore' + S, -wk * .16 - 1.12 * rn - .16 * wk * Math.max(0, -sin(x)), 0, -.12 * s * rn); r.add('fing' + S, 0, 0, -.8 * rn * s); }
      r.add('hips', .05 * wk + .10 * rn, .10 * wk * sin(p), .035 * wk * cos(p)); r.add('spine', .02 + .10 * rn, -.10 * wk * sin(p)); r.add('chest', .06 * rn, -.13 * wk * sin(p), -.02 * wk * cos(p)); r.add('head', -.05 * wk - .20 * rn, .10 * wk * sin(p)); r.add('hair1', .05 * wk * sin(2 * p) - .10 * rn); r.add('hair2', .10 * wk * sin(2 * p - .7) - .20 * rn, 0, .08 * wk * sin(p));
      const i = 1 - wk; r.add('hips', 0, 0, .028 * i * sin(t * .45)); r.add('spine', 0, 0, -.028 * i * sin(t * .45)); r.both('thigh', 0, .06 * i, .055 * i); r.both('foot', 0, .12 * i); r.add('thighL', -.05 * i, 0, 0); r.add('shinL', .09 * i); r.add('head', 0, .10 * i * sin(t * .37) * sin(t * .11), this.tilt * i);
      const f = Math.floor((p + .6) / Math.PI); if (f !== this.foot) { this.foot = f; if (sp > .5) this.step?.(rn); }
    }
    if (this.talk > 0) { this.talk -= dt; const k = clamp(this.talk * 3, 0, 1); r.add('head', .05 * k * sin(t * 7), .06 * k * sin(t * 3.1), .05 * k * sin(t * 4.3)); r.add('armR', -.45 * k, 0, 0); r.add('foreR', -.9 * k - .25 * k * sin(t * 5), 0, .3 * k); r.add('chest', .02 * k * sin(t * 5)); }
    // fishing: hips carry the weight, the spine leans and turns, the feet stay where they are planted (see stance)
    if (this.mode === 'fish') { const { lean: l, tw, hip } = this.angler; r.both('thigh', -.16, .10, .06); r.both('shin', .30); r.hipT.set(...hip); r.add('hips', -.05 * l, tw * .35); r.add('spine', .05 - .17 * l, tw * .55); r.add('chest', .02 - .10 * l, tw * .45); r.both('clav', 0, 0, .05 * Math.max(0, l)); r.add('neck', .05 * l, -tw * .35); r.add('head', .02 + .16 * l, -tw * .75); }
    if (this.mode === 'show') { r.add('spine', -.05, 0, .03 * sin(t * 1.4)); r.add('head', -.03, .08 * sin(t * .8), .08); }
    // sitting down on a bench: the feet stay where they stand, the hips go back and down onto the seat, the trunk leans forward on the way
    const sk0 = this.sitK || 0; this.sitK = clamp(sk0 + (SITS.has(this.mode) ? dt : -dt) / .85, 0, 1);
    if (this.sitK > 0) { const s = this.sitK * this.sitK * (3 - 2 * this.sitK), b = sin(s * Math.PI), T = r.rest.thighL.wp.y; r.hipT.set(0, (this.seatY / this.o.scale.y + this.seatR - T) * s, -this.seatB * Math.min(1, s * 1.25)); r.add('hips', .34 * b - .06 * s); r.add('spine', .22 * b + .05 * s); r.add('chest', .10 * b + .04 * s); r.add('neck', -.12 * b); r.add('head', -.28 * b + .02 * s, .22 * s * sin(t * .31) * sin(t * .13 + 1)); }
    // rowing: the whole trunk goes with the stroke; row is where the handles are, 1 far out … -1 at the belly
    if (this.mode === 'row') { const k = this.row || 0; r.hipT.z += .03 * k; r.add('hips', .10 * k); r.add('spine', .20 * k + .04); r.add('chest', .12 * k); r.add('neck', -.10 * k); r.add('head', -.20 * k, .5 * (this.peek || 0)); r.both('shin', -.10 * k); }
    if (this.mode === 'sail') { r.add('spine', 0, 0, -(this.steer || 0) * .10); r.add('chest', .02, .10); } if (this.boatV > .05 && this.mode !== 'steer') { r.add('hair1', -.14 * this.boatV); r.add('hair2', -.26 * this.boatV + .05 * sin(t * 9) * this.boatV); }
    // bending over something waist-high
    this.bow = damp(this.bow || 0, this.mode === 'pet' ? 1 : 0, 6, dt); if (this.bow > .01) { const k = this.bow; r.both('thigh', -.42 * k, .10 * k, .06 * k); r.both('shin', .46 * k); r.hipT.z -= .07 * k; r.add('hips', .26 * k); r.add('spine', .30 * k, -.10 * k); r.add('chest', .16 * k, -.12 * k); r.add('neck', -.10 * k); r.add('head', -.02 * k); }
    if (this.stoop > .01) { const k = this.stoop; r.both('thigh', -1.25 * k, .10 * k, .08 * k); r.both('shin', 1.55 * k); r.both('foot', -.45 * k); r.add('spine', .34 * k); r.add('chest', .20 * k); r.add('neck', -.18 * k); r.add('head', -.12 * k); }
    if (this.mode === 'steer') { r.both('thigh', -.05, .16, .12); r.both('shin', .12); r.add('chest', .05, 0, -(this.steer || 0) * .12); r.add('hair1', -.16 * this.boatV, 0, 0); r.add('hair2', -.30 * this.boatV + .06 * sin(t * 9) * this.boatV); }
    if (this.wave > 0) { this.wave -= dt; const k = clamp(this.wave * 3, 0, 1); const S = this.hold ? 'L' : 'R', s = this.hold ? -1 : 1; /* whoever holds a rod waves with the other hand */ r.add('arm' + S, -.2 * k, 0, 2.35 * k * s); r.add('fore' + S, 0, 0, (.5 * k + .4 * k * sin(t * 11)) * s); r.add('fing' + S, 0, 0, -.3 * k * s); }
    if (this.look) { const hp = r.pos('head'), d = this.look.clone().sub(hp), y = angDiff(this.o.rotation.y, Math.atan2(d.x, d.z)), x = -Math.atan2(d.y - .04, Math.hypot(d.x, d.z)); const ok = Math.abs(y) < 2 ? 1 : 0; this.lx = damp(this.lx, clamp(x, -.5, .5) * ok, 5, dt); this.ly = damp(this.ly, clamp(y, -1.0, 1.0) * ok, 5, dt); } else { this.lx = damp(this.lx, 0, 4, dt); this.ly = damp(this.ly, 0, 4, dt); }
    r.add('head', this.lx * .7, this.ly * .6); r.add('neck', this.lx * .3, this.ly * .4);
    for (const S of ['L', 'R']) { const f = this.fingers[S], s = S === 'R' ? 1 : -1; if (!f) continue; r.tgt['fing' + S] = [0, 0, s * f[0]]; if (r.tgt['fing2' + S]) r.tgt['fing2' + S] = [0, 0, s * f[1]]; r.tgt['thumb' + S] = [f[2], s * f[3], s * f[4]]; }
    this.m.position.y = 0; this.o.updateMatrixWorld(true); r.apply(1 - Math.exp(-dt * 16));
    // keep the lower foot planted
    if (this.mode !== 'sit') { const s = this.o.scale.y, y0 = this.o.position.y; let m = 9; for (const n of ['toeL', 'toeR', 'footL', 'footR']) m = Math.min(m, (r.pos(n, _v).y - y0) / s - r.rest[n].wp.y); this.legW = damp(this.legW, this.planted || this.sitK > 0 ? 1 : 0, 10, dt); this.m.position.y = (-m + .03 * rn * Math.abs(sin(this.phase + .5))) * (1 - this.legW); this.m.updateMatrixWorld(true); if (this.legW > .01) this.stance(dt); else this.feet = null; }
    this.hold?.(dt);
    this.blinkT -= dt; if (this.blinkT < -.13) this.blinkT = 1.8 + Math.random() * 3.6; this.setFace(this.blinkT < 0 && !this.happy ? 'blink' : this.happy ? 'happy' : 'base');
  }
  get planted() { return SITS.has(this.mode) || ['fish', 'stand', 'pet'].includes(this.mode); }
  /** standing on something that turns: the feet turn with it */
  carry(a) { if (this.feet && a) for (const S of ['L', 'R']) { const f = this.feet[S]; for (const q of [f.p, f.a, f.b]) q.applyAxisAngle(up, a); f.y += a; f.ya += a; f.yb += a; } }
  /** Planted feet: each foot keeps its spot; when the body turns or shifts too far away from it, that foot takes a small step. */
  stance(dt) {
    const r = this.rig, y = this.o.rotation.y, o = this.o.position, k = this.mode === 'fish' ? this.angler.open : this.mode === 'pet' ? .7 : .12, w = this.wide * .02; if (!this.feet) { this.feet = {}; for (const S of ['L', 'R']) this.feet[S] = { p: r.pos('foot' + S).sub(o).setY(0), y, k: 1, a: new V(), b: new V(), ya: y, yb: y }; }
    for (const [S, s, other] of [['L', 1, 'R'], ['R', -1, 'L']]) {
      const f = this.feet[S], hx = s * (.125 + w) + (s < 0 ? -.02 * k : 0), hz = s > 0 ? .17 * k : -.17 * k, hy = y + (s > 0 ? .10 : -.50 * k), home = _w.set(hx, 0, hz).applyAxisAngle(up, y);
      if (f.k < 1) { f.k = Math.min(1, f.k + dt / .26); const u = f.k * f.k * (3 - 2 * f.k); f.p.lerpVectors(f.a, f.b, u).setY(.07 * sin(u * Math.PI)); f.y = f.ya + angDiff(f.ya, f.yb) * u; if (f.k === 1) this.step?.(0); }
      else if (this.feet[other].k === 1 && (this.mode !== 'idle' || this.sitK > 0) && (f.p.distanceTo(home) > .12 || Math.abs(angDiff(f.y, hy)) > .34)) { f.k = 0; f.a.copy(f.p); f.b.copy(home); f.ya = f.y; f.yb = hy; }
      const h = r.rest['foot' + S].wp.y * this.o.scale.y; let g = this.floor ? this.floor(o.x + f.p.x, o.z + f.p.z) - o.y : 0; if (!(Math.abs(g) < .3)) g = 0; f.g = damp(f.g || 0, g, 12, dt);
      const T = _w.copy(o).add(f.p); T.y += h + f.g; r.limb('thigh' + S, 'shin' + S, 'foot' + S, T.clone(), new V(Math.sin(f.y) + .1 * s * Math.cos(y), .05, Math.cos(f.y) - .1 * s * Math.sin(y)).normalize(), this.legW); r.orient('foot' + S, _q.setFromAxisAngle(up, f.y), this.legW);
    }
  }
  grip(S, o = new V()) { const r = this.rig; r.pos('fing' + S, o); r.pos('hand' + S, _v); return o.lerp(_v, .22); }
}
const SITS = new Set(['bench', 'row', 'sail', 'ride']), _v = new V(), _w = new V(), _q = new THREE.Quaternion();
