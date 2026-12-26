# Two surfaces that hold up from arm's length, worked out as real relief in millimetres and photographed as such:
#  block: painted concrete block, 16 by 8 inch units in running bond with 3/8 inch tooled joints; 2.0 by 1.6 m, wraps.
#  stone: the face of cast concrete, sand, pores and the odd air hole; 1.2 by 1.2 m, wraps.
#   python3 render/bake-surfaces.py mats
# It also makes terrazzo.webp (below).
import numpy as np,sys,os
from PIL import Image
out=sys.argv[1];rnd=np.random.default_rng(41)
def noise(h,w,px,low,high,seed_=None):
 # Grain between two sizes (mm), wrapping at the edges, mean 0 and spread 1.
 f=np.fft.rfft2(rnd.standard_normal((h,w)));fy=np.fft.fftfreq(h)[:,None]/px;fx=np.fft.rfftfreq(w)[None]/px;r=np.hypot(fx,fy)+1e-9
 band=np.exp(-(r*low)**2*3.)*(1-np.exp(-(r*high)**2*3.));a=np.fft.irfft2(f*band,s=(h,w));return (a-a.mean())/a.std()
def blur(a,px,mm):
 h,w=a.shape;fy=np.fft.fftfreq(h)[:,None]/px;fx=np.fft.rfftfreq(w)[None]/px;return np.fft.irfft2(np.fft.rfft2(a)*np.exp(-2*(np.pi*mm)**2*(fx**2+fy**2)),s=(h,w))
step=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def normal(h,px,k=1.):
 dx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*px)*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))/(2*px)*k;n=np.stack([-dx,dy,np.ones_like(h)],-1);return n/np.linalg.norm(n,axis=-1,keepdims=True)
