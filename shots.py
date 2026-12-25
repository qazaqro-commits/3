import cv2,numpy as np,subprocess as sp,sys
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,24
cv2.setNumThreads(1)
S=lambda a:a*a*(3-2*a)
def ss(t,a,b): return float(S(np.clip((t-a)/(b-a),0,1)))
def load(n,h=2300):
    im=cv2.imread(f'src/{n}.png',cv2.IMREAD_UNCHANGED); s=h/im.shape[0]
    im=cv2.resize(im,(round(im.shape[1]*s),h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    if im.shape[2]==4: # erode edge, premultiply
        a=cv2.GaussianBlur(cv2.erode(im[...,3],np.ones((3,3))),(0,0),1.0); im=np.dstack([im[...,:3]*a[...,None],a])
    return im
def cam(im,cx,cy,z,rot=0,border=cv2.BORDER_REFLECT):
    """cx,cy: relative centre; z: zoom relative to 'cover height'"""
    h,w=im.shape[:2]; s=max(W/w,H/h)*z
    M=cv2.getRotationMatrix2D((cx*w,cy*h),rot,s); M[0,2]+=W/2-cx*w; M[1,2]+=H/2-cy*h
    return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR if s<1.3 else cv2.INTER_CUBIC,borderMode=border)
def clampc(c,z): m=.5/z; return min(max(c,m),1-m)
def push(im,t,d,p0,p1,sway=1):
    k=ss(t,-d*.15,d*1.15); a=[p0[i]+(p1[i]-p0[i])*k for i in range(3)]
    z=a[2]+.004
    return cam(im,clampc(a[0]+.0012*sway*np.sin(t*.9),z),clampc(a[1]+.0010*sway*np.sin(t*.7+1),z),z)
rng=np.random.default_rng(7)
def tile(n,seed):
    r=np.random.default_rng(seed); o=0
    for k in (4,8,16,32,64):
        g=r.random((k,k),np.float32); g=np.pad(g,((0,1),(0,1)),'wrap'); o=o+cv2.resize(g,(n,n),interpolation=cv2.INTER_CUBIC)*(4/k)
    o=(o-o.min())/(o.max()-o.min()); return o.astype(np.float32)
FOG=tile(1024,3); FOG2=tile(1024,5)
def fog(t,vx,vy,scale=1.6,src=FOG):
    h,w=int(H/scale/4),int(W/scale/4)
    xs=(np.arange(w)*2.2+vx*t)%1024; ys=(np.arange(h)*2.2+vy*t)%1024
    X,Y=np.meshgrid(xs.astype(np.float32),ys.astype(np.float32))
    return cv2.resize(cv2.remap(src,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP),(W,H),interpolation=cv2.INTER_CUBIC)
P=[rng.random((n,4)) for n in (260,110,22)]
def snow(f,t,amt=1.,wind=60):
    for (p,r,v,bl,al) in zip(P,(1.6,3.0,8),(120,210,380),(0,1.2,5),(.55,.6,.38)):
        L=np.zeros((H//2,W//2),np.float32)
        x=(p[:,0]*1300+wind*t*(v/200)+22*np.sin(t*(.6+p[:,2])+p[:,3]*6))%1300-110
        y=(p[:,1]*2100+v*t*(.75+.5*p[:,2]))%2100-90
        for X,Y,q in zip(x/2,y/2,p[:,3]):
            cv2.circle(L,(int(X*16),int(Y*16)),int(r*(.6+.7*q)*8),float(.5+.5*q),-1,cv2.LINE_AA,4)
        if bl: L=cv2.GaussianBlur(L,(0,0),bl)
        L=cv2.resize(L,(W,H))[...,None]*al*amt
        f=f+(np.array([1,.95,.9],np.float32)-f)*np.clip(L,0,1)
    return f
E_=rng.random((90,5))
def embers(f,t,amt=1.):
    L=np.zeros((H//2,W//2),np.float32)
    for a,b,c,d,e in E_:
        life=(t*(.12+.16*c)+b)%1; x=a*W+60*np.sin(t*1.3*(.5+d)+e*9)+80*life; y=H*(1.05-life*1.1)
        cv2.circle(L,(int(x*8),int(y*8)),int((1.2+2.6*d)*8),float(np.sin(np.pi*life)*(.6+.4*np.sin(t*9+e*50))),-1,cv2.LINE_AA,4)
    g=cv2.GaussianBlur(L,(0,0),5)*2.2+L; g=cv2.resize(g,(W,H))[...,None]*amt
    return f+g*np.array([.12,.45,1.],np.float32)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); R=np.hypot((xx-W/2)/(W*.75),(yy-H/2)/(H*.66)); VIG=(1-.42*np.clip(R-.45,0,1)**1.4)[...,None]
GR=[cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),.8)[...,None]*.018 for _ in range(6)]
def blob(x,y,sx,sy): return np.exp(-((xx-x)/sx)**2-((yy-y)/sy)**2)[...,None]
def fnt(n,s,w):
    f=ImageFont.truetype(f'fonts/{n}',s)
    ax=f.get_variation_axes(); f.set_variation_by_axes([w if (a.get('name') or b'') in (b'Weight','Weight') else a['default'] for a in ax]); return f
SUBF=fnt('NotoSans%5Bwdth,wght%5D.ttf',50,600)
def textlayer(lines,font,y,sp=68,fill=(255,255,255),track=0):
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines):
        w=d.textlength(l,font=font)+track*(len(l)-1); x=(W-w)/2
        if track:
            for c in l: d.text((x,y+i*sp),c,font=font,fill=255); x+=d.textlength(c,font=font)+track
        else: d.text((x,y+i*sp),l,font=font,fill=255)
    return np.asarray(im,np.float32)/255
_sub={}
def sub(f,t,items):
    for a,b,txt in items:
        if a-.15<t<b+.45:
            if txt not in _sub:
                m=textlayer(txt.split('|'),SUBF,1440); _sub[txt]=(m[...,None],np.clip(cv2.GaussianBlur(m,(0,0),9)*2.2,0,.75)[...,None])
            m,s=_sub[txt]; k=ss(t,a-.15,a+.1)*(1-ss(t,b+.2,b+.45)); f=f*(1-s*k); f=f*(1-m*k)+m*k*.97
    return f
def finish(f,t,i): return np.clip(f*VIG+GR[i%6],0,1)
def frames(p):
    raw=sp.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=sp.PIPE).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
