from say import say
import wave,numpy as np
t="Ассалаумағалейкум, апа. Өзім көтерісемін."
def f0(p):
    w=wave.open(p);r=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.
    o=[]
    for i in range(0,len(x)-2048,1024):
        s=x[i:i+2048]
        if s.std()<.03: continue
        s=s-s.mean();a=np.correlate(s,s,'full')[2047:];lo,hi=r//400,r//70;k=a[lo:hi].argmax()+lo
        if a[k]>.4*a[0]: o.append(r/k)
    return len(x)/r,np.median(o) if o else 0
for i in range(6): say(t,f'/tmp/s{i}.wav',spk=i);print('issai',i,f0(f'/tmp/s{i}.wav'))
for m in('kk-iseke-x-low','kk-raya-x-low'): say(t,f'/tmp/{m}.wav',m);print(m,f0(f'/tmp/{m}.wav'))
