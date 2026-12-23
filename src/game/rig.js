import * as THREE from 'three';
const Q = THREE.Quaternion, V = THREE.Vector3, M = THREE.Matrix4, clamp = THREE.MathUtils.clamp;
const e = new THREE.Euler(), q = new Q(), q2 = new Q(), a = new V(), b = new V(), c = new V(), d = new V(), p = new V(), n1 = new V(), n2 = new V();
/** Skeleton wrapper: rotations are given in character axes (x = her left, y up, z forward) no matter how the bones are rolled. */
export class Rig {
  constructor(root) {
    this.root = root; this.b = {}; this.rest = {}; root.updateMatrixWorld(true); const inv = new M().copy(root.matrixWorld).invert();
    root.traverse((o) => { if (o.isBone) { const m = new M().multiplyMatrices(inv, o.matrixWorld), w = new Q().setFromRotationMatrix(m); this.b[o.name] = o; this.rest[o.name] = { q: o.quaternion.clone(), w, wi: w.clone().invert(), p: o.position.clone(), mi: m.clone().invert(), wp: new V().setFromMatrixPosition(m) }; } });
    this.names = Object.keys(this.b); this.cur = {}; this.tgt = {}; for (const n of this.names) { this.cur[n] = [0, 0, 0]; this.tgt[n] = [0, 0, 0]; } this.hip = new V(); this.hipT = new V();
  }
  clear() { for (const n of this.names) this.tgt[n].fill(0); this.hipT.set(0, 0, 0); }
  add(n, x = 0, y = 0, z = 0) { const r = this.tgt[n]; r[0] += x; r[1] += y; r[2] += z; }
  /** same pose on both sides, mirrored */
  both(n, x = 0, y = 0, z = 0) { this.add(n + 'L', x, y, z); this.add(n + 'R', x, -y, -z); }
  apply(k = 1) {
    for (const n of this.names) { const r = this.rest[n], u = this.cur[n], t = this.tgt[n]; for (let i = 0; i < 3; i++) u[i] += (t[i] - u[i]) * k; q.setFromEuler(e.set(u[0], u[1], u[2])); this.b[n].quaternion.copy(r.q).multiply(r.wi).multiply(q).multiply(r.w); }
    this.hip.lerp(this.hipT, k); const h = this.b.hips; h.position.copy(this.rest.hips.p).add(this.hip); this.root.updateMatrixWorld(true);
  }
  pos(n, o = new V()) { return o.setFromMatrixPosition(this.b[n].matrixWorld); }
  /** world matrix that carries a point given in rest-pose character space along with bone n */
  delta(n, o = new M()) { return o.multiplyMatrices(this.b[n].matrixWorld, this.rest[n].mi); }
  turn(bone, w) { bone.parent.getWorldQuaternion(q2); bone.getWorldQuaternion(q); q.premultiply(w); bone.quaternion.copy(q2.invert()).multiply(q); bone.updateMatrixWorld(true); }
  /** two-bone IK in world space for the bones A→B→C. target: where C should be, pole: direction the middle joint should point, w: weight */
  limb(nA, nB, nC, target, pole, w = 1) {
    if (w < .002) return; const A = this.b[nA], B = this.b[nB]; this.pos(nA, a); this.pos(nB, b); this.pos(nC, c); const t = d.copy(c).lerp(target, w);
    const l1 = a.distanceTo(b), l2 = b.distanceTo(c), dir = n1.copy(t).sub(a), L = clamp(dir.length(), .08, (l1 + l2) * .995); dir.normalize(); const ca = clamp((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1), sa = Math.sqrt(1 - ca * ca);
    const per = n2.copy(b).sub(a).normalize().multiplyScalar(1 - w).addScaledVector(pole, w); per.addScaledVector(dir, -per.dot(dir)).normalize(); const E = p.copy(a).addScaledVector(dir, l1 * ca).addScaledVector(per, l1 * sa), T = a.clone().addScaledVector(dir, L), r = new Q();
    this.turn(A, r.setFromUnitVectors(b.sub(a).normalize(), E.clone().sub(a).normalize())); this.pos(nB, b); this.pos(nC, c); this.turn(B, r.setFromUnitVectors(c.sub(b).normalize(), T.sub(b).normalize()));
  }
  /** S: 'L' | 'R', target: wrist position */
  reach(S, target, pole, w = 1) {
    const A = this.pos('arm' + S, new V()), C = this.b['clav' + S], D = target.clone().sub(A), over = (D.length() - this.arm(S) * .965) * w; // too far for the arm alone: the shoulder comes along
    if (C && over > 0) { const s = A.clone().sub(this.pos('clav' + S, new V())), g = s.clone().addScaledVector(D.normalize(), Math.min(over * 1.5, .11)); this.turn(C, new Q().setFromUnitVectors(s.normalize(), g.normalize())); }
    this.limb('arm' + S, 'fore' + S, 'hand' + S, target, pole, w);
  }
  arm(S) { return (this.al ??= {})[S] ??= this.rest['arm' + S].wp.distanceTo(this.rest['fore' + S].wp) + this.rest['fore' + S].wp.distanceTo(this.rest['hand' + S].wp); }
  /** direction the forearm will have when the wrist is at H */
  fore(S, H, pole) { const A = this.pos('arm' + S, new V()), l1 = this.rest['arm' + S].wp.distanceTo(this.rest['fore' + S].wp), l2 = this.arm(S) - l1, D = H.clone().sub(A), l = clamp(D.length(), .1, (l1 + l2) * .995); D.normalize(); const ca = clamp((l1 * l1 + l * l - l2 * l2) / (2 * l1 * l), -1, 1), pp = pole.clone().addScaledVector(D, -pole.dot(D)).normalize(); A.addScaledVector(D, l1 * ca).addScaledVector(pp, l1 * Math.sqrt(1 - ca * ca)); return D.copy(H).sub(A).normalize(); }
  /** give a bone the world orientation it would have if the resting character were turned by W */
  orient(n, W, w = 1) { const o = this.b[n]; o.parent.getWorldQuaternion(q2); o.getWorldQuaternion(q); q.slerp(q3.copy(W).multiply(this.rest[n].w), w); o.quaternion.copy(q2.invert()).multiply(q); o.updateMatrixWorld(true); }
  /** Turn the hand so that its fingers run along m and the palm faces n (world, perpendicular unit vectors).
   *  Half of the twist is taken by the forearm, as in a real arm, so the wrist never looks wrung out. */
  hand(S, m, n, w = 1) {
    if (w < .002) return; const h = 'hand' + S, H = this.b[h], F = this.b['fore' + S]; this.palm ??= {}; const inv = (this.palm[S] ??= basis(...this.palmAxes(S)).invert()), W = basis(m, n).multiply(inv);
    const want = q3.copy(W).multiply(this.rest[h].w).clone(); F.getWorldQuaternion(q); const free = q.clone().multiply(this.rest[h].q), D = want.clone().multiply(free.invert()); if (D.w < 0) D.set(-D.x, -D.y, -D.z, -D.w);
    const ax = this.pos(h, new V()).sub(this.pos('fore' + S, new V())).normalize(), tw = 2 * Math.atan2(D.x * ax.x + D.y * ax.y + D.z * ax.z, D.w); this.turn(F, new Q().setFromAxisAngle(ax, clamp(tw, -2.2, 2.2) * .5 * w)); this.orient(h, W, w);
  }
  /** lay the thumb along a rod or rim: line through o with direction d (unit), r: distance the thumb keeps from its middle */
  thumb(S, o, d, r, w = 1) {
    const B = this.b['thumb' + S], tip = B.userData.tip; if (!tip || w < .01) return; const p0 = this.pos('thumb' + S, new V()), cur = B.localToWorld(tip.clone()).sub(p0), L = cur.length(), rel = p0.clone().sub(o), s = rel.dot(d), off = rel.addScaledVector(d, -s), h = off.length(), g = Math.min(L * .97, Math.abs(h - r)); off.divideScalar(h || 1);
    const want = off.multiplyScalar(h > r ? -g : g).addScaledVector(d, Math.sqrt(L * L - g * g)); this.turn(B, new Q().slerp(new Q().setFromUnitVectors(cur.normalize(), want.normalize()), w));
  }
  /** resting directions of the fingers (m) and out of the palm (n) in character space */
  palmAxes(S) { const m = this.rest['fing' + S].wp.clone().sub(this.rest['hand' + S].wp).normalize(), i = new V(0, 0, 1).addScaledVector(m, -m.z).normalize(); return [m, S === 'R' ? i.cross(m) : m.clone().cross(i)]; }
}
const q3 = new Q(), _m = new M(), _k = new V();
const basis = (m, n) => new Q().setFromRotationMatrix(_m.makeBasis(m, n, _k.crossVectors(m, n)));
/** Fingers come with one joint at the knuckles. This adds a second one halfway, so that they can close around a rod or a rim. */
export function knuckles(root) {
  root.updateMatrixWorld(true); const meshes = []; root.traverse((o) => o.isSkinnedMesh && meshes.push(o)); if (!meshes.length) return; const done = new Map();
  for (const S of ['L', 'R']) for (const mesh of meshes) {
    const sk = mesh.skeleton, fi = sk.bones.findIndex((x) => x.name === 'fing' + S), hi = sk.bones.findIndex((x) => x.name === 'hand' + S); if (fi < 0) continue; const bindF = sk.boneInverses[fi].clone().invert(), H = new V().setFromMatrixPosition(sk.boneInverses[hi].clone().invert()), F = new V().setFromMatrixPosition(bindF);
    const m = F.clone().sub(H).normalize(), i = new V(0, 0, 1).addScaledVector(m, -m.z).normalize(), n = S === 'R' ? i.clone().cross(m) : m.clone().cross(i), P = mesh.geometry.attributes.position, J = mesh.geometry.attributes.skinIndex, W = mesh.geometry.attributes.skinWeight, L = [], v = new V(); let top = 0;
    for (let k = 0; k < P.count; k++) for (let c = 0; c < 4; c++) if (J.getComponent(k, c) === fi && W.getComponent(k, c) > .02) { v.fromBufferAttribute(P, k).applyMatrix4(mesh.bindMatrix).sub(H); const t = v.dot(m) + v.dot(n); L.push([k, c, t, v.clone()]); top = Math.max(top, t); break; }
    const ti = sk.bones.findIndex((x) => x.name === 'thumb' + S); if (ti >= 0 && !sk.bones[ti].userData.tip) { const T0 = new V().setFromMatrixPosition(sk.boneInverses[ti].clone().invert()), far = []; for (let k = 0; k < P.count; k++) for (let c = 0; c < 4; c++) if (J.getComponent(k, c) === ti && W.getComponent(k, c) > .6) { v.fromBufferAttribute(P, k).applyMatrix4(mesh.bindMatrix); far.push([v.distanceTo(T0), v.clone()]); } if (far.length) { const mx = Math.max(...far.map((x) => x[0])), e = new V(); let q = 0; for (const [l, x] of far) if (l > mx * .85) { e.add(x); q++; } sk.bones[ti].userData.tip = e.divideScalar(q).applyMatrix4(sk.boneInverses[ti]); } }
    if (!L.length) continue; const mid = top * .68, key = sk.uuid + S; let idx = done.get(key);
    if (idx === undefined) { const at = new V(); let cnt = 0; for (const l of L) if (Math.abs(l[2] - mid) < top * .09) { at.add(l[3]); cnt++; } at.divideScalar(cnt || 1).add(H); const o = new THREE.Bone(); o.name = 'fing2' + S; o.position.copy(at.applyMatrix4(sk.boneInverses[fi])); sk.bones[fi].add(o); idx = sk.bones.push(o) - 1; sk.boneInverses.push(bindF.clone().multiply(new M().makeTranslation(o.position)).invert()); sk.init(); done.set(key, idx); }
    for (const [k, c, t] of L) { const u = clamp((t - mid * .9) / (mid * .2), 0, 1), s = u * u * (3 - 2 * u), f = W.getComponent(k, c); if (s < .01) continue; let e = 0; while (e < 4 && W.getComponent(k, e) > 0) e++; if (e > 3) continue; J.setComponent(k, e, idx); W.setComponent(k, e, f * s); W.setComponent(k, c, f * (1 - s)); }
  }
}
