import cv2,numpy as np,subprocess
src='out/v4_01_ashylu.mp4'; A,B=211,218
fc=f"[1:a]atrim=0:{A/24+.02},asetpts=PTS-STARTPTS[a];[1:a]atrim={B/24-.02},asetpts=PTS-STARTPTS[b];[a][b]acrossfade=d=0.04[x]"
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','24','-i','-','-i',src,'-filter_complex',fc,'-map','0:v','-map','[x]','-vf','scale=1080:1920:flags=lanczos,unsharp=5:5:0.35','-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','out/v4_01_ashylu_tuzetilgen.mp4'],stdin=subprocess.PIPE)
ev={1:1.0,2:1.6,3:1.55,4:1.18}
def grade(im,e):
    if e==1: return im
    f=(im/255.).astype(np.float32); l=f**2.2; Y=(l@np.array([.07,.72,.21],np.float32))
    Yb=cv2.GaussianBlur(Y,(0,0),9); g=1+(e-1)*np.exp(-Yb/.22)      # lift skin and coat, protect the sky
    g*=np.clip(Y/.004,0,1)*.25+.75                                   # keep true blacks
    return (np.clip(l*g[...,None],0,1)**(1/2.2)*255).astype(np.uint8)
c=cv2.VideoCapture(src); k=0; n=0
while 1:
    ok,im=c.read()
    if not ok: break
    s=1 if k<59 else 2 if k<155 else 3 if k<B else 4
    if not A<=k<B:
        o=grade(im,ev[s]); p.stdin.write(o.tobytes()); n+=1
        if k in (70,95,115,185,208,250): cv2.imwrite(f'/tmp/claude-0/s/394991508708/scratchpad/g{k}.png',cv2.resize(np.hstack([im,o]),(600,533)))
    k+=1
p.stdin.close(); p.wait(); print(n)
