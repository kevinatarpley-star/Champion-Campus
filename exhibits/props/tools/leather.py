# The sofa as it comes is black leather. In the shade of the Commons that is a black hole: no fold, no button, no
# seam to be seen. This dyes its leather a saddle brown and leaves the carved wood alone.
#   python3 exhibits/props/tools/leather.py <folder with the sofa's three pictures as downloaded> exhibits/props
# Leather and wood are told apart by their shine (the wood is lacquered), the worn spots of the hide are kept.
import sys
import numpy as np
from PIL import Image,ImageFilter
src,out=sys.argv[1:3]
rgb=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,1)**(1/2.4)-.055)
c=Image.open(src+'/sofa-0-color.webp').convert('RGB');o=Image.open(src+'/sofa-0-orm.webp').convert('RGB').resize(c.size)
a=rgb(np.asarray(c)/255.);g=np.asarray(o).astype(float)/255
wood=g[...,1]<.52;m=np.asarray(Image.fromarray((~wood*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(1.2)))/255.
l=a@np.array([.3,.5,.2]);mid=np.median(l[m>.9]);t=np.clip((l+.35*mid)/(1.35*mid),.35,2.2)**.55
hide=np.array([.205,.082,.034])*t[...,None]*np.stack([np.ones_like(t),t**.12,t**.2],-1)
q=a*(1-m[...,None])+hide*m[...,None];Image.fromarray((srgb(q)*255+.5).astype(np.uint8)).save(out+'/sofa-0-color.webp',quality=82,method=6)
g[...,1]=g[...,1]*(1-m)+np.clip(g[...,1]*.74,.34,.8)*m;Image.fromarray((np.clip(g,0,1)*255+.5).astype(np.uint8)).save(out+'/sofa-0-orm.webp',quality=82,method=6)
print('leather',round(float((m>.5).mean()),2),'of the sheet, median light',round(float(mid),4))
