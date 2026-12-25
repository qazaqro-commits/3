import wave,sys,numpy as np
from piper import PiperVoice
from piper.config import SynthesisConfig
D='/home/user/riya/tts/'
_c={}
def say(text,out,model='kk-issai-high',spk=None,ls=1.15,ns=.6):
    v=_c.setdefault(model,None) or PiperVoice.load(f'{D}{model}/{model}.onnx'); _c[model]=v
    with wave.open(out,'wb') as w: v.synthesize_wav(text,w,syn_config=SynthesisConfig(speaker_id=spk,length_scale=ls,noise_scale=ns))
