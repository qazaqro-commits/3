# Таң кадрының соңы: қар ізді баяу жабады. Кіріс/шығыс: боялған v7_27_tan.mp4
import cv2,numpy as np,sys,subprocess
src,dst,test=sys.argv[1],sys.argv[2],len(sys.argv)>3
c=cv2.VideoCapture(src);F=[]
while True:
    ok,f=c.read()
    if not ok:break
    F.append(f)
cut=181  # 7.54 с
fr=F[cut:];last=fr[-1].astype(np.float32);H,W=last.shape[:2]
m=np.zeros((H,W),np.uint8)
cv2.ellipse(m,(int(W*.56),int(H*.42)),(int(W*.36),int(H*.175)),0,0,360,255,-1)
cv2.ellipse(m,(int(W*.54),int(H*.72)),(int(W*.33),int(H*.16)),0,0,360,255,-1)
cv2.rectangle(m,(int(W*.25),int(H*.42)),(int(W*.85),int(H*.72)),255,-1)
soft=cv2.GaussianBlur(m,(0,0),28).astype(np.float32)/255
# тегіс қар: айналасының жұмсақ реңі + сол кадрдың ұсақ қар бүртігі
w=(m==0).astype(np.float32)
sm=(320,180);a=cv2.resize(last*w[...,None],sm[::-1],interpolation=cv2.INTER_AREA);b=cv2.resize(w,sm[::-1],interpolation=cv2.INTER_AREA)
num=np.zeros_like(a);den=np.zeros_like(b)
for s,k in((6,1),(18,.05),(50,.002)):
    num+=k*cv2.GaussianBlur(a,(0,0),s);den+=k*cv2.GaussianBlur(b,(0,0),s)
base=cv2.resize(num/np.maximum(den,1e-6)[...,None],(W,H),interpolation=cv2.INTER_CUBIC)
det=last-cv2.GaussianBlur(last,(0,0),9)
y0,y1=int(H*.86),int(H*.99);p=det[y0:y1]
tile=np.concatenate([p,p[::-1]]*(H//(2*(y1-y0))+2))[:H]
cover=np.clip(base+tile*.8,0,255)
rng=np.random.default_rng(3);n=cv2.GaussianBlur(rng.random((H//6,W//6)).astype(np.float32),(0,0),5);n=cv2.resize((n-n.min())/(n.max()-n.min()),(W,H))
N=108 # 4.5 с
def frame(i):
    t=i/(N-1)*(len(fr)-1);k=int(t);q=t-k
    f=fr[k].astype(np.float32)*(1-q)+fr[min(k+1,len(fr)-1)].astype(np.float32)*q
    g=np.clip((i-14)/(N-26),0,1);g=g*g*(3-2*g)
    al=np.clip(g*1.9-n*.9,0,1)*soft*.6
    return np.clip(f*(1-al[...,None])+cover*al[...,None],0,255).astype(np.uint8)
if test:
    cv2.imwrite(dst,np.hstack([cv2.resize(frame(i),(360,640)) for i in(0,40,62,80,107)]));sys.exit()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p',dst],stdin=subprocess.PIPE)
for f in F[:cut]:p.stdin.write(f.tobytes())
for i in range(N):p.stdin.write(frame(i).tobytes())
p.stdin.close();p.wait();print('kadr',cut+N)
