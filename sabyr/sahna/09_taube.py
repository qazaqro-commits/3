import cv2,numpy as np
R='/home/user/3/';W,H=1530,2720;S=W/720
G=lambda z,s:cv2.GaussianBlur(z,(0,0),s)
Y,X=np.mgrid[0:H,0:W].astype(np.float32);rng=np.random.default_rng(9)
def up(a):return cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4)
f=cv2.imread('fr/t0.png').astype(np.float32)/255
m=cv2.imread('fr/t0_m.png',0)
# parts of the dark coat the cut-out missed
k=2
for p in([(170,340),(212,362),(236,396),(248,440),(205,560),(150,560),(180,440)],[(190,585),(235,610),(300,585),(347,560),(350,640),(150,640)],[(0,300),(60,320),(120,420),(200,600),(200,640),(0,640)]):
    z=np.zeros_like(m);cv2.fillPoly(z,[np.array(p)*k],255);m=np.maximum(m,G(z.astype(np.float32),1.2).astype(np.uint8))
M=up(m.astype(np.float32)/255).clip(0,1);M=G(M,1.6);M=((G(M,2.2)-.66)/.32).clip(0,1)
A=up(f).clip(0,1)
# remove the blue room light: neutral coat, natural skin, then a warm low sun
A=A**.95*np.array([.70,.90,1.22],np.float32)
l=(A@np.array([.11,.59,.3],np.float32))[...,None];sk=G(np.clip((A[...,2]-A[...,0]*1.02)*9,0,1),9)[...,None]
A=(l+(A-l)*(.30+.58*sk))*(1.08+.06*sk)*(1+sk*np.array([-.06,.0,.07],np.float32))
E=lambda cx,cy,rx,ry:np.exp(-(((X-cx)/rx)**2+((Y-cy)/ry)**2))[...,None]
edge=np.clip(M-cv2.warpAffine(G(M,18),np.float32([[1,0,-24],[0,1,3]]),(W,H),borderMode=cv2.BORDER_REPLICATE),0,1)*M
A=A+edge[...,None]*np.array([.14,.48,.95],np.float32)*.26
A=A*(1+E(800,900,420,620)*np.array([.0,.07,.15],np.float32))
A=(A+(A-G(A,2.0))*.12).clip(0,1)
# street at sunset through the side window, out of focus
b=cv2.imread('p1.png').astype(np.float32)/255
b=cv2.resize(b[900:1900,900:1462],(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1)
ker=np.zeros((81,81),np.float32);cv2.circle(ker,(40,40),40,1,-1);ker/=ker.sum()
b=cv2.filter2D(b**2.4,-1,ker,borderType=cv2.BORDER_REFLECT)**(1/2.4)*.80
o=b
# car roof and rear pillar
c=np.zeros((H,W),np.float32)
cv2.fillPoly(c,[np.array([(0,0),(W,0),(W,250),(900,170),(420,230),(250,520),(150,1500),(0,1700)])],1.)
cv2.fillPoly(c,[np.array([(0,2150),(W,1960),(W,H),(0,H)])],1.)
c=G(c,16)[...,None];tr=np.array([.055,.06,.07],np.float32)*(1+.6*(np.clip(1-abs(Y-250)/160,0,1)[...,None]))
o=o*(1-c)+tr*c
# boss falling to ash
a=cv2.imread(R+'src/boss_cut.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/255
a[...,:3]*=a[...,3:];s=1.42;q=cv2.warpAffine(a,np.float32([[s,0,1140-590*s],[0,s,560-330*s]]),(W,H)).clip(0,1)
bm=q[...,3];bc=q[...,:3]/np.maximum(bm,.03)[...,None]
n=sum(cv2.resize(rng.random((H//d,W//d)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*w for d,w in((150,.35),(50,.35),(16,.3)))
ph=n*1.25+np.clip(X-1080,0,None)/900+np.clip(Y-1080,0,None)/1100+.10
d=1-np.clip((ph-.98)*7,0,1);kk=G(bm*d,2.5)[...,None]
hot=np.clip(1-abs(ph-.98)/.09,0,1)*bm
o=o*(1-.96*kk)+G(bc,2.6)*.85*.96*kk
g=G(hot,3)[...,None];o=o+(g*.9+G(hot,22)[...,None]*.6)*np.array([.06,.36,1.],np.float32)
f1=np.zeros((H,W),np.float32);f2=f1.copy()
for _ in range(900):
    x=1000+abs(rng.normal(0,330));y=1000+rng.normal(0,520)-(x-1000)*.5;r=rng.uniform(1.5,8)
    cv2.ellipse(f1 if rng.random()<.72 else f2,(int(x),int(y)),(int(r+1),max(1,int(r*.5))),rng.uniform(0,180),0,360,float(rng.uniform(.35,.95)),-1,cv2.LINE_AA)
f1=G(f1,2)[...,None];f2=G(f2,2)[...,None]
o=o*(1-f1*.8)+np.array([.13,.13,.14],np.float32)*f1*.8+(f2+G(f2[...,0],12)[...,None])*np.array([.1,.45,1.],np.float32)
o=o*(1-.25*G(M,45)[...,None]*(1-M[...,None]))
o=o*(1-M[...,None])+A*M[...,None]
# golden light returning in the chest
o=o+(E(420,2110,300,300)*.62+E(420,2110,90,90)*.55)*np.array([.10,.52,1.],np.float32)*(.35+.65*l)
v=E(1330,900,700,800);o=1-(1-o.clip(0,1))*(1-v*np.array([.05,.16,.30],np.float32)*.35)
o=((o-.5)*1.06+.49).clip(0,1);o=o*(1-.3*np.clip(np.hypot((X-765)/1100,(Y-1250)/1900)-.45,0,1))[...,None]
u=((o+rng.normal(0,.011,(H,W,1))).clip(0,1)*255).astype(np.uint8)
cv2.imwrite('s9.png',u);cv2.imwrite('s9.jpg',cv2.resize(u,(787,1400),interpolation=cv2.INTER_AREA))
