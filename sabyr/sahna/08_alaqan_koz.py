import cv2,numpy as np
R='/home/user/3/';W,H=1530,2720
G=lambda z,s:cv2.GaussianBlur(z,(0,0),s)
Y,X=np.mgrid[0:H,0:W].astype(np.float32);rng=np.random.default_rng(8)
LW=np.array([.11,.59,.3],np.float32)
def over(o,c,m):return o*(1-m[...,None])+c*m[...,None]
# background: Plaza jam, defocused
b=cv2.imread('p2.png').astype(np.float32)/255;b=cv2.resize(b[560:1760,700:1375],(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1)
ker=np.zeros((61,61),np.float32);cv2.circle(ker,(30,30),30,1,-1);ker/=ker.sum()
o=cv2.filter2D(b**2.3,-1,ker,borderType=cv2.BORDER_REFLECT)**(1/2.3)*.85
# boss looming behind the right shoulder
p=cv2.imread(R+'foto/v4/11_bastyq.png').astype(np.float32)/255
s=1.02;q=cv2.warpAffine(p,np.float32([[s,0,1010-745*s],[0,s,560-790*s]]),(W,H),flags=cv2.INTER_CUBIC).clip(0,1)
from PIL import Image
bm=cv2.imread('fr/boss_m.png',0).astype(np.float32)/255
bz=np.zeros_like(bm);cv2.fillPoly(bz,[(np.array([(0,500),(60,400),(110,370),(180,360),(185,290),(215,95),(310,95),(370,300),(400,340),(500,370),(500,884),(0,884)])*3.04).astype(int)],1.);bm=np.maximum(bm,G(bz,5))
bm=G(cv2.warpAffine(bm,np.float32([[s,0,1010-745*s],[0,s,560-790*s]]),(W,H)),2)
bm=bm*np.clip((X-330)/260,0,1)**1.3 if False else np.where(Y>900,bm*np.clip((X-300)/280,0,1),bm)
eye=np.clip(q[...,2]-q[...,0]*1.2-.5,0,1)*(np.hypot((X-1010)/260,(Y-560)/140)<1)
o=over(o,G(q,2.4)*.72,bm*.97)
o=o+G(eye,14)[...,None]*np.array([.05,.35,1.],np.float32)*1.6
n=sum(cv2.resize(rng.random((H//d,W//d)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*w for d,w in((280,.45),(130,.33),(55,.22)))
sm=np.clip((n-.42)*3,0,1)*np.clip((X-180)/350,0,1)*np.clip((Y-900)/500,0,1)*.75
o=over(o,np.array([.05,.045,.045],np.float32),sm)
# Abylai
a=cv2.imread(R+'oblozhka/poster/abylai.jpg').astype(np.float32)/255;m=cv2.imread(R+'oblozhka/poster/abylai_m.png',0).astype(np.float32)/255
m=cv2.erode(m,np.ones((5,5)))
s=1.46;T=np.float32([[s,0,700-745*s],[0,s,1430-1000*s]])
A=cv2.warpAffine(a,T,(W,H),flags=cv2.INTER_CUBIC).clip(0,1);M=G(cv2.warpAffine(m,T,(W,H)),1.4)
# coat without the sack: body from the other approved portrait, seam under the chin
a2=cv2.imread('ab2.png').astype(np.float32)/255;m2=cv2.imread('ab2_m.png',0).astype(np.float32)/255
s2=1.74;T2=np.float32([[s2,0,567-709*s2],[0,s2,1885-1328*s2]])
A2=cv2.warpAffine(a2,T2,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,1)*1.05;M2=G(cv2.warpAffine(m2,T2,(W,H),borderMode=cv2.BORDER_REPLICATE),1.4)
hd=np.zeros((H,W),np.float32);cv2.fillPoly(hd,[np.array([(0,0),(W,0),(W,1560),(1040,1590),(985,1640),(860,1790),(740,1885),(600,1915),(480,1880),(400,1780),(330,1640),(0,1600)])],1.);hd=G(hd,9)
M2=M2*np.where(X<640,np.clip((Y-1800)/45,0,1),(Y>1500));A=A*hd[...,None]+A2*(1-hd[...,None]);M=np.maximum(M*hd,M2*(1-hd))
l=(A@LW)[...,None];A=(l+(A-l)*.85)*.95*np.array([.95,1.,1.05],np.float32)
r=np.clip(M-cv2.warpAffine(G(M,16),np.float32([[1,0,22],[0,1,4]]),(W,H),borderMode=cv2.BORDER_REPLICATE),0,1)*M
A=A+r[...,None]*np.array([.16,.48,.9],np.float32)*.55
A=A*(1-.45*np.clip((X-900)/500,0,1))[...,None]
o=o*(1-.3*G(M,40)[...,None]*(1-M[...,None]));o=over(o,A,M)
# the palm over his eyes
h=cv2.imread(R+'src/boss_cut.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/255;h=h[820:1720,900:1300]
hm=np.zeros(h.shape[:2],np.float32)
P=[(135,318),(150,420),(180,500),(193,560),(185,592),(150,625),(135,652),(122,700),(103,740),(106,756),(118,752),(140,712),(160,680),(176,660),(188,690),(182,740),(162,790),(138,835),(148,846),(185,838),(212,812),(232,802),(262,792),(286,760),(299,715),(300,640),(302,560),(306,470),(319,452),(304,440),(322,366),(302,366),(313,276),(285,300),(262,262),(235,190),(190,120),(120,150),(100,240)]
cv2.fillPoly(hm,[(np.array(P)*16).astype(int)],1.,cv2.LINE_AA,4);hm=G(hm,1.2)*h[...,3]
s=2.35;th=np.deg2rad(68);c_,s_=np.cos(th)*s,np.sin(th)*s
px,py=218,700;tx,ty=592,1288   # knuckles land on the eyes
T=np.float32([[c_,-s_,tx-c_*px+s_*py],[s_,c_,ty-s_*px-c_*py]])
hc=cv2.warpAffine(h[...,:3],T,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,1);hk=cv2.warpAffine(hm,T,(W,H)).clip(0,1)
sh=G(cv2.warpAffine(hk,np.float32([[1,0,-6],[0,1,34]]),(W,H)),20)*M
o=o*(1-.62*sh*(1-hk))[...,None]
hc=np.clip((hc+(hc-G(hc,2.5))*.5)*1.12,0,1);er=np.clip(hk-cv2.warpAffine(G(hk,10),np.float32([[1,0,3],[0,1,14]]),(W,H)),0,1)*hk
hc=hc+er[...,None]*np.array([.12,.36,.7],np.float32)*.5
o=over(o,hc,hk)
o=((o.clip(0,1)-.5)*1.07+.48).clip(0,1);o=o*(1-.32*np.clip(np.hypot((X-720)/1050,(Y-1250)/1800)-.4,0,1))[...,None]
u=((o+rng.normal(0,.011,(H,W,1))).clip(0,1)*255).astype(np.uint8);cv2.imwrite('s8.png',u);cv2.imwrite('s8.jpg',cv2.resize(u,(787,1400),interpolation=cv2.INTER_AREA))
