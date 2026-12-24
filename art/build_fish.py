"""The fifty catches. Shapes and colours of every species are written out by hand below; art/lib/fish.py holds the tools."""
import sys, os, math, json, random
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/art/lib')
from fish import *
ENV=os.environ.get('ART_TMP','/tmp/art_tex')+'/env'
# every catch and how long its record specimen is (cm, as in src/game/data.js): big ones fill more of the screen and get more texels
CM=dict(sardine=27,mackerel=60,bream=65,bass=100,garfish=95,gurnard=65,flounder=60,lumpfish=58,crab=28,salmon=135,snapper=95,wrasse=45,parrotfish=85,boxfish=42,puffer=48,johndory=70,
    eel=260,octopus=140,squid=90,moonfish=180,cod=150,sturgeon=320,mahi=200,tuna=260,swordfish=380,lantern=60,sailfish=340,sunfish=320,hammerhead=420,marmalade=132,coelacanth=200,boot=30,
    goby=18,mullet=90,barracuda=165,redfish=80,grouper=150,triggerfish=60,flyingfish=45,halibut=280,moray=150,monkfish=140,lionfish=40,
    viperfish=35,blueshark=340,oarfish=800,ray=110,lobster=60,cuttlefish=45,nautilus=24)
ORDER=list(CM)
def coat(s,bands,pat=None,scale=None,mask=None,wob=.05,cheek=None,brow=None,lat=None,edge=.30,rim=.30,var=.10,light=.16,k=2):
    """the skin of a finned fish: colour layers, scales, pattern, gill cover, cheeks"""
    def f(D):
        c=layers(D,bands,wob,k); body=ss(s.yg+.01,s.yg+.07,D.c)*ss(s.yend+.01,s.yend-.08,D.c)
        if scale: c=scales(c,D,scale,(mask(D) if mask else 1)*body*ss(-1.,-.55,D.a),rim,var,light)
        if pat: c=pat(c,D)
        if lat: z=lat[0](D.y); c=mix(c,lat[1],lat[2]*body*line(D.b-z+.004*(vn(D.y*30,1.)-.5),lat[3]))
        if brow: c=mix(c,brow,.75*ss(s.yg*.75,s.yg*.1,D.c)*ss(.1,.7,D.a))
        if cheek: yy,zz,r,col,a=cheek; c=mix(c,col,a*ss(r,r*.25,np.hypot(D.y-yy,D.z-zz)))
        side=ss(.86,.45,D.a)*ss(-.99,-.80,D.a); c=c*(1-edge*1.05*side*np.where(D.c>s.yg+1e-5,ss(.030,.002,D.c-s.yg),0))[:,None]; c=mix(c,shade(np.array(rgb(bands[-1][-1] if len(bands)>1 else bands[0])),.55),.45*bool(edge)*side*ss(s.yg-.016,s.yg-.006,D.c)*(D.c<=s.yg+1e-5))
        return planes(strokes(c,D),D)
    s.paint.update(body=f,lid=lambda D:f(D)*1.07,gums=flat('#5a2a36',.6)); return f
def fins(s,**k):
    for n,v in k.items(): s.paint[n]=v
def finlets(s,ys,h,part='let',low=False,w=.022,back=.012):
    for y in ys: s.crest(y,y+w,[(0,h*.55,back*.6),(.35,h,back),(1,h*.15,back*.9)],3,part,'let'+str(low)+'%.3f'%y,low=low,sink=.004,thick=.004,seg=1,dip=0)
# ================================================================ the harbour's everyday fish
def sardine():
    """wide-eyed gossip: big eye, mouth always a little open"""
    s=Fish('sardine'); s.body([(0,.014,-.026,-.004,.013),(.03,.034,-.050,-.015,.029),(.062,.050,-.068,-.006,.040),(.09,.062,-.080,-.008,.047),(.20,.084,-.106,-.010,.060),(.34,.092,-.116,-.004,.062),(.50,.080,-.096,0,.050),(.66,.050,-.058,.002,.028),(.76,.032,-.036,.002,.014),(.82,.034,-.038,.002,.007)],
        [0,.014,.035,.062,.10,.15,.205,.26,.34,.43,.53,.63,.72,.78,.82],(.062,.028,1.10),(.205,.030,.010),lip=.0055)
    s.eye(.094,.022,.033,lid=.05,tilt=.1); s.tail([(1.0,.150),(.945,.075),(.892,.0),(.945,-.080),(1.0,-.160)],13,thick=.006,dip=.05,seg=2)
    s.crest(.39,.52,[(0,.075,.012),(.18,.098,.03),(.6,.052,.045),(1,.018,.06)],8,dip=.12); s.crest(.66,.75,[(0,.030,.01),(1,.012,.03)],5,low=True,chart='anal',thick=.004,seg=1)
    s.pair(.232,-.060,[(.085,.020),(.115,.006),(.095,-.022),(.045,-.030)],6,.030,.55,.35,thick=.004,seg=2); s.pair(.47,-.088,[(.045,.012),(.055,-.004),(.03,-.016)],4,.018,.5,.9,chart='pel',thick=.003,seg=1,flap=.4)
    def pat(c,D):
        c=mix(c,'#ffe9a8',.55*ss(.10,.0,np.abs(D.a-.30-.05*np.sin(D.y*9)))*ss(.12,.3,D.y)); 
        for i in range(8): c=mix(c,'#244a66',.85*dot(D,.255+i*.062,.026-.018*(i/8)**2*2,.0088-.0005*i))
        return c
    coat(s,['#fbf6ea',(-.55,.10,'#e6eef0'),(-.05,.14,'#bfdbe2'),(.34,.05,'#5fa9bd'),(.52,.05,'#2f6f94'),(.80,.10,'#23527a')],pat,.034,lambda D:ss(.55,.25,D.a),cheek=(.15,-.03,.05,'#f4c9a0',.45),rim=.20,light=.35)
    f=finpaint('#4d8fa8','#a8d3d6',rim='#dff0ea'); fins(s,fin=f,tail=finpaint('#3c7e9c','#8fc4cd',rim='#2c6484',rimw=.10),pec=f,lips=flat('#5c8fa4'),eye=iris('#f3d27a',pupil=.60)); return s
def mackerel():
    """sailor on leave: tiger stripes and finlets"""
    s=Fish('mackerel'); s.body([(0,.008,-.016,-.004,.008),(.04,.030,-.038,-.012,.024),(.11,.058,-.066,-.012,.044),(.20,.074,-.084,-.008,.058),(.36,.080,-.092,-.002,.062),(.52,.068,-.078,0,.050),(.68,.040,-.044,0,.027),(.79,.019,-.020,0,.013),(.85,.022,-.022,0,.006)],
        [0,.014,.040,.080,.115,.16,.215,.27,.35,.44,.54,.64,.73,.80,.85],(.080,.010,1.03),(.215,.032,.009),lip=.0045)
    s.eye(.108,.016,.027,lid=.42,tilt=-.10); s.tail([(1.0,.142),(.955,.080),(.905,.0),(.955,-.080),(1.0,-.142)],13,thick=.006,dip=.03,seg=2)
    s.crest(.285,.43,[(0,.085,.02),(.12,.098,.035),(.55,.05,.045),(1,.012,.04)],9,dip=.22); s.crest(.545,.615,[(0,.050,.02),(.3,.052,.035),(1,.014,.05)],5,chart='dor2'); s.crest(.555,.625,[(0,.046,.02),(.3,.048,.035),(1,.012,.05)],5,low=True,chart='anal')
    finlets(s,[.655+i*.034 for i in range(5)],.026); finlets(s,[.660+i*.034 for i in range(5)],.026,low=True)
    s.pair(.245,-.004,[(.070,.030),(.100,.014),(.080,-.014),(.030,-.026)],6,.032,.6,.1,thick=.004,seg=2); s.pair(.30,-.076,[(.050,.012),(.060,-.004),(.03,-.014)],4,.018,.5,.9,chart='pel',thick=.003,seg=1,flap=.4)
    def pat(c,D):
        ph=D.y*21.5+.38*np.sin(D.b*82+1.2*np.sin(D.y*19))+.22*vn(D.y*20,D.b*24,3); d=np.abs(ph-np.round(ph)); w=.27*ss(.02,.45,D.a)+.02; c=mix(c,'#123448',.94*(1-ss(w-.05,w+.05,d))*ss(.02,.14,D.a+.10*(hsh(np.round(ph),2)-.5))*ss(.17,.215,D.y)*ss(.86,.80,D.y))
        return mix(c,'#123448',.7*ss(.55,.85,D.a)*ss(.20,.10,D.y))
    coat(s,['#fdf5e6',(-.50,.10,'#f0ece0'),(-.12,.08,'#cfe0d2'),(.10,.06,'#6fc0ac'),(.42,.10,'#2f9488'),(.80,.10,'#1f6f74')],pat,cheek=(.165,-.025,.05,'#f7c79c',.5),wob=.035)
    f=finpaint('#3b7f80','#9fcfbe',rim='#1d5560'); fins(s,fin=f,let=flat('#2c6f76'),tail=finpaint('#1f5d68','#4f9a96',rim='#163f50',rimw=.12),pec=finpaint('#4f918c','#c4dccb'),lips=flat('#3d7f80'),eye=iris('#f0dc9a',pupil=.60)); return s
def bass():
    """patient, broad-shouldered, a little smug"""
    s=Fish('bass'); s.body([(0,.026,-.034,-.010,.024),(.03,.050,-.062,-.028,.043),(.075,.074,-.082,-.034,.055),(.115,.094,-.099,-.022,.066),(.20,.128,-.120,-.018,.080),(.32,.148,-.128,-.002,.084),(.46,.134,-.112,.006,.070),(.60,.096,-.080,.008,.046),(.71,.058,-.050,.006,.026),(.80,.052,-.046,.004,.010)],
        [0,.014,.045,.085,.115,.16,.20,.245,.30,.38,.47,.56,.65,.73,.80],(.115,.014,1.09),(.245,.040,.013),lip=.0095)
    s.eye(.122,.040,.031,lid=.66,tilt=.05,low=.22); s.tail([(1.0,.128),(.975,.060),(.955,.0),(.975,-.060),(.995,-.122)],13,thick=.009,dip=.07,seg=2)
    s.crest(.27,.49,[(0,.040,.005),(.16,.086,.022),(.32,.104,.036),(.6,.076,.042),(1,.020,.035)],9,dip=.34,thick=.010); s.crest(.51,.66,[(0,.074,.02),(.25,.082,.035),(1,.028,.055)],8,chart='dor2',dip=.10); s.crest(.53,.65,[(0,.050,.012),(.2,.074,.03),(1,.024,.05)],7,low=True,chart='anal',dip=.12)
    s.pair(.268,-.030,[(.085,.050),(.128,.034),(.135,.0),(.100,-.030),(.045,-.040)],8,.044,.75,.25,thick=.006); s.pair(.315,-.112,[(.070,.020),(.095,.0),(.075,-.024),(.03,-.022)],6,.026,.45,.8,chart='pel',thick=.005,seg=2,flap=.5)
    def pat(c,D): c=mix(c,'#33453a',.55*ss(.02,.012,np.hypot(D.y-.236,D.z-.052))); return c
    coat(s,['#fbf3de',(-.48,.08,'#ece4c0'),(-.10,.08,'#bcc18f'),(.22,.08,'#879a6c'),(.55,.08,'#56704f'),(.84,.08,'#3d5442')],pat,.037,cheek=(.175,-.030,.055,'#e9cf94',.55),lat=(lambda y:.030+.030*np.sin(np.clip((y-.24)/.5,0,1)*math.pi)-.028*ss(.45,.8,y),'#33473c',.65,.0065),rim=.34,light=.22)
    f=finpaint('#5d7a56','#a9b680',rim='#3c5442',rimw=.08); fins(s,fin=f,tail=finpaint('#4a664c','#8ea06c',rim='#36503f',rimw=.10),pec=finpaint('#7c9266','#d3cd98'),lips=flat('#9aa777'),eye=iris('#e9b54a',pupil=.52)); return s
def flounder():
    """lies on its side for a living: both eyes on top, a frill all round"""
    s=Fish('flounder'); s.body([(0,.016,-.012,.000,.020),(.03,.028,-.018,.000,.050),(.09,.044,-.024,.002,.100),(.20,.060,-.028,.004,.172),(.36,.064,-.030,.004,.224),(.52,.054,-.026,.004,.206),(.66,.038,-.020,.004,.128),(.755,.026,-.015,.004,.058),(.82,.022,-.013,.004,.044)],
        [0,.014,.035,.065,.11,.17,.235,.30,.38,.47,.56,.65,.72,.77,.82],(.065,.008,1.06),(.235,.045,.006),e=(.80,.70),lip=.0075)
    top=lambda x,y:float(s.mid(y))+(float(s.top(y))-float(s.mid(y)))*max(0,1-(abs(x)/float(s.wid(y)))**(2/.8))**.5
    for x,y,t in ((-.030,.112,.1),(.050,.150,-.1)): s.eye(y,0,.036,lid=.50,tilt=t,bulge=.80,at=((x,y,top(x,y)+.006),(x*1.2,-.10,1),False,(0,-1,0)),sink=0)
    W=lambda y:float(s.wid(min(y,s.yend)))
    def frill(y0,y1,n,h,ch): yy=np.linspace(y0,y1,n); t=np.linspace(0,1,n); hh=h*np.sin(np.pi*np.clip(t*.86+.10,0,1))**.7; s.fin([(y,W(y)-.012) for y in yy],[(y+.030,W(y)+a) for y,a in zip(yy,hh)],'fin',ch,thick=.006,seg=2,dip=.22,place=lambda q,hh:np.array([q[1],q[0],.004+hh-.20*max(0,q[1]-W(q[0]))]),mirror=True)
    frill(.10,.745,21,.088,'frill'); n=9; z=np.linspace(1,-1,n); s.fin([(.81,.036*q) for q in z],resample([(.955,.105),(.99,.055),(1.0,0),(.99,-.055),(.955,-.105)],n),'tail','tail',thick=.007,seg=2,dip=.14,place=lambda q,h:np.array([q[1],q[0],.004+h]))
    s.pair(.262,.020,[(.080,.034),(.115,.012),(.095,-.018),(.04,-.028)],6,.030,.3,-.25,cup=.2,thick=.004,seg=2)
    def pat(c,D):
        up=ss(-.02,.10,D.a); q=np.abs(D.x); 
        for y,x,r in ((.33,.075,.036),(.47,.135,.034),(.50,.045,.030),(.62,.075,.026),(.24,.125,.024),(.70,.020,.018),(.38,.170,.022),(.20,.040,.020)):
            d=np.hypot(D.y-y,q-x)*(1+.18*(vn(D.y*30,q*30,5)-.5)); c=mix(c,'#6e5031',.72*up*(1-ss(r-.004,r+.004,d))); c=mix(c,'#efb765',.95*up*(1-ss(r*.62-.003,r*.62+.003,d))); c=mix(c,'#d8843a',.9*up*(1-ss(r*.28-.003,r*.28+.003,d)))
        b=blobs(D,.030,(.10,.24),4,p=.55); return mix(c,'#fbe6b4',.75*up*ss(-.0015,.0015,b)*ss(.05,.16,D.y))
    coat(s,['#fff4e4',(-.12,.10,'#f0d9b4'),(.10,.06,'#b98f58'),(.45,.16,'#c79a5e'),(.85,.15,'#a87c4a')],pat,.026,lambda D:ss(0,.2,D.a),wob=.05,rim=.16,light=.12)
    def band(c,D): return mix(c,'#7a5735',.8*ss(.0,.012,blobs(type('d',(),dict(y=D.c*.05,b=D.a*.09,z=0*D.y)),.055,(.16,.34),6,p=.7)))
    f=finpaint('#a87c4a','#dcb478',rim='#f6dca6',mark=band); fins(s,fin=f,tail=f,pec=finpaint('#b98a54','#eccb92'),lips=flat('#d9a56c'),eye=iris('#f2b544',pupil=.50)); return s
def cod():
    """grumpy chin, soft heart: three back fins, one whisker"""
    s=Fish('cod'); s.body([(0,.040,-.022,-.002,.030),(.03,.064,-.050,-.010,.054),(.075,.088,-.076,-.024,.072),(.115,.106,-.094,-.042,.082),(.20,.126,-.128,-.018,.096),(.32,.130,-.142,-.004,.094),(.46,.108,-.116,.004,.074),(.62,.066,-.070,.006,.044),(.74,.036,-.038,.004,.021),(.83,.034,-.036,.002,.008)],
        [0,.014,.045,.080,.115,.16,.205,.25,.31,.39,.48,.58,.68,.76,.83],(.115,.016,.90),(.25,.042,.013),lip=.0100)
    s.eye(.110,.046,.036,lid=.58,tilt=-.36,low=.12); s.tail([(1.0,.112),(.992,.055),(.985,0),(.992,-.055),(1.0,-.112)],12,thick=.009,dip=.05,seg=2)
    s.crest(.245,.375,[(0,.040,.01),(.3,.104,.035),(.6,.076,.045),(1,.014,.035)],8,dip=.12); s.crest(.405,.565,[(0,.060,.02),(.25,.082,.035),(1,.014,.045)],8,chart='dor2',dip=.10); s.crest(.595,.735,[(0,.052,.02),(.25,.066,.03),(1,.012,.035)],7,chart='dor3',dip=.10)
    s.crest(.42,.565,[(0,.052,.015),(.3,.070,.03),(1,.012,.045)],8,low=True,chart='an1',dip=.10); s.crest(.60,.735,[(0,.046,.015),(.3,.058,.03),(1,.010,.035)],7,low=True,chart='an2',dip=.10)
    s.pair(.275,-.024,[(.070,.050),(.112,.036),(.120,.0),(.085,-.030),(.035,-.038)],7,.044,.75,.2,thick=.006); s.pair(.215,-.120,[(.060,.018),(.085,-.006),(.05,-.024)],5,.022,.5,.7,chart='pel',thick=.005,seg=2,flap=.5)
    s.tube(bend([(0,.040,-.050),(0,.034,-.076),(0,.042,-.102),(0,.064,-.120)],6),[.0075,.0068,.006,.005,.0036,.0012],6,'barbel',rig=[(0,.6,.004*i) for i in range(6)])
    def pat(c,D):
        n=vn(D.y*13,D.b*17,3)*.6+vn(D.y*30,D.b*34,8)*.4; c=mix(c,'#6b5a30',.72*ss(.54,.62,n)*ss(-.20,.05,D.a)); c=mix(c,'#f2dc98',.6*ss(.40,.30,n)*ss(-.05,.12,D.a)); return c
    coat(s,['#fff6e2',(-.42,.10,'#f1e6c4'),(-.08,.09,'#cdb983'),(.28,.10,'#a3935a'),(.70,.12,'#7a7244')],pat,cheek=(.175,-.040,.06,'#f0c795',.6),lat=(lambda y:.052*ss(.72,.30,y)+.004,'#fdf3d2',.95,.0100))
    f=finpaint('#8a7d4a','#cdbd84',rim='#efe2b4'); fins(s,fin=f,tail=finpaint('#7a7044','#b5a56c',rim='#e4d6a4',rimw=.07),pec=finpaint('#a8985e','#e6d8a6'),lips=flat('#c0a874'),barbel=flat('#cbb27c'),eye=iris('#d9a64a',pupil=.54)); return s
def snapper():
    """blushes when complimented"""
    s=Fish('snapper'); s.body([(0,.018,-.040,-.022,.024),(.03,.050,-.066,-.040,.044),(.074,.102,-.091,-.030,.060),(.15,.164,-.124,-.034,.076),(.25,.200,-.148,-.010,.084),(.36,.196,-.150,.006,.080),(.50,.152,-.124,.012,.062),(.63,.092,-.080,.010,.038),(.72,.054,-.048,.006,.020),(.79,.052,-.046,.004,.009)],
        [0,.014,.040,.074,.115,.165,.225,.28,.35,.43,.52,.61,.68,.735,.79],(.074,.012,1.0),(.225,.042,.014),lip=.0100)
    s.eye(.138,.052,.038,lid=.30,tilt=.22,low=.26); s.tail([(1.0,.172),(.950,.090),(.905,0),(.945,-.085),(.985,-.158)],13,thick=.009,dip=.05,seg=2)
    s.crest(.22,.655,[(0,.030,.004),(.12,.076,.016),(.26,.092,.028),(.5,.068,.032),(.62,.066,.036),(.8,.078,.055),(1,.030,.055)],17,dip=.26,thick=.010); s.crest(.50,.645,[(0,.044,.01),(.2,.080,.03),(.6,.066,.05),(1,.024,.05)],8,low=True,chart='anal',dip=.18)
    s.pair(.248,-.050,[(.110,.052),(.172,.044),(.150,.004),(.085,-.026),(.035,-.034)],8,.042,.6,.15,thick=.006); s.pair(.285,-.138,[(.090,.022),(.118,-.002),(.075,-.028),(.03,-.022)],6,.026,.45,.8,chart='pel',thick=.006,seg=2,flap=.5)
    def pat(c,D): d=D.z-(-.002+.10*(D.y-.12)**1.0*0-.25*(D.y-.05)); c=mix(c,'#8fd0d8',.75*line(d+.004*np.sin(D.y*60),.007)*ss(.045,.065,D.y)*ss(.205,.17,D.y)); return c
    coat(s,['#ffeede',(-.60,.10,'#ffd6bf'),(-.22,.12,'#f79a7e'),(.14,.10,'#e8604e'),(.52,.10,'#cf3f3c'),(.84,.10,'#a92f38')],pat,.046,cheek=(.170,-.038,.062,'#ff8f86',.8),lat=(lambda y:.052+.050*np.sin(np.clip((y-.2)/.6,0,1)*math.pi)-.050*ss(.45,.8,y),'#9c2a34',.45,.006),rim=.30,light=.30)
    f=finpaint('#c93c3a','#f58a66',rim='#ffd0a4',rimw=.07); fins(s,fin=f,tail=finpaint('#b93338','#ee6f55',rim='#8f2633',rimw=.09),pec=finpaint('#e0664f','#ffc09a'),lips=flat('#f29c86'),eye=iris('#ffc23c',rim='#7c1f2a',pupil=.52)); return s
def wrasse():
    """the tangerine of Tangerine Bay: azure brushwork on orange"""
    s=Fish('wrasse'); s.body([(0,.012,-.034,-.012,.024),(.03,.044,-.064,-.028,.044),(.06,.072,-.084,-.016,.056),(.09,.096,-.100,-.014,.066),(.18,.146,-.138,-.008,.082),(.30,.170,-.160,.002,.086),(.44,.158,-.148,.004,.074),(.58,.118,-.112,.004,.052),(.70,.080,-.076,.002,.030),(.78,.076,-.072,.002,.012)],
        [0,.014,.036,.060,.105,.155,.215,.27,.34,.42,.51,.60,.68,.73,.78],(.060,.012,1.0),(.215,.040,.013),lip=.0135)
    s.eye(.130,.042,.039,lid=.18,tilt=.15,low=.16); s.tail([(.945,.128),(.985,.080),(1.0,0),(.985,-.080),(.945,-.128)],13,thick=.009,dip=.10,seg=2)
    s.crest(.20,.72,[(0,.040,.004),(.10,.066,.016),(.6,.074,.030),(.82,.098,.050),(1,.050,.050)],19,dip=.20,thick=.009); s.crest(.44,.71,[(0,.046,.008),(.15,.066,.02),(.75,.086,.045),(1,.040,.045)],11,low=True,chart='anal',dip=.18)
    s.pair(.235,-.034,[(.070,.058),(.120,.050),(.140,.006),(.105,-.036),(.045,-.044)],8,.046,.85,.15,thick=.006); s.pair(.285,-.146,[(.095,.016),(.125,-.012),(.065,-.030)],5,.022,.35,.8,chart='pel',thick=.006,seg=2,flap=.5)
    AZ='#2fb4cf'; DK='#1d6d9c'
    def pat(c,D):
        t=D.y; hd=ss(.235,.205,t)
        for a,b,w in ((.012,.55,.0105),(-.030,.10,.0100),(-.066,-.25,.0090),(.086,.95,.0085)):
            z=a+b*(t-.12)*.45+.006*np.sin(t*46+a*90); m=line(D.z-z,w*(.55+.6*vn(t*18,a*50)),.0014)*hd*ss(.030,.055,t); c=mix(c,DK,.55*m*0+.0); c=mix(c,AZ,.95*m)
        for i in range(-2,5):
            z=i*.043+.010*np.sin(t*17+i*1.7)+.004*np.sin(t*53+i); w=.0105*(.5+.8*vn(t*9+i*3,i))*ss(.80,.55,t); c=mix(c,AZ if i%2 else '#7fd9d6',.90*line(D.b-z,w,.0016)*ss(.250,.30,t)*ss(.42,.60,vn(t*7.3+i*5.1,i*2.7)))
        return c
    coat(s,['#ffe9bd',(-.62,.08,'#ffc774'),(-.25,.10,'#ff9c3c'),(.20,.12,'#f57b1f'),(.62,.10,'#dc5a16')],pat,.040,cheek=(.165,-.050,.06,'#ffcf74',.6),rim=.22,light=.26)
    def dots(c,D): d=np.hypot((D.c-np.floor(D.c)-.5)*.55,(D.a*3.2-np.floor(D.a*3.2)-.5)); return mix(c,AZ,.95*(1-ss(.20,.26,d))*ss(.12,.2,D.a)*ss(.93,.85,D.a))
    f=finpaint('#ef6a1a','#ffb04a',rim=AZ,rimw=.09,mark=dots); fins(s,fin=f,tail=finpaint('#ee6418','#ffbe55',rim=DK,rimw=.10,mark=dots),pec=finpaint('#ff9a38','#ffe09a',rim='#f0741c'),lips=flat('#ffb765'),eye=iris('#ffd34e',rim='#1d5f8c',pupil=.52)); return s
def puffer():
    """holds its breath until it gets its way"""
    s=Fish('puffer'); s.body([(0,.040,-.046,-.006,.044),(.03,.082,-.092,-.014,.088),(.10,.158,-.176,-.012,.162),(.20,.222,-.250,-.006,.222),(.33,.256,-.292,0,.250),(.47,.234,-.262,.004,.222),(.60,.166,-.172,.010,.146),(.70,.092,-.082,.014,.070),(.80,.056,-.044,.012,.026),(.84,.052,-.040,.012,.012)],
        [0,.012,.030,.075,.13,.19,.26,.33,.41,.49,.57,.64,.70,.77,.84],(.030,.030,1.0),(.26,.0,.0),e=(.95,.95),lip=.0145)
    s.eye(.115,.092,.062,lid=.54,tilt=-.24,low=.20,bulge=.74,out=.25); s.tail([(.975,.082),(.995,.040),(1.0,.008),(.995,-.024),(.970,-.066)],9,thick=.008,dip=.12,seg=2)
    s.crest(.63,.70,[(0,.080,.045),(.4,.098,.075),(1,.040,.080)],6,dip=.12); s.crest(.635,.70,[(0,.062,.045),(.4,.078,.075),(1,.030,.080)],6,low=True,chart='anal',dip=.12); s.pair(.290,.010,[(.060,.070),(.110,.062),(.125,.010),(.110,-.040),(.050,-.056)],9,.075,1.3,.0,cup=.6,thick=.007)
    for sg in (1,): s.cone((.013,.006,.004),(.0,-.5,-1),.015,.026,4,'tooth',turn=.78); s.cone((.012,.008,-.040),(0,-.5,1),.013,.020,4,'tooth',turn=.78,rig=(0,.8,0))
    r=random.Random(4)
    for i,(y,ks) in enumerate(((.10,(.72,-.45,-.80)),(.17,(.93,.62,-.22,-.55,-.86)),(.24,(.80,.42,.05,-.36,-.70,-1)),(.31,(.97,.64,.27,-.12,-.52,-.84)),(.38,(.82,.45,.08,-.32,-.68,-1)),(.45,(.95,.62,.25,-.14,-.50,-.84)),(.52,(.78,.42,.05,-.32,-.66,-1)),(.58,(.58,.20,-.16,-.50,-.84)))):
        for k in ks:
            a=(1-k)*math.pi/2; t,b,w=float(s.top(y)),float(s.bot(y)),float(s.wid(y)); z=(t if k>0 else -b)*math.cos(a); x=w*max(0,math.sin(a))**.95
            if .02<y<.20 and .02<z<.17 and x>.05: continue
            n=unit(s.normal(y,z*.985)) if abs(k)<.95 else np.array([0,-.2 if y<.3 else .3,1 if k>0 else -1]); d=unit(n+np.array([0,.45,0])); p=np.array([x if abs(k)<.95 else 0,y,z])-n*.006; s.cone(p,d,.0175,.052*r.uniform(.85,1.1),4,'spike',mirror=abs(k)<.95)
    def pat(c,D):
        b=blobs(D,.074,(.20,.40),2,p=.82); c=mix(c,'#7a4a1e',.88*ss(-.002,.002,b)*ss(-.05,.12,D.a)*ss(.02,.07,D.y)); b2=blobs(D,.036,(.12,.22),9,p=.5); c=mix(c,'#8a5822',.7*ss(-.0015,.0015,b2)*ss(-.02,.15,D.a)*ss(.03,.08,D.y))
        return mix(c,'#ffd9b0',.55*ss(.09,.02,np.hypot(D.y-.07,D.z+.055)))
    coat(s,['#fffaf0',(-.30,.09,'#fdeecb'),(-.02,.07,'#f3c662'),(.40,.12,'#e0a23c'),(.80,.12,'#c07f2c')],pat,cheek=(.135,-.030,.07,'#ff9f72',.55),edge=0)
    f=finpaint('#d8952f','#fbd98a',rim='#fff0c4'); fins(s,fin=f,tail=f,pec=f,lips=flat('#eab37a'),tooth=flat('#fff8e6'),spike=lambda D:planes(mix('#e2ac54','#fffaf0',ss(.0,.7,D.a)),D),eye=iris('#7fd0c0',rim='#5a3a1c',pupil=.48)); return s
