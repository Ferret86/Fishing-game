import * as THREE from 'three'; import { FX, NOISE, FXU, HAZE, bindFX, softShadows } from './fx.js';
softShadows();
/**
 * PaintedMaterial - the one opaque material used by everything in the harbour.
 *   base colour = hand-painted map * tint * (optional) vertex colour
 *   normals     = whatever the mesh was imported with (faceted or smooth is a modelling decision)
 *   light       = continuous soft diffuse, slightly wrapped so the terminator rolls off; no toon bands
 *   specular    = 0 by default (matte). Raise `sheen` a little for metal / wet things.
 *   kind        = world surfaces add procedural paint on top: ground splatting, tile/plank variation, stains,
 *                 algae and wetness at the waterline, light reflected by the water, rooms behind the windows.
 * Never adds outlines or bloom, and output is not tone-mapped, so painted colours survive.
 */
const SURF = { // base colour work that runs after map * vertex colour
  roof: `{ float r=floor(vMapUv.y*8.); vec2 c=vec2(floor(vMapUv.x*8.+.5*mod(r,2.)),r); float h=h21(c+.5); diffuseColor.rgb*=mix(vec3(.80,.78,.86),vec3(1.14,1.08,1.0),h); diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.72,.62,.62),step(.93,fract(h*7.13)));
    float m=smoothstep(.60,.78,vn(vW.xz*.9+vW.y*.7)*.65+vn(vW.xz*4.+vW.y*3.)*.35); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.16,.22,.07)*(.7+.6*h),m*.62); }`,
  cobble: `{ float a=vn(vW.xz*.33),b=vn(vW.xz*2.3); diffuseColor.rgb*=mix(vec3(.86,.86,.93),vec3(1.12,1.07,.98),a*.6+b*.4); float g=smoothstep(.62,.80,vn(vW.xz*.55+20.)*.7+b*.3)*smoothstep(.42,.20,dot(texture2D(map,vMapUv).rgb,vec3(.333))); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.13,.20,.055),g*.85); }`,
  stone: `{ vec2 q=vec2(vW.x+vW.z,vW.y); float b=vn(floor(vMapUv*vec2(4.,7.))+.37); diffuseColor.rgb*=mix(vec3(.88,.88,.95),vec3(1.10,1.06,1.0),b); float m=smoothstep(.58,.74,vn(q*vec2(.8,1.6))*.6+vn(q*5.)*.4)*(.35+.65*smoothstep(.1,.7,N0.y)); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.15,.22,.08),m*.55); }`,
  wood: `{ vec2 c=vec2(floor(vMapUv.y*8.),floor(vMapUv.x*.7+h21(vec2(floor(vMapUv.y*8.),3.))*5.)); float h=h21(c+.7); diffuseColor.rgb*=mix(vec3(.88,.86,.88),vec3(1.10,1.06,1.0),h); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(dot(diffuseColor.rgb,vec3(.4,.45,.15)))*vec3(1.02,1.,.96),.24*smoothstep(.45,.8,vn(vW.xz*.7+vW.y))); }`,
  plaster: `{ vec2 q=vec2(vW.x+vW.z*.83,vW.y); float s=vn(vec2(q.x*3.2,q.y*.35))*vn(vec2(q.x*9.,q.y*.8+4.)); diffuseColor.rgb*=1.-.34*smoothstep(.30,.62,s)*step(abs(N0.y),.5); float b=vn(q*.45); diffuseColor.rgb*=mix(vec3(.93,.93,.98),vec3(1.06,1.04,.99),b); float w=smoothstep(.55,.62,vn(q*1.4+7.)*.7+vn(q*6.)*.3)*smoothstep(.62,.655,vn(q*.7+31.)); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.36,.22,.16)*(.8+.4*vn(q*vec2(5.,14.))),w*.55); }`,
  leaf: `{ float a=vn(vW.xz*.16+3.),b=vn(vW.xz*1.7+vW.y*1.9); diffuseColor.rgb*=mix(vec3(.80,.90,.92),vec3(1.20,1.08,.82),a*.6+b*.4); }`,
};
/** kind 'fish': every single one has its own tone and markings. Young ones are pale, old ones dark-backed, freckled and scarred */
const FISHY = `{ vec3 o=vO; float ag=uInd.y,sd=uInd.x,sid=o.x>0.?1.:2.; vec2 q=vec2(o.z,o.y); float back=smoothstep(-.03,.09,o.y); diffuseColor.rgb*=uTone;
  float n=vn(q*vec2(13.,17.)+sd+o.x*6.)*.62+vn(q*vec2(34.,41.)+sd*3.+o.x*11.)*.38; diffuseColor.rgb*=1.+(n-.5)*(.14+.26*ag)*uInd.w; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(dot(diffuseColor.rgb,vec3(.3,.55,.15)))*vec3(1.04,1.05,1.02)+.02,.42*(1.-smoothstep(.0,.36,ag))*uInd.w); diffuseColor.rgb*=1.-.40*back*smoothstep(.35,1.,ag)*uInd.w;
  vec2 g=q*vec2(46.,52.)+sd,c=floor(g),f=fract(g)-.5; float h=h21(c+sid*31.),k=uInd.z*(.25+.75*ag)*uInd.w; f-=(vec2(fract(h*17.3),fract(h*41.7))-.5)*.5; diffuseColor.rgb*=1.-.42*smoothstep(.30,.16,length(f)*(1.+fract(h*7.7)))*step(1.-.42*k,h)*smoothstep(-.06,.02,o.y)*smoothstep(-.10,-.16,o.z);
  for(int i=0;i<3;i++){ float r=h21(vec2(sd+float(i)*3.7,sid)),r2=fract(r*31.7),r3=fract(r*77.1); if(r3>ag*1.15-.55) continue; vec2 a=vec2(-.30-.45*r,-.04+.08*r2),d=vec2(cos(r2*2.2-1.1),sin(r2*2.2-1.1))*(.035+.055*r3),pa=q-a; float t=clamp(dot(pa,d)/dot(d,d),0.,1.),w=length(pa-d*t); diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*.45+vec3(.50,.36,.32),(1.-smoothstep(.5,1.,w/(.0016+.0046*(1.-abs(t-.5)*2.))))*uInd.w*.9); }
  if(uMorph.w>0.){ float l=dot(diffuseColor.rgb,vec3(.33,.5,.17)); diffuseColor.rgb=mix(diffuseColor.rgb,uMorph.rgb*(.30+1.5*pow(l,.8)),uMorph.w); } }`;
