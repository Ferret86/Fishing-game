// dev-only: renders the player in the exact framing of the concept drawing (1024x1536).
// It also fits the stance of the drawing (window.fit) and carries its painted planes over to the model's own texture sheets (window.project).
import * as THREE from 'three'; import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'; import { PaintedMaterial } from './render/PaintedMaterial.js'; import STANCE from '../art/reference/stance.json';
const q = new URLSearchParams(location.search), V3 = THREE.Vector3, Q4 = THREE.Quaternion, D2 = Math.PI / 180;
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(1024, 1536); r.shadowMap.enabled = q.has('shadow'); document.body.append(r.domElement);
const sc = new THREE.Scene(), BG = new THREE.Color('#55657c'); sc.background = BG;
const sun = new THREE.DirectionalLight('#fff0dc', 1.75); sun.castShadow = q.has('shadow'); sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 14; sun.shadow.normalBias = .02; Object.assign(sun.shadow.camera, { left: -1.4, right: 1.4, top: 1.4, bottom: -1.4, near: .1, far: 14 });
sun.position.set(-2.2, 6.4, 4.2); sun.target.position.set(0, .9, 0); sc.add(sun, sun.target, new THREE.HemisphereLight('#dfe4f2', '#8d8078', 1.85));
const g = (await new GLTFLoader().loadAsync('/assets/player.glb?' + Date.now())).scene; PaintedMaterial.adopt(g); const meshes = []; g.traverse((o) => { o.frustumCulled = false; if (o.isMesh) meshes.push(o); }); sc.add(g); g.updateMatrixWorld(true);
const B = (n) => g.getObjectByName(n), bones = []; g.traverse((o) => { if (o.isBone) bones.push([o, o.position.clone(), o.quaternion.clone()]); }); const REST = B('head').getWorldQuaternion(new Q4()), X = new V3(1, 0, 0), Y = new V3(0, 1, 0), Z = new V3(0, 0, 1);
const cam = new THREE.PerspectiveCamera(22, 1024 / 1536, .1, 50), D = 768 * .00118 / Math.tan(11 * D2); cam.position.set(0, .87, D); cam.lookAt(0, .845, 0); cam.updateMatrixWorld();
// every entry is one number of the pose: "bone.x|z" shifts in metres, "bone.rx|ry|rz" turns in degrees around world axes
const turn = (n, ax, a) => { const b = B(n), P = b.parent.getWorldQuaternion(new Q4()), W = b.getWorldQuaternion(new Q4()); W.premultiply(new Q4().setFromAxisAngle(ax, a * D2)); b.quaternion.copy(P.invert().multiply(W)); b.updateMatrixWorld(true); };
const move = (n, d) => { const b = B(n), W = b.getWorldPosition(new V3()).add(d); b.position.copy(b.parent.worldToLocal(W)); b.updateMatrixWorld(true); };
const ORDER = ['hips', 'thighL', 'thighR', 'shinL', 'shinR', 'footL', 'footR', 'spine', 'chest', 'clavL', 'clavR', 'armL', 'armR', 'foreL', 'foreR', 'handL', 'handR', 'neck', 'fingL', 'fingR', 'thumbL', 'thumbR'];
export function pose(p) {
  for (const [b, a, c] of bones) { b.position.copy(a); b.quaternion.copy(c); } g.rotation.y = 17 * D2; g.position.y = .016; g.updateMatrixWorld(true);
  for (const n of ORDER) { const v = (k) => p[n + '.' + k] || 0; if (v('x') || v('z')) move(n, new V3(v('x'), v('z'), 0)); if (v('rx')) turn(n, X, v('rx')); if (v('ry')) turn(n, Y, v('ry')); if (v('rz')) turn(n, Z, v('rz')); }
  const hd = B('head'), P = hd.parent.getWorldQuaternion(new Q4()); hd.quaternion.copy(P.invert().multiply(new Q4().setFromAxisAngle(Y, -18 * D2)).multiply(REST)); hd.position.copy(hd.parent.worldToLocal(new V3(-.0229 + .006 * Math.sin(18 * D2), 1.455, -.006))); g.updateMatrixWorld(true);
}
if (!q.has('rest')) pose(STANCE); r.render(sc, cam);
const img = (u) => new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.src = u; });
const pixels = (i, w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingQuality = 'high'; x.drawImage(i, 0, 0, w, h); return x.getImageData(0, 0, w, h).data; };
const lin = (v) => (v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4), srgb = (v) => (v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055);
// ---- coordinate descent on the pose until picture and drawing overlap
window.fit = async (keys, rounds = 4) => {
  const w = 384, h = 576, ref = pixels(await img('/art/reference/player.png'), w, h), rt = new THREE.WebGLRenderTarget(w, h, { colorSpace: THREE.SRGBColorSpace, samples: 0 }), buf = new Uint8Array(w * h * 4), p = { ...STANCE }; rt.texture.colorSpace = THREE.SRGBColorSpace; let evals = 0;
  const cls = (a, b, c) => (Math.abs(a - 85) + Math.abs(b - 101) + Math.abs(c - 124) < 34 ? 0 : 1); const loss = (o) => { evals++; pose(o); r.setRenderTarget(rt); r.render(sc, cam); r.readRenderTargetPixels(rt, 0, 0, w, h, buf); r.setRenderTarget(null); let s = 0; for (let y = 0; y < h * .94; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4, j = ((h - 1 - y) * w + x) * 4, d = Math.min(120, Math.abs(ref[i] - buf[j]) + Math.abs(ref[i + 1] - buf[j + 1]) + Math.abs(ref[i + 2] - buf[j + 2])); s += d + (cls(ref[i], ref[i + 1], ref[i + 2]) !== cls(buf[j], buf[j + 1], buf[j + 2]) ? 260 : 0); } let reg = 0; for (const k in o) reg += /r[xyz]$/.test(k) ? (o[k] / 12) ** 2 : (o[k] / .02) ** 2; return s / 1e4 + reg * .05; };
  // random search with shrinking steps over a few joints at a time, so joints that only help together are found
  let sd = 7; const rnd = () => ((sd = (sd * 16807) % 2147483647) / 2147483647), gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-9)) * Math.cos(6.2832 * rnd()); for (const k of keys) p[k] ??= 0;
  let best = loss(p); const first = best; for (let n = 0; n < rounds; n++) { const t = (1 - n / rounds) ** 1.5 + .06, o = { ...p }, c = 1 + Math.floor(rnd() * 3), a = Math.floor(rnd() * keys.length); for (let i = 0; i < c; i++) { const k = keys[i === 0 ? a : rnd() < .5 ? (a + 1 + Math.floor(rnd() * 4)) % keys.length : Math.floor(rnd() * keys.length)]; o[k] += gauss() * t * (/r[xyz]$/.test(k) ? 4 : .008); } const l = loss(o); if (l < best) { best = l; Object.assign(p, o); } }
  for (const k in p) p[k] = +p[k].toFixed(4); pose(p); return { first, best, evals, p };
};
// ---- which painted thing a colour belongs to: 0 backdrop, 1 skin, 2 shirt, 3 hair/ink, 4 orange, 5 denim, 6 pale
const kind = (a, b, c) => { if (Math.abs(a - 85) + Math.abs(b - 101) + Math.abs(c - 124) < 30) return 0; const m = Math.max(a, b, c); if (a > 165 && b < 135 && c < 95 && a > b * 1.65) return 4; if (a > b * 1.28 && a > c * 1.45) return 1; if (c > b * 1.22 && c > a * 1.12 && m < 135) return 2; if (m < 62) return 3; if (c >= a - 6 && m > 82) return 5; if (m > 150) return 6; return 3; };
/** the drawing, divided by the light that falls on the plain white model, gives the paint that has to be on the texture sheets */
window.project = async (url, K = 5) => {
  const R = pixels(await img(url), 1024 * K, 1536 * K), W = 1024 * K, H = 1536 * K, NAMES = ['body', 'face', 'bodyR'], NW = [2048, 2048, 1280], N = 2048, ID = (m) => Math.max(0, NAMES.indexOf(m.name)), sum = NW.map((n) => new Float32Array(n * N * 4)); pose(STANCE);
  const uvt = NW.map((n, id) => { const d = new Float32Array(n * N * 4); for (let y = 0; y < N; y++) for (let x = 0; x < n; x++) { const i = (y * n + x) * 4; d[i] = x; d[i + 1] = y; d[i + 2] = id + 1; d[i + 3] = 1; } const t = new THREE.DataTexture(d, n, N, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t; });
  const white = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); white.needsUpdate = true; const rt = new THREE.WebGLRenderTarget(1024, 1536, { type: THREE.FloatType, samples: 0 }), own = meshes.map((o) => o.material), base = [];
  for (const m of own.flat()) { const id = ID(m); base[id] = pixels(m.map.image, NW[id], N); }
  const uvM = own.map((m) => new THREE.MeshBasicMaterial({ map: uvt[ID(m)] })), nM = new THREE.MeshNormalMaterial({ flatShading: true }); sc.background = null; r.setClearColor(0, 0);
  const grab = () => { r.setRenderTarget(rt); r.clear(); r.render(sc, cam); const b = new Float32Array(1024 * 1536 * 4); r.readRenderTargetPixels(rt, 0, 0, 1024, 1536, b); return b; }; let used = 0;
  // distance to the backdrop, so blurry outline pixels are never taken
  const edge = new Uint8Array(W * H); { const bg = new Uint8Array(W * H); const st = [0]; bg[0] = 1; while (st.length) { const i = st.pop(), x = i % W; for (const j of [x ? i - 1 : -1, x < W - 1 ? i + 1 : -1, i - W, i + W]) if (j >= 0 && j < W * H && !bg[j] && Math.abs(R[j * 4] - 85) + Math.abs(R[j * 4 + 1] - 101) + Math.abs(R[j * 4 + 2] - 124) < 24) { bg[j] = 1; st.push(j); } } const e = Math.round(2 * K); for (let y = 0; y < H; y++) { let last = -99; for (let x = 0; x < W; x++) { if (bg[y * W + x]) last = x; if (x - last <= e) edge[y * W + x] = 1; } last = 1e9; for (let x = W - 1; x >= 0; x--) { if (bg[y * W + x]) last = x; if (last - x <= e) edge[y * W + x] = 1; } } }
  for (let ty = 0; ty < K; ty++) for (let tx = 0; tx < K; tx++) {
    cam.setViewOffset(W, H, tx * 1024, ty * 1536, 1024, 1536); meshes.forEach((o, i) => (o.material = uvM[i])); const U = grab(); meshes.forEach((o) => (o.material = nM)); const F = grab(); meshes.forEach((o, i) => { o.material = own[i]; own[i].mapSave = own[i].map; own[i].map = white; }); const L = grab(); meshes.forEach((o, i) => (own[i].map = own[i].mapSave));
    for (let y = 0; y < 1536; y++) for (let x = 0; x < 1024; x++) { const j = ((1535 - y) * 1024 + x) * 4; if (U[j + 2] < .5) continue; const id = Math.round(U[j + 2]) - 1, n = NW[id], u0 = Math.round(U[j]), u = u0 + (id === 2 ? 768 : 0), v = Math.round(U[j + 1]), px = ty * 1536 + y, pi = px * W + tx * 1024 + x; if (edge[pi]) continue; const i = pi * 4, k = kind(R[i], R[i + 1], R[i + 2]); if (!k && !(id === 0 && v >= 800 && v < 1280)) continue; const t = (v * n + u0) * 4, bk = kind(base[id][t], base[id][t + 1], base[id][t + 2]);
      if (id !== 1) { if (u < 1520 && v < 800) { if (![1, 2, 3].includes(k) || (k === 3 && px < 296 * K)) continue; } else if (u >= 1520 && v < 1280) { if (k !== 1) continue; } else if (v >= 800 && v < 1280) { if (k === 1 || k === 4) continue; } else if (u >= 768 && v >= 1280) { if (![4, 6, 1].includes(k)) continue; } else if (u >= 512 && v >= 1664 && v < 1920) { if (k !== 1) continue; } else continue; }
      else if (px < 158 * K && k === 3 && bk !== 3) { const X0 = (tx * 1024 + x) / K; if (px < 118 * K || X0 < 412 || (X0 > 452 && X0 < 478) || X0 > 536) continue; }
      if (id === 1 && k === 3) { const X0 = (tx * 1024 + x) / K; if (X0 < 411 || (px > 181 * K && (X0 < 425 || X0 > 508))) continue; }
      const w = Math.max(0, F[j + 2] * 2 - 1 - .2) ** 1.5; if (w <= 0 || L[j] < .16) continue; const s = sum[id]; for (let c = 0; c < 3; c++) s[t + c] += w * lin(R[i + c] / 255) / Math.max(.02, L[j + c]); s[t + 3] += w; used++; }
  }
  cam.clearViewOffset(); sc.background = BG; r.setRenderTarget(null); r.render(sc, cam);
  const out = {}; NAMES.forEach((n, id) => { for (const part of ['rgb', 'w']) { const c = document.createElement('canvas'); c.width = NW[id]; c.height = N; const x = c.getContext('2d'), D_ = x.createImageData(NW[id], N), s = sum[id]; for (let i = 0; i < NW[id] * N; i++) { const w = s[i * 4 + 3]; for (let k = 0; k < 3; k++) D_.data[i * 4 + k] = part === 'w' ? Math.min(255, w * 60) : w > 0 ? Math.max(0, Math.min(255, 255 * srgb(s[i * 4 + k] / w))) : 0; D_.data[i * 4 + 3] = 255; } x.putImageData(D_, 0, 0); out[n + '_' + part] = c.toDataURL('image/png').split(',')[1]; } }); out.used = used; return out;
};
window.READY = true;
