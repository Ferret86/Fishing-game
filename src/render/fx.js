import * as THREE from 'three';
/** Uniforms shared by everything that is drawn, updated once per frame by World. */
export const FX = { time: { value: 0 }, night: { value: 0 }, sunDir: { value: new THREE.Vector3(0, 1, 0) }, sunCol: { value: new THREE.Color() }, fogCol: { value: new THREE.Color() }, glowCol: { value: new THREE.Color() }, coolCol: { value: new THREE.Color() }, mist: { value: 0 }, day: { value: 1 }, depth: { value: null }, bio: { value: 0 } };
export const NOISE = `
  float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
  float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
  // moving light net, as sunlight focused by small waves
  float caustic(vec2 p,float t){ mat2 r=mat2(.8,.6,-.6,.8); p+=.35*vec2(sin(p.y*1.3+t*.7),cos(p.x*1.1-t*.6)); float m=1.; for(int k=0;k<2;k++){ vec2 i=floor(p),f=fract(p); float a=9.,b=9.; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 g=vec2(x,y); float h=h21(i+g); vec2 o=.5+.42*sin(t*(.6+h*.5)+6.283*vec2(h,fract(h*17.3))); float d=length(g+o-f); if(d<a){ b=a; a=d; } else b=min(b,d); } m=min(m,smoothstep(.0,.20,b-a)); p=r*p*1.37+3.7; } return 1.-m; }`;
export const FXU = `uniform float fxTime,fxNight,fxMist,fxDay,fxBio; uniform vec3 fxSun,fxSunC,fxFog,fxGlow,fxCool; uniform sampler2D fxDepth;`;
/** aerial perspective: distance haze that warms towards the sun and settles over the water at dawn */
export const HAZE = `
  vec3 haze(vec3 c,vec3 wp){ vec3 d=wp-cameraPosition; float l=length(d); d/=l; float mr=dot(d,fxSun),mu=max(mr,0.); float f=smoothstep(70.,420.,l); f=max(f,.20*(1.-exp(-l*.007)));
    float low=exp(-max(wp.y,0.)*.35)*fxMist*(1.-exp(-l*.022)); f=1.-(1.-f)*(1.-low); vec3 a=mix(mix(fxFog,fxCool,smoothstep(.3,-.8,mr)),fxGlow,min(1.,(.10+.90*pow(mu,5.))*pow(mu,1.5))*.75); return mix(c,a,f); }`;
export const bindFX = (u) => Object.assign(u, { fxTime: FX.time, fxNight: FX.night, fxSun: FX.sunDir, fxSunC: FX.sunCol, fxFog: FX.fogCol, fxGlow: FX.glowCol, fxCool: FX.coolCol, fxMist: FX.mist, fxDay: FX.day, fxDepth: FX.depth, fxBio: FX.bio });
/** Soft shadows with contact hardening: crisp where things touch, wider with distance to the caster.
 *  light.shadow.radius carries the number of filter taps (quality setting). */
export function softShadows() {
  const k = 'float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {';
  const s = THREE.ShaderChunk.shadowmap_pars_fragment; if (!s.includes(k)) return;
  THREE.ShaderChunk.shadowmap_pars_fragment = s.replace(k, `
  float getSoftShadow( sampler2D sm, vec2 size, float intensity, float bias, float taps, vec4 sc ) {
    sc.xyz/=sc.w; if(sc.x<0.||sc.x>1.||sc.y<0.||sc.y>1.||sc.z>1.) return 1.;
    float ph=6.2832*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); float z=sc.z+bias; vec2 tx=1./size;
    float sum=0.,n=0.; for(int i=0;i<12;i++){ float r=sqrt((float(i)+.5)/12.)*.0038, a=ph+float(i)*2.39996; float d=unpackRGBAToDepth(texture2D(sm,sc.xy+vec2(cos(a),sin(a))*r)); if(d<z-.0003-r*.40){ sum+=d; n+=1.; } }
    if(n<.5) return 1.; float R=clamp((z-sum/n)*129.*.034/54.,1.1*tx.x,.0038); float lit=0.; float N=max(taps,4.);
    for(int i=0;i<20;i++){ if(float(i)>=N) break; float r=sqrt((float(i)+.5)/N)*R, a=ph+float(i)*2.39996; vec2 uv=sc.xy+vec2(cos(a),sin(a))*r; lit+=clamp(1.+(unpackRGBAToDepth(texture2D(sm,uv))-z+r*.34)/.00035,0.,1.); }
    float e=smoothstep(.5,.46,max(abs(sc.x-.5),abs(sc.y-.5))); return mix(1.,lit/N,intensity*e*min(1.,n/3.5));
  }
  ` + k);
  THREE.ShaderChunk.lights_fragment_begin = THREE.ShaderChunk.lights_fragment_begin.replace(/getShadow\( directionalShadowMap/g, 'getSoftShadow( directionalShadowMap');
}
