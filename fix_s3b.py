import cv2,numpy as np,subprocess
A='out/v5_03_bloger.mp4'; B='out/v4_03_bloger.mp4'; S='/tmp/claude-0/s/394991508708/scratchpad/'
n=int(cv2.VideoCapture(A).get(7)); s0=252
fc=f"[1:a]atrim=0:{n/24},asetpts=PTS-STARTPTS,afade=t=out:st={n/24-.1}:d=0.1[a];[2:a]atrim=start={s0/24},asetpts=PTS-STARTPTS,afade=t=in:d=0.1[b];[a][b]concat=n=2:v=0:a=1[x]"
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','24','-i','-','-i',A,'-i',B,'-filter_complex',fc,'-map','0:v','-map','[x]','-vf','scale=1080:1920:flags=lanczos,unsharp=5:5:0.35','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','out/v5_03_bloger_tuzetilgen.mp4'],stdin=subprocess.PIPE)
def grade(im,e):
    f=(im/255.).astype(np.float32); l=f**2.2; Y=l@np.array([.07,.72,.21],np.float32)
    g=1+(e-1)*np.exp(-cv2.GaussianBlur(Y,(0,0),9)/.25); g*=np.clip(Y/.004,0,1)*.25+.75
    return (np.clip(l*g[...,None],0,1)**(1/2.2)*255).astype(np.uint8)
P=[]
c=cv2.VideoCapture(A); k=0
while 1:
    ok,im=c.read()
    if not ok: break
    e=1.45 if k<66 else 1.35 if k<132 else 1.45 if k<226 else 1.2 if k<318 else 1.6 if k<386 else 1.5
    o=grade(im,e); p.stdin.write(o.tobytes())
    if k in (30,190,350,425): P.append(cv2.resize(np.hstack([im,o]),(480,427)))
    if k in (280,395,410,425): cv2.imwrite(f'{S}h{k}.png',o[200:760] if k>300 else o[330:890])
    k+=1
c=cv2.VideoCapture(B); c.set(1,s0)
while 1:
    ok,im=c.read()
    if not ok: break
    p.stdin.write(grade(im,1.2).tobytes())
p.stdin.close(); p.wait()
h=np.hstack([cv2.resize(cv2.imread(f'{S}h{q}.png'),(480,373)) for q in (280,395,410,425)])
cv2.imwrite(S+'g.png',np.vstack([np.hstack(P),h])); print(k)
