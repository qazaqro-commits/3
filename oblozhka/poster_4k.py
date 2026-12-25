"""РИЯ кино постері, 4K нұсқа (2160x3840; координаттар 1440x2560 торында). python3 oblozhka/poster_4k.py"""
import os,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
H=os.path.dirname(os.path.abspath(__file__));K=1.5;W0,H0=1440,2560;W,HH=int(W0*K),int(H0*K);P=lambda n:os.path.join(H,n)
def L(p,m='RGB'): return np.asarray(Image.open(P(p)).convert(m)).astype(np.float32)/255
Y,X=np.mgrid[0:HH,0:W].astype(np.float32)/K
st=lambda v,a,b:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
G=lambda z,s:cv2.GaussianBlur(z,(0,0),s*K)
def put(im,s,x,y,flip=False,fill=0):
    s,x,y=s*K,x*K,y*K
    if flip: im=im[:,::-1].copy()
    if s<1: im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    elif s>1: im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_LANCZOS4)
    return cv2.warpAffine(im,np.float32([[1,0,x],[0,1,y]]),(W,HH),borderValue=(fill,)*3)
def lum(z): return (z@np.array([.3,.59,.11],np.float32))[...,None]
# аспан мен түтін
sky=put(L('../src/shield.png'),.98,-30,-60);o=sky*.62
o=o*(1-st(Y,1050,1500))[...,None]+np.array([.02,.04,.07],np.float32)*st(Y,1050,1500)[...,None]
# бастық жын: түтін ішінде көмескі
bs=.52;b=put(L('../foto/v4/11_bastyq.png'),bs,720-int(735*bs),-30)
g=lum(b);b2=(b*.45+g*np.array([.40,.55,.75],np.float32)*.55)*.50
eye=np.clip(b[...,0]-b[...,2]*1.2-.45,0,1)[...,None]*b*2.2
bm=(1-st(np.hypot((X-720)/470,(Y-400)/480),.55,1.0))*(1-st(Y,560,900))
o=o*(1-.88*bm[...,None])+(b2+eye*.8)*bm[...,None]
eg=G(eye*bm[...,None],26);o+=eg*1.3
# үй мен қорған (фильмдегі үй)
hs=.60;h=L('../foto/v4/09_qoly_kuiedi.png');hx,hy=368,1140
hh=put(h,hs,hx,hy);hw=int(1520*hs)
house=(hh,st(Y,1530,1700)*st(X,hx,hx+210)*(1-st(X,hx+hw-150,hx+hw)))
def person(n,s,x,y,flip,expo,tint,sat=.8,shp=.5,face=None,lift=0,gam=1):
    a=L(f'poster/{n}.jpg');m=L(f'poster/{n}_m.png','L')
    m=cv2.erode(m,np.ones((5,5)))
    k=(m>.97).astype(np.float32);d=G(k,8)[...,None];inn=G(a*k[...,None],8)/np.maximum(d,1e-3);e=((1-k)*np.clip(d[...,0]*6,0,1))[...,None]
    a=a*(1-e)+np.minimum(a,inn)*e
    a=put(a,s,x,y,flip);m=G(put(m,s,x,y,flip),.8)
    l=lum(a);a=l+(a-l)*sat;a=a*expo*(1+(np.array(tint,np.float32)-1)*(1-.6*l))
    if gam!=1: a=np.clip(a,0,1)**gam
    l=lum(a)[...,0];lc=l-cv2.resize(G(cv2.resize(l,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),9),(W,HH),interpolation=cv2.INTER_LINEAR)
    a=a*(1+np.clip(lc,-.10,.10)*.30/np.maximum(l,.12))[...,None]
    if face:
        fx,fy,rx,ry=face;f=np.exp(-(((X-fx)/rx)**2+((Y-fy)/ry)**2)**1.4)[...,None];a=1-(1-np.clip(a,0,1))**(1+lift*f)
    a=np.clip(a+(a-G(a,1.1))*shp,0,1)
    return a,m
def over(o,a,m,shade=.55):
    s=G(m,34)[...,None];o=o*(1-shade*s*(1-m[...,None]));return o*(1-m[...,None])+a*m[...,None]
def rim(m,dx,w=10):
    M=np.float32([[1,0,dx*K],[0,1,4*K]]);return np.clip(m-cv2.warpAffine(G(m,w),M,(W,HH)),0,1)*m
