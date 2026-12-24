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
      this.stride(dt, sp, rn); const p = this.phase, sn = sin(p), cs = cos(p), f = (p - Math.PI / 2);
      // pelvis: down when both feet carry, up over the standing leg; when running lowest over the standing leg, highest in the air
      r.hipT.y += -.026 * wk * (1 - rn) - .050 * rn - .022 * wk * (1 - rn) * cos(2 * (f - .25)) - .034 * rn * cos(2 * (f - 1.05)); r.hipT.x += .020 * wk * (1 - .5 * rn) * sin(f - .3); r.hipT.z += .02 * rn;
      for (const [S, x, s] of [['L', p, 1], ['R', p + Math.PI, -1]]) { r.add('arm' + S, lerp(.40, .74, rn) * wk * sin(x - .15) + .1 * rn, 0, s * -.02); r.add('fore' + S, -wk * .16 - 1.12 * rn - .20 * wk * Math.max(0, -sin(x - .5)), 0, -.12 * s * rn); r.add('fing' + S, 0, 0, -.8 * rn * s); }
      r.add('hips', .05 * wk + .12 * rn, -.11 * wk * sn, -.040 * wk * sin(f)); r.add('spine', .02 + .08 * rn, .10 * wk * sn, .035 * wk * sin(f)); r.add('chest', .05 * rn, .15 * wk * sn, .02 * wk * sin(f)); r.add('neck', 0, -.05 * wk * sn); r.add('head', -.04 * wk - .20 * rn + .012 * wk * cos(2 * f), -.09 * wk * sn, -.015 * wk * sin(f)); r.add('hair1', .05 * wk * sin(2 * p) - .10 * rn); r.add('hair2', .10 * wk * sin(2 * p - .7) - .20 * rn, 0, .08 * wk * sn); void cs;
      const i = 1 - wk; r.hipT.y -= .003 * i; r.add('head', 0, 0, this.tilt * i); this.rest(dt, this.mode === 'idle' ? i : 0);
    }
    if (this.talk > 0) { this.talk -= dt; const k = clamp(this.talk * 3, 0, 1); r.add('head', .05 * k * sin(t * 7), .06 * k * sin(t * 3.1), .05 * k * sin(t * 4.3)); r.add('armR', -.45 * k, 0, 0); r.add('foreR', -.9 * k - .25 * k * sin(t * 5), 0, .3 * k); r.add('chest', .02 * k * sin(t * 5)); }
    // fishing: hips carry the weight, the spine leans and turns, the feet stay where they are planted (see stance)
    if (this.mode === 'fish') { const { lean: l, tw, hip } = this.angler; r.both('thigh', -.16, .10, .06); r.both('shin', .30); r.hipT.set(...hip); r.add('hips', -.05 * l, tw * .35); r.add('spine', .05 - .17 * l, tw * .55); r.add('chest', .02 - .10 * l, tw * .45); r.both('clav', 0, 0, .05 * Math.max(0, l)); r.add('neck', .05 * l, -tw * .35); r.add('head', .02 + .16 * l, -tw * .75); }
    if (this.mode === 'show') { r.add('spine', -.05, 0, .03 * sin(t * 1.4)); r.add('head', -.03, .08 * sin(t * .8), .08); }
    // sitting down on a bench: the feet stay where they stand, the hips go back and down onto the seat, the trunk leans forward on the way
    const sk0 = this.sitK || 0; this.sitK = clamp(sk0 + (SITS.has(this.mode) ? dt : -dt) / .85, 0, 1);
    if (this.sitK > 0) { const s = this.sitK * this.sitK * (3 - 2 * this.sitK), b = sin(s * Math.PI), T = r.rest.thighL.wp.y; r.hipT.set(0, (this.seatY / this.o.scale.y + this.seatR - T) * s, -this.seatB * Math.min(1, s * 1.25)); r.add('hips', .34 * b - .06 * s); r.add('spine', .22 * b + .05 * s); r.add('chest', .10 * b + .04 * s); r.add('neck', -.12 * b); r.add('head', -.28 * b + .02 * s, .22 * s * sin(t * .31) * sin(t * .13 + 1)); }
    if (this.lap) { r.both('arm', -.38, 0, .02); r.both('fore', -.72, 0, -.27); r.add('head', .02 * sin(t * .5), .22 * sin(t * .31) * sin(t * .13 + 1)); } // hands in the lap
    // rowing: the whole trunk goes with the stroke; row is where the handles are, 1 far out … -1 at the belly
    if (this.mode === 'row') { const k = this.row || 0; r.hipT.z += .03 * k; r.add('hips', .10 * k); r.add('spine', .20 * k + .04); r.add('chest', .12 * k); r.add('neck', -.10 * k); r.add('head', -.20 * k, .5 * (this.peek || 0)); r.both('shin', -.10 * k); }
    if (this.mode === 'sail') { r.add('spine', 0, 0, -(this.steer || 0) * .10); r.add('chest', .02, .10); } if (this.boatV > .05 && this.mode !== 'steer') { r.add('hair1', -.14 * this.boatV); r.add('hair2', -.26 * this.boatV + .05 * sin(t * 9) * this.boatV); }
    // bending over something waist-high
    this.bow = damp(this.bow || 0, this.mode === 'pet' ? 1 : 0, 6, dt); if (this.bow > .01) { const k = this.bow; r.both('thigh', -.42 * k, .10 * k, .06 * k); r.both('shin', .46 * k); r.hipT.z -= .07 * k; r.add('hips', .26 * k); r.add('spine', .30 * k, -.10 * k); r.add('chest', .16 * k, -.12 * k); r.add('neck', -.10 * k); r.add('head', -.02 * k); }
    if (this.air > .01) { const k = this.air; r.add('hips', .16 * k); r.add('spine', .10 * k); r.add('head', -.10 * k); r.add('armL', -.30 * k, 0, -.75 * k); r.add('foreL', -.35 * k); r.add('armR', -.15 * k, 0, .35 * k); } if (this.land > 0) { this.land -= dt; const k = Math.sin(Math.PI * clamp(this.land / .3, 0, 1)); r.hipT.y -= .09 * k; r.add('hips', .14 * k); r.add('spine', .10 * k); r.add('head', -.12 * k); }
    if (this.stoop > .01) { const k = this.stoop; r.both('thigh', -1.25 * k, .10 * k, .08 * k); r.both('shin', 1.55 * k); r.both('foot', -.45 * k); r.add('spine', .34 * k); r.add('chest', .20 * k); r.add('neck', -.18 * k); r.add('head', -.12 * k); }
    if (this.mode === 'steer') { r.both('thigh', -.05, .16, .12); r.both('shin', .12); r.add('chest', .05, 0, -(this.steer || 0) * .12); r.add('hair1', -.16 * this.boatV, 0, 0); r.add('hair2', -.30 * this.boatV + .06 * sin(t * 9) * this.boatV); }
    if (this.wave > 0) { this.wave -= dt; const k = clamp(this.wave * 3, 0, 1); const S = this.hold ? 'L' : 'R', s = this.hold ? -1 : 1; /* whoever holds a rod waves with the other hand */ r.add('arm' + S, -.2 * k, 0, 2.35 * k * s); r.add('fore' + S, 0, 0, (.5 * k + .4 * k * sin(t * 11)) * s); r.add('fing' + S, 0, 0, -.3 * k * s); }
    if (this.look) { const hp = r.pos('head'), d = this.look.clone().sub(hp), y = angDiff(this.o.rotation.y, Math.atan2(d.x, d.z)), x = -Math.atan2(d.y - .04, Math.hypot(d.x, d.z)); const ok = Math.abs(y) < 2 ? 1 : 0; this.lx = damp(this.lx, clamp(x, -.5, .5) * ok, 5, dt); this.ly = damp(this.ly, clamp(y, -1.0, 1.0) * ok, 5, dt); } else { this.lx = damp(this.lx, 0, 4, dt); this.ly = damp(this.ly, 0, 4, dt); }
    r.add('head', this.lx * .7, this.ly * .6); r.add('neck', this.lx * .3, this.ly * .4);
    for (const S of ['L', 'R']) { const f = this.fingers[S], s = S === 'R' ? 1 : -1; if (!f) continue; r.tgt['fing' + S] = [0, 0, s * f[0]]; if (r.tgt['fing2' + S]) r.tgt['fing2' + S] = [0, 0, s * f[1]]; r.tgt['thumb' + S] = [f[2], s * f[3], s * f[4]]; }
    this.m.position.y = 0; this.o.updateMatrixWorld(true); r.apply(1 - Math.exp(-dt * 16));
    if (this.mode !== 'sit') this.stance(dt); else this.feet = null;
    this.hold?.(dt);
    this.blinkT -= dt; if (this.blinkT < -.13) this.blinkT = 1.8 + Math.random() * 3.6; this.setFace(this.blinkT < 0 && !this.happy ? 'blink' : this.happy ? 'happy' : 'base');
  }
  get planted() { return SITS.has(this.mode) || ['fish', 'stand', 'pet'].includes(this.mode); }
  /** Jump from where you are now to wherever the game puts you next: aboard, or back onto the pier. fly() goes after everything that places the body */
  leap() { this.lp = { p: this.o.position.clone(), y: this.o.rotation.y, t: 0 }; this.feet = null; }
  fly(dt) { const l = this.lp; if (!l) return false; const T = .62, o = this.o; l.t += dt; const u = Math.min(1, l.t / T), e = u * u * (3 - 2 * u), y = o.position.y; o.position.lerpVectors(l.p, _h.copy(o.position), e); o.position.y += 4 * u * (1 - u) * (.22 + .12 * Math.abs(y - l.p.y)); o.rotation.y = l.y + angDiff(l.y, o.rotation.y) * e; this.air = Math.sin(Math.PI * u); if (u >= 1) { this.lp = null; this.air = 0; this.land = .3; this.feet = null; this.step?.(1); } return true; }
  /** standing on something that turns: the feet turn with it */
  carry(a) { if (this.feet && a) for (const S of ['L', 'R']) { const f = this.feet[S]; for (const q of [f.p, f.a, f.b]) q.applyAxisAngle(up, a); f.y += a; f.ya += a; f.yb += a; } }
  /** Standing around is never still: the weight goes from one leg to the other, the eyes wander, now and then there is a small gesture. k: how much of it */
  rest(dt, k) {
    const r = this.rig, t = this.t, I = (this.idle ??= { side: this.wide > 1 ? -1 : 1, w: 0, next: 3 + Math.random() * 4, act: null, at: 0, y: 0, x: 0, ty: 0, tx: 0, look: 2 }); k = I.k = damp(I.k ?? k, k, 6, dt); if (k < .01) { I.act = null; I.next = Math.max(I.next, 2.5); return; }
    I.w = damp(I.w, I.side, 2.4, dt); const w = I.w * k; // w > 0: the weight is on the left leg
    r.hipT.x += .034 * w; r.hipT.y += (this.toes || 0) * .11 * k - .006 * Math.abs(w); r.add('hips', 0, -.05 * w, .060 * w); r.add('spine', 0, .02 * w, -.052 * w); r.add('chest', 0, .03 * w, -.026 * w); r.add('head', 0, 0, .018 * w); r.both('clav', 0, 0, .012 * sin(t * 1.7) * k);
    I.look -= dt; if (I.look < 0) { const far = Math.random() < .6; I.look = 1.4 + Math.random() * 3; I.ty = far ? (Math.random() - .5) * 1.1 : 0; I.tx = far ? (Math.random() - .6) * .22 : 0; } I.y = damp(I.y, I.ty, 4.5, dt); I.x = damp(I.x, I.tx, 4.5, dt); if (!this.look) { r.add('head', I.x * k, I.y * .62 * k); r.add('neck', 0, I.y * .28 * k); r.add('chest', 0, I.y * .12 * k); }
    I.next -= dt; if (I.next < 0 && !I.act) { const L = this.gestures ?? ['shift', 'shift', 'breath', 'roll', 'heels']; I.act = L[Math.floor(Math.random() * L.length)]; I.at = 0; I.len = { shift: .1, breath: 2.6, roll: 1.7, heels: 1.5 }[I.act]; if (I.act === 'shift') I.side = -I.side; }
    if (I.act) { I.at += dt; const u = I.at / I.len, q = Math.sin(Math.PI * clamp(u, 0, 1)) ** 2 * k; if (I.act === 'breath') { r.add('chest', -.07 * q); r.add('spine', -.03 * q); r.both('clav', 0, 0, .09 * q); r.add('head', -.05 * q); } else if (I.act === 'roll') { const c = u * Math.PI * 2; r.both('clav', .12 * q * Math.cos(c), 0, .16 * q * Math.max(0, sin(c * .5))); r.add('head', .04 * q, 0, .07 * q * sin(c)); } else if (I.act === 'heels') { this.toes = q * .30; } if (u >= 1) { I.act = null; this.toes = 0; I.next = 2.5 + Math.random() * 5; } }
  }
  /** length of a double step and share of it that a foot stays on the ground, for this speed and these legs */
  gait(sp, rn) { const k = (this.lg ??= this.rig.rest.thighL.wp.y - this.rig.rest.footL.wp.y) / .78 * this.o.scale.y; return [lerp(lerp(.72, 1.28, clamp(sp / 2 / k, 0, 1)), 2.65, rn) * (.25 + .75 * k), lerp(.57, .34, rn)]; }
  /** Walking is planned by the feet: phase runs once per double step, the left foot touches down at 0, the right one half a turn later */
  stride(dt, sp, rn) {
    const [L, D] = this.gait(sp, rn), was = this.go; this.go = !this.planted && sp > .12 && !this.afloat; if (this.go && !was) { const F = this.feet, y = this.o.rotation.y, b = F ? (F.L.p.x - F.R.p.x) * sin(y) + (F.L.p.z - F.R.p.z) * cos(y) : 0; this.phase = ((b > 0 ? D - .5 : D) + .01) * Math.PI * 2 + Math.PI / 2; /* the foot further back starts */ }
    this.phase += dt * sp / L * Math.PI * 2; this.gL = L; this.gD = D; this.gT = L / Math.max(sp, .3); this.gR = rn;
  }
  /** The feet. While walking each one rolls over its spot from heel to toe and swings on to the next; otherwise it keeps its spot, and when the body
   *  turns or shifts too far away from it, that foot takes a small step. Nothing that carries weight ever slides. */
  stance(dt) {
    const r = this.rig, O = this.o, y = O.rotation.y, o = O.position, sc = O.scale.y, idle = this.mode === 'idle' || this.mode === 'show', k = this.mode === 'fish' ? this.angler.open : this.mode === 'pet' ? .7 : idle ? .10 : .12, w = this.wide * .02, sit = this.sitK > 0;
    if (this.o0 && (!this.afloat || this.go) && this.feet) { const dx = o.x - this.o0.x, dz = o.z - this.o0.z; if (Math.hypot(dx, dz) > .6) this.feet = null; else for (const S of ['L', 'R']) for (const q of [this.feet[S].p, this.feet[S].a]) { q.x -= dx; q.z -= dz; } } (this.o0 ??= new V()).copy(o);
    const home = (s, out) => out.set(s * ((idle ? .15 : .125) + w) * sc + (s < 0 ? -.02 * k : 0), 0, (s > 0 ? .17 * k : -.17 * k) * sc).applyAxisAngle(up, y), hy = (s) => y + (idle ? s * .16 : s > 0 ? .10 : -.50 * k);
    if (!this.feet) { this.feet = {}; for (const [S, s] of [['L', 1], ['R', -1]]) { const p = home(s, new V()); this.feet[S] = { p, y: hy(s), k: 1, a: p.clone(), b: new V(), ya: y, yb: y, tilt: 0, lift: 0, g: 0 }; } }
    let cut = 0; const goal = [];
    for (const [S, s, other] of [['L', 1, 'R'], ['R', -1, 'L']]) {
      const f = this.feet[S];
      if (this.go) {
        const u = ((this.phase / (Math.PI * 2) - .25 + (s < 0 ? .5 : 0)) % 1 + 1) % 1, D = this.gD, rn = this.gR;
        if (u < D) { // on the ground: heel first, then flat, then the heel comes up over the ball of the foot
          if (f.swing) { f.swing = false; this.step?.(rn); } const v = u / D; f.k = 1; f.lift = f.hop = damp(f.hop || 0, 0, 16, dt); if (f.lift < .001) f.lift = f.hop = 0; f.tilt = v < .16 ? -(1 - v / .16) * lerp(.30, .06, rn) : v > .52 ? ((v - .52) / .48) ** 1.6 * lerp(.72, .95, rn) : 0; f.t0 = f.tilt;
        } else { // through the air: from where it left the ground to where the body will need it
          if (!f.swing) { f.swing = true; f.a.copy(f.p); f.ya = f.y; f.t0 = f.tilt; } const v = (u - D) / (1 - D), left = (1 - v) * (1 - D) * this.gT, sp = this.speed, d = this.gL * D * lerp(.47, .34, rn) + sp * left, e = v * v * (3 - 2 * v), x = s * lerp(.085, .055, rn) * sc + s * w * .6;
          f.b.set(x, 0, d).applyAxisAngle(up, y); f.p.lerpVectors(f.a, f.b, lerp(e, v, .15)); f.y = f.ya + angDiff(f.ya, y + s * .07) * e; f.lift = lerp(.035 * sin(Math.PI * v), .30 * sin(Math.PI * v ** .72) ** 1.3, rn) * sc; const q = clamp(v / .75, 0, 1); f.tilt = lerp(f.t0 + rn * .75 * sin(Math.PI * Math.min(1, v * 1.5)), -lerp(.30, .06, rn), q * q * (3 - 2 * q)); f.k = 1;
        }
      } else {
        home(s, _h); if (f.swing) { f.swing = false; f.k = 0; f.a.copy(f.p); f.b.copy(_h); f.ya = f.y; f.yb = hy(s); f.l0 = f.lift; } f.tilt = damp(f.tilt, (this.toes || 0) + (idle && this.idle ? .30 * Math.max(0, -s * this.idle.w) * (this.idle.k || 0) * (this.wide > 1 ? .2 : 1) : 0), 12, dt); /* the leg that rests lifts its heel a little */
        if (f.k < 1) { f.k = Math.min(1, f.k + dt / .26); f.b.lerp(_h, .3); const u = f.k * f.k * (3 - 2 * f.k); f.p.lerpVectors(f.a, f.b, u); f.lift = Math.max(.07 * sin(u * Math.PI), (f.l0 || 0) * (1 - u)); f.y = f.ya + angDiff(f.ya, f.yb) * u; if (f.k === 1) { f.lift = f.l0 = 0; this.step?.(0); } }
        else if (this.feet[other].k === 1 && !(this.feet[other].swing) && (f.p.distanceTo(_h) > (idle ? .075 : .12) || Math.abs(angDiff(f.y, hy(s))) > (idle ? .5 : .34))) { f.k = 0; f.l0 = 0; f.a.copy(f.p); f.b.copy(_h); f.ya = f.y; f.yb = hy(s); }
      }
      let g = this.floor ? this.floor(o.x + f.p.x, o.z + f.p.z) - o.y : 0; if (!(Math.abs(g) < .3)) g = 0; f.g = damp(f.g, g, f.lift ? 22 : 12, dt);
      // ankle over the spot; tilted about the ball of the foot (heel up) or the heel (toes up)
      const F = r.rest['foot' + S].wp, B = r.rest['toe' + S].wp, bz = (B.z - F.z) * sc, H = F.y * sc, by = B.y * sc * .6, c = Math.cos(f.tilt), sn = Math.sin(f.tilt), T = new V(); if (f.tilt >= 0) { const dz = -bz, dy = H - by; T.set(0, by + dy * c - dz * sn, bz + dz * c + dy * sn); } else { const dz = .05 * sc; T.set(0, H * c - dz * sn, -.05 * sc + dz * c + H * sn); } T.applyAxisAngle(up, f.y).add(f.p).add(o); T.y += f.g + f.lift; if (this.air > 0) { T.y += (s > 0 ? .20 : .10) * this.air * sc; T.x += Math.sin(y) * .16 * s * this.air; T.z += Math.cos(y) * .16 * s * this.air; }
      const hip = r.pos('thigh' + S, _v), l = (r['len' + S] ??= r.rest['thigh' + S].wp.distanceTo(r.rest['shin' + S].wp) + r.rest['shin' + S].wp.distanceTo(r.rest['foot' + S].wp)) * sc * .992; let d = Math.hypot(hip.x - T.x, hip.z - T.z); if (this.go && !f.swing) { const m = Math.sqrt(Math.max(.01, l * l - (hip.y - .12 * sc - T.y) ** 2)); if (d > m) { /* turned too sharply for this foot: it comes along with a hop */ const q = (d - m) / d, x = (hip.x - T.x) * q, z = (hip.z - T.z) * q, h = Math.min(.05, (d - m) * .5); f.p.x += x; f.p.z += z; T.x += x; T.z += z; T.y += Math.max(0, h - f.lift); f.lift = f.hop = Math.max(h, f.lift); d = m; } } const h2 = l * l - d * d, need = hip.y - (T.y + Math.sqrt(Math.max(h2, .01))); if (need > cut && !f.lift) cut = need; goal.push([S, s, f, T]);
    }
    // if a leg that carries is too short for the spot it stands on, the hips give way
    this.m.position.y = sit ? 0 : -(this.sink = cut > (this.sink || 0) ? cut : damp(this.sink || 0, cut, 20, dt)); this.m.updateMatrixWorld(true);
    for (const [S, s, f, T] of goal) { const a = f.y * .7 + y * .3; r.limb('thigh' + S, 'shin' + S, 'foot' + S, T, _p.set(Math.sin(a) + .1 * s * Math.cos(y), .05, Math.cos(a) - .1 * s * Math.sin(y)).normalize(), 1); r.orient('foot' + S, _q.setFromAxisAngle(up, f.y).multiply(_r.setFromAxisAngle(ex, f.tilt)), 1); if (f.tilt > .02 && !f.lift) r.orient('toe' + S, _q.setFromAxisAngle(up, f.y), 1); else if (f.tilt > .02) r.orient('toe' + S, _q.setFromAxisAngle(up, f.y).multiply(_r.setFromAxisAngle(ex, f.tilt * .8)), 1); }
  }
  grip(S, o = new V()) { const r = this.rig; r.pos('fing' + S, o); r.pos('hand' + S, _v); return o.lerp(_v, .22); }
}
const SITS = new Set(['bench', 'row', 'sail', 'ride']), ex = new V(1, 0, 0), _v = new V(), _h = new V(), _p = new V(), _q = new THREE.Quaternion(), _r = new THREE.Quaternion();
