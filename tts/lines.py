import sys;sys.path.insert(0,'tts')
from say import say
import subprocess as sp,wave
L=[('ab1','Ассалаумағалейкум, апа.',0,1.2,None),('ab2','Өзім көтерісемін.',0,1.2,None),
('apa','Алла разы болсын, балам.',5,1.35,None),('ab3','Алладан, апа.',0,1.3,None),
('j1','Өте алмаймын.',1,1.25,.86),('j2','Қожайын...',1,1.25,.86),('j3','Ол мақтау үшін емес, үнсіз істеп жатыр.',1,1.12,.86),
('b1','Берудің өзін тоқтата алмасаң...',1,1.1,.70),('b2','бергенін құртамыз.',1,1.1,.70),('b3','Оған көрермен керек.',1,1.15,.70)]
for n,t,s,ls,p in L:
    say(t,f'/tmp/{n}.wav',spk=s,ls=ls,ns=.55)
    trim='silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse'
    f=trim+(f',asetrate={int(22050*p)}' if p else '')+',aresample=48000,loudnorm=I=-18:TP=-2,aresample=48000'
    sp.run(['ffmpeg','-v','error','-y','-i',f'/tmp/{n}.wav','-af',f,'-ac','1','-ar','48000',f'vo/{n}.wav'],check=True)
    w=wave.open(f'vo/{n}.wav');print(n,round(w.getnframes()/48000,2),t)
