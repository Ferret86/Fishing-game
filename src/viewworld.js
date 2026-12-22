// dev-only: free camera on the harbor. ?c=x,y,z&t=x,y,z&fov=
import * as THREE from 'three'; import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'; import { PaintedMaterial } from './render/PaintedMaterial.js';
const q = new URLSearchParams(location.search), v = (s, d) => new THREE.Vector3(...(q.get(s) || d).split(',').map(Number));
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(innerWidth, innerHeight); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; document.body.append(r.domElement);
const sc = new THREE.Scene(); sc.background = new THREE.Color('#a9cfe0'); sc.fog = new THREE.Fog('#b9d6df', 60, 330);
const sun = new THREE.DirectionalLight('#ffdcae', 2.5); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.normalBias = .04; Object.assign(sun.shadow.camera, { left: -45, right: 45, top: 45, bottom: -45, near: 1, far: 160 }); sun.position.set(-38, 42, 46); sc.add(sun, new THREE.HemisphereLight('#bcd2ff', '#a89a92', 1.75));
const g = (await new GLTFLoader().loadAsync('/assets/harbor.glb')).scene; PaintedMaterial.adopt(g); sc.add(g); sc.add(new THREE.Mesh(new THREE.PlaneGeometry(900, 900).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#3f9aa3' })));
const cam = new THREE.PerspectiveCamera(+(q.get('fov') || 45), innerWidth / innerHeight, .1, 800); cam.position.copy(v('c', '1.2,3.1,24')); cam.lookAt(v('t', '-.4,2.4,0')); r.render(sc, cam); window.READY = true;