GOLD=np.array([.35,.72,1.],np.float32)
def warp_breath(im,t,cx,cy,rx,ry,a):
    h,w=im.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype(np.float32)
    g=np.exp(-((X-cx*w)/(rx*w))**2-((Y-cy*h)/(ry*h))**2); s=np.sin(t*2*np.pi/3.6)
    return cv2.remap(im,X,(Y+g*a*s).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
# ---------------- shots
def A():
    v=frames('src/v_muse1.mp4'); D=6
    def r(t,i): return snow(v[min(i,len(v)-1)]/255.,t,.5)*ss(t,0,1.6)
    return D,r
def B():
    h=load('loc_house'); s=load('shield'); D=9.5
    # dim version of the dome image: warm highlights suppressed
    b,g,r_=cv2.split(s); warm=np.clip((r_-b)*2.4,0,1); warm=cv2.GaussianBlur(warm,(0,0),3)
    lum=(b+g+r_)/3; dark=np.dstack([lum*.62+.05,lum*.42+.02,lum*.27+.01]); m=warm[...,None]
    H_,W_=s.shape[:2]; Y,X=np.mgrid[0:H_,0:W_].astype(np.float32)
    house=np.exp(-(((X/W_-.49)/.15)**4)-(((Y/H_-.585)/.06)**4))[...,None]
    m=m*(1-house); off=s*(1-m)+dark*m*.8
    ang=np.arctan2(-(Y/H_-.69)*16/9,(X/W_-.5)); prog=np.abs(ang-np.pi/2)/np.pi  # 0 top
    def r(t,i):
        out=0
        if t<4.3:
            f=push(h,t,4.3,(.5,.55,1.05),(.52,.56,1.16))
            k=ss(t,.2,2.6); x=-500+k*1150; I=ss(t,.2,1.2)*(1-.9*ss(t,3.0,3.4))
            beam=blob(x,1560,520,190)*.75+blob(x+120,1250,420,230)*.38
            f=f+beam*I*(f*1.5+.05)*np.array([.62,.86,1.],np.float32); f=snow(f,t+6,.8); out=f*(1-ss(t,3.7,4.3))
        if t>3.7:
            u=t-3.7; k=ss(u,.7,3.0)*1.25
            a=np.clip((k-(.75-prog)*1.3)*5,0,1)[...,None]
            pl=1+.13*np.sin(u*3)+.5*np.exp(-((u-3.0)/.35)**2)
            im=off*(1-a)+(s+(pl-1)*m*s)*a
            f=push(im,u,5.8,(.5,.5,1.03),(.5,.53,1.2)); f=snow(f,t+6,.7); out=out+f*ss(t,3.7,4.3)
        return out*(1-ss(t,D-.3,D))
    return D,r
def C():
    v=frames('src/v_seed.mp4')
    def r(t,i): return v[min(i,len(v)-1)]/255.*ss(t,0,.5)*(1-ss(t,5.7,6))
    return 6,r
def Dd():
    im=load('car')
    def r(t,i):
        f=push(im,t,7,(.5,.55,1.04),(.47,.56,1.22)); f=f*(1+.05*blob(420,1050,420,360)*np.sin(t*2.1))
        return sub(snow(f,t+20,.9)*ss(t,0,.4),t,[(1.3,3.4,'Ассалаумағалейкум, апа.'),(4.3,5.5,'Өзім көтерісемін.')])
    return 7,r
def Ee():
    im=load('kids')
    def r(t,i):
        q=warp_breath(im,t,.46,.62,.2,.1,2.2)
        f=push(q,t,6.5,(.5,.5,1.05),(.5,.545,1.42)); fl=1+.035*np.sin(t*7)+.025*np.sin(t*12.3)
        f=f*(1+(fl-1)*blob(540,950,480,600))
        fg=fog(t,6,-14)[...,None]; f=f+.10*blob(500,1230,330,170)*np.clip(fg-.35,0,1)*(1+np.sin(t*1.7))
        return snow(f,t+30,.85)
    return 6.5,r
def F():
    im=load('loc_help')
    def r(t,i):
        q=warp_breath(warp_breath(im,t,.33,.5,.12,.07,2.6),t+1.4,.73,.49,.12,.07,2.4)
        f=push(q,t,7,(.5,.52,1.03),(.51,.53,1.2)); return snow(f,t+40,.9)
    return 7,r
def G():
    im=load('loc_help',2720)
    def r(t,i):
        q=warp_breath(im,t,.33,.49,.1,.06,3)
        f=push(q,t,5.5,(.34,.475,2.05),(.335,.47,2.35))
        f=f+.09*blob(560,1090,190,110)*np.clip(fog(t,20,-30)-.3,0,1)[...,None]*max(0,np.sin(t*1.8))
        return sub(snow(f,t+50,.8),t,[(1.6,3.6,'Алла разы болсын, балам.')])
    return 5.5,r
def Hh():
    im=load('loc_help',2720)
    def r(t,i):
        q=warp_breath(im,t,.73,.49,.1,.06,3)
        return sub(snow(push(q,t,4.5,(.70,.48,2.0),(.70,.475,2.2)),t+60,.8),t,[(1.0,2.4,'Алладан, апа.')])*(1-ss(t,4.0,4.5))
    return 4.5,r
def layer(f,c,x,y,s,rot=0,gain=1.,rim=None):
    h,w=c.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),rot,s); M[0,2]+=x-w/2; M[1,2]+=y-h/2
    L=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_LINEAR); a=L[...,3:]; col=L[...,:3]*gain
    if rim is not None: col=col+rim*a
    return f*(1-a)+col
