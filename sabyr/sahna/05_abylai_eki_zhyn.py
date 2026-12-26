import cv2,numpy as np
R='/home/user/3/';W,H=1530,2720
G=lambda z,s:cv2.GaussianBlur(z,(0,0),s)
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
rng=np.random.default_rng(4)
o=cv2.imread('p1.png').astype(np.float32)/255
o=G(o,2.2)
def cut(f):
    a=cv2.imread(f,cv2.IMREAD_UNCHANGED).astype(np.float32)/255
    ys,xs=np.where(a[...,3]>.5);return a[ys.min():ys.max()+1,xs.min():xs.max()+1]
def add(o,f,h,cx,foot,expo,tint,blur,rimk,flip=False):
    a=cut(f);a=a[:,::-1] if flip else a
    s=h/a.shape[0];p=a.copy();p[...,:3]*=p[...,3:]
    p=cv2.resize(p,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    M=np.float32([[1,0,cx-p.shape[1]/2],[0,1,foot-h]])
    q=cv2.warpAffine(p,M,(W,H)).clip(0,1)
    if blur:q=G(q,blur)
    m=q[...,3];c=q[...,:3]/np.maximum(m,.02)[...,None]
    l=(c@np.array([.11,.59,.3],np.float32))[...,None]
    c=(l+(c-l)*.88)*expo*np.array(tint,np.float32)
    # low sun from behind on the right
    r=np.clip(m-cv2.warpAffine(G(m,7),np.float32([[1,0,-9],[0,1,4]]),(W,H)),0,1)*m
    c=c+r[...,None]*np.array([.16,.50,.95],np.float32)*rimk
    c=c*(1-.35*np.clip((Y-(foot-h*.45))/(h*.45),0,1))[...,None]
    # long shadow towards the camera and contact shadow
    sh=np.zeros((H,W),np.float32)
    sm=cv2.warpAffine(p[...,3],np.float32([[1,.32,cx-p.shape[1]/2-.32*h],[0,-.42,foot+.42*h]]),(W,H))
    sh=G(sm,14)*np.exp(-np.clip(Y-foot,0,None)/420)*(Y>foot-20)
    e=np.exp(-(((X-cx)/(p.shape[1]*.36))**2+((Y-foot+8)/22)**2))
    o=o*(1-.55*np.clip(sh+e,0,1))[...,None]
    return o*(1-m[...,None])+c.clip(0,1)*m[...,None]
o=add(o,R+'src/boss_cut.png',1270,1090,2380,.72,(1.02,.98,1.0),1.6,.55)
o=add(o,R+'src/jinn_cut.png',800,395,2400,.70,(1.05,1.0,.97),1.3,.5,True)
# black smoke
n=sum(cv2.resize(rng.random((H//q,W//q)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*w for q,w in((260,.45),(120,.33),(50,.22)))
sm=np.clip((n-.40)*3.2,0,1)*(np.exp(-(((X-1090)/420)**2+((Y-1850)/620)**2))+.7*np.exp(-(((X-395)/300)**2+((Y-2120)/380)**2)))
sm=np.clip(sm,0,1)[...,None]*.72;o=o*(1-sm)+np.array([.055,.05,.05],np.float32)*sm
o=add(o,R+'src/abylai_cut.png',985,735,2560,.80,(.92,1.0,1.10),0,.6)
lo=np.clip((n-.45)*3,0,1)*np.exp(-((Y-2520)/90)**2);o=o*(1-.45*lo[...,None])+np.array([.07,.07,.08],np.float32)*.45*lo[...,None]
o=((o.clip(0,1)-.5)*1.08+.475).clip(0,1)
o=o*(1-.35*np.clip(np.hypot((X-765)/1050,(Y-1750)/1800)-.35,0,1))[...,None]
o=(o+rng.normal(0,.010,(H,W,1)).astype(np.float32)).clip(0,1)
u=(o*255).astype(np.uint8);cv2.imwrite('s4.png',u);cv2.imwrite('s4.jpg',cv2.resize(u,(787,1400),interpolation=cv2.INTER_AREA))
