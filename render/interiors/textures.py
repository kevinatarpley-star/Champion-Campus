"""Surface pictures for the interiors. Everything is generated here: no outside source.
   python3 textures.py <out folder>
Each surface gives <name>.jpg (colour, tiles) and <name>-hr.jpg (red: height, green: roughness)."""
import sys,os
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageFilter
out=sys.argv[1] if len(sys.argv)>1 else '../../mats/in'
def noise(n,seed,beta,ax=1.,ay=1.,lo=0,hi=1e9):
    """Tiling noise with a 1/f**beta spectrum. ax and ay stretch it."""
    r=np.random.default_rng(seed);f=np.fft.rfft2(r.standard_normal((n,n)).astype(np.float32))
    ky=np.fft.fftfreq(n)[:,None]*n*ay;kx=np.fft.rfftfreq(n)[None]*n*ax
    k=np.hypot(kx,ky);k[0,0]=1;s=k**-beta;s[(k<lo)|(k>hi)]=0;s[0,0]=0
    a=np.fft.irfft2(f*s,(n,n));return ((a-a.mean())/a.std()).astype(np.float32)
def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def write(im,name,q):
    # The site keeps every surface picture under 400 KB.
    p=f'{out}/{name}.jpg'
    while True:
        im.save(p,quality=q)
        if os.path.getsize(p)<395000:return
        q-=4
def save(name,rgb,h,r):
    rgb=np.clip(rgb,0,1);write(Image.fromarray((rgb*255+.5).astype(np.uint8)),name,88)
    h=(h-h.min())/(np.ptp(h)+1e-9);z=np.stack([h,np.clip(r,0,1),h*0],-1)
    write(Image.fromarray((z*255+.5).astype(np.uint8)),name+'-hr',88)
def tint(c,v):return np.array(c,np.float32)[None,None]*v[...,None]
def block():
    # 1.6 m x 1.6 m, painted 400 x 200 mm block in running bond. Grey: the colour comes from the paint.
    n=1024;y,x=np.mgrid[:n,:n].astype(np.float32)*(1.6/n)
    row=np.floor(y/.2);sx=(x+(row%2)*.2)%1.6;col=np.floor(sx/.4)
    wob=noise(n,3,1.6)*.0007
    d=np.minimum(np.minimum(sx%.4,.4-sx%.4),np.minimum(y%.2,.2-y%.2))+wob
    face=sm(.0015,.008,d);r=np.random.default_rng(5).random((8,4)).astype(np.float32)[row.astype(int),col.astype(int)%4]
    fine=noise(n,7,.55,lo=40);peel=noise(n,8,1.1,lo=14,hi=150);pore=sm(2.15,3.1,noise(n,9,.35,lo=60,hi=260))
    h=face*1.0+.045*fine+.05*peel-.33*pore*face+.05*r
    v=.80+.05*(r-.5)+.022*peel+.016*fine-.17*pore-.17*(1-face)+.02*noise(n,10,1.8)
    save('block',tint((1,1,1),v),h,.47+.05*peel+.28*(1-face)+.12*pore)
def concrete():
    # 6 m x 6 m of ground and polished slab: clouds, trowel marks, fine aggregate, hairlines.
    n=2048;c=noise(n,21,1.9);m=noise(n,22,1.35,lo=6);t=noise(n,23,1.25,ax=.4,lo=10);f=noise(n,24,.3,lo=200)
    ag=sm(1.7,2.7,noise(n,25,.6,lo=150,hi=700));dk=sm(1.9,2.8,noise(n,26,.7,lo=110,hi=600))
    v=.50+.026*c+.017*m+.012*t+.012*f+.05*ag-.07*dk
    warm=np.clip(.5+.22*noise(n,27,2.0),0,1)
    rgb=np.stack([v*(1.0+.035*warm),v*(.985+.012*warm),v*(.965-.035*warm)],-1)
    save('concrete',rgb,.5*f+.25*ag-.5*dk,.25+.030*c+.030*m+.02*f+.08*dk)
