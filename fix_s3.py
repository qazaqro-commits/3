import cv2,numpy as np,subprocess
src='out/v4_03_bloger.mp4'
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','24','-i','-','-i',src,'-map','0:v','-map','1:a','-vf','scale=1080:1920:flags=lanczos,unsharp=5:5:0.35','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','out/v4_03_bloger_tuzetilgen.mp4'],stdin=subprocess.PIPE)
def grade(im,e):
    f=(im/255.).astype(np.float32); l=f**2.2; Y=l@np.array([.07,.72,.21],np.float32)
    g=1+(e-1)*np.exp(-cv2.GaussianBlur(Y,(0,0),9)/.25); g*=np.clip(Y/.004,0,1)*.25+.75
    return (np.clip(l*g[...,None],0,1)**(1/2.2)*255).astype(np.uint8)
yy,xx=np.mgrid[0:1280,0:720].astype(np.float32)
def shoulder(im):
    # a blurred dark shoulder of another onlooker covers the odd small head
    d=np.maximum(((xx-335)/62)**2+((yy-690)/112)**2,0); a=np.clip((1.25-d)/.5,0,1)
    b=np.clip((yy-640)/30,0,1)*np.clip((250-np.abs(xx-335)*1.6-np.abs(yy-820)*.0)/90,0,1)*np.clip((900-yy)/80,0,1)
    a=cv2.GaussianBlur(np.maximum(a,b),(0,0),7)[...,None]
    c=np.array([20,15,14],np.float32)+np.clip((700-yy)/140,0,1)[...,None]*np.array([16,10,12],np.float32)
    return (im*(1-a)+c*a).astype(np.uint8)
def dusk(im):
    f=im.astype(np.float32); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); h,s,v=[hsv[...,i].astype(np.float32) for i in range(3)]
    m=np.clip((v-95)/50,0,1)*((h>88)&(h<135))*np.clip((760-yy)/160,0,1); m=.55*cv2.GaussianBlur(m.astype(np.float32),(0,0),3)[...,None]
    t=np.clip(yy/330,0,1)[...,None]; tint=(1-t)*np.array([1.0,.80,1.02])+t*np.array([.84,.76,1.32])
    return np.clip(f*(1-m)+f*tint*m,0,255).astype(np.uint8)
c=cv2.VideoCapture(src); k=0; P=[]
while 1:
    ok,im=c.read()
    if not ok: break
    if k<68: o=grade(im,1.2)
    elif k<148: o=dusk(im)
    elif k<211: o=grade(im,1.4)
    elif k<252: o=shoulder(im)
    else: o=grade(im,1.2)
    p.stdin.write(o.tobytes())
    if k in (30,80,140,180,213,232,250,300): P.append(cv2.resize(np.hstack([im,o]),(480,427)))
    k+=1
p.stdin.close(); p.wait(); cv2.imwrite('/tmp/claude-0/s/394991508708/scratchpad/g.png',np.vstack([np.hstack(P[:4]),np.hstack(P[4:])]))
