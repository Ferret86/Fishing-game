"""Paints the shared environment textures (tileable, near-neutral ones are tinted by vertex colour in the scene)."""
import sys, os; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/art/lib')
from paint import *
OUT=os.environ.get('ART_TMP','/tmp/art_tex')+'/env'; os.makedirs(OUT,exist_ok=True); FONT=R+'/art/fonts/Fredoka-600.ttf'
def wood():
    """8 plank strips, grain along U. neutral-light so tints read clean"""
    c=Canvas(1024,1024,'#d9c7ad',3); r=c.r
    for k in range(8):
        y=k*128; b=shade('#d8c4a8',r.uniform(-.12,.10)); c.rect(0,y,1024,128,b); box=(0,y,1024,128)
        c.dabs(46,[shade(b,.22),shade(b,-.16),mix(b,'#c79a6a',.5)],(60,200),(.06,.16),(-.03,.03),9,box,blur=3)
        with c.clip(box):
            for _ in range(r.randint(3,5)): # a few broad grain marks
                gy=y+r.uniform(18,110); x0=r.uniform(-200,900); L=r.uniform(240,560); w=r.uniform(4,10); am=r.uniform(-8,8)
                for dx in (-1024,0,1024): c.brush([(x0+dx+L*t/6,gy+am*math.sin(t*.9+k)) for t in range(7)],shade(b,-.42),w,.55)
            for _ in range(5):
                gy=y+r.uniform(10,118); x0=r.uniform(0,900); L=r.uniform(120,300)
                for dx in (-1024,0): c.brush([(x0+dx+L*t/4,gy) for t in range(5)],shade(b,.35),4,.45)
            if k%3==1:
                x=r.uniform(150,850); kn=y+r.uniform(45,85); c.c.drawOval(skia.Rect.MakeXYWH(x-20,kn-12,40,24),c.P(shade(b,-.4),.7)); c.c.drawOval(skia.Rect.MakeXYWH(x-11,kn-6,22,12),c.P(shade(b,-.6),.7))
                for q in (22,30): c.line([(x-q*2,kn),(x-q*.6,kn-q*.62),(x+q*.6,kn-q*.62),(x+q*2,kn)],shade(b,-.35),3,.5)
            c.rect(0,y,1024,5,shade(b,.35),.6); c.rect(0,y+121,1024,7,shade(b,-.5),.65)
    c.save(OUT+'/wood.png')
def plaster():
    c=Canvas(1024,1024,'#f0e9dc',5); b='#efe8db'
    c.dabs(620,[shade(b,.5),shade(b,-.10),mix(b,'#d9c6a6',.6),mix(b,'#cfd3dc',.6)],(40,130),(.06,.18),(-.5,.5),3,blur=6); c.dabs(120,[shade(b,-.16)],(20,60),(.07,.16),(-.4,.3),4,blur=2)
    r=c.r
    for _ in range(7):
        x,y=r.uniform(80,900),r.uniform(80,900); s=r.uniform(26,54); p=[(x+s*r.uniform(.7,1.3)*math.cos(a),y+s*.62*r.uniform(.7,1.3)*math.sin(a)) for a in [i*.8976 for i in range(7)]]
        c.poly([(a+2,b_+5) for a,b_ in p],shade(b,-.3),.4,2); c.poly(p,mix(b,'#c9a98a',.55),.75); 
    c.save(OUT+'/plaster.png')
