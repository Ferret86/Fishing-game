import * as THREE from 'three';
/**
 * PaintedMaterial - the one opaque material used by everything in the harbour.
 *   base colour = hand-painted map * tint * (optional) vertex colour
 *   normals     = whatever the mesh was imported with (faceted or smooth is a modelling decision)
 *   light       = continuous soft diffuse, slightly wrapped so the terminator rolls off; no toon bands
 *   specular    = 0 by default (matte). Raise `sheen` a little for metal / wet things.
 * Never adds outlines or bloom, and output is not tone-mapped, so painted colours survive.
 */
export class PaintedMaterial extends THREE.MeshPhongMaterial {
  constructor({ map = null, tint = 0xffffff, sheen = 0, gloss = 24, vertexColors = false, wind = 0, wrap = 0.22, glow = 0, side = THREE.FrontSide, ...rest } = {}) {
    super({ map, color: tint, vertexColors, side, shininess: gloss, specular: new THREE.Color().setScalar(sheen), toneMapped: false, ...rest });
    if (map) { map.anisotropy = 8; map.colorSpace = THREE.SRGBColorSpace; }
    this.u = { wrap: { value: wrap }, wind: { value: wind }, time: PaintedMaterial.time, glow: { value: glow } };
    this.defines = { ...(this.defines || {}), ...(wind ? { WIND: 1 } : {}) };
  }
  get tint() { return this.color; }
  set glow(v) { this.u.glow.value = v; }
  set sheen(v) { this.specular.setScalar(v); }
  onBeforeCompile(s) {
    Object.assign(s.uniforms, { uWrap: this.u.wrap, uWind: this.u.wind, uTime: this.u.time, uGlow: this.u.glow });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uTime,uWind;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
      #ifdef WIND
        vec3 wp=(modelMatrix*vec4(position,1.)).xyz; float k=uWind*(.4+.6*sin(wp.x*.35+wp.z*.27+uTime*.7));
        transformed.x+=k*sin(uTime*1.7+wp.x*1.9+wp.y*1.3); transformed.z+=k*.7*cos(uTime*1.3+wp.z*2.1+wp.y);
      #endif`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uWrap,uGlow;')
      .replace('#include <lights_phong_pars_fragment>', THREE.ShaderChunk.lights_phong_pars_fragment
        .replace('float dotNL = saturate( dot( geometryNormal, directLight.direction ) );',
          `float nl = dot( geometryNormal, directLight.direction );
           float dotNL = saturate( ( nl + uWrap ) / ( 1. + uWrap ) ); dotNL *= mix( dotNL, 1., .55 );`))
      .replace('#include <opaque_fragment>', 'outgoingLight += diffuseColor.rgb * uGlow;\n#include <opaque_fragment>');
  }
  customProgramCacheKey() { return 'painted' + (this.defines.WIND || 0); }
  /** swap every imported glTF material for a PaintedMaterial, keeping map + vertex colour */
  static adopt(root, opts = {}) {
    const cache = new Map();
    root.traverse((o) => {
      if (!o.isMesh) return;
      const one = (m) => {
        if (!cache.has(m.uuid)) { const p = new PaintedMaterial({ map: m.map, vertexColors: !!o.geometry.attributes.color, ...(opts['*'] || {}), ...(opts[m.name] || {}) }); p.name = m.name; cache.set(m.uuid, p); }
        return cache.get(m.uuid);
      };
      o.material = Array.isArray(o.material) ? o.material.map(one) : one(o.material); o.castShadow = o.receiveShadow = true;
    });
    return root;
  }
}
PaintedMaterial.time = { value: 0 };
