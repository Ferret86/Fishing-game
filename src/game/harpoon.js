import * as THREE from 'three'; import { FISH } from './data.js'; import { angDiff } from './actor.js';
const V = THREE.Vector3, Q = THREE.Quaternion, { clamp, lerp, damp } = THREE.MathUtils, up = new V(0, 1, 0), ease = (t) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
const N = 30, NEAR = 5.5, FAR = 13.5;
/** a rope drawn as a camera-facing ribbon with a twisted look */
class Cord {
  constructor(scene, w = .010) { this.w = w; this.P = Array.from({ length: N }, () => new V()); const g = new THREE.BufferGeometry(), c = new Float32Array(N * 6), ix = []; g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 6), 3)); for (let i = 0; i < N; i++) for (let k = 0; k < 2; k++) { const s = (k ? .74 : 1) * (i % 2 ? .93 : 1); c.set([.80 * s, .66 * s, .42 * s], (i * 2 + k) * 3); } g.setAttribute('color', new THREE.BufferAttribute(c, 3)); for (let i = 0; i < N - 1; i++) { const a = i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } g.setIndex(ix); this.m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide, toneMapped: false })); this.m.frustumCulled = false; this.m.visible = false; scene.add(this.m); }
  /** through the given points; sag: drop in the first stretch, floor: keep it on the water */
  draw(cam, pts, sag, light) { const P = this.P, last = pts.length - 1, M = N - 1 - (last - 1) * 4; let n = 0; P[n++].copy(pts[0]); for (let k = 0; k < last; k++) { const c = k ? 4 : M; for (let i = 1; i <= c; i++) { const u = i / c, q = P[n++].lerpVectors(pts[k], pts[k + 1], u); if (!k) q.y = Math.max(q.y - sag * 4 * u * (1 - u), Math.min(.10, q.y)); } } const a = this.m.geometry.attributes.position; for (let i = 0; i < N; i++) { const p = P[i]; _a.copy(P[Math.min(N - 1, i + 1)]).sub(P[Math.max(0, i - 1)]); _b.copy(cam.position).sub(p); const w = Math.max(this.w, _b.length() * .0011); _c.crossVectors(_a, _b); if (_c.lengthSq() < 1e-12) _c.set(1, 0, 0); _c.normalize().multiplyScalar(w); a.setXYZ(i * 2, p.x + _c.x, p.y + _c.y, p.z + _c.z); a.setXYZ(i * 2 + 1, p.x - _c.x, p.y - _c.y, p.z - _c.z); } a.needsUpdate = true; this.m.material.color.setScalar(light); }
}
/** The harpoon: carried like a staff, raised beside the ear, thrown at a fish you can see, and hauled back hand over hand on its rope.
 *  It lives inside Fishing and borrows its rod group (hand, holder, ground), the fight and the landing. */