def roof():
    """individual tiles as painted colour patches; rows overlap downwards (v down = eave)"""
    c=Canvas(1024,1024,'#8a8078',8); r=c.r; rows,cols=8,8; H,W=1024/rows,1024/cols
    pal=['#f3e6da','#e6d3c4','#fff3e4','#dcc4b4','#efd6c2','#e9dede','#d3b9a8']
    for j in range(rows):
        off=(j%2)*W/2; y=j*H
        for i in range(-1,cols+1):
            k=random.Random((i%cols)*31+j*7+1); b=k.choice(pal); x=i*W+off; e=k.uniform(-7,7)
            pts=[(x+3,y-6),(x+W-3,y-6),(x+W-4,y+H-14+e),(x+W-20,y+H-3+e),(x+20,y+H-3+e),(x+4,y+H-14+e)]
            c.poly([(a,q+9) for a,q in pts],'#4a3f4c',.55,4); c.poly(pts,b); c.poly([(x+10,y+H-34),(x+W-10,y+H-34),(x+W-16,y+H-8+e),(x+16,y+H-8+e)],shade(b,.35),.5,5); c.grad((x+4,y-2,W-8,34),'#5a4c58','#5a4c58',.45,0)
            c.brush([(x+18,y+H*k.uniform(.3,.7)),(x+W*.5,y+H*.5),(x+W-22,y+H*k.uniform(.3,.7))],shade(b,-.2),8,.35)
            c.line([pts[2],pts[3],pts[4],pts[5]],shade(b,-.3),3,.6,curve=False)
    c.save(OUT+'/roof.png')
def stone():
    c=Canvas(1024,1024,'#8d8784',9); r=c.r; y=0; hs=[150,128,170,140,160,132,144]
    pal=['#cfc6ba','#bdb6b0','#d8cdbb','#c4bcc0','#b3aba6','#d2c2ae']
    for j,h in enumerate(hs):
        x=r.uniform(0,80); x0=x
        while x<x0+1024-40:
            w=min(r.uniform(140,270),x0+1024-x); 
            if x0+1024-(x+w)<90: w=x0+1024-x
            b=r.choice(pal); J=[r.uniform(-7,7) for _ in range(12)]
            for dx in (-1024,0):
                X=x+dx; p=[(X+8+J[0],y+16+J[1]),(X+22+J[2],y+6),(X+w-22+J[3],y+7+J[4]*.5),(X+w-7,y+18+J[5]),(X+w-8+J[6]*.5,y+h-18),(X+w-24,y+h-6+J[7]*.4),(X+22+J[8],y+h-7),(X+7,y+h-20+J[9])]
                c.poly([(a,q+4) for a,q in p],'#5f5a62',.8); c.poly(p,b); c.poly([p[0],p[1],p[2],p[3],(X+w-26,y+30),(X+26,y+30)],shade(b,.4),.55,3); c.poly([p[4],p[5],p[6],p[7],(X+24,y+h-30),(X+w-26,y+h-32)],shade(b,-.25),.45,4)
            x+=w
        y+=h
    c.dabs(260,['#fff4e0','#8f8892','#a9b08f'],(16,60),(.06,.16),(-.4,.4),3,blur=3); c.save(OUT+'/stone.png')
def cobble():
    c=Canvas(1024,1024,'#9d9484',10); r=c.r; n=9; q=1024/n; pal=['#cbbfae','#bbb0a4','#d6cab5','#b1a9a8','#c9b8a2','#c2bcbb']
    P={(i,j):(r.uniform(-.13,.13),r.uniform(-.13,.13),r.choice(pal),[r.uniform(.84,1.08) for _ in range(7)],r.uniform(0,1)) for i in range(n) for j in range(n)}
    for (i,j),(a,b,col,k,ph) in P.items():
        for dx in (-1024,0,1024):
            for dy in (-1024,0,1024):
                cx,cy=(i+.5+a+(j%2)*.5)*q+dx,(j+.5+b)*q+dy
                if -q<cx<1024+q and -q<cy<1024+q:
                    p=[(cx+q*.53*k[t]*math.cos(ph+t*.8976),cy+q*.47*k[t]*math.sin(ph+t*.8976)) for t in range(7)]
                    c.poly([(x,y+5) for x,y in p],'#6f6864',.7,2); c.poly(p,col); c.poly([(cx+(x-cx)*.62-3,cy+(y-cy)*.6-6) for x,y in p],shade(col,.35),.5,6)
    c.dabs(200,['#fff0d8','#88808c','#a3ab7e'],(20,70),(.05,.13),(0,3),3,blur=5); c.save(OUT+'/cobble.png')
