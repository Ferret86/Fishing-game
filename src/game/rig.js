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
  /** two-bone IK in world space. S: 'L' | 'R', target: wrist position, pole: direction the elbow should point, w: weight */
  reach(S, target, pole, w = 1) {
    if (w < .002) return; const A = this.b['arm' + S], B = this.b['fore' + S], C = this.b['hand' + S]; this.pos('arm' + S, a); this.pos('fore' + S, b); this.pos('hand' + S, c); const t = d.copy(c).lerp(target, w);
    const l1 = a.distanceTo(b), l2 = b.distanceTo(c), dir = n1.copy(t).sub(a), L = clamp(dir.length(), .08, (l1 + l2) * .995); dir.normalize(); const ca = clamp((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1), sa = Math.sqrt(1 - ca * ca);
    const per = n2.copy(b).sub(a).normalize().multiplyScalar(1 - w).addScaledVector(pole, w); per.addScaledVector(dir, -per.dot(dir)).normalize(); const E = p.copy(a).addScaledVector(dir, l1 * ca).addScaledVector(per, l1 * sa), T = a.clone().addScaledVector(dir, L), r = new Q();
    this.turn(A, r.setFromUnitVectors(b.sub(a).normalize(), E.clone().sub(a).normalize())); this.pos('fore' + S, b); this.pos('hand' + S, c); this.turn(B, r.setFromUnitVectors(c.sub(b).normalize(), T.sub(b).normalize())); void C;
  }
}
