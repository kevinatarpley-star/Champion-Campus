# A spray of cherry blossom for one leaf card: five notched petals to a flower, a red eye, pale stamens.
import numpy as np,sys
from PIL import Image,ImageDraw,ImageFilter
rnd=np.random.default_rng(31);S=2048
def flower(r,shade,tilt):
    n=int(r*2.6);k=3;im=Image.new('RGBA',(n*k,n*k),(0,0,0,0));c=n*k/2;R=r*k;d=ImageDraw.Draw(im)
    for p in rnd.permutation(4):
        a=p*2*np.pi/4+rnd.uniform(-.07,.07);t=np.linspace(0,1,40);w=.50*R*np.sin(np.pi*np.clip(t,0,1)**1.02)**.72;L=R*rnd.uniform(.93,1.06)
        notch=np.where(t>.86,(t-.86)/.14,0)*.10*R
        left=[(t[i]*L-(notch[i] if i>36 else 0),w[i]) for i in range(40)];right=[(x,-y) for x,y in left[::-1]]
        pts=[(c+x*np.cos(a)-y*np.sin(a),c+x*np.sin(a)+y*np.cos(a)) for x,y in left+[(L*.93,0)]+right]
        v=rnd.uniform(.94,1.03)*shade;base=np.array([250,250,243])*v;layer=Image.new('RGBA',im.size,(0,0,0,0));ImageDraw.Draw(layer).polygon(pts,fill=(*[int(min(255,q)) for q in base],255))
        im.alpha_composite(layer);lines=Image.new('RGBA',im.size,(236,190,206,0));edge=ImageDraw.Draw(lines);edge.line(pts+[pts[0]],fill=(int(206*shade),int(202*shade),int(180*shade),130),width=k)
        for q in (-.35,0,.35):edge.line([(c+.12*L*np.cos(a),c+.12*L*np.sin(a)),(c+.8*L*np.cos(a+q*.42),c+.8*L*np.sin(a+q*.42))],fill=(int(214*shade),int(214*shade),int(196*shade),130),width=k)
        im.alpha_composite(lines)
    yy,xx=np.mgrid[0:n*k,0:n*k];dist=np.hypot(xx-c,yy-c)/R;arr=np.asarray(im).astype(np.float32).copy();f=np.clip(1-dist/.55,0,1)[...,None]**1.5
    arr[...,:3]=arr[...,:3]*(1-f*.55)+np.array([186,196,120])*shade*f*.55;im=Image.fromarray(arr.clip(0,255).astype(np.uint8),'RGBA');d=ImageDraw.Draw(im)
    for a in np.arange(4)*np.pi/2+rnd.uniform(-.05,.05):
        x,y=c+R*.93*np.cos(a),c+R*.93*np.sin(a)
    for _ in range(34):
        a=rnd.uniform(0,6.28);l=R*.17*np.sqrt(rnd.uniform());x,y=c+l*np.cos(a),c+l*np.sin(a);q=.036*R;v=rnd.uniform(.8,1.1)*shade;d.ellipse([x-q,y-q,x+q,y+q],fill=(int(min(255,176*v)),int(min(255,178*v)),int(72*v),255))
    im=im.resize((n,max(4,int(n*tilt))),Image.LANCZOS).rotate(rnd.uniform(0,360),expand=True,resample=Image.BICUBIC);return im
out=Image.new('RGBA',(S,S),(0,0,0,0));d=ImageDraw.Draw(out)
# twigs from the foot of the card
def twig(x,y,a,l,w,depth):
    n=14;pts=[(x,y)]
    for i in range(n):a+=rnd.uniform(-.13,.13);x+=np.cos(a)*l/n;y+=np.sin(a)*l/n;pts.append((x,y))
    d.line(pts,fill=(84,58,50,255),width=int(w),joint='curve');ends=[pts[-1]]
    if depth:
        for j,i in enumerate((4,6,9,11)):ends+=twig(*pts[i],a+(1 if j%2 else -1)*rnd.uniform(.5,1.05),l*.52,max(5,w*.6),depth-1)
    return ends+pts[5::3]
ends=twig(S/2,S*.985,-np.pi/2,S*.80,24,2)
spots=[]
for x,y in ends:
    for _ in range(2):spots.append((x+rnd.normal(0,S*.055),y+rnd.normal(0,S*.055)))
rnd.shuffle(spots)
for i,(x,y) in enumerate(spots):
    u=i/len(spots);r=S*rnd.uniform(.060,.078);f=flower(r,.74+.26*u,rnd.uniform(.55,1.));x0,y0=int(x-f.width/2),int(y-f.height/2)
    if x0<4 or y0<4 or x0+f.width>S-4 or y0+f.height>S-4:continue
    sh=Image.new('RGBA',f.size,(70,30,46,0));sh.putalpha(f.getchannel('A').point(lambda v:int(v*.42)));sh=sh.filter(ImageFilter.GaussianBlur(9));a=out.getchannel('A').copy();tmp=out.copy();tmp.alpha_composite(sh,(x0+8,y0+12));tmp.putalpha(a);out=tmp;out.alpha_composite(f,(x0,y0))
im=out.resize((1024,1024),Image.LANCZOS);a=np.asarray(im).astype(np.float32).copy();al=a[...,3:]/255
# colour runs on under the clear parts, so far-away copies keep no dark rim
blur=np.asarray(im.filter(ImageFilter.GaussianBlur(14))).astype(np.float32);m=(blur[...,3:]/255);fill=np.where(m>.004,blur[...,:3]/np.maximum(m,.004),np.array([224,224,212]));fill=np.clip(np.where(m>.05,fill,np.array([224,224,212])),0,255)
a[...,:3]=np.where(al>.5,a[...,:3],fill);Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA').save(sys.argv[1])
print('covered',round(float((al>.5).mean()),3))
