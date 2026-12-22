// dev-only turntable: viewer.html?m=player&views=front,side,back,34&zoom=head
import * as THREE from 'three'; import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'; import { PaintedMaterial } from './render/PaintedMaterial.js';
const q = new URLSearchParams(location.search), names = (q.get('m') || 'player').split(','), views = (q.get('v') || '-20,0,90,180').split(',').map(Number), y = +(q.get('y') || .87), h = +(q.get('h') || 1.9), elev = +(q.get('e') || 0.05);
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(innerWidth, innerHeight); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; document.body.append(r.domElement); r.setScissorTest(true);
const sc = new THREE.Scene(); sc.background = new THREE.Color('#5b6c84');
const sun = new THREE.DirectionalLight('#ffe2b8', 2.6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 5; sun.shadow.normalBias = .01; Object.assign(sun.shadow.camera, { left: -h, right: h, top: h, bottom: -h, near: .1, far: 20 }); sc.add(sun, sun.target, new THREE.HemisphereLight('#b9cdf5', '#8a7f8c', 1.75));
const g = new THREE.Mesh(new THREE.CircleGeometry(h * 3, 40).rotateX(-Math.PI / 2), new PaintedMaterial({ tint: '#7486a0' })); g.receiveShadow = true; if (!q.get('nog')) sc.add(g);
const all = await Promise.all(names.map((n) => new GLTFLoader().loadAsync('/assets/' + n + '.glb')));
all.forEach((a, i) => { PaintedMaterial.adopt(a.scene); if (q.get('o')) a.scene.traverse((c) => { if (c.name && c.parent === a.scene) c.visible = q.get('o').split(',').includes(c.name); }); a.scene.position.x = (i - (all.length - 1) / 2) * +(q.get('gap') || .8); a.scene.traverse((o) => (o.frustumCulled = false)); sc.add(a.scene); });
const n = views.length, W = innerWidth / n, cam = new THREE.PerspectiveCamera(20, W / innerHeight, .1, 500), d = h / 2 / Math.tan(Math.PI / 18);
views.forEach((v, i) => { const a = v * Math.PI / 180; cam.position.set(Math.sin(a) * d, y + d * elev, Math.cos(a) * d); cam.lookAt(0, y, 0); sun.position.set(Math.sin(a - .75) * 6, y + 5, Math.cos(a - .75) * 6); sun.target.position.set(0, y, 0); r.setViewport(i * W, 0, W, innerHeight); r.setScissor(i * W, 0, W, innerHeight); r.render(sc, cam); });
window.READY = true;
