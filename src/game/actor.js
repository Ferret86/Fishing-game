import * as THREE from 'three'; import { Rig } from './rig.js'; import { PaintedMaterial } from '../render/PaintedMaterial.js';
const V = THREE.Vector3, { clamp, damp, lerp } = THREE.MathUtils, sin = Math.sin, cos = Math.cos, up = new V(0, 1, 0);
export const angDiff = (a, b) => { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return d; };
/** A villager or the player: procedural walk/run/idle/sit/talk/fish/carry poses, blinking, gaze. */
export class Actor {
  constructor(gltf, faces = {}, scale = 1, sheet = null) {
    this.o = new THREE.Group(); this.m = gltf.scene; this.o.add(this.m); PaintedMaterial.adopt(this.m, { body: { wrap: .3 }, bodyR: { wrap: .3 }, face: { wrap: .42 }, front: { wrap: .42 } }); this.m.traverse((o) => { if (o.isMesh) { o.frustumCulled = false; const l = [].concat(o.material); for (const m of l) if (m.name === 'face') this.face = m; } });
    if (sheet) this.turned = PaintedMaterial.turnable(this.m, sheet);
    this.rig = new Rig(this.m); this.o.scale.setScalar(scale); this.faces = { base: this.face?.map, ...faces }; this.t = Math.random() * 9; this.phase = 0; this.speed = 0; this.yaw = 0; this.mode = 'idle'; this.blinkT = 2; this.look = null; this.lx = this.ly = 0; this.air = 0; this.hands = { L: new V(), R: new V(), w: 0, wl: 0, W: 0, Wl: 0, set: false }; this.talk = 0; this.step = null; this.happy = false; this.pose = {};
    const ra = this.rig.rest, A = ra.armL.wp, B = ra.foreL.wp, C = ra.handL.wp; this.az = -(Math.atan2(B.x - A.x, A.y - B.y) - .17); this.fz = -(Math.atan2(C.x - B.x, B.y - C.y) - Math.atan2(B.x - A.x, A.y - B.y)) - .04;
    if (scale < .9) this.rig.b.head.scale.setScalar(1.24);
  }
  /** the player also has a side and a back shape traced from the drawings; call the result with every camera that looks at her */
  turn(cam) { this.turned?.(cam, this.faceK === 'blink' ? 1 : this.faceK === 'happy' ? 2 : 0); }
  setFace(k) { this.faceK = k; const m = this.faces[k] || this.faces.base; if (this.face && this.face.map !== m) this.face.map = m; }
  update(dt, cam) {
    const r = this.rig, t = (this.t += dt), sp = this.speed, wk = clamp(sp / 1.2, 0, 1), rn = clamp((sp - 2.4) / 1.8, 0, 1); r.clear();
    // relaxed arms out of the A-pose
    r.both('arm', .04, 0, this.az); r.both('fore', -.22, 0, this.fz); r.both('fing', .02, 0, -.35); r.both('thumb', -.1, 0, -.15);
    const br = sin(t * 1.7); r.add('chest', .012 * br); r.both('clav', 0, 0, .015 * br); r.add('hair1', .02 * sin(t * 1.3), 0, .03 * sin(t * .9)); r.add('hair2', .03 * sin(t * 1.5), 0, .05 * sin(t * 1.1));
    if (this.mode === 'sit') { r.both('thigh', -1.45, .10, .05); r.both('shin', 1.35 + .10 * sin(t * 1.4)); r.both('foot', .1); r.add('spine', .06); r.both('arm', -.35, 0, .02); r.both('fore', -.75, 0, -.25); r.hipT.y = -.42 / 1; }
    else {
      const st = lerp(1.38, 2.55, rn); this.phase += dt * sp / st * Math.PI * 2; const p = this.phase, A = lerp(.46, .80, rn) * wk, K = lerp(.85, 1.55, rn) * wk;
      for (const [S, o, s] of [['L', 0, 1], ['R', Math.PI, -1]]) { const x = p + o; r.add('thigh' + S, -A * sin(x) - .10 * wk - .22 * rn); r.add('shin' + S, K * Math.max(0, cos(x + .25)) ** 1.2 + .12 * wk + .16 * rn); r.add('foot' + S, -.32 * wk * sin(x) * (sin(x) > 0 ? 1 : .2) + .30 * wk * Math.max(0, cos(x - .9))); r.add('toe' + S, -.35 * wk * Math.max(0, -sin(x + .4)) * 1); r.add('arm' + S, lerp(.40, .78, rn) * wk * sin(x) + .1 * rn, 0, s * -.02); r.add('fore' + S, -wk * .16 - 1.12 * rn - .16 * wk * Math.max(0, -sin(x)), 0, -.12 * s * rn); r.add('fing' + S, 0, 0, -.8 * rn * s); }
      r.add('hips', .05 * wk + .10 * rn, .10 * wk * sin(p), .035 * wk * cos(p)); r.add('spine', .02 + .10 * rn, -.10 * wk * sin(p)); r.add('chest', .06 * rn, -.13 * wk * sin(p), -.02 * wk * cos(p)); r.add('head', -.05 * wk - .20 * rn, .10 * wk * sin(p)); r.add('hair1', .05 * wk * sin(2 * p) - .10 * rn); r.add('hair2', .10 * wk * sin(2 * p - .7) - .20 * rn, 0, .08 * wk * sin(p));
      const i = 1 - wk; r.add('hips', 0, 0, .028 * i * sin(t * .45)); r.add('spine', 0, 0, -.028 * i * sin(t * .45)); r.both('thigh', 0, .06 * i, .055 * i); r.both('foot', 0, .12 * i); r.add('thighL', -.05 * i, 0, 0); r.add('shinL', .09 * i); r.add('head', 0, .10 * i * sin(t * .37) * sin(t * .11));
      const f = Math.floor((p + .6) / Math.PI); if (f !== this.foot) { this.foot = f; if (sp > .5) this.step?.(rn); }
    }
    if (this.talk > 0) { this.talk -= dt; const k = clamp(this.talk * 3, 0, 1); r.add('head', .05 * k * sin(t * 7), .06 * k * sin(t * 3.1), .05 * k * sin(t * 4.3)); r.add('armR', -.45 * k, 0, 0); r.add('foreR', -.9 * k - .25 * k * sin(t * 5), 0, .3 * k); r.add('chest', .02 * k * sin(t * 5)); }
    if (this.mode === 'fish') { const l = this.lean || 0; r.both('thigh', -.10, .14, .10); r.both('shin', .22); r.both('foot', -.12); r.add('spine', .04 - .24 * l, this.twist || 0); r.add('chest', -.06 * l, (this.twist || 0) * .6); r.both('fing', 0, 0, -1.0); r.both('thumb', 0, 0, -.3); r.add('head', .02 + .16 * l, -(this.twist || 0) * 1.1); }
    if (this.mode === 'show') { r.add('spine', -.05, 0, .03 * sin(t * 1.4)); r.both('fing', 0, 0, -.4); r.add('head', -.03, .08 * sin(t * .8), .08); }
    if (this.mode === 'steer') { r.both('thigh', -.05, .16, .12); r.both('shin', .12); r.both('fing', 0, 0, -.9); r.add('chest', .05, 0, -(this.steer || 0) * .12); r.add('hair1', -.16 * this.boatV, 0, 0); r.add('hair2', -.30 * this.boatV + .06 * sin(t * 9) * this.boatV); }
    if (this.wave > 0) { this.wave -= dt; const k = clamp(this.wave * 3, 0, 1); r.add('armR', -.2 * k, 0, 2.35 * k); r.add('foreR', 0, 0, .5 * k + .4 * k * sin(t * 11)); r.add('fingR', 0, 0, -.3 * k); }
    if (this.look) { const hp = r.pos('head'), d = this.look.clone().sub(hp), y = angDiff(this.o.rotation.y, Math.atan2(d.x, d.z)), x = -Math.atan2(d.y - .04, Math.hypot(d.x, d.z)); const ok = Math.abs(y) < 2 ? 1 : 0; this.lx = damp(this.lx, clamp(x, -.5, .5) * ok, 5, dt); this.ly = damp(this.ly, clamp(y, -1.0, 1.0) * ok, 5, dt); } else { this.lx = damp(this.lx, 0, 4, dt); this.ly = damp(this.ly, 0, 4, dt); }
    r.add('head', this.lx * .7, this.ly * .6); r.add('neck', this.lx * .3, this.ly * .4);
    this.m.position.y = 0; this.o.updateMatrixWorld(true); r.apply(1 - Math.exp(-dt * 16));
    // keep the lower foot planted
    if (this.mode !== 'sit') { const s = this.o.scale.y, y0 = this.o.position.y; let m = 9; for (const n of ['toeL', 'toeR', 'footL', 'footR']) m = Math.min(m, (r.pos(n, _v).y - y0) / s - r.rest[n].wp.y); this.m.position.y = -m + .03 * rn * Math.abs(sin(this.phase + .5)); this.m.updateMatrixWorld(true); }
    const h = this.hands; h.w = damp(h.w, h.W, 11, dt); h.wl = damp(h.wl, h.Wl, 11, dt); if (h.w > .003 || h.wl > .003) { const y = this.o.rotation.y, side = (s) => new V(s * .55, -.8, -.35).applyAxisAngle(up, y).normalize(); r.reach('R', this.o.localToWorld(_v.copy(h.R)).clone(), side(-1), h.w); r.reach('L', this.o.localToWorld(_v.copy(h.L)).clone(), side(1), h.wl); }
    this.blinkT -= dt; if (this.blinkT < -.13) this.blinkT = 1.8 + Math.random() * 3.6; this.setFace(this.blinkT < 0 && !this.happy ? 'blink' : this.happy ? 'happy' : 'base');
  }
  grip(S, o = new V()) { const r = this.rig; r.pos('fing' + S, o); r.pos('hand' + S, _v); return o.lerp(_v, .22); }
}
const _v = new V();
