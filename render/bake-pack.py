# Packs what bake-light.py and bake-mirrors.py measured into two pictures the walk reads (light.js).
#   python3 render/bake-pack.py light <folder> mats/bounce.webp      70 slices of 116 by 116 points, four numbers each, as gray planes
#   python3 render/bake-pack.py mirrors <folder> mats/mirrors.webp   fifteen pictures of 1024 by 512, one under the other
import numpy as np,sys,os
from PIL import Image
what,src,out=sys.argv[1:4];W=H=116;D=70;MOST=4.;lum=np.array([.2126,.7152,.0722])
if what=='mirrors':
 names='bay bench class owner office lounge truckin truckout toolwall electronics rigs pool bar street gate'.split();tiles=[]
 for n in names:
  f=src+'/mirror-'+n+'.npy'
  if not os.path.exists(f):print('missing',n);a=np.zeros((512,1024,3))
  else:a=np.load(f).astype(np.float64)*2.9/4.63/2.4;print(n,a.mean((0,1)).round(3),'clipped',round(float((a.max(-1)>1).mean()),4))
  a=np.clip(a,0,1);s=np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055);tiles.append((s*255+.5).astype(np.uint8))
 im=Image.fromarray(np.concatenate(tiles));im.save(out,quality=88,method=6);print(im.size,os.path.getsize(out)//1024,'KB')
 sys.exit()
def load(k):
 P=np.load(src+'/'+k+'-points.npy');E=np.load(src+'/'+k+'-light.npy').sum(0)*np.pi;ok=np.zeros(len(P),bool);ok[np.load(src+'/'+k+'-done.npy')]=True
 return P,E,ok&(E@lum).sum(1).__gt__(2e-3)
def grow(E,ok,shape,steps=40):
 # A point inside a wall, under the ground or in a hall it does not serve takes the mean of its lit neighbours.
 E=E.reshape(*shape,6,3).copy();ok=ok.reshape(shape).copy()
 for _ in range(steps):
  if ok.all():break
  s=np.zeros_like(E);n=np.zeros(shape)
  for ax in range(3):
   for d in (1,-1):
    a=[slice(None)]*3;b_=[slice(None)]*3
    if d==1:a[ax]=slice(1,None);b_[ax]=slice(None,-1)
    else:a[ax]=slice(None,-1);b_[ax]=slice(1,None)
    k=ok[tuple(b_)];s[tuple(a)]+=E[tuple(b_)]*k[...,None,None];n[tuple(a)]+=k
  new=~ok&(n>0);E[new]=s[new]/n[new][:,None,None];ok|=new
 return E
def smooth(E,axes=(0,1,2),k=.18):
 # A light touch over each point and its neighbours takes out the grain of the tracing.
 for ax in axes:
  p=np.concatenate([np.take(E,[0],ax),E,np.take(E,[-1],ax)],ax);n=E.shape[ax]
  E=(1-2*k)*E+k*(np.take(p,range(0,n),ax)+np.take(p,range(2,n+2),ax))
 return E
planes=np.zeros((D,4,H,W),np.uint8)
def put(E,first,count,ox=0,oz=0):
 # E: count, z, x, 6, 3
 mean=E.mean(3);L=(E@lum);m=(mean@lum)[...,None]+1e-6;r=L/m
 a=np.concatenate([np.cbrt(np.clip(mean/MOST,0,1)),(r[...,2:3]/6).clip(0,1)],-1);c=np.stack([r[...,3],r[...,0],r[...,1],r[...,4]],-1)/6
 for y in range(count):
  for q in range(4):
   planes[first+y,q,oz:oz+E.shape[1],ox:ox+E.shape[2]]=(a[y,...,q]*255+.5).astype(np.uint8);planes[first+count+y,q,oz:oz+E.shape[1],ox:ox+E.shape[2]]=(c[y,...,q].clip(0,1)*255+.5).astype(np.uint8)
P,E,ok=load('core');E=grow(E,ok,(12,115,115));print('core lit',ok.mean().round(3));put(smooth(E),0,12)
P,E,ok=load('hall');n=49*21
E=E.reshape(17,4,21,49,6,3);ok=ok.reshape(17,4,21,49)
G=np.zeros((17,84,49,6,3))
for f0,f1 in ((0,7),(7,12),(12,17)):
 for k in range(4):
  if f0==12 and k:continue
  G[f0:f1,k*21:k*21+21]=smooth(grow(E[f0:f1,k],ok[f0:f1,k],(f1-f0,21,49)))
for k in (1,2,3):G[12:,k*21:k*21+21]=G[11:12,k*21:k*21+21]
print('hall lit',ok.mean().round(3));put(G,24,17)
P,E,ok=load('valley');E=grow(E,ok,(6,106,88));Y=np.array([.6,2.6,6.,11.,18.,28.]);want=.6+3.83*(np.exp(.42*np.arange(6))-1);Z=np.empty_like(E)
for i,y in enumerate(want):
 k=min(4,max(0,int(np.searchsorted(Y,y)-1)));t=min(1,max(0,(y-Y[k])/(Y[k+1]-Y[k])));Z[i]=E[k]*(1-t)+E[k+1]*t
put(smooth(Z,k=.12),58,6);print('valley lit',ok.mean().round(3))
pts=P.reshape(6,106,88,4);far=E[1:4].reshape(-1,6,3)@lum;top=far[far[:,2]>np.percentile(far[:,2],70)];print('OPEN',[round(float(v),2) for v in np.median(top,0)])
A=20;n=D*4;sheet=np.zeros((((n+A-1)//A)*H,A*W),np.uint8)
for i in range(n):
 y,x=divmod(i,A);sheet[y*H:y*H+H,x*W:x*W+W]=planes[i//4,i%4]
im=Image.fromarray(sheet,'L').convert('RGB');im.save(out,quality=92,method=6);print(sheet.shape,os.path.getsize(out)//1024,'KB')
