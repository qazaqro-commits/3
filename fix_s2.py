import cv2,numpy as np,subprocess
src='out/v4_02_esik_aldy.mp4'; A=20
fc=f"[1:a]atrim=start={A/24},asetpts=PTS-STARTPTS,afade=t=in:d=0.05[x]"
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','24','-i','-','-i',src,'-filter_complex',fc,'-map','0:v','-map','[x]','-vf','scale=1080:1920:flags=lanczos,unsharp=5:5:0.35','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','out/v4_02_esik_aldy_tuzetilgen.mp4'],stdin=subprocess.PIPE)
def grade(im,e):
    f=(im/255.).astype(np.float32); l=f**2.2; Y=l@np.array([.07,.72,.21],np.float32)
    g=1+(e-1)*np.exp(-cv2.GaussianBlur(Y,(0,0),9)/.25); g*=np.clip(Y/.004,0,1)*.25+.75
    return (np.clip(l*g[...,None],0,1)**(1/2.2)*255).astype(np.uint8)
c=cv2.VideoCapture(src); k=0; P=[]
while 1:
    ok,im=c.read()
    if not ok: break
    e=1.2 if k<60 else 1.5 if k<140 else 1.3 if k<199 else 1.12 if k<255 else 1.5
    if k>=A:
        o=grade(im,e); p.stdin.write(o.tobytes())
        if k in (20,24,45,100,170,310): P.append(cv2.resize(np.hstack([im,o]),(600,533)))
    k+=1
p.stdin.close(); p.wait(); cv2.imwrite('/tmp/claude-0/s/394991508708/scratchpad/g.png',np.vstack([np.hstack(P[:3]),np.hstack(P[3:])]))