def eel():
    """mostly rope, partly attitude"""
    s=Fish('eel'); T=[(0,.012,-.018,-.004,.014),(.02,.024,-.030,-.010,.023),(.06,.036,-.042,-.012,.032),(.12,.050,-.052,-.006,.042),(.17,.054,-.056,0,.045),(.30,.050,-.052,0,.042),(.50,.044,-.045,0,.036),(.72,.034,-.034,0,.026),(.88,.022,-.022,0,.014),(.975,.010,-.010,0,.004)]
    s.body(T,[0,.010,.026,.048,.074,.105,.135,.165,.22,.29,.37,.45,.53,.61,.69,.77,.85,.92,.975],(.074,.010,1.06),(.135,.012,.007),lip=.0065)
    s.eye(.056,.011,.018,lid=.60,tilt=-.30); s.crest(.20,.965,[(0,.012,.01),(.10,.034,.014),(.6,.036,.018),(.95,.026,.026),(1,.012,.03)],27,dip=.16,thick=.006,seg=2); s.crest(.40,.965,[(0,.010,.01),(.12,.028,.014),(.6,.032,.018),(.95,.026,.026),(1,.012,.03)],21,low=True,chart='anal',dip=.16,thick=.006,seg=2)
    s.fin([(.955,.010),(.96,.004),(.96,-.004),(.955,-.010)],[(.985,.026),(1.0,.010),(1.0,-.010),(.985,-.026)],'fin','tailtip',thick=.004,seg=1); s.pair(.150,-.004,[(.034,.022),(.058,.016),(.060,-.006),(.030,-.022)],6,.024,.9,.1,thick=.004,seg=2)
    for y in (.012,): s.tube([(.007,y+.004,.016),(.010,y-.008,.024)],[.0035,.0028],5,'nostril',mirror=True)
    V=np.asarray(s.V); k=.018*np.sin(V[:,1]*9.5); V[:,0]+=k; s.V=[tuple(v) for v in V]
    def pat(c,D):
        n=vn(D.y*16,D.b*30,4)*.55+vn(D.y*44,D.b*60,6)*.45; c=mix(c,'#26363a',.65*ss(.55,.63,n)*ss(-.1,.15,D.a)); c=mix(c,'#9fb07a',.55*ss(.36,.27,n)*ss(-.1,.15,D.a))
        t=D.y/.031; m=(1-ss(.0036,.0052,np.hypot((t-np.round(t))*.031,D.b-.004)))*ss(.15,.18,D.y)*ss(.86,.7,D.y); return mix(c,'#f4ecc0',.9*m)
    coat(s,['#fbf2d8',(-.40,.08,'#e8dcae'),(-.10,.07,'#95a074'),(.22,.10,'#5f7768'),(.65,.12,'#3e5558')],pat,cheek=(.10,-.024,.035,'#e2c890',.55))
    f=finpaint('#4a6260','#8d9f80',rim='#1f2c33',rimw=.20,ray='#33484a'); fins(s,fin=f,pec=finpaint('#56706a','#b9c198',rim='#2a3a3e',rimw=.10),lips=flat('#8d9a78'),nostril=flat('#a9ab84'),eye=iris('#f0c050',pupil=.44)); return s
# ================================================================ the open bay
def tuna():
    """a torpedo with opinions"""
    s=Fish('tuna'); s.body([(0,.012,-.022,-.006,.014),(.03,.036,-.046,-.018,.034),(.09,.074,-.084,-.026,.062),(.18,.116,-.122,-.016,.090),(.30,.140,-.144,-.004,.106),(.42,.134,-.136,0,.100),(.56,.096,-.098,0,.070),(.70,.048,-.050,0,.034),(.80,.020,-.021,0,.018),(.87,.020,-.020,0,.008)],
        [0,.014,.040,.078,.12,.17,.225,.28,.35,.43,.52,.61,.70,.77,.82,.87],(.078,.010,1.05),(.225,.038,.012),lip=.0070)
    s.eye(.108,.018,.027,lid=.56,tilt=-.34); s.tail([(1.0,.212),(.960,.130),(.915,.050),(.900,0),(.915,-.050),(.960,-.130),(.996,-.206)],15,thick=.012,dip=.0,seg=3,h=.018,bow=(-.012,0))
    s.crest(.265,.445,[(0,.090,.03),(.12,.106,.046),(.5,.050,.05),(1,.010,.04)],9,dip=.16,thick=.008); s.crest(.465,.540,[(0,.120,.085),(.25,.150,.125),(.55,.060,.09),(1,.012,.05)],6,'yel','dor2',dip=.0,thick=.010); s.crest(.500,.570,[(0,.115,.080),(.25,.145,.120),(.55,.058,.085),(1,.012,.05)],6,'yel','anal',low=True,dip=.0,thick=.010)
    finlets(s,[.585+i*.033 for i in range(8)],.030,'let',w=.024,back=.018); finlets(s,[.605+i*.033 for i in range(7)],.030,'let',low=True,w=.024,back=.018)
    s.pair(.252,-.012,[(.130,.034),(.215,.030),(.160,.002),(.070,-.018)],7,.040,.38,.18,cup=.25,thick=.007); s.pair(.300,-.128,[(.060,.014),(.082,-.006),(.045,-.018)],4,.022,.4,.8,chart='pel',thick=.005,seg=1,flap=.4)
    s.fin([(.765,.014),(.80,.016),(.84,.012)],[(.775,.026),(.812,.042),(.852,.022)],'keel','keel',thick=.008,seg=1,dip=0,place=lambda q,h:np.array([q[1],q[0],h]),mirror=True)
    def pat(c,D):
        c=mix(c,'#ffd34a',.95*line(D.b-.030+.02*(D.y-.4),.0075,.0018)*ss(.24,.30,D.y)*ss(.80,.60,D.y)); w=np.sin(D.y*64+D.b*26); c=mix(c,'#ffffff',.30*ss(.55,.95,w)*ss(-.05,-.2,D.a)*ss(-.95,-.75,D.a)*ss(.27,.33,D.y)); return mix(c,'#8fd6e6',.42*ss(.12,.02,np.abs(D.a-.30))*ss(.05,.2,D.y)*ss(.85,.6,D.y))
    coat(s,['#fdf8ee',(-.52,.10,'#e4ebef'),(-.10,.10,'#aac6d8'),(.22,.05,'#4a86b4'),(.36,.05,'#28568f'),(.72,.10,'#1b3a70')],pat,.030,lambda D:ss(.18,.42,D.a)*.8,cheek=(.165,-.030,.055,'#d9e4ea',.7),wob=.03,rim=.22,light=.18)
    f=finpaint('#234a84','#5b93bd',rim='#17305c'); fins(s,fin=f,yel=finpaint('#d59a1e','#ffdc5a',rim='#fff0a8'),let=flat('#ffce3e'),keel=flat('#2a5288'),tail=finpaint('#1c3d72','#2f649c',rim='#122a54',rimw=.07),pec=finpaint('#234a84','#3f78ad',rim='#17305c'),lips=flat('#4d79a0'),eye=iris('#e8d9a0',pupil=.58)); return s
def swordfish():
    """en garde"""
    s=Fish('swordfish'); s.body([(.27,.026,-.030,-.006,.024),(.29,.038,-.042,-.014,.034),(.33,.058,-.060,-.016,.048),(.39,.082,-.080,-.008,.062),(.48,.090,-.090,0,.066),(.59,.074,-.076,0,.054),(.71,.046,-.048,0,.032),(.82,.020,-.022,0,.017),(.89,.018,-.018,0,.007)],
        [.27,.278,.292,.312,.335,.365,.405,.45,.50,.56,.63,.70,.77,.83,.89],(.312,.008,1.12),(.405,.024,.009),lip=.0050)
    s.eye(.334,.019,.024,lid=.52,tilt=-.34); n=8; ring=lambda y,w,h,z:[(w*math.cos(a),y,z+h*math.sin(a)) for a in np.arange(n+1)*2*math.pi/n]
    Rr=[ring(*q) for q in ((.300,.034,.026,.006),(.262,.026,.017,.006),(.20,.0175,.0098,.007),(.10,.0105,.0056,.009),(.0,.0016,.0014,.011))]; P=np.array([p for r in Rr for p in r]); s.patch(P,[(i*(n+1)+k,i*(n+1)+k+1,(i+1)*(n+1)+k+1,(i+1)*(n+1)+k) for i in range(4) for k in range(n)],[(p[1],k%(n+1)/n*.10) for k,p in enumerate(P)],[(p[1],(k%(n+1))/n,0) for k,p in enumerate(P)],'bill',lambda c:np.array([c[0],0,c[2]-.007]),sm=.2,mirror=False)
    s.tail([(1.0,.180),(.965,.105),(.930,.040),(.918,0),(.930,-.040),(.965,-.105),(.996,-.174)],15,thick=.011,dip=0,seg=3,h=.015,bow=(-.012,0))
    s.crest(.415,.555,[(0,.150,.035),(.16,.205,.085),(.42,.120,.080),(.7,.045,.05),(1,.012,.03)],9,dip=.05,thick=.011,bow=(-.012,.0)); s.crest(.775,.805,[(0,.020,.02),(1,.008,.025)],3,chart='dor2',thick=.004,seg=1); s.crest(.655,.735,[(0,.070,.035),(.25,.082,.055),(1,.012,.04)],6,low=True,chart='anal',dip=.04,thick=.008); s.crest(.780,.808,[(0,.018,.02),(1,.008,.025)],3,low=True,chart='an2',thick=.004,seg=1)
    s.pair(.425,-.052,[(.085,.022),(.150,.016),(.115,-.004),(.050,-.018)],6,.034,.45,.55,cup=.25,thick=.006); s.fin([(.80,.011),(.83,.012),(.865,.009)],[(.808,.022),(.842,.034),(.875,.018)],'keel','keel',thick=.007,seg=1,dip=0,place=lambda q,h:np.array([q[1],q[0],h]),mirror=True)
    def pat(c,D): c=mix(c,'#9fd0e4',.45*ss(.10,.02,np.abs(D.a-.26))*ss(.33,.45,D.y)*ss(.88,.7,D.y)); w=D.y*17+.3*vn(D.y*9,D.b*20,2); return mix(c,'#cfe0ea',.38*(1-ss(.09,.15,np.abs(w-np.round(w))))*ss(.0,.2,D.a)*ss(.75,.45,D.a)*ss(.42,.47,D.y)*ss(.82,.72,D.y))
    coat(s,['#fdf6ea',(-.50,.10,'#e9e6e0'),(-.10,.09,'#b9bfce'),(.18,.05,'#6c7dab'),(.40,.07,'#45558c'),(.78,.10,'#303a6b')],pat,cheek=(.368,-.022,.035,'#e8dccf',.6),wob=.03)
    f=finpaint('#3a4780','#6a7cb0',rim='#262e58',rimw=.05); fins(s,fin=f,tail=finpaint('#323d72','#50619a',rim='#262e58',rimw=.06),pec=finpaint('#4a5890','#8a99c0',rim='#2e376a'),keel=flat('#46548a'),lips=flat('#7c86a6'),bill=lambda D:planes(mix(mix('#8f97b4','#e9e2d4',ss(.30,.0,D.a)),'#3b466f',.75*ss(.30,.05,np.abs(D.b-.25))),D),eye=iris('#7fc4d8',rim='#1e2444',pupil=.56)); return s
def moonfish():
    """round, rosy and quietly luminous"""
    s=Fish('moonfish'); s.body([(0,.022,-.044,-.016,.022),(.03,.076,-.092,-.034,.044),(.06,.122,-.132,-.022,.058),(.09,.166,-.166,-.020,.070),(.18,.254,-.246,-.016,.094),(.30,.312,-.310,0,.106),(.43,.302,-.304,.004,.100),(.56,.222,-.232,.006,.074),(.67,.116,-.124,.004,.044),(.755,.050,-.052,.002,.022),(.82,.046,-.048,.002,.009)],
        [0,.012,.034,.060,.105,.16,.225,.29,.36,.43,.50,.57,.64,.70,.76,.82],(.060,.012,1.0),(.225,.055,.015),lip=.0105)
    s.eye(.142,.050,.047,lid=.38,tilt=.24,low=.16); s.tail([(1.0,.200),(.955,.115),(.920,.045),(.908,0),(.920,-.045),(.955,-.115),(.996,-.194)],15,thick=.011,dip=.03,seg=2)
    s.crest(.27,.70,[(0,.120,.05),(.10,.245,.135),(.22,.150,.115),(.36,.060,.06),(.8,.046,.035),(1,.020,.03)],17,dip=.08,thick=.010,bow=(-.014,0)); s.crest(.46,.70,[(0,.050,.03),(.3,.052,.035),(1,.020,.03)],9,low=True,chart='anal',dip=.10)
    s.pair(.262,-.018,[(.090,.140),(.140,.150),(.135,.060),(.085,-.010),(.03,-.026)],8,.050,.55,-.3,cup=.3,thick=.007); s.pair(.345,-.300,[(.060,-.060),(.115,-.200),(.060,-.150),(.0,-.060)],6,.030,.18,.55,chart='pel',cup=.2,thick=.007,flap=.4)
    def pat(c,D):
        c=mix(c,'#ffffff',.55*ss(-.004,.004,blobs(D,.024,(.0,.20),12,p=.25))*ss(.2,.3,D.y)); b=blobs(D,.066,(.17,.33),3,p=.94); k=ss(.18,.25,D.c)*ss(.80,.74,D.y); c=mix(c,'#ffd9d4',.45*ss(-.007,-.001,b)*k); return mix(c,'#fffaf2',.97*ss(-.0015,.0015,b)*k)
    coat(s,['#ff9a86',(-.62,.14,'#f77f78'),(-.20,.16,'#e8708a'),(.20,.16,'#b768a4'),(.56,.14,'#6c6cb4'),(.86,.12,'#46589f')],pat,cheek=(.155,-.060,.085,'#ffc2a4',.75),wob=.07,edge=.26)
    f=finpaint('#c22a2e','#ff6a4a',rim='#ff9a6a',rimw=.06); fins(s,fin=f,tail=finpaint('#b8242c','#f4553f',rim='#8d1a28',rimw=.07),pec=finpaint('#d2352f','#ff8a5c'),lips=flat('#e23f38'),eye=iris('#ffcb4c',rim='#8d1a28',pupil=.54)); return s
def lantern():
    """brings its own reading light"""
    s=Fish('lantern'); s.body([(0,.040,-.070,-.004,.046),(.03,.092,-.124,-.016,.086),(.10,.158,-.186,-.030,.128),(.19,.206,-.218,-.034,.150),(.30,.214,-.216,-.012,.146),(.43,.176,-.178,.002,.114),(.56,.118,-.118,.006,.074),(.67,.072,-.070,.006,.042),(.77,.060,-.058,.004,.016)],
        [0,.014,.040,.080,.125,.175,.235,.29,.36,.44,.52,.60,.67,.72,.77],(.175,.080,1.16),(.29,.036,.015),lip=.0115)
    s.eye(.150,.082,.046,lid=.26,tilt=-.40,low=.24,bulge=.78,out=.35); s.tail([(.955,.128),(.990,.070),(1.0,0),(.990,-.070),(.955,-.128)],10,thick=.010,dip=.24,seg=2)
    s.crest(.40,.62,[(0,.060,.02),(.3,.112,.045),(1,.040,.05)],8,dip=.32,thick=.010); s.crest(.44,.62,[(0,.050,.02),(.3,.094,.04),(1,.034,.05)],7,low=True,chart='anal',dip=.32,thick=.009); s.pair(.318,-.052,[(.060,.066),(.118,.056),(.130,.004),(.100,-.044),(.04,-.052)],8,.056,.95,.1,cup=.5,thick=.008)
    # teeth along both jaws
    for up in (1,0):
        L=[(0,-.35*.046)]+[(float(s.wid(y)),y) for y in np.linspace(0,s.ym,9)]; L=resample(L,60)
        for i,(q,h) in enumerate(((.05,.044),(.17,.058),(.30,.040),(.43,.046),(.57,.032),(.70,.026)) if up else ((.10,.062),(.23,.048),(.36,.056),(.50,.036),(.64,.030))):
            x,y=L[int(q*59)]; fr=max(0,min(1,(s.ym-y)/s.ym)); z=float(s.mid(max(0,y)))-(0 if up else s.gap*fr); yy=y if up else s.ym-(s.ym-y)*s.kl; s.cone((max(.012,x*.93),yy+.006,z+(.006 if up else -.006)),(.05,.05,-1 if up else 1),.0125,h,4,'tooth',turn=.78,rig=(0,0 if up else fr,0))
    P=[(0,.120,.168),(0,.075,.250),(0,-.010,.300),(0,-.095,.282),(0,-.130,.226)]; s.tube(bend(P,10),np.linspace(.015,.005,10),6,'stalk',rig=[(0,0,.011*k) for k in range(10)]); s.ball((0,-.134,.186),.042,10,'bulb',mat='lure',sm=.8); s.tube([(0,-.134,.216),(0,-.133,.232)],[.022,.012],6,'stalk')
    for i in range(8): y=.33+i*.052; k=-.42+.02*math.sin(i*1.3); t,b,w=float(s.top(y)),float(s.bot(y)),float(s.wid(y)); a=(1-k)*math.pi/2; z=b*-math.cos(a)*-1 if 0 else -b*math.cos(a); x=w*math.sin(a)**.92; s.ball((x,y,z),.0115-.0007*i,6,'glow',mirror=True,mat='lure',sq=(.7,1,1),rows=3)
    def pat(c,D):
        n=vn(D.y*12,D.b*14,5); c=mix(c,'#5d58a8',.45*ss(.60,.70,n)*ss(-.3,0,D.a)); y=.33+np.clip(np.round((D.y-.33)/.052),0,7)*.052; g=np.hypot(D.y-y,D.a*.16+.42*.16); c=mix(c,'#4fd0cc',.75*ss(.040,.004,g)); return mix(c,'#5fdccf',.45*ss(.085,.01,np.hypot(D.y-.120,D.z-.168))+.0*n)
    coat(s,['#8d7fc4',(-.55,.12,'#6f66b4'),(-.15,.12,'#474794'),(.25,.12,'#33356f'),(.70,.14,'#262652')],pat,cheek=(.215,-.030,.07,'#b07ac0',.6),edge=.35)
    f=finpaint('#33347a','#3fa9b4',rim='#8ff4e2',rimw=.06,ray='#23224e'); fins(s,fin=f,tail=f,pec=f,lips=flat('#7d6fbe'),gums=flat('#7a2f55',.6),tooth=flat('#fdf6df'),stalk=lambda D:planes(mix('#3b3a80','#6fd8cf',ss(.4,1,D.a)),D),bulb=lambda D:mix('#fff6cf','#6fe9d2',ss(.0,.5,np.abs(D.b/.084-.55))),glow=flat('#8df3df',.2),eye=iris('#7ff0dc',rim='#1c1a40',pupil=.50)); return s
def squid():
    """writes its own exit in ink. Arms first: that is the end that takes the bait"""
    s=Fish('squid'); s.body([(.400,.074,-.074,0,.074),(.44,.088,-.088,0,.088),(.52,.096,-.096,0,.096),(.64,.092,-.092,0,.092),(.77,.070,-.070,0,.070),(.90,.036,-.036,0,.034),(1.0,.003,-.003,0,.003)],[.400,.412,.44,.49,.55,.62,.69,.76,.83,.90,.955,1.0],(.400,0,1),(.55,0,0),e=(1,1))
    n=11; y=np.linspace(.700,.985,n); w=lambda q:float(s.wid(q)); tip=resample([(.690,.120),(.735,.190),(.790,.222),(.850,.196),(.930,.110),(1.0,.016)],n); s.fin([(q,w(q)*.72) for q in y],tip,'fin','fin',thick=.010,seg=2,dip=.08,place=lambda q,h:np.array([q[1],q[0],.010+h-.35*max(0,q[1]-.05)**1.5]),mirror=True,rig=lambda a:(0,0,.25*a[0]*.2))
    s.ball((0,.372,.0),.070,10,'head',sq=(1.02,.95,.92),sm=.35,rows=6); s.eye(.360,0,.042,lid=.26,tilt=.10,low=.10,bulge=.7,at=((.060,.362,.010),(1,-.22,.12),True),sink=0)
    s.patch([(.076*math.sin(a),.425,.076*math.cos(a)) for a in np.linspace(0,math.pi,9)]+[(0,.425,0)],[(i,i+1,9) for i in range(8)],np.zeros((10,2))+[[.01*i,.01*(i%2)] for i in range(10)],np.zeros((10,3)),'gums',lambda c:np.array([0,-1,0]),sm=0)
    for i in range(8):
        a=(i+.5)*math.pi/4; cx,cz=math.cos(a),math.sin(a); q=.042; spread=.055+.020*(i%2); pts=[(q*cx,.330,q*cz),(q*cx*1.25,.270,q*cz*1.25),(cx*(q+spread*.6),.200,cz*(q+spread*.5)),(cx*(q+spread),.130+.015*(i%3),cz*(q+spread*.8)),(cx*(q+spread*.75),.080+.020*(i%3),cz*(q+spread*.6)+.010)]; pts[-1]=(pts[-1][0]*1.25+.012*cz,pts[-1][1]-.012,pts[-1][2]*1.25+.018*cx); s.tube(bend(pts,9),np.interp(np.linspace(0,1,9),[0,.5,1],[.0200,.0135,.0022]),6,'arm',rig=[(0,0,.30*(k/8)**1.5) for k in range(9)],chart='arm%d'%(i%2),sm=.35)
    for sg in (1,-1):
        pts=[(sg*.022,.330,-.010),(sg*.030,.240,-.020),(sg*.046,.150,-.012),(sg*.034,.075,.004),(sg*.026,.040,.010),(sg*.020,.004,.004)]; s.tube(bend(pts,10),np.interp(np.linspace(0,1,10),[0,.55,.70,.86,1],[.0100,.0080,.0120,.0200,.0030]),6,'club',rig=[(0,0,.40*(k/9)**1.5) for k in range(10)],chart='club',sm=.35)
    def spots(c,D):
        b=blobs(D,.046,(.10,.34),3,p=.85); c=mix(c,'#a8304e',.80*ss(-.0015,.0015,b)*ss(-.45,.0,D.a)); b=blobs(D,.021,(.12,.28),8,p=.6); return mix(c,'#c2476a',.65*ss(-.001,.001,b))
    def body(D): c=layers(D,['#fff0e6',(-.60,.14,'#ffd3c6'),(-.15,.16,'#f59a9c'),(.35,.16,'#e06c84'),(.80,.14,'#c44a70')],.06); c=spots(c,D); c=mix(c,'#ffe3d2',.8*ss(.418,.408,D.y)); return planes(strokes(c,D),D)
    def head(D): return planes(mix(mix('#ffc7ba','#e47a8c',ss(-.05,.05,D.z)),'#7fd0cc',.45*ss(.075,.03,np.hypot(D.y-.362,D.z-.010))*(np.abs(D.x)>.02)),D)
    def arm(D): c=mix('#e8808e','#ffc4b4',ss(.1,.9,D.a)); t=D.a*13; r=np.hypot(t-np.floor(t)-.5,(D.b-.5)*3.0); c=mix(c,'#fff4e8',.9*(1-ss(.26,.34,r))); c=mix(c,'#c04a68',.45*(1-ss(.0,.10,np.abs(r-.36)))); return planes(c,D)
    fins(s,body=body,head=head,lid=lambda D:planes(np.repeat(rgb('#f08a94')[None],len(D.y),0),D),arm=arm,club=arm,fin=finpaint('#d65c7a','#ffb3a8',rim='#ffe0d0',ray='#c44a70',rayw=.06),gums=flat('#6a2440',.5),eye=iris('#8fe0cf',rim='#5e1f3a',pupil=.54)); return s
# ================================================================ the legend
def marmalade():
    """the golden grandfather of the bay: whiskers, bushy brows, veils for fins and somebody's old lure in his lip"""
    s=Fish('marmalade'); s.body([(0,.022,-.046,-.020,.034),(.03,.058,-.082,-.036,.058),(.062,.084,-.106,-.026,.072),(.09,.106,-.124,-.026,.082),(.17,.148,-.158,-.022,.100),(.27,.176,-.178,-.004,.108),(.38,.170,-.170,.004,.102),(.50,.132,-.130,.008,.078),(.60,.086,-.082,.008,.048),(.68,.054,-.050,.006,.025),(.74,.052,-.048,.004,.011)],
        [0,.013,.034,.062,.105,.155,.215,.265,.33,.40,.47,.54,.60,.65,.70,.74],(.062,.014,1.0),(.215,.042,.016),lip=.0145,e=(.88,.88))
    s.eye(.128,.038,.035,lid=.58,tilt=.20,low=.34)
    s.tail([(.965,.215),(.985,.150),(.915,.070),(.880,.004),(.925,-.075),(1.0,-.160),(.975,-.230)],19,thick=.010,dip=.10,seg=4,bow=(.0,.012),rig=lambda a:(0,0,.30*a[0]**2*.3))
    s.crest(.215,.62,[(0,.060,.012),(.10,.150,.040),(.22,.168,.066),(.5,.112,.074),(.8,.090,.082),(1,.040,.070)],17,dip=.20,thick=.011,bow=(-.006,.004)); s.crest(.47,.61,[(0,.060,.02),(.25,.128,.060),(.6,.108,.085),(1,.040,.070)],8,low=True,chart='anal',dip=.20,thick=.009)
    s.pair(.238,-.064,[(.100,.060),(.176,.048),(.205,-.010),(.160,-.060),(.060,-.052)],10,.052,.75,.35,cup=.45,thick=.008); s.pair(.330,-.160,[(.100,.014),(.165,-.030),(.110,-.062),(.03,-.036)],7,.032,.45,.9,chart='pel',thick=.007,seg=2,flap=.6)
    for pts,r in (([(.030,.018,-.018),(.066,.012,-.044),(.088,.036,-.098),(.078,.072,-.140),(.092,.098,-.158)],.0085),([(.040,.050,-.036),(.074,.060,-.058),(.088,.088,-.092),(.084,.112,-.112)],.0065),([(.014,.006,-.068),(.020,.002,-.100),(.018,.020,-.138),(.026,.044,-.164)],.0062)): s.tube(bend(pts,9),np.linspace(1,.15,9)*r*1.15,6,'whisk',mirror=True,rig=[(0,.0 if r>.0064 else .8,k*.0055) for k in range(9)])
    for i,(y,z,h) in enumerate(((.084,.066,.040),(.096,.074,.050),(.110,.079,.056),(.125,.080,.058),(.140,.077,.056),(.155,.070,.048))): x=s.side(y,z); s.cone((x-.002,y,z),(.62,.95,.30-.16*i),.0165,h,5,'brow',turn=.6*i,sm=.25)
    # a souvenir from the one that nearly had him
    s.tube(bend([(-.078,.066,-.034),(-.090,.064,-.060),(-.092,.050,-.078),(-.084,.034,-.076),(-.080,.034,-.062)],9),[.0042]*7+[.0036,.0010],6,'metal'); s.ball((-.080,.068,-.022),.0150,8,'redbead',rows=5); s.tube(bend([(-.082,.074,-.012),(-.100,.100,.006),(-.118,.134,-.012),(-.122,.160,-.040)],7),[.0022]*7,4,'thread',rig=[(0,0,.01*k) for k in range(7)])
    def pat(c,D):
        n=.055*(vn(D.y*13,D.b*15,2)-.5)+.02*(vn(D.y*36,D.b*40,5)-.5); up=D.a+n*2
        for y,r,lo,col in ((.0,.074,-1.2,'#fff3da'),(.350,.070,.18,'#fff3da'),(.590,.055,.02,'#fff3da')): d=np.abs(D.y+n*.9-y)/r; c=mix(c,col,.96*ss(1.03,.97,d)*ss(lo-.03,lo+.03,up-.10*d))
        for y,r,lo in ((.165,.050,.52),(.475,.060,.30)): d=np.abs(D.y+n-y)/r; c=mix(c,'#d8431a',.88*ss(1.04,.96,d)*ss(lo-.03,lo+.03,up-.15*d))
        return c
    def f0(c,D): return pat(c,D)
    skin=coat(s,['#fff2cf',(-.55,.10,'#ffd878'),(-.10,.12,'#ffb52c'),(.35,.14,'#f7921a'),(.78,.12,'#e2700f')],None,.052,lambda D:1.,cheek=(.160,-.050,.065,'#ffd06a',.7),rim=.34,light=.55,var=.12)
    def body(D):
        c=layers(D,['#fff2cf',(-.55,.10,'#ffd878'),(-.10,.12,'#ffb52c'),(.35,.14,'#f7921a'),(.78,.12,'#e2700f')],.05); c=pat(c,D); b=ss(s.yg+.01,s.yg+.05,D.c)*ss(s.yend,s.yend-.05,D.c); c=scales(c,D,.052,b*ss(-1,-.7,D.a),.30,.10,.60)
        c=mix(c,'#ffd98a',.55*ss(.060,.015,np.hypot(D.y-.165,D.z+.050))); c=mix(c,'#b8560e',.75*line((D.z-.075)+.9*(D.y-.285),.006)*ss(.245,.255,D.y)*ss(.335,.325,D.y)); sd=ss(.86,.45,D.a)*ss(-.99,-.80,D.a); c=c*(1-.32*sd*np.where(D.c>s.yg+1e-5,np.exp(-np.maximum(0,D.c-s.yg)/.014),0))[:,None]; c=mix(c,'#fff0b8',.7*sd*ss(s.yg-.018,s.yg-.008,D.c)*(D.c<=s.yg+1e-5)); return planes(strokes(c,D),D)
    s.paint['body']=body; s.paint['lid']=lambda D:body(D)*1.03
    f=finpaint('#f08a18','#ffe08a',rim='#fff6d6',rimw=.05,mid='#ffb63a',ray='#d8650e'); fins(s,fin=f,tail=f,pec=f,lips=flat('#ffcf86'),whisk=lambda D:planes(mix('#ffd58a','#fff8e4',ss(.0,.6,D.a)),D),brow=lambda D:planes(mix('#ffe9bd','#fffdf4',ss(0,.6,D.a)),D),metal=flat('#7d6a66'),redbead=flat('#d23a2c'),thread=flat('#f4efe2'),eye=iris('#ffdf6e',rim='#8a3c0a',pupil=.50)); return s
