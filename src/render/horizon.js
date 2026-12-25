import * as THREE from 'three';
/** What stands in the sky, in a single draw call. */
const V = THREE.Vector3, clamp = THREE.MathUtils.clamp;
const rng = (sd) => () => (sd = (sd * 16807) % 2147483647) / 2147483647;
/** Fair-weather clouds: flat underneath, heaped on top. Light and shade come from where the sun really stands. su: uniforms of the sky */
export function clouds(scene, su) {
  const R = rng(7), pos = [], nor = [], hgt = [], a = new V(), b = new V(), c = new V(), n = new V(), m = new V(), M = new THREE.Matrix4(), N = 14;
  const puff = (o, s, sq, top) => { const g = new THREE.IcosahedronGeometry(s, 1), p = g.attributes.position, spin = R() * 6.28; g.rotateY(spin); for (let i = 0; i < p.count; i += 3) { [a, b, c].forEach((v, k) => { v.fromBufferAttribute(p, i + k); v.y *= sq; v.add(o); }); if (Math.max(a.y, b.y, c.y) < .4) continue; /* nobody sees the inside of the flat bottom */ [a, b, c].forEach((v) => { if (v.y < 0) v.y *= .10; }); n.copy(b).sub(a).cross(m.copy(c).sub(a)).normalize(); for (const v of [a, b, c]) { const s0 = m.copy(v).sub(o).normalize().lerp(n, .55).normalize(); pos.push(v.x, v.y, v.z); nor.push(s0.x, s0.y, s0.z); hgt.push(clamp(v.y / top, 0, 1)); } } };
  const out = { p: [], n: [], h: [] };
  for (let i = 0; i < N; i++) {
    pos.length = nor.length = hgt.length = 0; const big = i % 3 === 0, k = big ? 4 : 3, W = big ? 13 : 8.5, top = big ? 26 : 13; for (let j = 0; j < k; j++) { const u = (j - (k - 1) / 2) / (k / 2), s = W * (1 - .45 * Math.abs(u)) * (.8 + R() * .35); puff(new V(u * W * 1.75, s * .22, R() * W * .5 - W * .25), s, .80, top); } if (big) { puff(new V(W * (R() - .6) * .9, W * .85, 0), W * .78, .95, top); puff(new V(W * (.25 + R() * .4), W * .60, W * .2), W * .56, .9, top); } else puff(new V(W * (R() - .5) * .8, W * .50, 0), W * .60, .9, top);
    const an = i / N * 6.283 + R() * .32, d = big ? 330 + R() * 60 : 285 + R() * 90, y = big ? 34 + R() * 26 : 66 + R() * 62; M.makeRotationY(an + Math.PI).setPosition(Math.sin(an) * d, y, Math.cos(an) * d); const q = big ? 1.45 : 1; for (let j = 0; j < pos.length; j += 3) { a.set(pos[j] * q, pos[j + 1] * q, pos[j + 2] * q).applyMatrix4(M); out.p.push(a.x, a.y, a.z); a.set(nor[j], nor[j + 1], nor[j + 2]).transformDirection(M); out.n.push(a.x, a.y, a.z); } out.h.push(...hgt);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(out.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(out.n, 3)); g.setAttribute('h', new THREE.Float32BufferAttribute(out.h, 1));
  const mat = new THREE.ShaderMaterial({ uniforms: su, fog: false, toneMapped: false, vertexShader: `attribute float h; uniform vec3 sd; varying float vh,vl; varying vec3 vd; void main(){ vec3 n=normalize(mat3(modelMatrix)*normal); vec4 w=modelMatrix*vec4(position,1.); vd=w.xyz-cameraPosition; vh=h; vl=dot(n,normalize(sd+vec3(0.,.25,0.))); gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `uniform vec3 top,hor,sd,sc,cool; uniform float night; varying float vh,vl; varying vec3 vd; void main(){ vec3 d=normalize(vd); float mu=dot(d,sd),low=1.-smoothstep(.05,.55,sd.y); float lit=smoothstep(-.45,.85,vl); vec3 ho=mix(hor,cool,smoothstep(.3,-.8,mu));
      vec3 hi=mix(mix(vec3(1.02,1.,.965),sc*1.02,.18+.62*low),ho,.10),lo=mix(mix(top,ho,.50),sc,.10)*vec3(.95,.92,.99); hi=mix(hi,mix(top,vec3(.40,.47,.72),.55),night); lo=mix(lo,top*1.15,night);
      vec3 c=mix(lo,hi,lit*(.55+.45*vh)+.10*vh); c+=sc*pow(max(mu,0.),9.)*(1.-lit)*.38*(1.-night); /* light comes through the edges towards the sun */ c=mix(c,ho,.10+.42*smoothstep(.20,.03,d.y)); gl_FragColor=vec4(c,1.);
      #include <colorspace_fragment>
      }` });
  const o = new THREE.Mesh(g, mat); o.frustumCulled = false; o.name = 'clouds'; scene.add(o); return o;
}
