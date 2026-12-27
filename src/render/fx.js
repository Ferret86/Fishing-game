import * as THREE from 'three';
/** Uniforms shared by everything that is drawn, updated once per frame by World. */
export const FX = { time: { value: 0 }, night: { value: 0 }, sunDir: { value: new THREE.Vector3(0, 1, 0) }, sunCol: { value: new THREE.Color() }, fogCol: { value: new THREE.Color() }, glowCol: { value: new THREE.Color() }, coolCol: { value: new THREE.Color() }, mist: { value: 0 }, day: { value: 1 }, depth: { value: null }, bio: { value: 0 }, /** where the player's camera stands, also while mirror and shadows are drawn */ eye: { value: new THREE.Vector3() }, landT: { value: null }, landM: { value: new THREE.Matrix4() }, nearT: { value: null }, /** 1 while the reflection is drawn: everything keeps it simple */ mir: { value: 0 }, /** drift x, z and depth of the clouds' shade */ cloud: { value: new THREE.Vector4() } };
/** Value noise and a net of light are read from two small tiles painted at the start, which is a lot cheaper than working them out for every pixel. */
FX.noise = { value: tile(256, () => { const p = new Uint8Array(65536); let s = 7; for (let i = 0; i < 65536; i++) p[i] = (s = (s * 16807) % 2147483647) >> 7 & 255; return p; }) };
FX.net = { value: tile(256, () => { // lines between scattered points, 8 x 8 of them, seamless
  const p = new Uint8Array(65536), n = 8, X = [], Y = []; let s = 5; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < n * n; i++) { X.push(.08 + .84 * r()); Y.push(.08 + .84 * r()); }
  for (let j = 0; j < 256; j++) for (let i = 0; i < 256; i++) { const x = i / 32, y = j / 32, u = Math.floor(x), v = Math.floor(y); let a = 9, b = 9; for (let q = -1; q < 2; q++) for (let w = -1; w < 2; w++) { const k = ((v + q + n) % n) * n + (u + w + n) % n, d = Math.hypot(u + w + X[k] - x, v + q + Y[k] - y); if (d < a) { b = a; a = d; } else if (d < b) b = d; } const t = Math.min(1, (b - a) / .22); p[j * 256 + i] = 255 * (1 - t * t * (3 - 2 * t)); } return p; }, true) };
