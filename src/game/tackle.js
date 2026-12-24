import * as THREE from 'three';
const V = THREE.Vector3, Q = THREE.Quaternion, { clamp, lerp } = THREE.MathUtils, up = new V(0, 1, 0), DOWN = new V(0, -1, 0);
export const LEN = 2.34, BUTT = .335;
/** where the line runs along the blank: distance from the grip, distance below the rod */
const GUIDES = [[.55, .032], [.95, .029], [1.32, .026], [1.66, .024], [1.98, .022], [2.34, .020]], REEL = new V(0, -.028, .083), KNOB = new V(.062, .050, 0), N = 34, S = 26;
/** Rod, reel, float and line as real things: the rod bends under load and springs back, the reel turns, the float swings from the tip. */
export class Tackle {
  constructor(G) {
    const I = G.world.items; this.G = G; this.rod = new THREE.Group(); this.rodM = I.rod; this.rodM.traverse((o) => { if (o.isMesh) { o.geometry = o.geometry.clone(); o.userData.p0 = o.geometry.attributes.position.array.slice(); o.frustumCulled = false; } });
    this.crank = new THREE.Group(); this.crank.position.copy(REEL); this.crank.add(I.reel); this.rotor = new THREE.Group(); this.rotor.position.set(0, .006, REEL.z); this.rotor.add(I.rotor); this.spool = new THREE.Group(); this.spool.position.set(0, .022, REEL.z); this.spool.add(I.spool); this.rod.add(this.rodM, this.crank, this.rotor, this.spool); G.scene.add(this.rod);
    this.bob = I.bobber; this.bob.scale.setScalar(1.35); this.bob.visible = true; G.scene.add(this.bob); this.bobV = new V(); this.tip = new V(0, 3, 0); this.tipV = new V(); this.bx = this.bz = this.vx = this.vz = 0; this.spin = 0; this.spinV = 0; this.arc = Array.from({ length: S + 1 }, () => [0, 0, 1, 0]);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 2 * 3), 3)); const ix = []; for (let i = 0; i < N - 1; i++) { const a = i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } g.setIndex(ix); this.line = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: '#fff6e4', side: THREE.DoubleSide, toneMapped: false })); this.line.frustumCulled = false; G.scene.add(this.line); this.pts = Array.from({ length: N }, () => new V()); this.wasBent = true;
  }
  /** a point of the rod, given straight (x, distance from the grip, z), where the bent rod really has it; rod space */
  bent(x, y, z, o = new V()) {
    if (y <= .1 || this.th < .004) return o.set(x, y, z); const f = clamp((y - .1) / (LEN - .1), 0, 1) * S, i = Math.min(S - 1, f | 0), u = f - i, A = this.arc[i], B = this.arc[i + 1], a = lerp(A[0], B[0], u), h = lerp(A[1], B[1], u), sn = lerp(A[2], B[2], u), cs = lerp(A[3], B[3], u), cx = this.cx, cz = this.cz, r = x * cx + z * cz, s = -x * cz + z * cx;
    const al = a + r * cs; return o.set(al * cx - s * cz, h - r * sn, al * cz + s * cx);
  }
  /** load: 0…1 pull of the line, dir: world direction the line leaves the tip, acc: pitch acceleration of the grip */
  flex(dt, load, dir, acc = 0) {
    const l = dir.clone().applyQuaternion(this.rod.quaternion.clone().invert()), side = Math.hypot(l.x, l.z) || 1e-4, al = Math.atan2(side, l.y), want = Math.min(al, 2.15) * (1 - Math.exp(-2.3 * load)), tx = l.x / side * want, tz = l.z / side * want + clamp(acc * .0062, -.95, .95);
    const n = Math.max(1, Math.ceil(dt / .009)), h = dt / n, w = 26 + load * 10, c = 5.5 + load * 13; for (let i = 0; i < n; i++) { this.vx += ((tx - this.bx) * w * w - this.vx * c) * h; this.vz += ((tz - this.bz) * w * w - this.vz * c) * h; this.bx += this.vx * h; this.bz += this.vz * h; }
    let th = Math.hypot(this.bx, this.bz); if (th > 2.2) { this.bx *= 2.2 / th; this.bz *= 2.2 / th; th = 2.2; } this.th = th; this.cx = th > 1e-5 ? this.bx / th : 0; this.cz = th > 1e-5 ? this.bz / th : 1;
    if (th > .004 || this.wasBent) {
      this.wasBent = th > .004; let a = 0, y = .1; const ds = (LEN - .1) / S; for (let i = 0; i <= S; i++) { const t = th * (i / S) ** 1.55, sn = Math.sin(t), cs = Math.cos(t), A = this.arc[i]; A[0] = a; A[1] = y; A[2] = sn; A[3] = cs; const m = th * ((i + .5) / S) ** 1.55; a += Math.sin(m) * ds; y += Math.cos(m) * ds; }
      this.rodM.traverse((o) => { if (!o.isMesh) return; const P = o.geometry.attributes.position, p0 = o.userData.p0; for (let i = 0; i < P.count; i++) { this.bent(p0[i * 3], p0[i * 3 + 1], p0[i * 3 + 2], _a); P.array[i * 3] = _a.x; P.array[i * 3 + 1] = _a.y; P.array[i * 3 + 2] = _a.z; } P.needsUpdate = true; });
    }
    const old = _b.copy(this.tip); this.rod.localToWorld(this.bent(0, LEN, .020, this.tip)); if (dt > 0) this.tipV.copy(this.tip).sub(old).divideScalar(Math.max(dt, .008));
  }
  /** turn handle, bail and spool; give: metres of line pulled off against the drag this frame */
  turn(dt, give = 0) { this.spin += this.spinV * dt; this.crank.rotation.x = this.spin; this.rotor.rotation.y = -this.spin * 2.6; this.sp = (this.sp || 0) - give * 24; this.spool.rotation.y = this.sp; this.spool.position.y = .022 + .006 * Math.sin(this.spin * .5); }
  knob(o = new V()) { return this.crank.localToWorld(o.copy(KNOB)); }
  /** place on the rod where hook and float are parked while walking */
  keeper(o = new V()) { return this.rod.localToWorld(this.bent(0, .74, .085, o)); }
  /** float hanging free from the tip on L metres of line */
  swing(dt, L) { const b = this.bob.position, n = Math.max(1, Math.ceil(dt / .012)), h = dt / n; for (let i = 0; i < n; i++) { const a = _b.copy(this.tip).addScaledVector(this.tipV, -(dt - h * (i + 1))); this.bobV.y -= 9.8 * h; this.bobV.multiplyScalar(Math.exp(-h * 1.1)); _a.copy(b).addScaledVector(this.bobV, h).sub(a); const l = _a.length(); if (l > L) _a.multiplyScalar(L / l); _a.add(a); this.bobV.copy(_a).sub(b).divideScalar(h).clampLength(0, 26); b.copy(_a); } }
  /** ribbon from the reel through the guides to `ends` (float, hook …). sag: slack in metres of drop */
  draw(cam, ends, sag, float) {
    const P = this.pts; let n = 0; this.rotor.localToWorld(P[n++].set(.027, .052, 0)); for (const [y, z] of GUIDES) this.rod.localToWorld(this.bent(0, y, z, P[n++])); let A = P[n - 1]; const M = N - n - (ends.length - 1) * 2; ends.forEach((E, k) => { const c = k ? 2 : M; for (let i = 1; i <= c; i++) { const u = i / c, q = P[n++]; q.lerpVectors(A, E, u); if (!k) { q.y -= sag * 4 * u * (1 - u) * (1 - .35 * u); if (float) q.y = Math.max(q.y, Math.min(.03, lerp(A.y, E.y, u))); } } A = E; });
    const a = this.line.geometry.attributes.position; for (let i = 0; i < N; i++) { const p = P[i]; _a.copy(P[Math.min(N - 1, i + 1)]).sub(P[Math.max(0, i - 1)]); _b.copy(cam.position).sub(p); const w = Math.max(.0013, _b.length() * .00085); _c.crossVectors(_a, _b); if (_c.lengthSq() < 1e-12) _c.set(1, 0, 0); _c.normalize().multiplyScalar(w); a.setXYZ(i * 2, p.x + _c.x, p.y + _c.y, p.z + _c.z); a.setXYZ(i * 2 + 1, p.x - _c.x, p.y - _c.y, p.z - _c.z); } a.needsUpdate = true;
  }
}
const _a = new V(), _b = new V(), _c = new V(); void Q; void up; void DOWN;
/** let a fish model bend (it must have its own geometry, see Fishing.model): call own() once, then wiggle() every frame. The models carry what moves by itself in _rig:
 *  x breast fins, y lower jaw, z loose ends (whiskers, arms, weed). gape opens the mouth, flap spreads the fins,
 *  droop: out of the water loose ends hang down. */