cold=(.90,.99,1.05);AX,AY=258,400
apa=person('apa',.44,-62,945,True,1.12,(.97,1.0,.99),.88,.30,(262,1235,140,200),.50,.90)
bl=person('bloger2',.58,646,580,True,1.02,(.95,1.0,1.02),.84,.30,(1255,1235,140,170),.40,.92)
ab=person('abylai',.64,AX,AY,False,1.24,(.97,1.0,.98),.90,.35,(705,860,170,230),.30,.94)
# түптері тұманға сіңеді
fd=lambda a,b:1-st(Y,a,b)
apa=(apa[0]+rim(apa[1],-10)[...,None]*np.array([.9,.5,.2],np.float32)*.30,apa[1]*fd(1480,1800))
bl=(bl[0]+rim(bl[1],12)[...,None]*np.array([.35,.6,1],np.float32)*.30,bl[1]*fd(1480,1770))
ab=(ab[0]+rim(ab[1],12)[...,None]*np.array([.4,.65,1],np.float32)*.35,ab[1]*fd(1560,1880)*(1-st(X+np.clip(Y-1380,0,200)*.7,1185,1238)))
# бас айналасындағы жарық
halo=np.exp(-(((X-705)/420)**2+((Y-900)/420)**2));o+=halo[...,None]*np.array([.05,.085,.13],np.float32)
o=over(o,*apa,.4);o=over(o,*ab,.6);o=over(o,*bl,.6)
hm=house[1]*(1-.35*st(-Y,-1600,-1480));o=o*(1-hm[...,None])+house[0]*hm[...,None]*.95
# қорған сәулесі адамдарға төменнен
o+=(np.exp(-(((X-690)/620)**2+((Y-1720)/240)**2))[...,None]*np.array([.17,.095,.03],np.float32))*(1-.5*hm[...,None])
# тұман, қар
r=np.random.default_rng(5)
n=sum(cv2.resize(r.random((HH//q,W//q)).astype(np.float32),(W,HH),interpolation=cv2.INTER_CUBIC)*w for q,w in((320,.5),(160,.3),(80,.2)))
fog=np.clip((n-.42)*3,0,1)*np.exp(-((Y-1640)/170)**2);o+=fog[...,None]*np.array([.10,.10,.11],np.float32)
sn=np.zeros((HH,W),np.float32)
for _ in range(420):
    x,y=r.integers(0,W0),r.integers(0,H0);q=r.choice([1,1,2,2,3]);c=r.uniform(.15,.6)
    if any(np.hypot((x-a)/b,(y-c)/d)<1 for a,b,c,d in((705,190,860,260),(262,170,1220,230),(1265,170,1220,220))):continue
    cv2.line(sn,(int(x*K),int(y*K)),(int((x+q*2)*K),int((y+q*3)*K)),float(c),max(1,int(q*K)),cv2.LINE_AA)
o+=G(sn,1.1)[...,None]*np.array([.8,.9,1],np.float32)*.7
em=np.zeros((HH,W),np.float32)  # қорғаннан ұшқан ұшқындар
for _ in range(150):
    x=720+r.normal(0,330);y=1700-abs(r.normal(0,230));q=r.uniform(.8,2.2)
    if any(np.hypot((x-a)/b,(y-c)/d)<1 for a,b,c,d in((705,190,860,260),(262,170,1220,230),(1265,170,1220,220))):continue
    cv2.circle(em,(int(x*K),int(y*K)),max(1,int(q*K)),float(r.uniform(.3,1)),-1,cv2.LINE_AA)
o+=(G(em,.7)*.9+G(em,6)*2.0)[...,None]*np.array([1,.55,.18],np.float32)
o*=(1-.90*st(Y,1985,2190))[...,None]
o*=(1-.45*st(np.hypot((X-720)/900,(Y-1150)/1500),.6,1.15))[...,None]
# кино түсі: көлеңке көк-жасыл, жарық жылы
l=lum(np.clip(o,0,1));o=o*(1+(np.array([.90,1.0,1.10],np.float32)-1)*(1-l))*(1+(np.array([1.06,1.0,.92],np.float32)-1)*l)
o=np.clip(o,0,1);o=o*.8+(o*o*(3-2*o))*.2
o+=G(np.clip(o-.65,0,1),30)*.5
grain=r.normal(0,.010,(HH,W,1)).astype(np.float32)
def save(z,n):
    i=Image.fromarray((np.clip(z+grain,0,1)*255).astype('uint8'));i.save(P(n+'.png'));i.resize((1080,1920),Image.LANCZOS).save(P(n+'_1080.jpg'),quality=96,subsampling=0)
save(o,'RIYA_poster2_zhazusyz')
M=Image.new('L',(W,HH));d=ImageDraw.Draw(M)
def text(t,f,ax,size,y,sp):
    size,y,sp=int(size*K),y*K,sp*K
    F=ImageFont.truetype(P('../fonts/'+f),size);F.set_variation_by_axes(ax)
    ws=[F.getlength(c) for c in t];x=(W-sum(ws)-sp*(len(t)-1))/2
    for c,w in zip(t,ws): d.text((x,y),c,font=F,fill=255,anchor='ls');x+=w+sp
SF='NotoSerifDisplay%5Bwdth,wght%5D.ttf'
text('РИЯ',SF,[620,100],280,2205,52)
q=np.asarray(M).astype(np.float32)[...,None]/255;k=st(Y,2005,2205)[...,None]
col=np.array([1,.96,.86],np.float32)*(1-k)+np.array([.84,.58,.26],np.float32)*k
M=Image.new('L',(W,HH));d=ImageDraw.Draw(M);text('ҚАДЫР ФОНД ҰСЫНАДЫ',SF,[500,100],38,2285,11)
q2=np.asarray(M).astype(np.float32)[...,None]/255*.85
z=o*(1-.6*G(q[...,0],24)[...,None]);z=z*(1-q)+col*q;z=z*(1-q2)+np.array([.86,.80,.70],np.float32)*q2
z+=G(q[...,0],40)[...,None]*np.array([.10,.06,.02],np.float32)
save(z,'RIYA_poster2')
