"""Builds public/assets/nature.glb: one object per thing in lib/nature.py, no pictures inside. The game paints them with the harbour's own textures
(material names say which) and draws all of them together. python art/build_nature.py"""
import sys, os, json, random, struct, zlib
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/art/lib')
from geo import *; import nature
reset(); T={}; mats={}
for i,k in enumerate(nature.ALL):
    m=Mesh(random.Random(100+zlib.crc32(k.encode())%997)); getattr(nature,k)(m); nature.twins(m); big=k in nature.TREES or k in ('millbody','searock','farmhouse','farmhouse_b','balloon'); floor=None if k in ('millsails','balloon','lantern','netfloats','kite','petal','butterfly','dolphin','duck','drake','duckling','sheephead') else 0
    a=ao(m,1.5 if big else .5,18,.62 if big else .5,floor=floor)
    for n in set(m.mat): mats.setdefault(n,bpy.data.materials.get(n) or bpy.data.materials.new(n))
    to_object(m,k,mats,a); T[k]=m.tris()
p=R+'/public/assets/nature.glb'; export(p,R+'/art/blend/nature.blend')
# normals and colours as bytes, texture places as 16 bit fractions: a third of the size
d=open(p,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+n]); b=d[28+n:]; out=bytearray(); views=[]; accs=[]
def rd(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; return np.frombuffer(b,{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
def put(A,comp,typ,target=34962,**k):
    while len(out)%4: out.append(0)
    raw=A.tobytes(); views.append(dict(buffer=0,byteOffset=len(out),byteLength=len(raw),target=target)); out.extend(raw); accs.append(dict(bufferView=len(views)-1,componentType=comp,count=len(A) if typ!='SCALAR' else A.size,type=typ,**k)); return len(accs)-1
pad=lambda A,t:np.concatenate([A,np.zeros((len(A),1),t)],1)
for me in j['meshes']:
    for pr in me['primitives']:
        t=pr['attributes']; P=rd(t['POSITION']).astype('<f4'); N=rd(t['NORMAL']); C=rd(t['COLOR_0']); C=C[:,:3]/(65535. if C.dtype==np.uint16 else 255. if C.dtype==np.uint8 else 1.); U=rd(t['TEXCOORD_0']); U=U-np.floor(U.min(0)); s=16.; assert U.max()<=s,(me["name"],U.max())
        N8=np.clip(np.round(N*127),-127,127).astype('i1'); C8=np.clip(np.round(C**(1/2.2)*255),0,255).astype('u1'); U16=np.round(U/s*65535).astype('<u2'); I=rd(pr['indices']).ravel()
        K=np.concatenate([P.view('u1').reshape(len(P),12),N8.view('u1'),C8,U16.view('u1').reshape(len(P),4)],1); _,first,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); I=inv.ravel()[I]; P,N8,C8,U16=P[first],N8[first],C8[first],U16[first]; assert len(P)<65536
        pr['attributes']=dict(POSITION=put(P,5126,'VEC3',min=P.min(0).tolist(),max=P.max(0).tolist()),NORMAL=put(pad(N8,'i1'),5120,'VEC3',normalized=True),COLOR_0=put(pad(C8,'u1'),5121,'VEC4',normalized=True),TEXCOORD_0=put(U16,5123,'VEC2',normalized=True)); pr['indices']=put(I.astype('<u2'),5123,'SCALAR',34963)
for v,a in ((views[x['bufferView']],x) for x in accs if x['componentType']==5120): v['byteStride']=4
j.update(bufferViews=views,accessors=accs,extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization']); j.pop('images',None); j.pop('textures',None); j['buffers']=[dict(byteLength=len(out))]
s=json.dumps(j,separators=(',',':')).encode(); s+=b' '*(-len(s)%4)
while len(out)%4: out.append(0)
j=None; open(p,'wb').write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(out),len(s),b'JSON')+s+struct.pack('<I4s',len(out),b'BIN\0')+bytes(out))
q=R+'/docs/triangle-counts.json'; o=json.load(open(q)); o['nature']=T; json.dump(o,open(q,'w'),indent=1); print('TRIS',sum(T.values()),{k:v for k,v in T.items()},os.path.getsize(p)//1024,'KB')