export function own(g) { g.traverse((o) => { if (o.isMesh) { o.userData.p0 = o.geometry.attributes.position.array.slice(); o.userData.rig = o.geometry.attributes._rig?.array; o.frustumCulled = false; } }); return g; }
/** how each body swims: [strength, waves along the body]; the flounder beats up and down instead of sideways */
const SWIM = { eel: [1, 1.8], squid: [.35, .7], puffer: [.6, .8], moonfish: [.7, .8], tuna: [.8, .8], swordfish: [.8, .8], boot: [0, 1], flounder: [.8, 1.3],
  garfish: [.9, 1.4], gurnard: [.75, 1], lumpfish: [.5, .7], crab: [0, 1], boxfish: [.35, .6], johndory: [.6, .8], octopus: [.3, .7], sturgeon: [.9, 1.2], sailfish: [.8, .8], sunfish: [.25, .5], hammerhead: [1, 1.1], coelacanth: [.7, .9],
  goby: [.7, .9], mullet: [.9, 1], ray: [.35, .7], lobster: [0, 1], cuttlefish: [.15, .6], lionfish: [.5, .8], moray: [1, 1.7], triggerfish: [.45, .7], grouper: [.6, .8], barracuda: [.8, 1], flyingfish: [.8, 1], redfish: [.7, .8], halibut: [.7, 1.2], monkfish: [.6, .8], blueshark: [1, 1.2], viperfish: [.9, 1.3], nautilus: [0, 1], oarfish: [.5, 2] };
