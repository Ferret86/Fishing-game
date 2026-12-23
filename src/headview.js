// dev-only: contact sheet of the player from six sides (?body for the torso, otherwise the head)
import * as THREE from 'three'; import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'; import { PaintedMaterial } from './render/PaintedMaterial.js';
const q = new URLSearchParams(location.search), r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(1500, 1000); r.autoClear = false; document.body.append(r.domElement);
const sc = new THREE.Scene(); sc.background = new THREE.Color('#55657c'); const sun = new THREE.DirectionalLight('#fff0dc', 1.75); sun.position.set(-2.2, 6.4, 4.2); sc.add(sun, new THREE.HemisphereLight('#dfe4f2', '#8d8078', 1.85));
const g = (await new GLTFLoader().loadAsync('/assets/player.glb')).scene; PaintedMaterial.adopt(g); sc.add(g);
if (q.get('face')) { const t = await new THREE.TextureLoader().loadAsync(`/assets/player_${q.get('face')}.jpg`); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; g.traverse((o) => { if (o.isMesh) for (const m of [o.material].flat()) if (/face/.test(m.name)) { m.map = t; } }); }
const cam = new THREE.PerspectiveCamera(16, 1, .1, 20); r.setScissorTest(true);
(q.get('a') || '0,-35,35,90,-90,180').split(',').forEach((a, i) => { const t = a * Math.PI / 180, e = +(q.get('e') || .04); g.rotation.y = -t; sun.target.position.set(0, 0, 0); if (q.has('body')) { cam.position.set(0, 1.2 + e, 3); cam.lookAt(0, 1.17, 0); } else { cam.position.set(0, 1.56 + e, 1.35); cam.lookAt(0, 1.565, 0); } const x = (i % 3) * 500, y = i < 3 ? 500 : 0; r.setViewport(x, y, 500, 500); r.setScissor(x, y, 500, 500); r.clear(); r.render(sc, cam); });
window.READY = true;
