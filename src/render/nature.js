import * as THREE from 'three'; import { PaintedMaterial } from './PaintedMaterial.js'; import { FX, HAZE } from './fx.js';
/**
 * Everything set out in the landscape: trees, flowers, huts, crates, boats on the horizon, animals.
 *   Kit    one geometry with every model of nature.glb, painted from one stack of the harbour's textures
 *   Batch  many placed models in a single draw call; each pass (picture, sun shadow, mirror) picks what it needs
 *   Cards  trees seen from afar: pictures taken of the real models from eight sides when the game starts, two triangles each
 */
const V = THREE.Vector3, C = THREE.Color, LAYERS = ['leaf', 'petal', 'cloth', 'wood', 'stone', 'rock', 'plaster', 'roof', 'metal', 'rope', 'grass', 'lampglass'], L = Object.fromEntries(LAYERS.map((n, i) => [n, i])), UV = 16;
/** which pass draws a model */
export const PIC = 1, SUN = 2, MIR = 4, LAND = 8;
/** screen door for cross-fades: first the card appears over the tree, then the tree goes; one of them is always whole */
const DOOR = 'float door(){ vec2 p=floor(mod(gl_FragCoord.xy,4.)); return (mod(dot(vec4(8.,4.,2.,1.),vec4(mod(p.x+p.y,2.),mod(p.y,2.),mod(floor(p.x*.5)+floor(p.y*.5),2.),mod(floor(p.y*.5),2.))),16.)+.5)/16.; }';
function stack(maps) {
  const S = 512, px = new Uint8Array(S * S * 4 * LAYERS.length), c = document.createElement('canvas'), g = (c.width = c.height = S, c.getContext('2d', { willReadFrequently: true }));
  LAYERS.forEach((n, l) => { const im = maps[{ petal: 'leaf', lampglass: 'cloth' }[n] || n]?.image; g.clearRect(0, 0, S, S); if (im) g.drawImage(im, 0, 0, S, S); const d = g.getImageData(0, 0, S, S).data; if (n === 'petal') for (let i = 0; i < d.length; i += 4) { const v = Math.min(255, 232 + (d[i] * .3 + d[i + 1] * .6 + d[i + 2] * .1 - 171) * .75); d[i] = d[i + 1] = v; d[i + 2] = v * .985; } px.set(d, l * S * S * 4); });
  const t = new THREE.DataArrayTexture(px, S, S, LAYERS.length); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
export class Kit {
  constructor(gltf, maps) {
    this.paint = { value: stack(maps) }; const P = [], N = [], K = [], U = [], I = [], kinds = (this.kinds = {}), v = new V(); let nv = 0;
    for (const o of gltf.children) {
      const box = new THREE.Box3(), start = I.length; o.updateMatrixWorld(true);
      o.traverse((m) => { if (!m.isMesh) return; const g = m.geometry, a = g.attributes, l = L[m.material.name] ?? 2, x = g.index; for (let i = 0; i < a.position.count; i++) { v.fromBufferAttribute(a.position, i); box.expandByPoint(v); P.push(v.x, v.y, v.z); N.push(Math.round(a.normal.getX(i) * 127), Math.round(a.normal.getY(i) * 127), Math.round(a.normal.getZ(i) * 127), 0); K.push(Math.round(a.color.getX(i) * 255), Math.round(a.color.getY(i) * 255), Math.round(a.color.getZ(i) * 255), l); U.push(Math.round(a.uv.getX(i) * 65535), Math.round(a.uv.getY(i) * 65535)); } for (let i = 0; i < x.count; i++) I.push(x.getX(i) + nv); nv += a.position.count; });
      const c = box.getCenter(new V()); let r = 0; for (let i = start; i < I.length; i++) r = Math.max(r, c.distanceToSquared(v.set(P[I[i] * 3], P[I[i] * 3 + 1], P[I[i] * 3 + 2]))); kinds[o.name] = { start, count: I.length - start, box, c, r: Math.sqrt(r) };
    }
    const g = (this.geo = new THREE.BufferGeometry()); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(N), 4, true)); g.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(K), 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(U), 2, true)); g.setIndex(new THREE.BufferAttribute(nv > 65535 ? new Uint32Array(I) : new Uint16Array(I), 1)); this.bytes = g.index.array.BYTES_PER_ELEMENT;
    this.reach = { value: 1 }; this.mat = this.material();
  }
  /** the harbour's paint, taken from the stack; leaves sway, lamps glow, distant things shrink away or dissolve into their card */
  material() {
    const m = new PaintedMaterial({ vertexColors: true, wrap: .26 }), base = m.onBeforeCompile.bind(m); m.lamp = { value: .1 };
    m.onBeforeCompile = (s) => {
      base(s); Object.assign(s.uniforms, { kPaint: this.paint, kEye: FX.eye, kReach: this.reach, kLamp: m.lamp });
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform vec3 kEye; uniform float kReach; flat varying float vL; varying vec2 vT; varying float vF;')
        .replace('#include <color_vertex>', `vL=floor(color.a*255.+.5); vT=uv*${UV}.; vec4 kI; { int z=textureSize(batchingColorTexture,0).x,j=int(getIndirectIndex(gl_DrawID)); kI=texelFetch(batchingColorTexture,ivec2(j%z,j/z),0); } vColor=vec4(pow(color.rgb,vec3(2.2))*(vL<1.5||vL==10.?kI.rgb:mix(vec3(1.),kI.rgb,.35)),1.);`)
        .replace(/#include <begin_vertex>[\s\S]*?#endif/, `#include <begin_vertex>
          { vec3 o=batchingMatrix[3].xyz; float d=distance(o.xz,kEye.xz),fr=abs(kI.a)*kReach; vF=smoothstep(fr,fr-2.5,d); if(kI.a<0.){ transformed*=vF; vF=1.; }
            if(vL<1.5){ float h=max(transformed.y,0.),k=(.4+.6*sin(o.x*.21+o.z*.17+fxTime*.7))*min(h*h*.010+h*.012,.16)+.006; transformed.x+=k*sin(fxTime*1.5+o.x*1.9+h*.7+position.z*1.3); transformed.z+=k*.7*cos(fxTime*1.2+o.z*2.1+h+position.x*1.1); } }`)
        .replace('#ifdef USE_INSTANCING\n        q=instanceMatrix*q;', '#ifdef USE_BATCHING\n        q=batchingMatrix*q;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nuniform sampler2DArray kPaint; uniform float kLamp; flat varying float vL; varying vec2 vT; varying float vF; ${DOOR}`)
        .replace('#include <map_fragment>', 'if(vF<1.&&door()>=vF) discard; diffuseColor.rgb*=texture(kPaint,vec3(vT,vL)).rgb;')
        .replace('#include <color_fragment>', `#include <color_fragment>\n if(vL<.5||vL==10.){ float a=vn(vW.xz*.16+3.),b=vn(vW.xz*1.7+vW.y*1.9); diffuseColor.rgb*=mix(vec3(.80,.90,.92),vec3(1.20,1.08,.82),a*.6+b*.4); }`)
        .replace('outgoingLight += diffuseColor.rgb * uGlow;', 'outgoingLight += diffuseColor.rgb * (vL>10.5?kLamp:0.);');
    };
    m.customProgramCacheKey = () => 'kit'; return m;
  }
}
const _f = new THREE.Frustum(), _m = new THREE.Matrix4(), _s = new THREE.Sphere(), _q = new THREE.Quaternion(), _p = new V(), _k = new V(), _y = new V(0, 1, 0);
export class Batch extends THREE.Mesh {
  constructor(kit, max, mirror) {
    super(kit.geo, kit.mat); this.kit = kit; this.max = max; this.mirror = mirror; this.isBatchedMesh = true; this.frustumCulled = false; this.castShadow = this.receiveShadow = true; this.matrixAutoUpdate = false; this.n = 0; this.items = []; this.tiles = null;
    const a = Math.ceil(Math.sqrt(max * 4) / 4) * 4, b = Math.ceil(Math.sqrt(max)); this.M = new Float32Array(a * a * 4); this.K = new Float32Array(b * b * 4); this.J = new Uint32Array(b * b);
    this._matricesTexture = new THREE.DataTexture(this.M, a, a, THREE.RGBAFormat, THREE.FloatType); this._colorsTexture = this.colorTexture = new THREE.DataTexture(this.K, b, b, THREE.RGBAFormat, THREE.FloatType); this._indirectTexture = new THREE.DataTexture(this.J, b, b, THREE.RedIntegerFormat, THREE.UnsignedIntType);
    this._multiDrawInstances = null; this._multiDrawCounts = new Int32Array(max); this._multiDrawStarts = new Int32Array(max); this._multiDrawCount = 0;
  }
  /** far: how far away it is still drawn. dissolve: trees hand over to their card, everything else shrinks away */
  add(kind, x, y, z, { yaw = 0, s = 1, tint = null, far = 60, pass = PIC | SUN, dissolve = false } = {}) {
    const k = this.kit.kinds[kind]; if (!k || this.n >= this.max) return null; const i = this.n++, it = { i, k, kind, x, y, z, yaw, s, far, pass, c: new V(), r: 0, on: true }; this.items.push(it); this.K.set([tint ? tint.r : 1, tint ? tint.g : 1, tint ? tint.b : 1, dissolve ? far : -far], i * 4); this._colorsTexture.needsUpdate = true; this.pose(it, x, y, z, yaw, s); return it;
  }
  pose(it, x, y, z, yaw = it.yaw, s = it.s, q = null) { it.x = x; it.y = y; it.z = z; _m.compose(_p.set(x, y, z), q || _q.setFromAxisAngle(_y, yaw), _k.setScalar(s)); _m.toArray(this.M, it.i * 16); this._matricesTexture.needsUpdate = true; it.c.copy(it.k.c).applyMatrix4(_m); it.r = it.k.r * s; }
  /** things that never move are kept in tiles, so that whole neighbourhoods are skipped at once */
  settle(size = 16) { const T = new Map(); for (const it of this.items) { const k = Math.floor(it.x / size) + ',' + Math.floor(it.z / size); (T.get(k) || T.set(k, []).get(k)).push(it); } this.tiles = [...T.values()].map((L) => { const b = new THREE.Box3(); for (const it of L) { b.expandByPoint(_p.copy(it.c).addScalar(it.r)); b.expandByPoint(_p.copy(it.c).addScalar(-it.r)); } return { L, s: b.getBoundingSphere(new THREE.Sphere()), far: Math.max(...L.map((i) => i.far)), pass: L.reduce((a, i) => a | i.pass, 0) }; }); }
  pick(cam, pass) {
    _f.setFromProjectionMatrix(_m.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); const e = FX.eye.value, q = pass === LAND ? 1e9 : this.kit.reach.value, S = this._multiDrawStarts, N = this._multiDrawCounts, J = this.J, B = this.kit.bytes; let n = 0;
    const each = (L) => { for (const it of L) { if (!it.on || !(it.pass & pass)) continue; if (Math.hypot(it.x - e.x, it.z - e.z) > it.far * q) continue; _s.center.copy(it.c); _s.radius = it.r; if (!_f.intersectsSphere(_s)) continue; S[n] = it.k.start * B; N[n] = it.k.count; J[n++] = it.i; } };
    if (this.tiles && pass === PIC) { for (const t of this.tiles) t.d = Math.hypot(t.s.center.x - e.x, t.s.center.z - e.z); this.tiles.sort((a, b) => a.d - b.d); } /* nearest first */
    if (this.tiles) for (const t of this.tiles) { if (!(t.pass & pass) || Math.hypot(t.s.center.x - e.x, t.s.center.z - e.z) - t.s.radius > t.far * q || !_f.intersectsSphere(t.s)) continue; each(t.L); } else each(this.items);
    this._multiDrawCount = n; this._indirectTexture.needsUpdate = true;
  }
  onBeforeRender(r, sc, cam) { this.pick(cam, cam === this.mirror() ? MIR : cam.userData.land ? LAND : PIC); }
  onBeforeShadow(r, o, cam, sh) { this.pick(sh, SUN); }
}
/** half width of a model at n heights, seen from any side, as shares of r */
function outline(kit, k, r, y0, y1, n) {
  const P = kit.geo.attributes.position, I = kit.geo.index, bin = new Float32Array(n - 1), out = [], H = (y1 - y0) / (n - 1); for (let i = k.start; i < k.start + k.count; i += 3) for (let e = 0; e < 3; e++) { const a = I.getX(i + e), b = I.getX(i + ((e + 1) % 3)); for (let t = 0; t <= 8; t++) { const f = t / 8, x = P.getX(a) + (P.getX(b) - P.getX(a)) * f, y = P.getY(a) + (P.getY(b) - P.getY(a)) * f, z = P.getZ(a) + (P.getZ(b) - P.getZ(a)) * f, j = Math.min(n - 2, Math.max(0, Math.floor((y - y0) / H))); bin[j] = Math.max(bin[j], Math.hypot(x, z)); } }
  for (let i = 0; i < n; i++) out.push(Math.min(1, Math.max(bin[Math.max(0, i - 1)], bin[Math.min(n - 2, i)]) / r + .06)); return [new THREE.Vector4(...out.slice(0, 4)), new THREE.Vector4(out[4] ?? 1, out[5] ?? 1, 1, 1)];
}
/** the ladders of one area, and a way to put them in order: nearest first, so that a wood hides its own depths */
function field(list, names, RUNGS) {
  const g = new THREE.InstancedBufferGeometry(); const lp = [], ln = [], li = []; /* a ladder that follows the outline, so that little empty air is painted */ for (let i = 0; i < RUNGS; i++) { lp.push(-1, i / (RUNGS - 1), 0, 1, i / (RUNGS - 1), 0); ln.push(0, 0, 1, 0, 0, 1); if (i) li.push(i * 2 - 2, i * 2 - 1, i * 2 + 1, i * 2 - 2, i * 2 + 1, i * 2); } g.setAttribute('position', new THREE.Float32BufferAttribute(lp, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(ln, 3)); g.setIndex(li); const a0 = [], a1 = [], a2 = []; for (const t of list) { a0.push(t.x, t.y, t.z, t.s); a1.push(t.yaw, names.indexOf(t.kind), t.near, t.far); a2.push(t.tint.r, t.tint.g, t.tint.b); } g.setAttribute('a0', new THREE.InstancedBufferAttribute(new Float32Array(a0), 4)); g.setAttribute('a1', new THREE.InstancedBufferAttribute(new Float32Array(a1), 4)); g.setAttribute('a2', new THREE.InstancedBufferAttribute(new Float32Array(a2), 3)); g.instanceCount = list.length;
  const at0 = new V(1e9, 0, 0), src = [g.attributes.a0, g.attributes.a1, g.attributes.a2].map((a) => [a, a.array.slice(), a.itemSize]), key = new Float32Array(list.length), ord = list.map((_, i) => i);
  return [g, (e) => { if (e.distanceToSquared(at0) < 16) return; at0.copy(e); list.forEach((t, i) => { key[i] = Math.hypot(t.x - e.x, t.z - e.z); }); ord.sort((a, b) => key[a] - key[b]); const L = ord.filter((i) => key[i] < list[i].far + 5); for (const [a, s, n] of src) { L.forEach((j, i) => { for (let k = 0; k < n; k++) a.array[i * n + k] = s[j * n + k]; }); a.needsUpdate = true; } g.instanceCount = L.length; }];
}
/** Photographs every kind in `kinds` ({ name: views }) from all sides: one picture for colour, one for the direction of the surface. list: { kind, x, y, z, yaw, s, tint, near, far } */
export function cards(renderer, scene, kit, kinds, list, mirror) {
  // big things get eight views, small ones four; they are packed row by row
  const names = Object.keys(kinds), w = 1280, cell = names.map((n) => (kinds[n] > 4 ? [160, 192] : [96, 96])), at = []; let cx = 0, cy = 0, ch = 0; names.forEach((n, j) => { const [a, b] = cell[j], L = a * kinds[n]; if (cx + L > w || (ch && b !== ch)) { cx = 0; cy += ch; } ch = b; at.push([cx, cy]); cx += L; }); const h = Math.ceil((cy + ch) / 64) * 64;
  const mk = () => { const t = new THREE.WebGLRenderTarget(w, h, { count: 2, generateMipmaps: false }); t.textures.forEach((x) => (x.colorSpace = THREE.NoColorSpace)); return t; }; let A = mk(), B = mk();
  const mat = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, uniforms: { kPaint: kit.paint }, vertexShader: `in vec4 color; flat out float l; out vec2 t; out vec3 n; out vec4 c; void main(){ l=floor(color.a*255.+.5); t=uv*${UV}.; c=vec4(pow(color.rgb,vec3(2.2)),1.); n=normalMatrix*normal; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: 'uniform highp sampler2DArray kPaint; flat in float l; in vec2 t; in vec3 n; in vec4 c; layout(location=0) out vec4 a; layout(location=1) out vec4 b; void main(){ vec3 k=c.rgb*texture(kPaint,vec3(t,l)).rgb; a=vec4(pow(k,vec3(1./2.2)),1.); b=vec4(normalize(gl_FrontFacing?n:-n)*.5+.5,1.); }' });
  const sc = new THREE.Scene(), o = new THREE.Mesh(kit.geo.clone(), mat), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, .1, 60), old = renderer.getRenderTarget(), cc = renderer.getClearColor(new C()).clone(), ca = renderer.getClearAlpha(), auto = renderer.autoClear; o.frustumCulled = false; sc.add(o); renderer.setClearColor(0, 0); renderer.setRenderTarget(A); renderer.clear(); renderer.autoClear = false; const cF = [], cG = [], cP = [], RUNGS = 6;
  names.forEach((n, j) => { const k = kit.kinds[n], b = k.box, [W, H] = cell[j], N = kinds[n], r = Math.max(Math.hypot(b.max.x, b.max.z), Math.hypot(b.min.x, b.min.z), Math.hypot(b.max.x, b.min.z), Math.hypot(b.min.x, b.max.z)) * .92 + .04, y0 = Math.min(0, b.min.y) - .03, y1 = b.max.y + (N > 4 ? .08 : .03); cF.push(new THREE.Vector4(r, y0, y1, N)); cG.push(new THREE.Vector4(at[j][0] / w, at[j][1] / h, W / w, H / h)); o.geometry.setDrawRange(k.start, k.count); cP.push(...outline(kit, k, r, y0, y1, RUNGS)); cam.left = -r; cam.right = r; cam.top = (y1 - y0) / 2; cam.bottom = -cam.top; cam.updateProjectionMatrix(); for (let i = 0; i < N; i++) { const a = i / N * Math.PI * 2, y = (y0 + y1) / 2; cam.position.set(Math.sin(a) * 30, y, Math.cos(a) * 30); cam.lookAt(0, y, 0); A.viewport.set(at[j][0] + i * W, at[j][1], W, H); A.scissor.copy(A.viewport); A.scissorTest = true; renderer.setRenderTarget(A); renderer.render(sc, cam); } });
  // let the colours run out over the edge, so that smaller copies of the picture get no dark seams
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, uniforms: { a: { value: null }, b: { value: null }, d: { value: 1 }, turn: { value: 0 }, last: { value: 0 } }, vertexShader: 'out vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: `uniform sampler2D a,b; uniform float d,last,turn; in vec2 u; layout(location=0) out vec4 x; layout(location=1) out vec4 y; void main(){ vec2 s=vec2(${w}.,${h}.); x=texture(a,u); y=texture(b,u); if(y.a<.5){ vec4 p=vec4(0.),q=vec4(0.); for(int i=0;i<4;i++){ float t=float(i)*1.5708+turn; vec2 v=u+floor(vec2(cos(t),sin(t))*d+.5)/s; vec4 g=texture(b,v); if(g.a>.4){ p+=vec4(texture(a,v).rgb,1.); q+=vec4(g.rgb,1.); } } if(p.a>0.){ x=vec4(p.rgb/p.a,0.); y=vec4(q.rgb/q.a,.45); } } if(last>.5) y.a=1.; }` })), qs = new THREE.Scene(); quad.frustumCulled = false; qs.add(quad);
  A.scissorTest = false; A.viewport.set(0, 0, w, h); const D = [1, 1, 2, 4, 8, 16]; D.forEach((d, i) => { const u = quad.material.uniforms; u.a.value = A.textures[0]; u.b.value = A.textures[1]; u.d.value = d; u.turn.value = i % 2 * Math.PI / 4; if (i === D.length - 1) { u.last.value = 1; B.textures.forEach((t, k) => { t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4; t.name = k ? 'card shape' : 'card colour'; }); } renderer.setRenderTarget(B); renderer.clear(); renderer.render(qs, cam); [A, B] = [B, A]; });
  renderer.setRenderTarget(old); renderer.setClearColor(cc, ca); renderer.autoClear = auto; B.dispose(); mat.dispose(); o.geometry.dispose(); quad.material.dispose(); quad.geometry.dispose();
  const m = new PaintedMaterial({ alphaTest: .5, wrap: .26, side: THREE.DoubleSide }), base = m.onBeforeCompile.bind(m), all = { value: 0 }, U = { cA: { value: A.textures[0] }, cB: { value: A.textures[1] }, cF: { value: cF }, cG: { value: cG }, cP: { value: cP }, cAll: all, kEye: FX.eye, kReach: kit.reach }; m.alphaToCoverage = true; /* soft edges, without touching the transparency of the canvas */ Object.assign(m, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.ZeroFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor });
  m.onBeforeCompile = (s) => { base(s); Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute vec4 a0,a1; attribute vec3 a2; uniform vec4 cF[${names.length}],cG[${names.length}],cP[${cP.length}]; uniform vec3 kEye,fxSun,fxFog,fxCool,fxGlow; uniform float cAll,kReach,fxMist; flat varying float cN0; varying vec4 cZ; ${HAZE} float cv(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); vec4 h=fract(sin(vec4(dot(i,vec2(127.1,311.7)),dot(i+vec2(1.,0.),vec2(127.1,311.7)),dot(i+vec2(0.,1.),vec2(127.1,311.7)),dot(i+1.,vec2(127.1,311.7))))*43758.5453); return mix(mix(h.x,h.y,f.x),mix(h.z,h.w,f.x),f.y); } varying vec2 cU; flat varying vec3 cV; flat varying vec4 cQ; varying vec3 cT; varying float cD; flat varying vec3 cR; varying float cH;`)
      .replace('#include <begin_vertex>', `vec3 transformed; { int K=int(a1.y+.5); vec4 F=cF[K]; cQ=cG[K]; vec2 f=normalize(cameraPosition.xz-a0.xz); cR=vec3(f.y,0.,-f.x); float v=(atan(f.x,f.y)-a1.x)/6.2831853*F.w,d=distance(a0.xz,kEye.xz),nr=a1.z*kReach; cV=vec3(floor(v),fract(v),F.w); cD=mix(smoothstep(nr-2.5,nr-5.,d),0.,cAll); cH=position.y; int W=int(position.y*5.+.5); float wd=position.x*cP[K*2+W/4][W%4]; cN0=cv(a0.xz*.16+3.); float y=mix(F.y,F.z,position.y); vec3 o=vec3(0.,y,0.)+cR*wd*F.x; float k=(.4+.6*sin(a0.x*.21+a0.z*.17+fxTime*.7))*min(max(y,0.)*max(y,0.)*.010,.14); o.xz+=k*vec2(sin(fxTime*1.5+a0.x*1.9),cos(fxTime*1.2+a0.z*2.1)); transformed=a0.xyz+o*a0.w*smoothstep(a1.w,a1.w*.85,d); if(cD>=1.||d>a1.w||(cAll>.5&&a1.w<150.)) transformed=vec3(0.,-900.,0.); cZ=hazeOf(transformed); cU=vec2(wd*.5+.5,position.y); cT=a2*mix(vec3(.86,.93,.94),vec3(1.12,1.05,.90),cN0); }`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nuniform sampler2D cA,cB; varying vec2 cU; flat varying vec3 cV; flat varying vec4 cQ; varying vec3 cT; varying float cD; flat varying vec3 cR; varying float cH; varying vec4 cZ; ${DOOR}`)
      .replace('#include <map_fragment>', `if(door()<cD) discard; float blend=smoothstep(.36,.64,cV.y); vec2 cp=clamp(cU,vec2(.004),vec2(.996))*cQ.zw; vec2 ts=fwidth(cU)*cQ.zw*vec2(${w}.,${h}.); vec2 gx=dFdx(cU)*cQ.zw,gy=dFdy(cU)*cQ.zw; vec4 cq=vec4(0.); vec3 nq=vec3(0.); for(int i=0;i<2;i++){ float k=i==0?1.-blend:blend; if(k<=0.) continue; vec2 at=cQ.xy+vec2(mod(cV.x+float(i),cV.z)*cQ.z,0.)+cp; cq+=k*textureGrad(cA,at,gx,gy); nq+=k*textureGrad(cB,at,gx,gy).xyz; } nq=nq*2.-1.; float lod=max(0.,log2(max(ts.x,ts.y))); diffuseColor=vec4(pow(cq.rgb,vec3(2.2))*cT,min(1.,cq.a*(1.+.28*lod)));`)
      .replace('#include <normal_fragment_begin>', 'float faceDirection=1.; vec3 cN=normalize(cR*nq.x+vec3(0.,1.,0.)*nq.y+vec3(-cR.z,0.,cR.x)*nq.z); vec3 normal=cN; vec3 nonPerturbedNormal=normal;')
      // only sun and sky, worked out by hand: no lamps, no shadow map. A crown shades itself: less sun low down and on the side turned away
      .replace('#include <lights_fragment_begin>', `float cs=dot(cN,fxSun),cd=saturate((cs+uWrap)/(1.+uWrap)); cd*=mix(cd,1.,.55); vec3 cl=diffuseColor.rgb*RECIPROCAL_PI; reflectedLight.directDiffuse=cl*directionalLights[0].color*cd*mix(.52,1.,smoothstep(-.15,.75,cs*.7+cH*.55)); reflectedLight.indirectDiffuse=cl*mix(hemisphereLights[0].groundColor,hemisphereLights[0].skyColor,.5*cN.y+.5);`)
      .replace('#include <lights_fragment_maps>', '').replace('#include <lights_fragment_end>', '').replace('gl_FragColor.rgb=haze(gl_FragColor.rgb,vW);', 'gl_FragColor.rgb=mix(gl_FragColor.rgb,cZ.rgb,cZ.a);'); };
  m.customProgramCacheKey = () => 'card';
  // one mesh for the land and one each for the islands in the west, north and east: what lies behind you is not drawn
  const part = (t) => (Math.abs(t.x) < 64 && t.z < 48 ? 0 : t.x < -90 ? 1 : t.x > 100 ? 3 : 2), root = new THREE.Group(); root.name = 'cards'; root.atlas = A; scene.add(root);
  for (let q = 0; q < 4; q++) {
    const L0 = list.filter((t) => part(t) === q); if (!L0.length) continue; const [g, lay] = field(L0, names, RUNGS), mesh = new THREE.Mesh(g, m), box = new THREE.Box3(); for (const t of L0) { const k = kit.kinds[t.kind]; box.expandByPoint(new V(t.x, t.y, t.z).addScalar(k.r * 2 * t.s)); box.expandByPoint(new V(t.x, t.y, t.z).addScalar(-k.r * 2 * t.s)); } g.boundingSphere = box.getBoundingSphere(new THREE.Sphere()); mesh.renderOrder = 1.2; mesh.matrixAutoUpdate = false; mesh.lay = lay; root.add(mesh);
    mesh.onBeforeRender = (r, s, c) => { all.value = c === mirror() ? 1 : 0; m.uniformsNeedUpdate = true; };
  }
  root.count = list.length; root.sort = (e) => root.children.forEach((o) => o.lay(e)); return root;
}
