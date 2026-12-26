import cv2,numpy as np
R='/home/user/3/';W,H=1530,2720
G=lambda z,s:cv2.GaussianBlur(z,(0,0),s)
Y,X=np.mgrid[0:H,0:W].astype(np.float32);rng=np.random.default_rng(15);LW=np.array([.11,.59,.3],np.float32)
over=lambda o,c,m:o*(1-m[...,None])+c*m[...,None]
rd=lambda p,f=1:cv2.imread(p,f).astype(np.float32)/255
def aff(a,s,sx,sy,dx,dy,**k):return cv2.warpAffine(a,np.float32([[s,0,dx-sx*s],[0,s,dy-sy*s]]),(W,H),flags=cv2.INTER_CUBIC,**k).clip(0,1)
# crossroads at sunset, defocused
b=rd('p1.png');b=cv2.resize(b[620:1740,900:1530],(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1)
ker=np.zeros((61,61),np.float32);cv2.circle(ker,(30,30),30,1,-1);ker/=ker.sum()
o=cv2.filter2D(b**2.3,-1,ker,borderType=cv2.BORDER_REFLECT)**(1/2.3)*.88
n=sum(cv2.resize(rng.random((H//d,W//d)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*w for d,w in((280,.45),(130,.33),(55,.22)))
# boss behind on the left
p=rd(R+'foto/v4/11_bastyq.png');bm=rd('fr/boss_m.png',0);bz=np.zeros_like(bm)
cv2.fillPoly(bz,[(np.array([(0,500),(60,400),(110,370),(180,360),(185,290),(215,95),(310,95),(370,300),(400,340),(500,370),(500,884),(0,884)])*3.04).astype(int)],1.);bm=np.maximum(bm,G(bz,5))
q=aff(p,.80,745,790,440,560);k=G(aff(bm,.80,745,790,440,560),2);ed=aff(np.pad(np.ones((bm.shape[0],bm.shape[1]-120),np.float32),((0,0),(0,120))),.80,745,790,440,560);k=k*np.where(Y>900,G(ed,40),1)
o=over(o,G(q,2.6)*.74,k*.97)
eye=np.clip(q[...,2]-q[...,0]*1.2-.5,0,1)*(np.hypot((X-440)/210,(Y-560)/110)<1);o+=G(eye,13)[...,None]*np.array([.05,.35,1.],np.float32)*1.6
# small jinn on the right
j=cv2.imread(R+'src/jinn_cut.png',-1).astype(np.float32)/255;j[...,:3]*=j[...,3:]
ys,xs=np.where(j[...,3]>.5);y0=ys.min();hx=xs[ys<y0+330].mean();s=1.75
q=aff(j,s,hx,y0+200,1290,960);jm=q[...,3];jc=q[...,:3]/np.maximum(jm,.03)[...,None];o=over(o,G(jc,2.4)*.72*np.array([.95,1,1.05],np.float32),G(jm,2.2))
sm=np.clip((n-.42)*3,0,1)*np.clip((Y-1050)/500,0,1)*.72;o=over(o,np.array([.05,.045,.045],np.float32),sm)
# Abylai: brows drawn together, mouth opened in a shout
a=rd(R+'oblozhka/poster/abylai.jpg');m=rd(R+'oblozhka/poster/abylai_m.png',0);m=cv2.erode(m,np.ones((5,5)))
h,w=m.shape;yy,xx=np.mgrid[0:h,0:w].astype(np.float32);e=lambda cx,cy,rx,ry:np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2))
dy=17*e(612,893,48,34)+17*e(692,886,48,34)-7*e(510,885,45,30)-7*e(830,885,45,30)
dx=7*e(605,893,45,30)-7*e(698,886,45,30)
dy+=5*e(570,925,55,14)+5*e(765,918,55,14)
op=np.clip((yy-1161)/13,0,1)*(1-np.clip((yy-1235)/190,0,1))*np.exp(-((xx-670)/118)**4);dy+=26*op
# inverse map by fixed point
ux,uy=np.zeros_like(xx),np.zeros_like(xx)
for _ in range(12):
    ux=cv2.remap(dx,xx-ux,yy-uy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);uy=cv2.remap(dy,xx-ux,yy-uy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
a=cv2.remap(a,xx-ux,yy-uy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,1)
a=a*(1-.30*np.exp(-(((xx-652)/14)**2+((yy-890)/38)**2)))[...,None]
OX,OY=180,-40
s=1.46;A=aff(a,s,745,1000,700+OX,1430+OY);M=G(aff(m,s,745,1000,700+OX,1430+OY),1.4)
a2=rd('ab2.png');m2=rd('ab2_m.png',0);s2=1.74
A2=aff(a2,s2,709,1328,567+OX,1885+OY,borderMode=cv2.BORDER_REPLICATE)*1.05;M2=G(aff(m2,s2,709,1328,567+OX,1885+OY,borderMode=cv2.BORDER_REPLICATE),1.4)
hd=np.zeros((H,W),np.float32);cv2.fillPoly(hd,[np.array([(-400,0),(W,0),(W,1560),(1040,1590),(985,1640),(860,1790),(740,1890),(600,1920),(480,1885),(400,1780),(330,1640),(-400,1600)])+[OX,OY]],1.);hd=G(hd,9)
M2=M2*np.where(X<640+OX,np.clip((Y-1800-OY)/45,0,1),(Y>1500+OY));A=A*hd[...,None]+A2*(1-hd[...,None]);M=np.maximum(M*hd,M2*(1-hd))
l=(A@LW)[...,None];A=(l+(A-l)*.88)*.98
r=np.clip(M-cv2.warpAffine(G(M,16),np.float32([[1,0,-22],[0,1,4]]),(W,H),borderMode=cv2.BORDER_REPLICATE),0,1)*M;A+=r[...,None]*np.array([.16,.48,.9],np.float32)*.5
A=((A-.4)*1.1+.385).clip(0,1)
o=o*(1-.3*G(M,40)[...,None]*(1-M[...,None]));o=over(o,A,M)
# fist against the glass
f=rd(R+'foto/s03_k3.png');P=np.array([(208,78),(215,57),(240,50),(270,58),(287,72),(345,118),(365,107),(385,127),(402,165),(408,243),(440,257),(520,312),(600,372),(690,482),(850,540),(960,640),(1010,760),(980,880),(900,948),(800,928),(640,848),(500,773),(400,680),(300,608),(222,543),(199,514),(228,450),(252,398),(205,366),(168,320),(142,270),(127,240),(132,213),(147,205),(144,175),(167,155),(172,120),(207,103)])+[450,1500]
fm=np.zeros(f.shape[:2],np.float32);cv2.fillPoly(fm,[(P*16).astype(int)],1.,cv2.LINE_AA,4);fm=G(fm,1.3)
s=1.72;th=np.deg2rad(22);c_,s_=np.cos(th)*s,np.sin(th)*s;px,py=450+270,1500+200;tx,ty=395,1790
T=np.float32([[c_,-s_,tx-c_*px+s_*py],[s_,c_,ty-s_*px-c_*py]])
F=cv2.warpAffine(f,T,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,1);K=cv2.warpAffine(fm,T,(W,H)).clip(0,1)
sh=G(cv2.warpAffine(K,np.float32([[1,0,26],[0,1,20]]),(W,H)),26);o=o*(1-.55*sh*(1-K))[...,None]
F=F*1.22;F=F+(F-G(F,2.5))*.35;er=np.clip(K-cv2.warpAffine(G(K,12),np.float32([[1,0,-14],[0,1,6]]),(W,H)),0,1)*K;F+=er[...,None]*np.array([.14,.42,.8],np.float32)*.35
o=over(o,F.clip(0,1),K)
# misted glass, cleared where he is; faint reflection
mist=np.clip((n-.35)*1.6,0,1)*np.clip(np.hypot((X-800)/700,(Y-1250)/1050)-.75,0,1)*.55
o=over(o,np.array([.50,.56,.62],np.float32),mist)
# door frame seen from inside the car
d=np.ones((H,W),np.float32);cv2.fillPoly(d,[np.array([(120,420),(420,120),(1390,60),(W+60,180),(W+60,2330),(40,2385),(35,2200)])],0.)
d=(G(d,60)>.5).astype(np.float32)          # round corners
gl=G(d,20);far=G(d,70)
inn=np.exp(-((gl-.72)/.14)**2)              # rubber seal catching the light
sill=np.clip((Y-2400)/60,0,1)*np.exp(-((Y-2470)/70)**2)
fr=np.array([.050,.052,.060],np.float32)*(1+.35*(n[...,None]-.5))+inn[...,None]*np.array([.03,.05,.07],np.float32)+sill[...,None]*np.array([.035,.065,.10],np.float32)*(.4+.6*np.exp(-((X-900)/600)**2))[...,None]
o=o*(1-.45*far[...,None]*(1-gl[...,None]));o=over(o,fr,gl)
o=((o.clip(0,1)-.5)*1.06+.49).clip(0,1)
u=((o+rng.normal(0,.011,(H,W,1))).clip(0,1)*255).astype(np.uint8);cv2.imwrite('s5b.png',u);cv2.imwrite('s5b.jpg',cv2.resize(u,(787,1400),interpolation=cv2.INTER_AREA))