def boards():
    # 2.4 m x 2.4 m of board-formed concrete: twelve upright boards, grain, joints and tie holes.
    n=1024;y,x=np.mgrid[:n,:n].astype(np.float32)*(2.4/n);b=np.floor(x/.2).astype(int)
    r=np.random.default_rng(31);lift=r.random(12).astype(np.float32)[b];g=noise(n,32,1.0,ax=.09,ay=2.2,lo=.6)
    seam=np.minimum(x%.2,.2-x%.2);j=sm(.0,.005,seam);hole=np.ones_like(x)
    for cx in (.3,1.5):
        for cy in (.6,1.8):hole*=sm(.011,.016,np.hypot(x-cx,y-cy))
    c=noise(n,33,1.8);p=sm(2.1,3,noise(n,34,.5,lo=40,hi=300))
    v=.43+.05*(lift-.5)+.026*g+.045*c-.10*(1-j)-.27*(1-hole)-.08*p
    save('boards',tint((1,.99,.97),v),.55*lift+.12*g+.35*j+.8*hole-.2*p,.62+.03*g)
def walnut():
    # 2.4 m along the grain x 1.2 m in the picture's height
    n=1024;y,x=np.mgrid[:n,:n].astype(np.float32)/n
    w=noise(n,41,2.1,ax=3.2,ay=.8);ring=.5+.33*np.sin((y*13+w*.55)*2*np.pi*1.0+1.3*noise(n,42,1.7,ax=5,ay=1))
    pore=sm(1.2,2.4,noise(n,43,.45,ax=22,ay=.55,lo=60));fine=noise(n,44,.7,ax=14,ay=1,lo=20)
    k=np.clip(.52*ring+.24+.13*fine,0,1)[...,None]
    a=np.array((.20,.092,.050),np.float32);b=np.array((.50,.275,.155),np.float32)
    rgb=(a+(b-a)*k)*(1-.42*pore[...,None])*(1+.05*noise(n,45,2)[...,None])
    save('walnut',rgb,-pore+.2*fine,.34+.12*pore+.03*fine)
def slate():
    # 2.4 m x 2.4 m of honed 1200 x 600 mm slate in a half bond
    n=1024;y,x=np.mgrid[:n,:n].astype(np.float32)*(2.4/n);row=np.floor(y/.6);sx=(x+(row%2)*.6)%2.4;col=np.floor(sx/1.2)
    d=np.minimum(np.minimum(sx%1.2,1.2-sx%1.2),np.minimum(y%.6,.6-y%.6));f=sm(.0012,.0045,d)
    r=np.random.default_rng(51).random((4,2)).astype(np.float32)[row.astype(int),col.astype(int)]
    c=noise(n,52,1.7);cl=noise(n,53,1.2,ax=.5,ay=1.5,lo=5)
    v=.150+.045*(r-.5)+.016*c+.012*cl-.07*(1-f)
    rgb=np.stack([v*.96,v*1.0,v*1.045],-1);save('slate',rgb,f+.09*cl,.33+.05*cl+.3*(1-f))
def leather():
    n=512;a=noise(n,61,.9,lo=14,hi=90);w=np.abs(noise(n,62,1.0,lo=10,hi=70));v=.80+.05*a-.12*sm(.5,0,w)+.03*noise(n,63,2)
    save('leather',tint((1,1,1),v),-sm(.45,0,w)+.2*a,.45+.05*a)
def carpet():
    n=512;a=noise(n,71,.25,lo=60);v=.78+.09*a+.05*noise(n,72,1.4);save('carpet',tint((1,1,1),v),a,.95+0*a)
def tile():
    # 1.2 m x 1.2 m of glazed 300 x 100 mm wall tile, stacked
    n=1024;y,x=np.mgrid[:n,:n].astype(np.float32)*(1.2/n);d=np.minimum(np.minimum(x%.3,.3-x%.3),np.minimum(y%.1,.1-y%.1));f=sm(.001,.0035,d)
    r=np.random.default_rng(81).random((12,4)).astype(np.float32)[np.floor(y/.1).astype(int),np.floor(x/.3).astype(int)]
    v=(.86+.05*(r-.5))*f+.52*(1-f)+.006*noise(n,82,1.5);save('tile',tint((1,1,.985),v),f+.03*noise(n,83,2.2),.12+.7*(1-f))
if __name__=='__main__':
    os.makedirs(out,exist_ok=True);jobs=[block,concrete,boards,walnut,slate,leather,carpet,tile]
    with ProcessPoolExecutor(4) as p:[f.result() for f in [p.submit(j) for j in jobs]]