def boot():
    """size 38, left foot, forty years under water"""
    s=Fish('boot'); n=16
    def ring(z,f,b,w,e=.75,pinch=0,cx=0,tilt=0):
        L=[]
        for i in range(n+1):
            a=2*math.pi*i/n; c,sn=math.cos(a),math.sin(a); y=(f+b)/2-(b-f)/2*math.copysign(abs(c)**e,c); x=w*math.copysign(abs(sn)**e,sn)*(1-pinch*ss(.35,.55,(y-f)/(b-f))*ss(.80,.62,(y-f)/(b-f))); L.append((x+cx+.012*(1-(y-f)/(b-f)),y,z+tilt*(y-(f+b)/2)))
        return np.array(L)
    def loft(R,part,sm=.25,cap=(0,0),chart=None,inw=False):
        m=n+1; P=np.concatenate(R); per=[np.r_[0,np.cumsum(np.linalg.norm(np.diff(r,axis=0),axis=1))] for r in R]; h=np.r_[0,np.cumsum([np.linalg.norm(b-a,axis=1).mean() for a,b in zip(R,R[1:])])]; W=max(p[-1] for p in per); Q=np.array([(p[k]*W/p[-1],hh) for p,hh in zip(per,h) for k in range(m)]); A=np.array([(k/n,hh,r[k][2]) for r,hh in zip(R,h) for k in range(m)]); C=[r[:-1].mean(0) for r in R]; mid=np.array(C)
        def out(c): i=np.argmin(np.abs(mid[:,2]-c[2])); v=c-mid[i]; v=v*[1,1,.0]+[0,0,1e-5]; return -v if inw else v
        s.patch(P,[(i*m+k,i*m+k+1,(i+1)*m+k+1,(i+1)*m+k) for i in range(len(R)-1) for k in range(n)],Q,A,part,out,chart=chart,g=part+str(len(s.F)),sm=sm,mirror=False)
        for w,r,d in ((cap[0],R[0],-1),(cap[1],R[-1],1)):
            if w: c=r[:-1].mean(0); s.patch(np.r_[r,[c]],[(k,k+1,m) for k in range(n)],np.r_[r[:,:2],[c[:2]]],np.r_[[(k/n,0,r[k][2]) for k in range(m)],[(0,0,c[2])]],part,lambda q,d=d:np.array([0,0,d]),chart=(chart or part)+'cap',g=part+'cap',sm=0,mirror=False)
    Z=-.52; loft([ring(Z+.050,.0,.80,.150,.66,.26),ring(Z+.085,-.012,.812,.158,.66,.24),ring(Z+.112,-.006,.806,.153,.66,.24)],'sole',.05,(1,1)); loft([ring(Z,.545,.815,.122,.60),ring(Z+.055,.540,.805,.130,.60)],'sole',.05,(1,1),'heel')
    U=[(Z+.105,.006,.794,.146,.70,.22),(Z+.165,.004,.790,.150,.74,.18),(Z+.225,.036,.786,.142,.80,.12),(Z+.285,.130,.782,.130,.86,.05),(Z+.345,.260,.780,.124,.88,0),(Z+.420,.362,.782,.122,.88,0),(Z+.520,.408,.786,.126,.88,0),(Z+.640,.414,.800,.134,.88,0),(Z+.760,.402,.818,.142,.88,0),(Z+.860,.392,.832,.146,.88,0)]
    loft([ring(*q) for q in U],'leather',.24); T=ring(Z+.860,.392,.832,.146,.88); O=ring(Z+.905,.368,.858,.166,.88,tilt=.04); O2=ring(Z+.800,.362,.868,.172,.88,tilt=.06); O3=ring(Z+.790,.386,.838,.150,.88,tilt=.06); I=ring(Z+.880,.412,.812,.128,.88); I2=ring(Z+.560,.420,.780,.118,.88); loft([O3,O2,O],'cuff',.10); loft([O,I],'cuff',.0,chart='rimtop') if 0 else None
    P=np.r_[O,I]; m=n+1; s.patch(P,[(k,k+1,m+k+1,m+k) for k in range(n)],np.r_[O[:,:2],I[:,:2]],[(0,0,p[2]) for p in P],'cuff',lambda c:np.array([0,0,1]),chart='rim',g='rim',sm=0,mirror=False); loft([I2,I],'inside',.1,(0,0),inw=True); c=I2[:-1].mean(0); s.patch(np.r_[I2,[c]],[(k,k+1,m) for k in range(n)],np.r_[I2[:,:2],[c[:2]]]*.3,[(0,0,0)]*(m+1),'inside',lambda q:np.array([0,0,1]),chart='floor',g='floor',sm=0,mirror=False)
    # laces, one end undone
    F=lambda z:float(np.interp(z,[q[0] for q in U],[q[1] for q in U]))
    zs=[Z+.330,Z+.420,Z+.510,Z+.600,Z+.690]
    for i,z in enumerate(zs):
        y=F(z); s.ball((.052,y+.020,z),.0135,6,'eyelet',mirror=True,rows=3); s.ball((-.052+.02,y+.020,z),.001,4,'eyelet',rows=2) if 0 else None
        if i<4: z2=zs[i+1]; y2=F(z2); s.tube([(.054,y+.016,z),(.0,min(y,y2)*.5+max(y,y2)*.5-.026,(z+z2)/2),(-.054,y2+.016,z2)],[.0105]*3,5,'lace',chart='lace'); s.tube([(-.054,y+.016,z),(.0,min(y,y2)*.5+max(y,y2)*.5-.014,(z+z2)/2),(.054,y2+.016,z2)],[.0105]*3,5,'lace',chart='lace')
    y=F(zs[-1]); s.tube([(.054,y+.012,zs[-1]),(.110,y-.040,zs[-1]-.020),(.150,y-.040,zs[-1]-.120),(.140,y-.070,zs[-1]-.220)],[.010,.010,.009,.007],5,'lace',chart='lace2',rig=[(0,0,k) for k in (0,.02,.06,.10)]); s.tube([(-.054,y+.012,zs[-1]),(-.090,y-.050,zs[-1]+.010),(-.080,y-.066,zs[-1]-.070)],[.010,.010,.008],5,'lace',chart='lace2')
    # what forty years leave behind: a starfish, barnacles, a mop of weed
    st=np.array([-.112,.600,Z+.520]); no=unit([-1,.05,.12]); a1=unit(np.cross(no,[0,1,0])); a2=np.cross(no,a1); k=10; P=[st+no*.030]+[st+no*(.010 if i%2==0 else .008)+(a1*math.cos(2*math.pi*i/k+.3)+a2*math.sin(2*math.pi*i/k+.3))*(.088 if i%2==0 else .034) for i in range(k)]; s.patch(P,[(0,1+i,1+(i+1)%k) for i in range(k)],[(0,0)]+[(.088*math.cos(2*math.pi*i/k) if i%2==0 else .034*math.cos(2*math.pi*i/k),.088*math.sin(2*math.pi*i/k) if i%2==0 else .034*math.sin(2*math.pi*i/k)) for i in range(k)],[(1,0,0)]+[(0,i%2,0) for i in range(k)],'star',lambda c:no,g='star',sm=0,mirror=False)
    for y,z,r,sd in ((.235,Z+.190,.034,1),(.300,Z+.150,.026,1),(.190,Z+.130,.022,1),(.700,Z+.240,.030,-1),(.640,Z+.200,.022,-1),(.120,Z+.205,.026,-1),(.180,Z+.160,.020,-1)):
        u=[float(np.interp(z,[q[0] for q in U],[q[j] for q in U])) for j in range(6)]; g=(y-u[1])/(u[2]-u[1]); x=u[3]*(1-abs(2*g-1)**(2/u[4]))**(u[4]/2)*(1-u[5]*ss(.35,.55,g)*ss(.80,.62,g)); c=np.array([sd*x*.93+.012*(1-g),y,z]); d=unit([sd,0,.30]); t=unit(np.cross(d,[0,1,0])); b=np.cross(d,t); q=6; P=[c+(t*math.cos(a)+b*math.sin(a))*r for a in np.arange(q)*2*math.pi/q]+[c+d*r*.95+(t*math.cos(a)+b*math.sin(a))*r*.45 for a in np.arange(q)*2*math.pi/q]+[c+d*r*.45]; s.patch(P,[(i,(i+1)%q,q+(i+1)%q,q+i) for i in range(q)]+[(q+i,q+(i+1)%q,2*q) for i in range(q)],np.array([(math.cos(a)*r,math.sin(a)*r) for a in np.arange(q)*2*math.pi/q]+[(math.cos(a)*r*.5,math.sin(a)*r*.5) for a in np.arange(q)*2*math.pi/q]+[(0,0)]),[(0,0,0)]*q+[(1,0,0)]*q+[(2,0,0)],'barn',lambda e,c=c,d=d:(e-c)+d*r*.12,g='barn'+str(y),sm=0,mirror=False)
    for (x,y,z),(dx,dy),L,w,ph in (((-.060,.390,Z+.915),(-.30,-.75),.42,.034,.3),((.030,.372,Z+.910),(.10,-1),.30,.028,1.7),((-.140,.520,Z+.915),(-1,-.1),.56,.036,2.4),((.110,.800,Z+.905),(.55,.7),.36,.030,.9)):
        d=unit([dx,dy,0]); t=unit(np.cross(d,[0,0,1])); m=7; P=[];Q=[];A=[];G=[]
        for i in range(m):
            u=i/(m-1); o=.018+.040*math.sin(min(1,u*2.2)*math.pi/2); q=np.array([x,y,z])+d*(o-.05*(u<.01))+np.array([0,0,.018-L*max(0,u-.10)])+t*.020*math.sin(u*7+ph); ww=w*(1-.75*u**2)*(1+.22*math.sin(u*16+ph))
            for sd in (-1,0,1): P.append(q+t*ww*sd+d*(.006 if sd==0 else 0)); Q.append((u*L,ww*sd)); A.append((u,sd,ph)); G.append((0,0,.16*u*u))
        f=[(i*3+j,i*3+j+1,i*3+j+4,i*3+j+3) for i in range(m-1) for j in range(2)]; s.patch(P,f,Q,A,'weed',lambda c,d=d:d,chart='weed%.1f'%ph,g='wa%.1f'%ph,sm=.1,mirror=False,rig=G); s.patch(P,f,Q,A,'weed',lambda c,d=d:-d,chart='weed%.1f'%ph,g='wb%.1f'%ph,sm=.1,mirror=False,rig=G,dup=True)
    def leather(D):
        c=mix('#6d4630','#a06b42',ss(Z+.10,Z+.80,D.z)); n=vn(D.y*9,D.z*9+D.x*7,3)*.6+vn(D.y*24,D.z*24+D.x*20,5)*.4; c=mix(c,'#4d3226',.55*ss(.55,.68,n)); c=mix(c,'#c08a56',.55*ss(.38,.26,n)); toe=ss(.262,.250,D.y+.35*(D.z-Z-.20)); c=mix(c,'#5a382a',.55*toe); c=mix(c,'#e6c48e',.9*line(D.y+.35*(D.z-Z-.20)-.270,.007)*(np.mod(D.x*46,1)<.62)); c=mix(c,'#e6c48e',.9*line(D.y-.655-.10*(D.z-Z-.3),.007)*(np.mod(D.z*30,1)<.62)*(D.z>Z+.13)*(D.z<Z+.77)); c=mix(c,'#5d7a4a',.75*ss(.50,.62,vn(D.y*13,D.x*13,8))*ss(Z+.24,Z+.12,D.z)); tg=ss(.066,.060,np.abs(D.x))*ss(.56,.54,D.y)*(D.z>Z+.30); c=mix(c,'#54362a',.8*tg); return planes(c,D,1.2)
    def sole(D): c=np.repeat(rgb('#3a2f34')[None],len(D.y),0); c=mix(c,'#d9b98a',.9*line(D.z-Z-.100,.012)*(np.mod((D.y+D.x)*24,1)<.6)); c=mix(c,'#5f7d4e',.7*ss(.55,.68,vn(D.y*11,D.x*11+D.z*9,2))); return planes(c,D,1.2)
    def weed(D): c=mix('#5f9a48','#2f7a5a',ss(0,1,D.a)); c=mix(c,'#a9cf62',.8*(1-ss(.10,.20,np.abs(D.b)))); return planes(c,D,1.3)
    fins(s,leather=leather,sole=sole,cuff=lambda D:planes(mix('#b98656','#8f5f3c',ss(.45,.65,vn(D.y*14,D.z*14+D.x*9,1))),D,1.2),inside=flat('#33232a'),lace=lambda D:planes(mix('#f0dcae','#c9a878',ss(.4,.6,np.mod(D.a*9,1))),D),eyelet=flat('#d9a94c'),star=lambda D:planes(mix(mix('#f2643a','#ffb45c',ss(.3,1,D.a)),'#fff0c8',.9*(1-ss(.10,.16,np.abs(np.mod(D.a*5,1)-.5)))*(D.b<.5)),D,1.2),barn=lambda D:planes(mix(mix('#c9b9a4','#fff5e2',ss(0,1,D.a)),'#4a3a44',ss(1.05,1.3,D.a)),D,1.2),weed=weed); return s
# ================================================================ the second shoal: pier and shallows
def wing(s,at,ex,ey,root,tip,part,cup=.0,flap=1.,mirror=True,**k):
    """fin spread out from a point: ex reaches outwards, ey runs along the root"""
    at,ex=np.asarray(at,float),unit(ex); ey=unit(np.asarray(ey,float)-ex*np.dot(ey,ex)); nn=np.cross(ex,ey); R=max(abs(np.asarray(tip,float)[:,0]))
    s.fin(root,tip,part,place=lambda q,h:at+ex*q[0]+ey*q[1]+nn*(h-cup*q[0]**2/R),mirror=mirror,rig=(lambda a:(flap*a[0]*R,0,0)) if mirror else None,**k)
def loft(s,o,d,u,k,R,part,rig=None,m=8,chart=None,sm=.16):
    """skin over ribs (place along d, height along u, half width, half height), all times k: claws, hoods"""
    w=np.cross(d,u); o=np.asarray(o,float); ang=np.arange(m+1)*2*math.pi/m; Q=[]; T=[]; A=[]
    for l,h,a,b in R:
        for i,t in enumerate(ang): Q.append(o+d*l*k+u*(h+b*math.sin(t))*k+w*a*math.cos(t)*k); T.append((l*k,.22*k*i/m)); A.append((l,math.sin(t),b))
    cs=[o+d*l*k+u*h*k for l,h,a,b in R]
    def out(c): q=min(range(len(cs)-1),key=lambda j:np.linalg.norm((cs[j]+cs[j+1])/2-c)); e=unit(cs[q+1]-cs[q]); v=c-cs[q]; return v-e*np.dot(v,e)
    s.patch(Q,[(j*(m+1)+i,j*(m+1)+i+1,(j+1)*(m+1)+i+1,(j+1)*(m+1)+i) for j in range(len(R)-1) for i in range(m)],T,A,part,out,chart=chart or part,g=part+str(len(s.F)),sm=sm,mirror=False,rig=None if rig is None else np.repeat(np.array([rig(l) for l,*_ in R]),m+1,0))
def nose(s,h=.004):
    """close the very front of a body without a mouth of its own"""
    y=s.y0; t,b,w=float(s.top(y)),float(s.bot(y)),float(s.wid(y)); m=float(s.mid(y)); P=[]
    for k in range(8): sn=math.sin(ANG[k]); P.append((w*max(0,sn)**(s.e[0] if k<=MID else s.e[1]),y,m+((t-m) if k<=MID else (m-b))*math.cos(ANG[k])))
    s.patch(P+[(0,y-h,m)],[(i,i+1,8) for i in range(7)],[(.3*p[0],p[2]) for p in P]+[(0,m)],[(1-k/3.5,0,y) for k in range(8)]+[(0,0,y)],'body',lambda c:np.array([0,-1,0]),chart='nose',sm=.3)
def skinfin(root,tip,rim=None,rimw=.05,mark=None):
    """fleshy fin without rays (sharks, old bones)"""
    def f(D):
        u=D.a+.10*(vn(D.c*1.1,D.a*3,7)-.5); c=mix(root,tip,ss(.05,.95,u))*(1+.08*(vn(D.c*2.2,D.a*5,3)-.5))[:,None]
        if mark: c=mark(c,D)
        if rim: c=mix(c,rim,ss(1-rimw-.02,1-rimw+.02,D.a+.03*(vn(D.c*2,1,9)-.5)))
        return planes(c,D,.8)
    return f
def bream():
    """silver tailcoat, golden eyebrow"""
    s=Fish('bream'); s.body([(0,.018,-.040,-.020,.026),(.028,.056,-.068,-.036,.046),(.064,.110,-.092,-.030,.062),(.13,.182,-.134,-.026,.078),(.23,.226,-.170,-.006,.088),(.35,.222,-.178,.004,.084),(.49,.170,-.146,.010,.064),(.62,.100,-.088,.008,.038),(.715,.052,-.046,.004,.019),(.785,.050,-.044,.004,.009)],
        [0,.013,.036,.064,.105,.155,.215,.27,.34,.42,.51,.60,.675,.73,.785],(.064,.010,1.0),(.215,.042,.014),lip=.0115)
    s.eye(.132,.060,.041,lid=.24,tilt=.20,low=.14); s.tail([(1.0,.168),(.955,.092),(.905,0),(.950,-.088),(.990,-.160)],13,thick=.008,dip=.05,seg=2)
    s.crest(.215,.655,[(0,.030,.004),(.12,.082,.016),(.28,.092,.026),(.55,.066,.030),(.72,.062,.036),(.88,.056,.045),(1,.022,.045)],17,dip=.24,thick=.009); s.crest(.49,.645,[(0,.050,.01),(.2,.068,.025),(.7,.050,.04),(1,.018,.04)],8,low=True,chart='anal',dip=.18)
    s.pair(.240,-.058,[(.120,.040),(.215,.026),(.165,-.008),(.085,-.026),(.035,-.030)],8,.040,.55,.12,thick=.005); s.pair(.285,-.160,[(.085,.020),(.110,-.002),(.070,-.028),(.03,-.022)],6,.026,.45,.8,chart='pel',thick=.005,seg=2,flap=.5)
    def pat(c,D):
        for i in range(-4,9): c=mix(c,'#6f8796',.42*line(D.b-(i*.024+.012)-.002*np.sin(D.y*30+i),.0042,.0012)*ss(.25,.30,D.y)*ss(.74,.62,D.y))
        u=.034*ss(.070,.118,D.z); g=D.y-.088-.66*(D.z-.125); m=ss(.074,.080,D.z)*ss(.198,.186,D.y); c=mix(c,'#4e5d76',.55*ss(u+.012,u+.006,np.abs(g-.002))*m); c=mix(c,'#ffc62e',.98*ss(u+.0015,u-.0015,np.abs(g))*m)
        q=np.hypot((D.y-.236)*1.0,(D.z-.066)*.62); c=mix(c,'#f0883c',.75*ss(.034,.027,np.hypot(D.y-.204,(D.z-.016)*.62))); return mix(c,'#232c42',.94*ss(.031,.026,q))
    coat(s,['#fffcf4',(-.55,.12,'#f2f7f6'),(-.15,.14,'#dcebf0'),(.25,.12,'#b0cbd9'),(.60,.12,'#7b9cb6'),(.88,.10,'#4d6c92')],pat,.040,cheek=(.165,-.045,.055,'#ffd98a',.75),rim=.24,light=.35,edge=.26)
    f=finpaint('#7d93a4','#c3cfd2',rim='#5a6b80',rimw=.07); fins(s,fin=f,tail=finpaint('#71879b','#a7b7c0',rim='#2f3a52',rimw=.12),pec=finpaint('#a9b7bd','#e6e6da'),lips=flat('#e8dcc8'),eye=iris('#f2c64e',rim='#2a3044',pupil=.55)); return s
def salmon():
    """homeward bound: hooked jaw, rosy flanks, freckles"""
    s=Fish('salmon'); s.body([(0,.012,-.026,-.008,.018),(.03,.034,-.052,-.020,.036),(.08,.060,-.074,-.024,.052),(.125,.078,-.088,-.028,.062),(.20,.100,-.108,-.010,.076),(.33,.122,-.128,0,.084),(.47,.116,-.118,.002,.074),(.62,.082,-.082,.004,.050),(.74,.050,-.050,.004,.028),(.835,.046,-.044,.002,.010)],
        [0,.013,.040,.082,.125,.165,.205,.25,.31,.39,.48,.58,.68,.76,.835],(.125,.013,1.05),(.205,.034,.010),lip=.0080)
    s.eye(.108,.022,.026,lid=.40,tilt=-.16,low=.10); s.cone((.0,-.012,-.030),(0,-.30,1),.014,.036,5,'kype',mirror=False,sm=.4,rig=(0,1,0)); s.cone((.0,.004,-.012),(0,-.55,-1),.012,.018,5,'kype',mirror=False,sm=.4)
    s.tail([(1.0,.132),(.978,.070),(.958,0),(.978,-.070),(1.0,-.132)],13,thick=.009,dip=.04,seg=2)
    s.crest(.40,.535,[(0,.086,.02),(.2,.098,.034),(.65,.058,.045),(1,.018,.045)],9,dip=.12); s.fin([(.690,.052),(.705,.050),(.720,.046)],[(.722,.082),(.742,.084),(.744,.072)],'adi','adi',thick=.007,seg=2,dip=0,fold=.8); s.crest(.60,.705,[(0,.070,.02),(.25,.078,.032),(1,.016,.045)],8,low=True,chart='anal',dip=.10)
    s.pair(.228,-.062,[(.085,.030),(.125,.012),(.095,-.022),(.045,-.030)],7,.036,.55,.35,thick=.006,seg=2); s.pair(.470,-.104,[(.065,.016),(.082,-.004),(.05,-.022)],5,.022,.45,.8,chart='pel',thick=.005,seg=2,flap=.4)
    def pat(c,D):
        c=mix(c,'#d9576a',.62*ss(.30,.0,np.abs(D.a+.02+.05*np.sin(D.y*14)))*ss(.16,.34,D.y)*ss(.86,.70,D.y)); b=blobs(D,.034,(.13,.26),3,p=.62); c=mix(c,'#24313f',.90*ss(-.001,.001,b)*ss(.16,.34,D.a)*ss(.05,.09,D.y)); b=blobs(D,.040,(.10,.18),11,p=.4); return mix(c,'#b03a50',.75*ss(-.001,.001,b)*ss(.35,.20,np.abs(D.a))*ss(.23,.3,D.y))
    coat(s,['#fff8ea',(-.50,.12,'#f2ebe0'),(-.12,.14,'#cfd9da'),(.22,.10,'#8fabb0'),(.52,.10,'#56808c'),(.82,.10,'#38606f')],pat,.026,cheek=(.165,-.030,.05,'#f2b08e',.6),rim=.20,light=.30,wob=.04)
    f=finpaint('#5b7c88','#a9babb',rim='#3d5966',rimw=.07); fins(s,fin=f,adi=skinfin('#56808c','#8fabb0'),kype=flat('#d9c2a6'),tail=finpaint('#4d6f7e','#7f9aa3',rim='#33505f',rimw=.08),pec=finpaint('#7f979c','#d6d0c2'),lips=flat('#b9a793'),eye=iris('#eac46a',pupil=.55)); return s
def garfish():
    """all beak, green to the bone"""
    s=Fish('garfish'); s.body([(.215,.016,-.018,-.003,.015),(.24,.026,-.029,-.006,.023),(.275,.038,-.040,-.006,.032),(.33,.046,-.048,-.002,.038),(.45,.050,-.053,0,.041),(.60,.047,-.050,0,.036),(.72,.038,-.041,0,.026),(.82,.022,-.024,0,.014),(.89,.020,-.020,0,.006)],
        [.215,.222,.234,.250,.268,.290,.315,.345,.40,.47,.55,.63,.71,.78,.84,.89],(.250,.006,1.02),(.315,.020,.006),lip=.0045)
    s.eye(.268,.014,.021,lid=.22,tilt=.05,low=.10)
    for up in (1,0):
        pts=[(0,.236,.003 if up else -.012),(0,.180,.006 if up else -.013),(0,.100,.011 if up else -.010),(0,.018 if up else .0,.016 if up else -.004)]; s.tube(bend(pts,7),np.linspace(.0165 if up else .0145,.0028,7),7,'beak',sm=.3,rig=[(0,0 if up else .55+.45*k/6,0) for k in range(7)],chart='beak%d'%up,flat=.86)
        for i in range(6): y=.045+i*.030; z=float(np.interp(y,[.0,.1,.18,.236],[.016,.011,.006,.003] if up else [-.004,-.010,-.013,-.012])); r=float(np.interp(y,[.0,.236],[.0028,.0165 if up else .0145])); s.cone((r*.55,y,z+(-r*.6 if up else r*.6)),(.10,.15,-1 if up else 1),.0030,.0075,3,'tooth',rig=(0,0 if up else .9,0))
    s.tail([(1.0,.098),(.965,.050),(.938,0),(.960,-.058),(.992,-.118)],12,thick=.006,dip=.03,seg=2)
    s.crest(.655,.835,[(0,.062,.02),(.12,.082,.036),(.35,.040,.036),(1,.012,.03)],13,dip=.12,thick=.005,seg=2); s.crest(.640,.835,[(0,.064,.02),(.12,.086,.036),(.35,.042,.036),(1,.012,.03)],13,low=True,chart='anal',dip=.12,thick=.005,seg=2)
    s.pair(.345,-.004,[(.050,.024),(.082,.014),(.062,-.008),(.026,-.018)],6,.026,.6,.2,thick=.004,seg=2); s.pair(.610,-.040,[(.036,.010),(.048,-.004),(.026,-.012)],4,.014,.45,.9,chart='pel',thick=.003,seg=1,flap=.4)
    def pat(c,D): c=mix(c,'#c7fbe0',.70*line(D.b-.012,.0075,.002)*ss(.32,.36,D.y)*ss(.88,.8,D.y)); return mix(c,'#0f6b66',.45*ss(.60,.66,vn(D.y*30,D.b*40,3))*ss(.35,.5,D.a))
    coat(s,['#fffaf0',(-.45,.12,'#eef3ee'),(-.02,.10,'#c4e6de'),(.24,.07,'#4fc4a4'),(.50,.08,'#1f9a86'),(.84,.10,'#137370')],pat,.016,lambda D:ss(.4,.1,D.a),cheek=(.292,-.018,.03,'#ffd9a8',.6),rim=.14,light=.28,wob=.03)
    f=finpaint('#2f9d8c','#a5dcc4',rim='#156a68',rimw=.08); fins(s,fin=f,tail=finpaint('#1f8a80','#6cc2ac',rim='#125a5c',rimw=.10),pec=finpaint('#5cb8a2','#d3efdc'),lips=flat('#9fcfbd'),tooth=flat('#fffbea'),beak=lambda D:planes(mix(mix('#4fb8a0','#187a74',ss(.0,.9,D.a)),'#eef3e2',.75*ss(.0,-.01,D.z-(.004+.03*(.2-D.y)*.3))*ss(.95,.6,D.a)),D),eye=iris('#f0e08a',rim='#0f4c4c',pupil=.54)); return s
def gurnard():
    """walks on its fingers, flies with its fins, grumbles all day"""
    s=Fish('gurnard'); s.body([(0,.012,-.044,-.026,.030),(.025,.040,-.064,-.040,.052),(.07,.084,-.082,-.048,.070),(.105,.112,-.090,-.050,.080),(.17,.142,-.102,-.020,.092),(.26,.142,-.108,-.004,.090),(.38,.112,-.094,0,.070),(.52,.076,-.070,.002,.048),(.66,.048,-.046,.002,.029),(.77,.032,-.030,.002,.015),(.835,.032,-.030,.002,.007)],
        [0,.012,.036,.070,.105,.150,.200,.245,.30,.37,.46,.56,.66,.75,.835],(.105,.012,1.0),(.245,.034,.014),lip=.0085,e=(.62,.80))
    s.eye(.130,.092,.034,lid=.50,tilt=-.28,low=.10,out=.2); s.tail([(.985,.092),(.968,.045),(.958,0),(.968,-.045),(.985,-.092)],11,thick=.008,dip=.08,seg=2)
    s.crest(.265,.395,[(0,.080,.010),(.15,.128,.030),(.45,.104,.046),(1,.016,.045)],8,dip=.36,thick=.009); s.crest(.425,.755,[(0,.062,.02),(.12,.074,.03),(.8,.046,.034),(1,.020,.035)],15,chart='dor2',dip=.16,thick=.007,seg=2); s.crest(.430,.755,[(0,.044,.015),(.12,.058,.025),(.8,.040,.034),(1,.018,.035)],15,low=True,chart='anal',dip=.16,thick=.007,seg=2)
    # the famous wings, held half open
    n=13; a=np.radians(np.linspace(62,-58,n)); R=.30*(1-.16*np.abs(np.linspace(-1,1,n))**2.2); root=[(0,q) for q in np.linspace(-.040,.040,n)]; tip=[(r*math.cos(t),-r*math.sin(t)*.92) for r,t in zip(R,a)]; wing(s,(s.side(.262,-.012)-.010,.262,-.012),(.60,.74,.06),(-.55,.30,.78),root,tip,'wing',cup=.22,flap=.55,thick=.008,seg=4,dip=.05)
    s.pair(.230,-.092,[(.085,.018),(.115,-.006),(.070,-.028)],5,.024,.75,.55,chart='pel',thick=.006,seg=2,flap=.4)
    for i,(dy,dx) in enumerate(((-.060,.050),(-.028,.070),(.010,.080))): p=(s.side(.215+.014*i,-.080)-.008,.215+.014*i,-.080); s.tube(bend([p,(p[0]+dx*.55,p[1]+dy*.5,-.112),(p[0]+dx*.8,p[1]+dy*.9,-.150),(p[0]+dx,p[1]+dy*1.25,-.185)],7),np.linspace(.0085,.0034,7),5,'finger',mirror=True,rig=[(0,0,.006*k) for k in range(7)],chart='finger')
    for p,d,r,h in (((.030,.004,.004),(.25,-1,.10),.013,.030),((.056,.165,.128),(.35,.8,.55),.014,.034),((.090,.236,.030),(.55,1,.25),.015,.046),((.086,.240,-.012),(.55,1,-.05),.013,.032)): s.cone(p,d,r,h,4,'spike',turn=.78)
    for i in range(12): y=.44+i*.027; s.cone((s.side(y,.004)-.002,y,.004),(1,.75,.1),.0095,.012,4,'spike',turn=.78)
    def pat(c,D):
        n=vn(D.y*13,D.b*16,3); c=mix(c,'#a92c30',.60*ss(.58,.66,n)*ss(.05,.3,D.a)); c=mix(c,'#ffc59a',.55*ss(.36,.28,n)*ss(-.1,.2,D.a)); r=np.abs(np.mod((D.y+.6*D.z)*34,1)-.5); return mix(c,'#fff0d6',.28*(1-ss(.05,.12,r))*ss(.225,.20,D.y)*ss(.05,.10,D.y)*ss(.0,.3,D.a))
    coat(s,['#fff3e2',(-.45,.10,'#ffdcc0'),(-.12,.10,'#f7a07a'),(.18,.10,'#e96a48'),(.55,.12,'#d24a38'),(.86,.10,'#b03632')],pat,cheek=(.175,-.040,.06,'#ff9a78',.7),edge=.24)
    def eyes(c,D):
        d=np.hypot((D.c-np.floor(D.c)-.5)*.55,(D.a*4.2-np.floor(D.a*4.2)-.5)); return mix(c,'#9fe6f0',.95*(1-ss(.17,.23,d))*ss(.30,.36,D.a)*ss(.86,.80,D.a))
    f=finpaint('#d24a38','#ffac80',rim='#ffe0bd',rimw=.06); fins(s,fin=f,tail=finpaint('#c43f36','#f58a62',rim='#8d2a34',rimw=.10),pel=f,pec=f,wing=finpaint('#d8583c','#1f4f9c',mid='#7a4a7c',rim='#48aee0',rimw=.075,mark=eyes,ray='#c04438'),finger=lambda D:planes(mix('#e8704e','#ffd6ae',ss(.1,.9,D.a)),D),spike=lambda D:planes(mix('#e07a56','#fff1da',ss(0,.7,D.a)),D),lips=flat('#ffb692'),eye=iris('#7fd6d0',rim='#6a1f2a',pupil=.50)); return s
