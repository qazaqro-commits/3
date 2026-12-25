# 13-16-кадр: жақын кадрды айналдыру (Абылай солға, блогерге қарайды) және терезедегі қызыл көздерді түзету
import cv2, numpy as np, subprocess
src='out/v6_13_16_bloger_ishte.mp4'; dst='out/v6_13_16_bloger_ishte_tuzetilgen.mp4'
A,B=309,551   # 12.875 с - 22.958 с
c=cv2.VideoCapture(src); F=[]
while True:
    ok,f=c.read()
    if not ok: break
    F.append(f)
def red(f):
    b,g,r=[f[...,i].astype(int) for i in range(3)]
    m=((r>120)&(g<r*.4)&(b<r*.45)).astype(np.uint8); m[:, :500]=0; m[:660]=0; m[800:]=0
    return m
P={}
for i in range(A,B):
    if i<380: continue
    m=red(F[i]); n=int(m.sum())
    if n>60:
        y,x=np.nonzero(m); P[i]=(np.median(x),np.median(y),n)
print('red frames',min(P,default=0),max(P,default=0),len(P))
def interp(k): return np.interp(range(A,B),list(P),[P[i][k] for i in P])
if P:
    ks=np.ones(9)/9; sm=lambda v: np.convolve(np.pad(v,4,'edge'),ks,'valid')
    X,Y,N=sm(interp(0)),sm(interp(1)),interp(2); s0,mx=min(P),np.percentile([p[2] for p in P.values()],80)
k=sorted(P); print([(i,round(P[i][0]),round(P[i][1]),P[i][2]) for i in k[::12]],k[-1],max(np.diff(k)))
yy,xx=np.mgrid[0:1280,0:720]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','24','-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',dst],stdin=subprocess.PIPE)
for i,f in enumerate(F):
    if A<=i<B:
        if P and i>=s0-12:
            x,y=X[i-A],Y[i-A]; x0,x1,y0,y1=int(x-55),int(x+55),int(y-40),int(y+40)
            roi=f[y0:y1,x0:x1].copy(); h,w=roi.shape[:2]
            r=roi[...,2].astype(int); m=((r-roi[...,1]>18)&(r-roi[...,0]>5)).astype(np.uint8)
            m=cv2.dilate(m,np.ones((9,9),np.uint8)); m[:3]=m[-3:]=0; m[:,:3]=m[:,-3:]=0
            f[y0:y1,x0:x1]=cv2.inpaint(roi,m,5,cv2.INPAINT_TELEA)
            a=float(np.clip((i-s0+12)/40,0,1)); g=np.zeros((1280,720),np.float32); hot=g.copy()
            for s in(-1,1):   # екі бөлек қиғаш көз
                dx,dy=xx-(x+s*17),yy-y; u=dx*np.cos(.35*s)-dy*np.sin(.35*s); v=dx*np.sin(.35*s)+dy*np.cos(.35*s)
                g+=np.exp(-(u*u/2/8**2+v*v/2/3.6**2))+.28*np.exp(-(dx*dx+dy*dy)/2/15**2); hot+=np.exp(-(u*u/2/3.5**2+v*v/2/1.8**2))
            L=np.dstack([g*18+hot*50,g*22+hot*110,g*225+hot*60])*a
            f=(255-(255-f.astype(np.float32))*(255-np.clip(L,0,255))/255).astype(np.uint8)
        f=f[:,::-1].copy()
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print(len(F))
