import * as THREE from 'three'; import { FX, NOISE, FXU, HAZE, bindFX } from './fx.js';
const _q = new THREE.Vector4(), _d = new THREE.Vector4();
/** Simple stylised water: broad teal ripples, planar reflection broken into patches, a seabed seen through the shallows
 *  with moving caustics, foam that hugs the shore and posts, and glowing plankton at night. */
export class Water {
  constructor(renderer, depthTex, { size = 512 } = {}) {
    this.r = renderer; this.enabled = true;
    this.rt = new THREE.WebGLRenderTarget(size, size, { samples: 0 }); this.rt.texture.colorSpace = THREE.LinearSRGBColorSpace;
    this.cam = new THREE.PerspectiveCamera(); this.mat4 = new THREE.Matrix4(); this.plane = new THREE.Plane(); this.frame = 0;
    depthTex.colorSpace = THREE.NoColorSpace; depthTex.minFilter = depthTex.magFilter = THREE.LinearFilter;
    this.u = THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { t: { value: 0 }, sun: { value: new THREE.Color() }, sunDir: { value: new THREE.Vector3(0, 1, 0) }, deep: { value: new THREE.Color('#1f6f80') }, mid: { value: new THREE.Color('#349aa0') }, shal: { value: new THREE.Color('#7fd0bd') }, light: { value: 1 }, sky: { value: new THREE.Color('#a9cfe0') }, refl: { value: 1 }, rip: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, 0, -99, 0)) }, wake: { value: Array.from({ length: 4 }, () => new THREE.Vector4()) }, hullS: { value: Array.from({ length: 4 }, () => new THREE.Vector2(.55, 1.5)) } }]);
    this.u.depth = { value: depthTex }; this.u.mirror = { value: this.rt.texture }; this.u.pm = { value: this.mat4 }; bindFX(this.u); this.u.sandT = { value: null };
    const mat = new THREE.ShaderMaterial({ uniforms: this.u, fog: true, toneMapped: false,
      vertexShader: `varying vec3 w; varying vec4 m; uniform mat4 pm; uniform float t;
        #include <common>
        #include <fog_pars_vertex>
        void main(){ vec4 p=modelMatrix*vec4(position,1.); float d=1.-smoothstep(20.,90.,distance(p.xz,cameraPosition.xz)); p.y+=d*.055*(sin(p.x*.5+t*.9)+sin(p.z*.42-t*.7)); w=p.xyz; m=pm*vec4(p.x,0.,p.z,1.); vec4 mvPosition=viewMatrix*p; gl_Position=projectionMatrix*mvPosition;
        #include <fog_vertex>
        }`,
      fragmentShader: `varying vec3 w; varying vec4 m; uniform sampler2D mirror,depth; uniform float t,light,refl; uniform vec3 sun,sunDir,deep,mid,shal,sky; uniform vec4 rip[6]; uniform vec4 wake[4]; uniform vec2 hullS[4]; uniform sampler2D sandT;
        #include <common>
        ${FXU}${NOISE}${HAZE}
        #define n2 vn
        float bedAt(vec2 q){ vec2 u=vec2((q.x+62.)/124.,(q.y+16.)/62.); return mix(-6.,texture2D(depth,u).r*255./20.-8.,step(0.,u.x)*step(u.x,1.)*step(0.,1.-u.y)*step(0.,u.y)); }
        void main(){
          vec2 p=w.xz; float dist=distance(w,cameraPosition); vec3 V=normalize(cameraPosition-w);
          // broad brush-like ripples, stretched sideways
          vec2 q=p*vec2(.30,.62); vec2 wa=vec2(n2(q*.8+t*.12),n2(q*.8-t*.10+7.)); float a=n2(q+wa*1.5+vec2(t*.16,t*.05)), b=n2(q*2.1-wa*1.2-vec2(t*.10,-t*.13)+3.);
          float r=a*.65+b*.35; float ring=0.; for(int i=0;i<6;i++){ float age=t-rip[i].z; if(age>0.&&age<3.){ float d=distance(p,rip[i].xy); float R=age*1.15*rip[i].w; ring+=smoothstep(.13,.0,abs(d-R))*(1.-age/3.)+smoothstep(.10,.0,abs(d-R*.55))*(1.-age/3.)*.7; } }
          vec2 duv=vec2((w.x+62.)/124.,(w.z+16.)/62.); float dz=(1.-duv.y); vec2 uv=vec2(duv.x,dz); float inside=step(0.,uv.x)*step(uv.x,1.)*step(0.,uv.y)*step(uv.y,1.),rim=smoothstep(0.,.10,uv.x)*smoothstep(1.,.90,uv.x)*max(smoothstep(0.,.16,uv.y),step(uv.y,-1.));
          float bed=mix(-6.,texture2D(depth,vec2(duv.x,duv.y)).r*255./20.-8.,inside*mix(smoothstep(-3.6,-2.2,texture2D(depth,vec2(duv.x,duv.y)).r*255./20.-8.),1.,rim)); float dep=max(0.,-bed);
          vec3 col=mix(shal,mid,smoothstep(.05,1.7,dep)); col=mix(col,deep,smoothstep(1.6,6.5,dep));
          // look through the surface: refract the view ray to the seabed and paint sand, pebbles and seagrass there
          float clear=(1.-smoothstep(1.2,4.6,dep))*(1.-smoothstep(22.,55.,dist)); if(clear>.01){ vec2 bent=(vec2(a,b)-.5)*.35*min(dep,1.5); vec2 q=p-V.xz/(V.y+.55)*dep*.62+bent; float d2=max(.02,min(-bedAt(q),dep*1.6+.3)); q=p-V.xz/(V.y+.55)*d2*.62+bent;
            vec3 bc=texture2D(sandT,q*.2).rgb*vec3(.92,.90,.80); bc*=.86+.22*sin(q.y*7.+2.5*n2(q*1.3))*n2(q*.6+4.); vec2 pi=floor(q*2.6),pf=fract(q*2.6)-.5; float ph=h21(pi); vec2 pj=pf-(vec2(fract(ph*9.1),fract(ph*23.7))-.5)*.5; float peb=smoothstep(.24*ph+.05,.24*ph+.01,length(pj*vec2(1.,1.3)))*step(.74,ph)*step(.42,n2(q*.35)); bc=mix(bc,mix(vec3(.50,.40,.34),vec3(.70,.60,.46),fract(ph*51.)),peb);
            float gr=smoothstep(.56,.66,n2(q*.32+11.)*.75+n2(q*2.2+vec2(sin(t*.7+q.y)*.15,0.))*.25); bc=mix(bc,vec3(.10,.24,.15)*(.7+.8*n2(q*vec2(9.,3.)+vec2(sin(t+q.y*2.)*.4,0.))),gr*.85*smoothstep(.5,1.1,d2));
            float ca=caustic(q*.95,t*.95)*.75+caustic(q*.52+5.,t*.7)*.45; ca*=.35+.75*smoothstep(.30,.70,n2(q*.23+vec2(t*.05,3.))); bc*=.86+ca*(.18+.92*fxDay)*smoothstep(.10,.7,d2)*(1.-.12*d2); vec3 absb=exp(-d2*vec3(.95,.24,.20)); bc=bc*absb*1.12+mix(shal,mid,smoothstep(.2,2.6,d2))*(1.-absb)*.95; col=mix(col,bc,clear*.86); }
          float band=smoothstep(.50,.56,r)-smoothstep(.62,.72,r); float dark=smoothstep(.40,.33,r); float fade=1.-smoothstep(25.,120.,dist),calm=mix(1.,smoothstep(.30,.66,n2(p*vec2(.028,.055)+t*.012)),smoothstep(12.,60.,dist)); /* lanes of smooth water break the pattern up */
          col=mix(col,mix(col,shal,.42),band*(.30+.70*fade)*(.22+.78*calm)); col=mix(col,deep,dark*.38*(.3+.7*fade)*(.25+.75*calm));
          // broken reflection
          float fres=pow(1.-max(V.y,0.),2.6); vec2 muv=m.xy/m.w+vec2((a-.5)*.05,(b-.5)*.085)*(1.-.5*smoothstep(10.,60.,dist)); vec3 mir=mix(sky,texture2D(mirror,clamp(muv,.002,.998)).rgb,refl); float br=smoothstep(.36,.50,b*.55+a*.45); col=mix(col*light,mir*mix(vec3(1.),vec3(.80,.97,.98),.7),clamp((.16+.62*fres)*br+.10*fres,0.,.78));
          // sun flecks
          vec3 H=normalize(V+sunDir); float g=n2(p*vec2(1.3,3.2)+vec2(t*.5,-t*.35))*n2(p*vec2(2.1,1.7)-t*.4); float sp=pow(max(dot(normalize(vec3((a-.5)*.5,1.,(b-.5)*.5)),H),0.),70.); col+=sun*smoothstep(.34,.44,g)*sp*.75; { float az=max(dot(normalize(V.xz+1e-5),normalize(-sunDir.xz)),0.); col+=sun*smoothstep(.20,.30,g+(b-.5)*.10)*pow(az,mix(9.,60.,smoothstep(.1,.8,sunDir.y)))*smoothstep(.95,.10,sunDir.y)*(.10+.55*fres)*.62; } /* the lane of light under a low sun */ if(dist<45.) col+=sun*light*caustic(p*.42,t*.6)*.045*(1.-smoothstep(20.,45.,dist))*smoothstep(.8,2.4,dep);
          // foam
          float f=n2(p*1.6+vec2(t*.22,-t*.1)); float shore=smoothstep(.42,.0,dep-.10*sin(t*.8+p.x*.6)-.08)*step(.001,dep+.4)*inside; float lace=0.; if(shore>.01) lace=abs(n2(p*2.6+vec2(t*.10,-t*.07))-n2(p*2.6+vec2(9.-t*.08,t*.09))); float foam=smoothstep(.45,.60,shore*.8+f*.42*step(.02,shore)); foam*=mix(smoothstep(.02,.13,lace),1.,smoothstep(.62,.92,shore))*.92;
          float line2=smoothstep(.07,.0,abs(dep-.55-.16*sin(t*.55+p.x*.35+f*2.)))*smoothstep(.40,.65,f)*inside; foam=max(foam,line2*.65);
          float quay=smoothstep(.55,.0,abs(w.z-.05))*step(abs(w.x),15.6); foam=max(foam,smoothstep(.72,.86,quay*.55+f*.6));
          vec2 pr=vec2(abs(w.x)-1.47,mod(w.z-1.2+1.65,3.3)-1.65); float post=length(pr)-.22; if(w.z>-.5&&w.z<21.8) foam=max(foam,smoothstep(.16,.05,post+f*.10));
          for(int i=0;i<4;i++) if(wake[i].w>.01){ vec2 d=p-wake[i].xy; float c=cos(wake[i].z),s=sin(wake[i].z),hb=hullS[i].x,zl=8.+hb*9.; vec2 k=vec2(d.x*c-d.y*s,d.x*s+d.y*c); float z=-k.y-hullS[i].y; float v=abs(abs(k.x)-hb-z*.24); if(z>0.&&z<zl) foam=max(foam,smoothstep(.60,.72,(smoothstep(.40+z*.03,.0,v)+smoothstep(hb+.35,.0,abs(k.x))*.5*(1.-z/(zl*.54)))*wake[i].w*(1.-z/zl)*.8+f*.35)); }
          col=mix(col,vec3(.93,.98,.95)*light,clamp(foam+ring*.75,0.,1.)*.88);
          // bioluminescence: plankton lights up wherever the water is stirred
          if(fxBio>.01&&dist<70.){ vec2 bi=floor(p*5.),bf=fract(p*5.)-.5; float bh=h21(bi); float tw=pow(max(0.,sin(t*(.7+bh*1.6)+bh*40.)),6.); float dotg=smoothstep(.20,.02,length(bf-(vec2(fract(bh*13.),fract(bh*29.))-.5)*.6))*step(.80,bh)*tw*smoothstep(.42,.7,n2(p*.22+t*.02)); float crest=smoothstep(.55,.66,r)*smoothstep(.74,.66,r)*smoothstep(.45,.75,n2(p*.16-t*.015)); float stir=clamp(foam*.9+ring*1.1,0.,1.6); vec3 glow=vec3(.05,.62,.78)*(crest*.30+stir*.85)+vec3(.35,1.,.92)*dotg*1.1; col=mix(col,col*.72,min(stir,1.)*fxBio*.6)+glow*fxBio*(1.-smoothstep(35.,70.,dist)); }
          gl_FragColor=vec4(haze(col,w),1.);
          #include <colorspace_fragment>
        }` });
    const g = new THREE.PlaneGeometry(130, 90, 90, 62).rotateX(-Math.PI / 2); g.translate(0, 0, 25);
    this.mesh = new THREE.Mesh(g, mat);
    const far = new THREE.Shape([new THREE.Vector2(-900, -900), new THREE.Vector2(900, -900), new THREE.Vector2(900, 900), new THREE.Vector2(-900, 900)]); far.holes.push(new THREE.Path([new THREE.Vector2(-65, -70), new THREE.Vector2(65, -70), new THREE.Vector2(65, 20), new THREE.Vector2(-65, 20)]));
    const fg = new THREE.ShapeGeometry(far).rotateX(-Math.PI / 2); this.far = new THREE.Mesh(fg, mat); this.group = new THREE.Group(); this.group.add(this.mesh, this.far); this.mesh.renderOrder = this.far.renderOrder = 2; // after the lids of open boats
    this.ri = 0; this.at = new THREE.Vector4(0, 0, 0, 9); this.looks = [this.mesh, this.far].map((m) => { const g = renderer.getContext(), L = { q: g.createQuery(), on: false, out: false, seen: true, drawn: false }; // asks the graphics card whether any water can be seen
      m.onBeforeRender = () => { L.drawn = true; if (!L.out) { g.beginQuery(g.ANY_SAMPLES_PASSED_CONSERVATIVE, L.q); L.on = true; } }; m.onAfterRender = () => { if (L.on) { g.endQuery(g.ANY_SAMPLES_PASSED_CONSERVATIVE); L.on = false; L.out = true; } }; L.ask = () => { if (L.out && g.getQueryParameter(L.q, g.QUERY_RESULT_AVAILABLE)) { L.seen = !!g.getQueryParameter(L.q, g.QUERY_RESULT); L.out = false; } const y = L.drawn && L.seen; L.drawn = false; return y; }; return L; });
  }
  ripple(x, z, s = 1) { this.u.rip.value[this.ri++ % 6].set(x, z, this.u.t.value, s); }
  height(x, z) { const t = this.u.t.value; return .055 * (Math.sin(x * .5 + t * .9) + Math.sin(z * .42 - t * .7)); }
  render(scene, camera) {
    this.before?.();
    if (!this.enabled) { this.u.refl.value = 0; return; } this.u.refl.value = 1;
    // the mirror is drawn anew every other frame, at once when the view jumps, and not at all while no water is in sight
    const p = camera.getWorldPosition(new THREE.Vector3()), at = _q.set(p.x, p.y, p.z, camera.rotation.y + camera.rotation.x + camera.fov), cut = _d.subVectors(at, this.at).lengthSq() > .3, seen = this.looks.map((l) => l.ask()).includes(true); if (!cut && (!seen || ++this.frame & 1)) return; this.at.copy(at);
    const c = this.cam, f = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.getWorldQuaternion(new THREE.Quaternion())).add(p), up = new THREE.Vector3(0, 1, 0).applyQuaternion(camera.quaternion);
    c.position.set(p.x, -p.y, p.z); c.up.set(up.x, -up.y, up.z); c.lookAt(f.x, -f.y, f.z); c.projectionMatrix.copy(camera.projectionMatrix); c.updateMatrixWorld();
    // oblique near plane at the surface
    this.plane.setFromNormalAndCoplanarPoint(new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, .02, 0)).applyMatrix4(c.matrixWorldInverse); const v = new THREE.Vector4(this.plane.normal.x, this.plane.normal.y, this.plane.normal.z, this.plane.constant), P = c.projectionMatrix.elements;
    const q = new THREE.Vector4((Math.sign(v.x) + P[8]) / P[0], (Math.sign(v.y) + P[9]) / P[5], -1, (1 + P[10]) / P[14]); v.multiplyScalar(2 / v.dot(q)); P[2] = v.x; P[6] = v.y; P[10] = v.z + 1; P[14] = v.w; c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
    this.mat4.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    const md = (this.hideInMirror || []).filter((o) => o?.visible); md.forEach((o) => (o.visible = false)); this.group.visible = false; const sh = this.r.shadowMap.autoUpdate, rt = this.r.getRenderTarget(); this.r.shadowMap.autoUpdate = false; this.r.setRenderTarget(this.rt); this.r.clear(); FX.mir.value = 1; this.r.render(scene, c); FX.mir.value = 0; this.r.setRenderTarget(rt); this.r.shadowMap.autoUpdate = sh; this.group.visible = true; md.forEach((o) => (o.visible = true));
  }
}