def lumpfish():
    """a knobbly little buoy that swallowed another buoy"""
    s=Fish('lumpfish'); s.body([(0,.036,-.046,-.004,.046),(.028,.088,-.096,-.012,.088),(.08,.158,-.154,-.012,.132),(.17,.226,-.196,-.006,.166),(.29,.282,-.214,0,.176),(.42,.276,-.206,0,.158),(.55,.212,-.168,.002,.120),(.67,.128,-.108,.004,.070),(.765,.074,-.064,.004,.032),(.82,.068,-.058,.004,.014)],
        [0,.012,.030,.066,.115,.17,.235,.30,.37,.44,.51,.58,.65,.71,.765,.82],(.066,.022,1.0),(.235,.0,.0),e=(.90,.92),lip=.0150)
    s.eye(.130,.072,.058,lid=.34,tilt=.20,low=.22,bulge=.72,out=.25); s.tail([(.955,.105),(.988,.055),(1.0,0),(.988,-.050),(.955,-.098)],9,thick=.012,dip=.16,seg=2)
    s.crest(.565,.715,[(0,.070,.03),(.35,.100,.055),(1,.044,.070)],8,dip=.16,thick=.011,chart='dor2'); s.crest(.575,.715,[(0,.056,.03),(.35,.086,.055),(1,.036,.070)],8,low=True,chart='anal',dip=.16,thick=.011); s.pair(.285,-.040,[(.055,.085),(.120,.082),(.150,.015),(.125,-.050),(.050,-.075)],10,.100,1.0,.05,cup=.5,thick=.010)
    s.ball((0,.240,-.196),.082,12,'disc',sq=(1,1.08,.34),sm=.4); s.ball((0,.240,-.212),.052,12,'cup',sq=(1,1.08,.30),sm=.3)
    def at(y,k):
        a=(1-k)*math.pi/2; t,b,w=float(s.top(y)),float(s.bot(y)),float(s.wid(y)); return np.array([w*max(0,math.sin(a))**.9,y,(t if k>0 else -b)*math.cos(a)])
    for k,y0,y1,n,r in ((1,.20,.545,7,.030),(.56,.225,.70,8,.026),(.04,.28,.74,8,.024),(-.52,.26,.70,8,.025)):
        for i in range(n):
            y=y0+(y1-y0)*i/(n-1); q=1-.45*abs(2*i/(n-1)-1)**2; p=at(y,k); d=s.normal(y,p[2]*.985) if k<1 else np.array([0,-.35+.7*(y-.2)/.35,1]); s.cone(p-unit(d)*.006,unit(d)+np.array([0,.28,0]),r*q,r*q*1.25,5,'knob',mirror=k<1,sm=.35,turn=.3*i)
    r=random.Random(5)
    for y,k in ((.205,.30),(.33,.30),(.42,.28),(.52,.30),(.60,.28),(.33,-.24),(.43,-.24),(.53,-.22),(.62,-.24),(.24,.80),(.34,.79),(.44,.80),(.54,.80)): p=at(y,k); d=s.normal(y,p[2]*.985); s.cone(p-d*.004,d,.013,.012,5,'knob',sm=.35,turn=y*30)
    def pat(c,D): b=blobs(D,.080,(.16,.36),4,p=.8); c=mix(c,'#2f7f8e',.55*ss(-.004,.004,b)*ss(-.15,.15,D.a)); b=blobs(D,.030,(.10,.20),9,p=.55); return mix(c,'#c9f0dc',.60*ss(-.0015,.0015,b)*ss(-.3,.0,D.a))
    coat(s,['#ffd9cf',(-.55,.14,'#ffbfae'),(-.22,.14,'#a9d8c4'),(.12,.16,'#63b8b0'),(.55,.14,'#3f97a0'),(.86,.10,'#2f7f90')],pat,cheek=(.165,-.035,.07,'#ff9f98',.75),edge=0)
    f=finpaint('#46a0a4','#b4e4cc',rim='#e4f7e0',rimw=.06); fins(s,fin=f,tail=f,pec=finpaint('#59b0ac','#ffd0c0',rim='#fff0e0'),lips=flat('#ffb4a6'),disc=flat('#ff9f94'),cup=flat('#d9706e'),knob=lambda D:planes(mix('#4ea6a8','#f4ffe8',ss(.05,.8,D.a)),D),eye=iris('#ffc85a',rim='#1f4f5c',pupil=.52)); return s
def crab():
    """walks sideways, thinks sideways. Its face looks at the angler, so it is built facing front and turned at the end"""
    s=Fish('crab'); rim=np.array([(0,-.168),(.050,-.178),(.105,-.170),(.160,-.148),(.212,-.112),(.258,-.066),(.288,-.010),(.284,.046),(.248,.100),(.190,.142),(.110,.166),(0,.172)]); n=len(rim); C=np.array([0,-.005])
    def ring(k,z,wob=0): return [np.r_[C+(p-C)*(k+(wob if 0<i<9 and i%2 else 0)),z] for i,p in enumerate(rim)]
    top=[ring(.0,.128),ring(.34,.122),ring(.66,.098),ring(.90,.052),ring(1.0,.016,-.030),ring(1.02,-.004,-.030)]; bot=[ring(1.02,-.004,-.030),ring(.92,-.026),ring(.62,-.052),ring(0,-.056)]
    for R,sg,ch in ((top,1,'shell'),(bot,-1,'under')):
        P=np.array([p for r in R for p in r]); s.patch(P,[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(R)-1) for i in range(n-1)],P[:,:2],[(j/(len(R)-1),i/(n-1),0) for j in range(len(R)) for i in range(n)],ch,lambda c,sg=sg:np.array([c[0]*.9,c[1]*.9,sg*.25]),g='shell',sm=.22)
    for i,(y0,ya,yb,yc,L) in enumerate(((-.060,-.110,-.120,-.135,.93),(.000,-.010,-.005,-.010,1.),(.055,.085,.105,.125,.97),(.105,.170,.215,.250,.82))):
        pts=[(.20,y0,-.018),(.20+.170*L,ya,.050),(.20+.265*L,yb,-.018),(.20+.300*L,yc,-.120)]; J=[pts[0],[.5*(a+b) for a,b in zip(pts[0],pts[1])],pts[1],[.12*a+.88*b for a,b in zip(pts[2],pts[1])],[.5*(a+b) for a,b in zip(pts[1],pts[2])],pts[2],[.5*(a+b) for a,b in zip(pts[2],pts[3])],pts[3]]
        s.tube(J,[.026,.031,.026,.020,.025,.018,.015,.002],6,'leg',mirror=True,rig=[(0,0,.0025*k) for k in range(8)],chart='leg',sm=.15)
    def claw(P,size,up,sg,snap):
        """arm to the wrist P[2], palm along P[3]-P[2]"""
        P=[np.array(p,float)*[sg,1,1] for p in P]; s.tube([P[0],(P[0]+P[1])/2,P[1],P[1]*.8+P[2]*.2,P[2]],[.026,.034,.028,.030,.024],6,'leg',chart='arm',sm=.15); d=unit(P[3]-P[2]); u=unit(np.array(up,float)*[sg,1,1]-d*np.dot(np.array(up,float)*[sg,1,1],d)); w=np.cross(d,u); k=size
        shape=lambda R,part,rig=None:loft(s,P[2],d,u,k,R,part,rig)
        shape([(-.02,0,.016,.016),(.03,.004,.040,.050),(.11,.010,.054,.078),(.19,.012,.048,.080),(.235,.012,.034,.066)],'palm'); shape([(.205,.044,.026,.034),(.27,.058,.022,.030),(.33,.050,.015,.021),(.375,.022,.004,.005)],'pinch'); shape([(.205,-.036,.024,.030),(.265,-.050,.020,.026),(.32,-.040,.013,.018),(.355,-.012,.004,.005)],'pinch',lambda l:(0,snap*ss(.20,.34,l),0))
    claw([(.17,-.115,-.010),(.285,-.215,.000),(.255,-.290,.030),(.02,-.330,.045)],.70,(0,-.05,1),-1,.40); claw([(.18,-.105,-.010),(.300,-.190,.050),(.345,-.215,.125),(.395,-.235,.300)],.78,(-1,-.1,.1),1,0)
    x=.050; s.tube([(x,-.150,.010),(x*1.08,-.176,.045),(x*1.12,-.186,.072)],[.018,.014,.016],6,'leg',mirror=True,chart='stalk'); s.eye(0,0,.030,lid=.20,tilt=-.10,low=.12,bulge=.9,at=((x*1.12,-.186,.098),(.12,-1,.06),True,(-1,0,0)),sink=0,n=10,socket=0); s.ball((x*1.12,-.172,.098),.031,8,'leg',mirror=True,sq=(1,.80,1),rows=5)
    for x,z in ((.020,-.022),(.052,-.018)): s.tube([(x,-.150,.000),(x*.9,-.176,z+.002),(x*.6,-.172,z-.022)],[.013,.014,.007],5,'under',mirror=True,chart='mouthpart')
    s.tube([(.026,-.168,.018),(.046,-.225,.040),(.080,-.262,.036)],[.004,.003,.0015],4,'leg',mirror=True,chart='feeler',rig=[(0,0,.0),(0,0,.01),(0,0,.03)])
    V=np.asarray(s.V); k=1/(V[:,0].max()-V[:,0].min()); xm=V[:,0].max(); s.V=[(y*k,(xm-x)*k,z*k) for x,y,z in V]; s.kk=k; s.xm=xm
    for f in s.F: x,y,z=f['n']; f['n']=np.array([y,-x,z])
    def shell(D):
        r=D.a; c=mix('#e2793f','#c9532f',ss(.10,.75,r+.10*(vn(D.x*9,D.y*9,3)-.5))); c=mix(c,'#f6b070',.85*ss(.80,.90,r)); n=vn(D.x*16,D.y*16,5)*.6+vn(D.x*40,D.y*40,2)*.4; c=mix(c,'#a63c26',.45*ss(.56,.66,n)*ss(.88,.7,r)); c=mix(c,'#ffd09a',.55*ss(.38,.28,n)*ss(.85,.7,r)); lx=(xm-D.y/k); gy=D.x/k
        for sg in (1,-1): c=mix(c,'#9a3524',.55*line(np.hypot(lx-sg*.150,gy-.02)-.105,.009,.003)*ss(.0,.03,sg*lx)*ss(-.13,-.10,gy)*(r<.9)*ss(.19,.14,sg*lx))
        return planes(c,D,1.2)
    legp=lambda D:planes(mix(mix('#b8482c','#e8874e',ss(.0,.55,D.a)),'#54282a',ss(.80,.95,D.a)),D,1.1)
    def palm(D): n=vn(D.y*22,D.z*22+D.x*13,5); c=mix('#f0935a','#cf5a32',ss(-.5,.9,D.b)); return planes(mix(c,'#ffd09a',.55*ss(.38,.28,n)),D,1.2)
    fins(s,shell=shell,under=flat('#f6d6ae'),leg=legp,palm=palm,pinch=lambda D:planes(mix('#d9683a','#2a2028',ss(.265,.295,D.a)),D,1.1),lid=flat('#d9683a'),eye=iris('#ffe08a',rim='#3a1a1c',pupil=.62)); return s
def parrotfish():
    """grinds coral, talks back"""
    s=Fish('parrotfish'); s.body([(0,.034,-.050,-.010,.040),(.03,.082,-.090,-.018,.062),(.062,.118,-.114,-.014,.076),(.12,.164,-.142,-.012,.092),(.21,.190,-.164,-.006,.102),(.33,.194,-.172,.002,.100),(.47,.172,-.158,.006,.082),(.60,.130,-.124,.006,.056),(.71,.090,-.086,.004,.032),(.785,.088,-.084,.004,.012)],
        [0,.014,.036,.062,.105,.155,.215,.27,.34,.43,.52,.61,.69,.74,.785],(.062,.016,1.0),(.215,.034,.013),lip=.0150)
    s.eye(.140,.070,.036,lid=.30,tilt=.14,low=.20); s.tail([(1.0,.150),(.955,.095),(.930,0),(.955,-.092),(1.0,-.144)],13,thick=.010,dip=.07,seg=2)
    s.crest(.215,.720,[(0,.040,.006),(.08,.070,.018),(.7,.072,.034),(.88,.080,.048),(1,.034,.048)],21,dip=.10,thick=.009); s.crest(.470,.715,[(0,.044,.01),(.14,.066,.022),(.8,.070,.044),(1,.030,.044)],11,low=True,chart='anal',dip=.10)
    s.pair(.240,-.020,[(.085,.074),(.150,.058),(.150,.004),(.105,-.036),(.045,-.044)],8,.048,.85,.12,thick=.006); s.pair(.290,-.158,[(.080,.016),(.112,-.010),(.060,-.028)],5,.024,.4,.8,chart='pel',thick=.006,seg=2,flap=.5)
    # the beak: plates of fused teeth, upper and lower, a seam in the middle
    for up in (1,0):
        z0=float(s.mid(0))-(0 if up else s.gap); q=.004 if up else -.004; w=.034; P=[];Q=[]; m=5
        for j,(dy,dz,k) in enumerate(((-.010,.016 if up else -.015,1.),(-.030,.011 if up else -.010,.94),(-.037,-.002 if up else .002,.80))):
            for i in range(m): x=w*k*math.sin(math.pi/2*i/(m-1)); P.append((x,dy+.026*(1-math.cos(math.pi/2*i/(m-1)))*(1 if j<2 else .9),z0+q+dz)); Q.append((x,j*.022))
        s.patch(P,[(j*m+i,j*m+i+1,(j+1)*m+i+1,(j+1)*m+i) for j in range(2) for i in range(m-1)],Q,[(i/(m-1),j/2,0) for j in range(3) for i in range(m)],'beak',lambda c:np.array([c[0],-.03,0]),chart='beak%d'%up,sm=.35,rig=[(0,0 if up else 1,0)]*15); b=P[2*m:]; t=[(p[0]*.7,p[1]+.016,p[2]) for p in b]; s.patch(b+t,[(i,i+1,m+i+1,m+i) for i in range(m-1)],[(p[0],p[1]) for p in b+t],[(1,1,0)]*(2*m),'beak',lambda c,up=up:np.array([0,0,-1 if up else 1]),chart='bite%d'%up,sm=0,rig=[(0,0 if up else 1,0)]*(2*m))
    P1='#ff7fa8'; Y='#ffd65a'
    def pat(c,D):
        t=D.y; hd=ss(.212,.18,t)
        for a,b,w in ((-.030,-.15,.0135),(-.072,-.55,.0110)): z=a+b*(t-.10)+.006*np.sin(t*40+a*60); c=mix(c,P1,.95*line(D.z-z,w*(.7+.4*vn(t*15,a*40)),.0016)*hd*ss(.030,.050,t))
        d=np.hypot(t-.140,(D.z-.070)); c=mix(c,P1,.92*ss(.0045,.0025,np.abs(d-.056-.004*np.sin(np.arctan2(D.z-.07,t-.14)*3)))*hd); c=mix(c,Y,.85*ss(.05,.0,np.abs(D.a-.02-.06*np.sin(t*10)))*ss(.26,.34,t)*ss(.62,.46,t)); return mix(c,P1,.55*ss(.70,.80,t)*ss(.35,.1,np.abs(D.a)))
    coat(s,['#ffb9c4',(-.72,.10,'#8fe0cc'),(-.30,.14,'#3fc4bd'),(.20,.14,'#22a3b8'),(.62,.12,'#2080ae'),(.88,.10,'#23659c')],pat,.058,cheek=(.170,-.060,.05,'#a6ecc8',.6),rim=.34,light=.34,var=.12)
    def band(c,D): return mix(c,P1,.92*ss(.10,.06,np.abs(D.a-.55)))
    f=finpaint('#1f8fb0','#46d0c4',rim='#1f5fae',rimw=.10,mark=band); fins(s,fin=f,tail=finpaint('#2394b4','#54d6c4',rim=P1,rimw=.09,mark=lambda c,D:mix(c,Y,.85*ss(.09,.05,np.abs(D.a-.45)))),pec=finpaint('#ff9ab4','#ffe08a',rim='#2aa0bc',rimw=.08),lips=lambda D:planes(mix(mix('#fff3d8','#e2efd2',ss(.1,.4,D.a)),'#35b3b4',ss(.42,.62,D.a)),D),beak=lambda D:planes(mix(np.repeat(rgb('#fff3d8')[None],len(D.y),0),'#7fc9bf',.75*np.maximum(1-ss(.0,.05,D.a),.0)+.35*ss(.25,.0,D.b)),D),eye=iris('#ffb44a',rim='#174f7c',pupil=.52)); return s
def boxfish():
    """a gift box that swims. Nobody ordered it"""
    s=Fish('boxfish'); s.body([(0,.022,-.036,-.008,.024),(.022,.046,-.064,-.012,.050),(.06,.104,-.118,-.010,.098),(.13,.182,-.176,-.004,.144),(.22,.212,-.196,0,.156),(.40,.216,-.198,0,.158),(.555,.206,-.190,0,.150),(.635,.148,-.134,0,.104),(.685,.080,-.072,0,.056),(.73,.052,-.048,0,.030),(.80,.056,-.050,0,.014)],
        [0,.010,.024,.055,.095,.135,.20,.27,.35,.43,.51,.56,.63,.685,.735,.80],(.024,.018,1.0),(.27,0,0),e=(.36,.30),lip=.0130,sm=.12)
    s.eye(.150,.074,.054,lid=.16,tilt=.10,low=.10,bulge=.70,out=.1); s.tail([(.960,.094),(.992,.050),(1.0,0),(.992,-.048),(.960,-.090)],9,thick=.010,dip=.10,seg=2)
    s.crest(.565,.650,[(0,.100,.055),(.4,.120,.085),(1,.050,.085)],7,dip=.12,thick=.009,chart='dor2'); s.crest(.575,.650,[(0,.086,.055),(.4,.104,.085),(1,.040,.085)],7,low=True,chart='anal',dip=.12,thick=.009); s.pair(.290,-.050,[(.050,.066),(.100,.060),(.120,.008),(.098,-.040),(.040,-.054)],8,.070,1.1,.0,cup=.5,thick=.007)
    s.cone((.122,.150,.158),(.35,-.55,1),.024,.050,4,'horn',turn=.78,sm=.1)
    s.cone((.120,.560,-.150),(.35,.9,-.6),.024,.050,4,'horn',turn=.78,sm=.1)
    def pat(c,D):
        b=blobs(D,.098,(.17,.27),5,p=.95,jit=.45); m=ss(.205,.215,D.y)*ss(.585,.565,D.y)*(np.hypot(D.y-.150,D.z-.074)>.098); c=mix(c,'#fff6d2',.85*ss(-.012,-.006,b)*m); return mix(c,'#26304a',.96*ss(-.0015,.0015,b)*m)
    def plates(c,D):
        # the carton is made of six-sided plates
        x,y=D.y/.088,D.b/.088; q=np.stack([x*2/3,(-x/3+y/math.sqrt(3))],0); a,b=q; cc=-a-b; ra,rb,rc=np.round(a),np.round(b),np.round(cc); da,db,dc=np.abs(ra-a),np.abs(rb-b),np.abs(rc-cc); k=(da>db)&(da>dc); ra=np.where(k,-rb-rc,ra); rb=np.where(~k&(db>dc),-ra-rc,rb); hx,hy=1.5*ra,math.sqrt(3)*(rb+ra/2); dx,dy=np.abs(x-hx),np.abs(y-hy); e=1-np.maximum(dy/(math.sqrt(3)/2),(dx*math.sqrt(3)/2+dy/2)/(math.sqrt(3)/2)); m=ss(.17,.24,D.y)*ss(.66,.60,D.y); c=c*(1+m*.10*(hsh(ra,rb,3)-.5))[:,None]; return mix(c,'#d98a1c',.42*m*ss(.10,.03,e))
    coat(s,['#fff0b8',(-.62,.08,'#ffe08a'),(-.30,.12,'#ffd040'),(.45,.16,'#ffc02c'),(.86,.06,'#f2a420')],lambda c,D:pat(plates(c,D),D),cheek=(.135,-.050,.06,'#ff9a5c',.75),edge=0,wob=.03)
    f=finpaint('#f0a828','#ffe79a',rim='#fff6d0'); fins(s,fin=f,tail=finpaint('#e2912a','#ffd566',rim='#3f8fb4',rimw=.12),pec=f,lips=flat('#ff9f74'),horn=lambda D:planes(mix('#f2b23a','#fff4d6',ss(.1,.8,D.a)),D),eye=iris('#5fc4da',rim='#23304c',pupil=.52)); return s
def johndory():
    """grey eminence with a thumbprint"""
    s=Fish('johndory'); s.body([(0,.024,-.062,-.034,.022),(.03,.072,-.104,-.054,.034),(.068,.124,-.146,-.066,.044),(.115,.190,-.190,-.060,.054),(.20,.262,-.248,-.030,.064),(.32,.298,-.286,-.004,.066),(.45,.276,-.270,.0,.056),(.58,.200,-.204,.002,.040),(.70,.094,-.100,.002,.022),(.765,.050,-.052,.002,.013),(.815,.048,-.050,.002,.006)],
        [0,.013,.036,.068,.110,.160,.225,.28,.34,.41,.48,.56,.64,.71,.765,.815],(.068,.020,.80),(.225,.034,.012),lip=.0110)
    s.eye(.148,.082,.040,lid=.46,tilt=-.22,low=.10); s.tail([(.985,.088),(1.0,.045),(1.0,0),(1.0,-.045),(.985,-.084)],10,thick=.008,dip=.08,seg=2)
    s.crest(.245,.480,[(0,.150,.040),(.18,.225,.110),(.42,.235,.165),(.7,.180,.170),(1,.080,.100)],10,dip=.62,thick=.010,seg=4,bow=(-.022,.006),rig=lambda a:(0,0,.010*a[0]**2)); s.crest(.500,.715,[(0,.060,.02),(.2,.082,.035),(.75,.074,.044),(1,.030,.04)],12,chart='dor2',dip=.14,thick=.007,seg=2); s.crest(.455,.520,[(0,.040,.02),(1,.060,.055)],4,low=True,chart='an1',dip=.4,thick=.009,seg=2); s.crest(.535,.715,[(0,.060,.02),(.2,.080,.035),(.75,.072,.044),(1,.030,.04)],11,low=True,chart='anal',dip=.14,thick=.007,seg=2)
    s.pair(.256,-.050,[(.055,.042),(.088,.030),(.092,.0),(.068,-.026),(.035,-.032)],7,.040,.8,.1,thick=.005,seg=2); s.pair(.250,-.240,[(.110,-.020),(.165,-.052),(.085,-.052)],6,.030,.12,.62,chart='pel',thick=.007,seg=3,flap=.4,dip=.30)
    for i in range(9):
        y=.27+i*.046; s.cone((.006,y,float(s.bot(y))+.006),(.30,.75,-.75),.0165,.026,4,'spike',turn=.4)
        if .30<y<.70: s.cone((.005,y+.01,float(s.top(y+.01))-.006),(.42,.75,.55),.0140,.020,4,'spike',turn=.4)
    def pat(c,D):
        w=D.b*13+.55*np.sin(D.y*13+1)+.30*np.sin(D.y*31+D.b*9); r=np.abs(np.mod(w,1)-.5); c=mix(c,'#7d6a34',.42*(1-ss(.10,.22,r))*ss(.05,.12,D.y)*ss(.80,.7,D.y)*ss(-1,-.7,D.a)); c=mix(c,'#f2dc92',.34*ss(.34,.44,r)*ss(.1,.2,D.y)); d=np.hypot(D.y-.425,D.z-.050)+.0012*np.sin(np.arctan2(D.z-.050,D.y-.425)*5); c=mix(c,'#fbe9ae',.95*ss(.082,.076,d)); return mix(c,'#26283a',.97*ss(.062,.057,d))
    coat(s,['#f6eed6',(-.55,.14,'#e6d9a8'),(-.10,.18,'#c9b468'),(.35,.16,'#ab9850'),(.80,.14,'#80783f')],pat,cheek=(.165,-.070,.065,'#efc98a',.6),lat=(lambda y:.120*np.sin(np.clip((y-.22)/.6,0,1)*math.pi)**.8+.01,'#6d5f30',.55,.006),wob=.06)
    f=finpaint('#8f8246','#d8c98c',rim='#f4ecc4'); fins(s,fin=finpaint('#857a44','#d9cb92',rim='#fff6d8',rimw=.05),tail=finpaint('#8f8246','#cfc088',rim='#6b6336',rimw=.09),pec=f,pel=finpaint('#4f4c34','#b6a768',rim='#efe3b0'),spike=lambda D:planes(mix('#b9a860','#fff8e0',ss(0,.7,D.a)),D),lips=flat('#d9bf86'),eye=iris('#e6b84a',rim='#3a3622',pupil=.52)); return s
def octopus():
    """eight arms, nine opinions. Arms first, like the squid"""
    s=Fish('octopus'); s.body([(.405,.128,-.120,0,.126),(.44,.104,-.098,0,.106),(.485,.088,-.084,0,.092),(.54,.092,-.086,0,.100),(.60,.090,-.084,0,.096),(.66,.106,-.100,.0,.106),(.74,.142,-.130,.0,.140),(.83,.158,-.140,0,.152),(.91,.130,-.112,0,.124),(.965,.078,-.066,0,.074),(1.0,.012,-.010,0,.012)],
        [.405,.420,.445,.485,.53,.575,.62,.67,.73,.79,.85,.905,.95,.98,1.0],(.405,0,1),(.62,0,0),e=(1,1),over=0,sm=.4)
    s.patch([(.122*math.sin(a),.418,.122*math.cos(a)) for a in np.linspace(0,math.pi,9)]+[(0,.450,0)],[(i,i+1,9) for i in range(8)],[(.05*math.sin(a),.05*math.cos(a)) for a in np.linspace(0,math.pi,9)]+[(0,0)],np.zeros((10,3)),'gums',lambda c:np.array([0,-1,0]),sm=0)
    s.ball((.070,.545,.072),.052,10,'brow',mirror=True,sq=(1.0,1.05,.95),sm=.4,rows=6); s.eye(0,0,.040,lid=.42,tilt=.14,low=.18,bulge=.78,at=((.094,.538,.074),(1,-.24,.16),True),sink=0,socket=0)
    s.tube([(.090,.640,-.020),(.128,.600,-.034),(.150,.560,-.036)],[.030,.024,.021],7,'siphon',mirror=False)
    r=random.Random(3)
    for i in range(8):
        a=(i+.5)*math.pi/4; c,z=math.cos(a),math.sin(a); L=[.98,.88,1.02,.92,.90,1.0,.86,.96][i]; sp=[.15,.19,.17,.21,.20,.16,.20,.17][i]; tw=[.05,.03,.06,.02,.05,.03,.06,.03][i]; f=lambda R,y,t:(c*R-z*t,.42-(.42-y)*L,z*R+c*t)
        pts=[(c*.080,.445,z*.080),(c*.112,.405,z*.112),f(sp*.95,.300,tw*.3),f(sp*1.18,.180,tw*.9),f(sp*1.02,.070,tw*1.7),f(sp*.66,.010,tw*1.9),f(sp*.38,.050,tw*1.3),f(sp*.46,.105,tw*.75)]
        s.tube(bend(pts,14),np.interp(np.linspace(0,1,14),[0,.12,.5,.85,1],[.046,.044,.028,.012,.0030]),7,'arm',rig=[(0,0,.16*(k/13)**1.6) for k in range(14)],chart='arm%d'%(i%4),sm=.35,ref=(c,0,z))
    def skin(D,c):
        n=vn(D.y*13,D.z*15+D.x*9,3)*.6+vn(D.y*31,D.z*33+D.x*21,6)*.4; c=mix(c,'#5b2a55',.62*ss(.54,.63,n)); return mix(c,'#ffc7a0',.60*ss(.36,.27,n))
    def body(D):
        c=layers(D,['#ffd9c0',(-.60,.16,'#f0a596'),(-.15,.18,'#c0688a'),(.35,.18,'#96467e'),(.80,.14,'#74366c')],.06); c=skin(D,c); b=blobs(D,.052,(.10,.24),8,p=.6); c=mix(c,'#8fe6dc',.80*ss(-.0015,.0015,b)*ss(.66,.72,D.y)*ss(-.35,-.1,D.a)); return planes(strokes(c,D),D)
    def arm(D):
        c=mix('#a04c80','#e59aa0',ss(.15,1,D.a)); n=vn(D.a*17,D.b*5,4); c=mix(c,'#6a3060',.5*ss(.58,.68,n)); u=np.abs(D.b-.5); c=mix(c,'#ffdcc4',.95*ss(.24,.18,u)); t=D.a*17; q=np.hypot((t-np.floor(t)-.5),(u-.075)*7.5*(1-.25*D.a)); c=mix(c,'#c86a86',.85*(1-ss(.36,.42,q))); c=mix(c,'#fff6ea',.95*(1-ss(.25,.30,q))); return planes(c,D)
    fins(s,body=body,brow=lambda D:planes(strokes(skin(D,mix('#d98a94','#96467e',ss(.03,.10,D.z))),D),D),lid=lambda D:planes(np.repeat(rgb('#c9708c')[None],len(D.y),0),D),siphon=flat('#e8a39a'),arm=arm,gums=flat('#5c2446',.5),eye=iris('#ffd36a',rim='#3f1c3c',pupil=.52,shape=.62)); s.hold=dict(mouth=[.10,0],root=[.90,0,.07],keel=[-.10]*8+[-.112,-.092,-.085,-.086,-.088,-.102,-.122,-.135,-.140,-.128,-.110,-.070,-.012]); return s
# ================================================================ the second shoal: open sea
def mahi():
    """a sunset with a forehead"""
    s=Fish('mahi'); s.body([(0,.050,-.034,-.020,.030),(.014,.092,-.050,-.034,.044),(.04,.136,-.070,-.044,.056),(.078,.164,-.090,-.044,.066),(.13,.176,-.106,-.020,.074),(.21,.172,-.114,-.004,.074),(.34,.146,-.108,0,.066),(.50,.110,-.088,0,.050),(.66,.068,-.058,0,.033),(.79,.032,-.029,0,.017),(.865,.027,-.025,0,.008)],
        [0,.010,.028,.052,.078,.120,.165,.215,.27,.34,.42,.51,.60,.69,.78,.865],(.078,.012,1.05),(.215,.034,.011),lip=.0070)
    s.eye(.112,.014,.029,lid=.42,tilt=-.12,low=.10); s.tail([(1.0,.190),(.965,.120),(.920,.048),(.902,0),(.920,-.048),(.965,-.120),(.998,-.184)],15,thick=.010,dip=.0,seg=3,h=.020,bow=(-.012,0))
    s.crest(.085,.765,[(0,.040,.004),(.05,.092,.014),(.16,.118,.028),(.45,.092,.034),(.8,.056,.030),(1,.024,.03)],29,dip=.12,thick=.009,seg=3); s.crest(.420,.770,[(0,.054,.018),(.08,.068,.03),(.5,.046,.03),(1,.020,.03)],15,low=True,chart='anal',dip=.14,thick=.007,seg=2)
    s.pair(.242,-.030,[(.085,.040),(.150,.030),(.120,.0),(.060,-.022)],7,.036,.5,.15,cup=.25,thick=.006); s.pair(.262,-.104,[(.105,.014),(.142,-.010),(.075,-.026)],5,.026,.35,.7,chart='pel',thick=.006,seg=2,flap=.4)
    def pat(c,D):
        n=vn(D.y*9,D.b*11,6); c=mix(c,'#7ae0a0',.45*ss(.55,.70,n)*ss(-.1,.15,D.a)*ss(.75,.4,D.a)); b=blobs(D,.030,(.09,.23),3,p=.62); c=mix(c,'#1a6fc0',.92*ss(-.001,.001,b)*ss(.10,.16,D.y)*ss(.84,.72,D.y)*ss(-.75,-.45,D.a)); b=blobs(D,.052,(.05,.12),12,p=.5); return mix(c,'#c8fff0',.85*ss(-.001,.001,b)*ss(.0,.2,D.a)*ss(.18,.24,D.y))
    coat(s,['#fff3a8',(-.62,.12,'#ffe257'),(-.16,.14,'#f6cf2e'),(.12,.10,'#9fcf4a'),(.36,.10,'#35b37c'),(.70,.12,'#128a92'),(.90,.08,'#126a9a')],pat,.022,cheek=(.165,-.040,.055,'#ffb84a',.6),rim=.14,light=.22,wob=.05)
    f=finpaint('#0f62a8','#2fa2d6',rim='#7ff0e4',rimw=.06,ray='#0c4a86'); fins(s,fin=f,tail=finpaint('#c9a81e','#ffe45c',rim='#e79a1c',rimw=.07),pec=finpaint('#2a9aa8','#ffe88a',rim='#1a6fa8'),pel=finpaint('#2a86b0','#ffd84a'),lips=flat('#f3c93c'),eye=iris('#ffcf4a',rim='#123c60',pupil=.55)); return s
