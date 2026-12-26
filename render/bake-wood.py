# mats/wood.webp: the wood of the walk (commons-wood.js), from one scan of walnut veneer.
#   python3 render/bake-wood.py <folder with Wood027_2K_Color.jpg>
# The scan is ambientCG Wood027 (https://ambientcg.com/view?id=Wood027), public domain (CC0). Only its light and dark are
# kept: the colour of a piece comes from its material, so one picture serves walnut, oak and a weathered deck. Broad
# clouds are taken out, or they would show where the picture repeats. The grain runs across the picture; that way
# half the dots are enough.
import sys
import numpy as np
from PIL import Image
a=np.asarray(Image.open(sys.argv[1]+'/Wood027_2K_Color.jpg').convert('RGB')).astype(np.float64)/255
lin=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);tone=lin@np.array([.6,.3,.1]);tone/=tone.mean()
f=np.fft.fft2(tone);n=len(tone);k=np.hypot(np.fft.fftfreq(n)*n,np.fft.fftfreq(n)[:,None]*n);keep=np.clip((k-1)/3,.35,1);keep[0,0]=1
tone=np.fft.ifft2(f*keep).real;tone=np.clip(tone*.42,0,1)
s=np.where(tone<=.0031308,tone*12.92,1.055*tone**(1/2.4)-.055)
im=Image.fromarray((s*255+.5).astype(np.uint8)).resize((1024,2048),Image.LANCZOS).convert('RGB')
im.save('mats/wood.webp',quality=72,method=6);q=np.asarray(im)[...,0]/255.;print('mean',(np.where(q<=.04045,q/12.92,((q+.055)/1.055)**2.4)).mean().round(4),'spread',np.percentile(q,[1,25,50,75,99]).round(3))
