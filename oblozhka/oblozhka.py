"""Рилс обложкасы: алда Абылай (ui_07 кадры), артында бастық жын. python3 oblozhka.py"""
import os,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H=os.path.dirname(os.path.abspath(__file__));W,HH=1440,2560
def L(p,m='RGB'): return Image.open(os.path.join(H,p)).convert(m)
f=lambda i:np.asarray(i).astype(np.float32)/255
Y,X=np.mgrid[0:HH,0:W].astype(np.float32);X/=W;Y/=HH
# артқы фон: жын
b=L('../foto/v4/11_bastyq.png');s=.94;b=b.resize((int(b.width*s),int(b.height*s)),Image.LANCZOS)
bg=Image.new('RGB',(W,HH));dx,dy=8,-20;bg.paste(b,(dx,dy))
bg=f(bg.filter(ImageFilter.GaussianBlur(1.2)))
bg[:,:dx+160]*=np.clip((np.arange(dx+160)-dx)/160,0,1)[None,:,None]**1.2
bg=np.clip(bg*1.12,0,1)**1.05
bg*=(1-.55*np.clip((Y-.45)/.3,0,1))[...,None]
# қызыл шоқ
g=np.exp(-(((X-.6)/.42)**2+((Y-.27)/.2)**2));bg+=g[...,None]*np.array([.10,.018,.0],np.float32)
# алдыңғы план
a=L('abylai_kadr.png');a=cv2.resize(np.asarray(a),(W,HH),interpolation=cv2.INTER_LANCZOS4)
# тері түсі: күлгін дақты басу, табиғи реңк (жарық пен бет бітімі өзгермейді)
lab=cv2.cvtColor(a.astype(np.float32)/255,cv2.COLOR_RGB2LAB)
for c,k,sh_ in((1,.70,4.5),(2,.45,8.0)):
    lo=cv2.GaussianBlur(lab[...,c],(0,0),9);lab[...,c]=lo*k+(lab[...,c]-lo)*.45+sh_*np.clip(lab[...,0]/45,0,1)
# теріні жеңіл тегістеу, көз жасы мен жиектер сақталады
q=cv2.bilateralFilter(lab[...,0],0,7,9);w=.6*np.clip((lab[...,0]-14)/14,0,1);lab[...,0]=lab[...,0]*(1-w)+q*w
a=(np.clip(cv2.cvtColor(lab,cv2.COLOR_LAB2RGB),0,1)*255).astype('uint8')
bl=cv2.GaussianBlur(a,(0,0),2.2);a=np.clip(a.astype(np.float32)*1.3-bl.astype(np.float32)*.3,0,255)/255
m=cv2.GaussianBlur(cv2.erode(np.asarray(L('abylai_maska.png','L')),np.ones((3,3))),(0,0),1.6).astype(np.float32)/255
a=np.clip(a*1.10,0,1);a=np.where(a>.6,.6+(a-.6)*.75,a)
oy=600
def sh(z,v=0):
    o=np.zeros_like(z);o[oy:]=z[:HH-oy];return o
a=sh(a);m=sh(m)
# жыннан түскен қызыл жиек жарық (оң жағынан)
e=np.clip(m-np.roll(cv2.GaussianBlur(m,(0,0),14),-16,1),0,1)*m
a=np.clip(a+e[...,None]*np.array([.85,.20,.05],np.float32)*.42,0,1)
sd=cv2.GaussianBlur(m,(0,0),38)[...,None];bg*=1-.6*sd
o=bg*(1-m[...,None])+a*m[...,None]
# төменгі қараңғылық, шеттері
o*=(1-.88*np.clip((Y-.69)/.24,0,1)**1.1)[...,None]
o*=(1-.35*np.clip(((X-.5)**2+(Y*.9-.45)**2)*2.2-.25,0,1))[...,None]
o+=np.random.default_rng(1).normal(0,.008,(HH,W,1))
o=Image.fromarray((np.clip(o,0,1)*255).astype('uint8'))
def save(i,n):
    i.save(os.path.join(H,n+'.png'));i.resize((1080,1920),Image.LANCZOS).save(os.path.join(H,n+'_1080.jpg'),quality=96,subsampling=0)
save(o,'RIYA_oblozhka_taza')
F=ImageFont.truetype(os.path.join(H,'../fonts/NotoSerifDisplay%5Bwdth,wght%5D.ttf'),300);F.set_variation_by_axes([100,800] if F.get_variation_axes()[0]['name'] in(b'Width','Width') else [800,100])
t='РИЯ';sp=36;ws=[F.getlength(c) for c in t];x=(W-sum(ws)-sp*2)/2;M=Image.new('L',(W,HH));d=ImageDraw.Draw(M)
for c,w in zip(t,ws): d.text((x,2215),c,font=F,fill=255,anchor='ls');x+=w+sp
q=f(M);print('жазу',M.getbbox())
y0,y1=M.getbbox()[1],M.getbbox()[3];k=np.clip((Y*HH-y0)/(y1-y0),0,1)[...,None]
col=np.array([1,.95,.84])*(1-k)+np.array([.86,.62,.30])*k
z=f(o);z*=1-.75*cv2.GaussianBlur(q,(0,0),26)[...,None];z=z*(1-q[...,None])+col*q[...,None]
save(Image.fromarray((np.clip(z,0,1)*255).astype('uint8')),'RIYA_oblozhka')