/** the brightest tones ease into white instead of stopping dead; and against the sun, leaves and grass light up from within, most of all along their thin edges */
export const SOFT = `
  vec3 soft(vec3 c){ return mix(c,1.-.22*exp((.78-c)/.22),step(.78,c)); }
  vec3 glowLeaf(vec3 w,vec3 n){ vec3 v=normalize(w-cameraPosition); float b=max(dot(v,fxSun),0.); return fxSunC*vec3(1.15,1.05,.42)*(b*b*(.18+.82*b*b))*(.26+.74*pow(1.-abs(dot(n,v)),1.5))*cloudSh(w)*.95; }`;
const BUMP = { roof: .9, cobble: 1.3, stone: .9, wood: .45, rock: .8, plaster: .25 };
export class PaintedMaterial extends THREE.MeshPhongMaterial {
  constructor({ map = null, tint = 0xffffff, sheen = 0, gloss = 24, vertexColors = false, wind = 0, wrap = 0.22, glow = 0, kind = '', side = THREE.FrontSide, defines = {}, ...rest } = {}) {
    super({ map, color: tint, vertexColors, side, shininess: gloss, specular: new THREE.Color().setScalar(sheen), toneMapped: false, ...rest });
    if (map) { map.anisotropy = 8; map.colorSpace = THREE.SRGBColorSpace; }
    this.u = { wrap: { value: wrap }, wind: { value: wind }, glow: { value: glow } }; this.kind = kind; this.extra = {};
    this.defines = { ...(this.defines || {}), ...(wind ? { WIND: 1 } : {}), ...(kind === 'leaf' ? { LEAFY: '.6' } : {}), ...defines };
  }
  /** a copy with its own uniforms */
  fork() { const m = this.clone(); m.name = this.name; m.kind = this.kind; m.defines = { ...this.defines }; for (const k in this.u) m.u[k].value = this.u[k].value; return m; }
  get tint() { return this.color; }
  set glow(v) { this.u.glow.value = v; }
  set sheen(v) { this.specular.setScalar(v); }
  onBeforeCompile(s) {
    const k = this.kind, G = k === 'ground', fishy = k === 'fish', world = !!k && !fishy; bindFX(s.uniforms); Object.assign(s.uniforms, { uWrap: this.u.wrap, uWind: this.u.wind, uGlow: this.u.glow }, this.extra);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float fxTime,uWind; varying vec3 vW;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
      #ifdef WIND
        vec3 wp=(modelMatrix*vec4(position,1.)).xyz; float k=uWind*(.4+.6*sin(wp.x*.35+wp.z*.27+fxTime*.7));
        transformed.x+=k*sin(fxTime*1.7+wp.x*1.9+wp.y*1.3); transformed.z+=k*.7*cos(fxTime*1.3+wp.z*2.1+wp.y);
      #endif`)
      .replace('#include <fog_vertex>', `#include <fog_vertex>
      { vec4 q=vec4(transformed,1.);
      #ifdef USE_INSTANCING
        q=instanceMatrix*q;
      #endif
      vW=(modelMatrix*q).xyz; }`);
    let f = s.fragmentShader.replace('#include <common>', `#include <common>\nuniform float uWrap,uGlow; varying vec3 vW; ${FXU}${NOISE}${HAZE}${SOFT}
      ${G ? 'uniform sampler2D gGrass,gSand,gRock,gSplat,gTint; uniform vec4 gR; uniform vec3 gSelf; vec2 gUv(vec3 a){ return a.y>.55?vec2(vW.x,-vW.z):a.x>a.z?vec2(vW.z,vW.y):vec2(vW.x,vW.y); } vec3 gT(sampler2D m,vec2 u){ vec3 a=texture2D(m,u).rgb; if(fxMir>.5) return a; vec3 b=texture2D(m,mat2(.6,.8,-.8,.6)*u*.61+.37).rgb; return mix(a,b,smoothstep(.40,.62,vn(vW.xz*.42+vW.y*.3))); }' : ''}`)
      .replace('#include <lights_phong_pars_fragment>', THREE.ShaderChunk.lights_phong_pars_fragment
        .replace('float dotNL = saturate( dot( geometryNormal, directLight.direction ) );',
          `float nl = dot( geometryNormal, directLight.direction );
           float dotNL = saturate( ( nl + uWrap ) / ( 1. + uWrap ) ); dotNL *= mix( dotNL, 1., .55 );`))
      .replace('#include <lights_fragment_end>', world ? '#include <lights_fragment_end>' : '#include <lights_fragment_end>\nreflectedLight.indirectDiffuse*=1.26;') // people stay readable in the shade
      .replace('#include <opaque_fragment>', `${k === 'window' ? 'outgoingLight=mix(outgoingLight,room,roomK); outgoingLight+=diffuseColor.rgb*curK*.55;' : ''} outgoingLight += diffuseColor.rgb * uGlow;\n#ifdef LEAFY\n outgoingLight+=diffuseColor.rgb*glowLeaf(vW,inverseTransformDirection(normal,viewMatrix))*(LEAFY);\n#endif\n outgoingLight=soft(outgoingLight);\n#include <opaque_fragment>
      #ifdef USE_FOG
        gl_FragColor.rgb=haze(gl_FragColor.rgb,vW);
      #endif`).replace('#include <fog_fragment>', '');
    if (fishy) { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aO; varying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=aO;'); f = f.replace('#include <common>', '#include <common>\nvarying vec3 vO; uniform vec3 uTone; uniform vec4 uInd,uMorph;').replace('#include <color_fragment>', `#include <color_fragment>\n${FISHY}`); }
    if (world) {
      const N = '\nvec3 N0=normalize(cross(dFdx(vW),dFdy(vW)));\n';
      if (G) f = f.replace('#include <map_fragment>', `${N}
        // texture splatting: grass, sand and rock run into each other along a noisy, height-aware border
        vec3 gw=gSelf; vec2 su=(vW.xz-gR.xy)*gR.zw; if(fxMir<.5&&all(greaterThan(su,vec2(.004)))&&all(lessThan(su,vec2(.996)))){ vec2 o=(vec2(vn(vW.xz*1.5),vn(vW.xz*1.5+9.))-.5)*1.0+(vec2(vn(vW.xz*6.),vn(vW.xz*6.+5.))-.5)*.35; vec3 a=vec3(0.); a+=texture2D(gSplat,su+(o+vec2(.26,.08))*gR.zw).rgb; a+=texture2D(gSplat,su+(o+vec2(-.08,.26))*gR.zw).rgb; a+=texture2D(gSplat,su+(o+vec2(-.26,-.08))*gR.zw).rgb; a+=texture2D(gSplat,su+(o+vec2(.08,-.26))*gR.zw).rgb; float t=a.x+a.y+a.z; if(t>.3) gw=mix(gSelf,a/t,smoothstep(.25,.6,abs(N0.y))); }
        float isle=step(.5,gSelf.x)*step(88.,max(vW.z,abs(vW.x))),im=0.; if(isle>.5){ im=vn(vW.xz*.075); float i2=vn(vW.xz*.31+vW.y*.2),st=1.-N0.y; gw=mix(gw,vec3(0.,0.,1.),smoothstep(.30,.46,st+(i2-.5)*.38)); gw=mix(gw,vec3(0.,1.,0.),smoothstep(3.1,1.7,vW.y+(i2-.5)*1.6)*.9); }
        vec2 gu=gUv(abs(N0)); vec3 c1=gT(gGrass,gu*.2),c2=gT(gSand,gu*.2),c3=gT(gRock,gu*.25); vec3 hh=vec3(.45+dot(c1,vec3(.5)),.42+dot(c2,vec3(.42)),.62+dot(c3,vec3(.36))); gw=pow(gw*hh,vec3(2.6)); gw/=gw.x+gw.y+gw.z;
        float mac=vn(vW.xz*.11)*.6+vn(vW.xz*.47+3.)*.4; c1*=mix(vec3(.80,.93,.86),vec3(1.20,1.07,.80),mac); c2*=mix(vec3(.92,.91,.94),vec3(1.07,1.04,1.),mac); diffuseColor.rgb*=c1*gw.x+c2*gw.y+c3*gw.z; if(isle>.5) diffuseColor.rgb*=mix(vec3(1.10,1.05,.88),vec3(.66,.84,.72),smoothstep(.42,.66,im)*gw.x);`)
        .replace('#include <color_fragment>', `{ float own=dot(gw,gSelf); vec3 tc=vColor.rgb; if(all(greaterThan(su,vec2(.004)))&&all(lessThan(su,vec2(.996)))){ vec4 tt=texture2D(gTint,su); if(tt.a>.5) tc=mix(tt.rgb/tt.a,vColor.rgb,smoothstep(.55,.95,own)); } diffuseColor.rgb*=tc; }`);
      else f = f.replace('#include <color_fragment>', `#include <color_fragment>${N}${SURF[k] || ''}`);
      // the waterline: algae, wet darkening, and rippling light thrown up from the sea
      f = f.replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        ${BUMP[k] ? `if(fxMir<.5){ float bs=${(BUMP[k] * .03).toFixed(4)}*smoothstep(26.,7.,distance(vW,cameraPosition)); vec2 bx=dFdx(vMapUv),by=dFdy(vMapUv); vec3 l3=vec3(.333); float b0=dot(texture2D(map,vMapUv).rgb,l3),bdx=(dot(texture2D(map,vMapUv+bx).rgb,l3)-b0)*bs,bdy=(dot(texture2D(map,vMapUv+by).rgb,l3)-b0)*bs; vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition),r1=cross(sy,normal),r2=cross(normal,sx); float dt=dot(sx,r1); vec3 gr=sign(dt)*(bdx*r1+bdy*r2); vec3 nb=normalize(abs(dt)*normal-gr); normal=normalize(mix(normal,nb,step(1e-9,abs(dt)))); }` : ''}
        float wet=0.; if(vW.y<2.8&&vW.z>-1.6){ vec2 dv=vec2((vW.x+62.)/124.,(vW.z+16.)/62.); float edge=vn(vec2((vW.x+vW.z)*1.3,vW.y*2.))*.22; wet=smoothstep(.46,.16,vW.y+edge-.10);
          ${k === 'leaf' || k === 'window' ? '' : `diffuseColor.rgb*=1.-.42*wet; ${G ? 'diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.62,.72,.42),smoothstep(.20,.02,vW.y)*gw.z);' : 'diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.075,.13,.045)*(.6+.8*vn(vW.xz*7.+vW.y*9.)),smoothstep(.26,.08,vW.y+edge*.8)*.85);'}`} }`)
        .replace('#include <opaque_fragment>', `if(fxMir<.5&&vW.y<2.8&&vW.z>-1.2){ vec3 nn=inverseTransformDirection(normal,viewMatrix); vec2 at=vW.xz+nn.xz*.9; vec2 dv=vec2((at.x+62.)/124.,(at.y+16.)/62.); float sea=step(texture2D(fxDepth,dv).r*255./20.-8.,-.35); float k=sea*smoothstep(2.6,.1,vW.y)*(1.-smoothstep(-.1,.75,nn.y))*step(-.1,vW.y); if(k>.01){ float c=caustic(vec2(vW.x+vW.z*.6,vW.y*1.5+vW.z*.4)*1.15,fxTime*1.1); outgoingLight+=diffuseColor.rgb*fxSunC*c*k*.24; } }
        #include <opaque_fragment>`);
      if (k === 'window') f = f.replace('#include <color_fragment>', `#include <color_fragment>
        // interior mapping: a small furnished room behind every pane, traced per pixel
        vec3 room=vec3(0.); float roomK=0.,curK=0.; if(fxMir<.5){ vec3 tx=texture2D(map,vMapUv).rgb; roomK=smoothstep(.02,.10,tx.b-tx.r);
          vec3 p1=dFdx(vW),p2=dFdy(vW); vec2 a=dFdx(vMapUv),b=dFdy(vMapUv); float det=a.x*b.y-a.y*b.x; det=abs(det)<1e-12?1e-12:det; vec3 T=(p1*b.y-p2*a.y)/det,B=(p2*a.x-p1*b.x)/det; float sw=length(T)*.25,sh=length(B)*.25; T=normalize(T); B=-normalize(B); if(B.y<0.) B=-B;
          vec2 l=fract(vMapUv*4.)-.5; vec3 wc=vW-T*l.x*sw+B*l.y*sh; float id=h21(floor(wc.xz*1.7+.5)+floor(wc.y*1.3+.5)*7.1),id2=fract(id*37.7); vec3 vd=normalize(vW-cameraPosition),Nn=normalize(cross(T,B)); if(dot(Nn,vd)<0.) Nn=-Nn;
          vec3 hs=vec3(max(sw*.95,.85),max(sh*.85,.80),1.7), o=vec3(l.x*sw,-l.y*sh,0.), r=vec3(dot(vd,T),dot(vd,B),max(dot(vd,Nn),.05)); vec3 far=vec3((r.x>0.?hs.x:-hs.x),(r.y>0.?hs.y:-hs.y),hs.z); vec3 tt=(far-o)/(abs(r)+1e-4)*sign(r); tt=abs(tt); float t=min(tt.x,min(tt.y,tt.z)); vec3 h=o+r*t;
          vec3 wall=mix(vec3(.62,.40,.24),mix(vec3(.30,.42,.40),vec3(.66,.50,.34),step(.5,id2)),step(.4,id)); vec3 c; if(t==tt.z){ c=wall*(.92+.08*step(.5,fract(h.x*5.))); vec2 q=h.xy-vec2((id2-.5)*hs.x*.7,.12); float fr=step(abs(q.x),.26)*step(abs(q.y),.20),pi=step(abs(q.x),.21)*step(abs(q.y),.15); c=mix(c,vec3(.20,.12,.07),fr); c=mix(c,mix(vec3(.28,.50,.55),vec3(.80,.52,.22),smoothstep(-.05,.05,q.y+.05*sin(q.x*14.))),pi); float s=h.y+hs.y*.45; float bk=step(0.,s)*step(s,.12+.16*h21(vec2(floor(h.x*11.),id)))*step(.22,h21(vec2(floor(h.x*11.),id+3.)))*step(.15,(h.x)*(id>.5?1.:-1.)); c=mix(c,.25+.5*vec3(h21(vec2(floor(h.x*11.),1.)),h21(vec2(floor(h.x*11.),2.)),h21(vec2(floor(h.x*11.),4.))),bk); c=mix(c,vec3(.24,.14,.08),step(abs(s+.02),.025)); }
          else if(t==tt.y) c=r.y>0.?vec3(.70,.62,.50):vec3(.36,.21,.12)*(.85+.3*step(.5,fract(h.x*3.)));
          else c=wall*.80;
          vec3 lp=vec3(0.,hs.y*.55,hs.z*.55); float lit=max(step(.25,h21(vec2(id*61.,id2*17.))),step(.95,sw)); float at=1./(1.+2.2*dot(h-lp,h-lp)); vec3 night=c*(vec3(1.9,1.25,.62)*at*1.5+vec3(.32,.17,.09))*lit+c*.05*(1.-lit); vec3 day=c*(.20+.30*exp(-h.z*1.1)); room=mix(day,night,fxNight);
          vec3 q=lp-o; float al=dot(q,r); float ds=length(q-r*al); room+=lit*fxNight*vec3(1.2,.85,.45)*smoothstep(.17,.13,ds)*step(al,t);
          float fre=pow(1.-abs(dot(vd,Nn)),3.); vec3 sky=mix(fxFog,fxGlow,.2); float streak=smoothstep(.45,.75,tx.b)*.35; room=mix(room,sky*(.55+.45*tx.b),clamp(.12+streak*(1.-fxNight)+fre*.7,0.,.85)*(1.-.75*fxNight*lit)); float cur=step(max(abs(l.x),abs(l.y)),.385)*(1.-roomK)*smoothstep(.35,.6,tx.g); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(1.,.62,.27)*(tx.g*1.15),cur*lit*fxNight); room+=0.; curK=cur*lit*fxNight; }`);
    }
    s.fragmentShader = f;
  }
  customProgramCacheKey() { return 'painted' + (this.defines.WIND || 0) + this.kind; }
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
PaintedMaterial.time = FX.time;
