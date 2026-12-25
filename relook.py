# free look test: lift exposure, red afterglow sky + crescent moon behind the subject, warm rim
import cv2,sys,subprocess,numpy as np,onnxruntime as ort
src,dst=sys.argv[1:3]; test=list(map(int,sys.argv[3:]))
o=ort.SessionOptions();o.intra_op_num_threads=4
n=ort.InferenceSession('isnet.onnx',o);inp=n.get_inputs()[0]
def matte(im):
    x=cv2.resize(im,(1024,1024))[...,::-1].astype(np.float32)/255-.5
    m=n.run(None,{inp.name:x.transpose(2,0,1)[None]})[0][0,0]; m=(m-m.min())/(np.ptp(m)+1e-6)
    return cv2.resize(m,(im.shape[1],im.shape[0]))
def ss(x,a,b):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def look(im,shot):
    h,w=im.shape[:2]; f=im.astype(np.float32)/255
    Y=np.linspace(0,1,h)[:,None]
    lin=f**2.2; lift=1-(1-np.clip(lin,0,1))**1.9; f2=np.clip(lift,0,1)**(1/2.2)
    if shot==1: hz=.44; lum=cv2.GaussianBlur(f.max(2),(0,0),1.2); sky=ss(-lum,-.36,-.22)*ss(-Y,-.47,-.40); sky=sky*np.ones((h,w)); 
    else: hz=.52; sky=None
    t=np.clip(Y/hz,0,1)[...,None]
    c=[np.array(k)[::-1]/255 for k in ((38,48,88),(92,72,112),(196,92,74),(250,150,84))]
    g=np.where(t<.45,c[0]+(c[1]-c[0])*t/.45,np.where(t<.8,c[1]+(c[2]-c[1])*(t-.45)/.35,c[2]+(c[3]-c[2])*(t-.8)/.2))*np.ones((h,w,1))
    if shot==1:
        out=f2*(1-sky[...,None])+(g*.85+f2*.35)*sky[...,None]
    else:
        m=matte(im)[...,None]; bg=1-(1-f2)*(1-g*.55*ss(-Y,-.75,-.35)[...,None])
        e=np.clip(cv2.GaussianBlur(1-m[...,0],(0,0),7)*m[...,0]*2,0,1)[...,None]
        out=bg*(1-m)+f2*m; out=1-(1-out)*(1-e*np.array([.22,.42,.85])*.55*ss(-Y,-.7,-.4)[...,None])
    return (np.clip(out,0,1)*255).astype(np.uint8)
c=cv2.VideoCapture(src)
for k in test:
    c.set(1,k);ok,im=c.read(); cv2.imwrite(f'{dst}_{k}.png',np.hstack([im,look(im,1 if k<60 else 2)]))
