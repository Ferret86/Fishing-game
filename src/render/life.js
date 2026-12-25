import * as THREE from 'three'; import { PIC, SUN, MIR } from './nature.js';
/** Everything that moves by itself: sheep, ducks, crabs, seals, dolphins, sails on the horizon, the mill, a balloon, a kite. All of it goes into one batch, one draw call. */
const V = THREE.Vector3, { clamp, damp, lerp, smoothstep } = THREE.MathUtils, TAU = Math.PI * 2, rng = (s) => () => (s = (s * 16807) % 2147483647) / 2147483647, turn = (a, b) => { const d = (b - a) % TAU; return ((2 * d) % TAU) - d; };
const _e = new THREE.Euler(0, 0, 0, 'YXZ'), _q = new THREE.Quaternion(), _r = new THREE.Quaternion(), _v = new V(), _z = new V(0, 0, 1);
/** pasture as an ellipse (x, z, half axes); duck ponds; closed courses of the boats on the horizon; the perches of the seals; rock arches [x, z, yaw, size] */
const PASTURE = [-40.6, -17.7, 4.4, 3.0], PONDS = [[-11.2, 6.4, 3.8, 2.2, 4], [9.8, 5.0, 3.6, 1.8, 0], [-27.5, 5.5, 5, 1.7, 3]], PERCH = [[43, 76], [-28, 152], [94, 122]], ARCHES = [[66, 44, 1.85, 1.9], [-70, 138, -.6, 1.6]];
const COURSES = [[[-42, 128], [28, 142], [74, 146], [72, 104], [22, 108], [-26, 116]], [[-150, 300], [0, 335], [130, 305], [64, 290], [-64, 292]], [[80, 14], [106, 26], [104, 92], [80, 95], [72, 76], [88, 46]], [[-66, 20], [-96, 26], [-102, 84], [-74, 82], [-60, 50]]];
export class Life {
  constructor(land, world) {
    const b = (this.b = land.life), R = (this.R = rng(97)), add = (k, far, o = {}) => b.add(k, 0, -60, 0, { far, ...o }); this.W = world; this.land = land; this.t = 0; this.boats = []; this.rocks = []; this.say = () => {}; this.hush = 6;
    const spot = (P, k = 1) => { const a = R() * TAU, r = Math.sqrt(R()) * k; return [P[0] + Math.cos(a) * P[2] * r, P[1] + Math.sin(a) * P[3] * r]; };
    this.spot = spot; this.sheep = Array.from({ length: 9 }, (_, i) => { const [x, z] = spot(PASTURE), s = i > 6 ? .62 : 1.12 + R() * .16; return { x, z, yaw: R() * TAU, s, w: R() * 8, ph: 0, hd: 1, up: 0, v: 0, body: add('sheepbody', 130, { s }), head: add('sheephead', 90, { s }) }; });
    this.crabs = Array.from({ length: 7 }, (_, i) => { const x = -21 - i * 3.6 - R() * 2, z = this.sand(x, R()); return { x, z, tx: x, tz: z, yaw: 0, w: R() * 6, o: add('crab', 26, { s: .62, pass: PIC }) }; });
    this.ducks = PONDS.flatMap((P, p) => [['drake', .0, .30], ['duck', .9, -.28], ...Array.from({ length: P[4] }, (_, i) => ['duckling', 1.9 + i * .55, (i % 2 ? .10 : -.12)])].map(([k, lag, side], i) => ({ P, k, lag, side, a: p * 2.1, dip: 0, w: 5 + R() * 14, ox: 0, oz: 0, o: add(k, k === 'duckling' ? 45 : 75, { s: k === 'duckling' ? 1.15 : 1.25, pass: PIC | MIR | (i < 2 ? SUN : 0) }) })));
    this.buoys = [[33, 17.5], [27.5, 22], [37.5, 23.5], [22, 14.5], [-20, 17], [-43, 14], [-15, 27.5]].map(([x, z], i) => ({ x, z, ox: 0, oz: 0, i, o: add('lobsterbuoy', 80, { pass: PIC | MIR }) }));
    this.sails = COURSES.flatMap((c, i) => (i < 2 ? [0, .5] : [.2]).map((u, j) => { const path = new THREE.CatmullRomCurve3(c.map(([x, z]) => new V(x, 0, z)), true); return { P: path.getSpacedPoints(160), L: path.getLength(), u, ox: 0, oz: 0, ph: i * 2 + j, o: add((i + j) % 2 ? 'sailboat_b' : 'sailboat', 520, { s: i === 1 ? 1.6 : 1.15, pass: PIC | MIR }) }; }));
    this.pod = Array.from({ length: 4 }, (_, i) => ({ i, o: add('dolphin', 260, { s: i === 3 ? .72 : 1, pass: PIC | MIR }), was: 0 })); this.next = 14; this.run = null;
    this.seals = PERCH.map(([x, z]) => ({ x, z, st: 'rest', w: 0, o: add('seal', 150, { s: 1.35, pass: PIC | MIR | SUN }) }));
    this.mills = (land.of.millbody || []).map((m) => ({ ...m, o: add('millsails', 520, { s: m.s, pass: PIC | SUN }) })); this.raft = (land.of.raft || []).map((r) => ({ ...r, o: add('raft', 110, { s: r.s, pass: PIC | MIR | SUN }) }))[0];
    this.balloon = add('balloon', 800, { s: 1.5, pass: PIC | MIR }); this.kite = add('kite', 120, { s: 1.35, pass: PIC }); for (const [x, z, y, s] of ARCHES) { b.add('searock', x, -.2, z, { yaw: y, s, far: 480, pass: PIC | MIR | SUN }); for (const d of [-1, 1]) this.rocks.push([x + Math.cos(y) * 4.5 * s * d, z - Math.sin(y) * 4.5 * s * d, 2.15 * s, 2.15 * s, 0, 1]); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(14 * 3), 3)); this.line = new THREE.Line(g, new THREE.LineBasicMaterial({ color: '#fff4de', transparent: true, opacity: .7 })); this.line.frustumCulled = false; this.line.layers.set(1); world.scene.add(this.line);
  }
  /** a place on the beach between the wet edge and the dry sand; k = 0…1 */
  sand(x, k) { return ((x + 27) / 11) ** 2 * 3.4 - 2.5 - .9 - k * 2.6; }
  put(it, x, y, z, yaw, pitch = 0, roll = 0, s = it.s) { _e.set(pitch, yaw, roll); this.b.pose(it, x, y, z, yaw, s, _q.setFromEuler(_e)); }
  /** make way for hulls: a soft shove that fades again */
  shy(a, x, z, r, dt) {
    let px = 0, pz = 0; for (const b of this.boats) { const p = b.o.position, s = Math.sin(b.yaw), c = Math.cos(b.yaw), H = b.L / 2, dx = x + a.ox - p.x, dz = z + a.oz - p.z; if (Math.abs(dx) + Math.abs(dz) > 40) continue; const f = clamp(dx * s + dz * c, -H, H), ex = dx - s * f, ez = dz - c * f, d = Math.hypot(ex, ez) || .01, R = r + b.spec.W / 2; if (d < R) { px += ex / d * (R - d); pz += ez / d * (R - d); } }
    if (px || pz) { a.ox += px * Math.min(1, dt * 3); a.oz += pz * Math.min(1, dt * 3); } else { const k = Math.exp(-dt * .25); a.ox *= k; a.oz *= k; }
  }
  update(dt, night, who, day) {
    this.t += dt; const t = this.t, W = this.W, sleep = night > .6, near = (x, z, r) => (x - who.x) ** 2 + (z - who.z) ** 2 < r * r; this.hush -= dt;
    if (near(PASTURE[0], PASTURE[1], 140)) for (const a of this.sheep) this.graze(a, dt, t, who, sleep);
    if (near(-32, -2, 60)) for (const c of this.crabs) this.scuttle(c, dt, who);
    this.swim(dt, t, who, sleep); this.haul(dt, t, who); this.leap(dt, t, who, day);
    for (const b of this.buoys) { this.shy(b, b.x, b.z, .25, dt); const x = b.x + b.ox, z = b.z + b.oz; this.put(b.o, x, W.water.height(x, z), z, b.i * 2, .14 * Math.sin(t * 1.3 + b.i), .12 * Math.sin(t * .9 + b.i * 2)); }
    for (const b of this.sails) { b.u = (b.u + dt * 1.5 * (sleep ? .5 : 1) / b.L) % 1; const f = b.u * 160, i = Math.floor(f), p = b.P[i], q = b.P[i + 1], x = lerp(p.x, q.x, f - i), z = lerp(p.z, q.z, f - i); this.shy(b, x, z, 7, dt); this.put(b.o, x + b.ox, W.water.height(x, z) - .1, z + b.oz, Math.atan2(q.x - p.x, q.z - p.z), .025 * Math.sin(t * .8 + b.ph), .09 + .03 * Math.sin(t * .6 + b.ph)); }
    for (const m of this.mills) { m.a = (m.a ?? m.x) + dt * .42 * W.wind; const s = Math.sin(m.yaw), c = Math.cos(m.yaw); _q.setFromAxisAngle(_v.set(0, 1, 0), m.yaw).multiply(_r.setFromAxisAngle(_z, m.a)); this.b.pose(m.o, m.x + s * 2.1 * m.s, m.y + 6.14 * m.s, m.z + c * 2.1 * m.s, m.yaw, m.s, _q); }
    if (this.raft) { const r = this.raft, h = W.water.height(r.x, r.z); this.put(r.o, r.x, r.y + h * .8, r.z, r.yaw, .022 * Math.sin(t * .9), .028 * Math.sin(t * .7 + 1)); }
    { const a = t * .0045 + 2.2; this.put(this.balloon, Math.cos(a) * 175, 46 + 7 * Math.sin(t * .05), 120 + Math.sin(a) * 95, t * .03); }
    this.fly(t, who);
  }
  graze(a, dt, t, who, sleep) {
    const W = this.W, dx = a.x - who.x, dz = a.z - who.z, d = Math.hypot(dx, dz); a.w -= dt;
    if (d < 3.2 && !(a.run > 0)) { a.run = 2; a.go = [PASTURE[0] + dx / d * 3.4 + dz * .3, PASTURE[1] + dz / d * 1.8 - dx * .3]; if (this.hush < 0) { this.hush = 5; this.say('baa', 1 - d / 8, a.s < .8 ? 1.5 : 1); } } a.run = Math.max(0, (a.run || 0) - dt);
    if (!a.go && a.w < 0 && !sleep) { if (this.R() < .45) { a.w = 2 + this.R() * 3; a.up = 1; if (this.hush < 0 && d < 30) { this.hush = 7 + this.R() * 14; this.say('baa', (1 - d / 30) * .8, a.s < .8 ? 1.5 : 1); } } else { a.go = this.spot(PASTURE); a.up = 0; } }
    let v = 0; if (a.go) { const ex = a.go[0] - a.x, ez = a.go[1] - a.z, l = Math.hypot(ex, ez); if (l < .3) { a.go = null; a.w = 4 + this.R() * 9; } else { a.yaw += turn(a.yaw, Math.atan2(ex, ez)) * Math.min(1, dt * (a.run ? 6 : 2)); v = a.run ? 2.1 : .42 / Math.sqrt(a.s); } } else if (a.up && a.w < .3) a.up = 0;
    for (const o of this.sheep) { if (o === a) continue; const ex = a.x - o.x, ez = a.z - o.z, l = Math.hypot(ex, ez), m = .52 * (a.s + o.s); if (l < m && l > .01) { a.x += ex / l * (m - l) * dt * 2; a.z += ez / l * (m - l) * dt * 2; } }
    a.v = damp(a.v, v, 6, dt); a.x += Math.sin(a.yaw) * a.v * dt; a.z += Math.cos(a.yaw) * a.v * dt; { const ex = (a.x - PASTURE[0]) / (PASTURE[2] + .9), ez = (a.z - PASTURE[1]) / (PASTURE[3] + .7), l = Math.hypot(ex, ez); if (l > 1) { a.x = PASTURE[0] + ex / l * (PASTURE[2] + .9); a.z = PASTURE[1] + ez / l * (PASTURE[3] + .7); } } a.ph += a.v * dt * 9 / a.s; const s = Math.sin(a.yaw), c = Math.cos(a.yaw), g = (k) => W.ground(a.x + s * k, a.z + c * k), h1 = g(.4), h0 = g(-.4), y = (h0 + h1) / 2 + Math.abs(Math.sin(a.ph)) * .035 * Math.min(1, a.v * 2), pitch = clamp(Math.atan2(h0 - h1, .8), -.5, .5), roll = Math.sin(a.ph) * .05 * Math.min(1, a.v * 2);
    a.hd = damp(a.hd, a.go || a.up ? 0 : 1, 3.5, dt); this.put(a.body, a.x, y, a.z, a.yaw, pitch, roll, a.s); const k = a.hd, look = (1 - k) * .5 * Math.sin(t * .6 + a.s * 40); _v.set(0, lerp(.66, .36, k), lerp(.42, .52, k)).multiplyScalar(a.s).applyQuaternion(_q); this.put(a.head, a.x + _v.x, y + _v.y, a.z + _v.z, a.yaw + look, pitch + lerp(.08, .98, k) + k * .07 * Math.sin(t * 7 + a.s * 30), 0, a.s);
  }
  scuttle(c, dt, who) {
    const dx = c.x - who.x, dz = c.z - who.z, d = Math.hypot(dx, dz); c.w -= dt; if (d < 2.2 && !c.run) { c.run = 1; c.tx = c.x + (dx >= 0 ? 1 : -1) * (2 + this.R() * 1.5); c.tz = this.sand(c.tx, this.R() * .5); } if (c.w < 0) { c.w = 2 + this.R() * 7; c.tx = clamp(c.x + (this.R() - .5) * 3, -45, -20); c.tz = this.sand(c.tx, this.R()); }
    const ex = c.tx - c.x, ez = c.tz - c.z, l = Math.hypot(ex, ez); let y = this.W.ground(c.x, c.z); if (l > .06) { const v = c.run ? 2.4 : .8; c.x += ex / l * Math.min(l, v * dt); c.z += ez / l * Math.min(l, v * dt); c.yaw += turn(c.yaw, Math.atan2(ex, ez) + Math.PI / 2) * Math.min(1, dt * 9); y += .012 * Math.abs(Math.sin(this.t * 26)); } else c.run = 0;
    this.put(c.o, c.x, Math.max(y, -.05), c.z, c.yaw, 0, l > .06 ? .08 * Math.sin(this.t * 26) : 0);
  }
  swim(dt, t, who, sleep) {
    for (const d of this.ducks) {
      const [cx, cz, A, B] = d.P; d.a += dt * (sleep ? .012 : .085); const at = (a) => [cx + A * Math.cos(a) + .8 * Math.sin(a * 2.3), cz + B * Math.sin(a * 2) * .7 + B * .4 * Math.sin(a * .7)], a = d.a - d.lag * .16, [x, z] = at(a), [x1, z1] = at(a + .03), l = Math.hypot(x1 - x, z1 - z) || 1, ux = (x1 - x) / l, uz = (z1 - z) / l; let px = x - uz * d.side, pz = z + ux * d.side; this.shy(d, px, pz, .7, dt); px += d.ox; pz += d.oz;
      // heads down, tails up: grown ducks dabble now and then
      d.w -= dt; if (d.w < 0 && d.k !== 'duckling' && !sleep) { d.dip = d.dip ? 0 : 1; d.w = d.dip ? 2.4 : 9 + this.R() * 16; if (d.dip && (px - who.x) ** 2 + (pz - who.z) ** 2 < 225 && this.hush < 0) { this.hush = 6; this.say('quack', .7); } } d.k1 = damp(d.k1 || 0, d.dip, 5, dt);
      this.put(d.o, px, this.W.water.height(px, pz) - .05 * d.k1, pz, Math.atan2(ux, uz) + .12 * Math.sin(t * 2.1 + d.lag * 5), 1.25 * d.k1 + .05 * Math.sin(t * 3 + d.lag * 7) * (d.k1 > .5 ? 3 : 1), .05 * Math.sin(t * 2.6 + d.lag * 3));
    }
  }
  /** seals doze on the skerries, slip into the water when a boat comes close and watch from there */
  haul(dt, t, who) {
    for (const s of this.seals) {
      if (!s.at) { s.at = this.perch(s.x, s.z); if (!s.at) continue; } const [ax, ay, az] = s.at, ux = Math.sin(s.yaw0 ??= Math.atan2(ax - s.x, az - s.z)), uz = Math.cos(s.yaw0), d = Math.hypot(ax - who.x, az - who.z); s.w += dt; const W = this.W;
      if (s.st === 'rest') { if (d < 13) { s.st = 'slide'; s.w = 0; this.say('bark', 1); } else { if (this.hush < 0 && d < 45 && this.R() < dt * .06) { this.hush = 8; this.say('bark', 1 - d / 45); } this.put(s.o, ax, ay, az, s.yaw0 + .25 * Math.sin(t * .13), -.05 + .06 * Math.sin(t * .7), .06 * Math.sin(t * .31)); continue; } }
      if (s.st === 'slide') { const k = Math.min(1, s.w / 1.1), f = k * 4.2; if (k === 1) { s.st = 'swim'; s.w = 0; W.splash(ax + ux * f, az + uz * f, 1.2); } this.put(s.o, ax + ux * f, ay + .25 * Math.sin(k * 3.1) - k * k * (ay + .5), az + uz * f, s.yaw0, .15 + k * .7); continue; }
      const a = s.yaw0 + .5 * Math.sin(s.w * .12), r = 8.5 + 2 * Math.sin(s.w * .21), x = s.x + Math.sin(a) * r, z = s.z + Math.cos(a) * r, up = smoothstep(Math.sin(s.w * .45), -.5, .0) * smoothstep(s.w, 1, 3); this.put(s.o, x, W.water.height(x, z) - 1.0 + .42 * up, z, Math.atan2(who.x - x, who.z - z), -.62, 0); if (s.w > 20 && d > 24) { s.st = 'rest'; }
    }
  }
  /** a dry, level spot low on a skerry, on the side of the open bay */
  perch(x, z) { const L = this.W.scene.children.filter((o) => o.name === 'skerry'); if (!L.length) return null; const ray = new THREE.Raycaster(), n = new V(); let best = null, bs = -9; ray.ray.direction.set(0, -1, 0); for (let i = 0; i < 90; i++) { const a = i * 2.4, r = 1.2 + 5 * (i / 90), px = x + Math.sin(a) * r, pz = z + Math.cos(a) * r; ray.ray.origin.set(px, 30, pz); const h = ray.intersectObjects(L, false)[0]; if (!h || h.point.y < .35) continue; n.copy(h.face.normal); const s = n.y * 3 - Math.abs(h.point.y - .9) + r * .12 - (h.distance < 1 ? 9 : 0); if (s > bs) { bs = s; best = [px, h.point.y - .03, pz]; } } return best || [x, 1, z]; }
  /** dolphins pass by every now and then, in deep water only */
  leap(dt, t, who, day) {
    if (!this.run) { for (const p of this.pod) p.o.on = false; if ((this.next -= dt) > 0 || day < .3) return; const sea = who.z > 32 || Math.abs(who.x) > 48; for (let i = 0; i < 14; i++) { const a = this.R() * TAU, r = 24 + this.R() * 16, x = sea ? who.x + Math.sin(a) * r : (this.R() - .5) * 60, z = sea ? who.z + Math.cos(a) * r : 58 + this.R() * 14, h = this.R() * TAU, ok = [0, 14, 28, 42].every((k) => { const X = x + Math.sin(h) * k, Z = z + Math.cos(h) * k; return this.W.depth(X, Z) > 6 && Math.hypot(X - who.x, Z - who.z) > 11 && !this.rocks.concat(this.W.rocks || []).some((q) => Math.hypot(X - q[0], Z - q[1]) < 12); }); if (ok) { this.run = { x, z, h, t: 0 }; break; } } if (!this.run) this.next = 5; return; }
    const R = this.run; R.t += dt; const s = Math.sin(R.h), c = Math.cos(R.h); let busy = false; for (const p of this.pod) { const q = R.t - p.i * .55, n = q / 1.9, f = n % 1; if (q < 0 || n >= 6) { p.o.on = false; busy ||= q < 0; continue; } busy = true; p.o.on = true; const k = f * 2, on = k < 1, side = (p.i % 2 ? 1.5 : -1.2) * (1 + p.i * .3), l = q * 4.4 - p.i * 1.6, x = R.x + s * l - c * side, z = R.z + c * l + s * side, y = on ? Math.sin(k * Math.PI) * 1.55 - .35 : -.35 - Math.sin((k - 1) * Math.PI) * 1.3; const e = on ? 1 : 0; if (e !== p.was) { p.was = e; this.W.splash(x, z, .9); } this.put(p.o, x, y, z, R.h, on ? -Math.cos(k * Math.PI) * .85 : Math.cos((k - 1) * Math.PI) * .8); }
    if (!busy) { this.run = null; this.next = 35 + this.R() * 45; }
  }
  fly(t, who) {
    const ax = -36.6, az = -5.4, ay = this.ay ??= this.W.ground(ax, az), w = this.W.wind, x = ax + 9.5 * w + 1.8 * Math.sin(t * .53), y = ay + 9 + 1.4 * Math.sin(t * .9), z = az - 3.5 + 2.2 * Math.sin(t * .37), vis = (this.line.visible = Math.hypot(ax - who.x, az - who.z) < 75); this.put(this.kite, x, y, z, 1.9 + .3 * Math.sin(t * .53), -.5 + .15 * Math.sin(t * 1.3), .35 * Math.cos(t * .53)); if (!vis) return; const p = this.line.geometry.attributes.position; for (let i = 0; i < 14; i++) { const k = i / 13; p.setXYZ(i, lerp(ax, x, k), lerp(ay + .25, y, k) - Math.sin(k * Math.PI) * 1.1, lerp(az, z, k)); } p.needsUpdate = true;
  }
}
