# A spray of cherry blossom for one leaf card: five notched petals to a flower, a red eye, pale stamens.
import numpy as np,sys
from PIL import Image,ImageDraw,ImageFilter
rnd=np.random.default_rng(12);S=2048
def flower(r,shade,tilt):
    n=int(r*2.6);k=3;im=Image.new('RGBA',(n*k,n*k),(0,0,0,0));c=n*k/2;R=r*k;d=ImageDraw.Draw(im)
    for p in rnd.permutation(5):
        a=p*2*np.pi/5+rnd.uniform(-.12,.12);t=np.linspace(0,1,40);w=.40*R*np.sin(np.pi*np.clip(t,0,1)**.72)**.8;L=R*rnd.uniform(.93,1.06)
        notch=np.where(t>.86,(t-.86)/.14,0)*.10*R
        left=[(t[i]*L-(notch[i] if i>36 else 0),w[i]) for i in range(40)];right=[(x,-y) for x,y in left[::-1]]
        pts=[(c+x*np.cos(a)-y*np.sin(a),c+x*np.sin(a)+y*np.cos(a)) for x,y in left+[(L*.93,0)]+right]
        v=rnd.uniform(.94,1.03)*shade;base=np.array([252,226,235])*v;layer=Image.new('RGBA',im.size,(0,0,0,0));ImageDraw.Draw(layer).polygon(pts,fill=(*[int(min(255,q)) for q in base],255))
        im.alpha_composite(layer);lines=Image.new('RGBA',im.size,(236,190,206,0));edge=ImageDraw.Draw(lines);edge.line(pts+[pts[0]],fill=(int(214*shade),int(160*shade),int(182*shade),120),width=k)
        for q in (-.35,0,.35):edge.line([(c+.12*L*np.cos(a),c+.12*L*np.sin(a)),(c+.8*L*np.cos(a+q*.42),c+.8*L*np.sin(a+q*.42))],fill=(int(236*shade),int(178*shade),int(199*shade),95),width=k)
        im.alpha_composite(lines)
    yy,xx=np.mgrid[0:n*k,0:n*k];dist=np.hypot(xx-c,yy-c)/R;arr=np.asarray(im).astype(np.float32).copy();f=np.clip(1-dist/.55,0,1)[...,None]**1.5
    arr[...,:3]=arr[...,:3]*(1-f*.55)+np.array([205,92,128])*shade*f*.55;im=Image.fromarray(arr.clip(0,255).astype(np.uint8),'RGBA');d=ImageDraw.Draw(im)
    for _ in range(16):
        a=rnd.uniform(0,6.28);l=R*rnd.uniform(.22,.44);x,y=c+l*np.cos(a),c+l*np.sin(a);d.line([(c,c),(x,y)],fill=(int(250*shade),int(214*shade),int(222*shade),255),width=k);q=1.3*k;d.ellipse([x-q,y-q,x+q,y+q],fill=(int(226*shade),int(178*shade),int(92*shade),255))
    q=.07*R;d.ellipse([c-q,c-q,c+q,c+q],fill=(int(150*shade),int(60*shade),int(80*shade),255))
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
    for _ in range(3):spots.append((x+rnd.normal(0,S*.055),y+rnd.normal(0,S*.055)))
rnd.shuffle(spots)
for i,(x,y) in enumerate(spots):
    u=i/len(spots);r=S*rnd.uniform(.040,.054);f=flower(r,.74+.26*u,rnd.uniform(.55,1.));x0,y0=int(x-f.width/2),int(y-f.height/2)
    if x0<4 or y0<4 or x0+f.width>S-4 or y0+f.height>S-4:continue
    sh=Image.new('RGBA',f.size,(70,30,46,0));sh.putalpha(f.getchannel('A').point(lambda v:int(v*.42)));sh=sh.filter(ImageFilter.GaussianBlur(9));a=out.getchannel('A').copy();tmp=out.copy();tmp.alpha_composite(sh,(x0+8,y0+12));tmp.putalpha(a);out=tmp;out.alpha_composite(f,(x0,y0))
im=out.resize((1024,1024),Image.LANCZOS);a=np.asarray(im).astype(np.float32).copy();al=a[...,3:]/255
# colour runs on under the clear parts, so far-away copies keep no dark rim
blur=np.asarray(im.filter(ImageFilter.GaussianBlur(14))).astype(np.float32);m=(blur[...,3:]/255);fill=np.where(m>.004,blur[...,:3]/np.maximum(m,.004),np.array([226,188,202]));fill=np.clip(np.where(m>.05,fill,np.array([226,188,202])),0,255)
a[...,:3]=np.where(al>.5,a[...,:3],fill);Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA').save(sys.argv[1])
print('covered',round(float((al>.5).mean()),3))
