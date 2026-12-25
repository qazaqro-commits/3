# usage: grade.py in out  -- neutral skin, deep neutral shadows, tamed teal, soft face light
import cv2,sys,subprocess,numpy as np
src,dst=sys.argv[1:3]; test=sys.argv[3:]  # optional frame numbers -> png
def ss(x,a,b):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def grade(im):
    lab=cv2.cvtColor(im.astype(np.float32)/255,cv2.COLOR_BGR2LAB); L,a,b=[lab[...,i:i+1] for i in range(3)]
    C=np.sqrt(a*a+b*b)+1e-3; H=np.degrees(np.arctan2(b,a))
    org=ss(H,22,42)*(1-ss(H,95,115))          # orange / amber / skin under warm light
    teal=1-ss(np.abs((H%360)-225),45,80)      # teal / cyan
    lim=26; Cs=np.where(C>lim,lim+(C-lim)*.38,C)   # soft limit keeps healthy skin colour
    k=1+org*(Cs/C-1); k=k*(1-.42*teal)
    k=k*(1-.35*(1-ss(L,4,22)))
    a2=a*k+teal*1.5*ss(C,4,14); b2=b*k-teal*2*ss(C,4,14)
    L=L+org*ss(C,8,20)*7*ss(L,18,40)*(1-ss(L,62,85))   # open warm midtones (faces)
    x=np.clip(L/100,0,1); L=100*np.clip(.68*x+.32*x*x*(3-2*x)-.008,0,1)
    out=np.clip(cv2.cvtColor(np.concatenate([L,a2,b2],2).astype(np.float32),cv2.COLOR_LAB2BGR),0,1)
    hi=cv2.GaussianBlur(np.clip(out-.75,0,1),(0,0),14); out=1-(1-out)*(1-hi*.4)
    return np.clip(out*255,0,255).astype(np.uint8)
c=cv2.VideoCapture(src);fps=c.get(5);F=[]
while True:
    ok,f=c.read()
    if not ok:break
    F.append(f)
h,w=F[0].shape[:2]
if test:
    for n in map(int,test): cv2.imwrite(f'{dst}_{n}.png',np.hstack([F[n],grade(F[n])]))
    sys.exit()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-i',src,'-map','0:v','-map','1:a?','-vf','scale=1080:1920:flags=lanczos,unsharp=5:5:0.35,noise=alls=4:allf=t','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest',dst],stdin=subprocess.PIPE)
for f in F: p.stdin.write(grade(f).tobytes())
p.stdin.close();p.wait()