def sturgeon():
    """a knight from before there were castles"""
    s=Fish('sturgeon'); s.body([(0,.004,-.010,-.003,.009),(.03,.016,-.024,-.004,.025),(.08,.036,-.036,-.004,.044),(.14,.062,-.050,-.004,.060),(.20,.082,-.066,-.002,.072),(.30,.096,-.080,0,.080),(.42,.092,-.080,0,.074),(.56,.070,-.062,0,.054),(.69,.044,-.040,.002,.031),(.79,.030,-.024,.004,.016),(.86,.030,-.016,.008,.007)],
        [0,.020,.05,.085,.125,.165,.205,.25,.31,.38,.45,.53,.61,.69,.77,.86],(0,0,1),(.205,.020,.010),e=(.74,.70),sm=.18); nose(s)
    s.eye(.112,.018,.0175,lid=.34,tilt=-.12); s.fin([(.835,.030),(.850,.026),(.862,.016),(.862,.002),(.852,-.010),(.835,-.018)],[(.985,.158),(1.0,.150),(.955,.075),(.915,.010),(.908,-.045),(.925,-.090)],'tail','tail',thick=.009,seg=3,dip=.04,bow=(-.004,-.006))
    s.crest(.640,.745,[(0,.080,.045),(.25,.092,.065),(1,.018,.055)],8,dip=.08,thick=.008,seg=2); s.crest(.680,.755,[(0,.060,.04),(.25,.070,.055),(1,.014,.045)],6,low=True,chart='anal',dip=.08,thick=.007,seg=2)
    s.pair(.235,-.048,[(.110,.040),(.145,.014),(.110,-.022),(.050,-.032)],7,.044,1.0,.38,cup=.3,thick=.010); s.pair(.590,-.046,[(.060,.014),(.080,-.006),(.045,-.020)],5,.024,.7,.7,chart='pel',thick=.006,seg=2,flap=.4)
    for x,y in ((.010,.066),(.028,.070)): s.tube(bend([(x,y,-.028),(x*1.2,y-.004,-.052),(x*1.35,y+.008,-.078)],5),[.0052,.0046,.0040,.0030,.0012],5,'barbel',mirror=True,rig=[(0,0,.0025*k) for k in range(5)])
    s.ball((0,.126,-.045),.026,10,'lips',sq=(1.15,.85,.55),sm=.5); s.ball((0,.124,-.054),.0165,8,'gums',sq=(1.15,.75,.45),sm=.3)
    def plate(p,n,r,h,l,part='scute',mirror=True):
        """bony shield: a kite with a keel, standing proud of the skin"""
        n=unit(n); t=unit(np.array([0,1,0])-n*n[1]); b=np.cross(n,t); p=np.asarray(p,float)-n*.004; P=[p-t*l,p+b*r-t*l*.05,p+t*l*1.05+n*h*.55,p-b*r-t*l*.05,p+n*h+t*l*.18]; s.patch(P,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],[(-l,0),(0,r),(l,0),(0,-r),(.1*l,0)],[(0,0,0),(0,1,0),(.4,1,0),(0,1,0),(1,0,0)],part,lambda c:n*1.+(c-p-n*h*.3)*8,chart=part+'%.3f'%r,g=part+str(len(s.F)),sm=0,mirror=mirror)
    for i in range(11): y=.225+i*.041; q=math.sin(math.pi*min(1,(i+2.2)/11*.86))**.6; plate((0,y,float(s.top(y))),(0,-.12,1),.026*q+.005,.036*q,.025,mirror=False)
    for i in range(20): y=.222+i*.030; q=1-.55*i/19; z=float(s.mid(y))+.012; plate((s.side(y,z),y,z),s.normal(y,z)+np.array([0,.0,.10]),.0215*q,.015*q,.0170*q+.002)
    for i in range(10): y=.255+i*.037; q=1-.45*i/9; z=float(s.bot(y))*.80; plate((s.side(y,z),y,z),s.normal(y,z),.0150*q,.013*q,.0175*q)
    for y,z,r in ((.150,.052,.022),(.185,.062,.022),(.170,.022,.018),(.105,.044,.016)): plate((s.side(y,z),y,z),s.normal(y,z),r,.006,r*1.05,'skull')
    def pat(c,D): n=vn(D.y*17,D.b*24,3)*.6+vn(D.y*44,D.b*56,5)*.4; c=mix(c,'#4a4a58',.45*ss(.54,.66,n)*ss(.0,.25,D.a)); c=mix(c,'#c9c2a8',.40*ss(.36,.26,n)*ss(-.1,.2,D.a)); return mix(c,'#5b5560',.35*ss(.05,.0,D.c))
    coat(s,['#fff6e6',(-.52,.10,'#f6ead2'),(-.18,.10,'#c4b7a6'),(.10,.12,'#7f8698'),(.48,.14,'#586680'),(.85,.10,'#43506c')],pat,cheek=(.165,-.022,.045,'#e6bfa0',.55),wob=.05)
    f=finpaint('#5f5f70','#a6a0a0',rim='#dcd2c0'); bone=lambda D:planes(mix(mix('#fff3d8','#cdbb9c',ss(.2,1,D.b)),'#fffaf0',.8*ss(.4,1,D.a)),D,1.5); fins(s,fin=f,tail=finpaint('#565668','#8d8890',rim='#c9beb0',rimw=.06),pec=finpaint('#6d6a78','#c2b8b0',rim='#efe2cc'),scute=bone,skull=lambda D:planes(mix('#9a9296','#b9b0ac',D.a),D,1.4),barbel=flat('#e3c8b0'),lips=flat('#e8b9a6'),gums=flat('#7a4650'),eye=iris('#e8b95a',pupil=.50)); return s
def sailfish():
    """hoists its flag for every occasion"""
    s=Fish('sailfish'); s.body([(.205,.022,-.026,-.004,.021),(.225,.034,-.040,-.012,.031),(.265,.054,-.058,-.016,.044),(.32,.076,-.074,-.010,.056),(.41,.088,-.086,0,.062),(.53,.082,-.080,0,.055),(.67,.054,-.054,0,.036),(.80,.023,-.024,0,.018),(.875,.020,-.020,0,.007)],
        [.205,.213,.228,.250,.275,.305,.340,.385,.44,.51,.59,.67,.75,.81,.875],(.250,.008,1.12),(.340,.024,.009),lip=.0050)
    s.eye(.274,.017,.0235,lid=.42,tilt=-.28,low=.08); n=8; ring=lambda y,w,h,z:[(w*math.cos(a),y,z+h*math.sin(a)) for a in np.arange(n+1)*2*math.pi/n]
    Rr=[ring(*q) for q in ((.234,.029,.023,.006),(.198,.022,.016,.008),(.14,.0140,.0100,.010),(.07,.0085,.0062,.014),(.0,.0016,.0014,.018))]; P=np.array([p for r in Rr for p in r]); s.patch(P,[(i*(n+1)+k,i*(n+1)+k+1,(i+1)*(n+1)+k+1,(i+1)*(n+1)+k) for i in range(4) for k in range(n)],[(p[1],k%(n+1)/n*.09) for k,p in enumerate(P)],[(p[1],(k%(n+1))/n,0) for k,p in enumerate(P)],'bill',lambda c:np.array([c[0],0,c[2]-.010]),sm=.2,mirror=False)
    s.tail([(1.0,.182),(.962,.105),(.922,.040),(.908,0),(.922,-.040),(.962,-.105),(.996,-.176)],15,thick=.010,dip=0,seg=3,h=.016,bow=(-.012,0))
    s.crest(.330,.715,[(0,.120,-.010),(.07,.205,.000),(.22,.262,.018),(.45,.300,.040),(.66,.318,.062),(.82,.262,.074),(.94,.130,.066),(1,.040,.04)],21,'sail','sail',dip=.045,thick=.010,seg=5,bow=(.012,.0)); s.crest(.760,.800,[(0,.030,.02),(1,.010,.03)],3,chart='dor2',thick=.004,seg=1); s.crest(.610,.700,[(0,.066,.03),(.25,.078,.05),(1,.012,.04)],6,low=True,chart='anal',dip=.05,thick=.007); s.crest(.762,.802,[(0,.028,.02),(1,.010,.03)],3,low=True,chart='an2',thick=.004,seg=1)
    s.pair(.362,-.040,[(.085,.022),(.140,.014),(.105,-.004),(.050,-.016)],6,.030,.45,.45,cup=.25,thick=.006); s.fin([(.372,-.070),(.384,-.074)],[(.600,-.142),(.640,-.140)],'pel','pel',thick=.0045,seg=4,dip=0,bow=(-.0,-.018),place=lambda q,h:np.array([.012+h+.05*(q[0]-.372),q[0],q[1]]),mirror=True,rig=lambda a:(0,0,.012*a[0]**2))
    s.fin([(.782,.013),(.81,.014),(.848,.011)],[(.792,.024),(.825,.036),(.860,.020)],'keel','keel',thick=.007,seg=1,dip=0,place=lambda q,h:np.array([q[1],q[0],h]),mirror=True)
    def pat(c,D):
        w=(D.y-.385)/.040; i=np.round(w); m=ss(.40,.42,D.y)*ss(.80,.72,D.y)*ss(-.42,-.25,D.a)*ss(.62,.45,D.a); c=mix(c,'#8fe0f4',.85*m*(1-ss(.0036,.0060,np.hypot((w-i)*.040,(D.b/.0165-np.round(D.b/.0165))*.0165)))); return mix(c,'#e8a94e',.40*ss(.16,.02,np.abs(D.a-.02))*ss(.30,.40,D.y)*ss(.86,.7,D.y))
    coat(s,['#fdf8ee',(-.50,.10,'#e6e9ea'),(-.10,.09,'#a9bccb'),(.18,.05,'#3f78b8'),(.42,.07,'#2456a0'),(.80,.10,'#1b3a7a')],pat,cheek=(.305,-.022,.035,'#ecd2b4',.6),wob=.03)
    def spots(c,D): b=blobs(type('d',(),dict(y=D.c*.034,b=D.a*.26,z=0*D.y)),.030,(.14,.30),6,p=.78); return mix(c,'#122a66',.88*ss(-.001,.001,b)*ss(.10,.2,D.a)*ss(.97,.90,D.a))
    f=finpaint('#24509a','#4f86c4',rim='#17306a',rimw=.05); fins(s,fin=f,sail=finpaint('#2a4fae','#4aa0e0',mid='#2f72cc',rim='#17306a',rimw=.035,mark=spots,ray='#1f3f92',rayw=.10),pel=flat('#1f3f86'),tail=finpaint('#1e4288','#3568ac',rim='#142c62',rimw=.06),pec=finpaint('#2d5a9e','#7fa9d0',rim='#1b3a7a'),keel=flat('#2f5f9e'),lips=flat('#7089ab'),bill=lambda D:planes(mix(mix('#7f94b4','#e6e6dc',ss(.24,.0,D.a)),'#2f5288',.75*ss(.30,.05,np.abs(D.b-.25))),D),eye=iris('#f2c65a',rim='#152a56',pupil=.55)); return s
def sunfish():
    """forgot to grow a tail and never looked back"""
    s=Fish('sunfish'); s.body([(0,.022,-.032,-.004,.024),(.022,.072,-.082,-.010,.050),(.06,.146,-.154,-.010,.080),(.13,.236,-.240,-.006,.110),(.25,.312,-.314,0,.134),(.40,.342,-.342,0,.134),(.56,.338,-.338,0,.108),(.72,.316,-.316,0,.074),(.82,.290,-.290,0,.048),(.880,.264,-.264,0,.026)],
        [0,.010,.026,.055,.095,.15,.215,.29,.37,.46,.55,.64,.73,.80,.845,.880],(.026,.020,1.0),(.29,0,0),e=(.86,.86),lip=.0150,over=0)
    s.eye(.150,.052,.044,lid=.34,tilt=.12,low=.20,bulge=.70,out=.2); s.tail([(.905,.268),(.952,.216),(.984,.120),(1.0,0),(.984,-.120),(.952,-.216),(.905,-.268)],11,thick=.024,dip=.30,seg=3,h=.262,y=.878,fold=.8,sm=.3)
    s.crest(.640,.830,[(0,.215,.130),(.14,.296,.200),(.35,.268,.195),(.7,.170,.150),(1,.050,.09)],9,chart='dor2',dip=.05,thick=.018,seg=4,bow=(-.014,0),fold=.6); s.crest(.640,.830,[(0,.205,.130),(.14,.282,.200),(.35,.254,.195),(.7,.160,.150),(1,.046,.09)],9,low=True,chart='anal',dip=.05,thick=.018,seg=4,bow=(-.014,0),fold=.6)
    s.pair(.345,-.010,[(.042,.060),(.082,.052),(.098,.004),(.078,-.036),(.032,-.048)],8,.066,1.0,-.05,cup=.4,thick=.009,seg=2)
    def pat(c,D):
        n=vn(D.y*7,D.b*7,3)*.55+vn(D.y*17,D.b*17,5)*.30+vn(D.y*36,D.b*36,8)*.15; c=mix(c,'#f4f1e6',.75*ss(.54,.62,n)*ss(-.75,-.2,D.a)*ss(.12,.24,D.y)); c=mix(c,'#4f6480',.45*ss(.40,.30,n)*ss(-.1,.3,D.a)); b=blobs(D,.060,(.08,.20),4,p=.55); return mix(c,'#fffdf4',.85*ss(-.002,.002,b)*ss(-.35,.0,D.a)*ss(.2,.28,D.y))
    coat(s,['#fffaf0',(-.62,.14,'#f3efe6'),(-.22,.18,'#c9d3da'),(.18,.18,'#93a7ba'),(.58,.16,'#6b829d'),(.88,.10,'#526a88')],pat,cheek=(.165,-.060,.08,'#ffb7a0',.70),edge=0,wob=.09)
    f=finpaint('#5d7592','#8fa3b8',rim='#dfe6e6',rimw=.05); fins(s,fin=f,tail=finpaint('#8093a8','#cfd6d8',rim='#f7f3e8',rimw=.10),pec=finpaint('#7389a2','#c6cfd4',rim='#f0eee4'),lips=flat('#e9c6b4'),eye=iris('#f0c874',rim='#2c3a52',pupil=.56)); return s
def hammerhead():
    """two points of view on everything"""
    s=Fish('hammerhead'); s.body([(.055,.030,-.030,0,.066),(.10,.044,-.044,0,.070),(.16,.066,-.062,0,.080),(.25,.094,-.084,0,.094),(.35,.108,-.094,0,.100),(.47,.096,-.082,0,.084),(.61,.062,-.052,.002,.054),(.73,.036,-.028,.004,.029),(.80,.026,-.018,.005,.016),(.855,.026,-.014,.007,.007)],
        [.055,.08,.11,.145,.185,.23,.28,.335,.39,.45,.52,.60,.68,.76,.81,.855],(.055,0,1),(.28,0,0),e=(.94,.92),sm=.30)
    X=[0,.045,.090,.135,.172,.196,.206]; FR=[.006,.000,.012,.004,.018,.030,.046]; BK=[.140,.128,.110,.108,.112,.106,.094]; T=[.036,.034,.029,.024,.021,.018,.009]; pr=[(0,0),(.10,.62),(.40,1),(.78,.66),(1,0),(.78,-.66),(.40,-1),(.10,-.62)]; m=len(pr); P=[];Q=[];A=[]
    for i,x in enumerate(X):
        for a,b in pr+pr[:1]: y=FR[i]+(BK[i]-FR[i])*a; P.append((x,y,T[i]*b)); 
        w=np.r_[0,np.cumsum([math.hypot((BK[i]-FR[i])*(p[0]-q[0]),T[i]*(p[1]-q[1])) for p,q in zip((pr+pr[:1])[1:],pr)])]
        for j in range(m+1): Q.append((x*1.05,w[j])); A.append((j/m,x,P[-(m+1)+j][2]))
    s.patch(P,[(i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j) for i in range(len(X)-1) for j in range(m)],Q,A,'hammer',lambda c:np.array([.10*(c[0]>.19)*c[0]*5,(c[1]-.07)*.5,c[2]]),sm=.25); c0=np.array(P[-(m+1):-1]).mean(0); s.patch(np.r_[P[-(m+1):],[c0+[.003,0,0]]],[(j,j+1,m+1) for j in range(m)],[(p[1],p[2]) for p in P[-(m+1):]]+[(c0[1],c0[2])],[(.5,.2,p[2]) for p in P[-(m+1):]]+[(.5,.2,0)],'hammer',lambda c:np.array([1,0,0]),chart='hamtip',sm=.2)
    s.eye(0,0,.0205,lid=.34,tilt=-.16,low=.08,bulge=.75,at=((.197,.066,.002),(1,-.10,.06),True),sink=0,socket=1.0)
    s.patch([(0,.112,-.047),(.030,.118,-.048),(.050,.142,-.052),(.056,.168,-.058),(.030,.150,-.060),(0,.142,-.060)],[(0,1,4,5),(1,2,3,4)],[(0,0),(.03,.005),(.05,.03),(.055,.055),(.03,.04),(0,.03)],np.zeros((6,3)),'gums',lambda c:np.array([0,0,-1]),sm=0); s.tube([(0,.110,-.046),(.032,.116,-.047),(.054,.142,-.052),(.060,.172,-.058)],[.0062,.0062,.0056,.0030],5,'lips',mirror=True,half=True)
    for x,y in ((.010,.117),(.026,.121),(.040,.133),(.048,.150)): s.cone((x,y,-.050),(0,.25,-1),.0075,.016,3,'tooth')
    sk=dict(dip=0,fold=.85,sm=.25)
    s.fin([(.350,.092),(.385,.096),(.420,.094),(.452,.088)],[(.455,.292),(.478,.298),(.488,.215),(.505,.120)],'fin','dor1',thick=.013,seg=4,bow=(-.018,.006),**sk); s.crest(.655,.715,[(0,.040,.04),(.4,.046,.055),(1,.014,.07)],4,chart='dor2',thick=.007,seg=2,**sk); s.crest(.645,.715,[(0,.040,.035),(.4,.046,.05),(1,.014,.07)],4,low=True,chart='anal',thick=.007,seg=2,**sk)
    s.pair(.305,-.052,[(.150,.052),(.232,.036),(.200,.004),(.090,-.020)],6,.062,.95,.55,cup=.18,thick=.013,seg=3,**sk); s.pair(.565,-.050,[(.050,.014),(.064,-.004),(.036,-.018)],4,.028,.7,.7,chart='pel',thick=.007,seg=2,flap=.4,**sk)
    s.fin([(.818,.026),(.838,.026),(.856,.018),(.858,.004),(.848,-.008),(.826,-.014)],[(.975,.262),(1.0,.258),(.948,.120),(.900,.010),(.905,-.060),(.925,-.118)],'tail','tail',thick=.011,seg=4,bow=(-.012,-.004),dip=0,fold=.8,sm=.2)
    def gills(c,D):
        for i in range(5): c=mix(c,'#3f4d63',.85*line(D.y-(.196+i*.0185)-.010*np.sin(np.clip((D.a+.2)*2.2,-1,1)*1.5),.0048,.0012)*ss(.42,.32,D.a)*ss(-.55,-.42,D.a))
        n=vn(D.y*9,D.b*11,4); return mix(c,'#51637c',.35*ss(.56,.68,n)*ss(.0,.25,D.a))
    skin=['#fffaf2',(-.40,.05,'#f3efe8'),(-.14,.05,'#a3b2bf'),(.12,.12,'#8195a8'),(.55,.16,'#657a92'),(.86,.12,'#52667f')]; coat(s,skin,gills,edge=0,wob=.05)
    def hammer(D): c=mix('#f6f1ea','#8397aa',ss(-.010,.002,D.z+.004*(vn(D.y*30,D.x*30,2)-.5))); c=mix(c,'#667b93',ss(.008,.034,D.z)); return planes(strokes(c,D),D)
    f=skinfin('#6b8098','#7d90a5',rim='#4d5f78',rimw=.10); fins(s,hammer=hammer,fin=f,tail=f,pec=skinfin('#7b8ea2','#8c9caf',rim='#4d5f78',rimw=.10),lid=lambda D:planes(np.repeat(rgb('#8fa2b4')[None],len(D.y),0),D),gums=flat('#7a3444',.5),lips=flat('#c9b6b0'),tooth=flat('#fffdf4'),eye=iris('#f0c45a',rim='#26303f',pupil=.42)); s.hold=dict(mouth=[.115,-.050]); return s
def coelacanth():
    """declared extinct, was merely asleep"""
    s=Fish('coelacanth'); s.body([(0,.030,-.058,-.022,.040),(.03,.068,-.092,-.042,.064),(.07,.104,-.120,-.054,.082),(.125,.132,-.140,-.050,.096),(.20,.156,-.158,-.018,.108),(.32,.168,-.168,0,.110),(.46,.160,-.160,0,.098),(.60,.134,-.134,0,.076),(.72,.104,-.104,0,.050),(.82,.074,-.074,0,.028),(.885,.046,-.046,0,.011)],
        [0,.014,.040,.078,.125,.170,.225,.28,.35,.43,.52,.61,.69,.76,.83,.885],(.125,.020,1.0),(.225,.040,.018),lip=.0125,e=(.86,.86))
    s.eye(.112,.040,.036,lid=.44,tilt=-.10,low=.24); s.tail([(.968,.040),(.992,.022),(1.0,0),(.992,-.022),(.968,-.040)],7,part='tuft',thick=.009,dip=.12,seg=2,h=.030)
    for low,ch in ((False,'lobU'),(True,'lobD')): s.crest(.680,.872,[(0,.050,.030),(.25,.098,.052),(.7,.112,.076),(1,.066,.090)],12,low=low,part='tail',chart=ch,dip=.12,thick=.012,seg=3)
    s.crest(.285,.395,[(0,.110,.020),(.3,.152,.050),(.7,.128,.074),(1,.052,.070)],8,dip=.28,thick=.012,seg=3)
    def lobe(p,d,L,r,R,up,part='lobe',mirror=True,flap=1.,n=9,spread=78,cup=.15):
        """fin on a fleshy arm: scaly stalk, then a round fan"""
        p,d=np.asarray(p,float),unit(d); u=unit(np.asarray(up,float)-d*np.dot(up,d)); nn=np.cross(d,u); q=[p+d*L*t for t in (0,.35,.72,1)]; ng=7; P=[];Q=[];A=[];G=[]; rr=[r*1.15,r*1.05,r*.86,r*.62]
        for i,(c,k) in enumerate(zip(q,rr)):
            for j in range(ng+1): a=2*math.pi*j/ng; P.append(c+u*math.cos(a)*k+nn*math.sin(a)*k*.52); Q.append((L*[0,.35,.72,1][i],r*4.6*j/ng)); A.append((i/3,j/ng,0)); G.append((flap*.35*L*i/3 if mirror else 0,0,0))
        s.patch(P,[(i*(ng+1)+j,i*(ng+1)+j+1,(i+1)*(ng+1)+j+1,(i+1)*(ng+1)+j) for i in range(3) for j in range(ng)],Q,A,'stalk',lambda c:c-(p+d*np.dot(c-p,d)),chart='stalk%.2f'%L,g='stalk'+str(len(s.F)),sm=.3,mirror=mirror,rig=G if mirror else None)
        a=np.radians(np.linspace(spread,-spread,n)); o=p+d*L*.80; root=[(.02*math.cos(t)*0+r*.30*math.cos(t),r*.62*math.sin(t)) for t in a]; tip=[(R*(1-.12*abs(t))*math.cos(t*.86)+.012,R*.86*math.sin(t*.86)) for t in a]; s.fin(root,tip,part,part+'%.2f'%L,thick=.010,seg=3,dip=.13,place=lambda q,h:o+d*q[0]+u*q[1]+nn*(h-cup*q[0]**2/R),mirror=mirror,rig=(lambda a:(flap*(.35*L+a[0]*R*.8),0,0)) if mirror else None)
    lobe((s.side(.270,-.060)-.020,.270,-.060),(.62,1,-.42),.105,.040,.110,(0,.42,1)); lobe((s.side(.470,-.115)-.020,.470,-.115),(.45,1,-.70),.090,.034,.090,(0,.7,1),flap=.7)
    lobe((0,.545,.130),(0,1,.72),.090,.036,.092,(0,-.72,1),mirror=False,cup=0); lobe((0,.620,-.112),(0,1,-.72),.085,.034,.088,(0,.72,1),mirror=False,cup=0)
    def pat(c,D):
        b=blobs(D,.070,(.14,.36),4,p=.72); c=mix(c,'#f4f1e2',.90*ss(-.002,.002,b)*ss(.06,.12,D.y)); b=blobs(D,.034,(.10,.24),9,p=.5); c=mix(c,'#d6e4e4',.75*ss(-.0015,.0015,b)); n=vn(D.y*12,D.b*14,2); return mix(c,'#1d2f5e',.45*ss(.56,.70,n)*ss(-.3,.1,D.a))
    coat(s,['#a9bfd6',(-.60,.14,'#6f92bc'),(-.15,.16,'#41679f'),(.30,.16,'#2f4f8a'),(.75,.14,'#243c70')],pat,.050,cheek=(.175,-.050,.06,'#8fa6cc',.5),rim=.40,light=.30,var=.16,edge=.34)
    def spk(c,D): d=np.hypot((D.c-np.floor(D.c)-.5)*.7,(D.a*4-np.floor(D.a*4)-.5)); return mix(c,'#f0f0e4',.80*(1-ss(.16,.22,d))*ss(.1,.2,D.a)*ss(.9,.8,D.a)*(hsh(np.floor(D.c),np.floor(D.a*4),3)>.45))
    f=finpaint('#2c4a84','#6f9ccc',rim='#cfe0ea',rimw=.06,mark=spk); st=lambda D:planes(mix(mix('#35568f','#4a74ac',ss(.0,1,D.a)),'#f0eedf',.85*ss(-.03,.03,vn(D.a*6+D.y*21,D.b*7,5)-.66)),D,1.1); fins(s,fin=f,tail=f,tuft=finpaint('#35568f','#9cc0dc',rim='#eef4ee'),lobe=f,stalk=st,lips=flat('#7f9cc4'),gums=flat('#6a3a5a',.6),eye=iris('#c8f06a',rim='#16243f',pupil=.48)); return s
# ================================================================ the third shoal
def onmouth(s,q,up,n=60,inset=.95):
    """a place on the gum line, q 0 (front) … 1 (corner): point and how much of the opening it follows"""
    L=resample([(0,s.y0-.35*float(s.wid(s.y0)))]+[(float(s.wid(y)),y) for y in np.linspace(s.y0,s.ym,9)],n); x,y=L[int(q*(n-1))]; fr=max(0,min(1,(s.ym-y)/(s.ym-s.y0))); return np.array([max(.004,x*inset),y if up else s.ym-(s.ym-y)*s.kl,float(s.mid(max(s.y0,y)))-(0 if up else s.gap*fr)]),fr
def fangs(s,up,lo,r=.009,lean=.05,part='tooth',root=.005):
    """teeth along both jaws: (place 0 … 1, height)"""
    for row,u in ((up,1),(lo,0)):
        for q,h in row: p,fr=onmouth(s,q,u,inset=.90); s.cone(p+[0,.004,root if u else 0],(.05,lean,-1 if u else 1),r,h,4,part,turn=.78,rig=(0,0 if u else fr,0))
def goby():
    """sits on a stone and watches the traffic: everything above the chin is eyes"""
    s=Fish('goby'); s.body([(0,.008,-.048,-.028,.040),(.025,.034,-.068,-.044,.066),(.065,.066,-.084,-.048,.088),(.115,.088,-.092,-.040,.102),(.18,.100,-.098,-.016,.106),(.27,.098,-.100,-.002,.094),(.40,.086,-.088,0,.072),(.55,.070,-.070,.002,.050),(.70,.054,-.054,.002,.030),(.80,.048,-.048,.002,.012)],
        [0,.010,.032,.065,.115,.16,.20,.245,.30,.38,.47,.56,.65,.73,.80],(.115,.012,1.03),(.245,.036,.012),lip=.0125,e=(.74,.80))
    s.eye(0,0,.050,lid=.34,tilt=.10,low=.12,bulge=.80,at=((.044,.122,.102),(1,-.38,.30),True),sink=0,socket=1.0); s.ball((.036,.136,.090),.046,8,'brow',mirror=True,sq=(1,1.15,.9),sm=.4,rows=5)
    s.tail([(.955,.078),(.988,.046),(1.0,0),(.988,-.046),(.955,-.078)],11,thick=.009,dip=.14,seg=2)
    s.crest(.265,.405,[(0,.066,.004),(.22,.118,.030),(.55,.100,.052),(1,.022,.050)],7,dip=.40,thick=.010); s.crest(.440,.745,[(0,.070,.018),(.14,.096,.036),(.75,.084,.060),(1,.044,.066)],13,chart='dor2',dip=.16,thick=.008,seg=2); s.crest(.475,.735,[(0,.050,.014),(.14,.072,.030),(.75,.066,.054),(1,.034,.060)],11,low=True,chart='anal',dip=.16,thick=.008,seg=2)
    s.pair(.280,-.026,[(.052,.076),(.110,.068),(.142,.012),(.116,-.048),(.046,-.062)],10,.070,.95,.10,cup=.4,thick=.008,dip=.13); s.pair(.232,-.088,[(.080,.020),(.112,.0),(.066,-.024)],5,.026,.35,.80,chart='pel',thick=.006,seg=2,flap=.3)
    def pat(c,D):
        n=vn(D.y*15,D.b*19,3)*.6+vn(D.y*37,D.b*44,8)*.4; c=mix(c,'#7d5a3c',.70*ss(.54,.62,n)*ss(-.35,-.05,D.a)); c=mix(c,'#fff0c8',.65*ss(.40,.31,n)*ss(-.3,.0,D.a))
        for y in (.30,.42,.54,.66,.765): c=mix(c,'#5a3f34',.80*(1-ss(.021,.030,np.hypot((D.y-y)*.95,(D.a+.02)*.055)*(1+.25*(vn(D.y*40,D.b*40,2)-.5)))))
        for y,z,w in ((.165,-.030,.0075),(.185,-.052,.0065),(.140,-.060,.006)): c=mix(c,'#62c9c4',.85*line(D.z-z-.35*(D.y-y),w)*ss(.050,.036,np.abs(D.y-y)))
        return c
    coat(s,['#fff6e0',(-.50,.10,'#f8e6be'),(-.12,.10,'#e3c48c'),(.30,.12,'#c69f68'),(.75,.12,'#a37c4e')],pat,.038,cheek=(.175,-.040,.055,'#ffb48a',.55),rim=.18,light=.14,edge=.26)
    def bars(c,D): return mix(c,'#8a5f3c',.75*(1-ss(.20,.27,np.abs(np.mod(D.a*3.1+.12*np.sin(D.c*2),1)-.5)))*ss(.06,.14,D.a)*ss(.97,.9,D.a))
    f=finpaint('#d3ae78','#fbe3b0',rim='#fff3d2',mark=bars); fins(s,fin=f,tail=f,pec=finpaint('#d9ac74','#ffe6b6',mark=bars),brow=lambda D:planes(mix('#c79f68','#8d6a48',.8*ss(.52,.62,vn(D.y*36,D.x*36+D.z*20,4))),D),lips=flat('#e8b88a'),eye=iris('#ffcf5a',rim='#5a3a2c',pupil=.50)); return s
