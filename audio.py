import numpy as np,wave,subprocess as sp
from scipy.signal import butter,sosfilt,fftconvolve
import sys; sys.path.insert(0,'.')
DUR=[6,9.5,6,7,6.5,7,5.5,4.5,8.5,11.2,11.6,4.5]
SR=48000;T0=np.cumsum([0]+DUR);N=int(T0[-1]*SR);t=np.arange(N)/SR
r=np.random.default_rng(1)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a): return sosfilt(butter(2,a,'low',fs=SR,output='sos'),x)
def hp(x,a): return sosfilt(butter(2,a,'high',fs=SR,output='sos'),x)
def env(pts): return np.interp(t,[p[0] for p in pts],[p[1] for p in pts])
nz=lambda n:r.normal(0,1,n)
mix=np.zeros((2,N)); wet=np.zeros((2,N))
def add(x,at,g=1,pan=0,rv=0):
    i=int(at*SR); x=x[:max(0,N-i)]; 
    for c,p in((0,1-max(0,pan)),(1,1+min(0,pan))): mix[c,i:i+len(x)]+=x*g*p; wet[c,i:i+len(x)]+=x*g*p*rv
A,B,C,D,E,F,G,H,I,J,K,L,_=T0
ext=env([(0,0),(2,1),(C,1),(C+.1,.55),(D,.6),(D+.1,1),(J-.3,1),(J,.0),(L,0),(L+1,.5),(T0[-1]-.5,0)])
for c in(0,1):
    n=nz(N); g=.55+.45*np.sin(2*np.pi*.09*t+c)*np.sin(2*np.pi*.17*t+2)
    w=bp(n,180,700)*.05*g+bp(n,700,1500)*.012*np.clip(g,.2,1)**2+lp(n,120)*.04
    mix[c]+=w*ext*1.1
    cave=lp(nz(N),90)*.16+bp(nz(N),120,300)*.012
    mix[c]+=cave*env([(J-.1,0),(J+.3,1),(L-.3,1),(L,0)])
# drone
dr=sum(a*np.sin(2*np.pi*f*t+p+.6*np.sin(2*np.pi*.11*t*k)) for k,(f,a,p) in enumerate([(41,.5,0),(55,.5,1),(55.6,.4,2),(82.4,.22,0),(87.3,.12,3)],1))
dr=np.tanh(dr*1.4)*.12*env([(0,.25),(6,.3),(C,.3),(C+3,1),(D,.2),(E,.1),(H+4,.1),(I+3.4,1),(J,.7),(K,.8),(K+9,1.35),(L-.02,1.5),(L+.05,.1),(T0[-1],0)])
mix+=dr
# warm pad (help scene)
pe=env([(D,0),(E,.5),(F+1,1),(H+2,1),(I,.0)])
for k,f in enumerate((146.8,220,277.2,329.6,440)):
    for c in(0,1):
        x=np.sin(2*np.pi*f*(1+.0015*(c*2-1))*t+.8*np.sin(2*np.pi*(4+k*.3)*t)*.15)*(.6+.4*np.sin(2*np.pi*(.07+.02*k)*t+k*2)); mix[c]+=x*pe*.013; wet[c]+=x*pe*.02
def step(s):
    n=int(.28*SR);q=np.arange(n)/SR; g=np.exp(-((q-.05)/.03)**2)+.7*np.exp(-((q-.16)/.045)**2)
    grain=(r.random(n)<.02)*nz(n); return (hp(nz(n),1500)*.1+bp(grain,900,5000)*1.6+lp(nz(n),160)*.5)*g
def steps(at,cnt,gap,g,p0=0,p1=0):
    for k in range(cnt): add(step(k),at+k*gap+r.uniform(-.03,.03),g*(.8+.4*r.random()),p0+(p1-p0)*k/max(1,cnt-1),.05)
# car
n=int(4.2*SR);q=np.arange(n)/SR; ph=2*np.pi*np.cumsum(46-12*np.clip((q-1.6)/1.2,0,1))/SR
eng=(np.sign(np.sin(ph))*.3+np.sin(ph/2)*.5+np.sin(ph*2)*.25)*(1+.15*nz(n)); eng=lp(eng,260)*np.interp(q,[0,1.6,3.0,3.3],[0,1,.6,0])+bp(nz(n),300,1800)*.12*np.interp(q,[0,1.5,2.6],[0,1,0]); add(eng,B,.22)
def thud(f=70,d=.18,nn=.6): 
    n=int(.6*SR);q=np.arange(n)/SR; return np.sin(2*np.pi*f*q*(1-.3*q))*np.exp(-q/d)+lp(nz(n),700)*np.exp(-q/.04)*nn