export class Harpoon {
  constructor(F) {
    this.F = F; const G = F.G, m = G.yard?.extra?.harpoon || G.harpoon0; this.ok = !!m; this.oh = 0; this.ph = 0; this.t = 0; this.to = new V(); this.eye = new V(); this.range = NEAR; this.butt = new V(); if (!m) return; const fit = (o) => { const c = o.clone(); c.position.set(0, 0, 0); c.rotation.set(0, 0, 0); c.traverse((x) => (x.frustumCulled = false)); return c; };
    this.m = fit(m); this.g = new THREE.Group(); this.g.add(fit(m)); this.g.visible = false; G.scene.add(this.g); F.rod.add(this.m); const b = new THREE.Box3().setFromObject(fit(m)); this.tip = b.max.y; this.end = b.min.y; this.cord = new Cord(G.scene);
    this.ring = new THREE.Mesh(new THREE.RingGeometry(.30, .37, 28).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#fff3da', transparent: true, opacity: .9, depthWrite: false, toneMapped: false, side: THREE.DoubleSide })); this.ring.renderOrder = 6; this.ring.visible = false; const d = new THREE.Mesh(new THREE.CircleGeometry(.045, 10).rotateX(-Math.PI / 2), this.ring.material); d.renderOrder = 6; this.ring.add(d); G.scene.add(this.ring);
  }
  /** which of the two is in the hand */
  look() { const F = this.F, on = F.spear, T = F.tk, away = F.at === 'away'; for (const o of [T.rodM, T.crank, T.rotor, T.spool]) o.visible = !on; T.line.visible = !on; if (on) F.bob.visible = false; else if (this.was) { F.bob.visible = true; F.bm = 'keep'; } this.was = on; if (this.m) { this.m.visible = on && !away; this.g.visible = on && away; if (!on) { this.cord.m.visible = this.ring.visible = false; } } }
  begin(yaw) { const F = this.F, G = F.G; F.st = 'aim'; F.ct = 0; F.dirY = yaw; F.ang = 0; G.me.mode = 'fish'; G.me.happy = false; this.range = NEAR; this.tilt = 0; G.tip('spear'); }
  /** where the middle of the picture meets the water, as far as the arm reaches */
  target(dt) {
    const F = this.F, G = F.G, c = G.cam, p = G.anchor(), d = _a.set(0, 0, -1).applyQuaternion(c.quaternion); let r = 40; if (d.y < -.03) { const k = (c.position.y - .1) / -d.y; r = Math.hypot(c.position.x + d.x * k - p.x, c.position.z + d.z * k - p.z); if ((c.position.x + d.x * k - p.x) * d.x + (c.position.z + d.z * k - p.z) * d.z < 0) r = 2.4; } const l = Math.hypot(d.x, d.z) || 1; r = clamp(r, 2.4, this.range); this.to.set(p.x + d.x / l * r, 0, p.z + d.z / l * r); return r;
  }
  update(dt, inp) {
    const F = this.F, G = F.G, W = G.world, p = G.anchor(), S = F.st, B = F.build;
    if (S === 'aim') {
      const c = clamp(F.ct / .9, 0, 1); this.range = lerp(NEAR, FAR, ease(c)); G.yaw -= inp.move[0] * dt * 1.3; G.pit = clamp(G.pit + inp.move[1] * dt * -.9, .06, 1.0); F.dirY = G.yaw; const r = this.target(dt), wet = W.ground(this.to.x, this.to.z) < -.25, hit = wet && G.shoal?.at(this.to.x, this.to.z, .10); this.ring.visible = true; this.ring.position.set(this.to.x, .16, this.to.z); this.ring.material.color.set(hit ? '#ff7a2c' : '#fff3da'); this.ring.material.opacity = wet ? .92 : .35; this.ring.scale.setScalar(damp(this.ring.scale.x, (hit ? .85 : 1.1) * (1 + .3 * (1 - c)), 12, dt)); G.ui.charge(c); F.dirY = Math.atan2(this.to.x - p.x, this.to.z - p.z); this.eye.copy(this.to);
      if (inp.hit('cancel')) { F.cancel(); return null; } if (!inp.hold && F.ct > .22) { this.throw(wet, r); } return { P: [-.265 - B.wide, 1.555 + .004 * Math.sin(W.time * 3), -.05 - .06 * c], pit: -Math.atan2(1.45 + p.y - .0, r), yaw: .27 / Math.max(3, r), tw: -.40 - .16 * c, lean: .22 + .16 * c, hip: [-.02, -.05, -.05 - .02 * c], left: 'point', w: 11, load: 0 };
    }
    if (S === 'throw') {
      const t = F.ct, k = this.keys(t); if (t > .20 && F.at === 'hand') this.loose(); if (F.at === 'away') { this.fly += dt; const u = clamp(this.fly / this.dur, 0, 1), g = this.g; _b.copy(g.position); g.position.lerpVectors(this.a0, this.b0, u); g.position.y += Math.sin(u * Math.PI) * this.arc; const d = _c.copy(g.position).sub(_b); if (d.lengthSq() > 1e-6 && u < 1) g.quaternion.slerp(_q.setFromUnitVectors(up, d.normalize()), Math.min(1, dt * 14)); this.eye.copy(g.position); if (u >= 1) { this.strike(); if (F.st !== 'throw') return this.rope(dt, 0, { hold: false }); } } return k;
    }
    if (S === 'pull') {
      // missed: the rope comes home, hand over hand
      const g = this.g, dx = p.x - g.position.x, dz = p.z - g.position.z, l = Math.hypot(dx, dz); this.ph += dt * 1.9; const v = Math.min(9, 4 + F.ct * 7) * (.55 + .45 * Math.abs(Math.sin(this.ph * 6.283))); g.position.x += dx / l * v * dt; g.position.z += dz / l * v * dt; g.position.y = damp(g.position.y, W.water.height(g.position.x, g.position.z) + .02 + (l < 3.2 ? (3.2 - l) * .5 : 0), 6, dt); _c.set(-dx / l, .10 - (l < 3 ? .5 : 0), -dz / l).normalize(); g.quaternion.slerp(_q.setFromUnitVectors(up, _c), Math.min(1, dt * 6)); if (Math.random() < dt * 8) W.water.ripple(g.position.x, g.position.z, .45); F.clicks2(dt); this.eye.copy(g.position); if (l < 1.7 || !(W.ground(g.position.x, g.position.z) < -.1)) { this.home(); F.st = 'off'; G.me.mode = 'idle'; return null; } return this.rope(dt, .35, { hold: true });
    }
    return null;
  }
  /** hand past the ear, body unwinds, arm follows through. */
  keys(t) { const B = this.F.build, b = -B.wide, K = [[0, -.04, -.265 + b, 1.555, -.11, .02, -.56, .38, -.07], [.08, .02, -.28 + b, 1.57, -.17, .02, -.66, .42, -.08], [.20, -.10, -.17 + b * .5, 1.60, .34, .03, .10, -.30, .05], [.32, -.75, -.06, 1.28, .50, .10, .42, -.75, .10], [.75, -.95, -.12 + b * .5, 1.02, .40, .10, .20, -.30, .05]], [pit, x, y, z, yaw, tw, l, hz] = this.F.curve(K, t); return { P: [x, y, z], pit, yaw, tw, lean: l, hip: [0, -.05, hz], left: t < .16 ? 'point' : 'free', w: 34, load: 0 }; }
  throw(wet) { const F = this.F, G = F.G; F.st = 'throw'; F.ct = 0; this.wet = wet; this.ring.visible = false; G.ui.charge(null); G.sfx.whoosh(); }
  /** it leaves the hand */
  loose() { const F = this.F, g = this.g, r = F.rod; g.position.copy(r.position); g.quaternion.copy(r.quaternion); this.a0 = g.position.clone(); F.at = 'away'; F.atK = 0; const d = _a.copy(this.to).sub(this.a0), l = d.length(), dir = d.clone().normalize(); this.b0 = this.to.clone().addScaledVector(dir, -this.tip * .72); this.dur = l / 17 + .06; this.fly = 0; this.arc = l * .035; }
  /** the point goes into the water, with luck into a fish */
  strike() {
    const F = this.F, G = F.G, W = G.world, T = this.to, f = this.wet && G.shoal?.at(T.x, T.z, G.input.touch || G.input.pad ? .14 : .06); if (!this.wet) { G.sfx.creak(); F.st = 'pull'; F.ct = 0; return; } W.splash(T.x, T.z, f ? 1.5 : .8); G.sfx.splash(f ? .9 : .5); G.shoal?.spook(T.x, T.z, f ? 5 : 3.4); if (!f) { F.st = 'pull'; F.ct = 0; this.ph = 0; return; }
    const o = f.o.position; F.take(f.ind); F.st = 'fight'; F.ct = 0; F.zone = W.zone(o.x, o.z); F.dep = W.depth(o.x, o.z); F.bm = 'fish'; F.fp.set(o.x, -.12, o.z); F.len = Math.max(3, F.dist2()); F.len0 = F.len; F.stam = .72; F.tension = .4; F.slack = 0; F.run = 1; F.rt = undefined; F.side = Math.random() < .5 ? -1 : 1; F.ang = 0; F.over = 0; F.held0 = true; F.pu = 0; F.jump = 0; F.yank = 1; F.near = 0; F.fv.set(0, 0, 0); F.fh = f.yaw; F.roll = 0; F.beat = 0; F.rf = F.hooked(f.ind); F.rf.position.set(o.x, -.2, o.z); G.shoal.drop(f); this.ph = 0; this.dir = new V(o.x - G.anchor().x, 0, o.z - G.anchor().z).normalize(); G.input.rumble?.(.7, 160); G.tip('haul');
  }
  /** stuck in the back of the hooked fish */
  ride() { const F = this.F, f = F.rf, p = F.G.anchor(); if (!f) return; _a.set(0, f.userData.half * .55, 0).applyQuaternion(f.quaternion).add(f.position); this.dir.lerp(_b.set(_a.x - p.x, 0, _a.z - p.z).normalize(), .1).setY(0).normalize(); const w = .10 * Math.sin(F.beat * .5); _c.set(this.dir.x * .74 + w * this.dir.z, -.66, this.dir.z * .74 - w * this.dir.x).normalize(); this.g.quaternion.setFromUnitVectors(up, _c); this.g.position.copy(_a).addScaledVector(_c, .06 - this.tip); this.eye.copy(F.fp); }
  /** body pose while hauling; give: how hard it pulls */
  rope(dt, T, inp, my = 0, mx = 0) { const s = Math.sin(this.ph * 6.283 * 2) * (inp.hold ? 1 : .2), back = clamp(.15 + T * .8 + .10 * s + .2 * my, 0, 1.15); return { P: [-.2, 1.1, .3], pit: 1.2, yaw: 0, tw: .16 * Math.sin(this.ph * 6.283) - mx * .25, lean: back, hip: [mx * .03, -.06 - .05 * back, .02 - .09 * back], left: 'rope', w: 9, load: 0 }; }
  /** back into the hand from wherever it is */
  home() { const F = this.F; if (F.at !== 'away') return; F.from0.p.copy(this.g.position); F.from0.q.copy(this.g.quaternion); F.at = 'hand'; F.atK = 0; F.wk = 0; this.g.visible = false; }
  cancel() { this.ring.visible = false; this.F.G.ui.charge(null); if (this.F.at === 'away') this.home(); }
  /** overhand grip beside the ear: thumb towards the butt */
  overhand(me, P, d, w) { const F = this.F, y = me.o.rotation.y, B = F.build; F.clasp(me, 'R', P, d.clone().negate(), new V(.92, .38, 0).applyAxisAngle(up, y), B.th, new V(-.75, -.60, -.30), w, .10); }
  get roping() { const S = this.F.st; return this.F.spear && this.F.at === 'away' && (S === 'fight' || S === 'pull'); }
  /** both hands on the rope, one pulling while the other reaches */
  hands(me, dt) {
    const F = this.F, y = me.o.rotation.y, B = F.build, C = _a.set(-.02, 1.10 - me.wide * .03, .16 + B.belly * .8).applyMatrix4(me.rig.delta('chest')).clone(), E = this.tail(new V()), r = E.clone().sub(C).normalize(); r.y = Math.max(r.y, -.42); r.normalize(); this.hw = damp(this.hw || 0, 1, 12, dt); const at = {};
    for (const [S, o, s] of [['R', 0, -1], ['L', .5, 1]]) { const q = (this.ph + o) % 1, pull = q < .56, u = pull ? 1 - q / .56 : ease((q - .56) / .44), pt = C.clone().addScaledVector(r, .05 + .36 * u); if (!pull) { const l = Math.sin((q - .56) / .44 * Math.PI); pt.y += .05 * l; pt.addScaledVector(_b.set(s, 0, 0).applyAxisAngle(up, y), .05 * l); } F.clasp(me, S, pt, r, new V(-s * .55, .80, 0).applyAxisAngle(up, y), .016, new V(s * .75, -.80, -.25), this.hw, .45); at[S] = pt; } F.wr = 0; F.wk = 0; F.wl = this.hw; F.lm = 'free'; this.far = at.R.distanceTo(C) > at.L.distanceTo(C) ? [at.R, at.L] : [at.L, at.R]; F.L.H.copy(at.L).sub(me.o.position).applyAxisAngle(up, -y);
  }
  /** the loose end below the hand: hangs in a bow and swings behind the movement */
  slackEnd(h) { const y = this.F.G.me.o.rotation.y, w = Math.sin(this.t * 5.1) * .03 * (1 + (this.hw || 0)); return [[.035, -.16, .045], [.02 + w * .6, -.32, .035], [-.045 + w, -.44, -.01], [-.12 + w * 1.4, -.49, -.05]].map(([x, d, z], i) => (this.sl ||= [0, 1, 2, 3].map(() => new V()))[i].set(x, d, z).applyAxisAngle(up, y).add(h)); }
  tail(o) { return this.g.localToWorld(o.set(0, this.end + .06, 0)); }
  attach(dt, cam) {
    const F = this.F, G = F.G; this.look(); if (!this.m) return; if (!F.spear) return; const S = F.st, me = G.me; this.t += dt; const oh = S === 'aim' || (S === 'throw' && F.at === 'hand') ? 1 : 0; this.oh = damp(this.oh, oh, oh ? 11 : 9, dt); if (!this.roping) this.hw = 0; if (S !== 'aim') this.ring.visible = false; this.m.position.y = damp(this.m.position.y, F.at === 'holder' ? .52 : S === 'off' || S === 'show' ? .16 : 0, 9, dt); if (S === 'fight' && F.at === 'away') this.ride(); if (S === 'land' && F.at === 'away') this.home();
    const on = F.at === 'away'; this.cord.m.visible = on; if (!on) return; this.g.updateMatrixWorld(true); const E = this.tail(_d), L = me.rig.pos('fingL', new V()), pts = this.roping && this.far ? [E, this.far[0], this.far[1], ...this.slackEnd(this.far[1])] : [E, L, ...this.slackEnd(L)], len = E.distanceTo(pts[1]); this.cord.draw(cam, pts, S === 'fight' ? .05 * len * (1 - Math.min(1, F.tension * 1.8)) : S === 'throw' ? .06 * len : .03 * len, lerp(1, .34, G.world.night));
  }
}
const _a = new V(), _b = new V(), _c = new V(), _d = new V(), _e = new V(), _q = new Q(); void FISH; void angDiff;
