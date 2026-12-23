// dev-only: renders the player in the exact framing of the concept reference (1024x1536)
import * as THREE from 'three'; import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'; import { PaintedMaterial } from './render/PaintedMaterial.js';
const q = new URLSearchParams(location.search);
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(1024, 1536); r.shadowMap.enabled = true; r.shadowMap.type = THREE.VSMShadowMap; document.body.append(r.domElement);
const sc = new THREE.Scene(); sc.background = new THREE.Color('#55657c');
const sun = new THREE.DirectionalLight('#fff0dc', 1.75); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 6; sun.shadow.blurSamples = 16; sun.shadow.normalBias = .02; Object.assign(sun.shadow.camera, { left: -1.4, right: 1.4, top: 1.4, bottom: -1.4, near: .1, far: 14 });
sun.position.set(-2.2, 6.4, 4.2); sun.target.position.set(0, .9, 0); sc.add(sun, sun.target, new THREE.HemisphereLight('#dfe4f2', '#8d8078', 1.85));
const g = (await new GLTFLoader().loadAsync('/assets/player.glb')).scene; PaintedMaterial.adopt(g); g.traverse((o) => (o.frustumCulled = false)); sc.add(g); g.updateMatrixWorld(true); const REST = g.getObjectByName('head').getWorldQuaternion(new THREE.Quaternion());
// the stance of the drawing: body turned to her left, hips swayed, spine countering, head turned back towards the viewer
const D2 = Math.PI / 180, Y = new THREE.Vector3(0, 1, 0), Zv = new THREE.Vector3(0, 0, 1), B = (n) => g.getObjectByName(n), num = (k, d) => +(q.get(k) ?? d); if (q.get('rest') === null) {
  g.rotation.y = num('by', 17) * D2; g.position.y = .016; g.updateMatrixWorld(true);
  const turn = (n, ax, a) => { const b = B(n), P = b.parent.getWorldQuaternion(new THREE.Quaternion()), W = b.getWorldQuaternion(new THREE.Quaternion()); W.premultiply(new THREE.Quaternion().setFromAxisAngle(ax, a * D2)); b.quaternion.copy(P.invert().multiply(W)); g.updateMatrixWorld(true); };
  const at = (n, x) => { const b = B(n), W = b.getWorldPosition(new THREE.Vector3()); W.x = x; b.position.copy(b.parent.worldToLocal(W)); g.updateMatrixWorld(true); };
  at('hips', num('px', .0)); const roll = num('roll', 0), sp = num('sp', -.5); turn('hips', Zv, 0); for (const S of ['L', 'R']) { turn('thigh' + S, Zv, -num('leg', 3.2)); turn('foot' + S, Zv, num('leg', 3.2)); } turn('spine', Zv, sp + roll); turn('chest', Zv, -roll); const mv = (n, d) => { const W = B(n).getWorldPosition(new THREE.Vector3()); at(n, W.x + d); }; mv('chest', num('cx', -.012)); mv('neck', num('nx', -.004)); mv('clavL', num('kx', -.003)); mv('clavR', num('kx', -.003)); for (const S of ['L', 'R']) turn('arm' + S, Zv, -num('arm', -.2)); turn('head', Zv, -sp); 
  const hd = B('head'), Q = new THREE.Quaternion().setFromAxisAngle(Y, -18 * D2); { const P = hd.parent.getWorldQuaternion(new THREE.Quaternion()); hd.quaternion.copy(P.invert().multiply(Q).multiply(REST)); g.updateMatrixWorld(true); at('head', -.0229 + .0); const W = hd.getWorldPosition(new THREE.Vector3()); W.set(-.0229 + .006 * Math.sin(-18 * D2) * -1, 1.455, -.006); hd.position.copy(hd.parent.worldToLocal(W)); }
}
const cam = new THREE.PerspectiveCamera(22, 1024 / 1536, .1, 50); const H = 1536 * .00118, D = H / 2 / Math.tan(11 * Math.PI / 180); cam.position.set(.0, .87, D); cam.lookAt(0, .845, 0);
r.render(sc, cam); window.READY = true;
