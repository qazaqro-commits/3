# Көздегі сары жарқылды бәсеңдетеді. koz_tuzetu.py кіріс шығыс басы_с соңы_с [сынақ.jpg]
import cv2,numpy as np,sys,subprocess
src,dst,a,b=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]);test=sys.argv[5] if len(sys.argv)>5 else None
c=cv2.VideoCapture(src);W,H=int(c.get(3)),int(c.get(4));i=0;T=[];n=[];E=[]
p=None if test else subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-i',src,'-map','0:v','-map','1:a','-c:a','copy','-c:v','libx264','-crf','12','-preset','veryfast','-pix_fmt','yuv420p',dst],stdin=subprocess.PIPE)
while True:
    ok,f=c.read()
    if not ok:break
    if a<=i/24<b:
        B,G,R=[f[...,k].astype(int) for k in range(3)]
        m=((R>125)&(R-B>75)&(R-B>R*.5)&(G>B+15)).astype(np.uint8)
        m[:int(H*.22)]=0;m[int(H*.40):]=0
        k,l,s,ct=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((5,5))))
        z=np.zeros_like(m);q=0
        # тек екі көз: бастапқыда ең жарқыраған екі дақ, кейін соларды қадағалау
        hot=((R>190)&(R-B>140)).astype(np.uint8)
        if not E:
            h=sorted(range(1,k),key=lambda j:-int(hot[l==j].sum()))[:2]; E=[ct[j] for j in h]
        new=[]
        for e in E:
            g=[j for j in range(1,k) if np.hypot(*(ct[j]-e))<26]
            new.append(np.average([ct[j] for j in g],axis=0,weights=[s[j,4] for j in g]) if g else e)
        E=new
        for j in range(1,k):
            if min(np.hypot(*(ct[j]-e)) for e in E)<26: z[l==j]=1;q+=1
        n.append(q)
        z=cv2.GaussianBlur(cv2.dilate(z,np.ones((7,7))).astype(np.float32),(0,0),2.2)[...,None]
        y=f.astype(np.float32).mean(2,keepdims=True)
        lim=np.minimum(y*.33,52); d=lim*np.array([.9,.95,1.15],np.float32)
        f=np.clip(f*(1-z)+d*z,0,255).astype(np.uint8)
        if test and i%6==0:T.append(f[int(H*.15):int(H*.55)])
    if p:p.stdin.write(f.tobytes())
    i+=1
if p:p.stdin.close();p.wait()
else:cv2.imwrite(test,np.hstack([cv2.resize(t[:,100:],None,fx=.7,fy=.7) for t in T[::2]]))
print(min(n),max(n),len(n))
