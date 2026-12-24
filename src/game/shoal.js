import { FLAT } from './tackle.js';
import * as THREE from 'three'; import { FISH } from './data.js'; import { specimen, discard } from './specimen.js'; import { angDiff } from './actor.js';
const V = THREE.Vector3, { clamp, damp } = THREE.MathUtils, rnd = (a, b) => a + Math.random() * (b - a);
/** Fish you can see: a handful of real specimens swimming just under the surface around you, drawn flattened and tinted by the water so that kind and size can be told from above.
 *  They keep away from people, hulls and shallows, and what the harpoon hits is exactly the one that was seen. */
const U = { light: { value: 1 }, tint: { value: new THREE.Color('#1d6f7c') }, time: { value: 0 } };
const skin = (m, own) => {
  const k = new THREE.MeshBasicMaterial({ map: m.map, color: m.color, vertexColors: m.vertexColors, transparent: true, depthWrite: true, toneMapped: false, side: THREE.DoubleSide }); k.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, own, { uLight: U.light, uSea: U.tint, uT: U.time }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform vec4 uSwim; uniform vec2 uBody; varying float vB;').replace('#include <begin_vertex>', `#include <begin_vertex>
      { float u=clamp((uBody.x-position.z)/uBody.y,0.,1.); vB=u; float d=uBody.y*uSwim.y*uSwim.z*(.18+u*u)*sin(uSwim.x-u*4.2*uSwim.w)*.30; transformed.x+=d; }`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uFade,uLight,uT; uniform vec3 uSea; varying float vB;').replace('#include <opaque_fragment>', `vec3 c0=outgoingLight*1.15; outgoingLight=mix(c0,uSea,.30)*uLight; diffuseColor.a*=uFade; #include <opaque_fragment>`.replace(' #include', '\n#include')); }; k.customProgramCacheKey = () => 'shoal'; return k; };
const SW = { eel: [1, 1.8], squid: [.35, .7], puffer: [.6, .8], moonfish: [.7, .8], tuna: [.8, .8], swordfish: [.8, .8], flounder: [.3, 1.3], crab: [0, 1], octopus: [.2, .7], sunfish: [.4, .7], boxfish: [.4, .8], lumpfish: [.5, .8], johndory: [.6, .8], sturgeon: [.9, 1], sailfish: [.7, .8], mahi: [.9, .9], ray: [.2, .7], lobster: [0, 1], cuttlefish: [.1, .6], lionfish: [.5, .8], moray: [1, 1.7], triggerfish: [.45, .7], grouper: [.6, .8], halibut: [.3, 1.2], monkfish: [.6, .8], viperfish: [.9, 1.3], nautilus: [0, 1], oarfish: [.5, 2] };
export class Shoal {
  constructor(G) { this.G = G; this.list = []; this.t = 0; this.root = new THREE.Group(); G.scene.add(this.root); G.world.water.hideInMirror.push(this.root); /* under water: nothing to reflect */ }
  /** open water, away from pier, people and hulls */
  free(x, z) { const G = this.G; if (G.world.ground(x, z) > -.75 || (Math.abs(x) < 1.9 && z > -1 && z < 26) || (Math.abs(x) < 4 && z > 21 && z < 26)) return false; for (const b of G.hulls()) if (this.inHull(b, x, z, .55)) return false; return true; }
  inHull(b, x, z, m) { const dx = x - b.o.position.x, dz = z - b.o.position.z, s = Math.sin(b.yaw), c = Math.cos(b.yaw); return Math.abs(dx * s + dz * c) < b.L / 2 + m && Math.abs(dx * c - dz * s) < b.spec.W / 2 + m; }
  spawn(p) {
    const G = this.G; for (let i = 0; i < 10; i++) {
      const a = rnd(0, 6.283), r = rnd(5.5, 12.5), x = p.x + Math.sin(a) * r, z = p.z + Math.cos(a) * r; if (!this.free(x, z)) continue; const D = G.world.depth(x, z), k = G.fishing.pick(G.world.zone(x, z), D); if (k === 'boot') continue; const f = FISH[k]; if (f.y === 'f' ? D > 4 || Math.random() < .4 : f.y === 'm' && Math.random() < .45) continue; if (G.fishing.spear && f.len[1] < 50 && Math.random() < .65) continue; const n = f.r === 0 && f.len[1] < 50 ? 2 + (Math.random() * 2 | 0) : 1, yaw = rnd(0, 6.283), lead = {};
      for (let j = 0; j < n && this.list.length < 12; j++) { const u = x + (j ? rnd(-.8, .8) : 0), w = z + (j ? rnd(-.8, .8) : 0); if (j && !this.free(u, w)) continue; this.add(specimen(k, .03), u, w, yaw + rnd(-.2, .2), lead); } return; }
  }
  add(ind, x, z, yaw, lead = {}) {
    const G = this.G, g = G.fishing.model(ind), c = g.children[0], o = new THREE.Group(), [amp, wv] = SW[ind.k] || [1, 1], own = { uSwim: { value: new THREE.Vector4(rnd(0, 6), .55, amp, wv) }, uBody: { value: new THREE.Vector2(c.userData.c.z + c.userData.L / 2, c.userData.L) }, uFade: { value: 0 } }; c.traverse((m) => { if (!m.isMesh) return; const old = m.material; m.material = skin(old, own); if (m.userData.mine) old.dispose(); m.userData.mine = 1; m.castShadow = m.receiveShadow = false; m.renderOrder = 5; });
    g.rotation.z = FLAT(g) || ind.k === 'monkfish' ? 0 : (Math.random() < .5 ? -1 : 1) * .95; o.add(g); o.scale.set(1.2, .17, 1.2); o.position.set(x, .135, z); o.rotation.y = yaw; this.root.add(o); const L = c.userData.L * g.scale.x * 1.2, f = FISH[ind.k]; const F = { ind, o, g, own, yaw, want: yaw, L, v: 0, v0: .26 + .55 * f.str + rnd(0, .15), t: rnd(1, 4), life: rnd(22, 50), scare: 0, op: rnd(.72, .88), lead }; this.list.push(F); return F;
  }
  /** something fell into the water or came too close */
  spook(x, z, r = 3.2) { for (const f of this.list) { const d = Math.hypot(f.o.position.x - x, f.o.position.z - z); if (d < r) { f.want = Math.atan2(f.o.position.x - x, f.o.position.z - z) + rnd(-.5, .5); f.scare = 1.6; } } }
  /** the fish under a point of the surface; m: a little generosity */
  at(x, z, m = 0) { let best = null, bd = 9; for (const f of this.list) { if (f.own.uFade.value < .22) continue; const dx = x - f.o.position.x, dz = z - f.o.position.z, s = Math.sin(f.yaw), c = Math.cos(f.yaw), h = f.L * .42, u = clamp(dx * s + dz * c, -h, h), d = Math.hypot(dx - s * u, dz - c * u) - (.15 + f.L * .10 + m); if (d < 0 && d < bd) { bd = d; best = f; } } return best; }
  drop(f) { this.root.remove(f.o); discard(f.g); this.list.splice(this.list.indexOf(f), 1); }
  clear() { while (this.list.length) this.drop(this.list[0]); }
  update(dt) {
    const G = this.G, W = G.world, p = G.me.o.position, spear = G.fishing.spear, want = G.state !== 'play' ? 0 : spear ? 9 : 4; U.light.value = 1 - .72 * W.night; U.time.value = W.time; if ((this.t -= dt) < 0) { this.t = this.list.length < want ? .25 : 1; if (this.list.length < want) this.spawn(p); }
    for (const f of [...this.list]) {
      const o = f.o.position, dx = o.x - p.x, dz = o.z - p.z, d = Math.hypot(dx, dz), out = d > 17 || (f.life -= dt) < 0 || G.state !== 'play'; f.scare = Math.max(0, f.scare - dt); if ((f.t -= dt) < 0) { f.t = rnd(1.2, 4); f.want = f.yaw + rnd(-1.1, 1.1); if (d > 11) f.want = Math.atan2(-dx, -dz) + rnd(-.7, .7); } if (d < 2.6 && !f.scare) { f.want = Math.atan2(dx, dz); f.scare = .8; }
      const s = Math.sin(f.yaw), c = Math.cos(f.yaw), A = .7 + f.L * .6; if (!this.free(o.x + s * A, o.z + c * A)) { const l = this.free(o.x + Math.sin(f.yaw + 1) * A, o.z + Math.cos(f.yaw + 1) * A), r = this.free(o.x + Math.sin(f.yaw - 1) * A, o.z + Math.cos(f.yaw - 1) * A); f.want = f.yaw + (l && !r ? 1.3 : r && !l ? -1.3 : f.side ??= Math.random() < .5 ? 2.2 : -2.2); f.t = .8; } else f.side = undefined;
      const v = f.v0 * (f.scare ? 5.5 : 1) * (.85 + .3 * Math.sin(f.own.uSwim.value.x * .13)); f.v = damp(f.v, v, f.scare ? 7 : 1.6, dt); f.yaw += clamp(angDiff(f.yaw, f.want) * 2.2, -(f.scare ? 6 : 1.1), f.scare ? 6 : 1.1) * dt; const nx = o.x + Math.sin(f.yaw) * f.v * dt, nz = o.z + Math.cos(f.yaw) * f.v * dt; const ok = this.free(nx, nz); if (ok || f.scare) { o.x = nx; o.z = nz; } f.o.rotation.y = f.yaw; const S = f.own.uSwim.value; S.x += dt * (4 + f.v * 7); S.y = .4 + Math.min(1, f.v * .5); o.y = .135 + .004 * Math.sin(S.x * .3);
      const F = f.own.uFade; F.value = damp(F.value, out || !this.free(o.x, o.z) ? 0 : f.op, out ? 1.4 : ok ? 1.3 : 6, dt); if (out && F.value < .03) { this.drop(f); continue; } if (Math.random() < dt * (f.scare ? 3 : .12)) W.water.ripple(o.x, o.z, .3 + f.L * .2);
    }
  }
}
void V;
