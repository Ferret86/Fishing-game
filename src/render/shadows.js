import * as THREE from 'three'; import { FX } from './fx.js'; import { SUN } from './nature.js';
/**
 * Where the sunlight does not go.
 *   SunShadow   crisp shadows around the player. What never moves has a map of its own, drawn again only when the sun or the player has
 *               moved on. Each frame wipes people, boats and animals off with small patches of that map and draws them where they are now.
 *   LandShadow  one picture of the whole land for everything further away
 *   dapple      crowns let the sun through in spots, so that a tree throws a shade full of light
 */
const V = THREE.Vector3, UP = new V(0, 1, 0), LX = { value: new V(1, 0, 0) }, LY = { value: new V(0, 1, 0) }, BIAS = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1);
/** the two directions across the sunbeams */
const across = (d) => { LX.value.crossVectors(UP, d).normalize(); LY.value.crossVectors(d, LX.value); };
/** holes sit on the beams, not on the leaves: all leaves along one beam have theirs in the same place, so the light gets through */
const dapple = (m, key) => {
  m.onBeforeCompile = (s) => {
    s.uniforms.kLx = LX; s.uniforms.kLy = LY; s.uniforms.fxTime = FX.time;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vB;\n#ifdef USE_BATCHING\n attribute vec4 color; uniform vec3 kLx,kLy; uniform float fxTime;\n#endif')
      .replace('#include <project_vertex>', '#include <project_vertex>\n vB=vec3(0.);\n#ifdef USE_BATCHING\n { vec3 o=batchingMatrix[3].xyz,w=(batchingMatrix*vec4(transformed,1.)).xyz; vB=vec3(dot(w,kLx)+.07*sin(fxTime*1.1+o.x),dot(w,kLy)+.05*sin(fxTime*.8+o.z*2.),color.a*255.<1.5?w.y-o.y:0.); }\n#endif');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vB;')
      .replace('void main() {', 'void main() {\n if(vB.z>.75){ vec2 q=vB.xy*1.9,c=floor(q); vec3 h=fract(sin(vec3(dot(c,vec2(127.1,311.7)),dot(c,vec2(269.5,183.3)),dot(c,vec2(113.5,271.9))))*43758.5453); if(h.z>.14&&length(q-c-.5-(h.xy-.5)*.4)<.22+.20*fract(h.z*7.3)) discard; }');
  }; m.customProgramCacheKey = () => key; return m;
};
export class SunShadow {
  /** still: meshes that never move */
  constructor(renderer, light, still) {
    this.r = renderer; this.l = light; this.dir = new V(); this.at = new V(1e9, 0, 0); this.dirty = true; this.size = 0; this.still = still; this.cam = new THREE.Camera(); this.cam.layers.set(3); this.old = new Uint32Array(32); this.now = new Uint32Array(32); this.full = true;
    for (const o of still) { o.layers.enable(3); o.castShadow = false; if (o.isBatchedMesh) o.customDepthMaterial = dapple(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }), 'dapple'); }
    this.fit(); const sm = renderer.shadowMap, base = sm.render.bind(sm);
    sm.render = (lights, scene, camera) => {
      if (!sm.autoUpdate && !sm.needsUpdate) return; if (!lights.includes(light)) return base(lights, scene, camera); const s = light.shadow; this.fit(); s.camera.updateProjectionMatrix();
      if (this.dirty) { this.dirty = false; this.full = true; across(this.dir); for (const o of still) o.castShadow = true; s.map = this.keep; base([light], scene, this.cam); for (const o of still) o.castShadow = false; }
      s.map = this.map; scene.traverseVisible((o) => { if (o.isMesh && o.castShadow) this.mark(o); }); const clear = renderer.clear; renderer.clear = () => this.copy(); base(lights, scene, camera); renderer.clear = clear;
    };
  }
  fit() {
    const n = this.l.shadow.mapSize.x; if (n === this.size) return; this.size = n; this.dirty = true; this.map?.dispose(); this.keep?.dispose();
    const mk = () => new THREE.WebGLRenderTarget(n, n, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthTexture: new THREE.DepthTexture(n, n, THREE.UnsignedIntType) }); this.map = mk(); this.keep = mk(); const d = this.map.depthTexture; d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter; this.r.initRenderTarget(this.map); this.r.initRenderTarget(this.keep); this.l.shadow.map = this.map; FX.nearT.value = d;
  }
  /** remembers which of the 32 x 32 fields of the map a moving thing falls into */
  mark(o) {
    if (o.isBatchedMesh) { for (const i of o.items) if (i.on && i.pass & SUN) this.field(_p.copy(i.c), i.r + .1); return; }
    const g = o.geometry; if (!g.boundingSphere) g.computeBoundingSphere(); const b = g.boundingSphere, r = b.radius * o.matrixWorld.getMaxScaleOnAxis() + (o.isSkinnedMesh ? 1 : .1);
    if (o.isInstancedMesh) for (let i = 0; i < o.count; i++) { o.getMatrixAt(i, _m); this.field(_p.copy(b.center).applyMatrix4(_m).applyMatrix4(o.matrixWorld), r); } else this.field(_p.copy(b.center).applyMatrix4(o.matrixWorld), r);
  }
  field(p, r) {
    p.sub(this.l.target.position); const x = p.dot(_x.crossVectors(UP, this.dir).normalize()), y = p.dot(_y.crossVectors(this.dir, _x)), k = 32 / 54, a = Math.max(0, Math.floor((x - r + 27) * k)), b = Math.min(31, Math.floor((x + r + 27) * k)), c = Math.max(0, Math.floor((y - r + 27) * k)), d = Math.min(31, Math.floor((y + r + 27) * k));
    for (let j = c; j <= d; j++) for (let i = a; i <= b; i++) this.now[j] |= 1 << i;
  }
  copy() {
    const g = this.r.getContext(), f = (t) => this.r.properties.get(t).__webglFramebuffer, n = this.size, t = n / 32, o = this.old, put = (x, y, X, Y) => g.blitFramebuffer(x, y, X, Y, x, y, X, Y, g.COLOR_BUFFER_BIT | g.DEPTH_BUFFER_BIT, g.NEAREST);
    g.bindFramebuffer(g.READ_FRAMEBUFFER, f(this.keep));
    if (this.full) put(0, 0, n, n); else for (let j = 0; j < 32; j++) for (let i = 0; i < 32; i++) if (o[j] >>> i & 1) { let e = i, h = j; while (e < 32 && o[j] >>> e & 1) e++; const w = (e - i > 31 ? -1 : (1 << e - i) - 1) << i; while (h < 32 && (o[h] & w) === w) o[h++] &= ~w; put(i * t, j * t, e * t, h * t); }
    g.bindFramebuffer(g.READ_FRAMEBUFFER, f(this.map)); this.full = false; this.old = this.now; this.now = o; o.fill(0);
  }
  /** the light keeps its place until it has moved far enough to be seen. d: towards the sun */
  update(d, focus) {
    if (1 - d.dot(this.dir) < 4e-6 && this.at.distanceToSquared(focus) < 9) return; this.dirty = true; this.dir.copy(d); this.at.copy(focus); const l = this.l, tx = 54 / l.shadow.mapSize.x, x = _x.crossVectors(UP, d).normalize(), y = _y.crossVectors(d, x);
    l.target.position.set(0, 0, 0).addScaledVector(x, Math.round(focus.dot(x) / tx) * tx).addScaledVector(y, Math.round(focus.dot(y) / tx) * tx).addScaledVector(d, focus.dot(d)); l.position.copy(l.target.position).addScaledVector(d, 65);
  }
}
const _x = new V(), _y = new V(), _p = new V(), _m = new THREE.Matrix4();
/** Everything beyond the crisp shadows gets its own from one picture of the whole land, taken again whenever the sun has moved a little. */
export class LandShadow {
  constructor(renderer, scene, size = 2048) { this.r = renderer; this.s = scene; this.d = new V(); const t = (this.t = new THREE.WebGLRenderTarget(size, size, { depthTexture: new THREE.DepthTexture(size, size, THREE.UnsignedIntType) })), d = t.depthTexture; d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter; const c = (this.c = new THREE.OrthographicCamera(-70, 70, 70, -70, 1, 200)); c.layers.set(2); c.userData.land = true; this.m = dapple(new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }), 'dapple2'); }
  update(dir) {
    if (this.d.dot(dir) > .99999) return; this.d.copy(dir); across(dir); const r = this.r, s = this.s, c = this.c, at = new V(0, 4, -20); c.position.copy(at).addScaledVector(dir, 100); c.lookAt(at); c.updateMatrixWorld(); FX.landM.value.copy(BIAS).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    const o = r.getRenderTarget(), a = r.shadowMap.autoUpdate, m = s.overrideMaterial; r.shadowMap.autoUpdate = false; s.overrideMaterial = this.m; FX.landT.value = null; r.setRenderTarget(this.t); r.clear(); r.render(s, c); r.setRenderTarget(o); s.overrideMaterial = m; r.shadowMap.autoUpdate = a; FX.landT.value = this.t.depthTexture;
  }
}
