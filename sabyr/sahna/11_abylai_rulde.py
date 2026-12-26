import cv2,numpy as np
R='/home/user/3/';W,H=1530,2720
G=lambda z,s:cv2.GaussianBlur(z,(0,0),s);rd=lambda p,f=1:cv2.imread(p,f).astype(np.float32)/255
Y,X=np.mgrid[0:H,0:W].astype(np.float32);rng=np.random.default_rng(11)
def poly(p,b=0,c=1.):
    z=np.zeros((H,W),np.float32);cv2.fillPoly(z,[np.array(p,np.int32)],c,cv2.LINE_AA);return (G(z,b) if b else z)[...,None]
def lens(x,r):
    k=np.zeros((2*r+1,2*r+1),np.float32);cv2.circle(k,(r,r),r,1,-1);k/=k.sum()
    l=x.clip(0,1)**2.2;l=l*(1+2.5*np.clip(x.max(2,keepdims=True)-.8,0,1)/.2);return cv2.filter2D(l,-1,k,borderType=cv2.BORDER_REFLECT).clip(0,1)**(1/2.2)
# ---- Abylai's own SUV, looking back; the boss is taken out of the shot
u=cv2.imread(R+'sabyr/sahna/04_bastyq_artqy_oryndyq.png');q=.25
sm=cv2.resize(u,None,fx=q,fy=q,interpolation=cv2.INTER_AREA);k=np.zeros(sm.shape[:2],np.uint8)
D=lambda p:(np.array([((x-790)*1530/790*q,y*2720/1415*q) for x,y in p])).astype(np.int32)
cv2.fillPoly(k,[D([(930,420),(975,335),(1360,300),(1400,420),(1470,560),(1510,700),(1545,900),(1500,1400),(870,1400),(830,900),(880,740),(905,560)])],255)
sm=cv2.resize(cv2.inpaint(sm,k,5,cv2.INPAINT_TELEA),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
kk=G(cv2.resize(k,(W,H)).astype(np.float32)/255,6)[...,None];b=u.astype(np.float32)/255;b=b*(1-kk)+sm*kk
# rear window with the evening avenue behind
st=rd(R+'sabyr/foto/08_ake_koligi.png');st=cv2.resize(st[330:1190,54:1530][:,::-1],(1000,583),interpolation=cv2.INTER_AREA);st=lens(st*.80,13)*np.array([.86,.97,1.06],np.float32)
rw=np.zeros_like(b);rw[830:1413,265:1265]=st
fr=poly([(330,850),(1200,850),(1290,1330),(240,1330)],3);gl=poly([(362,880),(1168,880),(1250,1300),(280,1300)],3)
b=b*(1-fr)+np.array([.05,.052,.055],np.float32)*fr;b=b*(1-gl)+rw*gl*1.0
seat=poly([(200,1300),(1330,1300),(1400,1500),(1400,H),(130,H),(130,1500)],8);b=b*(1-seat)+np.array([.075,.075,.075],np.float32)*seat
s=1.22;b=cv2.warpAffine(b,np.float32([[s,0,-250],[0,s,-330]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,1)
b=lens(b*np.array([.86,.97,1.10],np.float32)*1.12,16)
# driver's seat and headrest
hr=np.zeros((H,W),np.float32)
cv2.ellipse(hr,(845,1010),(395,330),0,180,360,1.,-1,cv2.LINE_AA);cv2.fillPoly(hr,[np.array([(450,1010),(1240,1010),(1200,1290),(490,1290)])],1.)
cv2.fillPoly(hr,[np.array([(330,1420),(480,1330),(1250,1330),(1400,1440),(1530,1900),(1530,H),(120,H),(170,1900)])],1.)
hr=G(hr,7);rim=np.clip(hr-cv2.warpAffine(G(hr,14),np.float32([[1,0,-20],[0,1,14]]),(W,H),borderMode=cv2.BORDER_REPLICATE),0,1)
lea=np.array([.082,.085,.092],np.float32)*(1+.5*np.exp(-((Y-760)/170)**2))[...,None]
o=b*(1-hr[...,None])+lea*hr[...,None]+(rim*hr)[...,None]*np.array([.10,.22,.38],np.float32)*.8
# ---- Abylai
a=rd('ab2.png');m=rd('ab2_m.png',0);m=cv2.erode(m,np.ones((3,3)))
m=cv2.fillPoly(m.copy(),[np.array([(300,2280),(330,2200),(420,2300),(420,2752),(270,2752)])],1.);c=(m>.97).astype(np.float32)
hole=np.zeros_like(m);cv2.fillPoly(hole,[np.array([(296,2250),(352,2250),(352,2752),(270,2752)])],1.);bright=((a.min(2)>.22)*hole);bright=cv2.dilate(bright,np.ones((9,9)));a=a*(1-G(bright,2)[...,None])+.03*G(bright,2)[...,None]
d=G(c,8)[...,None];inn=G(a*c[...,None],8)/np.maximum(d,1e-3);e=((1-c)*np.clip(d[...,0]*6,0,1))[...,None];a=a*(1-e)+np.minimum(a,inn)*e
s,dx,dy=1.2,-130,-330;T=np.float32([[s,0,dx],[0,s,dy]])
A=cv2.warpAffine(a,T,(W,H),flags=cv2.INTER_LANCZOS4).clip(0,1);M=G(cv2.warpAffine(m,T,(W,H)).clip(0,1),1.1)
l=(A@np.array([.11,.59,.3],np.float32))[...,None];A=(l+(A-l)*.92)*1.16*np.array([.90,1.,1.12],np.float32)
sh=np.clip(M-cv2.warpAffine(G(M,16),np.float32([[1,0,-22],[0,1,4]]),(W,H),borderMode=cv2.BORDER_REPLICATE),0,1)*M
A=A+sh[...,None]*np.array([.16,.48,.90],np.float32)*.5
# low sun coming in on the face
F=np.exp(-(((X-800)/420)**2+((Y-870)/420)**2))[...,None]
A=A*(1+F*np.array([.0,.10,.20],np.float32));A=1-(1-A.clip(0,1))**(1+.16*F)
# seat belt over the coat
t=np.linspace(0,1,60);bx=1262+(330-1262)*t+70*np.sin(np.pi*t);by=1290+(3060-1290)*t;tx,ty=np.gradient(bx),np.gradient(by);n=np.hypot(tx,ty);nx,ny=-ty/n,tx/n
L=np.stack([bx+nx*47,by+ny*47],1);Q=np.stack([bx-nx*47,by-ny*47],1);bm=poly(np.concatenate([L,Q[::-1]]),1.3)[...,0]
i=np.argmin(np.abs(by[None]-Y[:,:1]),1);dist=((X-bx[i][:,None])*nx[i][:,None]+(Y-by[i][:,None])*ny[i][:,None])
bc=.095+.02*np.sin(dist*.9)+.05*np.exp(-((np.abs(dist)-42)/4)**2)+.03*np.exp(-((dist+15)/30)**2)
bc=bc[...,None]*np.array([.92,.97,1.05],np.float32)*(1.15-.35*np.clip((Y-1300)/1300,0,1))[...,None]
sd=G(np.roll(bm,(16,-8),(0,1)),13)[...,None];A=A*(1-.55*sd*(1-bm[...,None]));A=A*(1-bm[...,None])+bc*bm[...,None]
o=o*(1-.45*np.roll(G(M,30),(12,-10),(0,1))[...,None]*hr[...,None]*(1-M[...,None]))
o=o*(1-M[...,None])+A*M[...,None]
# ---- steering wheel close to the lens
w=np.zeros((H,W),np.float32);cv2.ellipse(w,(790,3130),(850,740),0,180,360,1.,165,cv2.LINE_AA);w=G(w,11)
hi=np.zeros((H,W),np.float32);cv2.ellipse(hi,(790,3118),(885,775),0,205,345,1.,16,cv2.LINE_AA);hi=G(hi,13)
o=o*(1-.55*np.roll(G(w,28),-34,0)[...,None]*(1-w[...,None]))
o=o*(1-w[...,None])+np.array([.055,.057,.062],np.float32)*w[...,None]+(hi*w)[...,None]*np.array([.16,.27,.42],np.float32)*.9
# sun veil, grade, grain
v=np.exp(-(((X-1500)/620)**2+((Y-720)/760)**2))[...,None];o=1-(1-o.clip(0,1))*(1-v*np.array([.08,.24,.42],np.float32)*.42)
o=((o-.5)*1.06+.495).clip(0,1);o*=(1-.30*np.clip(np.hypot((X-790)/1100,(Y-1100)/1900)-.42,0,1))[...,None]
z=((o+rng.normal(0,.010,(H,W,1))).clip(0,1)*255).astype(np.uint8);cv2.imwrite('s11.png',z);cv2.imwrite('s11.jpg',cv2.resize(z,(787,1400),interpolation=cv2.INTER_AREA))