def I():
    s=load('shield'); j=load('jinn_cut'); hit=3.6
    def r(t,i):
        k=t-hit; back=ss(k,0,.45) if k>0 else 0; sh=18*np.exp(-k*4)*np.sin(k*55) if k>0 else 0
        z=1.55+.05*ss(t,0,8.5); f=push(s,t,8.5,(.36,.52,1.5),(.36,.52,1.62))
        f=cv2.GaussianBlur(f,(0,0),3.2)
        reach=ss(t,.4,hit); x=1010-170*reach+210*back; y=1330-14*np.sin(t*1.5)
        fl=float(np.exp(-k*3.2)) if k>0 else 0; near=.18+.35*reach*(1-back)
        hx,hy=x-385+0*back,1490
        rim=(near*.55+fl*1.4)*blob(hx-40,1250,430,700)*GOLD*.8
        f=f*(1+.8*fl)
        f=layer(f,j,x+sh,y,.98,-3*reach+9*back,np.array([1.05,.8,.72],np.float32)*(.62+.2*reach),0)
        hh,ww=j.shape[:2]; M=cv2.getRotationMatrix2D((ww/2,hh/2),-3*reach+9*back,.98);M[0,2]+=x+sh-ww/2;M[1,2]+=y-hh/2
        L=cv2.warpAffine(j,M,(W,H)); f=f+L[...,:3]*rim*2.6
        if k>0:
            f=f+GOLD*(fl*1.5*blob(455,1490,150,150)+fl*.8*blob(455,1490,480,520)); 
            for q in range(26):
                a=q*2.39; d=(120+260*((q*.37)%1))*(1-np.exp(-k*3)); 
                if fl>.02: cv2.circle(f,(int(455+np.cos(a)*d),int(1490+np.sin(a)*d+160*k*k)),int(2+3*((q*.71)%1)),(float(.35*fl*2),float(.8*fl*2),float(1.*fl*2)),-1,cv2.LINE_AA)
            sm=np.clip(fog(t,30,90,1.2)-.38,0,1)[...,None]*blob(x-330,1330-60*k,210,330)*ss(k,.1,.8)*(1-ss(k,2.8,4.6))*1.5
            f=f*(1-np.clip(sm,0,.85))+sm*.24
        f=snow(f,t+70,.8)
        return sub(f*ss(t,0,.4),t,[(5.2,6.4,'Өте алмаймын…')])*(1-ss(t,8.0,8.5))
    return 8.5,r