def mullet():
    """keeps its nose down and its stripes straight"""
    s=Fish('mullet'); s.body([(0,.020,-.030,-.014,.040),(.022,.038,-.050,-.022,.062),(.050,.052,-.062,-.018,.074),(.11,.072,-.080,-.010,.086),(.20,.094,-.100,-.004,.092),(.34,.108,-.116,0,.088),(.50,.096,-.102,.002,.068),(.65,.066,-.068,.003,.042),(.76,.045,-.045,.003,.022),(.825,.046,-.044,.003,.008)],
        [0,.010,.028,.050,.090,.135,.180,.215,.27,.35,.44,.54,.64,.72,.775,.825],(.050,.008,.98),(.215,.032,.011),lip=.0095,e=(.70,.86))
    s.eye(.096,.012,.030,lid=.26,tilt=-.05,low=.20); s.tail([(1.0,.138),(.950,.074),(.908,0),(.950,-.074),(1.0,-.142)],13,thick=.008,dip=.05,seg=2)
    s.crest(.392,.468,[(0,.084,.006),(.30,.098,.026),(1,.024,.046)],5,dip=.38,thick=.010); s.crest(.600,.690,[(0,.074,.022),(.25,.080,.034),(1,.026,.050)],7,chart='dor2',dip=.12,thick=.008); s.crest(.585,.695,[(0,.064,.022),(.25,.074,.034),(1,.024,.050)],8,low=True,chart='anal',dip=.12,thick=.008)
    s.pair(.236,.018,[(.070,.040),(.118,.026),(.110,-.004),(.050,-.030)],7,.038,.70,.05,thick=.006); s.pair(.345,-.104,[(.066,.018),(.088,-.002),(.050,-.024)],5,.024,.45,.8,chart='pel',thick=.005,seg=2,flap=.4)
    Z=.040
    def pat(c,D):
        for i in range(-2,4): z=i*Z; c=mix(c,'#4a6472',.80*line(D.b-z-.0022*np.sin(D.y*70+i),.0135*(1-.45*ss(.55,.8,D.y)),.0022)*ss(.235,.275,D.y)*ss(.80,.72,D.y)*ss(.90,.72,D.a)*(1 if i>-2 else .45))
        return mix(c,'#e9c36a',.70*ss(.036,.014,np.hypot(D.y-.180,D.z-.004)))
    coat(s,['#fffaf0',(-.52,.10,'#f2f0e6'),(-.12,.10,'#d6e0df'),(.26,.10,'#a9bfc4'),(.62,.10,'#7894a0'),(.86,.08,'#567484')],pat,Z,lambda D:ss(-.8,-.45,D.a),cheek=(.150,-.036,.050,'#ffd0b0',.55),rim=.52,var=.20,light=.42)
    f=finpaint('#7f979c','#c8d6d0',rim='#5b757e',rimw=.08); fins(s,fin=f,tail=finpaint('#637f8a','#a9bfc0',rim='#465f6c',rimw=.10),pec=finpaint('#8ba2a4','#dde4d8'),lips=flat('#d9c8b6'),eye=iris('#f0d58c',pupil=.54)); return s
def barracuda():
    """smiles first, asks later"""
    s=Fish('barracuda'); s.body([(0,.006,-.014,-.004,.011),(.03,.018,-.027,-.012,.021),(.075,.029,-.041,-.018,.030),(.135,.042,-.053,-.018,.040),(.21,.055,-.062,-.004,.047),(.38,.064,-.071,0,.050),(.56,.058,-.063,0,.042),(.71,.042,-.045,0,.028),(.80,.030,-.031,0,.015),(.850,.033,-.033,0,.007)],
        [0,.012,.034,.065,.100,.135,.172,.212,.27,.35,.44,.53,.62,.71,.78,.850],(.135,.020,1.16),(.212,.026,.008),lip=.0060)
    s.eye(.150,.014,.0265,lid=.50,tilt=-.26,low=.10); s.tail([(1.0,.142),(.955,.078),(.918,0),(.955,-.078),(1.0,-.142)],13,thick=.008,dip=.06,seg=2)
    s.crest(.405,.480,[(0,.058,.008),(.3,.066,.026),(1,.014,.044)],5,dip=.36,thick=.008); s.crest(.655,.735,[(0,.072,.024),(.25,.078,.038),(1,.020,.056)],7,chart='dor2',dip=.12,thick=.007); s.crest(.660,.740,[(0,.068,.024),(.25,.074,.038),(1,.020,.056)],7,low=True,chart='anal',dip=.12,thick=.007)
    s.pair(.236,-.020,[(.060,.026),(.092,.012),(.076,-.014),(.030,-.024)],6,.030,.6,.15,thick=.005,seg=2); s.pair(.375,-.062,[(.050,.014),(.064,-.004),(.036,-.018)],5,.020,.4,.9,chart='pel',thick=.004,seg=2,flap=.4)
    fangs(s,[(.06,.022),(.20,.026),(.33,.017),(.46,.018),(.59,.013),(.72,.010)],[(.10,.034),(.26,.020),(.39,.026),(.52,.016),(.65,.018)],.0066,.10)
    def pat(c,D):
        t=(D.y-.235)*30-1.1*D.a; w=.24*(.55+.6*hsh(np.round(t),3.)); c=mix(c,'#35505f',.80*(1-ss(w-.07,w+.07,np.abs(t-np.round(t))))*ss(-.06,.18,D.a)*ss(.225,.25,D.y)*ss(.83,.76,D.y))
        for y,a,q in ((.60,-.34,.013),(.655,-.22,.010),(.705,-.45,.012),(.745,-.20,.009),(.555,-.58,.009),(.49,-.40,.007)): c=mix(c,'#26323e',.85*(1-ss(q-.002,q+.002,np.hypot(D.y-y,(D.a-a)*.055)*(1+.3*(vn(D.y*60,D.b*60,3)-.5)))))
        return c
    coat(s,['#fffdf6',(-.42,.10,'#f0f4f0'),(-.02,.10,'#cfdcdf'),(.30,.12,'#94b0b8'),(.66,.12,'#5f8290'),(.88,.08,'#466675')],pat,.026,cheek=(.180,-.026,.036,'#f3cdb0',.45),rim=.26,light=.30)
    f=finpaint('#4f6d7a','#9fb8bc',rim='#eef2ea',rimw=.07); fins(s,fin=f,tail=finpaint('#3f5a68','#7e9aa2',rim='#f0f2ea',rimw=.07),pec=finpaint('#7c98a0','#d0dcd8'),lips=flat('#8ba4aa'),tooth=flat('#fffbee'),gums=flat('#8a4450',.6),eye=iris('#ffd76a',rim='#26323e',pupil=.46)); return s
def redfish():
    """wide-eyed from the dark: everything up here is so bright"""
    s=Fish('redfish'); s.body([(0,.010,-.052,-.040,.030),(.026,.044,-.080,-.060,.050),(.070,.088,-.102,-.062,.066),(.118,.124,-.116,-.048,.077),(.20,.160,-.134,-.014,.088),(.32,.168,-.142,0,.086),(.47,.134,-.116,.002,.064),(.61,.082,-.072,.003,.037),(.71,.050,-.044,.003,.019),(.785,.050,-.044,.003,.008)],
        [0,.012,.036,.070,.118,.160,.205,.250,.31,.39,.47,.56,.65,.725,.785],(.118,.014,1.12),(.250,.040,.013),lip=.0095)
    s.eye(.130,.052,.052,lid=.24,tilt=-.08,low=.20,bulge=.72,out=.35); s.tail([(.995,.128),(.970,.066),(.955,0),(.970,-.066),(.995,-.126)],12,thick=.009,dip=.10,seg=2)
    s.crest(.215,.500,[(0,.052,.004),(.16,.104,.020),(.42,.116,.034),(.8,.076,.040),(1,.050,.036)],12,dip=.46,thick=.012); s.crest(.510,.665,[(0,.078,.018),(.30,.112,.040),(1,.034,.060)],9,chart='dor2',dip=.12); s.crest(.520,.645,[(0,.062,.010),(.2,.096,.030),(.6,.074,.046),(1,.026,.050)],7,low=True,chart='anal',dip=.24,thick=.010)
    s.pair(.272,-.044,[(.070,.060),(.124,.052),(.146,.008),(.112,-.040),(.044,-.050)],9,.056,.80,.15,thick=.007); s.pair(.310,-.128,[(.084,.020),(.110,-.004),(.066,-.028)],6,.026,.45,.8,chart='pel',thick=.006,seg=2,flap=.5)
    for y,z,d,h in ((.236,.052,(.45,1,.30),.032),(.246,.012,(.50,1,.05),.036),(.236,-.040,(.45,1,-.25),.026)): s.cone((s.side(min(y,.232),z)+.008,y,z),d,.010,h,4,'spike',turn=.78)
    s.cone((0,.010,-.070),(0,-.8,-1),.014,.022,4,'chin',mirror=False,turn=.78,rig=(0,.8,0))
    def pat(c,D):
        n=vn(D.y*9,D.b*7,4); 
        for y,w in ((.33,.030),(.47,.028),(.60,.024),(.73,.018)): c=mix(c,'#b23a30',.45*(1-ss(w*.6,w,np.abs(D.y-y+.05*D.a)*(1+.4*(n-.5))))*ss(-.05,.30,D.a))
        for a in (-.55,.05,.6): c=mix(c,'#c2452f',.55*line(np.arctan2(D.z-.040,D.y-.100)-a,.16,.05)*ss(.066,.080,np.hypot(D.y-.130,D.z-.052))*ss(.236,.215,D.y)*ss(.075,.09,D.y))
        return c
    coat(s,['#fff2e6',(-.55,.12,'#ffdcc8'),(-.20,.12,'#ffb08a'),(.15,.12,'#f7804f'),(.55,.12,'#e65f38'),(.86,.10,'#c9472f')],pat,.036,cheek=(.200,-.048,.055,'#ff8f78',.75),rim=.28,light=.26,lat=(lambda y:.050+.036*np.sin(np.clip((y-.2)/.6,0,1)*math.pi)-.044*ss(.45,.8,y),'#ffd9b8',.55,.006))
    f=finpaint('#df5636','#ffa878',rim='#ffe2c4',rimw=.07); fins(s,fin=f,tail=finpaint('#d64f33','#ff9668',rim='#ffd8b8'),pec=finpaint('#ef7449','#ffc8a0'),spike=lambda D:planes(mix('#e8744c','#fff0dc',ss(0,.8,D.a)),D),chin=flat('#f29a78'),lips=flat('#ffb59a'),eye=iris('#7a4a6a',rim='#7a2a26',pupil=.70)); return s
def grouper():
    """opens its mouth and the neighbourhood goes quiet"""
    s=Fish('grouper'); s.body([(0,.006,-.056,-.042,.044),(.030,.050,-.096,-.072,.076),(.080,.096,-.126,-.086,.098),(.150,.140,-.146,-.076,.114),(.24,.180,-.164,-.014,.128),(.36,.196,-.174,0,.126),(.50,.172,-.152,.002,.100),(.64,.120,-.108,.003,.064),(.75,.080,-.074,.003,.036),(.825,.076,-.070,.003,.015)],
        [0,.012,.036,.072,.110,.150,.190,.235,.280,.34,.42,.50,.59,.68,.755,.825],(.150,.030,1.10),(.280,.044,.016),lip=.0165,e=(.86,.86))
    s.eye(.140,.068,.034,lid=.60,tilt=.10,low=.26); s.tail([(.955,.108),(.988,.064),(1.0,0),(.988,-.064),(.955,-.108)],13,thick=.012,dip=.10,seg=2)
    s.crest(.265,.520,[(0,.038,.004),(.16,.080,.022),(.4,.086,.032),(1,.060,.034)],11,dip=.42,thick=.013); s.crest(.530,.745,[(0,.070,.018),(.40,.116,.050),(.75,.106,.070),(1,.044,.070)],12,chart='dor2',dip=.10,thick=.010); s.crest(.575,.735,[(0,.054,.014),(.40,.106,.046),(.75,.094,.064),(1,.036,.064)],9,low=True,chart='anal',dip=.10,thick=.010)
    s.pair(.300,-.050,[(.066,.076),(.128,.072),(.166,.014),(.136,-.050),(.052,-.066)],10,.070,.85,.18,cup=.45,thick=.010); s.pair(.300,-.146,[(.084,.026),(.118,-.002),(.080,-.034)],6,.034,.45,.8,chart='pel',thick=.009,seg=2,flap=.4)
    fangs(s,[(.10,.018),(.22,.014),(.36,.012),(.50,.012)],[(.14,.018),(.28,.013),(.42,.012)],.008)
    def pat(c,D):
        for y,a,q in ((.325,.55,.050),(.47,.62,.046),(.60,.55,.040),(.395,.05,.046),(.535,.02,.042),(.665,.02,.032),(.33,-.42,.040),(.47,-.45,.040),(.60,-.46,.032),(.725,.52,.024),(.235,.52,.030)):
            d=np.hypot((D.y-y)*(1+.25*np.sin(y*50)),(D.a-a)*.170)*(1+.85*(vn(D.y*24,D.b*24,5)-.5)+.35*(vn(D.y*60,D.b*60,7)-.5)); c=mix(c,'#f1d8a8',.78*(1-ss(q*.72,q*.80,d)))
        c=mix(c,'#3f2a26',.75*(1-ss(.026,.034,np.hypot(D.y-.770,(D.a-.72)*.05)))); b=blobs(D,.030,(.10,.22),6,p=.55); c=mix(c,'#5a3a2a',.70*ss(-.0012,.0012,b)*ss(-.35,-.1,D.a))
        for a in (-.10,.45,-.75): c=mix(c,'#5d3c2b',.55*line(np.arctan2(D.z-.068,D.y-.140)-a,.17,.05)*ss(.048,.058,np.hypot(D.y-.140,D.z-.068))*ss(.275,.24,D.y)*ss(.150,.165,D.y))
        return c
    coat(s,['#fdeccd',(-.62,.12,'#e9c795'),(-.20,.14,'#b98556'),(.25,.14,'#96623f'),(.75,.12,'#744a35')],pat,.032,cheek=(.215,-.070,.062,'#e08a62',.60),rim=.20,light=.14)
    def mk(c,D): return mix(c,'#f3dcae',.80*ss(-.004,.004,.24-np.hypot((D.c*.5-np.floor(D.c*.5)-.5)*1.1,D.a*2.6-np.floor(D.a*2.6)-.5))*ss(.1,.2,D.a)*ss(.9,.8,D.a))
    f=finpaint('#80543a','#b98a5a',rim='#f4dcae',rimw=.07,mark=mk); fins(s,fin=f,tail=f,pec=finpaint('#a06a44','#dcae78',rim='#f6e0b6'),lips=flat('#d9a27a'),tooth=flat('#fff6e2'),gums=flat('#8a3f48',.6),eye=iris('#f0a83e',rim='#3a2420',pupil=.50)); return s
def triggerfish():
    """pushes up one finger and is not to be moved"""
    s=Fish('triggerfish'); s.body([(0,.014,-.034,-.012,.026),(.028,.036,-.058,-.014,.044),(.09,.088,-.108,-.010,.062),(.19,.158,-.176,-.004,.082),(.30,.208,-.228,0,.092),(.40,.216,-.240,0,.090),(.52,.184,-.192,.002,.072),(.64,.116,-.116,.002,.044),(.73,.066,-.062,.002,.024),(.80,.064,-.060,.002,.010)],
        [0,.010,.026,.060,.105,.155,.205,.26,.32,.385,.45,.52,.59,.66,.73,.80],(.026,.018,1.0),(.26,0,0),e=(.86,.86),lip=.0170,sm=.26)
    s.eye(.232,.108,.040,lid=.30,tilt=.12,low=.16); s.tail([(1.0,.118),(.980,.060),(.975,0),(.980,-.060),(1.0,-.118)],11,thick=.011,dip=.06,seg=2)
    s.crest(.300,.405,[(0,.150,.060),(.34,.096,.058),(.68,.050,.040),(1,.006,.014)],4,dip=.30,thick=.012); s.tube([(0,.298,.196),(0,.306,.250),(0,.322,.310),(0,.346,.372)],[.0200,.0165,.0115,.0020],6,'spine',ref=(1,0,0),sm=.2); s.crest(.470,.725,[(0,.076,.030),(.14,.126,.060),(.5,.098,.066),(1,.034,.048)],16,chart='dor2',dip=.06,thick=.009); s.crest(.485,.725,[(0,.070,.030),(.14,.118,.060),(.5,.092,.066),(1,.032,.048)],15,low=True,chart='anal',dip=.06,thick=.009)
    s.pair(.292,-.020,[(.046,.048),(.086,.044),(.100,.004),(.078,-.036),(.032,-.040)],8,.052,1.0,.0,cup=.4,thick=.007); s.cone((0,.415,-.228),(0,.55,-1),.022,.046,4,'keel',mirror=False,turn=.78)
    def pat(c,D):
        # clean fields of colour: yellow net over the shoulders, a white belly full of moons, a band across the nose
        n=.006*np.sin(D.y*60); sad=ss(-.004,.004,(D.z-.120+n)-1.1*np.abs(D.y-.40)*.55)*ss(.265,.275,D.y); c=mix(c,'#ffc93c',sad); b=blobs(D,.034,(.26,.36),7,jit=.35); c=mix(c,'#26284e',.95*ss(-.0012,.0012,b)*sad)
        for y,z,q in ((.290,-.085,.036),(.375,-.050,.038),(.460,-.075,.036),(.335,-.165,.034),(.425,-.165,.036),(.515,-.140,.028),(.545,-.055,.028),(.225,-.120,.026),(.262,-.012,.0),(.610,-.075,.020),(.600,-.012,.018),(.385,-.222,.020)):
            if q: d=np.hypot(D.y-y,D.z-z)*(1+.10*(vn(D.y*30,D.z*30,2)-.5)); c=mix(c,'#4fb6d8',1-ss(q-.0015,q+.0015,d)); c=mix(c,'#fffaea',1-ss(q-.0075,q-.0045,d))
        w=D.y-.105-.32*D.z; c=mix(c,'#fff0c4',1-ss(.0105,.0135,np.abs(w))); c=mix(c,'#ff9330',ss(.054,.050,D.y-.10*np.abs(D.z))); c=mix(c,'#ffc93c',(1-ss(.0085,.0115,np.abs(D.y-.735))))
        return c
    coat(s,['#2f3a78',(-.40,.20,'#2b3470'),(.30,.20,'#262c60'),(.80,.14,'#1f2450')],pat,.040,lambda D:ss(.27,.31,D.y),edge=0,rim=.30,light=.16,wob=.02)
    f=finpaint('#ffc84a','#ffdf86',rim='#2f93c4',rimw=.11,ray='#f0a83a'); fins(s,fin=f,tail=finpaint('#ffb93c','#ffe28a',rim='#26284e',rimw=.13),pec=finpaint('#ffc650','#fff0c0'),keel=lambda D:planes(mix('#2b3470','#ffc93c',ss(.3,.9,D.a)),D),spine=lambda D:planes(mix('#ff9a30','#fff0c4',ss(.35,1,D.a)),D,1.2),lips=flat('#ff8a2a'),eye=iris('#ffb13a',rim='#15183a',pupil=.52)); return s
def flyingfish():
    """took the fish out of water literally"""
    s=Fish('flyingfish'); s.body([(0,.014,-.020,-.004,.018),(.026,.034,-.040,-.010,.034),(.060,.048,-.054,-.010,.046),(.13,.064,-.068,-.004,.057),(.28,.072,-.080,0,.062),(.46,.064,-.070,0,.050),(.62,.044,-.048,0,.032),(.74,.029,-.031,0,.016),(.800,.031,-.031,0,.007)],
        [0,.010,.030,.052,.090,.130,.170,.205,.26,.34,.43,.52,.61,.69,.75,.800],(.052,.012,1.05),(.205,.028,.010),lip=.0070,e=(.72,.90))
    s.eye(.098,.016,.037,lid=.16,tilt=.10,low=.08); s.tail([(.955,.120),(.912,.056),(.885,-.006),(.930,-.090),(1.0,-.196)],13,thick=.008,dip=.05,seg=2)
    s.crest(.590,.740,[(0,.062,.020),(.25,.066,.036),(1,.018,.050)],9,dip=.12,thick=.007,seg=2); s.crest(.625,.740,[(0,.050,.020),(.25,.054,.034),(1,.016,.046)],7,low=True,chart='anal',dip=.12,thick=.007,seg=2)
    n=13; u=np.linspace(0,1,n); a=np.radians(30-62*u); R=np.interp(u,[0,.12,.35,.7,1],[.440,.485,.460,.330,.170]); root=[(0,q) for q in np.linspace(.024,-.022,n)]; tip=[(q*math.cos(t),q*math.sin(t)) for q,t in zip(R,a)]; wing(s,(s.side(.222,.018)-.008,.222,.018),(.66,.72,.20),(-.40,.30,.87),root,tip,'wing',cup=.16,flap=.42,thick=.008,seg=4,dip=.045)
    n=8; u=np.linspace(0,1,n); a=np.radians(26-62*u); R=np.interp(u,[0,.2,.5,1],[.200,.220,.180,.080]); wing(s,(s.side(.500,-.030)-.006,.500,-.030),(.62,.76,-.08),(-.40,.30,.87),[(0,q) for q in np.linspace(.015,-.015,n)],[(q*math.cos(t),q*math.sin(t)) for q,t in zip(R,a)],'wing2',cup=.10,flap=.3,thick=.006,seg=3,dip=.06)
    def pat(c,D): c=mix(c,'#8fe0e0',.80*line(D.a-.14-.03*np.sin(D.y*12),.10,.05)*ss(.19,.24,D.y)*ss(.80,.68,D.y)); return c
    coat(s,['#fffaf0',(-.45,.10,'#eef2ee'),(-.08,.08,'#c9dce4'),(.16,.07,'#4f8fbe'),(.50,.10,'#2f69a4'),(.84,.10,'#254f88')],pat,.036,cheek=(.155,-.028,.040,'#ffc6a4',.55),rim=.26,light=.36)
    def mk(c,D): d=np.hypot((D.c-np.floor(D.c)-.5)*.55,(D.a*6-np.floor(D.a*6)-.5)); return mix(c,'#1f4a80',.80*(1-ss(.18,.25,d))*ss(.22,.3,D.a)*ss(.90,.84,D.a))
    f=finpaint('#3f76aa','#9cc8dc',rim='#e4f2f0'); w=finpaint('#3a72ac','#8fc6e0',mid='#5a9cc8',rim='#f0faf4',rimw=.055,mark=mk,ray='#27568e',rayw=.16); fins(s,fin=f,tail=finpaint('#2f69a4','#6fa8cc',rim='#234c80',rimw=.10),wing=w,wing2=w,lips=flat('#8fb2c6'),eye=iris('#ffe08a',rim='#22406a',pupil=.60)); return s
def skirt(s,y0,y1,shape,n,chart,part='fin',z=0.,back=.030,droop=.20,wave=0.,**k):
    """fin that runs along the edge of a flat body: shape = (place along the edge, width)"""
    W=lambda y:float(s.wid(min(y,s.yend))); yy=np.linspace(y0,y1,n); S=np.asarray(shape,float); a=np.interp(np.linspace(0,1,n),S[:,0],S[:,1]); s.fin([(y,W(y)-.012) for y in yy],[(y+back,W(y)+q) for y,q in zip(yy,a)],part,chart,place=lambda q,h:np.array([q[1],q[0],z+h+max(0,q[1]-W(q[0]))*(wave*math.sin(q[0]*42)-droop)]),mirror=True,**k)
def halibut():
    """a barn door with an opinion about it"""
    s=Fish('halibut'); s.body([(0,.013,-.012,.000,.018),(.028,.026,-.018,.000,.040),(.075,.040,-.023,.002,.070),(.17,.050,-.026,.003,.118),(.31,.056,-.028,.004,.162),(.45,.054,-.027,.004,.172),(.59,.044,-.023,.004,.128),(.71,.032,-.018,.004,.066),(.785,.025,-.015,.004,.036),(.850,.024,-.014,.004,.040)],
        [0,.012,.032,.058,.085,.130,.175,.215,.28,.36,.45,.54,.63,.71,.785,.850],(.085,.010,1.08),(.215,.036,.006),e=(.80,.70),lip=.0075)
    top=lambda x,y:float(s.mid(y))+(float(s.top(y))-float(s.mid(y)))*max(0,1-(abs(x)/float(s.wid(y)))**(2/.8))**.5
    for x,y,tl in ((-.026,.098,.1),(.034,.124,-.1)): s.eye(y,0,.0275,lid=.50,tilt=tl,bulge=.80,at=((x,y,top(x,y)+.004),(x*1.2,-.10,1),False,(0,-1,0)),sink=0)
    skirt(s,.120,.750,[(0,.018),(.25,.052),(.52,.092),(.80,.048),(1,.016)],23,'frill',z=.004,thick=.006,seg=2,dip=.18)
    n=11; z=np.linspace(1,-1,n); s.fin([(.838,.034*q) for q in z],resample([(1.0,.150),(.972,.080),(.962,0),(.972,-.080),(1.0,-.150)],n),'tail','tail',thick=.007,seg=2,dip=.08,place=lambda q,h:np.array([q[1],q[0],.004+h]))
    s.pair(.236,.020,[(.070,.026),(.096,.008),(.078,-.016),(.034,-.022)],6,.026,.3,-.25,cup=.2,thick=.004,seg=2)
    def pat(c,D):
        up=ss(-.02,.10,D.a); q=np.abs(D.x); n=vn(D.y*11,D.x*14,3)*.55+vn(D.y*27,D.x*33,6)*.45; c=mix(c,'#3d4630',.62*up*ss(.53,.61,n)); c=mix(c,'#b7b27a',.55*up*ss(.40,.31,n))
        for y,x,r in ((.30,.090,.026),(.43,.055,.022),(.47,.120,.026),(.58,.070,.022),(.385,.140,.018),(.22,.062,.018),(.67,.030,.015),(.54,.022,.014)):
            d=np.hypot(D.y-y,q-x)*(1+.8*(vn(D.y*34,q*34,5)-.5)); c=mix(c,'#f0e2b2',.80*up*(1-ss(r*.72-.003,r*.72+.004,d))*ss(r*.34,r*.46,d+.4*r*vn(D.y*60,q*60,2)))
        return mix(c,'#d9cf98',.75*up*line(q,.0070,.0018)*ss(.205,.225,D.y)*ss(.84,.80,D.y))
    coat(s,['#fffaf0',(-.30,.10,'#f0e8d0'),(-.10,.05,'#8f8c5a'),(.45,.16,'#7d7f50'),(.85,.15,'#666c44')],pat,.020,lambda D:ss(0,.2,D.a),wob=.05,rim=.18,light=.12)
    def band(c,D): return mix(c,'#414a32',.80*ss(.0,.010,blobs(type('d',(),dict(y=D.c*.05,b=D.a*.09,z=0*D.y)),.050,(.16,.34),6,p=.7)))
    f=finpaint('#74764a','#b0a870',rim='#ded6a0',mark=band); fins(s,fin=f,tail=f,pec=finpaint('#8c8a58','#c8c088'),lips=flat('#b8ac7a'),eye=iris('#f2c04a',pupil=.50)); return s
def moray():
    """lives in a wall, opens the door with its mouth"""
    s=Fish('moray'); s.body([(0,.012,-.022,-.008,.015),(.018,.026,-.036,-.014,.026),(.045,.040,-.050,-.018,.036),(.080,.056,-.060,-.018,.045),(.130,.078,-.072,-.004,.053),(.20,.084,-.078,0,.054),(.34,.074,-.074,0,.047),(.54,.060,-.062,0,.036),(.74,.044,-.046,0,.024),(.89,.026,-.028,0,.013),(.975,.010,-.012,0,.004)],
        [0,.010,.026,.052,.086,.115,.145,.180,.23,.29,.36,.43,.50,.57,.64,.71,.78,.85,.92,.975],(.086,.032,1.03),(.180,0,0),lip=.0072)
    s.eye(.062,.016,.0200,lid=.36,tilt=-.24,low=.14); s.crest(.120,.965,[(0,.008,.01),(.10,.044,.018),(.6,.050,.022),(.93,.034,.030),(1,.014,.03)],29,dip=.14,thick=.007,seg=2); s.crest(.44,.965,[(0,.008,.01),(.12,.036,.018),(.6,.042,.022),(.93,.032,.030),(1,.014,.03)],19,low=True,chart='anal',dip=.14,thick=.007,seg=2)
    s.fin([(.950,.010),(.957,.004),(.957,-.004),(.950,-.010)],[(.985,.030),(1.0,.012),(1.0,-.012),(.985,-.030)],'fin','tailtip',thick=.004,seg=1)
    s.tube([(.007,.004,.014),(.011,-.009,.026)],[.0044,.0036],5,'nostril',mirror=True); s.tube([(.014,.054,.040),(.017,.046,.056)],[.0046,.0034],5,'nostril',mirror=True)
    fangs(s,[(.08,.021),(.24,.017),(.40,.015),(.56,.012)],[(.12,.021),(.28,.016),(.44,.013),(.60,.011)],.0052,.12)
    V=np.asarray(s.V); V[:,0]+=.020*np.sin(V[:,1]*9.0); s.V=[tuple(v) for v in V]
    def net(c,D,lo=-9):
        # leopard: dark islands, drawn close, with lighter hearts
        b=blobs(D,.040,(.27,.47),3,jit=.62); m=ss(lo,lo+.25,D.a)*(.30+.70*ss(.055,.11,D.y)); c=mix(c,'#4a2c20',.92*ss(-.0012,.0022,b)*m); return mix(c,'#7e4c28',.75*ss(.0070,.0105,b)*m)
    coat(s,['#fbe8b8',(-.55,.14,'#f3cf78'),(-.10,.16,'#eab64c'),(.45,.16,'#dc9c36'),(.85,.12,'#c4822c')],lambda c,D:mix(net(c,D,-.95),'#3a2420',.80*(1-ss(.008,.011,np.hypot(D.y-.172,D.z+.012)))),wob=.05,edge=0)
    def fn(D): c=finpaint('#d2942f','#eebc55',rim='#fbeaa8',rimw=.12,ray='#b87a28')(D); b=blobs(type('d',(),dict(y=D.y,b=D.a*.05,z=0*D.y)),.034,(.30,.44),6,jit=.5); return mix(c,'#5a3422',.85*ss(-.001,.002,b)*ss(.96,.86,D.a))
    fins(s,fin=fn,lips=flat('#e8b75a'),nostril=flat('#ffd36a'),gums=flat('#c4646a',.5),tooth=flat('#fffaf0'),eye=iris('#f8f0d0',rim='#4a2c20',pupil=.42)); return s
