"""Ақ фондағы обложка: Абылай (v8_36, 53-кадр). Нұсқалары: жазуымен, жазусыз."""
import os,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
H=os.path.dirname(os.path.abspath(__file__));W,HH=1440,2560;OY=430
P=lambda n:os.path.join(H,n)
if not os.path.exists(P('aq_maska.png')):
    from rembg import remove,new_session
    c=cv2.VideoCapture(P('../out/v8_36_tamaq.mp4'));c.set(1,53);f=c.read()[1];cv2.imwrite(P('aq_kadr.png'),f)
    i=Image.fromarray(f[...,::-1]).resize((W,HH),Image.LANCZOS)
    m=[np.asarray(remove(i,session=new_session(s),only_mask=True)).astype(float) for s in('isnet-general-use','u2net_human_seg')]
    w=np.clip((np.arange(HH)/HH-.62)/.05,0,1)[:,None]
    Image.fromarray((m[0]*(1-w)+np.maximum(*m)*w).astype('uint8')).save(P('aq_maska.png'))
Y,X=np.mgrid[0:HH,0:W].astype(np.float32);X/=W;Y/=HH
a=cv2.resize(cv2.cvtColor(cv2.imread(P('aq_kadr.png')),cv2.COLOR_BGR2RGB),(W,HH),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255
lab=cv2.cvtColor(np.clip(a,0,1),cv2.COLOR_RGB2LAB)
q=cv2.bilateralFilter(lab[...,0],0,6,8);w=.5*np.clip((lab[...,0]-25)/15,0,1);lab[...,0]=lab[...,0]*(1-w)+q*w
# шаш шетіндегі шам жылтыры мен тұманы
hx=np.clip((X-.44)/.08,0,1)*np.clip((Y-.10)/.01,0,1)*np.clip((.37-Y)/.05,0,1)*np.clip(1-(lab[...,1]-5)/5,0,1)
hx=cv2.GaussianBlur(hx*np.clip((X-.44-(Y-.18)*.9)/.05,0,1),(0,0),4)
d=lab[...,0];lab[...,0]=d*(1-hx)+hx*(4+np.minimum(d,30)*.33+np.maximum(d-30,0)*.10)
for c in(1,2):lab[...,c]*=1-.8*hx
lab[...,1]*=.82;lab[...,2]=np.where(lab[...,2]>0,lab[...,2]*.74,lab[...,2]*.6)
a=np.clip(cv2.cvtColor(lab,cv2.COLOR_LAB2RGB),0,1)
a=np.clip(a**.74*1.04,0,1);a=np.where(a>.8,.8+(a-.8)*.8,a)
a=np.clip(a*1.3-cv2.GaussianBlur(a,(0,0),2.2)*.3,0,1)
m=np.asarray(Image.open(P('aq_maska.png')).convert('L'));k0=int(HH*.36);mo=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(45,45)));m=np.vstack([mo[:k0],m[k0:]]);m=cv2.GaussianBlur(cv2.erode(m,np.ones((5,5))),(0,0),1.5).astype(np.float32)/255
# шеттегі ескі фон түсін ішкі түспен ауыстыру
k=(m>.97).astype(np.float32);n=cv2.GaussianBlur(k,(0,0),7)[...,None];inn=cv2.GaussianBlur(a*k[...,None],(0,0),7)/np.maximum(n,1e-3)
e=((1-k)*np.clip(n[...,0]*6,0,1))[...,None];a=a*(1-e)+np.minimum(a,inn)*e
def sh(z):
    o=np.zeros_like(z);o[OY:]=z[:HH-OY];return o
a=sh(a);m=sh(m)
wall=(.955-.05*np.clip((X-.35)**2+(Y-.32)**2,0,1)-.07*np.clip(Y-.55,0,1))[...,None]*np.array([1,.99,.972],np.float32)
def shadow(z,dx,dy,bl,op): 
    M=np.float32([[1,0,dx],[0,1,dy]]);z=cv2.GaussianBlur(cv2.warpAffine(z,M,(W,HH)),(0,0),bl);return z*op
soft=shadow(m,70,40,60,.20)
F=ImageFont.truetype(P('../fonts/NotoSerifDisplay%5Bwdth,wght%5D.ttf'),560);F.set_variation_by_axes([560,100])
def title():
    M=Image.new('L',(W,HH));d=ImageDraw.Draw(M);t='РИЯ';sp=10;ws=[F.getlength(c) for c in t];x=(W-sum(ws)-2*sp)/2
    for c,w in zip(t,ws): d.text((x,810),c,font=F,fill=255,anchor='ls');x+=w+sp
    return np.asarray(M).astype(np.float32)[...,None]/255
def make(name,txt):
    bg=wall*(1-soft[...,None]*np.array([.92,.95,1],np.float32))
    if txt:
        q=title();bg=bg*(1-q)+np.array([.13,.15,.20],np.float32)*(1-soft[...,None]*.3)*q
    o=bg*(1-m[...,None])+a*m[...,None]
    o=o+np.random.default_rng(2).normal(0,.005,(HH,W,1));i=Image.fromarray((np.clip(o,0,1)*255).astype('uint8'))
    i.save(P(name+'.png'));i.resize((1080,1920),Image.LANCZOS).save(P(name+'_1080.jpg'),quality=96,subsampling=0)
make('RIYA_aq',1);make('RIYA_aq_zhazusyz',0)