def save(name,tone,n,q,wide=0):
 # Red and green lean of the surface, blue its tone: one picture for both.
 a=np.stack([n[...,0]*.5+.5,n[...,1]*.5+.5,np.clip(tone,0,1)],-1);im=Image.fromarray((a*255+.5).astype(np.uint8));im=im.resize((wide,round(im.height*wide/im.width)),Image.LANCZOS) if wide else im;im.save(out+'/'+name+'.webp',quality=q,method=6,exact=True);print(name,im.size,os.path.getsize(out+'/'+name+'.webp')//1024,'KB','tone',tone.mean().round(3),tone.std().round(3))
# ---- Block
W,H=2048,1638;px=2000/W;Y,X=np.mgrid[0:H,0:W]*px;Y=Y*1600/(H*px)
wob=noise(H,W,px,8,60)*.9;wob2=noise(H,W,px,8,60)*.9
row=np.floor(Y/200).astype(int);u=(X+wob+(row%2)*200)%400;v=(Y+wob2)%200;col=np.floor(((X+(row%2)*200)%2000)/400).astype(int)
edge=np.minimum(np.minimum(u,400-u),np.minimum(v,200-v))-4.76   # Distance in from the joint: half of 3/8 inch.
joint=-3.6*np.sqrt(np.clip(1-((edge+4.76)/5.4)**2,0,1))   # A round tooled joint.
arris=-1.1*np.exp(-np.clip(edge,0,None)/1.7)*(1+.5*noise(H,W,px,3,25))*(edge>0)
lift=rnd.normal(0,.35,(8,5));face=lift[row%8,col%5]
void=noise(H,W,px,1.6,7)+.55*noise(H,W,px,4,16);pits=-1.5*step(1.05,2.3,void)*(edge>1)-.35*step(.4,1.2,void)*(edge>0)
sand=.10*noise(H,W,px,.8,3.2);roll=.045*noise(H,W,px,1.4,4.5)
h=np.where(edge>0,face,0)+joint+arris+pits+sand;h=blur(h,px,.55)+roll+.25*noise(H,W,px,40,260)
shut=np.clip(blur(h,px,5)-h,0,None);tone=.80+.035*rnd.normal(0,1,(8,5))[row%8,col%5]*(edge>0)+.016*noise(H,W,px,60,400)+.012*noise(H,W,px,2,12)-.17*np.clip(shut,0,2.2)-.03*step(0,6,-edge)
save('block-paint',tone,normal(h,px,.85),82,1536)
# ---- Stone
N=1024;px=1200/N
grit=noise(N,N,px,1.4,4)*.5+noise(N,N,px,2.4,7)*.35;pores=noise(N,N,px,2.2,7);hole=noise(N,N,px,5,20);h=.07*grit-.55*step(1.9,2.8,pores)-1.5*step(2.9,3.4,hole)+.25*noise(N,N,px,30,200)
h=blur(h,px,.5);fleck=noise(N,N,px,1.3,3.4);shut=np.clip(blur(h,px,4)-h,0,None)
tone=.72+.030*fleck+.05*step(1.8,2.6,fleck)-.07*step(1.8,2.6,-fleck)+.022*noise(N,N,px,40,300)+.014*noise(N,N,px,8,40)-.26*np.clip(shut,0,1.2)
save('stone-face',tone,normal(h,px,1.),84)
# ---- Terrazzo: marble chips of 3 to 16 mm in gray cement, ground flat and polished; 0.8 by 0.8 m, wraps.
def chips(N,px,cell,gap,share,seed):
 r=np.random.default_rng(seed);n=int(round(N*px/cell));w=N*px/n;P=(np.stack(np.meshgrid(np.arange(n),np.arange(n)),-1)+r.uniform(.08,.92,(n,n,2)))*w;kind=r.random((n,n));big=r.uniform(.55,1.25,(n,n))
 Y,X=np.mgrid[0:N,0:N]*px;ci=np.floor(X/w).astype(int);cj=np.floor(Y/w).astype(int);f1=np.full((N,N),1e9);f2=f1.copy();who=np.zeros((N,N,2),int)
 for dj in (-2,-1,0,1,2):
  for di in (-2,-1,0,1,2):
   i,j=(ci+di)%n,(cj+dj)%n;p=P[j,i];x=p[...,0]+(ci+di-i)*w-X;y=p[...,1]+(cj+dj-j)*w-Y
   a=r.uniform(0,3.14,(n,n)) if False else kind*9.;s=1.+.35*np.sin(a[j,i]);d=np.hypot(x*np.cos(a[j,i])+y*np.sin(a[j,i]),(-x*np.sin(a[j,i])+y*np.cos(a[j,i]))*s)/big[j,i]
   m=d<f1;f2=np.where(m,f1,np.minimum(f2,d));who[m]=np.stack([j,i],-1)[m];f1=np.where(m,d,f1)
 k=kind[who[...,0],who[...,1]];return np.clip((f2-f1-gap)/(px*1.6),0,1)*(k<share),k/share,who[...,0]*n+who[...,1]
N=1024;px=800/N
rgb=np.ones((N,N,3))*np.array([.335,.325,.300]);rgb*=(1+.05*noise(N,N,px,1.5,6)+.03*noise(N,N,px,20,200))[...,None]
marble=np.array([[.66,.64,.59],[.58,.55,.49],[.47,.40,.32],[.70,.69,.66],[.27,.27,.27],[.40,.38,.35],[.055,.056,.06],[.52,.50,.47]])
vein=noise(N,N,px,2.5,14)
for cell,gap,share,seed in ((4.2,.55,.55,5),(8.5,.9,.62,6),(17,1.6,.34,7)):
 a,k,who=chips(N,px,cell,gap,share,seed);pick=np.random.default_rng(seed+50).integers(0,8,who.max()+1)[who];light=np.random.default_rng(seed+90).uniform(.86,1.12,who.max()+1)[who]
 col=marble[pick]*light[...,None]*(1+.07*vein)[...,None];rgb=rgb*(1-a[...,None])+col*a[...,None]
rgb=np.clip(rgb,0,1);s=np.where(rgb<=.0031308,rgb*12.92,1.055*rgb**(1/2.4)-.055);im=Image.fromarray((s*255+.5).astype(np.uint8));im.save(out+'/terrazzo.webp',quality=80,method=6);print('terrazzo',os.path.getsize(out+'/terrazzo.webp')//1024,'KB mean',rgb.mean((0,1)).round(3))
