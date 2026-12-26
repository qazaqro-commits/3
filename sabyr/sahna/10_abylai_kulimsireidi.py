import cv2,numpy as np
R='/home/user/3/';W,H=1530,2720
rd=lambda p,f=1:cv2.imread(p,f).astype(np.float32)/255
G=lambda z,s:cv2.GaussianBlur(z,(0,0),s)
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
st=lambda v,a,b:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
def place(a,s,x,y):
    return cv2.warpAffine(a,np.float32([[s,0,x],[0,s,y]]),(W,H),flags=cv2.INTER_LANCZOS4 if s>1 else cv2.INTER_AREA)
# background: far end of the Plaza road at sunset
b=rd('p2.png');bg=b[60:1560,686:1530];bg=cv2.resize(bg,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1)
def lens(x,r):
    k=np.zeros((2*r+1,2*r+1),np.float32);cv2.circle(k,(r,r),r,1,-1);k/=k.sum()
    l=x**2.2;l=l*(1+3*np.clip(x.max(2,keepdims=True)-.85,0,1)/.15)
    return cv2.filter2D(l,-1,k,borderType=cv2.BORDER_REFLECT).clip(0,1)**(1/2.2)
o=lens(bg,17)
# jinns left behind on the roadside, dissolving into ash
rng=np.random.default_rng(3)
n=sum(cv2.resize(rng.random((H//q,W//q)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*w for q,w in((90,.35),(30,.35),(10,.3)))
def demon(o,f,s,x,y,edge):
    a=cv2.imread(f,cv2.IMREAD_UNCHANGED).astype(np.float32)/255
    c=place(a[...,:3]*a[...,3:],s,x,y).clip(0,1);m=place(a[...,3],s,x,y).clip(0,1)
    d=np.clip((n-.5+ (st(-Y,-edge[1],-edge[0])*-.0) )*6+1.75-st(-X,-edge[2]-120,-edge[2]+200)*.0-st(-Y,-edge[1],-edge[0])*1.0,0,1)
    k=np.clip(m*d,0,1);k=G(k,3);c=G(c/np.maximum(m,.05)[...,None]*(m>.02)[...,None],2.2)
    c=c*.75+np.array([.10,.14,.20],np.float32)*.55
    e=np.clip(G(m*(1-d),4)-.1,0,1)*np.clip(G(m*d,8)*2,0,1)
    o=o*(1-k[...,None]*.93)+c*k[...,None]*.93
    return o+e[...,None]*np.array([.08,.38,.95],np.float32)*.8, m
o,m1=demon(o,R+'src/boss_cut.png',.30,-40,1100,(1100,1500,300))
o,m2=demon(o,R+'src/jinn_cut.png',.25,215,1230,(1200,1500,500))
# Abylai
a=rd('ab2.png');m=rd('ab2_m.png',0)
print(a.shape,m.shape)
m=cv2.erode(m,np.ones((3,3)))
k=(m>.97).astype(np.float32);d=G(k,8)[...,None];inn=G(a*k[...,None],8)/np.maximum(d,1e-3);e=((1-k)*np.clip(d[...,0]*6,0,1))[...,None]
a=a*(1-e)+np.minimum(a,inn)*e
s=float(__import__('sys').argv[1]);dx,dy=map(float,__import__('sys').argv[2:4])
A=place(a,s,dx,dy).clip(0,1);M=G(place(m,s,dx,dy).clip(0,1),1.0)
l=(A@np.array([.11,.59,.3],np.float32))[...,None]
A=l+(A-l)*.92
A=A*1.18*np.array([.90,1.0,1.12],np.float32)
# golden side light from the setting sun on the right
sh=np.clip(M-cv2.warpAffine(G(M,16),np.float32([[1,0,-22],[0,1,4]]),(W,H),borderMode=cv2.BORDER_REPLICATE),0,1)*M
A=A+sh[...,None]*np.array([.18,.52,.95],np.float32)*.55
face=l[...,0]*st(X,dx+560*s,dx+960*s)
A=A+(.6*face*np.exp(-((Y-(dy+1050*s))/(620*s))**2))[...,None]*np.array([.05,.22,.45],np.float32)*.55
A=1-(1-A.clip(0,1))**1.12
sd=G(M,40)[...,None];o=o*(1-.22*sd*(1-M[...,None]))
o=o*(1-M[...,None])+A*M[...,None]
# ash flakes and embers drifting away from the jinns
f=np.zeros((H,W),np.float32);g=f.copy()
for _ in range(520):
    x=rng.normal(330,230)+abs(rng.normal(0,120));y=1480-abs(rng.normal(0,430));q=rng.uniform(1,4.5)
    cv2.ellipse(f if rng.random()<.7 else g,(int(x),int(y)),(int(q+1),max(1,int(q*.5))),rng.uniform(0,180),0,360,float(rng.uniform(.3,.9)),-1,cv2.LINE_AA)
keep=(1-M)[...,None];f=G(f,1.3)[...,None]*keep;g=G(g,1.5)[...,None]*keep
o=o*(1-f*.8)+np.array([.16,.17,.19],np.float32)*f*.8;o=o+(g+G(g,8)[...,None] if g.ndim==2 else g)*np.array([.10,.45,1.0],np.float32)*.9
# soft sun veil, grade, grain
v=np.exp(-(((X-1330)/800)**2+((Y-820)/700)**2))[...,None];o=1-(1-o.clip(0,1))*(1-v*np.array([.10,.24,.40],np.float32)*.38)
o=((o-.5)*1.06+.49).clip(0,1);o=o*(1-.22*np.clip(np.hypot((X-765)/1100,(Y-1300)/1900)-.45,0,1))[...,None]
o=(o+rng.normal(0,.010,(H,W,1)).astype(np.float32)).clip(0,1)
cv2.imwrite('fin.png',(o*255).astype(np.uint8));cv2.imwrite('fin.jpg',cv2.resize((o*255).astype(np.uint8),(787,1400),interpolation=cv2.INTER_AREA))
