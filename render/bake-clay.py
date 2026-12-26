# mats/scans/clay.webp: the red clay of the 4x4 ground, from a scan of a stony track.
#   python3 render/bake-clay.py <folder with rocky_trail_diff_1k.jpg>
# The scan is Rocky Trail by Amal Kumar, Poly Haven (https://polyhaven.com/a/rocky_trail), CC0. Its earth is dyed the red
# of Piedmont clay; the stones, which are grey, take less of the dye.
import sys
import numpy as np
from PIL import Image
a=np.asarray(Image.open(sys.argv[1]+'/rocky_trail_diff_1k.jpg').convert('RGB')).astype(np.float64)/255
lin=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);l=lin@np.array([.3,.6,.1])
sat=1-lin.min(-1)/np.maximum(lin.max(-1),1e-4);dye=np.clip((sat-.18)/.34,0,1)[...,None]
earth=lin[sat>.45].mean(0) if (sat>.45).mean()>.05 else lin.mean(0);gain=np.array([.275,.108,.056])/earth
grey=l[...,None]*np.array([1.06,1.,.93])*(.17/np.median(l))
out=lin*gain*dye+grey*(1-dye);f=np.fft.fft2(out,axes=(0,1));n=len(out);k=np.hypot(np.fft.fftfreq(n)*n,np.fft.fftfreq(n)[:,None]*n);keep=np.clip((k-1)/4,.4,1);keep[0,0]=1
out=np.clip(np.fft.ifft2(f*keep[...,None],axes=(0,1)).real,0,1);out*=.262/out[...,0].mean()
s=np.where(out<=.0031308,out*12.92,1.055*np.clip(out,0,1)**(1/2.4)-.055);Image.fromarray((np.clip(s,0,1)*255+.5).astype(np.uint8)).save('mats/scans/clay.webp',quality=74,method=6)
print('earth of the scan',earth.round(3),'dyed mean',out.mean((0,1)).round(3),'dye',dye.mean().round(2))
