import * as THREE from 'three'; import { PaintedMaterial } from '../render/PaintedMaterial.js'; import { BOATS, FLEET } from './data.js'; import { angDiff } from './actor.js'; import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
const V = THREE.Vector3, { clamp, damp, lerp } = THREE.MathUtils, ease = (t) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
/** the islands on the horizon, as ellipses: x, z, half width, half depth */
export const ISLES = [[-120, 170, 46], [-70, 210, 30], [60, 220, 52], [140, 160, 38], [175, 60, 44], [-170, 70, 50], [0, 260, 26], [-150, -60, 60], [150, -70, 60]].map(([x, z, w]) => [x, z, w * 1.2, w * .6]);
/** distance to the nearest island shore, roughly, in metres */
export const shore = (x, z) => Math.min(...ISLES.map(([a, b, w, d]) => { const l = Math.hypot((x - a) / w, (z - b) / d); return (l - 1) * Math.hypot(x - a, z - b) / (l || 1); }));
/** Clementine was built before the others and carries no plan of her own. Points are [x, up, forward], seats [x, up, forward, yaw, height of the seat] */
const CLEM = { L: 5.8, W: 2.25, hull: [[0, 2.6], [.7, 1.6], [-.7, 1.6], [1, 0], [-1, 0], [.9, -2.5], [-.9, -2.5]], seat: [0, .12, .33], yaw: 0, sit: 0, stand: [.02, .13, -1.62], guests: [[.40, .13, -2.02, 0, .46], [-.40, .13, -2.02, 0, .46], [0, .13, 1.62, 0, 0]], wheel: [0, 1.14, .775, .45], holder: [-.85, .62, -1.90] };
const OPT = { metal: { sheen: .16, gloss: 30 }, window: { sheen: .12, gloss: 60 }, lampglass: { glow: .3 }, sail: { wrap: .5 } };
/** hull and moving parts of every type, kept once and cloned for whoever needs one */
export class Yard {
  constructor(A) {
    this.lamps = new Set(); this.kit = {}; const put = (id, name, o) => { const k = (this.kit[id] ??= { parts: {} }); if (name) k.parts[name] = o; else k.hull = o; };
    for (const g of [A.boat, A.fleet]) if (g) { PaintedMaterial.adopt(g.scene, OPT); g.scene.updateMatrixWorld(true); for (const o of [...g.scene.children]) { if (g === A.boat) put('clementine', o.name === 'boat' ? '' : 'wheel', o); else { const [id, part] = o.name.split('_'); if (BOATS[id]) put(id, part, o); else (this.extra ??= {})[o.name] = o; } o.traverse((m) => { if (!m.isMesh) return; for (const x of [].concat(m.material)) { if (x.name === 'lampglass') this.lamps.add(x); if (/^(metal|rope|signs|window|lampglass)$/.test(x.name)) { m.castShadow = false; /* fittings: their shadows are too small to see */ if (/^(metal|signs)$/.test(x.name)) m.layers.set(1); /* and so are their reflections: the mirror only looks at layer 0 */ } } if (/_lid$/.test(o.name)) { m.material = LID; m.renderOrder = 1; m.castShadow = m.receiveShadow = false; } }); } }
    for (const id in this.kit) { const h = this.kit[id].hull, s = h?.userData.spec; this.kit[id].spec = id === 'clementine' ? CLEM : typeof s === 'string' ? JSON.parse(s) : s; }
  }
  build(id) { const k = this.kit[id], root = new THREE.Group(), P = {}; root.add(k.hull.clone()); for (const n in k.parts) { const o = k.parts[n].clone(), g = new THREE.Group(); if (id === 'clementine') g.position.set(...k.spec.wheel.slice(0, 3)); else g.position.copy(o.position); o.position.set(0, 0, 0); g.add(o); root.add(g); P[n] = g; } if (P.wheel) P.wheel.rotation.set(Math.PI / 2 - (k.spec.wheel[3] ?? .45), 0, 0); return { root, P, spec: k.spec }; }
}
/** writes only depth: keeps the sea out of open boats. Drawn after boats and people, before the water */
const LID = new THREE.MeshBasicMaterial({ colorWrite: false }); LID.name = 'lid';
/** One boat of any type: handling with inertia, oars, sail or engine, bobbing, wake, grounding. Yours and those of other players are the same thing. */
export class Boat {
  constructor(G, id, owner = null) {
    this.G = G; this.id = id; this.k = BOATS[id]; this.owner = owner; const { root, P, spec } = G.yard.build(id); this.m = root; this.P = P; this.spec = spec; this.o = new THREE.Group(); this.o.add(root); G.scene.add(this.o); this.wheel = P.wheel; this.turn = this.v = this.w = this.roll = this.pitch = this.th = 0; this.ph = .5; this.aL = this.aR = 0; this.dip = 0; this.boom = 0; this.yaw = 0; if (P.rudder) { const b = new THREE.Box3().setFromObject(P.rudder); this.tillerTip = this.reachOf(P.rudder); void b; } this.moor();
  }
  /** foremost point of a part: where the hand goes */
  reachOf(g) { const q = new V(0, 0, -9), v = new V(); g.updateWorldMatrix(true, true); const inv = g.matrixWorld.clone().invert(); g.traverse((o) => { if (!o.isMesh) return; const P = o.geometry.attributes.position; for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld).applyMatrix4(inv); if (v.z > q.z) q.copy(v); } }); q.z -= .07; q.x = 0; return q; }
  get L() { return this.spec.L; }
  moor() { const [x, z, y] = this.k.moor; this.o.position.set(x, 0, z); this.yaw = y; this.v = this.w = this.aL = this.aR = 0; }
  /** where somebody belongs: seat -1 is the helm. up: on their feet, for fishing */
  place(seat, up) { const s = this.spec; if (seat < 0) return up ? { p: _p.set(...s.stand), yaw: s.yaw || 0, sit: 0 } : { p: _p.set(...s.seat), yaw: s.yaw || 0, sit: s.sit || 0 }; const i = seat % s.guests.length, g = s.guests[i], st = up && s.gstand?.[i]; if (st) return { p: _p.set(...st), yaw: 0, sit: 0 }; return { p: _p.set(g[0], g[1], g[2]), yaw: g[3] || 0, sit: up ? 0 : g[4] || 0 }; }
  /** put somebody in that place. Seats are given as the floor under the hips; the feet go in front of it, further on low thwarts. Without dt at once, with dt they move over */
  host(a, seat, up, build, dt) {
    const q = this.place(seat, up); if (q.sit) { a.seatY = q.sit; a.seatR = build.seat[0]; a.seatB = build.seat[1] + Math.max(0, .45 - q.sit) * .9; q.p.x += Math.sin(q.yaw) * a.seatB; q.p.z += Math.cos(q.yaw) * a.seatB; }
    a.bp ??= new V(); if (a.bo !== this || !dt) a.bp.copy(q.p); else a.bp.lerp(q.p, 1 - Math.exp(-dt * 5)); a.bo = this; this.world(a.bp, a.o.position); return q;
  }
  world(p, o = new V()) { return this.o.localToWorld(o.copy(p)); }
  free(x, z, y) {
    const W = this.G.world, s = Math.sin(y), c = Math.cos(y), others = this.G.hulls(this); for (const [u, f] of this.spec.hull) { const px = x + c * u + s * f, pz = z - s * u + c * f; if (((Math.abs(px) < 46 && pz < 46) || pz > 46) && W.ground(px, pz) > -.55) return false; if (pz < -30 && (Math.abs(px) < 90 || pz < -130)) return false; if (Math.abs(px) + pz > 90) for (const [a, b, w, d] of ISLES) if (((px - a) / w) ** 2 + ((pz - b) / d) ** 2 < 1) return false; }
    for (const b of others) { const d = Math.hypot(b.o.position.x - x, b.o.position.z - z); if (d > (b.L + this.L) / 2) continue; const now = Math.hypot(b.o.position.x - this.o.position.x, b.o.position.z - this.o.position.z); if (d < now && this.gap(b, x, z, y) < 0) return false; } return true;
  }
  /** room between two hulls, each taken as a rounded bar */
  gap(b, x, z, y) { let m = 9; const h = this.L / 2 - this.spec.W / 2, H = b.L / 2 - b.spec.W / 2, sy = Math.sin(b.yaw), cy = Math.cos(b.yaw); for (let i = -2; i <= 2; i++) { const px = x + Math.sin(y) * h * i / 2 - b.o.position.x, pz = z + Math.cos(y) * h * i / 2 - b.o.position.z, f = clamp(px * sy + pz * cy, -H, H); m = Math.min(m, Math.hypot(px - sy * f, pz - cy * f)); } return m - (this.spec.W + b.spec.W) / 2 * .94; }
  update(dt, inp, driving) { if (driving) this.drive(dt, inp); else { this.w = damp(this.w, 0, 3, dt); this.th = damp(this.th, 0, 4, dt); this.turn = damp(this.turn, 0, 3.2, dt); this.aL = damp(this.aL, 0, 3, dt); this.aR = damp(this.aR, 0, 3, dt); this.v *= Math.exp(-dt * 1.3); } this.move(dt, driving); this.float(dt); this.animate(dt); }
  drive(dt, inp) {
    const K = this.k, th = -inp.move[1], st = -inp.move[0], W = this.G.world; let push = th > 0 ? th : th * .6, grip = clamp(Math.abs(this.v) * .5 + .28 * Math.abs(th), 0, 1); this.th = damp(this.th, Math.abs(th), 4, dt); this.turn = damp(this.turn, inp.move[0] * 1.5, 3.2, dt);
    if (K.drive === 'oars') { const k = (a, b) => damp(a, clamp(b, -1, 1), 5, dt); this.aL = k(this.aL, th - st * .85); this.aR = k(this.aR, th + st * .85); const p = this.pull(); push = th * p * 2.1; grip = .35 + .9 * p; }
    if (K.drive === 'sail') { const d = Math.abs(angDiff(this.yaw, W.wind)); push *= lerp(.82, 1, clamp(d / 1.5, 0, 1)) * lerp(1, .42, ease((d - 1.7) / 1.4)); grip = clamp(Math.abs(this.v) * .5 + .30, 0, 1); }
    this.v += push * K.acc * dt; this.w = damp(this.w, st * grip * K.turn * (this.v < -.1 ? -1 : 1), 3, dt); this.v *= Math.exp(-dt * K.drag); this.v = clamp(this.v, -K.v * .22, K.v);
  }
  /** how hard the blades bite at this moment of the stroke */
  pull() { return this.ph < .44 ? Math.sin(this.ph / .44 * Math.PI) : 0; }
  move(dt, driving) {
    const o = this.o, G = this.G, y = this.yaw + this.w * dt, x = o.position.x + Math.sin(y) * this.v * dt, z = o.position.z + Math.cos(y) * this.v * dt;
    if (driving || Math.abs(this.v) > .05) { if (this.free(x, z, y)) { this.yaw = y; o.position.x = x; o.position.z = z; } else if (this.free(x, z, this.yaw)) { o.position.x = x; o.position.z = z; } else if (!this.glance(dt)) { if (Math.abs(this.v) > 1.2) { G.sfx.creak(); G.sfx.splash(.4); } this.v *= -.35; } }
    const R = this.k.R, l = Math.hypot(o.position.x, o.position.z - 30); this.edge = l > R - 6; if (l > R) { o.position.x *= R / l; o.position.z = 30 + (o.position.z - 30) * R / l; this.v *= .9; }
  }
  /** touching something at an angle: the hull slides off to the freer side and slows down */
  glance(dt) { const o = this.o.position, f = Math.sign(this.v) || 1; for (const s of this.sl === -1 ? [-1, 1] : [1, -1]) for (const q of [.35, 1]) { const y = this.yaw + s * f * dt * 1.1 * q, v = this.v * (1 - .7 * q), x = o.x + Math.sin(y) * v * dt + Math.cos(this.yaw) * s * dt * .9 * q, z = o.z + Math.cos(y) * v * dt - Math.sin(this.yaw) * s * dt * .9 * q; if (this.free(x, z, y)) { if (Math.abs(this.v) > 1.8 && !(this.rub > 0)) { this.G.sfx.creak(); this.G.sfx.splash(.3); } this.rub = .6; this.sl = s; this.yaw = y; o.x = x; o.z = z; this.v *= Math.exp(-dt * 2.2); return true; } } return false; }
  float(dt) { this.rub = Math.max(0, (this.rub || 0) - dt);
    const o = this.o, W = this.G.world, H = W.water, t = W.time, s = Math.sin(this.yaw), c = Math.cos(this.yaw), p = o.position, a = this.L * .35, b = this.spec.W * .45, K = this.k, hf = H.height(p.x + s * a, p.z + c * a), hb = H.height(p.x - s * a, p.z - c * a), hl = H.height(p.x + c * b, p.z - s * b), hr = H.height(p.x - c * b, p.z + s * b), sail = K.drive === 'sail' ? -Math.sin(angDiff(this.yaw, W.wind)) * .13 * clamp(this.v / 3, .15, 1) : 0;
    p.y = (hf + hb) / 2 + .02 * Math.sin(t * 1.3) + .03; const surge = K.drive === 'oars' ? .020 * Math.cos(this.ph * 6.283) * Math.max(Math.abs(this.aL), Math.abs(this.aR)) : 0; this.pitch = damp(this.pitch, -(hf - hb) / (2 * a) * 1.4 - clamp(this.v * .09 / this.L, 0, .10) - .012 * K.bob * Math.sin(t * 1.1) + surge, 4, dt); this.roll = damp(this.roll, (hl - hr) / (2 * b) + this.w * this.v * (K.drive === 'wheel' ? .022 : -.02) + .022 * K.bob * Math.sin(t * 1.45) + sail, 4, dt); o.rotation.set(this.pitch, this.yaw, this.roll, 'YXZ'); this.still = false;
  }
  animate(dt) {
    const P = this.P, G = this.G, W = G.world, near = this.near !== false; if (P.wheel) P.wheel.rotation.y = -this.turn;
    if (P.oarL) {
      const m = Math.max(Math.abs(this.aL), Math.abs(this.aR)), p0 = this.ph; if (m > .06) { this.ph = (this.ph + dt * (.40 + .24 * m)) % 1; this.idle = 0; } else if (this.ph > .02 && this.ph < .97) this.ph = Math.min(.985, this.ph + dt * .5); const f = this.ph, on = f < .44, u = on ? ease(f / .44) : 1 - ease((f - .44) / .56), work = clamp(m * 2.5, 0, 1);
      this.sweep = lerp(.72, -.52, u); this.work = damp(this.work || 0, work, 5, dt); const wet = on ? Math.min(1, Math.sin(clamp(f / .44, 0, 1) * Math.PI) * 2.4) : 0;
      const G2 = this.owner, rows = G2 ? G2.s?.m === 'row' : G.helm && G.veh === this && !G.fishing.active; this.ship = damp(this.ship ?? 1, rows ? 0 : 1, 5, dt); // nobody rowing: the oars lie alongside
      for (const [n, s, a] of [['oarL', 1, this.aL], ['oarR', -1, this.aR]]) { const k = clamp(Math.abs(a) * 1.4, 0, 1) * Math.sign(a) * this.work, g = P[n], tilt = lerp(.20, lerp(.24, .46, wet), Math.abs(k)); g.rotation.set((1 - wet) * (on ? 0 : Math.sin((f - .44) / .56 * Math.PI)) * 1.25 * Math.abs(k) * s, lerp(-this.sweep * k * s, 1.44 * s, this.ship), lerp(-tilt * s, .03 * s, this.ship), 'YZX'); if (near && Math.abs(k) > .3 && ((p0 < .04 && f >= .04) || (p0 < .40 && f >= .40))) { _q.set(s * 1.3, 0, 0).applyEuler(g.rotation).add(g.position); this.world(_q, _q); W.water.ripple(_q.x, _q.z, .55); if (f > .2) W.splash(_q.x, _q.z, .10); } }
      if (near && this.work > .3 && p0 < .04 && f >= .04) { G.sfx.oar?.(); }
    }
    if (P.sail) { const d = angDiff(this.yaw, W.wind), a = -Math.sign(Math.sin(d) || 1) * lerp(1.30, .16, ease(Math.abs(d) / 2.7)), idle = this.v < .15 && !this.th; this.boom = damp(this.boom, idle ? a * .25 : a, 1.6, dt); const fl = .03 * Math.sin(W.time * 5.3) * (idle ? 1 : .35); P.sail.rotation.y = this.boom + fl; if (P.jib) P.jib.rotation.y = this.boom * .55 - fl; if (P.rudder) P.rudder.rotation.y = damp(P.rudder.rotation.y, this.turn * .36, 6, dt); }
    const b = this.o; b.updateMatrixWorld(true); if (this.v > 3 && near && Math.random() < dt * 14) { const k = Math.random() < .5 ? 1 : -1, s = Math.sin(this.yaw), c = Math.cos(this.yaw), f = this.L * .28, x = (this.spec.W * .55 + .1) * k; W.splash(b.position.x + s * f + c * x, b.position.z + c * f - s * x, .12); }
  }
  show(on) { if (this.o.visible !== on) this.o.visible = on; }
  remove() { this.G.scene.remove(this.o); }
}
/** Buoys and rocks further out. [kind, x, z, yaw]; half axes of what cannot be sailed through */
const MARKS = [['buoy_red', -11, 57, 0], ['buoy_green', 11, 57, 0], ['buoy_red', -15, 96, 1], ['buoy_green', 15, 96, 2], ['bellbuoy', 27, 130, 0], ['bellbuoy', -36, 238, 1], ['skerry', 43, 76, .5], ['skerry', -52, 100, 2.4], ['skerry', -28, 152, 1.2], ['skerry', 94, 122, 3.6], ['skerry', -98, 112, .2], ['skerry', 9, 186, 5.1], ['skerry', 122, 252, 2], ['skerry', -138, 262, 4.2]], SIZE = { skerry: [7, 4.9], bellbuoy: [1.4, 1.4] };
/** Buoys that swim on their chain, bell buoys and skerries. */
export class Marks {
  constructor(G) { this.G = G; this.list = []; this.t = 3; const X = G.yard.extra || {}; G.world.rocks = []; for (const [k, x, z, y] of MARKS) { if (!X[k]) continue; const o = X[k].clone(), [a, b] = SIZE[k] || [.75, .75]; o.position.set(x, 0, z); o.rotation.y = y; G.scene.add(o); if (k !== 'skerry') { this.list.push({ o, k, y, a: x, x, z, dx: 0, dz: 0, vx: 0, vz: 0, r: a }); continue; } G.world.rocks.push([x, z, a, b, Math.sin(y), Math.cos(y)]); (this.sk ??= []).push(o); G.scene.remove(o); }
    // the skerries never move: one mesh per paint instead of seven per rock
    const by = new Map(); for (const o of this.sk || []) { o.updateMatrixWorld(true); o.traverse((m) => { if (m.isMesh) by.set(m.material, [...(by.get(m.material) || []), m.geometry.clone().applyMatrix4(m.matrixWorld)]); }); } this.sk = [...by].map(([m, g]) => { const o = new THREE.Mesh(mergeGeometries(g), m); o.name = 'skerry'; o.receiveShadow = true; o.matrixAutoUpdate = false; G.scene.add(o); return o; }); }
  /** a hull pushes a buoy aside; its chain brings it back */
  nudge(m, dt) {
    const G = this.G; let hit = 0; for (const b of G.hulls()) { const p = b.o.position, H = b.L / 2 - b.spec.W / 2, s = Math.sin(b.yaw), c = Math.cos(b.yaw), x = m.x + m.dx, z = m.z + m.dz, f = clamp((x - p.x) * s + (z - p.z) * c, -H, H), ex = x - p.x - s * f, ez = z - p.z - c * f, d = Math.hypot(ex, ez) || .01, R = b.spec.W / 2 + m.r * .8; if (d < R) { const q = (x - p.x) * c - (z - p.z) * s >= 0 ? 1 : -1, u = Math.min(R - d, dt * (Math.abs(b.v) + 1.5)); m.dx += c * q * u + s * Math.sign(b.v) * u * .3; m.dz += -s * q * u + c * Math.sign(b.v) * u * .3; const push = Math.abs(b.v) * .5 + .3; m.vx += (c * q * push - m.vx) * .5; m.vz += (-s * q * push - m.vz) * .5; hit = Math.max(hit, Math.abs(b.v)); } }
    if (hit > .6 && !(m.quiet > 0)) { m.quiet = 1.6; if (m.k === 'bellbuoy') G.sfx.bell(.9); else { G.sfx.creak(); G.sfx.splash(.35); } } m.quiet = Math.max(0, (m.quiet || 0) - dt);
    m.vx += (-m.dx * 1.1 - m.vx * 1.3) * dt; m.vz += (-m.dz * 1.1 - m.vz * 1.3) * dt; m.dx += m.vx * dt; m.dz += m.vz * dt; const l = Math.hypot(m.dx, m.dz); if (l > 3.4) { m.dx *= 3.4 / l; m.dz *= 3.4 / l; } m.o.position.x = m.x + m.dx; m.o.position.z = m.z + m.dz;
  }
  update(dt) { const G = this.G, W = G.world, t = W.time, p = G.me.o.position; let d = 60; const close = G.world.rocks.some((r) => Math.hypot(r[0] - p.x, r[1] - p.z) < 48); for (const m of this.sk) m.castShadow = close; for (const m of this.list) { const { o, k, y, a } = m, q = o.position; this.nudge(m, dt); q.y = W.water.height(q.x, q.z) + .03 * Math.sin(t * 1.2 + a); const s = k === 'bellbuoy' ? .09 : .13; o.rotation.set(s * Math.sin(t * 1.05 + a) + clamp(m.vz * .16 + m.dz * .10, -.6, .6), y, s * Math.sin(t * .83 + a * 2) - clamp(m.vx * .16 + m.dx * .10, -.6, .6), 'ZXY'); if (k === 'bellbuoy') d = Math.min(d, Math.hypot(q.x - p.x, q.z - p.z)); } if ((this.t -= dt) < 0) { this.t = 2.2 + Math.random() * 3; if (d < 60 && G.state === 'play') G.sfx.bell((1 - d / 60) ** 1.6); } }
}
export { FLEET };
const _p = new V(), _q = new V();