def monkfish():
    """nine tenths mouth. The rest is patience and a fishing rod"""
    s=Fish('monkfish'); s.body([(0,.004,-.058,-.030,.140),(.030,.034,-.076,-.044,.196),(.080,.070,-.090,-.052,.238),(.150,.100,-.098,-.040,.258),(.240,.112,-.098,-.016,.240),(.350,.104,-.088,-.002,.184),(.470,.084,-.070,.002,.124),(.610,.062,-.050,.004,.074),(.740,.044,-.036,.004,.040),(.840,.038,-.032,.004,.016)],
        [0,.012,.036,.075,.120,.165,.210,.260,.320,.390,.470,.560,.650,.745,.840],(.165,.050,1.20),(.260,0,0),e=(.70,.80),lip=.0165,sm=.24)
    top=lambda x,y:float(s.mid(y))+(float(s.top(y))-float(s.mid(y)))*max(0,1-(abs(x)/float(s.wid(y)))**(2/.70))**.5
    s.eye(0,0,.034,lid=.46,tilt=.16,low=.16,bulge=.80,at=((.082,.138,top(.082,.138)+.004),(.62,-.42,.66),True),sink=0)
    fangs(s,[(.05,.034),(.14,.046),(.23,.026),(.32,.040),(.42,.024),(.52,.032),(.63,.020),(.74,.024)],[(.08,.050),(.18,.030),(.27,.044),(.37,.026),(.47,.036),(.58,.022),(.69,.026)],.0105,.35)
    P=[(0,.060,.052),(0,.040,.130),(0,-.004,.196),(0,-.058,.222)]; s.tube(bend(P,8),np.linspace(.0095,.0038,8),5,'rod',rig=[(0,0,.010*k) for k in range(8)])
    lf=[(.062,.030),(.090,.012),(.078,-.018),(.040,-.030)]; s.fin([(0,q) for q in np.linspace(.006,-.006,5)],resample(lf,5),'flap','flap',thick=.008,seg=2,dip=.10,place=lambda q,h:np.array([h,-.054-q[0]*.62-q[1]*.3,.224-q[0]*.75+q[1]*.6]),rig=lambda a:(0,0,.08+.03*a[0]))
    for y,h in ((.110,.150),(.200,.105),(.275,.075)): z=float(s.top(y)); s.tube([(0,y,z-.010),(0,y+.008,z+h*.55),(0,y+.026,z+h)],[.0085,.0062,.0018],5,'rod',chart='rod2')
    s.crest(.600,.760,[(0,.056,.020),(.3,.084,.040),(1,.036,.056)],9,dip=.18,thick=.010,seg=2); s.crest(.620,.765,[(0,.050,.020),(.3,.072,.038),(1,.030,.054)],8,low=True,chart='anal',dip=.18,thick=.010,seg=2)
    s.tail([(.960,.090),(.990,.050),(1.0,0),(.990,-.050),(.960,-.090)],10,thick=.011,dip=.14,seg=2)
    s.pair(.345,-.018,[(.050,.076),(.105,.084),(.140,.040),(.140,-.020),(.100,-.066),(.040,-.070)],11,.078,1.5,.12,cup=.2,thick=.011,dip=.12,seg=2)
    # a beard of skin all along the edge
    r=random.Random(5)
    for i in range(11):
        if i<6: p,fr=onmouth(s,.10+i*.155,0); p=p+[.004,-.006,-.020]; d=unit([p[0]*1.6,-.12+.25*(i/5),-.045]); rg=(0,fr,.030)
        else: y=.215+(i-6)*.088; p=np.array([s.side(y,-.030)-.006,y,-.030]); d=unit([1,.45,-.35]); rg=(0,0,.020)
        u=unit(np.cross(d,[0,0,1])); L=r.uniform(.034,.050); s.fin([(0,q) for q in (.010,0,-.010)],[(L*.72,.013),(L,0),(L*.66,-.012)],'fringe','fringe',thick=.006,seg=1,dip=.30,place=lambda q,h,p=p,d=d,u=u:p+d*q[0]+u*q[1]+np.cross(d,u)*h,mirror=True,rig=lambda a,rg=rg:(rg[0],rg[1],rg[2]*a[0]))
    def pat(c,D):
        up=ss(-.25,.05,D.a); n=vn(D.y*11,D.x*13,3)*.6+vn(D.y*27,D.x*31,7)*.4; c=mix(c,'#54402e',.66*up*ss(.54,.62,n)); c=mix(c,'#d8b884',.60*up*ss(.39,.30,n)); b=blobs(type('d',(),dict(y=D.y,b=D.x,z=D.z)),.040,(.10,.24),6,p=.6); c=mix(c,'#fbe6bc',.72*up*ss(-.0015,.0015,b)); return mix(c,'#3f2f28',.7*(1-ss(.006,.010,np.hypot(D.y-.045,np.abs(D.x)-.036)))*up)
    coat(s,['#fff0dc',(-.40,.10,'#f3d8b2'),(-.12,.08,'#b08a5c'),(.30,.14,'#94704a'),(.80,.14,'#7d5e40')],pat,wob=.06,edge=0,cheek=(.220,-.040,.07,'#e59a72',.40))
    f=finpaint('#8a6846','#c8a06c',rim='#f0d4a0',mark=lambda c,D:mix(c,'#54402e',.6*(1-ss(.18,.26,np.abs(np.mod(D.a*2.6,1)-.5))))); fins(s,fin=f,tail=finpaint('#7d5e40','#a8845a',rim='#4a382c',rimw=.14),pec=f,rod=lambda D:planes(mix('#7d5e40','#e9c890',ss(.3,1,D.a)),D),flap=finpaint('#ff8f86','#ffd2b8',rim='#fff0de'),fringe=lambda D:planes(mix('#a07a50','#f0d09c',ss(0,1,D.a)),D),lips=flat('#c89a72'),gums=flat('#93404c',.6),tooth=flat('#fffaea'),eye=iris('#f3bd52',rim='#3f2f28',pupil=.48)); return s
def lionfish():
    """dressed for the opera, armed for the interval"""
    s=Fish('lionfish'); s.body([(0,.012,-.040,-.022,.026),(.028,.042,-.066,-.038,.046),(.070,.078,-.090,-.044,.062),(.112,.108,-.106,-.036,.074),(.20,.136,-.128,-.012,.086),(.32,.134,-.132,0,.080),(.46,.110,-.108,.002,.058),(.59,.076,-.072,.002,.036),(.68,.052,-.050,.002,.019),(.745,.052,-.050,.002,.008)],
        [0,.012,.034,.068,.112,.155,.200,.240,.30,.37,.44,.52,.60,.68,.745],(.112,.014,1.06),(.240,.036,.012),lip=.0100)
    s.eye(.132,.062,.036,lid=.36,tilt=-.10,low=.18); s.tail([(.950,.112),(.988,.064),(1.0,0),(.988,-.064),(.950,-.112)],12,thick=.008,dip=.10,seg=3)
    for i in range(12):
        t=i/11; y=.198+i*.0265; h=np.interp(t,[0,.14,.55,1],[.190,.262,.250,.130]); w=.030+.105*t; z=float(s.top(y))-.014; s.tube([(0,y,z),(0,y+w*.18,z+h*.36),(0,y+w*.50,z+h*.70),(0,y+w,z+h)],[.0115,.0095,.0068,.0016],5,'quill',rig=[(0,0,0),(0,0,.006),(0,0,.016),(0,0,.030)],ref=(1,0,0),sm=.2)
    s.crest(.200,.505,[(0,.080,.018),(.5,.098,.040),(1,.056,.050)],12,dip=.30,thick=.005,seg=2); s.crest(.530,.680,[(0,.110,.034),(.35,.150,.066),(1,.060,.076)],9,chart='dor2',dip=.20,thick=.008); s.crest(.505,.665,[(0,.076,.030),(.35,.126,.062),(1,.050,.076)],9,low=True,chart='anal',dip=.20,thick=.008)
    # breast fins like opera fans: every ray a feather of its own
    n=13; a=np.radians(np.linspace(84,-70,n)); R=np.interp(np.linspace(0,1,n),[0,.2,.6,1],[.300,.345,.320,.200]); wing(s,(s.side(.258,-.030)-.012,.258,-.030),(.72,.69,.02),(-.42,.42,.80),[(0,q) for q in np.linspace(.050,-.050,n)],[(q*math.cos(t)+.02,q*math.sin(t)) for q,t in zip(R,a)],'fan',cup=.14,flap=.40,thick=.012,seg=5,dip=.56,fold=.45)
    s.pair(.292,-.114,[(.150,.052),(.218,.018),(.192,-.034),(.080,-.048)],7,.032,.50,.95,chart='pel',thick=.009,seg=3,dip=.32,flap=.4)
    s.tube([(.042,.118,.104),(.056,.096,.150),(.060,.070,.184)],[.0085,.0066,.0022],5,'horn',mirror=True,rig=[(0,0,0),(0,0,.012),(0,0,.028)])
    for y,z,h in ((.030,-.066,.030),(.070,-.088,.026),(.200,-.020,.0)):
        if h: s.cone((s.side(y,z)*.8,y,z+.004),(.5,-.15,-1),.009,h,3,'horn',rig=(0,.6,.01),turn=.5)
    RD,WH='#a23028','#fff1dc'
    def pat(c,D):
        t=(D.y-.030*D.a+.010*np.sin(D.b*26))*15.5; j=np.round(t); d=np.abs(t-j); w=.20+.05*hsh(j,3.); c=mix(c,WH,1-ss(w-.03,w+.03,d)); c=mix(c,'#c4553c',.9*(1-ss(.035,.075,d))); return c
    coat(s,['#c65a40',(-.55,.16,'#b8402f'),(.0,.2,RD),(.70,.14,'#7e2226')],pat,wob=.04,edge=.22,cheek=(.180,-.052,.045,'#ff9a78',.35))
    def bars(k,ph=0.):
        def f(D): t=D.a*k+ph; c=mix(RD,WH,1-ss(.20,.27,np.abs(t-np.round(t)))); c=mix(c,'#7e2226',.55*(1-ss(.10,.30,np.abs(t-np.floor(t)-.5)))); return planes(c,D)
        return f
    def fan(at,k):
        def f(D): t=np.sqrt((D.x-at[0])**2+(D.y-at[1])**2+(D.z-at[2])**2)*k; r=np.abs(D.c-np.round(D.c)); c=mix(RD,WH,1-ss(.30,.36,np.abs(t-np.round(t)))); return planes(c*(1-.22*ss(.15,.5,r)*ss(.02,.2,D.a))[:,None],D)
        return f
    web=finpaint('#b8402f','#ffc9a4',ray=RD,rim=WH); fins(s,fin=lambda D:planes(mix(web(D),WH,.55*(1-ss(.16,.24,np.abs(np.mod(D.a*4+.3*D.c,1)-.5)))),D,.3),tail=lambda D:planes(mix(finpaint('#e8b090','#fff0dc',ray='#c4553c')(D),RD,.85*(1-ss(.16,.24,np.abs(np.mod(D.a*4.4,1)-.5)))),D,.3),quill=bars(4.6),fan=fan((.08,.258,-.030),21.),pel=fan((.04,.292,-.114),23.),pec=fan((0,0,0),20),horn=bars(3),lips=flat('#e09a80'),eye=iris('#ffb84a',rim='#5a1c20',pupil=.50)); return s
def viperfish():
    """cannot close its mouth, so it stopped trying"""
    s=Fish('viperfish'); s.body([(0,.030,-.044,-.004,.027),(.026,.058,-.068,-.012,.043),(.070,.078,-.084,-.018,.053),(.125,.086,-.088,-.014,.058),(.22,.080,-.082,0,.052),(.38,.064,-.068,0,.041),(.56,.048,-.051,0,.030),(.72,.033,-.034,0,.018),(.835,.023,-.023,0,.007)],
        [0,.012,.034,.064,.095,.125,.160,.200,.25,.32,.40,.48,.56,.64,.72,.78,.835],(.125,.092,1.10),(.200,.030,.012),lip=.0078)
    s.eye(.082,.036,.034,lid=.18,tilt=-.30,low=.16,bulge=.76,out=.3); s.tail([(.995,.108),(.955,.056),(.930,0),(.955,-.056),(1.0,-.112)],10,thick=.007,dip=.12,seg=2)
    for q,h,b,u in ((.05,.122,.004,0),(.34,.080,.012,0),(.58,.046,.006,0),(.17,.070,.014,1),(.46,.040,.008,1)):
        p,fr=onmouth(s,q,u,inset=1.02 if u==0 else .94); g=1 if u==0 else -1; s.tube([p+[.001,b*k*k,(h*k-.002*(k==0))*g] for k in (0,.45,1)],[.0066,.0058,.0006],4,'tooth',mirror=True,rig=[(0,0 if u else fr,0)]*3,ref=(1,0,0),sm=.3)
    P=[(0,.215,.070),(0,.205,.150),(0,.160,.232),(0,.085,.272),(0,.012,.262),(0,-.030,.228)]; s.tube(bend(P,11),np.linspace(.0090,.0032,11),5,'stalk',rig=[(0,0,.007*k) for k in range(11)]); s.ball((0,-.034,.214),.019,8,'bulb',mat='lure',sm=.8,rows=4)
    V=len(s.V); s.crest(.225,.300,[(0,.082,.020),(.3,.074,.034),(1,.022,.046)],6,dip=.28,thick=.006); s.crest(.700,.745,[(0,.040,.030),(1,.018,.044)],3,chart='adi',dip=.1,thick=.006,seg=2); s.crest(.690,.800,[(0,.048,.016),(.3,.056,.028),(1,.016,.036)],8,low=True,chart='anal',dip=.26,thick=.006,seg=2)
    s.pair(.236,-.052,[(.070,.024),(.104,.004),(.066,-.022)],6,.026,.6,.40,thick=.005,seg=2,dip=.2); s.pair(.420,-.058,[(.084,.024),(.124,-.002),(.070,-.026)],6,.022,.45,.75,chart='pel',thick=.005,seg=2,dip=.2,flap=.5)
    def lamp(y,a,r): b=float(s.bot(y)); w=float(s.wid(y)); k=(1-a)*math.pi/2; s.ball((w*math.sin(k)**.92,y,-b*math.cos(k)),r,6,'glow',mirror=True,mat='lure',sq=(.7,1,1),rows=3)
    for i in range(15): lamp(.232+i*.0385,-.60,.0088-.00026*i)
    for i in range(9): lamp(.250+i*.0385,-.30,.0062)
    s.ball((s.side(.108,.004)-.002,.120,.002),.0125,6,'glow',mirror=True,mat='lure',sq=(.6,1.3,1),rows=3)
    def pat(c,D):
        x,y=D.y/.034,D.b/.034; q=np.stack([x*2/3,(-x/3+y/math.sqrt(3))],0); a,b=q; cc=-a-b; ra,rb,rc=np.round(a),np.round(b),np.round(cc); da,db,dc=np.abs(ra-a),np.abs(rb-b),np.abs(rc-cc); k=(da>db)&(da>dc); ra=np.where(k,-rb-rc,ra); rb=np.where(~k&(db>dc),-ra-rc,rb); hx,hy=1.5*ra,math.sqrt(3)*(rb+ra/2); dx,dy=np.abs(x-hx),np.abs(y-hy); e=1-np.maximum(dy/(math.sqrt(3)/2),(dx*math.sqrt(3)/2+dy/2)/(math.sqrt(3)/2)); m=ss(.205,.24,D.y)*ss(.82,.74,D.y)*ss(-.75,-.5,D.a)
        c=c*(1+m*.30*(hsh(ra,rb,3)-.5))[:,None]; c=mix(c,'#6aa6d8',.62*m*ss(.16,.05,e)*ss(-.6,.6,D.a+.5)); y=.232+np.clip(np.round((D.y-.232)/.0385),0,14)*.0385; return mix(c,'#3fc0cc',.70*ss(.030,.004,np.hypot(D.y-y,(D.a+.60)*.075))*ss(.21,.23,D.y)*ss(.80,.77,D.y))
    coat(s,['#5a6ab8',(-.55,.14,'#3a4c98'),(-.10,.16,'#27377c'),(.35,.16,'#1b2660'),(.80,.14,'#131a48')],pat,cheek=(.165,-.030,.045,'#8a62b4',.55),edge=.30)
    f=finpaint('#23306e','#4f8ec4',rim='#9fe8ea',rimw=.06,ray='#1a2356'); fins(s,fin=f,tail=f,pec=f,lips=flat('#5a62b0'),gums=flat('#7a2f5a',.6),tooth=lambda D:planes(mix('#fff6e0','#cfeef0',ss(.5,1,D.a)),D),stalk=lambda D:planes(mix('#27377c','#7fdce0',ss(.3,1,D.a)),D),bulb=lambda D:mix('#f6fff0','#74ecdc',ss(.0,.5,np.abs(D.b/.038-.55))),glow=flat('#92f4ea',.2),eye=iris('#7fe8f0',rim='#10163c',pupil=.52)); return s
def blueshark():
    """long, blue and never in a hurry until it is"""
    s=Fish('blueshark'); s.body([(0,.008,-.006,.001,.008),(.022,.020,-.016,.001,.022),(.065,.036,-.030,.001,.038),(.125,.052,-.045,.001,.051),(.20,.066,-.060,0,.062),(.31,.077,-.074,0,.069),(.43,.072,-.068,0,.060),(.57,.050,-.045,.001,.039),(.70,.030,-.025,.003,.021),(.775,.024,-.017,.004,.012),(.825,.026,-.012,.006,.006)],
        [0,.012,.034,.065,.100,.138,.180,.225,.28,.34,.41,.49,.57,.65,.72,.775,.825],(0,0,1),(.28,0,0),e=(.92,.90),sm=.30); nose(s,.006)
    s.eye(.108,.010,.0265,lid=.20,tilt=-.08,low=.10,bulge=.62,out=.3)
    U=lambda x,y,d=.0025:(x,y,float(s.mid(y))-(float(s.mid(y))-float(s.bot(y)))*max(0,1-(x/float(s.wid(y)))**(2/.90))**.5-d); s.patch([U(0,.098),U(.020,.102),U(.032,.122),U(.036,.146),U(.018,.130),U(0,.122)],[(0,1,4,5),(1,2,3,4)],[(0,0),(.02,.005),(.032,.026),(.036,.050),(.018,.034),(0,.026)],np.zeros((6,3)),'gums',lambda c:np.array([.2,0,-1]),sm=0)
    s.tube([U(0,.096,.001),U(.021,.100,.001),U(.034,.121,.001),U(.040,.150,.0)],[.0052,.0052,.0046,.0022],5,'lips',mirror=True,half=True); s.tube([U(0,.124,.001),U(.018,.131,.001),U(.034,.147,.001)],[.0044,.0040,.0020],5,'lips',mirror=True,half=True,chart='lip2')
    for x,y in ((.008,.101),(.019,.105),(.028,.117)): s.cone(U(x,y,-.002),(0,.35,-1),.0052,.012,3,'tooth')
    sk=dict(dip=0,fold=.85,sm=.25)
    s.fin([(.420,.066),(.448,.066),(.478,.064),(.505,.058)],[(.500,.176),(.516,.178),(.524,.128),(.548,.080)],'fin','dor1',thick=.011,seg=4,bow=(-.012,.008),**sk); s.crest(.670,.715,[(0,.030,.030),(.4,.036,.044),(1,.010,.056)],4,chart='dor2',thick=.006,seg=2,**sk); s.crest(.655,.705,[(0,.032,.030),(.4,.038,.046),(1,.010,.058)],4,low=True,chart='anal',thick=.006,seg=2,**sk)
    s.pair(.278,-.040,[(.236,.028),(.330,-.002),(.262,-.014),(.120,-.018)],7,.056,.92,.42,cup=.26,thick=.012,seg=5,bow=(.0,.030),**sk); s.pair(.545,-.036,[(.044,.012),(.058,-.004),(.032,-.016)],4,.026,.7,.7,chart='pel',thick=.006,seg=2,flap=.4,**sk)
    s.fin([(.785,.022),(.806,.024),(.825,.019),(.828,.006),(.820,-.006),(.796,-.013)],[(.970,.226),(1.0,.228),(.958,.128),(.888,.016),(.888,-.044),(.902,-.108)],'tail','tail',thick=.010,seg=4,bow=(-.012,-.004),dip=0,fold=.8,sm=.2)
    def gills(c,D):
        for i in range(5): c=mix(c,'#1d2c72',.85*line(D.y-(.206+i*.0165)-.008*np.sin(np.clip((D.a+.1)*2.2,-1,1)*1.5),.0044,.0012)*ss(.40,.30,D.a)*ss(-.42,-.30,D.a))
        n=vn(D.y*7,D.b*16,4); c=mix(c,'#8fc0f0',.30*ss(.58,.70,n)*ss(-.05,.15,D.a)*ss(.7,.4,D.a)); return mix(c,'#1d2c72',.8*(1-ss(.0035,.0055,np.hypot(D.y-.048,D.z+.010))))
    coat(s,['#fffcf6',(-.42,.05,'#f4f6f6'),(-.20,.05,'#7fb0e6'),(.05,.12,'#4a80d2'),(.45,.16,'#3158b0'),(.84,.12,'#263f92')],gills,edge=0,wob=.04)
    f=skinfin('#2f54aa','#4a7cc8',rim='#223a86',rimw=.10); fins(s,fin=f,tail=f,pec=skinfin('#3a64b8','#6a9cdc',rim='#223a86',rimw=.10),lid=lambda D:planes(np.repeat(rgb('#4f82cc')[None],len(D.y),0),D),gums=flat('#7a3444',.5),lips=flat('#e6d2cc'),tooth=flat('#fffdf4'),eye=iris('#cfd8e6',rim='#1a2450',pupil=.72)); return s
def oarfish():
    """the reason old maps say: here be dragons"""
    s=Fish('oarfish'); s.body([(0,.018,-.022,-.006,.008),(.012,.030,-.032,-.011,.013),(.030,.040,-.040,-.012,.017),(.065,.047,-.046,-.004,.020),(.14,.050,-.050,0,.021),(.40,.048,-.048,0,.019),(.68,.038,-.038,0,.014),(.88,.021,-.021,0,.008),(.985,.004,-.004,0,.002)],
        [0,.008,.020,.036,.056,.078,.115,.165,.22,.28,.34,.40,.46,.52,.58,.64,.70,.76,.82,.88,.935,.985],(.030,.012,1.0),(.078,.012,.004),lip=.0042)
    s.eye(.036,.014,.0160,lid=.14,tilt=.10,low=.08)
    s.crest(.090,.975,[(0,.040,.012),(.5,.040,.016),(.9,.028,.020),(1,.010,.020)],41,dip=.18,thick=.004,seg=2)
    for i,(h,w) in enumerate(((.150,.010),(.196,.036),(.214,.066),(.204,.096),(.176,.122),(.140,.140))):
        y=.024+i*.0115; z=float(s.top(y))-.004; q=[(0,y,z),(0,y+w*.10,z+h*.45),(0,y+w*.45,z+h*.82),(0,y+w,z+h)]; s.tube(bend(q,6),[.0052,.0046,.0040,.0034,.0028,.0020],4,'mane',rig=[(0,0,.007*k) for k in range(6)],ref=(1,0,0)); s.ball((0,y+w+.003,z+h+.002),.0098,6,'plume',sq=(.45,1.25,1),rows=3); m=len(s.V)
    s.crest(.026,.088,[(0,.070,.014),(.4,.096,.030),(1,.050,.036)],6,chart='mane2',dip=.30,thick=.004,seg=2)
    s.tube(bend([(.012,.092,-.040),(.040,.130,-.120),(.052,.200,-.196),(.044,.282,-.236)],10),np.linspace(.0056,.0034,10),5,'mane',mirror=True,rig=[(0,0,.004*k) for k in range(10)],chart='oar'); d=unit([-.10,.86,-.42]); u=unit(np.cross(d,[1,0,0])); s.fin([(0,q) for q in (.004,.002,0,-.002,-.004)],[(.050,.016),(.072,.012),(.080,0),(.072,-.012),(.050,-.016)],'blade','blade',thick=.006,seg=2,dip=.04,place=lambda q,h:np.array([.0445,.279,-.234])+d*q[0]+u*q[1]+np.array([h,0,0]),mirror=True,rig=lambda a:(0,0,.040))
    s.pair(.088,-.016,[(.018,.012),(.026,.002),(.018,-.010)],5,.012,.7,.2,thick=.003,seg=1)
    lift=lambda y:.030*np.sin((np.asarray(y)-.10)*8.2)*ss(.05,.30,y)*ss(1.10,.80,y); V=np.asarray(s.V); V[:,2]+=lift(V[:,1]); V[:,0]+=.022*np.sin(V[:,1]*9.4)*ss(.04,.25,V[:,1]); s.V=[tuple(v) for v in V]; s.hold=dict(keel=[float(s.bot(min(.985,y))+lift(y)) for y in np.linspace(0,1,21)],root=[.665,float(lift(.665)),.038])
    def pat(c,D):
        t=(D.y-.085-.012*np.sin(D.b*60))*26; w=.10+.10*hsh(np.round(t),2.); c=mix(c,'#5b7fa0',.62*(1-ss(w-.04,w+.04,np.abs(t-np.round(t))))*ss(.09,.12,D.y)*ss(.95,.8,D.y)*ss(.40,.62,vn(D.y*50,D.b*36,3))); b=blobs(D,.0165,(.14,.32),5,p=.62); c=mix(c,'#2f4260',.88*ss(-.0008,.0008,b)*ss(.085,.105,D.y)*ss(.97,.9,D.y)*ss(-.9,-.6,D.a)); return mix(c,'#86c6e8',.7*ss(.034,.018,np.hypot(D.y-.034,D.z-.022))*ss(.0,.3,D.a))
    coat(s,['#f4f6f6',(-.55,.12,'#dfe9ee'),(-.05,.14,'#c9dbe6'),(.40,.14,'#aac6d8'),(.82,.12,'#8fb2ca')],pat,wob=.05,edge=.20,cheek=(.060,-.018,.022,'#ffb0a4',.55))
    f=finpaint('#d8322e','#ff7a5a',rim='#ffc0a0',rimw=.08,ray='#a81f28'); red=lambda D:planes(mix('#d8322e','#ff6a4e',ss(.1,1,D.a)),D); fins(s,fin=f,mane=red,plume=flat('#ff8a62'),blade=finpaint('#ff5a44','#ffb094',rim='#fff0dc'),pec=f,lips=flat('#c9d6de'),eye=iris('#dff0f6',rim='#2f4260',pupil=.56)); return s
def ray():
    """a carpet that got tired of the floor"""
    s=Fish('ray'); s.body([(0,.007,-.006,0,.010),(.025,.015,-.010,0,.036),(.070,.027,-.013,0,.086),(.135,.042,-.016,0,.165),(.205,.052,-.018,0,.255),(.270,.056,-.020,0,.332),(.315,.054,-.020,0,.366),(.355,.050,-.020,0,.358),(.420,.042,-.018,0,.285),(.490,.034,-.016,0,.180),(.550,.028,-.015,0,.082),(.590,.024,-.014,0,.034),(.70,.019,-.012,0,.024),(.85,.013,-.009,0,.015),(.985,.005,-.005,0,.005)],
        [0,.012,.034,.070,.110,.155,.205,.245,.280,.312,.345,.385,.430,.475,.520,.560,.592,.65,.72,.80,.88,.94,.985],(0,0,1),(.312,0,0),e=(1.55,1.30),sm=.34); nose(s,.004)
    zt=lambda x,y:float(s.top(y))*max(0,1-(abs(x)/float(s.wid(y)))**(2/1.55))**.5; zb=lambda x,y,d=.002:float(s.bot(y))*max(0,1-(abs(x)/float(s.wid(y)))**(2/1.30))**.5-d
    s.eye(0,0,.0280,lid=.34,tilt=.10,low=.10,bulge=.85,at=((.050,.156,zt(.050,.156)+.010),(.52,-.34,.78),True,(0,-1,0)),sink=0,socket=1.25)
    # a smile on the other side, for the fish it lies down on
    M=[(0,.128),(.024,.132),(.044,.146),(.050,.160),(.028,.150),(0,.146)]; s.patch([(x,y,zb(x,y)) for x,y in M],[(0,1,4,5),(1,2,3,4)],M,np.zeros((6,3)),'gums',lambda c:np.array([0,0,-1]),sm=0); s.tube([(x,y,zb(x,y,.0015)) for x,y in ((0,.126),(.026,.130),(.047,.145),(.055,.166))],[.0050,.0050,.0044,.0018],5,'lips',mirror=True,half=True); s.tube([(x,y,zb(x,y,.0015)) for x,y in ((0,.148),(.028,.152),(.046,.162))],[.0044,.0042,.0018],5,'lips',mirror=True,half=True,chart='lip2')
    n=9; a=np.radians(np.linspace(-58,50,n)); wing(s,(.030,.572,-.002),(.60,.80,-.03),(-.80,.60,0),[(0,q) for q in np.linspace(-.030,.026,n)],[(R*math.cos(q),R*math.sin(q)) for q,R in zip(a,np.interp(np.linspace(0,1,n),[0,.4,1],[.085,.118,.100]))],'claspf',thick=.009,seg=2,dip=.08,flap=0)
    s.crest(.855,.905,[(0,.024,.008),(.45,.036,.022),(1,.008,.030)],4,chart='dor1',thick=.006,seg=2,dip=.06); s.crest(.925,.968,[(0,.020,.008),(.45,.030,.020),(1,.006,.026)],4,chart='dor2',thick=.005,seg=2,dip=.06)
    th=lambda x,y,h=.022,r=.0085:s.cone((x,y,zt(x,y)-.003),(0,.85,1),r,h,4,'thorn',mirror=x>0,turn=.78)
    for i in range(14): th(0,.265+i*.042,.027-.0010*i,.0100-.0004*i)
    for i in range(6): th(.013+.0*i,.600+i*.042,.017,.0066)
    for x,y in ((.030,.120),(.072,.178),(.115,.262),(.170,.318),(.225,.300),(.095,.385),(.170,.232)): th(x,y,.019,.0078)
    s.rig=[(0,0,.040*float(ss(.12,.37,abs(v[0])))) if v[1]<.56 else g for v,g in zip(s.V,s.rig)]
    F=lambda D,k=0:type('d',(),dict(y=D.y,b=D.x,z=D.z))
    def pat(c,D):
        skin=1-(np.abs(D.a-.55)<1e-4)*(np.abs(D.b)<1e-5) # lids that look up are painted from the side: dots would smear
        up=ss(-.10,.0,D.a); q=np.abs(D.x); n=vn(D.y*10,D.x*11,3)*.6+vn(D.y*24,D.x*27,6)*.4; c=mix(c,'#6f4a30',.60*up*ss(.55,.64,n)); c=mix(c,'#d8a86e',.50*up*ss(.40,.31,n))
        for y,x,rr in ((.330,.175,.034),(.245,.105,.024),(.405,.090,.024),(.300,.275,.022),(.225,.200,.020),(.385,.215,.020),(.470,.075,.018),(.335,.040,.016),(.170,.090,.015)):
            d=np.hypot(D.y-y,q-x)*(1+.30*(vn(D.y*36,q*36,5)-.5)); c=mix(c,'#553624',.70*skin*up*(1-ss(rr*1.10,rr*1.22,d))); c=mix(c,'#ffe6b0',.92*skin*up*(1-ss(rr*.80,rr*.88,d))); c=mix(c,'#c78f54',.75*skin*up*(1-ss(rr*.30,rr*.40,d)))
        b=blobs(F(D),.021,(.10,.24),4,p=.62); c=mix(c,'#3f2a20',.80*skin*up*ss(-.0010,.0010,b)*ss(.02,.05,D.y)); c=mix(c,'#2d2020',.8*skin*up*(1-ss(.008,.012,np.hypot(D.y-.186,(q-.052)*1.2)))); t=np.abs(np.mod(D.y*22,1)-.5); c=mix(c,'#5d3f2a',.55*up*ss(.25,.35,t)*ss(.60,.63,D.y)); dn=1-up
        for i in range(5): c=mix(c,'#d98a86',.85*dn*line(D.y-.212-i*.0185-.10*(q-.075)**2*30,.0050,.0012)*(1-ss(.016,.020,np.abs(q-.078+.004*i))))
        for sg in (0,): c=mix(c,'#d98a86',.7*dn*(1-ss(.006,.009,np.hypot(D.y-.112,(q-.030)*.6))))
        return mix(c,'#ffb9a6',.45*dn*ss(.05,.01,np.hypot(D.y-.165,q-.082)))
    coat(s,['#fff6ea',(-.35,.16,'#fbe6d2'),(-.10,.05,'#c39a72'),(.05,.08,'#a87848'),(.60,.2,'#956540')],pat,wob=.04,edge=0)
    f=finpaint('#8a5c3a','#c0905c',rim='#e8c88e'); fins(s,fin=f,claspf=finpaint('#9a6a42','#c99a62',rim='#e8c88e',ray='#7a5034'),thorn=lambda D:planes(mix('#b98a5a','#fff2d8',ss(0,.6,D.a)),D),gums=flat('#8a3f4a',.4),lips=flat('#f0b8a4'),eye=iris('#f4c452',rim='#3f2a20',pupil=.50)); return s