function tile(n, f, mip = false) { const t = new THREE.DataTexture(f(), n, n, THREE.RedFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.generateMipmaps = mip; t.needsUpdate = true; return t; }
export const NOISE = `
  uniform sampler2D fxNz,fxNet;
  float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
  float vn(vec2 p){ vec2 i=floor(p),f=p-i; return texture2D(fxNz,(i+f*f*(3.-2.*f)+.5)*.00390625).r; }
  // moving light net, as sunlight focused by small waves
  float caustic(vec2 p,float t){ p+=.34*vec2(sin(p.y*1.3+t*.7),cos(p.x*1.1-t*.6)); vec2 q=mat2(.8,.6,-.6,.8)*p+.22*vec2(sin(p.y*2.1-t*.9),cos(p.x*1.9+t*.8)); return max(texture2D(fxNet,p*.125+vec2(t*.010,-t*.007)).r,texture2D(fxNet,q*.171+vec2(.46-t*.009,t*.011)).r); }`;
/** shade of the clouds that drift overhead, 1 = full sun */
export const CLOUD = `
  uniform vec4 fxCl; float cloudSh(vec3 w){ vec2 p=(w.xz-w.y*fxSun.xz/max(fxSun.y,.3))*.019+fxCl.xy; return 1.-fxCl.z*smoothstep(.60,.74,vn(p)*.64+vn(p*2.7+9.)*.36); }`;
/** how much sun reaches a place far from the player: read from one still picture of the whole land, see LandShadow */
const LANDSH = `
  uniform highp sampler2DShadow fxShT; uniform mat4 fxShM;
  float landSh(vec3 w){ vec3 q=(fxShM*vec4(w,1.)).xyz; float e=max(abs(q.x-.5),abs(q.y-.5)); if(e>.5||q.z>1.) return 1.; q.z-=.0011; float a=6.2832*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),c=cos(a)*.00062,s=sin(a)*.00062; return mix(.25*(texture(fxShT,vec3(q.xy+vec2(c,s),q.z))+texture(fxShT,vec3(q.xy+vec2(-s,c),q.z))+texture(fxShT,vec3(q.xy-vec2(c,s),q.z))+texture(fxShT,vec3(q.xy+vec2(s,-c),q.z))),1.,smoothstep(.47,.5,e)); }`;
export const FXU = LANDSH + `
  #define LANDSHADE landSh(vW)
  #define CLOUDSHADE cloudSh(vW)
  uniform highp sampler2DShadow fxNearT; uniform float fxMir;
  uniform float fxTime,fxNight,fxMist,fxDay,fxBio; uniform vec3 fxSun,fxSunC,fxFog,fxGlow,fxCool; uniform sampler2D fxDepth; float vn(vec2 p);` + CLOUD;
/** aerial perspective: distance haze that warms towards the sun and settles over the water at dawn */
export const HAZE = `
  vec4 hazeOf(vec3 wp){ vec3 d=wp-cameraPosition; float l=length(d); d/=l; float mr=dot(d,fxSun),mu=max(mr,0.); float f=smoothstep(70.,420.,l); f=max(f,.09*(1.-exp(-l*.007)));
    float low=exp(-max(wp.y,0.)*.35)*fxMist*(1.-exp(-l*.022)); f=1.-(1.-f)*(1.-low); vec3 a=mix(mix(fxFog,fxCool,smoothstep(.3,-.8,mr)),fxGlow,min(1.,(.10+.90*pow(mu,5.))*pow(mu,1.5))*.75); return vec4(a,f); }
  vec3 haze(vec3 c,vec3 wp){ vec4 h=hazeOf(wp); return mix(c,h.rgb,h.a); }`;
export const bindFX = (u) => Object.assign(u, { fxTime: FX.time, fxNight: FX.night, fxSun: FX.sunDir, fxSunC: FX.sunCol, fxFog: FX.fogCol, fxGlow: FX.glowCol, fxCool: FX.coolCol, fxMist: FX.mist, fxDay: FX.day, fxDepth: FX.depth, fxBio: FX.bio, fxShT: FX.landT, fxShM: FX.landM, fxNearT: FX.nearT, fxMir: FX.mir, fxCl: FX.cloud, fxNz: FX.noise, fxNet: FX.net });
/** Soft shadows with contact hardening: crisp where things touch, wider with distance to the caster.
 *  light.shadow.radius carries the number of filter taps (quality setting). The maps themselves come from shadows.js. */
export function softShadows() {
  const k = 'float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {';
  const s = THREE.ShaderChunk.shadowmap_pars_fragment; if (!s.includes(k)) return;
  THREE.ShaderChunk.shadowmap_pars_fragment = s.replace(k, `
  #ifndef LANDSHADE
  #define getSoftShadow getShadow
  #else
  float nearShade( sampler2D sm, vec2 size, float bias, float taps, vec4 sc ) {
    sc.xyz/=sc.w; float e=fxMir>.5?0.:smoothstep(.49,.44,max(abs(sc.x-.5),abs(sc.y-.5)))*step(sc.z,1.); if(e<=0.) return LANDSHADE; float away=e<1.?LANDSHADE:1.;
    float ph=6.2832*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); float z=sc.z+bias; vec2 tx=1./size;
    // who stands in the light? Eight looks around settle it for most places: nobody, or somebody close by on all sides
    float sum=0.,n=0.; for(int i=0;i<8;i++){ float r=sqrt((float(i)+.5)/8.)*.0038, a=ph+float(i)*2.39996; float d=unpackRGBAToDepth(texture2D(sm,sc.xy+vec2(cos(a),sin(a))*r)); if(d<z-.0003-r*.40){ sum+=d; n+=1.; } }
    vec2 k=vec2(cos(ph),sin(ph))*tx*1.3; float mid=.25*(texture(fxNearT,vec3(sc.xy+k,z-.0005))+texture(fxNearT,vec3(sc.xy-k,z-.0005))+texture(fxNearT,vec3(sc.xy+vec2(k.y,-k.x),z-.0005))+texture(fxNearT,vec3(sc.xy+vec2(-k.y,k.x),z-.0005))); if(n<.5) return mix(away,mid,e); /* thin things close by slip through the search */ float R=clamp((z-sum/n)*129.*.034/54.,1.1*tx.x,.0038); if(n>7.5&&R<.0013) return mix(away,0.,e);
    float lit=0.,N=R<.0011?max(4.,taps*.6):taps; for(int i=0;i<16;i++){ if(float(i)>=N) break; float r=sqrt((float(i)+.5)/N)*R, a=ph+float(i)*2.39996; lit+=texture(fxNearT,vec3(sc.xy+vec2(cos(a),sin(a))*r,z-r*.34-.00016)); }
    return mix(away,min(lit/N,mix(mid,1.,smoothstep(.0006,.0014,R))),e);
  }
  // each pixel looks in other places; every four neighbours share what they found, which makes the soft edges smooth
  float getSoftShadow( sampler2D sm, vec2 size, float intensity, float bias, float taps, vec4 sc ) {
    float s=nearShade(sm,size,bias,taps,sc); vec2 o=mod(floor(gl_FragCoord.xy),2.); s+=dFdx(s)*dFdx(o.x)*(.5-o.x); s+=dFdy(s)*dFdy(o.y)*(.5-o.y); return mix(1.,clamp(s,0.,1.)*CLOUDSHADE,intensity);
  }
  #endif
  ` + k);
  THREE.ShaderChunk.lights_fragment_begin = THREE.ShaderChunk.lights_fragment_begin.replace(/getShadow\( directionalShadowMap/g, 'getSoftShadow( directionalShadowMap');
}
