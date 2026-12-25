import onnxruntime as o,numpy as np
from PIL import Image
s=o.InferenceSession('isnet.onnx');n=s.get_inputs()[0].name
for f in('abylai','apa','aiaru','jinn','boss'):
    im=Image.open(f'src/{f}.png').convert('RGB')
    x=np.asarray(im.resize((1024,1024),3),np.float32)/255-.5
    y=s.run(None,{n:x.transpose(2,0,1)[None]})[0][0,0];y=(y-y.min())/(y.max()-y.min())
    a=Image.fromarray((y*255).astype('uint8')).resize(im.size,3)
    im.putalpha(a);im.save(f'src/{f}_cut.png')