def lobster():
    """left hand for cracking, right hand for cutting, feelers for gossip"""
    s=Fish('lobster'); Y=[.614+.0425*i for i in range(7)]; K=[(.325,.008,-.004,.002,.006),(.350,.024,-.018,.002,.020),(.390,.052,-.038,.002,.044),(.450,.074,-.050,.002,.062),(.530,.082,-.054,.002,.070),(.600,.076,-.052,.002,.064)]; W=lambda q:np.interp(q,[0,1],[1,.62])
    for i in range(6): k=W(i/5); K+=[(Y[i],.064*k,-.044*k,.002,.053*k),(Y[i]+.030,.073*k,-.050*k,.002,.061*k),(Y[i]+.0395,.072*k,-.050*k,.002,.0615*k)]
    s.body(K,[.325,.337,.355,.385,.42,.46,.50,.54,.575,.600]+[q for i in range(6) for q in (Y[i],Y[i]+.018,Y[i]+.0395)],(.325,0,1),(.54,0,0),e=(.86,.70),over=0,sm=.22); nose(s,.012)
    s.cone((.030,.385,.040),(.25,-1,.25),.008,.026,4,'spine',turn=.78); s.cone((0,.350,.020),(0,-1,.35),.009,.030,4,'spine',mirror=False,turn=.78)
    # feelers: two long ones for the wide world, two short ones for close friends
    n=14; s.tube(bend([(.018,.352,.004),(.036,.290,.060),(.074,.250,.165),(.120,.330,.262),(.156,.520,.300),(.180,.760,.262),(.196,.930,.190)],n),np.linspace(.0084,.0022,n),5,'feeler',mirror=True,rig=[(0,0,.0016*k*k/6) for k in range(n)],ref=(1,0,0)); s.tube(bend([(.012,.345,.012),(.022,.286,.050),(.040,.232,.112)],5),np.linspace(.0062,.0016,5),4,'feeler',mirror=True,rig=[(0,0,.004*k) for k in range(5)],chart='feel2')
    x=.030; s.tube([(x*.8,.392,.036),(x,.374,.050)],[.012,.012],6,'stalk',mirror=True); s.ball((x+.002,.372,.055),.0205,8,'stalk',mirror=True,rows=5,chart='brow'); s.eye(0,0,.0205,lid=.16,tilt=-.10,low=.08,bulge=.9,at=((x+.008,.365,.057),(.78,-.62,.12),True),sink=0,n=10,socket=0)
    for a,b in ((.013,0),(.026,.012)): s.tube([(a,.425,-.040),(a*1.2,.385+b,-.058),(a*.7,.350+b,-.046)],[.010,.0095,.004],5,'leg',mirror=True,chart='mouthpart')
    for i,(y,dy,L) in enumerate(((.462,-.055,1.),(.496,-.010,1.04),(.530,.035,1.),(.562,.075,.90))):
        P=[(.050,y,-.030),(.050+.075*L,y+dy*.6,.004),(.050+.128*L,y+dy*1.2,-.048),(.050+.146*L,y+dy*1.6,-.126)]; mid=lambda a,b,q:tuple(u*(1-q)+v*q for u,v in zip(a,b)); s.tube([P[0],mid(P[0],P[1],.55),P[1],mid(P[1],P[2],.15),P[2],P[3]],[.0135,.0150,.0125,.0118,.0088,.0014],5,'leg',mirror=True,rig=[(0,0,.0015*k) for k in range(6)],chart='leg',sm=.15)
    def claw(P,sg,k,fat,up,snap,q):
        P=[np.array(p,float)*[sg,1,1] for p in P]; s.tube([P[0],(P[0]+P[1])/2,P[1]],[.015,.022,.020],6,'arm',chart='arm%d'%q,sm=.15); s.tube([P[1]+(P[1]-P[2])*.12,P[1]*.45+P[2]*.55,P[2]+(P[2]-P[1])*.06],[.017,.029,.019],6,'arm',chart='arn%d'%q,sm=.15); d=unit(P[3]-P[2]); u=unit(np.array(up,float)*[sg,1,1]); u=unit(u-d*np.dot(u,d)); f=fat
        loft(s,P[2],d,u,k,[(-.015,0,.016,.018),(.025,.004,.036*f,.050*f),(.095,.010,.050*f,.080*f),(.170,.012,.050*f,.086*f),(.225,.010,.038*f,.074*f)],'palm',chart='palm%d'%q); loft(s,P[2],d,u,k,[(.195,.040*f,.028*f,.036*f),(.265,.056*f,.024*f,.032*f),(.335,.052*f,.016*f,.023*f),(.385,.024*f,.004,.006)],'pinch',lambda l:(0,snap*float(ss(.19,.34,l)),0),chart='pinU%d'%q); loft(s,P[2],d,u,k,[(.195,-.036*f,.028*f,.034*f),(.265,-.050*f,.023*f,.029*f),(.335,-.042*f,.015*f,.020*f),(.375,-.018*f,.004,.005)],'pinch',chart='pinD%d'%q)
        for l,h in ((.270,.012),(.310,.012)) if fat>1 else ((.255,.008),(.285,.008),(.315,.007),(.345,.006)): s.cone(P[2]+d*l*k+u*k*f*(-.050+.026),u,.011*f*k*1.3,h*1.5,4,'nub',mirror=False,turn=.78)
    claw([(.050,.428,-.018),(.118,.384,-.004),(.128,.292,.014),(.104,.0,.030)],-1,.745,1.22,(.62,0,.80),-.35,0); claw([(.050,.428,-.018),(.120,.380,-.004),(.136,.282,.016),(.120,.0,.034)],1,.715,.84,(.62,0,.80),-.35,1)
    def plate(p,d,L,w,ch,mir=True):
        d=unit(d); u=unit(np.array([1,-d[0]/d[1],0])); nn=np.cross(d,u); nn=nn if nn[2]>0 else -nn; q=np.linspace(1,-1,7); s.fin([(0,a*w*.30) for a in q],[(L*(1-.16*a*a),a*w*.5) for a in q],'fan',ch,thick=.010,seg=3,dip=.025,fold=.7,sm=.2,place=lambda a,h:np.asarray(p,float)+d*a[0]+u*a[1]+nn*(h-.10*a[0]**2/L),mirror=mir)
    plate((0,.852,.010),(0,1,-.02),.146,.074,'telson',False); plate((.018,.856,.002),(.40,1,-.05),.146,.074,'uro1'); plate((.030,.852,-.006),(.86,1,-.10),.140,.076,'uro2')
    for i in range(5): y=Y[i]+.018; k=W(i/5); s.fin([(0,.014),(0,0),(0,-.014)],[(.040,.012),(.048,0),(.040,-.012)],'paddle','paddle',thick=.005,seg=1,dip=.05,place=lambda q,h,y=y,k=k:np.array([.030*k+q[1],y+q[0]*.5,-.046*k-q[0]*.8+0*h])+np.array([0,h,0]),mirror=True,rig=lambda a:(0,0,.02*a[0]))
    s.hold=dict(mouth=[.345,.0],keel=[-.055]*13+[-.054,-.050,-.047,-.043,-.038,-.030,-.026,-.024],root=[.825,.004,.036])
    D1,D2,OR='#1d3564','#345f9c','#f2893a'
    def body(D):
        c=layers(D,['#f6c08a',(-.55,.14,'#d98a52'),(-.28,.10,'#2c4f86'),(.20,.16,D1),(.80,.14,'#17294f')],.05); n=vn(D.y*26,D.b*30,3)*.6+vn(D.y*60,D.b*66,6)*.4; c=mix(c,D2,.75*ss(.56,.64,n)*ss(-.3,-.1,D.a)); b=blobs(D,.024,(.10,.24),5,p=.5); c=mix(c,'#8fb8de',.7*ss(-.001,.001,b)*ss(-.2,0,D.a)); c=mix(c,OR,.55*ss(.40,.33,D.y)*ss(.2,-.3,D.a))
        c=mix(c,'#0f1c3c',.65*line(D.y-.512-.040*(D.a-.3)**2,.007,.002)*ss(-.2,0,D.a)); k=(D.y-Y[0])/.0425; j=k-np.floor(k); m=ss(Y[0]-.002,Y[0]+.002,D.y); c=mix(c,OR,.92*m*ss(.80,.86,j)); c=mix(c,'#0f1c3c',.55*m*ss(.14,.04,j)); c=mix(c,OR,.85*line(D.y-.594,.010,.002)); return planes(strokes(c,D),D,1.2)
    def limb(D): c=mix(D2,D1,ss(-.02,.02,D.z)); u=D.a; c=mix(c,OR,.95*np.maximum(ss(.12,.02,np.abs(u-.38)),ss(.90,.98,u))); return planes(c,D,1.2)
    def arm(D): return planes(mix(mix(D1,D2,ss(.3,.7,vn(D.y*30,D.z*30+D.x*17,4))),OR,.95*np.maximum(ss(.84,.92,D.a),ss(.14,.06,D.a))),D,1.2)
    def palm(D): n=vn(D.y*24,D.z*24+D.x*15,5); c=mix(D1,D2,ss(.50,.62,n)); c=mix(c,OR,.90*np.maximum(ss(.030,.005,D.a),ss(-.55,-.95,D.b)*.9)); b=blobs(type('d',(),dict(y=D.a*.7,b=D.b*.07,z=0*D.y)),.026,(.12,.26),3,p=.6); return planes(mix(c,'#8fb8de',.75*ss(-.001,.001,b)),D,1.2)
    fins(s,body=body,leg=limb,arm=arm,palm=palm,pinch=lambda D:planes(mix(mix(D1,D2,ss(.45,.65,vn(D.y*30,D.z*30,3))),'#ffb070',ss(.315,.350,D.a)),D,1.2),nub=flat('#ffe6c4'),spine=lambda D:planes(mix(D2,'#ffb070',ss(.1,.8,D.a)),D),stalk=lambda D:planes(np.repeat(rgb(OR)[None],len(D.y),0),D),lid=flat(OR),feeler=lambda D:planes(mix(mix('#d8402e','#ff8f5c',D.a),'#8e2428',.55*(1-ss(.10,.22,np.abs(np.mod(D.a*22,1)-.5)))*ss(.9,.6,D.a)),D),
        fan=finpaint(D1,'#2f5a98',rim=OR,rimw=.13,ray='#122448',mark=lambda c,D:mix(c,'#6f9cd0',.35*ss(.55,.65,vn(D.c*4,D.a*7,3)))),paddle=finpaint('#e08a4a','#ffc890'),eye=iris('#ffd98a',rim='#1a1a2c',pupil=.66)); return s
def cuttlefish():
    """changes the subject by changing its shirt"""
    s=Fish('cuttlefish'); s.body([(.350,.092,-.078,0,.128),(.385,.106,-.088,0,.152),(.46,.120,-.096,0,.180),(.58,.126,-.098,0,.196),(.70,.116,-.090,0,.186),(.82,.092,-.070,0,.146),(.91,.058,-.046,0,.092),(.965,.030,-.024,0,.046),(.990,.010,-.008,0,.014)],[.350,.364,.39,.43,.48,.54,.60,.66,.72,.78,.84,.89,.935,.970,.990],(.350,0,1),(.54,0,0),e=(.86,.80),over=0,sm=.34)
    s.patch([(.122*math.sin(a),.372,.086*math.cos(a)+.006) for a in np.linspace(0,math.pi,9)]+[(0,.392,0)],[(i,i+1,9) for i in range(8)],[(.05*math.sin(a),.05*math.cos(a)) for a in np.linspace(0,math.pi,9)]+[(0,0)],np.zeros((10,3)),'gums',lambda c:np.array([0,-1,0]),sm=0)
    skirt(s,.375,.985,[(0,.020),(.10,.052),(.55,.062),(.88,.050),(1,.022)],31,'skirt','skirt',z=.0,back=.012,droop=.06,wave=.26,thick=.008,seg=2,dip=.02,rig=lambda a:(0,0,.030*a[0]))
    s.ball((0,.318,.004),.094,12,'head',sq=(1.22,.96,.80),sm=.35,rows=8); s.eye(0,0,.044,lid=.34,tilt=.06,low=.16,bulge=.72,at=((.104,.296,.020),(1,-.30,.14),True),sink=0,socket=1.15)
    r_=random.Random(2)
    for i in range(4):
        # four pairs of short arms, held together like a trunk
        x0,z0=((.026,.044),(.062,.026),(.074,-.008),(.040,-.040))[i]; e=((.018,.020),(.052,.010),(.066,-.034),(.030,-.066))[i]; L=(.02,.0,.03,.05)[i]; P=[(x0*.8,.290,z0*.9),(x0*1.15,.225,z0*1.15),(x0*1.22+.004,.150,z0*1.02-.006),(e[0]*1.1,.075+L,e[1]-.008),(e[0]*.7,.012+L,e[1]-.030)]; s.tube(bend(P,9),np.interp(np.linspace(0,1,9),[0,.25,.65,1],[.0270,.0300,.0200,.0030]),7,'tenta',mirror=True,rig=[(0,0,.0045*k) for k in range(9)],chart='tenta%d'%i,sm=.3,ref=(0,0,1.))
    s.hold=dict(mouth=[.10,-.02],root=[.90,.004,.050],keel=[-.07]*6+[-.075]+[float(s.bot(y)) for y in np.linspace(.35,.99,14)])
    CR,DK='#f7e0b8','#6a4238'
    def zeb(D,lo,hi,k=1.):
        t=(D.y*21+1.5*np.sin(D.x*9+D.y*5)*0+2.2*(vn(np.abs(D.x)*9,D.y*7,3)-.5)+.9*np.cos(np.abs(D.x)*20))*k; j=np.round(t); d=np.abs(t-j); w=.24+.06*(hsh(j,2.)-.5)+.10*(vn(D.x*16,D.y*22,5)-.5); return 1-ss(w-.045,w+.045,d)
    def body(D):
        c=layers(D,['#fff4e4',(-.55,.14,'#fbe6cc'),(-.18,.12,'#d9a884'),(.12,.14,'#b97e62'),(.65,.16,'#a56a56')],.05); up=ss(-.16,.06,D.a); c=mix(c,CR,.88*up*zeb(D,0,1)); c=mix(c,DK,.45*up*(1-zeb(D,0,1))*ss(.45,.65,vn(D.y*12,D.x*12,6))); b=blobs(D,.030,(.08,.18),4,p=.5); c=mix(c,'#8a5fa0',.55*up*ss(-.001,.001,b)); return planes(strokes(c,D),D)
    def head(D): c=mix('#fbe0c4','#b97e62',ss(-.040,.020,D.z)); c=mix(c,CR,.75*zeb(D,0,1,.8)*ss(.0,.04,D.z)); return planes(strokes(c,D),D)
    def arm(D): c=mix('#c08a6c','#e8b896',ss(.2,1,D.a)); u=np.abs(D.b-.5); c=mix(c,CR,.75*(1-ss(.20,.28,np.abs(np.mod(D.a*5.5,1)-.5)))*ss(.25,.32,u)); return planes(c,D)
    def eye(D):
        c=iris('#ffd070',rim='#4a2c30',pupil=.0,glint=0)(D); g=.20*np.cos(2*math.pi*D.a/.60)-.02; h=.185*ss(.66,.40,np.abs(D.a)); m=1-ss(h-.02,h+.02,np.abs(D.b-g)); c=mix(c,'#15131c',m*(np.abs(D.a)<.66)); c=mix(c,'#fffdf4',1-ss(.165,.195,np.hypot(D.a-.24,D.b-.36))); return mix(c,'#fffdf4',.8*(1-ss(.06,.085,np.hypot(D.a+.26,D.b+.30))))
    sk=finpaint('#d9a88c','#fff0dc',rim='#fffaf0',ray='#c48a70',rayw=.05,mark=lambda c,D:mix(c,'#8a5fa0',.75*(1-ss(.14,.22,np.hypot(np.abs(D.c-np.round(D.c)),(D.a-.22)*2.4))))); fins(s,body=body,head=head,skirt=sk,tenta=arm,lid=lambda D:planes(np.repeat(rgb('#c08a6c')[None],len(D.y),0),D),gums=flat('#6a2f3c',.5),eye=eye); return s
def nautilus():
    """has lived in the same house for 500 million years, one room at a time"""
    s=Fish('nautilus'); C=np.array([0,.612,.095]); a0=math.radians(236); g_=math.log(3.0)/(2*math.pi); Rr=lambda f:.555*math.exp(-g_*f); rr=[0,.18,.40,.64,.84,.955,1.0]; ww=[0,.84,1.0,.91,.64,.32,0]; x0=.345*Rr(2*math.pi)*1.05; N=30
    dr=lambda f:np.array([0,math.cos(a0+f),math.sin(a0+f)])
    def prof(f,k=1.): w=.345*Rr(f); return np.array([C+dr(f)*q*Rr(f)*k+np.array([(x0 if i==0 else x0*.35+w*ww[i]*.65 if i==1 else w*ww[i])*k,0,0]) for i,q in enumerate(rr)])
    m=len(rr); P=[];Q=[];A=[]
    for j in range(N+1):
        f=2*math.pi*j/N; p=prof(f); P+=list(p); arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; Q+=[tuple(dr(f)[1:]*q) for q in arc]; A+=[(q,f,Rr(f)) for q in rr]
    s.patch(P,[(j*m+i,j*m+i+1,(j+1)*m+i+1,(j+1)*m+i) for j in range(N) for i in range(m-1)],Q,A,'shell',lambda c:c-C,sm=.30)
    fw=np.array([0,math.sin(a0),-math.cos(a0)]); I=prof(2*math.pi); O=prof(.16,.985); s.patch(np.r_[I,O],[(i,i+1,m+i+1,m+i) for i in range(m-1)],[(p[1],p[2]) for p in np.r_[I,O]],np.zeros((2*m,3)),'flesh',lambda c:fw,sm=.3)
    n0=dr(0); B=C+n0*.350; s.ball(B+fw*.040,.172,10,'flesh',sq=(.92,1.0,1.0),sm=.4,rows=7,chart='headball')
    h_=unit(fw+.16*n0); o=C+n0*Rr(2*math.pi)*.92-fw*.020; loft(s,o,h_,unit(np.cross(h_,[1,0,0]))*-1 if np.dot(np.cross(h_,[1,0,0]),n0)>0 else unit(np.cross(h_,[1,0,0])),1.,[(-.03,.0,.120,.050),(.04,.018,.166,.082),(.13,.012,.174,.090),(.215,-.026,.146,.074),(.280,-.066,.092,.044),(.312,-.092,.024,.012)],'hood',m=10,sm=.24)
    s.eye(0,0,.060,lid=.24,tilt=.10,low=.10,bulge=.62,out=0,at=((.146,(B+fw*.075-n0*.030)[1],(B+fw*.075-n0*.030)[2]),(1,-.24,.06),True),sink=0,socket=1.0)
    k=0
    for row,(v,xs) in enumerate(((-.075,(.040,.098)),(-.010,(.030,.080,.126)),(.055,(.044,.100)),(.115,(.028,.078)))):
        for x in xs:
            b=B+fw*.120+n0*v; b[0]=x; L=[.190,.225,.175,.215,.240,.185,.220,.170,.200][k%9]; dn=[-.020,.012,-.030,.0,-.040,-.016,.014,-.030,-.010][k%9]; e=b+np.array([x*.75+.012,-L,.030-.62*(v-.02)+dn]); up_=.018 if k%2 else -.020; P=[b-fw*.05,b+fw*.045+[x*.10,-.012,0],b*.45+e*.55+np.array([.006,0,.034]),e*.88+b*.12+np.array([0,0,.012]),e+[0,-.012,up_*.6]]; s.tube(bend(P,8),np.interp(np.linspace(0,1,8),[0,.4,1],[.0215,.0175,.0045]),5,'arms',mirror=True,rig=[(0,0,.006*j) for j in range(8)],chart='arms%d'%(k%3),sm=.3); k+=1
    VV=np.asarray(s.V); ke=[]
    for y in np.linspace(0,1,21): q=VV[(np.abs(VV[:,1]-y)<.05)&(np.abs(VV[:,0])<.06)]; ke.append(round(float(q[:,2].min()),4) if len(q) else -.2)
    y0,y1=VV[:,1].min(),VV[:,1].max(); s.V=[(x,(y-y0)/(y1-y0),z/(y1-y0)) for x,y,z in s.V]; s.hold=dict(mouth=[.10,-.06],keel=[max(-.44,q) if i>7 else max(-.30,q) for i,q in enumerate(ke)],root=[.90,.05,.10])
    def shell(D):
        f=D.b; q=D.a; c=mix('#fff6e4','#f4dcb8',ss(.2,1.,vn(f*3,q*4,2))); c=mix(c,'#fffaf0',.7*ss(1.2,.2,f)); t=f*4.3+.50*np.sin(q*5.2+.7)+.25*np.sin(q*13+f*2); j=np.round(t); w=(.13+.23*ss(.16,.75,q)+.06*(hsh(j,3.)-.5))*ss(1.05,1.9,f+.35*np.sin(j*2.1))*ss(-.02,.16,q); st=1-ss(w-.035,w+.035,np.abs(t-j)); st=np.maximum(st*ss(1.02,.72,q+.10*(hsh(j,7.)-.5)+.25*ss(3.0,1.4,f)),ss(3.6,4.4,f)*ss(.60,.80,q)*.9)
        c=mix(c,'#b5432a',.94*st); c=mix(c,'#e07a48',.45*st*ss(.2,.8,vn(f*9,q*12,4))); c=mix(c,'#8a5a48',.55*ss(.13,.05,q)); gr=np.abs(np.mod(f*9,1)-.5); c=c*(1-.06*ss(.42,.48,gr))[:,None]; return planes(c,D,1.2)
    def hood(D): n=vn(D.a*34,D.b*4+D.x*20,3); c=mix('#c4683f','#8e3f2c',ss(.1,.9,D.b)); c=mix(c,'#fff0d8',.90*ss(.58,.66,n)*ss(-.4,0,D.b)); return planes(c,D,1.2)
    def arms(D): return planes(mix(mix('#f2b48c','#ffe6cc',ss(.1,1,D.a)),'#c4683f',.55*(1-ss(.16,.24,np.abs(np.mod(D.a*6,1)-.5)))*ss(.25,.35,np.abs(D.b-.5))),D)
    fins(s,shell=shell,hood=hood,arms=arms,flesh=lambda D:planes(mix('#f6c8a4','#d98a68',ss(.55,.7,vn(D.y*16,D.z*16,3))),D),lid=flat('#eab08a'),eye=iris('#fff0c8',rim='#6a2f28',pupil=.40)); return s
MAKE={k:globals()[k] for k in ORDER}
HOLD=dict(sunfish=dict(root=[.93,-.02,.035]),crab=dict(mouth=[.08,.04],keel=[-.075]*21,root=[.9,0,.05]),swordfish=dict(mouth=[.285,-.012]),squid=dict(mouth=[.07,0],keel=[-.05]*7+[-.066]+[-.080,-.094,-.096,-.095,-.093,-.090,-.082,-.073,-.060,-.048,-.036,-.02,-.004],root=[.86,0,.046]),boot=dict(mouth=[.40,.39],keel=[-.47]*11+[-.52]*10,root=[.70,-.2,.1]))
def texels(cm): """texels per body length: six in seven pixels when the record specimen is held up on a 1080p screen, never less than the journal needs"""; m=cm*1.25 if cm<60 else 75+(cm-60)*.36 if cm<200 else 125.4+(cm-200)*.2; return min(760,max(480,7.0*m))
def make(k):
    s=MAKE[k](); im=np.round(s.bake(texels(CM[k]))).astype(np.uint8); C=list(s.rect); pic=[im[y:y+h,x:x+w] for x,y,w,h in s.rect.values()]
    return k,pic,s.V,s.rig,s.grip(**{**getattr(s,'hold',{}),**HOLD.get(k,{})}),[dict(v=f['v'],c=C.index(f['chart']),p=f['p']-s.rect[f['chart']][:2],sm=f['sm'],mat=f['mat']) for f in s.F]
def slim(p,sheet,q=86):
    """what the game does not need stays at home: normals as bytes (KHR_mesh_quantization), colours as bytes, texture places as 16 bit fractions, equal corners welded,
    _RIG only where something moves (sparse), the paint sheet as WebP. Positions and _RIG arrive in the game as plain floats, because it bends the fish itself"""
    import struct, io
    d=open(p,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+n]); b=d[28+n:]; out=bytearray(); views=[]; accs=[]
    def read(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; ty={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]; assert 'byteStride' not in v
        return np.frombuffer(b,ty,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    def view(raw,**k):
        while len(out)%4: out.extend(b'\0')
        views.append(dict(buffer=0,byteOffset=len(out),byteLength=len(raw),**k)); out.extend(raw); return len(views)-1
    def acc(**k): accs.append(k); return len(accs)-1
    for m in j['meshes']:
        for pr in m['primitives']:
            A={k:read(i) for k,i in pr['attributes'].items()}; ix=read(pr['indices']).ravel(); P=A['POSITION'].astype('<f4'); G=A['_RIG'].astype('<f4')+0.; uv=np.round(np.clip(A['TEXCOORD_0'],0,1)*65535).astype('<u2'); N=np.zeros((len(P),4),'i1'); N[:,:3]=np.round(A['NORMAL']*127)
            c=A['COLOR_0']; c=np.round(c/257. if c.dtype.itemsize==2 else c*255. if c.dtype.kind=='f' else c).astype('u1'); C=np.full((len(P),4),255,'u1'); C[:,:c.shape[1]]=c; G[np.abs(G)<1e-7]=0
            raw=np.concatenate([x.view('u1').reshape(len(P),-1) for x in (np.ascontiguousarray(P),np.ascontiguousarray(G),uv,N,C)],1); _,first,inv=np.unique(raw,axis=0,return_index=True,return_inverse=True); rank=np.argsort(np.argsort(first)); keep=np.sort(first); ix=rank[inv.ravel()][ix]; P,G,uv,N,C=(x[keep] for x in (P,G,uv,N,C)); n=len(P)
            T=dict(POSITION=acc(bufferView=view(P.tobytes(),target=34962),componentType=5126,count=n,type='VEC3',min=P.min(0).tolist(),max=P.max(0).tolist()),NORMAL=acc(bufferView=view(N.tobytes(),target=34962,byteStride=4),componentType=5120,normalized=True,count=n,type='VEC3'),
                TEXCOORD_0=acc(bufferView=view(uv.tobytes(),target=34962),componentType=5123,normalized=True,count=n,type='VEC2'),COLOR_0=acc(bufferView=view(C.tobytes(),target=34962),componentType=5121,normalized=True,count=n,type='VEC4'))
            mv=np.flatnonzero(np.any(G!=0,1))
            if len(mv): T['_RIG']=acc(componentType=5126,count=n,type='VEC3',sparse=dict(count=len(mv),indices=dict(bufferView=view(mv.astype('<u2').tobytes()),componentType=5123),values=dict(bufferView=view(G[mv].tobytes()))))
            assert n<65536; pr['attributes']=T; pr['indices']=acc(bufferView=view(ix.astype('<u2').tobytes(),target=34963),componentType=5123,count=len(ix),type='SCALAR')
    f=io.BytesIO(); Image.fromarray(sheet).save(f,'WEBP',quality=q,method=6); im=dict(bufferView=view(f.getvalue()),mimeType='image/webp',name='fish')
    for m in j['materials']: m['pbrMetallicRoughness']['baseColorTexture']['index']=0
    j.update(bufferViews=views,accessors=accs,images=[im],textures=[dict(sampler=0,extensions=dict(EXT_texture_webp=dict(source=0)))],samplers=[dict(magFilter=9729,minFilter=9987)],extensionsUsed=['EXT_texture_webp','KHR_mesh_quantization'],extensionsRequired=['EXT_texture_webp','KHR_mesh_quantization'])
    while len(out)%4: out.extend(b'\0')
    j['buffers']=[dict(byteLength=len(out))]; s=json.dumps(j,separators=(',',':')).encode(); s+=b' '*(-len(s)%4); open(p,'wb').write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(out),len(s),b'JSON')+s+struct.pack('<I4s',len(out),b'BIN\0')+out); print('SLIM sheet %dx%d'%sheet.shape[1::-1],'webp',len(f.getvalue()),'corners',sum(a['count'] for a in accs if a['componentType']==5120),'file',os.path.getsize(p))
if __name__=='__main__':
    from multiprocessing import Pool
    os.makedirs(ENV,exist_ok=True); some=[k for k in sys.argv[1:] if k in ORDER]; pick=some or ORDER      # with names: only those, as a trial in $ART_TMP
    with Pool(min(int(os.environ.get('JOBS',4)),os.cpu_count() or 1)) as p: got=p.map(make,pick,1)
    R_=[(q.shape[1],q.shape[0]) for g in got for q in g[1]]; W,best=4096,None
    for w in ((2048,) if some else (3072,3328,3584,3840,4096)):
        pos,h=mosaic(R_,w); h=-(-h//64)*64
        if h<=4096 and (best is None or w*h<best[0]*best[1]): best=(w,h,pos)
    W,H,pos=best or (w,h,pos); A=np.zeros((H,W,3),np.uint8); n=0; at_=[]
    for g in got:
        row=[]
        for q in g[1]:
            x,y,rot=pos[n]; q=q.transpose(1,0,2) if rot else q; A[y:y+q.shape[0],x:x+q.shape[1]]=q; row.append((x,y,rot)); n+=1
        at_.append(row)
    Image.fromarray(A).save(ENV+'/fish.png')
    from geo import *
    reset(); T={}; mats=images(['fish','eye','lure'],ENV,dict(eye='fish',lure='fish'))
    for (k,_,V_,rig,hold,F),row in zip(got,at_):
        m=Mesh(); m.v=[V(p) for p in V_]; m.w=[None]*len(V_)
        for f in F: x0,y0,rot=row[f['c']]; m.f.append(list(f['v'])); m.uv.append([((x0+(y if rot else x))/W,1-(y0+(x if rot else y))/H) for x,y in f['p']]); m.mat.append(f['mat']); m.col.append((1,1,1)); m.sm.append(f['sm']); m.noao.append(f['mat']!='fish')
        o=to_object(m,k,mats,ao(m,.16,18,.42)); T[k]=m.tris(); o['hold']=[round(float(c),4) for c in hold['mouth']+hold['root']+hold['keel']]; at=o.data.attributes.new('_RIG','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',[c for r in rig for c in r])
    p=(ENV if some else R+'/public/assets')+'/fish.glb'; export(p,None if some else R+'/art/blend/fish.blend'); slim(p,A); print('TRIS',T)
    if not some: p=R+'/docs/triangle-counts.json'; o=json.load(open(p)); o.update(T); json.dump(o,open(p,'w'),indent=1)
