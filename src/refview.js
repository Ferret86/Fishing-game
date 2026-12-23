// dev-only: renders the player in the exact framing of the concept reference (1024x1536)
import * as THREE from 'three'; import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'; import { PaintedMaterial } from './render/PaintedMaterial.js';
const q = new URLSearchParams(location.search), yaw = +(q.get('yaw') || 14) * Math.PI / 180, hy = +(q.get('hy') || 10) * Math.PI / 180;
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(1024, 1536); r.shadowMap.enabled = true; r.shadowMap.type = THREE.VSMShadowMap; document.body.append(r.domElement);
const sc = new THREE.Scene(); sc.background = new THREE.Color('#55657c');
const sun = new THREE.DirectionalLight('#fff0dc', 1.75); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 6; sun.shadow.blurSamples = 16; sun.shadow.normalBias = .02; Object.assign(sun.shadow.camera, { left: -1.4, right: 1.4, top: 1.4, bottom: -1.4, near: .1, far: 14 });
sun.position.set(-2.2, 6.4, 4.2); sun.target.position.set(0, .9, 0); sc.add(sun, sun.target, new THREE.HemisphereLight('#dfe4f2', '#8d8078', 1.85));
const g = (await new GLTFLoader().loadAsync('/assets/player.glb')).scene; PaintedMaterial.adopt(g); g.traverse((o) => (o.frustumCulled = false)); g.rotation.y = -yaw; sc.add(g);
const hd = g.getObjectByName('head'); g.updateMatrixWorld(true); const Q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), -hy), w = hd.getWorldQuaternion(new THREE.Quaternion()), p = hd.parent.getWorldQuaternion(new THREE.Quaternion()); hd.quaternion.copy(p.invert().multiply(Q).multiply(w)); if (q.get('hx')) { g.updateMatrixWorld(true); const W = hd.getWorldPosition(new THREE.Vector3()); W.x += +q.get('hx'); hd.position.copy(hd.parent.worldToLocal(W)); }
const cam = new THREE.PerspectiveCamera(22, 1024 / 1536, .1, 50); const H = 1536 * .00118, D = H / 2 / Math.tan(11 * Math.PI / 180); cam.position.set(.0, .87, D); cam.lookAt(0, .845, 0);
r.render(sc, cam); window.READY = true;