def blotch(name,b,cols,seed,extra=None):
    c=Canvas(1024,1024,b,seed); c.dabs(420,cols,(60,170),(.08,.2),(0,3.1),2.4,blur=14); c.dabs(700,cols,(16,54),(.08,.22),(-.6,.6),4,blur=2)
    if extra: extra(c)
    c.save(f'{OUT}/{name}.png')
def tufts(c):
    r=c.r
    for _ in range(520):
        x,y=r.uniform(0,1024),r.uniform(0,1024); col=r.choice(['#dfe08a','#8fae55','#c7d274','#7a9a4d'])
        for d in (-1,0,1): c.brush([(x+d*5,y),(x+d*8,y-11),(x+d*15,y-20-abs(d)*-4)],col,5,.55)
def shells(c):
    r=c.r
    for _ in range(26): y=r.uniform(0,1024); x=r.uniform(-100,900); c.brush([(x+i*40,y+6*math.sin(i*1.3)) for i in range(7)],'#fff1d2',8,.4)
    for _ in range(50): c.c.drawCircle(r.uniform(0,1024),r.uniform(0,1024),r.uniform(2,5),c.P(r.choice(['#b79c78','#fff8ea','#d9a98a']),.7))
def leafs(c):
    r=c.r
    for _ in range(900):
        x,y=r.uniform(-20,1044),r.uniform(-20,1044); a=r.uniform(-.9,.9)+1.57; s=r.uniform(16,34); col=r.choice(['#eef0c0','#c2cd8c','#9cb070','#dfe4a6','#a9b877','#8aa065'])
        q=[(0,-s),(s*.42,0),(0,s*.8),(-s*.42,0)]; ca,sa=math.cos(a),math.sin(a); p=[(x+u*ca-v*sa,y+u*sa+v*ca) for u,v in q]
        c.poly([(u+1,v+5) for u,v in p],'#4a5f45',.35,3); c.poly(p,col,.9)
def rockx(c):
    r=c.r
    for _ in range(26): x,y=r.uniform(0,1000),r.uniform(0,1000); c.brush([(x,y),(x+r.uniform(20,60),y+r.uniform(20,50)),(x+r.uniform(40,130),y+r.uniform(10,120))],'#6f6976',7,.45)
def cloth():
    c=Canvas(512,512,'#f1ece2',2); c.dabs(260,['#ffffff','#cfc8c4','#dcd2c0'],(20,80),(.08,.2),(0,3),4,blur=3)
    for i in range(0,512,16): c.rect(0,i,512,2,'#b9b0ac',.12); c.rect(i,0,2,512,'#b9b0ac',.12)
    c.save(OUT+'/cloth.png')
def rope():
    c=Canvas(256,256,'#e2cfa8',2)
    for i in range(-8,16): c.line([(0,i*32),(256,i*32+96)],'#8e7550',7,.8); c.line([(0,i*32+12),(256,i*32+108)],'#fff0cc',6,.5)
    c.save(OUT+'/rope.png')
def metal():
    c=Canvas(512,512,'#d2d4d8',2); c.dabs(200,['#ffffff','#9ea3b0','#c0b3a4'],(30,110),(.08,.2),(-.1,.1),7,blur=4)
    r=c.r
    for _ in range(40): x,y=r.uniform(0,480),r.uniform(0,512); c.line([(x,y),(x+r.uniform(10,50),y+r.uniform(-6,6))],'#ffffff',2,.5)
    for _ in range(14): c.dabs(6,['#a8623a'],(6,18),(.2,.4),(0,3),2,(r.uniform(0,440),r.uniform(0,440),60,60),blur=3,wrap=False)
    c.save(OUT+'/metal.png')
