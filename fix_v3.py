import cv2,numpy as np,subprocess
S='/tmp/claude-0/s/394991508708/scratchpad/'

POLY=np.zeros((1280,720),np.uint8)
cv2.fillPoly(POLY,[np.array([[36,914],[78,914],[92,886],[120,878],[196,872],[190,900],[150,950],[116,952],[112,976],[40,976]])],1)
def clean(im,k):
    e=np.interp(k,[186,194,198,202,206,210,214,216,219],[956,954,953,942,902,905,897,884,880])
    m=POLY.copy(); m[:int(e)+1]=0
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); r=(slice(840,1020),slice(0,260))
    loc=cv2.GaussianBlur(cv2.dilate(g[r],np.ones((15,15),np.uint8)),(0,0),6).astype(int)
    d=np.zeros_like(m); d[r]=((loc-g[r])>13)
    d=cv2.morphologyEx(d,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); d=cv2.dilate(d,np.ones((5,5),np.uint8))*m
    o=im[r].copy(); f=cv2.inpaint(o,d[r]*255,5,cv2.INPAINT_TELEA)
    f2=cv2.GaussianBlur(f,(0,0),3); a=np.maximum(cv2.GaussianBlur(d[r].astype(np.float32),(0,0),1.2),d[r])[...,None]
    im=im.copy(); im[r]=(o*(1-a)+f2*a+np.random.default_rng(k).normal(0,1.2,o.shape)*a).clip(0,255).astype(np.uint8); return im
src='out/v3_01_ashylu.mp4'; c=cv2.VideoCapture(src)
p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 720x1280 -r 24 -i - -i '+src+' -map 0:v -map 1:a -vf scale=1080:1920:flags=lanczos -c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p -c:a copy -movflags +faststart out/v3_01_ashylu_tuzetilgen.mp4',shell=True,stdin=subprocess.PIPE)
k=0; x0,x1,y0,y1=36,215,868,985
while True:
    ok,im=c.read()
    if not ok: break
    if 71<=k<144: im=im[:,::-1].copy()
    if 186<=k<220: im=clean(im,k)
    p.stdin.write(im.tobytes()); k+=1
p.stdin.close(); p.wait(); print(k)