# shield up
n=int(6*SR);q=np.arange(n)/SR; e=np.interp(q,[0,2.6,3.2,6],[0,1,.7,.35])
sh=sum(np.sin(2*np.pi*f*q+k)*(.6+.4*np.sin(2*np.pi*(.5+k*.23)*q)) for k,f in enumerate((220,330,440,660,880,1320)))/6
add(sh*e,B+4.0,.09,0,.8); add(bp(nz(n),2500,7000)*np.exp(-((q-2.7)/.8)**2),B+4.0,.03,0,.5)
add(thud(80,.12),D+.35,.35,.1,.15); steps(D-.0+.9,1,.5,.3); steps(D+5.7,3,.45,.4,-.2,.2)
# door creak
n=int(1.6*SR);q=np.arange(n)/SR; rate=38+50*np.sin(np.pi*q/1.6)+9*np.sin(2*np.pi*3.1*q); p=np.cumsum(rate)/SR; imp=np.diff(np.floor(p),prepend=0)*(.6+.4*r.random(n))
cr=bp(imp,520,680,1)*2+bp(imp,1180,1420,1)*1.6+bp(imp,2300,2700,1); add(cr*np.sin(np.pi*q/1.6)**.7,E+.6,.75,-.4,.35)
steps(F+.3,6,.55,.42,-.5,.1); steps(H+2.6,4,.5,.3,.1,.6)
# jinn: breath, hit, sizzle
def breath(d,lo,hi): n=int(d*SR);q=np.arange(n)/SR; return bp(nz(n),lo,hi)*np.sin(np.pi*q/d)**2*(1+.5*np.sign(np.sin(2*np.pi*27*q)))
add(breath(1.5,250,900),I+.9,.09,.4,.3); add(sh*e,I,.05,-.4,.6)
h=I+3.6; n=int(3.4*SR);q=np.arange(n)/SR
add(thud(48,.5,1.2),h,.75,0,.5); siz=hp(nz(n),2800)*np.exp(-q/.7)*(1+.8*(r.random(n)<.004)*4); add(siz,h,.11,-.1,.3)
g_=np.tanh(3*np.sin(2*np.pi*np.cumsum(150-60*np.clip(q,0,1)+14*np.sin(2*np.pi*31*q))/SR))*np.exp(-q/.35); add(bp(g_+.6*nz(n)*np.exp(-q/.3),300,2200),h+.05,.16,.3,.5)
# fire crackle
ck=(r.random(N)<.00016)*nz(N); ck=bp(ck,900,6000)*7*env([(J,0),(J+.2,1),(L-.3,1),(L,0)]); mix+=ck*.12; wet+=ck*.05
for a in(J+.1,K+.3,K+7.9): add(thud(40,.7,.3),a,.55,0,.6)
add(breath(1.7,120,500),K+.7,.2,0,.5)
add(thud(36,1.1,.25),L+.25,.9,0,.8)
# seed clip native audio
raw=np.frombuffer(sp.run('ffmpeg -v error -i src/v_seed.mp4 -t 6 -ac 2 -ar 48000 -f f32le -'.split(),stdout=sp.PIPE).stdout,np.float32).reshape(-1,2).T*3
fd=np.ones(raw.shape[1]);k=SR//4;fd[:k]=np.linspace(0,1,k);fd[-k:]=np.linspace(1,0,k)
for c in(0,1): mix[c,int(C*SR):int(C*SR)+raw.shape[1]]+=raw[c]*fd
# voice
vo=np.zeros((2,N))
def V(n,at,g=1,rv=.06,dem=False):
    w=wave.open(f'vo/{n}.wav'); x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.
    if dem: 
        q=np.arange(len(x))/SR; sub=np.interp(np.arange(len(x))*1.0,np.arange(len(x)),x); d=int(.018*SR); y=x+.5*np.concatenate([np.zeros(d),x[:-d]]); y=np.tanh(y*1.8)/1.4*(1+.18*np.sin(2*np.pi*33*q)); x=y+lp(x,180)*dem
    i=int(at*SR); 
    for c in(0,1): vo[c,i:i+len(x)]+=x*g; wet[c,i:i+len(x)]+=x*g*rv
    print(n,round(at,2),round(at+len(x)/SR,2))
V('ab1',D+1.3);V('ab2',D+4.3);V('apa',G+1.6);V('ab3',H+1.0,.95)
V('j1',I+5.2,.9,.25,.4);V('j2',J+5.0,.85,.4,.4);V('j3',J+6.8,.9,.4,.4)
V('b1',K+2.0,1.1,.5,1.2);V('b2',K+5.7,1.1,.5,1.2);V('b3',K+8.7,1.15,.5,1.2)
e=lp(np.abs(vo).max(0),6); duck=1-.5*np.clip(e*9,0,1)
q=np.arange(int(2.2*SR))/SR; out=np.zeros((2,N))
for c in(0,1):
    ir=lp(nz(len(q)),4200)*np.exp(-q/.5); ir/=np.sqrt((ir**2).sum()); out[c]=mix[c]*duck+vo[c]*1.25+fftconvolve(wet[c],ir)[:N]*.55
out/=max(1,np.abs(out).max()/.95)
w=wave.open('mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out.T*32767).astype(np.int16).tobytes());w.close()
print('total',T0[-1])