# ---- props sheet: windows, doors, signs. 4x4 grid of 256 on 1024*2
def props():
    c=Canvas(2048,2048,'#c9b79a',4); r=c.r; Q=512
    def cell(i,j): return i*Q,j*Q
    def window(x,y,shut,lit=False,arch=False):
        g0,g1=('#5d86a0','#a9cdd6'); c.rect(x,y,Q,Q,'#f3ead9'); c.dabs(60,['#ffffff','#d5c6ae'],(20,80),(.1,.2),(-.1,.1),6,(x,y,Q,Q),blur=3,wrap=False)
        c.rect(x+44,y+44,Q-88,Q-88,'#6b5a55',.8); 
        for a in (0,1):
            for b in (0,1):
                px,py=x+54+a*206,y+54+b*206; c.grad((px,py,198,198),g0,g1); 
                with c.clip((px,py,198,198)):
                    c.poly([(px-10,py+150),(px+120,py-10),(px+176,py-10),(px-10,py+206)],'#eafaf6',.32,3); c.poly([(px+60,py+210),(px+206,py+40),(px+206,py+70),(px+90,py+210)],'#eafaf6',.25,3)
                    if b==1: c.poly([(px,py+198),(px,py+120),(px+60,py+150),(px+130,py+128),(px+198,py+160),(px+198,py+198)],'#2f5566',.45,6)
                    if shut and a==0: c.poly([(px-4,py-4),(px+110,py-4),(px+70,py+90),(px+30,py+204),(px-4,py+204)],'#f4e2c2',.9,2)
                    if shut and a==1: c.poly([(px+202,py-4),(px+90,py-4),(px+130,py+90),(px+170,py+204),(px+202,py+204)],'#f4e2c2',.9,2)
                c.line([(px,py+4),(px+198,py+4)],'#3c4a5a',8,.4,3,curve=False)
        c.rect(x+44,y+250,Q-88,12,'#f7efdf'); c.rect(x+250,y+44,12,Q-88,'#f7efdf'); c.line([(x+44,y+44),(x+Q-44,y+44),(x+Q-44,y+Q-44),(x+44,y+Q-44)],'#a08e78',5,.7,curve=False,close=True); c.line([(x+6,y+6),(x+Q-6,y+6),(x+Q-6,y+Q-6),(x+6,y+Q-6)],'#b7a68c',9,.6,curve=False,close=True)
    window(*cell(0,0),False); window(*cell(1,0),True)
    def door(x,y,glass,b='#e4d8c6'):
        c.rect(x,y,Q,Q*2,b)
        for k in range(5): c.rect(x+k*Q/5,y,Q/5,Q*2,shade(b,r.uniform(-.12,.12)),.9); c.line([(x+k*Q/5,y),(x+k*Q/5,y+Q*2)],shade(b,-.6),7,.8,curve=False)
        c.dabs(80,[shade(b,.4),shade(b,-.3)],(30,120),(.08,.2),(1.5,1.64),9,(x,y,Q,Q*2),blur=3,wrap=False)
        for yy in (60,Q*2-150): c.rect(x+16,y+yy,Q-32,78,shade(b,.12)); c.line([(x+16,y+yy+80),(x+Q-16,y+yy+80)],shade(b,-.6),7,.7); [c.c.drawCircle(x+60+i*98,y+yy+38,8,c.P('#5b514e')) for i in range(5)]
        if glass:
            c.rect(x+120,y+170,Q-240,250,'#6b5a55'); c.grad((x+132,y+182,Q-264,226),'#5d86a0','#a9cdd6'); c.poly([(x+140,y+400),(x+300,y+184),(x+350,y+184),(x+190,y+404)],'#eafaf6',.4,3); c.rect(x+132,y+290,Q-264,10,'#f3ead9'); c.rect(x+251,y+182,10,226,'#f3ead9')
        c.c.drawCircle(x+Q-70,y+560,22,c.P('#4a4040')); c.c.drawCircle(x+Q-73,y+555,18,c.P('#d9a94a')); c.c.drawCircle(x+Q-79,y+548,6,c.P('#fff0c0'))
    door(*cell(2,0),True); door(*cell(3,0),False)
    # fish shop sign (2 wide, 1 high) at (0,1)
    x,y=cell(0,1); c.rect(x,y,1024,Q,'#24506b'); c.dabs(140,['#3a7390','#183a55'],(40,140),(.1,.2),(-.05,.05),8,(x,y,1024,Q),blur=4,wrap=False)
    c.line([(x+26,y+26),(x+998,y+26),(x+998,y+Q-26),(x+26,y+Q-26)],'#f2c75c',12,1,curve=False,close=True); c.text("BRUNO'S",x+600,y+165,150,'#fff1d2',FONT); c.text('FISH & TACKLE',x+610,y+345,92,'#f6a13a',FONT)
    def fish(cx,cy,s,b,b2):
        c.poly([(cx-s,cy),(cx-s*.55,cy-s*.42),(cx+s*.1,cy-s*.44),(cx+s*.62,cy-s*.08),(cx+s*1.05,cy-s*.42),(cx+s*.95,cy),(cx+s*1.05,cy+s*.42),(cx+s*.62,cy+s*.08),(cx+s*.1,cy+s*.44),(cx-s*.55,cy+s*.42)],b,1,0,True)
        c.poly([(cx-s*.95,cy+s*.05),(cx-s*.4,cy+s*.02),(cx+s*.3,cy+s*.04),(cx+s*.1,cy+s*.40),(cx-s*.55,cy+s*.38)],b2,.8,2,True); c.c.drawCircle(cx-s*.62,cy-s*.10,s*.10,c.P('#ffffff')); c.c.drawCircle(cx-s*.64,cy-s*.10,s*.055,c.P('#1a1a22'))
        c.line([(cx-s*.35,cy-s*.28),(cx-s*.26,cy),(cx-s*.35,cy+s*.26)],shade(b,-.45),6,.8)
        for i in range(3): c.line([(cx-s*.1+i*s*.2,cy-s*.18),(cx-s*.03+i*s*.2,cy),(cx-s*.1+i*s*.2,cy+s*.18)],shade(b,-.3),5,.6)
    fish(x+180,y+250,130,'#f08a3c','#ffe0ac')
    # small signs
    x,y=cell(2,2); c.rect(x,y,Q,Q,'#e9d7b2'); c.dabs(60,['#fff3d6','#c7ad80'],(30,110),(.1,.2),(-.1,.1),7,(x,y,Q,Q),blur=3,wrap=False); c.text('CAFÉ',x+256,y+140,130,'#7a3b2c',FONT)
    c.poly([(x+150,y+250),(x+330,y+250),(x+310,y+410),(x+170,y+410)],'#c9553a'); c.line([(x+330,y+280),(x+395,y+290),(x+380,y+360),(x+318,y+365)],'#c9553a',20); [c.line([(x+190+i*50,y+230),(x+180+i*50,y+205),(x+195+i*50,y+180)],'#a58a68',9,.7) for i in range(3)]
    x,y=cell(3,2); c.rect(x,y,Q,Q,'#8b6a4c'); c.dabs(60,['#a98460','#6b4d38'],(30,110),(.1,.25),(-.1,.1),8,(x,y,Q,Q),blur=3,wrap=False)  # notice board
    for (px,py,w,h,cc,a) in ((40,50,190,170,'#fff4dc',-4),(270,40,190,220,'#f6d98c',3),(60,260,170,200,'#cfe3e0',3),(280,300,180,160,'#f7c9a8',-3)):
        c.c.save(); c.c.translate(x+px+w/2,y+py+h/2); c.c.rotate(a); c.rect(-w/2+5,-h/2+7,w,h,'#3a2a22',.4,3); c.rect(-w/2,-h/2,w,h,cc); [c.line([(-w/2+22,-h/2+46+i*24),(w/2-22-(i%2)*30,-h/2+46+i*24)],'#7c6a62',6,.7) for i in range(int((h-60)/24))]; c.c.drawCircle(0,-h/2+14,9,c.P('#c8402f')); c.c.restore()
    # lifebuoy face, compass, crate label, flags
    x,y=cell(0,2); c.rect(x,y,Q,Q,'#f4ecdc'); 
    for i in range(4):
        p=skia.Path(); p.moveTo(x+256,y+256); p.arcTo(skia.Rect.MakeXYWH(x-120,y-120,752,752),i*90+22,46,False); p.close(); c.c.save(); c.c.clipRect(skia.Rect.MakeXYWH(x,y,Q,Q)); c.c.drawPath(p,c.P('#e0542c')); c.c.restore()
    c.dabs(50,['#ffffff','#b9a890'],(30,90),(.08,.18),(0,3),4,(x,y,Q,Q),blur=4,wrap=False)
    x,y=cell(1,2); c.rect(x,y,Q,Q,'#3b7f86'); c.text('BAIT',x+256,y+190,170,'#fff0cf',FONT); c.text('fresh · wriggly',x+256,y+330,60,'#ffcf6b',FONT); c.line([(x+90,y+420),(x+170,y+400),(x+250,y+430),(x+330,y+398),(x+420,y+420)],'#f29a8a',22)
    # boat name, harbour sign, chimney, produce (fish display ice), awning stripes
    x,y=cell(0,3); c.rect(x,y,1024,256,'#efe2c6'); c.dabs(60,['#fff8e4','#cdb48a'],(30,110),(.1,.2),(-.1,.1),7,(x,y,1024,256),blur=3,wrap=False); c.text('TANGERINE BAY',x+512,y+122,112,'#28506a',FONT); c.line([(x+90,y+212),(x+300,y+200),(x+512,y+214),(x+730,y+200),(x+934,y+212)],'#ef7a2c',12)
    y+=256; c.rect(x,y,1024,256,'#dfeef0'); c.dabs(160,['#ffffff','#a8cbd6','#c9e2e6'],(14,44),(.3,.6),(0,3),1.6,(x,y,1024,256),blur=1,wrap=False) # ice
    fcols=[('#8fb0c4','#e8f0ee'),('#e8784a','#ffe1bd'),('#7f9a6a','#eef0d0'),('#c95f6a','#ffe0d6')]
    for i in range(7): fish(x+90+i*140,y+130+(i%2)*26-13,62,*fcols[i%4])
    x,y=cell(2,3)
    for i in range(8): c.rect(x+i*128,y,128,256,['#e4552f','#fff2da'][i%2]); 
    c.dabs(120,['#ffffff','#9b3a28'],(30,120),(.05,.12),(1.4,1.7),7,(x,y,1024,256),blur=4,wrap=False)
    y+=256; c.rect(x,y,1024,256,'#2c3548'); c.dabs(60,['#46526c','#1c2334'],(30,110),(.1,.2),(-.1,.1),7,(x,y,1024,256),blur=3,wrap=False) # chalkboard menu
    c.text("today's catch",x+290,y+60,70,'#ffe9b8',FONT); [c.line([(x+60,y+120+i*42),(x+330-i*30,y+118+i*42)],'#e6ebf0',9,.8) for i in range(3)]; [c.line([(x+420,y+120+i*42),(x+500,y+120+i*42)],'#f6a13a',9,.9) for i in range(3)]; fish(x+760,y+130,110,'#e6ebf0','#c5d6de')
    c.save(OUT+'/props.png')
JOBS=dict(wood=wood,plaster=plaster,roof=roof,stone=stone,cobble=cobble,props=props,cloth=cloth,rope=rope,metal=metal,
 grass=lambda:blotch('grass','#a9b862',['#c3cb74','#8ea653','#b9bd62','#7f9c55','#d0c878'],11,tufts), sand=lambda:blotch('sand','#ecd4a2',['#f7e4b8','#dcbf8b','#e9cd9e','#f3dcae'],12,shells),
 rock=lambda:blotch('rock','#c3b8ae',['#ded2c0','#a59da2','#cbbca8','#b4abb4'],13,rockx), leaf=lambda:blotch('leaf','#a9b97a',['#c9d290','#8fa368','#b8c47e'],14,leafs))
if __name__=='__main__':
    for k in (sys.argv[1:] or JOBS): JOBS[k]()
    print('painted',*(sys.argv[1:] or JOBS))