export const FLAT = (g) => ['flounder', 'halibut', 'ray'].includes(g.children[0].name);
/** sideways bend of fish c (its length L) at u (0 nose … 1 tail) */
export const bendAt = (c, u, phase, amp) => { const [k, w] = SWIM[c.name] || [1, 1]; return c.userData.L * amp * k * (.18 + u * u) * Math.sin(phase - u * 4.2 * w) * .30; };
export function wiggle(g, phase, amp, { gape = .5 + .5 * Math.sin(phase * .31), flap = 1, droop = 0 } = {}) {
  const c = g.children[0], L = c.userData.L, z1 = c.userData.c.z + L / 2, flat = FLAT(g), fl = flap * (.16 + .30 * Math.sin(phase * .55)), jw = gape * .06, wv = Math.sin(phase * .8) * .25 - droop; g.traverse((o) => { if (!o.isMesh || !o.userData.p0) return; const P = o.geometry.attributes.position, p0 = o.userData.p0; for (let i = 0; i < P.count; i++) { const z = p0[i * 3 + 2], u = clamp((z1 - z) / L, 0, 1), d = bendAt(c, u, phase, amp), r = o.userData.rig, j = i * 3, s = r ? r[j + 2] : 0; P.array[j] = p0[j] + (flat ? 0 : d) + (r ? r[j] * fl + s * Math.sin(phase * .8 + z * 9) * .5 : 0); P.array[j + 1] = p0[j + 1] + (flat ? d : 0) + (r ? s * (wv + Math.cos(phase * .67 + z * 7) * .3) - r[j + 1] * jw : 0); } P.needsUpdate = true; });
}