def J():
    p=load('loc_palace'); j=load('jinn')
    def r(t,i):
        if t<4:
            f=push(p,t,4,(.5,.5,1.02),(.55,.53,1.28)); fg=np.clip(fog(t,18,8)-.35,0,1)[...,None]
            f=f+fg*.16*np.array([.9,.8,.7],np.float32)*(yy/H)[...,None]; red=blob(540,1500,800,360); f=f+red*f*.35*np.sin(t*3.1)*np.array([.2,.3,1],np.float32)
            f=embers(f,t)*ss(t,0,.7)
        else:
            u=t-4; bow=ss(u,.1,1.2)
            q=warp_breath(j,t,.45,.28,.2,.09,4)
            f=push(q,u,7,(.45,.33,1.55),(.42,.29,1.95)); f=f*(1+.06*np.sin(u*8)+.04*np.sin(u*13))
            f=embers(f,t,.8)
            f=sub(f,t,[(5.0,6.0,'Қожайын…'),(6.9,10.3,'Ол мақтау үшін емес,|үнсіз істеп жатыр.')])
        return f
    return 11.2,r
def K():
    b=load('boss',2720); c=load('boss_cut',2720)
    h,w=b.shape[:2]
    def r(t,i):
        k=ss(t,-1,13); z=1.12+1.05*k; cy=.36-.125*k; cx=.5-.02*k
        br=np.sin(t*2*np.pi/4)
        bg=cv2.GaussianBlur(cam(b,cx,clampc(cy,z*.985),z*.985),(0,0),1.2+2*k); fr=cam(c,cx,clampc(cy,z),z*(1+.004*br),0,cv2.BORDER_CONSTANT)
        f=bg*(1-fr[...,3:])+fr[...,:3]
        f=f*(1+.05*np.sin(t*7)+.04*np.sin(t*11.7))
        hot=np.clip((f[...,2:]-f[...,:1]-.32)*3,0,1); gl=1.2*ss(t,.8,2.2)+.4*np.sin(t*2.4)
        f=f+cv2.GaussianBlur((hot*f),(0,0),9)*gl*.8
        f=embers(f,t+30,1.1)*ss(t,0,.8)
        return sub(f,t,[(2.0,5.0,'Берудің өзін тоқтата алмасаң…'),(5.7,7.5,'бергенін құртамыз.'),(8.7,10.6,'Оған көрермен керек.')])
    return 11.6,r
def Lt():
    m=textlayer(['РИЯ'],fnt('NotoSerifDisplay%5Bwdth,wght%5D.ttf',230,500),740,track=36)[...,None]; m2=textlayer(['жалғасы бар'],fnt('NotoSans%5Bwdth,wght%5D.ttf',40,400),1100,track=8)[...,None]
    g=cv2.GaussianBlur(m[...,0],(0,0),26)[...,None]
    def r(t,i):
        a=ss(t,.25,1.4); f=np.zeros((H,W,3),np.float32)+m*a*np.array([.88,.93,.97],np.float32)+g*a*.5*GOLD*.6+m2*ss(t,1.5,2.4)*.65
        return snow(f,t,.35)*(1-ss(t,3.9,4.5))
    return 4.5,r
ORDER=[A,B,C,Dd,Ee,F,G,Hh,I,J,K,Lt]
DUR=[6,9.5,6,7,6.5,7,5.5,4.5,8.5,11.2,11.6,4.5]
if __name__=='__main__':
    n=int(sys.argv[1]); D,r=ORDER[n](); assert D==DUR[n]
    if len(sys.argv)>2:
        for q in sys.argv[2:]:
            t=float(q); i=int(t*FPS); cv2.imwrite(f'/tmp/f_{n:02d}_{q}.jpg',cv2.resize((finish(r(t,i),t,i)*255).astype(np.uint8),(360,640),interpolation=cv2.INTER_AREA))
    else:
        p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-threads','1','-g','48','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'seg/{n:02d}.mp4'],stdin=sp.PIPE)
        for i in range(round(D*FPS)): p.stdin.write((finish(r(i/FPS,i),i/FPS,i)*255).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait(); print('done',n)
