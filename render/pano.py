# Path-traced look-around pictures of the tour stops, and the stills made from them. Developer build only.
# The browser loads the finished JPEG from pano/, never this script or the exported scene.
#
#   pip install --break-system-packages bpy OpenEXR    (Blender 5.3 as a Python module, and its picture format)
#   bash render/oidn/install.sh                        (the denoiser)
#   node render/export.cjs                             (writes the scene and the places of the pieces)
#   python3 render/pano.py 4096 9 commons              (width, samples, stop, then optional: right, the second eye of a headset)
#   python3 render/pano.py still commons               (views/ and thumbs/ from pano/, the first look of the viewer)
#   PIECE=.36,.66,.47,.58 python3 render/pano.py 4096 48 commons, then the same with: lay commons
#                                                      (a piece again with many samples, laid into the picture)
#   python3 render/pano.py pair commons                (do the two eyes in pano/ belong together?)
#   python3 render/pano.py 4096 11 garage              (also lobby reception waiting lesson lecture: rooms with the campus
#                                                       outside. office2 and restroom go to render/interiors/around.py)
#
# A run writes render/<stop>-pano.jpg for the page and render/<stop>-pano.exr, the same picture before the
# tone curve. render/README.md has the steps, the settings and the sources of everything scanned.
import bpy as b, bmesh, sys, os, re, math, time, glob, json, random, subprocess
import numpy as np
from mathutils import Vector, Matrix
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
base=os.getcwd();SCAN=base+'/mats/scans'
env=lambda k,d:float(os.getenv(k,d))

def pair(stop):
 # Do the two eyes of a stop belong together? Cuts the main picture (the left eye) into blocks and
 # finds each one in the right-eye picture. Near things must sit further left for the right eye,
 # far things must not move, nothing may sit a pixel higher or lower, and the poles must match.
 # What is left over after the shift shows anything that is in one eye only: a scene that changed
 # between the two renders, or lettering drawn with another font.
 def read(path):
  im=b.data.images.load(path);w,h=im.size;px=np.empty(w*h*4,np.float32);im.pixels.foreach_get(px)
  return px.reshape(h,w,4)[::-1,:,:3]*255.
 def write(path,rgb):
  h,w=rgb.shape[:2];im=b.data.images.new('check',w,h);px=np.ones((h,w,4),np.float32);px[...,:3]=rgb[::-1]/255.
  im.pixels.foreach_set(px.ravel());im.filepath_raw=path;im.file_format='JPEG';im.save();print('SAVED',path)
 Lc=read(base+'/pano/'+stop+'.jpg');Rc=read(base+'/pano/'+stop+'-right.jpg')
 if Lc.shape!=Rc.shape:print('PAIR SUSPECT: the two pictures differ in size',Lc.shape[:2],Rc.shape[:2]);sys.exit(1)
 L,R=Lc.mean(2),Rc.mean(2);H,W=L.shape;B=W//128;ny,nx=H//B,W//B
 # A weave finer than a few pixels repeats, so a block of it fits at many shifts, and it differs
 # between the eyes pixel by pixel wherever the floor is near. Both pictures are smoothed over
 # five pixels first, which leaves the edges and the lettering to follow.
 def soft(a):
  a=sum(np.roll(a,k,axis=1) for k in range(-2,3))/5.;p=np.pad(a,((2,2),(0,0)),mode='edge')
  return sum(p[k:k+a.shape[0]] for k in range(5))/5.
 L,R=soft(L),soft(R)
 blocks=lambda a:a.reshape(B,nx,B)
 shift=np.zeros((ny,nx),np.int32);rise=np.zeros((ny,nx),np.int32);rest=np.zeros((ny,nx),np.float32);detail=np.zeros((ny,nx),np.float32)
 # A block of a long straight light line, or of a weave that repeats, fits at many shifts, the
 # wrong way among them. `fair` keeps each block's best fit among the shifts that are not the
 # wrong way, and a block counts as shifting the wrong way only when its wrong-way fit is better
 # than that by more than half a grey level.
 fair=np.full((ny,nx),1e9,np.float32)
 for j in range(ny):
  a=L[j*B:j*B+B];best=np.full(nx,1e9,np.float32);detail[j]=blocks(a).std(axis=(0,2))
  for dy in (0,-1,1,-2,2):
   if j*B+dy<0 or j*B+dy+B>H:continue
   r=R[j*B+dy:j*B+dy+B]
   for s in range(-B//5,2*B+1):
    # A thing at x in the left eye sits at x - s in the right eye. An equal match prefers no rise and the smaller shift.
    e=np.abs(a-np.roll(r,s,axis=1));e=blocks(e).mean(axis=(0,2))+(.15 if dy else 0.)+.002*abs(s);m=e<best
    best[m]=e[m];shift[j][m]=s;rise[j][m]=dy
    if s>=-1:fair[j]=np.minimum(fair[j],e)
  rest[j]=best
 seen=detail>7.;lat=90-(np.arange(ny)+.5)*180/ny;px_m=W/(2*math.pi)*.064
 print('PAIR',stop,W,'x',H,': blocks of',B,'pixels,',int(seen.sum()),'of',ny*nx,'have detail to follow')
 print(' looking      blocks  shift in pixels (middle, low..high)   about how far    left over')
 for hi,lo in ((90,72),(72,30),(30,10),(10,-10),(-10,-30),(-30,-72),(-72,-90)):
  m=seen&((lat<=hi)&(lat>lo))[:,None]
  if not m.any():continue
  d=shift[m];mid=float(np.median(d))
  print(' %4d..%4d  %6d   %5.1f  %5.1f..%5.1f   %19s   %6.2f'%(hi,lo,m.sum(),mid,np.percentile(d,10),np.percentile(d,90),('%.0f m'%(px_m/mid) if mid>=1 and abs(hi)<70 and abs(lo)<70 else 'far or merged'),np.median(rest[m])))
 back=int((seen&(shift<-1)&(fair-rest>.5)).sum());up,down=int((seen&(rise<0)).sum()),int((seen&(rise>0)).sum());lost=int((seen&(rest>14)).sum())
 D=np.abs(L-R);top,bottom=float(D[:H//10].mean()),float(D[-(H//10):].mean())
 print(' shift the wrong way, by more than half a grey level:',back,'of',int((seen&(shift<-1)).sum()),' match at no shift:',lost,' match better a row up:',up,'or down:',down,'(slanted edges and near floors do that)')
 print(' top tenth differs by %.2f, bottom tenth by %.2f grey levels'%(top,bottom))
 # Check pictures: what is left over after each block's own shift, and red (left eye) over cyan (right eye).
 over=np.zeros((H,W),np.float32);cols=np.arange(W)
 for j in range(ny):
  for i in range(nx):
   y=min(max(j*B+int(rise[j,i]),0),H-B);over[j*B:j*B+B,i*B:i*B+B]=np.abs(L[j*B:j*B+B,i*B:i*B+B]-R[y:y+B][:,(cols[i*B:i*B+B]-int(shift[j,i]))%W])
 write(base+'/render/'+stop+'-pair-leftover.jpg',np.repeat(np.clip(over*4,0,255)[...,None],3,2))
 write(base+'/render/'+stop+'-pair-redcyan.jpg',np.stack([Lc[...,0],Rc[...,1],Rc[...,2]],-1))
 n=max(int(seen.sum()),1);why=[]
 if back>.01*n:why.append('things shift the wrong way (eyes swapped?)')
 if lost>.05*n:why.append('much of one picture is not in the other')
 if abs(up-down)>.25*n:why.append('one picture sits higher than the other')
 if top>6 or bottom>6:why.append('the poles do not match')
 if not seen.any():why.append('there is no detail to follow')
 elif np.percentile(shift[seen],98)<1:why.append('nothing shifts, so there is no depth (the same picture twice?)')
 print('PAIR OK' if not why else 'PAIR SUSPECT: '+'; '.join(why)+'. Open render/'+stop+'-pair-leftover.jpg and look where it is bright.')
 sys.exit(1 if why else 0)
def fade(n,first=True,last=True):
 # How much of a piece shows, from one rim to the other: it comes in over 24 pixels. A rim that is the rim of the
 # picture itself (the feet, the sky overhead) has nothing beyond it to fade into, so the piece is whole there.
 i=np.arange(n);return np.minimum(np.clip((i+.5)/24,0,1) if first else np.ones(n),np.clip((i[::-1]+.5)/24,0,1) if last else np.ones(n))
def lay_published(stop,out):
 # No whole picture was made in this run, so the piece goes into the published one, pano/<stop>.jpg, in its finished
 # colours, with the same fading edge. That is right when one thing has changed since that picture was made and the
 # piece holds all of it: the rest of the campus, the export and the stop's settings must be the same, or the edge of
 # the piece shows. The picture keeps its own JPEG tables, so what lies outside the piece stays as it was.
 from PIL import Image, JpegImagePlugin
 src=Image.open(base+'/pano/'+stop+'.jpg');tables,sampling=src.quantization,JpegImagePlugin.get_sampling(src)
 whole=np.asarray(src.convert('RGB')).astype(np.float32);part=np.asarray(Image.open(out+'-piece.jpg').convert('RGB')).astype(np.float32)
 H,W=whole.shape[:2];left,_,_,top=[float(v) for v in os.environ['PIECE'].split(',')];h,w=part.shape[:2];x,y=round(left*W),H-round(top*H);best=None
 for dy in range(max(-2,-y),min(2,H-h-y)+1):
  for dx in range(max(-2,-x),min(2,W-w-x)+1):
   e=float(np.abs(whole[y+dy:y+dy+h,x+dx:x+dx+w]-part).mean());best=min(best,(e,dy,dx)) if best else (e,dy,dx)
 # A piece that goes all the way round has no left or right rim, so it does not fade at the join behind the visitor.
 y+=best[1];x+=best[2];m=(fade(h,y>0,y+h<H)[:,None]*(np.ones(w) if w>=W else fade(w))[None])[...,None]
 whole[y:y+h,x:x+w]=whole[y:y+h,x:x+w]*(1-m)+part*m
 Image.fromarray(np.clip(whole+.5,0,255).astype(np.uint8)).save(out+'.jpg',qtables=tables,subsampling=sampling)
 print('LAID',w,'x',h,'at',x,y,'into pano/'+stop+'.jpg: the piece is',round(best[0],2),'grey levels from what lay there. Saved',out+'.jpg');sys.exit(0)
def lay(stop):
 # A piece rendered again with many samples (PIECE, see below) goes into the stop's picture, in light, not in the
 # finished JPEG, with an edge that fades over 24 pixels. Use it where small lettering or a dim room came out soft.
 import OpenEXR
 def read(path):
  with OpenEXR.File(path) as f:return np.asarray(f.channels()['RGB'].pixels,np.float32).copy()
 out=base+'/render/'+stop+'-pano'
 if not os.path.exists(out+'.exr'):lay_published(stop,out)
 whole,part=read(out+'.exr'),read(out+'-piece.exr');H,W=whole.shape[:2];left,_,_,top=[float(v) for v in os.environ['PIECE'].split(',')]
 h,w=part.shape[:2];x,y=round(left*W),H-round(top*H);best=None
 # A piece that touches an edge of the picture (the feet, all the way round) can only be tried where it still fits.
 for dy in range(max(-2,-y),min(2,H-h-y)+1):
  for dx in range(max(-2,-x),min(2,W-w-x)+1):
   e=float(np.abs(np.log1p(whole[y+dy:y+dy+h,x+dx:x+dx+w])-np.log1p(part)).mean());best=min(best,(e,dy,dx)) if best else (e,dy,dx)
 y+=best[1];x+=best[2];m=(fade(h,y>0,y+h<H)[:,None]*(np.ones(w) if w>=W else fade(w))[None])[...,None]
 whole[y:y+h,x:x+w]=whole[y:y+h,x:x+w]*(1-m)+part*m;print('LAID',w,'x',h,'at',x,y,'left over',round(best[0],4),'brighter by',round(float(part.mean()/whole[y:y+h,x:x+w].mean()),3))
 OpenEXR.File({'compression':OpenEXR.DWAB_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':whole.astype(np.float16)}).write(out+'.exr')
 stop_=dict(STOPS[stop]);stop_={**stop_.pop('like',{}),**stop_};develop(out,stop_);sys.exit(0)
def develop(out,stop_):
 # From light to the JPEG a visitor sees: a film-like tone curve, the stop's exposure and the white of its lamps, nothing else.
 s=b.context.scene;k=s.render.image_settings;im=b.data.images.load(out+'.exr',check_existing=False);im.colorspace_settings.name='Linear Rec.709'
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=stop_['exposure']+env('EXPOSURE',0)
 kelvin=env('KELVIN',stop_.get('kelvin',0))
 if kelvin:s.view_settings.use_white_balance=True;s.view_settings.white_balance_temperature=kelvin
 k.media_type='IMAGE';k.file_format='JPEG';k.quality=int(env('QUALITY',90));im.save_render(out+'.jpg',scene=s)
def still(stop):
 # The tour shows a flat picture first and swaps it for the look-around view when that has loaded. The
 # flat one is cut from the same picture with the heading in around.js and the lens of panorama.js.
 from PIL import Image
 entry=re.search(r"\b"+stop+r":\[([^\]]+)\]",open(base+'/around.js').read())
 if not entry:print('NOT CUT: '+stop+' is not listed in around.js');sys.exit(1)
 yaw,pitch=[float(v) for v in entry.group(1).split(',')[1:3]];a=np.asarray(Image.open(base+'/pano/'+stop+'.jpg').convert('RGB')).astype(np.float32);H,W=a.shape[:2]
 w,h=1240,804;k=2;f=(h*k/2)/math.tan(math.radians(66)/2);X,Y=np.meshgrid((np.arange(w*k)+.5-w*k/2)/f,-(np.arange(h*k)+.5-h*k/2)/f);Z=np.ones_like(X)
 c,q=math.cos(pitch),math.sin(pitch);Y,Z=Y*c+Z*q,Z*c-Y*q;c,q=math.cos(yaw),math.sin(yaw);X,Z=X*c+Z*q,Z*c-X*q
 u=(np.arctan2(X,Z)/(2*math.pi)+.5)*W-.5;v=(.5-np.arctan2(Y,np.hypot(X,Z))/math.pi)*H-.5;i=np.floor(u).astype(int);j=np.floor(v).astype(int);fu,fv=(u-i)[...,None],(v-j)[...,None]
 g=lambda y,x:a[np.clip(y,0,H-1),x%W];o=(g(j,i)*(1-fu)+g(j,i+1)*fu)*(1-fv)+(g(j+1,i)*(1-fu)+g(j+1,i+1)*fu)*fv
 im=Image.fromarray(np.clip(o+.5,0,255).astype(np.uint8)).resize((w,h),Image.BOX)
 im.save(base+'/views/'+stop+'.jpg',quality=92);im.resize((248,160),Image.LANCZOS).save(base+'/thumbs/'+stop+'.jpg',quality=80);print('CUT views/'+stop+'.jpg and thumbs/'+stop+'.jpg')

if args[0]=='pair':pair(args[1])
if args[0]=='still':
 for name in args[1:]:still(name)
 sys.exit(0)
if args[0]!='lay':W,spp,name=int(args[0]),int(args[1]),args[2];side=args[3] if len(args)>3 else ''
def pos(x,y,z):return Vector((x,-z,y))

# Eye position and the point straight ahead, in the walk's coordinates (metres, y up). They match the
# tour stops in campus.js, so the page opens the view facing the same way (render/logic.cjs checks that; the
# overview hangs in the air and Champion Circuit stands on the grid). `like` takes a shared set, and what the
# stop names itself wins. The settings:
#   exposure (stops) and sun_height (degrees; the walk's own height when left out: a low sun lights rooms)
#   kelvin: the colour of the lamps a room is seen under. A camera takes most of it out, as eyes do
#   deck: the steel roof deck as painted steel
#   halls: the ground floor of the four halls and the lecture hall, furnished and lit, behind the doors and the
#     glass. How much stronger the lamps and the light lines are than in the pictures taken inside
#   paving (under the dome) and plaza (outside it): how far apart in tone two slabs may be, how dark the dirt
#     beside the joints is and how much smoother the stone is where people walk
#   grass: real blades, out to how many metres and how far apart the near tufts stand
#   flowers: white blossom in flowers, not in sheets: how much lighter the petals are, and how far a flower leans
#     from its card. Every stop of the grounds has it. `pink` is the same pair for pink crowns: lighter with the
#     pink kept, and no lean (see finished())
#   sprays: every blossom card cut into so many pieces a side, each turned its own way by up to so many radians, so
#     a crown is bunches of flowers and not a heap of paper sheets (see sprays()). Every stop of the grounds has it
#   blossom: a cherry whose trunk stands within so many metres of the eye carries real flowers on twigs, not cards
#     with flowers drawn on them (see real_blossom()). `gallery` has it, where the visitor stands under the crown
#   far_forest: from the air, trees beyond the ridge too: out to how many metres, one for every so many square metres
#   hall: the visitor stands in this hall (0 to 3, 4 is the lecture hall). It keeps every lamp, and the sun comes in
#     from the front left, as it does in the walk (render/interiors/bake.py)
#   pendant, ceiling: a classroom's lamp discs and the lift of its ceiling
#   strips, navy, carpet, panels: an office floor's light lines, its navy paint, its carpet tiles (width, how
#     far apart in tone, how much darker where walked) and its acoustic ceiling (width, length, joint)
#   roofing: the two bay sizes of the cut joints in the roof deck of Headquarters
SHOP=dict(deck=1)
COURT=dict(SHOP,exposure=.6,halls=(5.,1.3),paving=(.05,.22,.08),plaza=(.06,.22,.14))
INSIDE=dict(COURT,halls=(2.,1.2))
ROOM=dict(ceiling=12.,kelvin=4600.,halls=(5.,1.3))
OFFICE=dict(halls=(5.,1.3),sun_height=22,navy=(3.8,3.8,5.2),carpet=(.5,.05,.08),panels=(4.15/3,2.4,.012))
GROUNDS=dict(exposure=.55,grass=(26.,.24),flowers=(1.3,5.),pink=(1.25,0.),sprays=(3,.8))
STOPS={
 'campus':dict(eye=(66,66,146),ahead=(26,66,40),like=SHOP,exposure=.5,far_forest=(1100.,46.)),
 'entrance':dict(eye=(46,1.64,447),ahead=(42.4773,1.64,437.641),like=GROUNDS),
 # A standing place between two tour stops (spots in around.js): halfway down the boulevard, in the lane beside the median.
 'boulevard':dict(eye=(50.75,1.64,343),ahead=(50.75,1.64,333),like=GROUNDS),
 # The next one: on the walk round the roundabout, 20 m south-west of the tower, facing its corner. The sun is on the left face.
 'roundabout':dict(eye=(32,1.64,230),ahead=(39.0711,1.64,222.9289),like=GROUNDS),
 # The third: up on the bridge, on its west sidewalk at the railing, over the middle of the main straight and half-way
 # between two railing posts. It faces west, down the straight to the start gantry. The deck is 6 m up.
 'span':dict(eye=(41.4,7.64,95.55),ahead=(31.4,7.64,95.55),like=GROUNDS),
 'bridge':dict(eye=(24,1.64,81.5),ahead=(32.0850,1.64,87.3850),like=GROUNDS),
 'strip':dict(eye=(-136.575,1.64,381.4),ahead=(-137.474,1.64,371.44),exposure=.35,grass=(30.,.28)),
 'trail':dict(eye=(266.4,10.805,247.4),ahead=(267.6128,10.805,257.326),like=GROUNDS),
 'track':dict(eye=(-31,1.64,96.4),ahead=(-21,1.64,95.6),like=GROUNDS),
 'headquarters':dict(eye=(-9.5,1.64,-15.34),ahead=(-5.6519,1.64,-24.5700),like=COURT,exposure=.85),
 'advisor':dict(eye=(0,9.89,37.4),ahead=(0,9.89,47.4),halls=(5.,1.3),sun_height=24,exposure=1.95,pendant=40.,kelvin=4600.),
 'dvi':dict(eye=(-41.6,9.89,0),ahead=(-51.6,9.89,0),like=ROOM,exposure=2.,pendant=45.),
 'owner':dict(eye=(4.8,9.89,-43.06),ahead=(-2.7233,9.89,-36.4721),like=OFFICE,exposure=2.55,strips=12.),
 'tools':dict(eye=(41.6,9.89,0),ahead=(51.6,9.89,0),like=ROOM,sun_height=16,exposure=2.15,pendant=18.),
 'pool':dict(eye=(.45,1.64,14.3),ahead=(.0442,1.64,24.2918),like=COURT),
 'roof':dict(eye=(2.55,19.27,-32.55),ahead=(1.1111,19.27,-22.6541),like=SHOP,exposure=.4,navy=(3.8,3.8,5.2),roofing=(2.9,3.19)),
 'office':dict(eye=(-12.1,14.58,-42.32),ahead=(-18.2831,14.58,-34.4607),like=OFFICE,exposure=2.,strips=24.),
 'commons':dict(eye=(0,1.64,9.68),ahead=(0,1.64,-.32),like=COURT),
 'foodtruck':dict(eye=(15.7281,1.64,7.8985),ahead=(17.5720,1.64,17.7270),like=COURT),
 'simulators':dict(eye=(-15.7281,1.64,7.8985),ahead=(-17.5720,1.64,17.7270),like=COURT),
 'electronics':dict(eye=(15.7281,1.64,-7.8985),ahead=(17.5720,1.64,-17.7270),like=COURT),
 'toolwall':dict(eye=(-17.4514,1.64,-17.4514),ahead=(-24.5225,1.64,-24.5225),like=COURT,exposure=1.15),
 'stairs':dict(eye=(-14.5,1.64,24.5),ahead=(-21.9571,1.64,31.1628),like=COURT),
 # The rooms on the ground floor and the lecture hall, with the real campus outside their glass. The two without a
 # window are made from their own model alone: render/interiors/around.py does that, and this script hands them over.
 'garage':dict(eye=(-17.9000,1.64,-42.3000),ahead=(-7.9000,1.64,-42.3000),like=INSIDE,hall=0,exposure=1.5),
 'lobby':dict(eye=(11.6000,1.64,-34.7000),ahead=(18.1938,1.64,-42.2181),like=INSIDE,hall=0,exposure=1.6),
 'reception':dict(eye=(-43.2000,1.64,-10.4000),ahead=(-48.1757,1.64,-1.7258),like=INSIDE,hall=1,exposure=1.6),
 'waiting':dict(eye=(19.2000,1.64,-42.6000),ahead=(25.9546,1.64,-35.2261),like=INSIDE,hall=0,exposure=1.6),
 'lesson':dict(eye=(1.2000,1.64,-34.6000),ahead=(8.0164,1.64,-41.9169),like=INSIDE,hall=0,exposure=1.0),
 'office2':dict(eye=(5.5000,1.64,-48.0000),ahead=(10.7269,1.64,-56.5252),rooms=1),
 'restroom':dict(eye=(12.2000,1.64,-48.7500),ahead=(6.3896,1.64,-56.8888),rooms=1),
 'lecture':dict(eye=(48.7417,3.11,-59.3257),ahead=(48.0882,3.11,-49.3471),like=INSIDE,hall=4,exposure=1.8),
 'gallery':dict(eye=(10.56,1.64,4.08),ahead=(7.8388,1.64,13.7026),like=COURT,blossom=9.),
 'detail':dict(eye=(2.9,1.05,3.8),ahead=(-3.1678,1.05,-4.1487),like=COURT,exposure=.85),
 'cafe':dict(eye=(-9.68,1.64,2.28),ahead=(-19.1997,1.64,5.342),like=COURT,exposure=1.05),
 'billiards':dict(eye=(9.71,1.64,-4.89),ahead=(18.8523,1.64,-.8379),like=COURT),
 # No stop of the tour: the picture on the screens of the racing simulators, from the front row of the grid.
 # PIECE=.31,.69,.42,.58 at 6144 wide, then three views of 42.1 by 24.4 degrees, 43 degrees apart, side by side.
 'circuit':dict(eye=(-31,1.08,95.07),ahead=(-21,1.08,95.07),like=GROUNDS),
}
if args[0]=='lay':lay(args[1])
stop=dict(STOPS[name]);stop={**stop.pop('like',{}),**stop}
if stop.get('rooms'):
 import subprocess
 sys.exit(subprocess.call([sys.executable,base+'/render/interiors/around.py',name,str(W),str(spp)]))
# To try a setting: WITHOUT=plaza,lamp leaves settings out, to compare, and WITH='pink=1.25,0;sprays=3,.8' gives
# settings for this one run. PIECE=left,right,bottom,top (shares of the picture, 0 to 1, top is 1) renders only that
# piece at full size and saves render/<stop>-pano-piece.jpg: a minute and a half for a tree, with WITHOUT=grass.
for k in os.getenv('WITHOUT','').split(','):stop.pop(k,None)
for kv in filter(None,os.getenv('WITH','').split(';')):
 k,v=kv.split('=');v=[float(x) for x in v.split(',')];stop[k]=tuple(v) if len(v)>1 else v[0]
piece=[float(v) for v in os.getenv('PIECE').split(',')] if os.getenv('PIECE') else None

b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=base+'/render/exported/campus.glb',merge_vertices=False)
s=b.context.scene
s.render.engine='CYCLES'
c=s.cycles
c.device='CPU';c.samples=spp;c.use_adaptive_sampling=False
c.use_auto_tile=True;c.tile_size=1024   # Piece by piece, or a 4096 picture with a wood round it does not fit in 8 GB.
c.use_denoising=False
c.max_bounces=6;c.diffuse_bounces=2;c.glossy_bounces=2;c.transmission_bounces=2;c.transparent_max_bounces=14
c.sample_clamp_indirect=6.;c.sample_clamp_direct=0.;c.blur_glossy=.6
c.caustics_reflective=False;c.caustics_refractive=False
c.use_light_tree='strips' in stop or 'pendant' in stop or 'halls' in stop   # Rooms with their own lamps need it. Outdoors it only costs time.
s.render.threads_mode='AUTO'
s.render.resolution_x=W;s.render.resolution_y=W//2;s.render.resolution_percentage=100
s.render.use_persistent_data=False   # It costs nothing for one picture, and half a gigabyte less stays in memory at the end.

# The sun: same bearing as the walk, optional lower height in degrees.
src=open(base+'/atmosphere.js').read()
sx,sy,sz=[float(v) for v in re.search(r'const SUN=\[([^\]]+)\]',src).group(1).split(',')]
flat=math.hypot(sx,sz)
asked=os.getenv('SUN_HEIGHT') or stop.get('sun_height')
height=math.radians(float(asked)) if asked else math.atan2(sy,flat)
sun_dir=Vector((sx/flat*math.cos(height),-sz/flat*math.cos(height),math.sin(height)))
def place_of(k):
 # Where a hall stands (0 to 3), and the lecture hall (4), as garages.js and lecture.js have it.
 if k<4:return Matrix.Rotation(k*math.pi/2,4,'Z')@Matrix.Translation((0,0,.012))
 cx,cz=(float(re.search(q+r'=(-?\d+)',open(base+'/lecture.js').read()).group(1)) for q in ('CX','CZ'));return Matrix.Translation((cx,-cz,.012))@Matrix.Rotation(-(math.pi/2-.72)-math.atan2(1,-1),4,'Z')
if 'hall' in stop:
 k=stop['hall'];high,left=(63,-28) if k<4 else (53,-14)
 sun_dir=place_of(k).to_3x3()@Matrix.Rotation(math.radians(left),3,'Z')@Vector((0,-math.sin(math.radians(high)),math.cos(math.radians(high))))
 c.diffuse_bounces=4
sun=b.data.lights.new('Sun','SUN');sun.energy=env('SUN',4.6);sun.color=(1.,.93,.82);sun.angle=math.radians(env('SUN_SOFT',1.6))
so=b.data.objects.new('Sun',sun);s.collection.objects.link(so)
so.rotation_euler=(-sun_dir).to_track_quat('-Z','Y').to_euler()

s.world=b.data.worlds.new('Spring day');s.world.use_nodes=True

# ---- The real things. Every stop takes these: a photographed sky, the finished furniture, plants and trees
# (exhibits/props), a wood on the hills, blades of grass near the visitor, scanned asphalt and stone, and
# water with a tiled basin under it.
def picture(path,linear=False):
 im=b.data.images.load(path,check_existing=True)
 if linear:im.colorspace_settings.name='Non-Color'
 return im
class Nodes:
 # A few short words for building a material.
 def __init__(self,m):
  m.use_nodes=True;self.m,self.nt=m,m.node_tree;self.N,self.L=self.nt.nodes,self.nt.links
  self.bs=next((n for n in self.N if n.type=='BSDF_PRINCIPLED'),None);self.end=next((n for n in self.N if n.type=='OUTPUT_MATERIAL'),None)
  self._where=None
 def put(self,n,k,v):
  if isinstance(v,b.types.NodeSocket):self.L.new(v,n.inputs[k])
  else:n.inputs[k].default_value=v
 def node(self,kind,**set):
  n=self.N.new('ShaderNode'+kind)
  for k,v in set.items():setattr(n,k,v)
  return n
 @property
 def where(self):
  if self._where is None:self._where=self.node('NewGeometry')
  return self._where
 @property
 def spot(self):return self.where.outputs['Position']
 def math(self,op,a,c=0.,d=None):
  n=self.node('Math',operation=op);self.put(n,0,a);self.put(n,1,c)
  if d is not None:self.put(n,2,d)
  return n.outputs[0]
 def vec(self,op,a,c=None,scale=None):
  n=self.node('VectorMath',operation=op);self.put(n,0,a)
  if c is not None:self.put(n,1,c)
  if scale is not None:self.put(n,'Scale',scale)
  return n.outputs[0]
 def span(self,v,a,c,lo,hi,smooth=False):
  n=self.node('MapRange')
  if smooth:n.interpolation_type='SMOOTHSTEP'
  for k,x in (('Value',v),('From Min',a),('From Max',c),('To Min',lo),('To Max',hi)):self.put(n,k,x)
  return n.outputs[0]
 def noise(self,scale,detail=3.,rough=.55,shift=(0,0,0),at=None):
  n=self.node('TexNoise');self.put(n,'Scale',scale);self.put(n,'Detail',detail);self.put(n,'Roughness',rough)
  self.L.new(self.vec('ADD',at or self.spot,shift),n.inputs['Vector']);return n.outputs[0]
 def mix(self,f,a,c,kind='MIX'):
  n=self.node('Mix',data_type='RGBA',blend_type=kind,clamp_factor=True)
  for k,v in ((0,f),(6,a),(7,c)):self.put(n,k,v)
  return n.outputs[2]
 def scan(self,path,size,linear=False,at=None,turn=0.):
  # A scanned picture laid flat over the ground, `size` metres to a tile.
  c=self.node('Mapping',vector_type='POINT');self.put(c,'Vector',at or self.spot);c.inputs['Scale'].default_value=(1/size,1/size,1/size);c.inputs['Rotation'].default_value=(0,0,turn)
  t=self.node('TexImage');t.image=picture(path,linear);self.L.new(c.outputs[0],t.inputs[0]);return t.outputs[0]
 def scan3(self,path,size,linear=False):
  # The same, laid from three sides and blended, for slopes and walls.
  c=self.vec('SCALE',self.spot,scale=1/size);t=self.node('TexImage',projection='BOX',projection_blend=.3);t.image=picture(path,linear);self.L.new(c,t.inputs[0]);return t.outputs[0]
 def normal(self,colour,strength=1.):
  n=self.node('NormalMap');self.put(n,'Color',colour);self.put(n,'Strength',strength);return n.outputs[0]
 def bump(self,height,strength=.5,distance=.01,under=None):
  n=self.node('Bump');self.put(n,'Height',height);self.put(n,'Strength',strength);self.put(n,'Distance',distance)
  if under is not None:self.L.new(under,n.inputs['Normal'])
  return n.outputs[0]
 def colour(self):
  s=self.bs.inputs['Base Color'];return s.links[0].from_socket if s.is_linked else tuple(s.default_value)
 def turf(self):
  # Grass from above: soft patches at three sizes.
  far=self.noise(.035,3.);mid=self.noise(.32,4.,.6,(9,4,0));fine=self.noise(9.,3.,.65,(2,7,0))
  col=self.mix(self.span(far,.36,.64,0,1,True),(.050,.082,.020,1),(.075,.098,.028,1));col=self.mix(self.span(mid,.46,.7,0,.65,True),col,(.108,.106,.042,1));col=self.mix(self.span(mid,.25,.42,.6,0,True),col,(.034,.066,.015,1))
  return self.vec('SCALE',col,scale=self.span(fine,.25,.75,.62,1.38))
 def set(self,**k):
  for name,v in k.items():self.put(self.bs,name.replace('_',' '),v)

def mesh_of(name,V,F,uv=None,normals=None):
 me=b.data.meshes.new(name);n,t=len(V),len(F);k=F.shape[1]
 me.vertices.add(n);me.vertices.foreach_set('co',np.asarray(V,np.float32).ravel());me.loops.add(t*k);me.loops.foreach_set('vertex_index',np.asarray(F,np.int32).ravel())
 me.polygons.add(t);me.polygons.foreach_set('loop_start',np.arange(0,t*k,k,dtype=np.int32))
 if uv is not None:
  me.uv_layers.new(name='UV').data.foreach_set('uv',np.asarray(uv,np.float32)[F.ravel()].ravel())
 me.update()
 if normals is not None:me.normals_split_custom_set_from_vertices(np.asarray(normals,np.float32).tolist())
 return me
def stand(me,mat,where=None,name=None):
 o=b.data.objects.new(name or me.name,me);s.collection.objects.link(o)
 if mat and not me.materials:me.materials.append(mat)
 if where is not None:o.matrix_world=where
 return o

def real_sky():
 # A photographed sky (Poly Haven, CC0), turned so its sun stands where the campus sun stands. The disc
 # of the sun is taken out of the picture and its light is given to one sun lamp of the true width.
 global sun
 im=b.data.images.load(os.getenv('SKY',SCAN+'/sky.exr'));w_,h_=im.size;px=np.empty(w_*h_*4,np.float32);im.pixels.foreach_get(px);px=px.reshape(h_,w_,4)
 rgb=px[...,:3];lum=rgb@np.array([.2126,.7152,.0722],np.float32)
 el=(np.arange(h_)+.5)/h_*math.pi-math.pi/2;az=-((np.arange(w_)+.5)/w_-.5)*2*math.pi
 d=np.stack([np.cos(el)[:,None]*np.cos(az)[None],np.cos(el)[:,None]*np.sin(az)[None],np.repeat(np.sin(el)[:,None],w_,1)],-1)
 j,i=np.unravel_index(np.argmax(lum),lum.shape);disc=d[j,i];near=np.degrees(np.arccos(np.clip(d@disc,-1,1)))
 solid=(math.pi/h_)*(2*math.pi/w_)*np.cos(el)[:,None]*np.ones((1,w_));cut=near<4.;ring=(near>=4.)&(near<5.5);keep=np.median(rgb[ring],0)
 beam=((rgb[cut]-keep).clip(0)*solid[cut][:,None]).sum(0);skylight=(rgb*np.where(cut,0,1)[...,None]*solid[...,None]*d[...,2:3].clip(0)).sum((0,1))
 soft=np.clip((near-2.5)/3.,0,1)[...,None];rgb[:]=np.where(near[...,None]<5.5,np.minimum(rgb,keep*(1.6-.6*soft)),rgb)
 rgb[:h_//2-6]=rgb[h_//2-6:h_//2-4].mean((0,1))*.35
 px[...,:3]=rgb;im.pixels.foreach_set(px.ravel());im.update()
 lift=env('SUN',4.6)/float(beam@[.2126,.7152,.0722]);tone=beam/float(beam@[.2126,.7152,.0722])
 sun.energy=env('SUN',4.6);sun.color=tuple(tone/tone.max());sun.energy*=float(tone.max());sun.angle=math.radians(env('SUN_SOFT',.6))
 turn=math.atan2(disc[1],disc[0])-math.atan2(sun_dir.y,sun_dir.x)
 wt=s.world.node_tree;wt.nodes.clear();N,L=wt.nodes,wt.links
 co=N.new('ShaderNodeTexCoord');ro=N.new('ShaderNodeVectorRotate');ro.rotation_type='Z_AXIS';ro.inputs['Angle'].default_value=turn;L.new(co.outputs['Generated'],ro.inputs['Vector'])
 te=N.new('ShaderNodeTexEnvironment');te.image=im;te.interpolation='Cubic';L.new(ro.outputs[0],te.inputs[0]);bg=N.new('ShaderNodeBackground');L.new(te.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=lift
 out=N.new('ShaderNodeOutputWorld');L.new(bg.outputs[0],out.inputs[0]);s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=1024
 print('SKY sun',[round(float(v),2) for v in beam*lift],'sky',[round(float(v),2) for v in skylight*lift],'turned',round(math.degrees(turn)),flush=True)

def sprays(P,U,I,file,n,turn,seed=3):
 # A blossom card is half a metre wide and flat, with a whole spray of flowers drawn on it, so from ten metres a crown
 # of such cards reads as a heap of paper sheets. Here each card is cut into n by n pieces. A piece keeps its part of
 # the picture, turns its own way by up to `turn` radians and stands a little before or behind its card, so a spray
 # becomes a loose bunch of flowers that take the light one by one. Pieces with nothing drawn on them are left out.
 q=P.reshape(-1,4,3);n=int(n)
 if not np.allclose(U.reshape(-1,4,2),[[0,0],[0,1],[1,1],[1,0]],atol=1e-4):return P,U,I
 im=picture(file);w_,h_=im.size;a=np.empty(w_*h_*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(h_,w_,4)[...,3]
 rnd=np.random.default_rng(seed);o=env('SPRAY_LAP',.08)/n;m=len(q);ps,us=[],[]
 right=q[:,3]-q[:,0];up=q[:,1]-q[:,0];wide=np.linalg.norm(right,axis=1);nor=np.cross(right,up);nor/=np.linalg.norm(nor,axis=1,keepdims=True)
 def spin(v,k,by):
  c,z=np.cos(by)[:,None,None],np.sin(by)[:,None,None];k=k[:,None,:];return v*c+np.cross(k,v)*z+k*(k*v).sum(-1,keepdims=True)*(1-c)
 for i in range(n):
  for j in range(n):
   u0,u1,v0,v1=max(0.,i/n-o),min(1.,(i+1)/n+o),max(0.,j/n-o),min(1.,(j+1)/n+o)
   if a[int((1-v1)*h_):int((1-v0)*h_),int(u0*w_):int(u1*w_)].mean()<.04:continue
   c=np.array([(u0,v0),(u0,v1),(u1,v1),(u1,v0)]);at=q[:,:1]+right[:,None]*c[None,:,:1]+up[:,None]*c[None,:,1:];mid=at.mean(1,keepdims=True)
   at=spin(spin(at-mid,up/np.linalg.norm(up,axis=1,keepdims=True),rnd.uniform(-turn,turn,m)),right/wide[:,None],rnd.uniform(-.7*turn,.7*turn,m))
   ps.append(at+mid+(nor*(rnd.uniform(-.12,.12,m)*wide)[:,None])[:,None]);us.append(np.broadcast_to(c,(m,4,2)))
 P,U=np.concatenate(ps).reshape(-1,3),np.concatenate(us).reshape(-1,2);k=np.arange(len(P)//4)*4
 return P,U,np.stack([k,k+1,k+2,k,k+2,k+3],1).reshape(-1,3)
LEAF={'oak':(1.75,1.72,1.15),'oak-2':(1.75,1.72,1.15),'ash':(1.65,1.6,1.1),'pine':(1.35,1.42,1.2),'pine-2':(1.35,1.42,1.2)}
made={}
def finished(name,tone=None):
 # One finished piece as Blender meshes, one for each of its parts.
 key=(name,tone)
 if key in made:return made[key]
 sp=pieces_list[name];raw=open(base+'/exhibits/props/'+sp.get('bin',name+'.bin'),'rb').read();out=[]
 tree=name in ('oak','oak-2','ash','pine','pine-2','cherry','dogwood','bush','bush-rich');bloom=name in ('cherry','dogwood')
 # `flowers` is for white crowns only. A pink cherry seen from 8 m turned paler and greyer with it and kept its
 # sheets, and darker and greyer with the lean alone (tried at `boulevard` on 2026-12-27, full-size pieces with and
 # without). So pink crowns have a pair of their own, `pink`: lighter with the pink kept, and no lean.
 pinkish=not (name=='dogwood' or tone=='white');flowers=stop.get('pink') if pinkish else stop.get('flowers')
 for k,p in enumerate(sp['parts']):
  n=p['v'];P=np.frombuffer(raw,np.int16,n*4,p['position']).reshape(-1,4)[:,:3]/32767.*sp['half']+np.array(sp['mid'])
  Q=np.frombuffer(raw,np.int8,n*4,p['normal']).reshape(-1,4)[:,:3]/127.;U=np.frombuffer(raw,np.float32,n*2,p['uv']).reshape(-1,2)
  I=np.frombuffer(raw,np.uint32 if p['wide'] else np.uint16,p['i'],p['index']).reshape(-1,3)
  flip=lambda a:np.stack([a[:,0],-a[:,2],a[:,1]],1)
  leaves=tree and p.get('cut')
  if leaves and bloom and stop.get('sprays'):P,U,I=sprays(P,U,I,base+'/exhibits/props/'+p['color'],*stop['sprays'])
  me=mesh_of(name+' '+str(k),flip(P),I,np.stack([U[:,0],1-U[:,1]],1),None if leaves else flip(Q))
  if not leaves:me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
  m=b.data.materials.new('Real '+name+' '+str(k)+(' '+tone if tone else ''));g=Nodes(m);m.cycles.emission_sampling='NONE'
  folder=base+'/exhibits/props/';uv=g.node('UVMap').outputs[0]
  def tex(f,linear=False):
   t=g.node('TexImage');t.image=picture(folder+f,linear);g.L.new(uv,t.inputs[0]);return t
  c=tex(p['color']);col=c.outputs[0]
  if leaves:
   # A leaf lets a third of the light through. Each tree and each clump differs a little in tone.
   who=g.node('ObjectInfo').outputs['Random'];clump=g.noise(1.3,2.,.5)
   if bloom:
    tint={'white':(1.,1.,.97),'pink':(1.,.88,.92)}.get(tone,(1.,1.,.97) if name=='dogwood' else (1.,.93,.95))
    grey=g.node('HueSaturation');g.put(grey,'Saturation',.35 if tone=='white' and name=='cherry' else 1.);g.put(grey,'Color',col);col=g.mix(1.,grey.outputs[0],(*tint,1),'MULTIPLY')
    col=g.vec('SCALE',col,scale=g.span(clump,.3,.7,.9,1.08))
    if flowers and pinkish:
     # Pink keeps its pink: every colour is lifted by the same share, and no further than its strongest colour allows.
     sep=g.node('SeparateColor');g.L.new(col,sep.inputs[0]);most=g.math('MAXIMUM',sep.outputs[0],g.math('MAXIMUM',sep.outputs[1],sep.outputs[2]))
     col=g.vec('SCALE',col,scale=g.math('MINIMUM',flowers[0],g.math('DIVIDE',.96,g.math('MAXIMUM',most,.05))))
    elif flowers:col=g.vec('MINIMUM',g.vec('SCALE',col,scale=flowers[0]),(.96,.96,.96))
   else:
    hue=g.node('HueSaturation');g.put(hue,'Color',col);g.put(hue,'Hue',g.math('ADD',.495,g.math('MULTIPLY',g.math('SUBTRACT',who,.5),.05)))
    g.put(hue,'Saturation',g.span(g.math('FRACT',g.math('MULTIPLY',who,3.77)),0.,1.,.55,.84));g.put(hue,'Value',g.math('MULTIPLY',g.span(g.math('FRACT',g.math('MULTIPLY',who,7.31)),0.,1.,.74,1.22),g.span(clump,.3,.7,.82,1.16)))
    col=g.mix(1.,hue.outputs[0],(*LEAF.get(name,(1.5,1.5,1.1)),1),'MULTIPLY')
   g.set(Base_Color=col,Roughness=.55);g.bs.inputs['Specular IOR Level'].default_value=.35
   tr=g.node('BsdfTranslucent');g.put(tr,'Color',g.mix(1.,col,(1.15,1.2,.62,1) if not bloom else (1.,.95,.92,1),'MULTIPLY'))
   both=g.node('MixShader');both.inputs[0].default_value=.52 if bloom else .36;g.L.new(g.bs.outputs[0],both.inputs[1]);g.L.new(tr.outputs[0],both.inputs[2]);top=both.outputs[0]
   if bloom and flowers and flowers[1]:
    # A blossom card is half a metre wide, carries some sixty flowers and took the sun as one flat sheet, so a white
    # crown read as crumpled paper. With `flowers` the facing wanders over the card, a hand's width at a time, the way
    # flowers that each look their own way take the light. The card itself stays where it is.
    wave=g.node('TexNoise');g.put(wave,'Scale',7.);g.put(wave,'Detail',1.5);g.put(wave,'Roughness',.5);g.L.new(g.spot,wave.inputs['Vector'])
    facing=g.vec('NORMALIZE',g.vec('ADD',g.where.outputs['Normal'],g.vec('SCALE',g.vec('SUBTRACT',wave.outputs[1],(.5,.5,.5)),scale=flowers[1])))
    g.set(Normal=facing);g.put(tr,'Normal',facing)
  else:
   g.set(Base_Color=col,Roughness=float(p.get('rough',1.)),Metallic=float(p.get('metal') if p.get('metal') is not None else (1. if p.get('orm') else 0.)))
   if p.get('orm'):
    sep=g.node('SeparateColor');g.L.new(tex(p['orm'],True).outputs[0],sep.inputs[0]);g.set(Roughness=g.math('MULTIPLY',sep.outputs[1],float(p.get('rough',1.))),Metallic=g.math('MULTIPLY',sep.outputs[2],float(p.get('metal',1.))))
   if p.get('bumps'):g.set(Normal=g.normal(tex(p['bumps'],True).outputs[0]))
   top=g.bs.outputs[0]
  if p.get('cut'):
   gate=g.node('MixShader');g.L.new(g.math('GREATER_THAN',c.outputs[1],float(p['cut'])*(.8 if tree else 1.)),gate.inputs[0]);g.L.new(g.node('BsdfTransparent').outputs[0],gate.inputs[1]);g.L.new(top,gate.inputs[2]);top=gate.outputs[0]
  g.L.new(top,g.end.inputs[0]);me.materials.append(m);out.append(me)
 made[key]=out;return out
def from_walk(at):
 # A place in the walk (x right, y up, z toward the visitor) as a place in Blender (z up).
 M=Matrix(np.array(at).reshape(4,4).T.tolist());C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)));return C@M@C.inverted()
def real_pieces():
 global pieces_list
 pieces_list=json.load(open(base+'/exhibits/props/props.json'));places=json.load(open(base+'/render/exported/props.json'));n=0
 for p in places['props']:
  name={'bush':'bush-rich'}.get(p['name'],p['name'])
  for me in finished(name):stand(me,None,from_walk(p['at']),'Piece '+name);n+=1
 # The trees of the grounds, each where the walk has one. (Scenes exported before 2026-12-25 19:30 list them apart.)
 old=('Tree bark','Tree leaves','Tree blossom','Tree line','Tree crowns')
 for o in list(b.data.objects):
  if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith(old):b.data.objects.remove(o)
 pick=random.Random(11)
 for x,y,z,k,flower,r in places['trees']:
  if flower:name,tone,size=('cherry',flower,k*1.28)
  else:name,tone,size=(*pick.choice((('oak',None),('oak-2',None),('ash',None))),k*pick.uniform(.85,1.05))
  M=Matrix.Translation(pos(x,y-.04,z))@Matrix.Rotation(r+pick.random()*6.28,4,'Z')@Matrix.Scale(size,4)
  for me in finished(name,tone):stand(me,None,M,'Tree '+name);n+=1
 print('PIECES',len(places['props']),'and',len(places['trees']),'trees:',n,'objects',flush=True)

def scatter(name,spots,kinds,seed=5):
 # Thousands of copies: one small square for each copy, and Blender stands a tree on every square.
 rnd=np.random.default_rng(seed);which=rnd.integers(0,len(kinds),len(spots))
 weights=np.array([k[3] for k in kinds],float);which=rnd.choice(len(kinds),len(spots),p=weights/weights.sum())
 for k,(kind,lo,hi,_) in enumerate(kinds):
  at=spots[which==k]
  if not len(at):continue
  size=rnd.uniform(lo,hi,len(at));a=rnd.uniform(0,2*math.pi,len(at));c,q=np.cos(a)*size/2,np.sin(a)*size/2
  V=np.stack([np.stack([at[:,0]+sx*c-sy*q,at[:,1]+sx*q+sy*c,at[:,2]],1) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))],1).reshape(-1,3)
  base_=stand(mesh_of(name+' '+kind,V,np.arange(len(V)).reshape(-1,4)),None);base_.instance_type='FACES';base_.use_instance_faces_scale=True;base_.show_instancer_for_render=False;base_.show_instancer_for_viewport=False
  for me in (finished(kind) if isinstance(kind,str) else kind):
   o=stand(me,None,None,name+' '+kind+' part');o.parent=base_
 print('SCATTER',name,len(spots),flush=True)
def surface_points(o,each,seed,test=None):
 # Points spread evenly over a surface, one for every `each` square metres.
 me=o.data;me.calc_loop_triangles();t=len(me.loop_triangles);ix=np.empty(t*3,np.int32);me.loop_triangles.foreach_get('vertices',ix)
 v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);M=np.array(o.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];T=v[ix.reshape(-1,3)]
 area=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2;rnd=np.random.default_rng(seed);n=int(area.sum()/each)
 k=rnd.choice(t,n,p=area/area.sum());r1,r2=np.sqrt(rnd.random(n)),rnd.random(n);p=T[k,0]*(1-r1)[:,None]+T[k,1]*(r1*(1-r2))[:,None]+T[k,2]*(r1*r2)[:,None]
 return p[test(p)] if test else p
def thin(p,gap):
 # Drops points that stand closer than `gap` to one that is already there.
 cell=np.floor(p[:,:2]/gap).astype(np.int64);keep=np.unique(cell,axis=0,return_index=True)[1];return p[np.sort(keep)]
def real_forest():
 hills=next(o for o in b.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('Wooded hills'))
 eye=pos(*stop['eye'])
 def off_road(a):
  t=np.clip((np.abs(a[:,0]-46)-18)/34,0,1);return (-a[:,1]<130)|(t*t*(3-2*t)>.35)
 p=surface_points(hills,env('FOREST',26.),7,off_road);p=thin(p,3.6);dist=np.hypot(p[:,0]-eye.x,p[:,1]-eye.y)
 kinds=[('oak',1.35,2.1,3.),('oak-2',1.15,1.75,3.),('ash',1.25,1.8,3.),('pine',.95,1.35,2.2),('pine-2',.85,1.15,2.2),('cherry',1.2,1.7,.35)]
 p[:,2]-=.25;scatter('Forest',p,kinds)
 m=hills.data.materials[0];g=Nodes(m)
 g.set(Base_Color=g.mix(g.span(g.noise(1.1,5.,.62),.40,.62,0,.8,True),g.vec('MULTIPLY',g.scan3(SCAN+'/forest_floor.jpg',4.),(.5,.52,.42)),(.035,.05,.016,1)),Roughness=1.)
 # Beyond the hills the same wooded land runs on to the horizon and fades into the haze.
 ang=np.linspace(0,2*math.pi,241)[:-1];rad=np.geomspace(330,9000,46);rnd=np.random.default_rng(3);ph=rnd.uniform(0,6.28,(7,2))
 A,R=np.meshgrid(ang,rad,indexing='ij');X=R*np.cos(A);Y=R*np.sin(A)-130.
 H=sum(a*np.sin(X/l*np.cos(t)+Y/l*np.sin(t)+u) for (a,l),(t,u) in zip(((34,900.),(26,520.),(17,300.),(9,170.),(5,95.),(40,1700.),(14,230.)),ph))
 H=(H-H.min())/(H.max()-H.min());H=H**1.3*np.interp(R,(330,700,2500,9000),(0,26,120,300))-np.interp(R,(330,560),(9.,0.))
 n,k=len(ang),len(rad);idx=np.arange(n*k).reshape(n,k);nx=np.roll(idx,-1,0)
 F=np.stack([idx[:,:-1],idx[:,1:],nx[:,1:],nx[:,:-1]],-1).reshape(-1,4);land=stand(mesh_of('Far land',np.stack([X,Y,H],-1).reshape(-1,3),F),None);land.data.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
 m=b.data.materials.new('Far land');g=Nodes(m);cell=g.node('TexVoronoi');g.put(cell,'Scale',.13);g.L.new(g.spot,cell.inputs['Vector']);sep=g.node('SeparateColor');g.L.new(cell.outputs['Color'],sep.inputs[0])
 leaf=g.mix(sep.outputs[0],(.028,.052,.014,1),(.070,.098,.030,1));leaf=g.mix(g.span(g.noise(.006,4.),.42,.6,0,.55,True),leaf,(.020,.036,.014,1));shade=g.span(cell.outputs['Distance'],0.,5.,1.1,.35)
 g.set(Base_Color=g.vec('SCALE',leaf,scale=shade),Roughness=1.,Normal=g.bump(g.math('SUBTRACT',1.,g.math('DIVIDE',cell.outputs['Distance'],6.)),1.,5.))
 air=g.node('Emission');air.inputs[0].default_value=(.52,.68,.92,1);air.inputs[1].default_value=env('HAZE',.85);far=g.node('CameraData').outputs['View Distance'];both=g.node('MixShader')
 g.L.new(g.math('SUBTRACT',1.,g.math('EXPONENT',g.math('DIVIDE',far,-env('AIR',5200.)))),both.inputs[0]);g.L.new(g.bs.outputs[0],both.inputs[1]);g.L.new(air.outputs[0],both.inputs[2]);g.L.new(both.outputs[0],g.end.inputs[0]);m.cycles.emission_sampling='NONE';land.data.materials.append(m)
 if stop.get('far_forest'):
  # From the air the wood beyond the ridge has to be trees too.
  q=surface_points(land,stop['far_forest'][1],9,lambda a:(np.hypot(a[:,0]-eye.x,a[:,1]-eye.y)<stop['far_forest'][0]));q=q[~inside(hills,q)&off_road(q)];q[:,2]-=.4;scatter('Far forest',thin(q,4.4),kinds,6)
def inside(o,p):
 # Which points lie within the outer edge of the hills.
 from mathutils import geometry
 me=o.data;v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);M=np.array(o.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];c=v[:,:2].mean(0);a=np.arctan2(v[:,1]-c[1],v[:,0]-c[0]);r=np.hypot(v[:,1]-c[1],v[:,0]-c[0])
 bins=np.zeros(180);k=((a+math.pi)/(2*math.pi)*180).astype(int)%180;np.maximum.at(bins,k,r);A=np.arctan2(p[:,1]-c[1],p[:,0]-c[0]);return np.hypot(p[:,1]-c[1],p[:,0]-c[0])<bins[((A+math.pi)/(2*math.pi)*180).astype(int)%180]-4.

def real_grass():
 # Turf as one real lawn: tone from soft patches at three sizes, never one flat green. Near the
 # visitor it grows real blades.
 def lawn(m,stripes):
  g=Nodes(m);old=g.colour();col=g.turf()
  if stripes and isinstance(old,b.types.NodeSocket):
   band=g.node('RGBToBW');g.L.new(old,band.inputs[0]);col=g.vec('SCALE',col,scale=g.span(band.outputs[0],.05,.35,.84,1.16))
  g.set(Base_Color=col,Roughness=.92,Normal=g.bump(g.noise(38.,3.,.7),.9,.03));g.bs.inputs['Specular IOR Level'].default_value=0.
 names=('Spring turf','Mown lawn','Finish 66733f','4x4 earth')
 for m in list(b.data.materials):
  if m.name.startswith(names[:3]):lawn(m,m.name.startswith('Mown'))
 for o in list(b.data.objects):
  if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('Meadow drifts'):b.data.objects.remove(o)
 if not stop.get('grass'):return
 reach,gap=stop['grass'];rnd=np.random.default_rng(17)
 def tuft(name,blades,wide,tall):
  V,F=[],[]
  for k in range(blades):
   x,y=rnd.uniform(-.5,.5,2)*wide;a=rnd.uniform(0,6.28);h=tall*rnd.uniform(.55,1.15);lean=rnd.uniform(.1,.75)*h;t=rnd.uniform(.0014,.0028);n=len(V)
   dx,dy=math.cos(a),math.sin(a)
   for f,u,q in ((0.,0.,1.),(.55,.25,.85),(.85,.6,.55)):V+= [(x+dx*lean*u-dy*t*q,y+dy*lean*u+dx*t*q,h*f),(x+dx*lean*u+dy*t*q,y+dy*lean*u-dx*t*q,h*f)]
   V.append((x+dx*lean,y+dy*lean,h));F+=[(n,n+1,n+3),(n,n+3,n+2),(n+2,n+3,n+5),(n+2,n+5,n+4),(n+4,n+5,n+6)]
  return mesh_of(name,np.array(V),np.array(F))
 blade=b.data.materials.new('Grass blades');g=Nodes(blade);who=g.node('ObjectInfo').outputs['Random'];isle=g.where.outputs['Random Per Island']
 col=g.mix(g.span(isle,0,1,0,1),(.042,.085,.014,1),(.115,.150,.036,1));col=g.mix(g.span(isle,.86,.9,0,.85),col,(.24,.20,.09,1));mid=g.noise(.32,4.,.6,(9,4,0));col=g.mix(g.span(mid,.46,.7,0,.5,True),col,(.15,.14,.05,1))
 g.set(Base_Color=col,Roughness=.5);tr=g.node('BsdfTranslucent');g.put(tr,'Color',g.vec('SCALE',col,scale=1.3));both=g.node('MixShader');both.inputs[0].default_value=.35;g.L.new(g.bs.outputs[0],both.inputs[1]);g.L.new(tr.outputs[0],both.inputs[2]);g.L.new(both.outputs[0],g.end.inputs[0])
 # The wood on the hills is 12,000 trees, and a ray sent down to find the lawn was tried against every one of them: 18 ms
 # a ray, three and a half minutes for one lawn. No tuft grows under that wood (the hills are not turf), so it stands
 # aside while the lawn is measured and comes back after.
 woods=[o for o in b.data.objects if o.name.startswith(('Forest ','Far forest '))]
 for o in woods:o.hide_viewport=True
 eye=pos(*stop['eye']);dep=b.context.evaluated_depsgraph_get();im=picture(base+'/render/exported/trail-where.png',True);w_,h_=im.size;bare=np.empty(w_*h_*4,np.float32);im.pixels.foreach_get(bare);bare=bare.reshape(h_,w_,4)[...,:3].max(2)
 def tread(p):
  return bare[min(h_-1,max(0,int((p.y+379)/172*h_))),min(w_-1,max(0,int((p.x-213)/74*w_)))]>.12
 clumps=[o for o in b.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('Trail grass')]
 for o in clumps:
  q=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',q);M=np.array(o.matrix_world);q=q.reshape(-1,4,3)@M[:3,:3].T+M[:3,3];q=np.concatenate([q.mean(1)[:,:2],q[...,2].min(1)[:,None]],1)
  b.data.objects.remove(o);q=q[np.unique(np.round(q[:,:2]/.25),axis=0,return_index=True)[1]]
  q=np.concatenate([q+np.concatenate([rnd.normal(0,.22,(len(q),2)),np.zeros((len(q),1))],1) for _ in range(3)]);q[:,2]+=.02;tall_=tuft('Tall grass',130,.34,.34);tall_.materials.append(blade);a=rnd.uniform(0,6.28,len(q));size=rnd.uniform(.7,1.35,len(q));c,z=np.cos(a)*size/2,np.sin(a)*size/2
  V=np.stack([np.stack([q[:,0]+sx*c-sy*z,q[:,1]+sx*z+sy*c,q[:,2]],1) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))],1).reshape(-1,3)
  o=stand(mesh_of('Tall grass places',V,np.arange(len(V)).reshape(-1,4)),None);o.instance_type='FACES';o.use_instance_faces_scale=True;o.show_instancer_for_render=False;stand(tall_,None).parent=o
 for ring,(r0,r1,step,blades,tall) in enumerate(((0.,reach*.4,gap,170,.055),(reach*.4,reach,gap*2.2,420,.065))):
  k=int(r1/step);X,Y=np.meshgrid(np.arange(-k,k+1)*step,np.arange(-k,k+1)*step);X=X.ravel()+rnd.uniform(-.45,.45,X.size)*step+eye.x;Y=Y.ravel()+rnd.uniform(-.45,.45,Y.size)*step+eye.y;d=np.hypot(X-eye.x,Y-eye.y);ok=(d<r1)&(d>=r0);spots=[]
  for x,y in zip(X[ok],Y[ok]):
   hit,loc,nor,ix,ob,_=s.ray_cast(dep,Vector((x,y,eye.z+.4)),Vector((0,0,-1)))
   if hit and ob.data.materials and ob.data.materials[0].name.startswith('4x4 earth') and tread(loc):continue
   if hit and ob.type=='MESH' and ob.data.materials and ob.data.materials[ob.data.polygons[ix].material_index if ix<len(ob.data.polygons) else 0].name.startswith(names):spots.append(tuple(loc)+((nor.x/nor.z,nor.y/nor.z) if abs(nor.z)>.3 else (0.,0.)))
  if not spots:continue
  at=np.array(spots);half=step*1.25;a=rnd.uniform(0,6.28,len(at));size=rnd.uniform(.8,1.2,len(at));c,q=np.cos(a)*size/2,np.sin(a)*size/2
  # The square a tuft grows on lies in the ground's own plane: flat on the valley floor, tilted on a shoulder or a bank.
  V=np.stack([np.stack([at[:,0]+sx*c-sy*q,at[:,1]+sx*q+sy*c,at[:,2]-at[:,3]*(sx*c-sy*q)-at[:,4]*(sx*q+sy*c)],1) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))],1).reshape(-1,3)
  o=stand(mesh_of('Grass places %d'%ring,V,np.arange(len(V)).reshape(-1,4)),None);o.instance_type='FACES';o.use_instance_faces_scale=True;o.show_instancer_for_render=False
  t=stand(tuft('Tuft %d'%ring,blades,half,tall),blade);t.parent=o;print('GRASS',len(at),'tufts to',r1,'m',flush=True)
 for o in woods:o.hide_viewport=False

def real_walks():
 # The sidewalks come out of the export as flat ribbons that lie in one another where two meet, at the very same
 # height, and a traced picture shows that patch as a dark smear. Each ribbon gets a height of its own, a millimetre
 # apart, the ring round the tower on top, so one walk ends cleanly under the edge of the other.
 rims=[]
 for o in list(b.data.objects):
  if o.type!='MESH' or not any(sl.material and sl.material.name.startswith('Walk paving') for sl in o.material_slots):continue
  bm=bmesh.new();bm.from_mesh(o.data);left=set(bm.verts);parts=[];up=o.matrix_world.inverted().to_3x3()@Vector((0,0,1))
  while left:
   part=[left.pop()];k=0
   while k<len(part):
    for e in part[k].link_edges:
     w=e.other_vert(part[k])
     if w in left:left.remove(w);part.append(w)
    k+=1
   parts.append(part)
  parts.sort(key=lambda part:(len(part),round(sum(v.co.x for v in part),3),round(sum(v.co.y for v in part),3)))
  for k,part in enumerate(parts):
   for v in part:v.co+=up*(.001*k)
  M=o.matrix_world;paving=next(sl.material for sl in o.material_slots if sl.material and sl.material.name.startswith('Walk paving'))
  rims+=[(M@e.verts[0].co,M@e.verts[1].co,paving) for e in bm.edges if e.is_boundary]
  bm.to_mesh(o.data);bm.free();print('WALKS',len(parts),'ribbons, each a millimetre higher than the last',flush=True)
 # A sidewalk is a slab, not a sheet. The valley floor is one flat turf and everything lies on it in layers: the
 # sidewalks 10 cm up, the mown strip beside the boulevard 3 cm up. So every rim hung in the air with a black gap under
 # it: the end of the boulevard sidewalk at the roundabout, and a thin black line across the lawn where the mown strip
 # begins. Every rim gets a face down to the ground under it and 3 cm into it, and where no ground is near (on a
 # deck) the face of a slab 10 cm thick. WITHOUT=slab leaves the faces out, to compare.
 for o in list(b.data.objects):
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Mown lawn'):continue
  if max((o.matrix_world@Vector(c)).z for c in o.bound_box)>.1:continue   # The lawn of the median sits in its own stone kerb.
  bm=bmesh.new();bm.from_mesh(o.data);M=o.matrix_world;rims+=[(M@e.verts[0].co,M@e.verts[1].co,o.data.materials[0]) for e in bm.edges if e.is_boundary];bm.free()
 if not rims or 'slab' in os.getenv('WITHOUT',''):return
 dep=b.context.evaluated_depsgraph_get();seen={}
 def foot(p):
  key=(round(p.x,3),round(p.y,3),round(p.z,3))
  if key not in seen:
   hit,loc,_,_,_,_=s.ray_cast(dep,p-Vector((0,0,.004)),Vector((0,0,-1)),distance=.6);seen[key]=(p.z-loc.z) if hit else None
  return seen[key]
 gaps=[];faces={}
 for a,c,skin in rims:
  da,dc=foot(a),foot(c);gaps.append(max(da or 0.,dc or 0.))
  faces.setdefault(skin,[]).append((a,c,c-Vector((0,0,dc+.03 if dc is not None else .1)),a-Vector((0,0,da+.03 if da is not None else .1))))
 for skin,quads in faces.items():
  stand(mesh_of('Rim of '+skin.name,np.array([tuple(v) for q in quads for v in q]),np.arange(len(quads)*4).reshape(-1,4)),skin,None,'Rim of '+skin.name)
 gaps=np.array(gaps);worst=int(np.argmax(gaps));w=rims[worst][0]
 print('WALKS',len(rims),'rim edges got a face down to the ground;',int((gaps>.02).sum()),'hung more than 2 cm up, the highest %.3f m at x %.1f z %.1f'%(gaps[worst],w.x,-w.y),flush=True)

STONE=env('STONE',125.)   # stones to a metre: a 9.5 mm surface course shows stones of 5 to 10 mm
OPEN=env('OPEN',0.)        # more of the road with open cracks, to try them: OPEN=.5 opens them everywhere
GUTTER=(env('SAND_NEAR',.05),env('SAND_FAR',.42))   # how far sand lies out from the kerb of the bridge, metres: the least and the most (real_deck)
CIRCUIT=tuple(float(v) for v in os.getenv('CIRCUIT','.068,.069,.072').split(','))   # the race track's stone under its binder, a shade lighter than a road's
WALL=tuple(float(v) for v in os.getenv('WALL','.43,.42,.39').split(','))   # the cast concrete of the drag strip's guard walls
BARRIER=tuple(float(v) for v in os.getenv('BARRIER','.31,.30,.28').split(','))   # the cast concrete of the wall round the circuit
NAVY=tuple(float(v) for v in os.getenv('NAVY','.015,.032,.062').split(','))   # the navy paint along its top, in the sun
PAD=tuple(float(v) for v in os.getenv('PAD','.37,.36,.33').split(','))   # the concrete of the drag strip's starting pad
GRAIN=env('GRAIN',380.)   # grains of sand to a metre on that concrete
def real_ground():
 # The road under the feet. Out of the walk it comes as one small picture, 256 dots across the whole road: a dot
 # of grey is 3 cm wide and a painted line four dots, so from standing height a road was soft blotches under blurred
 # lines. Here it is a dense-graded surface course (NCDOT S9.5B and S9.5C: 9.5 mm stone at the largest): stones under
 # a film of binder, a tone apart from stone to stone, about one in seven worn bare and pale, dark mastic between
 # them and a millimetre of relief. Tires leave two darker, smoother tracks in a lane and oil drips between them,
 # silt lies against the lawn, and cracks are a few millimetres wide and wander. The painted lines keep the places
 # the walk gives them, with a sharp edge that wavers a few millimetres, the 90 mil (2.3 mm) of thermoplastic,
 # dust on them and stone showing where they are worn. WITHOUT=asphalt leaves the road as it was, to compare.
 names=('Road two','Road deck','Road lanes','Road plain','Parking surface','Road edge','Strip asphalt')
 lanes_of={'Road two':((.27,.73),.10),'Road lanes':((.265,.735),.12),'Road edge':((.5,),.15),'Road deck':((.33,.67),.08)}   # lane middles and half a car's track, as shares of the width
 made=0
 for m in b.data.materials:
  if not m.name.startswith(names) or not m.use_nodes:continue
  g=Nodes(m);old=g.colour();big=g.noise(.09,4.,.6);kind=next(k for k in names if m.name.startswith(k))
  pic=old.node if isinstance(old,b.types.NodeSocket) else None
  while pic is not None and pic.type!='TEX_IMAGE':
   link=next((i.links[0] for i in pic.inputs if i.is_linked),None);pic=link.from_node if link else None
  if pic is None or kind=='Strip asphalt' or 'asphalt' in os.getenv('WITHOUT',''):
   # The drag strip keeps its own picture, with its rubber, under the scan.
   grit=g.scan(SCAN+'/asphalt.jpg',2.4);tone=g.math('MULTIPLY',g.span(big,.3,.7,.86,1.16),g.span(g.noise(1.4,3.,.6,(5,1,0)),.3,.7,.94,1.06))
   bw=g.node('RGBToBW');g.L.new(grit,bw.inputs[0]);tone=g.math('MULTIPLY',tone,g.span(bw.outputs[0],.03,.09,.72,1.28))
   crack=g.node('TexVoronoi',feature='DISTANCE_TO_EDGE');g.put(crack,'Scale',.16);g.L.new(g.vec('ADD',g.spot,g.vec('SCALE',g.node('TexNoise').outputs[1],scale=1.6)),crack.inputs['Vector']);seam=g.math('MULTIPLY',g.span(crack.outputs[0],.0012,.004,1.,0.,True),g.span(big,.5,.62,0.,1.,True))
   tone=g.math('MULTIPLY',tone,g.math('SUBTRACT',1.,g.math('MULTIPLY',seam,.55)))
   g.set(Base_Color=g.vec('SCALE',old,scale=tone),Roughness=g.span(big,.3,.7,.78,.94),Normal=g.normal(g.scan(SCAN+'/asphalt-bumps.jpg',2.4,True),.7));continue
  P=g.spot;made+=1
  # Everything is worked out flat, on the plan of the road: a third of the work of the same thing in space.
  def cells(scale,feature,at=None):
   n=g.node('TexVoronoi',feature=feature,voronoi_dimensions='2D');g.put(n,'Scale',scale);g.L.new(at if at is not None else P,n.inputs['Vector']);return n
  def fog(scale,detail=2.,rough=.5,shift=(0,0,0)):
   n=g.node('TexNoise',noise_dimensions='2D');g.put(n,'Scale',scale);g.put(n,'Detail',detail);g.put(n,'Roughness',rough);g.L.new(g.vec('ADD',P,shift),n.inputs['Vector']);return n.outputs[0]
  def xy(x,y):
   n=g.node('CombineXYZ');g.put(n,0,x);g.put(n,1,y);return n.outputs[0]
  def times(*v):
   out=v[0]
   for x in v[1:]:out=g.math('MULTIPLY',out,x)
   return out
  less=lambda mark,share:g.math('SUBTRACT',1.,g.math('MULTIPLY',mark,share))
  sway=lambda value,by:g.math('MULTIPLY',g.math('SUBTRACT',value,.5),by)
  src=pic.inputs['Vector'].links[0].from_socket if pic.inputs['Vector'].is_linked else g.node('UVMap').outputs[0]
  uv=g.node('SeparateXYZ');g.L.new(src,uv.inputs[0]);u=uv.outputs[0]
  # The stones: crushed, so each is its cell drawn in by its own measure, with mastic in what is left between them.
  stone=g.node('SeparateXYZ');g.L.new(cells(STONE,'F1').outputs['Color'],stone.inputs[0]);r1,r2,r3=stone.outputs[0],stone.outputs[1],stone.outputs[2]
  body=g.span(g.math('SUBTRACT',cells(STONE,'DISTANCE_TO_EDGE').outputs['Distance'],g.math('ADD',.02,g.math('MULTIPLY',r3,.16))),0.,.045,0.,1.,True)
  gap=g.math('SUBTRACT',1.,body);bare=g.math('MULTIPLY',g.span(r2,.8,.9,0.,1.,True),body)
  # Where tires run and where oil drips, from the lanes of the road.
  wheel=oil=0.
  if kind in lanes_of:
   mids,half=lanes_of[kind]
   for mid in mids:
    off=g.math('ABSOLUTE',g.math('SUBTRACT',u,mid));w_=g.span(g.math('ABSOLUTE',g.math('SUBTRACT',off,half)),.018,.065,1.,0.,True);o_=g.span(off,.004,.04,1.,0.,True)
    wheel=w_ if isinstance(wheel,float) else g.math('MAXIMUM',wheel,w_);oil=o_ if isinstance(oil,float) else g.math('MAXIMUM',oil,o_)
   wheel=g.math('MULTIPLY',wheel,g.span(fog(.11,0.,.5,(8,3,2)),.3,.7,.5,1.,True))
   oil=times(oil,g.span(fog(7.,2.,.65,(3,8,6)),.5,.68,0.,1.,True),g.span(fog(.2,0.,.5,(1,1,9)),.35,.6,.3,1.,True))
  tone=times(g.span(fog(.09,2.,.6),.3,.7,.9,1.1),g.span(fog(1.4,2.,.6,(5,1,0)),.3,.7,.95,1.05),g.span(fog(26.,1.,.5,(1,6,3)),.3,.7,.94,1.06),less(wheel,.12),less(oil,.2))
  col=g.vec('SCALE',(.053,.054,.057),scale=times(g.span(r1,0.,1.,.62,1.4),less(gap,.48)))
  col=g.mix(g.math('MULTIPLY',bare,.44),col,g.vec('SCALE',(.24,.225,.2),scale=g.span(r1,0.,1.,.75,1.2)));col=g.vec('SCALE',col,scale=tone)
  if kind in ('Road two','Road lanes','Road edge'):
   # Silt and clippings washed off the lawn lie against the edge, in patches.
   rim=g.math('ADD',g.math('MINIMUM',u,g.math('SUBTRACT',1.,u)),sway(fog(2.2,2.,.6,(2,9,4)),.02))
   silt=g.math('MULTIPLY',g.span(rim,.002,.024,1.,0.,True),g.span(fog(.6,1.,.6,(7,7,1)),.3,.65,.25,1.,True));col=g.mix(g.math('MULTIPLY',silt,.6),col,(.085,.072,.052,1))
  # The painted lines, read from the walk's picture at a place that wavers a few millimetres. Yellow has almost no blue.
  waver=g.math('ADD',sway(fog(22.,1.,.5,(4,1,7)),.0009),sway(fog(1.5,0.,.5,(9,5,3)),.0016))
  look=g.node('TexImage');look.image=pic.image;look.extension=pic.extension;g.L.new(g.vec('ADD',src,xy(waver,waver)),look.inputs['Vector'])
  seen=g.node('SeparateColor');g.L.new(look.outputs[0],seen.inputs[0]);lum=g.node('RGBToBW');g.L.new(look.outputs[0],lum.inputs[0])
  paint=g.span(lum.outputs[0],.2,.26,0.,1.,True);yellow=g.math('LESS_THAN',g.math('MULTIPLY',seen.outputs[2],2.2),seen.outputs[0])
  worn=g.math('MULTIPLY',g.span(fog(13.,2.,.6,(5,8,2)),.65,.77,0.,1.,True),g.span(r3,.3,.6,0.,1.,True));on=g.math('MULTIPLY',paint,less(worn,.85))
  hue=g.mix(yellow,(.70,.69,.63,1),(.62,.345,.028,1))
  if kind=='Road deck':hue=g.mix(g.math('GREATER_THAN',g.math('ABSOLUTE',g.math('SUBTRACT',u,.5)),.368),hue,old)   # its painted walks lie under the slabs of real_deck
  hue=g.vec('SCALE',hue,scale=g.math('MULTIPLY',g.span(fog(3.,2.,.6,(6,6,1)),.3,.7,.84,1.04),less(gap,.14)));col=g.mix(on,col,hue)
  # Cracks: the edges of cells some seven metres wide, looked up at a place that wanders, so no line is straight
  # and no two meet in a clean corner. They open only here and there.
  jit=g.math('ADD',sway(fog(5.,1.,.5,(6,2,8)),.06),sway(fog(40.,0.,.5,(1,9,5)),.004))
  wander=g.vec('ADD',P,xy(g.math('ADD',sway(fog(.3,2.,.5,(3,3,1)),1.8),jit),g.math('ADD',sway(fog(.3,2.,.5,(31,17,1)),1.8),jit)))
  far=cells(.14,'DISTANCE_TO_EDGE',wander).outputs['Distance'];open_=g.math('MULTIPLY',g.span(fog(.05,1.,.5,(4,4,6)),.5-OPEN,.58-OPEN,0.,1.,True),g.span(fog(.8,1.,.5,(9,1,2)),.38,.5,0.,1.,True))
  crack=g.math('MULTIPLY',g.span(far,.00035,.0007,1.,0.,True),open_);damp=g.math('MULTIPLY',g.span(far,.001,.0045,1.,0.,True),open_)
  if kind in ('Road two','Road lanes','Road deck'):
   # The joint between the two passes of the paver, down the middle of the road, open in stretches.
   mid=g.math('ABSOLUTE',g.math('ADD',g.math('SUBTRACT',u,.5),sway(fog(1.1,2.,.6,(3,5,9)),.004)))
   crack=g.math('MAXIMUM',crack,g.math('MULTIPLY',g.span(mid,.00022,.00045,1.,0.,True),g.span(fog(.25,0.,.5,(2,2,7)),.44,.56,0.,1.,True)))
  col=g.vec('SCALE',col,scale=g.math('MULTIPLY',less(crack,.8),less(damp,.13)))
  # A millimetre of relief from stone to mastic, less under the paint, and the 2.3 mm of the paint itself.
  height=g.math('ADD',g.math('MULTIPLY',g.math('MULTIPLY',body,.0011),less(paint,.55)),g.math('MULTIPLY',paint,.0023))
  rough=g.math('SUBTRACT',g.span(r3,0.,1.,.8,.95),g.math('MULTIPLY',wheel,.12));rough=g.math('ADD',g.math('MULTIPLY',rough,less(on,1.)),g.math('MULTIPLY',on,.6))
  g.set(Base_Color=col,Roughness=rough,Normal=g.bump(height,1.,1.,under=g.normal(g.scan(SCAN+'/asphalt-bumps.jpg',2.4,True),.5)))
 if made:print('ASPHALT',made,'road surfaces: stones of %.1f mm, lines with a sharp edge, cracks that wander'%(1000./STONE),flush=True)

def real_circuit():
 # The race track under the feet (Circuit asphalt; the stop `track` stands on its grid). Out of the walk it comes as
 # one picture, 768 dots across the 12.8 m of the start straight, so a dot of grey is 17 mm wide and from standing
 # height the track was soft blotches. The white brackets of the grid were slabs 12 mm thick that hung 4 mm above it.
 # Here it is the surface a road course lays: a 9.5 mm surface course an inch and a half thick (Road America 2022,
 # Indianapolis road course 2013), worked out stone by stone as real_ground makes a road. The pavers ran in echelon,
 # so the seams between the three mats are closed: a hair line in stretches and a shade from mat to mat. Cars leave
 # rubber where they run: a darker, smoother band along the racing line with fine lines in it, and from every slot of
 # the grid two tire marks where the driven wheels spun at the start, darkest in the first metres, wandering a little
 # and gone after 9 to 17 m, over the older, wider marks of other starts. Engines drip where the cars wait. Dust lies
 # along both edges, off the line. The brackets of the grid keep the places and sizes the walk gives them (track.js)
 # and are paint now: a film on the stones with an edge that wavers a few millimetres, worn in patches, with the tire
 # marks over it. Everything is worked out flat, on the plan of the track. WITHOUT=circuit leaves it as it was.
 if 'circuit' in os.getenv('WITHOUT',''):return
 m=next((m for m in b.data.materials if m.name.startswith('Circuit asphalt') and m.use_nodes),None)
 if m is None:print('CIRCUIT none in this scene',flush=True);return
 # The slabs of the brackets go: thirty boxes, 12 mm thick, between 5.4 and 6.6 cm up, in the white of the kerbs.
 out=0
 for o in b.data.objects:
  if o.type!='MESH' or not any(k and 'e8e9e5' in k.name for k in o.data.materials):continue
  me=o.data;V=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',V);M=np.array(o.matrix_world);V=V.reshape(-1,3)@M[:3,:3].T+M[:3,3]
  box=(V[:,0]>-45.6)&(V[:,0]<-3.4)&(-V[:,1]>90.4)&(-V[:,1]<99.6)&(V[:,2]>.05)&(V[:,2]<.07)
  if not box.any():continue
  bm=bmesh.new();bm.from_mesh(me);gone=[f for f in bm.faces if all(box[v.index] for v in f.verts)];out+=len(gone)
  bmesh.ops.delete(bm,geom=gone,context='FACES');bm.to_mesh(me);bm.free()
 g=Nodes(m);P=g.spot
 def cells(scale,feature,at=None):
  n=g.node('TexVoronoi',feature=feature,voronoi_dimensions='2D');g.put(n,'Scale',scale);g.L.new(at if at is not None else P,n.inputs['Vector']);return n
 def fog(scale,detail=2.,rough=.5,shift=(0,0,0),at=None):
  n=g.node('TexNoise',noise_dimensions='2D');g.put(n,'Scale',scale);g.put(n,'Detail',detail);g.put(n,'Roughness',rough);g.L.new(g.vec('ADD',at if at is not None else P,shift),n.inputs['Vector']);return n.outputs[0]
 def xy(x,y):
  n=g.node('CombineXYZ');g.put(n,0,x);g.put(n,1,y);return n.outputs[0]
 def times(*v):
  out=v[0]
  for x in v[1:]:out=g.math('MULTIPLY',out,x)
  return out
 less=lambda mark,share:g.math('SUBTRACT',1.,g.math('MULTIPLY',mark,share))
 sway=lambda value,by:g.math('MULTIPLY',g.math('SUBTRACT',value,.5),by)
 off=lambda value,at:g.math('ABSOLUTE',g.math('SUBTRACT',value,at))
 most=lambda a,c:c if a is None else g.math('MAXIMUM',a,c)
 plus=lambda a,c:c if a is None else g.math('ADD',a,c)
 # East and south on the plan, in metres, and across (0 at the left edge, 1 at the right) and along the track.
 sp=g.node('SeparateXYZ');g.L.new(P,sp.inputs[0]);X=sp.outputs[0];Z=g.math('MULTIPLY',sp.outputs[1],-1.)
 uv=g.node('SeparateXYZ');g.L.new(g.node('UVMap').outputs[0],uv.inputs[0]);u=uv.outputs[0];along=g.math('MULTIPLY',uv.outputs[1],26.2)
 # The stones, as on the roads: each is its cell drawn in by its own measure, with mastic in what is left between them.
 stone=g.node('SeparateXYZ');g.L.new(cells(STONE,'F1').outputs['Color'],stone.inputs[0]);r1,r2,r3=stone.outputs[0],stone.outputs[1],stone.outputs[2]
 body=g.span(g.math('SUBTRACT',cells(STONE,'DISTANCE_TO_EDGE').outputs['Distance'],g.math('ADD',.02,g.math('MULTIPLY',r3,.16))),0.,.045,0.,1.,True)
 gap=g.math('SUBTRACT',1.,body)
 # The racing line: right of the middle on this straight (the corners before and after it turn left), wandering.
 fine=xy(g.math('MULTIPLY',u,170.),g.math('MULTIPLY',along,.11))
 mid=g.math('ADD',.64,sway(fog(1.,1.,.5,at=xy(g.math('MULTIPLY',along,.012),7.)),.14))
 line=g.math('MULTIPLY',g.span(off(u,mid),.07,.25,1.,0.,True),g.span(fog(1.,2.,.55,at=fine),.3,.7,.45,1.,True))
 bare=g.math('MULTIPLY',g.span(g.math('ADD',r2,g.math('MULTIPLY',line,.16)),.8,.9,0.,1.,True),body)
 # The slot of the grid a place belongs to: ten of them 4.36 m apart, left and right in turn (track.js).
 slot=g.math('MINIMUM',g.math('MAXIMUM',g.math('ROUND',g.math('MULTIPLY_ADD',X,-1/4.36,-4/4.36)),0.),9.)
 dx=g.math('ADD',g.math('MULTIPLY_ADD',slot,4.36,X),4.);dz=g.math('SUBTRACT',Z,g.math('MULTIPLY_ADD',g.math('MODULO',slot,2.),5.2,92.4))
 # Its bracket: a line 12 cm wide and 2.65 m long across the front and a strip 13 cm wide and 1.39 m long back from each end.
 wav=g.math('ADD',sway(fog(22.,1.,.5,(4,1,7)),.004),sway(fog(1.5,0.,.5,(9,5,3)),.006));adz=g.math('ABSOLUTE',dz)
 front=g.math('MULTIPLY',g.span(g.math('ABSOLUTE',g.math('ADD',dx,wav)),.0585,.0615,1.,0.,True),g.span(adz,1.3235,1.3265,1.,0.,True))
 side=times(g.span(off(g.math('ADD',adz,wav),1.26),.0635,.0665,1.,0.,True),g.span(dx,-1.4515,-1.4485,0.,1.,True),g.span(dx,.0585,.0615,1.,0.,True))
 paint=g.math('MAXIMUM',front,side)
 worn=g.math('MULTIPLY',g.span(fog(13.,2.,.6,(5,8,2)),.66,.78,0.,1.,True),g.span(r3,.3,.6,0.,1.,True));on=g.math('MULTIPLY',paint,less(worn,.8))
 # Where engines drip while the cars wait: under the front of each car, 1.3 m behind the line.
 pool=g.span(g.math('SQRT',g.math('ADD',g.math('POWER',g.math('ADD',dx,1.3),2.),g.math('POWER',g.math('MULTIPLY',dz,1.6),2.))),.1,.8,1.,0.,True)
 oil=times(pool,g.span(fog(8.,2.,.65,(3,8,6)),.5,.66,0.,1.,True),g.span(fog(.9,0.,.5,(1,1,9)),.3,.6,.35,1.,True))
 # The marks of the starts. Each slot has its own car: where its driven wheels stand (at the rear, or at the front with
 # a chance of three in ten: this draw gives two of the ten),
 # how far apart they are, how wide its tires are, how hard it left and how far the marks run.
 comb=g.span(fog(1.,2.,.6,at=xy(g.math('MULTIPLY',X,.45),g.math('MULTIPLY',Z,48.))),.3,.7,.3,1.,True)
 rnd=random.Random(95);fresh=old=None;Xs=g.math('MULTIPLY',X,.22)
 ragged=sway(fog(1.,1.,.5,at=xy(g.math('MULTIPLY',Z,34.),g.math('MULTIPLY',X,.08))),.9)   # a mark begins line by line, not at a ruler
 for i in range(10):
  x0=-4.-4.36*i;z0=95.+(2.6 if i%2 else -2.6);rear=rnd.random()<.7
  start=x0+(rnd.uniform(-3.35,-2.75) if rear else rnd.uniform(-.65,-.35));much=rnd.uniform(.5,1.);far=rnd.uniform(9.,17.)
  aside=rnd.uniform(-.13,.13);gauge=rnd.uniform(1.5,1.62)/2;tire=rnd.uniform(.11,.15)
  d=g.math('SUBTRACT',X,start);go=g.span(d,.6,far,1.,0.,True);go=times(g.span(g.math('ADD',d,ragged),0.,.5,0.,1.,True),go,go,much)
  squirm=g.math('MULTIPLY',sway(fog(1.,0.,.5,at=xy(Xs,7.3*i+1.)),.5),g.span(d,1.,10.,0.,1.))
  w=off(g.math('ABSOLUTE',g.math('SUBTRACT',g.math('SUBTRACT',Z,z0+aside),squirm)),gauge)
  fresh=plus(fresh,g.math('MULTIPLY',go,g.span(w,tire-.04,tire+.03,1.,0.,True)));old=plus(old,g.math('MULTIPLY',go,g.span(w,.1,.42,1.,0.,True)))
 fresh=g.math('MINIMUM',g.math('MULTIPLY',fresh,comb),1.);old=g.math('MINIMUM',old,1.)
 # The seams between the three mats: closed, a little richer in binder, open as a hair line only in stretches.
 lean=sway(fog(1.,2.,.6,at=xy(g.math('MULTIPLY',along,.9),3.)),.0016);ul=g.math('ADD',u,lean);band=hair=None
 for at in (1/3,2/3):
  o=off(ul,at);band=most(band,g.span(o,.0003,.0012,1.,0.,True));hair=most(hair,g.span(o,.00008,.00022,1.,0.,True))
 hair=g.math('MULTIPLY',hair,g.span(fog(1.,0.,.5,at=xy(g.math('MULTIPLY',along,.3),11.)),.5,.6,0.,1.,True))
 shade=g.math('ADD',g.math('SUBTRACT',1.015,g.math('MULTIPLY',g.math('GREATER_THAN',ul,1/3),.035)),g.math('MULTIPLY',g.math('GREATER_THAN',ul,2/3),.03))
 # Dust along both edges, off the line, in patches.
 rim=g.math('ADD',g.math('MINIMUM',u,g.math('SUBTRACT',1.,u)),sway(fog(2.2,2.,.6,(2,9,4)),.03))
 dust=g.math('MULTIPLY',g.span(rim,0.,.07,1.,0.,True),g.span(fog(.6,1.,.6,(7,7,1)),.3,.65,.3,1.,True))
 # Tone: in soft patches, from stone to stone, and in long faint streaks the way the cars run.
 streak=g.span(fog(1.,2.,.55,at=xy(g.math('MULTIPLY',u,38.),g.math('MULTIPLY',along,.045))),.3,.7,.94,1.06,True)
 tone=times(g.span(fog(.09,2.,.6),.3,.7,.92,1.08),g.span(fog(1.4,2.,.6,(5,1,0)),.3,.7,.96,1.04),g.span(fog(26.,1.,.5,(1,6,3)),.3,.7,.95,1.05),streak,shade,less(band,.07))
 col=g.vec('SCALE',CIRCUIT,scale=times(g.span(r1,0.,1.,.62,1.4),less(gap,.48)))
 col=g.mix(g.math('MULTIPLY',bare,.44),col,g.vec('SCALE',(.24,.225,.2),scale=g.span(r1,0.,1.,.75,1.2)));col=g.vec('SCALE',col,scale=tone)
 col=g.mix(g.math('MULTIPLY',dust,.3),col,(.115,.105,.088,1))
 col=g.mix(on,col,g.vec('SCALE',(.70,.70,.66),scale=g.math('MULTIPLY',g.span(fog(3.,2.,.6,(6,6,1)),.3,.7,.86,1.04),less(gap,.16))))
 marks=g.math('MINIMUM',g.math('ADD',g.math('MULTIPLY',fresh,.8),g.math('MULTIPLY',old,.42)),1.)
 rubber=g.math('MINIMUM',g.math('ADD',g.math('ADD',marks,g.math('MULTIPLY',line,.26)),g.math('ADD',g.math('MULTIPLY',oil,.5),g.math('MULTIPLY',hair,.6))),1.)
 col=g.mix(rubber,col,(.014,.014,.016,1))
 # A millimetre of relief from stone to mastic, less where rubber fills it and under the paint, which is a film.
 height=g.math('ADD',times(body,.0011,less(paint,.5),less(marks,.55)),g.math('MULTIPLY',paint,.0004))
 rough=g.math('SUBTRACT',g.math('SUBTRACT',g.span(r3,0.,1.,.8,.95),g.math('MULTIPLY',line,.07)),g.math('MULTIPLY',marks,.09))
 rough=g.math('ADD',g.math('MULTIPLY',rough,less(on,1.)),g.math('MULTIPLY',on,.62))
 g.set(Base_Color=col,Roughness=rough,Normal=g.bump(height,1.,1.,under=g.normal(g.scan(SCAN+'/asphalt-bumps.jpg',2.4,True),.5)))
 print('CIRCUIT stones of %.1f mm, three mats, ten brackets of the grid as paint (%d faces of slab taken out), tire marks from ten slots'%(1000./STONE,out),flush=True)

def real_strip():
 # The starting pad of the drag strip (Strip concrete; the stop `strip` stands on it, 9.4 m behind the start line, in
 # the east lane). Out of the walk it comes as one small picture, 1024 dots across half the strip (track-strip.js): a
 # dot of grey is 9 mm wide, so from standing height the concrete was printed streaks with a joint 26 mm wide across
 # it every 9 m, the rubber lay over it as a second sheet of blurred bands with ruled streaks, and the water box was
 # a third, a dark blob with a hard rim. Here the pad is built the way a drag strip's concrete is (Brainerd 2004,
 # Bristol 2026): two racing lanes 20 ft wide, each placed in one run without a joint across it, trowelled and then
 # shot-peened, so the surface is fine and even like sandpaper; between and beside them the median and the shoulders,
 # a shade apart, broomed, sealed against the lanes and sawn across every 10 ft. Rubber lies where the driven wheels
 # run: from the water box forward two streaky black bands in each lane, laid by burnouts, solid from where the rear
 # tires stand at the start line; single marks of cars that rolled out a hand's width beside the others; bald spots
 # where the rear tires stand and the rubber has pulled off in chunks; crumbs of rubber beside the bands. The water
 # box (15 to 20 m behind the line, FIA) is wet concrete: dark and damp at its ragged rim, a film of water that
 # mirrors the sky and the trees where it stands, and wet tire tracks a few metres out of it. Engines drip between
 # the tracks. Everything is worked out flat, on the plan of the strip, in the concrete's own skin: the sheet of
 # rubber over the concrete and the two sheets of water are taken out. WITHOUT=dragstrip leaves it as it was.
 if 'dragstrip' in os.getenv('WITHOUT',''):return
 m=next((m for m in b.data.materials if m.name.startswith('Strip concrete') and m.use_nodes),None)
 if m is None:print('DRAG STRIP none in this scene',flush=True);return
 K=dict((k,float(v)) for k,v in re.findall(r'(\w+):(-?[\d.]+)',re.search(r'STRIP=\{([^}]+)\}',open(base+'/track-strip.js').read()).group(1)))
 CX,S0,RACE,HALF=K['x'],K['start'],K['race'],K['wide']/2;MID=HALF/2;LANE=10*.3048;IN,OUT=MID-LANE,MID+LANE;CUT=10*.3048;TRACK=.84
 # The sheets of the walk go: the water boxes whole, and the laid rubber as far as the concrete runs.
 gone=[0,0]
 for o in b.data.objects:
  if o.type!='MESH':continue
  slots=[k.name if k else '' for k in o.data.materials]
  if not any(n.startswith(('Water box','Laid rubber')) for n in slots):continue
  me=o.data;V=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',V);M=np.array(o.matrix_world);V=V.reshape(-1,3)@M[:3,:3].T+M[:3,3]
  on=(V[:,1]+S0)<RACE+.5;bm=bmesh.new();bm.from_mesh(me);out=[]
  for f in bm.faces:
   n=slots[f.material_index] if f.material_index<len(slots) else ''
   if n.startswith('Water box'):out.append(f);gone[0]+=1
   elif n.startswith('Laid rubber') and all(on[v.index] for v in f.verts):out.append(f);gone[1]+=1
  bmesh.ops.delete(bm,geom=out,context='FACES');bm.to_mesh(me);bm.free()
 g=Nodes(m);P=g.spot
 def cells(scale,feature,at=None):
  n=g.node('TexVoronoi',feature=feature,voronoi_dimensions='2D');g.put(n,'Scale',scale);g.L.new(at if at is not None else P,n.inputs['Vector']);return n
 def fog(scale,detail=2.,rough=.5,shift=(0,0,0),at=None):
  n=g.node('TexNoise',noise_dimensions='2D');g.put(n,'Scale',scale);g.put(n,'Detail',detail);g.put(n,'Roughness',rough);g.L.new(g.vec('ADD',at if at is not None else P,shift),n.inputs['Vector']);return n.outputs[0]
 def xy(x,y):
  n=g.node('CombineXYZ');g.put(n,0,x);g.put(n,1,y);return n.outputs[0]
 def times(*v):
  out=v[0]
  for x in v[1:]:out=g.math('MULTIPLY',out,x)
  return out
 mul=lambda v,k:g.math('MULTIPLY',v,k)
 less=lambda mark,share:g.math('SUBTRACT',1.,g.math('MULTIPLY',mark,share))
 sway=lambda value,by:g.math('MULTIPLY',g.math('SUBTRACT',value,.5),by)
 off=lambda value,at:g.math('ABSOLUTE',g.math('SUBTRACT',value,at))
 plus=lambda a_,c:c if a_ is None else g.math('ADD',a_,c)
 # On the plan, in metres: a is east of the centre line, d down the strip from the start line (behind it is negative).
 sp=g.node('SeparateXYZ');g.L.new(P,sp.inputs[0]);a=g.math('SUBTRACT',sp.outputs[0],CX);d=g.math('ADD',sp.outputs[1],S0);side=g.math('ABSOLUTE',a)
 # The pours: two lanes, and the median and the shoulders cast against them. A formed edge wavers a few millimetres.
 sidew=g.math('ADD',side,sway(fog(.7,2.,.6,(4,1,7)),.005))
 lane=g.math('MULTIPLY',g.math('GREATER_THAN',sidew,IN),g.math('LESS_THAN',sidew,OUT));apron=g.math('SUBTRACT',1.,lane)
 edge=g.math('MINIMUM',off(sidew,IN),off(sidew,OUT));seal=g.span(edge,.0036,.0056,1.,0.,True)
 slabf=g.math('DIVIDE',d,CUT);part=g.math('FRACT',slabf);cutd=mul(g.math('MINIMUM',part,g.math('SUBTRACT',1.,part)),CUT)
 cut=g.math('MULTIPLY',g.span(cutd,.0022,.0036,1.,0.,True),apron)
 zid=g.math('MULTIPLY',g.math('GREATER_THAN',sidew,OUT),g.math('ADD',1.,mul(g.math('GREATER_THAN',a,0.),2.)))
 each=g.math('FRACT',mul(g.math('SINE',g.math('ADD',mul(g.math('FLOOR',slabf),12.9898),mul(zid,78.233))),43758.5453))
 pour=g.math('ADD',mul(lane,g.math('SUBTRACT',1.,mul(g.math('GREATER_THAN',a,0.),.02))),mul(apron,g.math('ADD',.9,mul(each,.07))))
 broom=g.span(fog(1.,2.,.6,at=xy(mul(a,5.),mul(d,300.))),.3,.7,.93,1.07,True);broom=g.math('ADD',1.,mul(apron,g.math('SUBTRACT',broom,1.)))
 dirt=times(g.span(g.math('MINIMUM',edge,g.math('ADD',cutd,mul(lane,9.))),.004,.05,1.,0.,True),g.span(fog(1.3,2.,.6,(2,9,4)),.3,.62,.2,1.,True))
 # Sand at the surface: a grain a tone apart from the next, one in fourteen dark, one in thirty pale. The shot leaves
 # more of it bare in the lanes than the broom does beside them.
 gr=g.node('SeparateXYZ');g.L.new(cells(GRAIN,'F1').outputs['Color'],gr.inputs[0]);r1,r2,r3=gr.outputs[0],gr.outputs[1],gr.outputs[2]
 grain=g.math('ADD',mul(g.span(r1,0.,1.,.88,1.12),less(g.span(r2,.93,.95,0.,1.),.4)),mul(g.span(r2,.05,.03,0.,1.),.2))
 grain=g.math('ADD',1.,mul(g.math('SUBTRACT',grain,1.),g.math('ADD',.45,mul(lane,.55))))
 # Tight cracks across a lane that has no joint: the steel in it holds them shut. They wander and show in stretches.
 wander=xy(g.math('ADD',mul(a,.045),7.),g.math('ADD',mul(d,.62),g.math('ADD',sway(fog(.5,2.,.5,(3,3,1)),.09),sway(fog(7.,1.,.5,(6,2,8)),.012))))
 crack=times(g.span(cells(1.,'DISTANCE_TO_EDGE',wander).outputs['Distance'],.0004,.001,1.,0.,True),g.span(fog(.3,1.,.5,(4,4,6)),.42,.56,0.,1.,True),lane)
 # Rubber. Fine lines along the strip, streaks a hand wide, and a mark that begins and ends line by line.
 aw=g.math('ADD',a,sway(fog(1.,0.,.5,at=xy(mul(d,.2),5.)),.05))
 comb=g.span(fog(1.,2.,.6,at=xy(mul(aw,52.),mul(d,.16))),.3,.7,0.,1.,True);wide=fog(1.,1.,.5,at=xy(mul(aw,7.),mul(d,.04)))
 ragged=sway(fog(1.,1.,.5,at=xy(mul(a,34.),mul(d,.09))),2.6);dr=g.math('ADD',d,ragged)
 o=off(off(side,MID),TRACK);band=g.span(g.math('ADD',o,sway(wide,.14)),.2,.52,1.,0.,True)
 along=g.math('MULTIPLY',g.span(dr,-15.9,-13.4,0.,1.,True),g.math('MINIMUM',g.span(d,-3.6,-2.2,.78,1.,True),g.span(d,18.,RACE,1.,.5)))
 cover=g.span(times(band,along,g.span(comb,0.,1.,.8,1.2)),.3,.95,0.,1.,True)
 # Single burnouts: each car stood a little to one side in the water, had its own width and its own tires, and rolled out
 # spinning for 5 to 14 m. Where its tires left the water they are wet for a few metres more.
 rnd=random.Random(660);fresh=wet=None
 for s_ in (-1,1):
  for i in range(6):
   aside=rnd.uniform(-.34,.34);gauge=rnd.uniform(1.46,1.9)/2;tire=rnd.uniform(.13,.21);much=rnd.uniform(.45,1.);d0=rnd.uniform(-17.6,-15.2);far=rnd.uniform(5.,14.);damp_=rnd.uniform(2.5,6.)
   e=g.math('SUBTRACT',d,d0);squirm=g.math('MULTIPLY',sway(fog(1.,0.,.5,at=xy(mul(d,.16),7.3*i+31.*s_)),.3),g.span(e,0.,6.,0.,1.))
   w=off(g.math('ABSOLUTE',g.math('SUBTRACT',g.math('SUBTRACT',a,s_*MID+aside),squirm)),gauge)
   go=times(g.span(g.math('ADD',e,mul(ragged,.35)),1.2,2.4,0.,1.,True),g.span(e,far*.45,far,1.,0.,True),much)
   fresh=plus(fresh,g.math('MULTIPLY',go,g.span(w,tire-.035,tire+.02,1.,0.,True)))
   wet=plus(wet,times(g.span(w,tire-.02,tire+.05,1.,0.,True),g.span(e,.3,damp_,1.,0.,True),g.span(g.math('ADD',e,mul(ragged,.3)),-.6,.2,0.,1.,True)))
 fresh=g.math('MINIMUM',mul(fresh,g.span(comb,0.,1.,.55,1.)),1.);rubber=g.math('MINIMUM',g.math('ADD',cover,mul(fresh,.85)),1.)
 # Bald spots where the rear tires stand at the line, and chunks pulled off further on.
 back=g.math('ADD',2.75,sway(fog(1.,0.,.5,at=xy(mul(a,.5),3.)),1.))
 q=g.math('SQRT',g.math('ADD',g.math('POWER',g.math('DIVIDE',o,.13),2.),g.math('POWER',g.math('DIVIDE',g.math('ADD',d,back),.36),2.)))
 bald=g.math('MULTIPLY',g.span(g.math('ADD',q,g.math('ADD',sway(fog(1.,2.,.6,at=xy(mul(a,34.),mul(d,3.5))),1.5),sway(fog(11.,2.,.6,(2,4,6)),.5))),.5,.64,1.,0.,True),g.span(fog(3.,2.,.6,(8,1,4)),.34,.5,.4,1.,True))
 chunk=times(g.span(fog(16.,2.,.6,(7,3,9)),.66,.7,0.,1.,True),g.span(fog(.8,1.,.5,(4,9,1)),.55,.68,0.,1.,True),g.span(d,-4.,-1.,0.,1.),g.span(d,24.,40.,1.,0.))
 rubber=g.math('MULTIPLY',rubber,less(g.math('MAXIMUM',bald,chunk),.5))
 # Crumbs of rubber thrown off the tires lie beside the bands, in patches.
 bit=cells(85.,'F1');pick=g.node('SeparateXYZ');g.L.new(bit.outputs['Color'],pick.inputs[0])
 size=g.span(pick.outputs[1],0.,1.,.08,.24)
 crumb=times(g.span(bit.outputs['Distance'],size,g.math('ADD',size,.12),1.,0.,True),g.span(pick.outputs[0],.972,.98,0.,1.),g.span(o,.25,.5,0.,1.),g.span(o,1.6,.9,0.,1.),g.span(d,-16.,-14.,0.,1.),g.span(d,30.,50.,1.,0.),g.span(fog(.9,1.,.5,(5,5,8)),.3,.6,.15,1.,True))
 # Where engines drip while the cars wait and stage: between the two bands, from the box to a little past the line.
 oil=times(g.span(off(side,MID),.1,.5,1.,0.,True),g.span(fog(9.,2.,.65,(3,8,6)),.6,.74,0.,1.,True),g.span(fog(.35,1.,.5,(1,1,9)),.35,.6,.2,1.,True),g.span(d,-22.,-19.,0.,1.),g.span(d,4.,8.,1.,0.))
 # The water box: 4.4 m wide in the middle of each lane, 15 to 20 m behind the line, with a rim that is never straight.
 inbox=g.math('MINIMUM',g.math('SUBTRACT',2.2,off(side,MID)),g.math('MINIMUM',g.math('ADD',d,20.),g.math('SUBTRACT',-15.,d)))
 inw=g.math('ADD',inbox,g.math('ADD',sway(fog(.42,2.,.6,(8,2,5)),1.2),sway(fog(4.,2.,.6,(1,7,3)),.14)))
 damp=g.span(inw,-.3,.05,0.,1.,True);pool=g.math('MULTIPLY',g.span(inw,.1,.45,0.,1.,True),g.span(fog(.8,2.,.6,(6,6,2)),.2,.34,0.,1.,True))
 damp=g.math('MINIMUM',g.math('ADD',damp,mul(g.math('MINIMUM',wet,1.),.8)),1.)
 # Colour: concrete in soft patches and long faint streaks, the pours a shade apart, then what lies on it.
 wash=times(g.span(off(side,MID),1.5,2.8,1.,0.,True),g.span(dr,-17.,-13.,0.,1.,True),g.span(fog(.6,2.,.6,(3,1,8)),.3,.7,.55,1.,True))
 tone=times(less(wash,.2),g.span(fog(.09,2.,.6),.3,.7,.9,1.1),g.span(fog(1.4,2.,.6,(5,1,0)),.3,.7,.93,1.07),g.span(fog(26.,1.,.5,(1,6,3)),.3,.7,.965,1.035),g.span(fog(1.,2.,.55,at=xy(mul(a,28.),mul(d,.045))),.3,.7,.965,1.035,True))
 col=g.vec('SCALE',PAD,scale=times(tone,pour,broom,grain,less(oil,.42),less(dirt,.16),less(crack,.3),less(cut,.75)))
 col=g.mix(seal,col,(.034,.034,.037,1));col=g.mix(rubber,col,g.vec('SCALE',(.016,.016,.018),scale=g.span(wide,.3,.7,.8,1.25)))
 col=g.mix(mul(crumb,.85),col,(.012,.012,.013,1));col=g.vec('SCALE',col,scale=less(damp,.62))
 # Shine: the peened concrete is matt, rubber fills it and is smoother, more so where the line is sprayed and dragged,
 # damp concrete is smoother still, and standing water is a film over all of it.
 rough=g.math('ADD',mul(g.span(r3,0.,1.,.8,.92),g.math('SUBTRACT',1.,rubber)),mul(rubber,g.math('SUBTRACT',g.span(wide,.3,.7,.66,.82),mul(g.span(d,-3.6,-2.2,0.,1.,True),.2))))
 rough=g.math('MAXIMUM',g.math('SUBTRACT',g.math('SUBTRACT',rough,mul(oil,.2)),mul(damp,.32)),.12)
 height=g.math('ADD',g.math('ADD',mul(r1,g.math('MULTIPLY',less(rubber,.8),.0003)),times(comb,rubber,.00025)),g.math('SUBTRACT',mul(crumb,.002),g.math('ADD',mul(g.math('MAXIMUM',seal,cut),.004),mul(crack,.0006))))
 g.set(Base_Color=col,Roughness=rough,Normal=g.bump(height,1.,1.),Coat_Weight=pool,Coat_Roughness=.03,Coat_IOR=1.33)
 print('DRAG STRIP two lanes of %.2f m without a joint, median %.2f m and shoulders %.2f m sawn every %.2f m, sand of %.1f mm, rubber from 12 burnouts, 2 water boxes (%d faces of water and %d of laid rubber taken out)'%(2*LANE,2*IN,HALF-OUT,CUT,1000./GRAIN,gone[0],gone[1]),flush=True)

def real_wall():
 # The guard walls of the drag strip (Strip wall; at the stop `strip` the east one runs 5.8 m to the right of the
 # visitor and ends half a step behind them). Out of the walk each length is a box with knife edges that hangs 2 cm
 # above the ground, and all of them wear the same small picture, 512 x 128 dots, so the same streaks and the same
 # ruled dashes come round every 4 m. Here the wall is cast the way the FIA's Specifications of Concrete Walls for
 # Drag Racing Strips (V1.0, April 2022) ask: 200 mm thick (5.b), 760 mm above the track and 990 mm past the finish
 # (4.a), a smooth vertical face "such as is obtained by casting the concrete in suitable plywood, metal sheet or
 # plastic forms" (4.b), joints about 20 mm wide (4.c). The walk has those measures already, and its lengths of 4 m.
 #   shape    each length keeps its place and size, goes 5 cm into the ground and has its two top edges broken by a
 #            3/4 in chamfer strip; no two lengths stand to the same hair (1.5 mm out or in, 2 mm up or down), and a
 #            dark filler board sits a little back in every joint
 #   forms    plywood sheets 8 ft long leave a fine ridge and a tone of their own, each pour is a shade apart, form
 #            ties every 2 ft leave two rows of cone holes, and air has left blow holes
 #   weather  dirt runs down from the top edge in thin streaks of every length, the top is floated by hand and
 #            darker, a hair crack stands in about every second length with a damp line beside it
 #   use      rubber dust and dirt lie against the foot on the track side, burnout smoke has greyed the wall beside
 #            the water box and the line and thrown crumbs of rubber at it, tires have rubbed black smears along it
 #            in a few places and metal has left pale scrapes; soil has splashed up the back from the lawn
 # The lamp bases and plinths that share the walk's material keep it. WITHOUT=stripwall leaves the boxes, to compare.
 if 'stripwall' in os.getenv('WITHOUT',''):return
 m=next((m for m in b.data.materials if m.name.startswith('Strip wall') and m.use_nodes),None)
 if m is None:print('STRIP WALL none in this scene',flush=True);return
 K=dict((k,float(v)) for k,v in re.findall(r'(\w+):(-?[\d.]+)',re.search(r'STRIP=\{([^}]+)\}',open(base+'/track-strip.js').read()).group(1)))
 CX,S0,HALF=K['x'],K['start'],K['wide']/2;in_=25.4e-3;C,SINK,SHEET,TIE,TIE0,ROW=.75*in_,.05,96*in_,24*in_,12*in_,(.17,.59)
 blocks=[];gone=0
 for o in list(b.data.objects):
  if o.type!='MESH' or m.name not in [k.name for k in o.data.materials if k]:continue
  out=set()
  for lo,hi,faces in parts_of(o):
   e=hi-lo
   if abs(e[0]-.2)<.004 and abs(e[1]-3.98)<.01 and .7<e[2]<1.05:blocks.append((lo,hi));out.update(int(i) for i in faces)
  if out:
   bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in out],context='FACES');bm.to_mesh(o.data);bm.free();gone+=len(out)
 if not blocks:print('STRIP WALL no lengths found: the walls in track-strip.js have changed, so they stay as the walk draws them',flush=True);return
 blocks.sort(key=lambda q:(round(float(q[0][0]),2),float(q[0][1])));rnd=np.random.default_rng(76);V=[];J=[];last=None;joints=0
 quad=lambda bag,*p:bag.extend(p)
 for lo,hi in blocks:
  dx,dz=rnd.uniform(-.0015,.0015),rnd.uniform(-.002,.002);x0,x1,y0,y1,zb,zt=float(lo[0])+dx,float(hi[0])+dx,float(lo[1]),float(hi[1]),float(lo[2])-SINK,float(hi[2])+dz
  sec=[(x0,zb),(x0,zt-C),(x0+C,zt),(x1-C,zt),(x1,zt-C),(x1,zb)];A=[(x,y0,z) for x,z in sec];B=[(x,y1,z) for x,z in sec]
  for i in range(5):quad(V,A[i],A[i+1],B[i+1],B[i])
  quad(V,A[5],A[4],A[1],A[0]);quad(V,A[4],A[3],A[2],A[1]);quad(V,B[0],B[1],B[4],B[5]);quad(V,B[1],B[2],B[3],B[4])
  if last and abs(last[0]-float(lo[0]))<.005 and .004<y0-last[2]<.06:
   # The joint: a filler board the width of the gap, 6 mm back from both faces and a centimetre under the lower top.
   ya,yb,xa,xb,zf=last[2],y0,max(x0,last[3])+.006,min(x1,last[4])-.006,min(zt,last[5])-C-.01;joints+=1
   quad(J,(xa,ya,zb),(xa,ya,zf),(xa,yb,zf),(xa,yb,zb));quad(J,(xa,ya,zf),(xb,ya,zf),(xb,yb,zf),(xa,yb,zf));quad(J,(xb,ya,zf),(xb,ya,zb),(xb,yb,zb),(xb,yb,zf))
  last=(float(lo[0]),y0,y1,x0,x1,zt)
 cast=m.copy();cast.name='Strip wall cast';board=m.copy();board.name='Strip wall joint'
 for bag,mat,name in ((V,cast,'Strip wall cast'),(J,board,'Strip wall joints')):
  if bag:stand(mesh_of(name,np.array(bag,float),np.arange(len(bag)).reshape(-1,4)),mat)
 g=Nodes(board)
 for l in list(g.bs.inputs['Base Color'].links):g.L.remove(l)
 g.set(Base_Color=(.04,.034,.028,1),Roughness=.95)
 # Where the pad lies beside the wall, and where the first length begins.
 main=[q for q in blocks if abs(abs(float(q[0][0])+.1-CX)-HALF-.1)<.05];first=min(main or blocks,key=lambda q:float(q[0][1]))
 b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get();hit,loc,*_=s.ray_cast(dep,Vector((CX+HALF-.5,float(first[0][1])+2.,2.)),Vector((0,0,-1)))
 FOOT=float(loc.z) if hit and 0.<=loc.z<.2 else .03;PITCH=float(first[1][1]-first[0][1])+.02;RUN0=float(first[0][1])+S0-.01;TOPH=float(first[1][2])-FOOT
 g=Nodes(cast);P=g.spot
 def xy(x,y):
  n=g.node('CombineXYZ');g.put(n,0,x);g.put(n,1,y);return n.outputs[0]
 def fog(x,y,detail=2.,rough=.55):
  n=g.node('TexNoise',noise_dimensions='2D');g.put(n,'Scale',1.);g.put(n,'Detail',detail);g.put(n,'Roughness',rough);g.L.new(xy(x,y),n.inputs['Vector']);return n.outputs[0]
 def rand(x,y):
  n=g.node('TexWhiteNoise',noise_dimensions='2D');g.L.new(xy(x,y),n.inputs['Vector']);return n.outputs['Value']
 def times(*v):
  out=v[0]
  for x in v[1:]:out=g.math('MULTIPLY',out,x)
  return out
 mul=lambda v,k:g.math('MULTIPLY',v,k)
 less=lambda mark,share:g.math('SUBTRACT',1.,g.math('MULTIPLY',mark,share))
 sway=lambda value,by:g.math('MULTIPLY',g.math('SUBTRACT',value,.5),by)
 off=lambda value,at:g.math('ABSOLUTE',g.math('SUBTRACT',value,at))
 # On the wall, in metres: d down the strip from the start line, h above the pad, w from the south end of a length.
 sp=g.node('SeparateXYZ');g.L.new(P,sp.inputs[0]);nn=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],nn.inputs[0])
 a=g.math('SUBTRACT',sp.outputs[0],CX);sgn=g.math('SIGN',a);d=g.math('ADD',sp.outputs[1],S0);h=g.math('SUBTRACT',sp.outputs[2],FOOT);out_=g.math('MULTIPLY',nn.outputs[0],sgn)
 topf=g.math('GREATER_THAN',nn.outputs[2],.9);wallf=g.math('LESS_THAN',nn.outputs[2],.3)
 inner=g.math('MULTIPLY',wallf,g.math('LESS_THAN',out_,-.5));outer=g.math('MULTIPLY',wallf,g.math('GREATER_THAN',out_,.5));longf=g.math('ADD',inner,outer)
 u=g.math('DIVIDE',g.math('SUBTRACT',d,RUN0),PITCH);blk=g.math('FLOOR',u);w=g.math('SUBTRACT',mul(g.math('FRACT',u),PITCH),.01);dn=g.math('SUBTRACT',TOPH,h)
 # The pours and the sheets of the form.
 pour=g.span(rand(blk,sgn),0.,1.,.93,1.07);sheet=g.math('GREATER_THAN',w,SHEET)
 ply=g.span(rand(g.math('ADD',mul(blk,2.),sheet),g.math('ADD',sgn,mul(outer,5.))),0.,1.,.96,1.04);fin=g.math('MULTIPLY',g.span(off(w,SHEET),.0015,.0045,1.,0.,True),longf)
 # Form ties: two rows of cone holes, 25 mm across, and a thin run of dirt under each hole of the upper row.
 dw=mul(g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('ADD',g.math('DIVIDE',g.math('SUBTRACT',w,TIE0),TIE),.5)),.5)),TIE)
 r=g.math('SQRT',g.math('ADD',g.math('POWER',dw,2.),g.math('POWER',g.math('MINIMUM',off(h,ROW[0]),off(h,ROW[1])),2.)));hole=g.math('MULTIPLY',g.span(r,.0105,.0135,1.,0.,True),longf)
 t=g.math('SUBTRACT',ROW[1],h);run=times(g.span(dw,.004,.014,1.,0.,True),g.span(t,0.,.02,0.,1.),g.span(t,.05,.3,1.,0.,True),g.span(fog(mul(d,3.),7.),.4,.6,0.,1.,True),longf)
 # Blow holes, where air stayed against the form.
 vo=g.node('TexVoronoi',feature='F1',voronoi_dimensions='3D');g.put(vo,'Scale',55.);g.L.new(P,vo.inputs['Vector']);vp=g.node('SeparateXYZ');g.L.new(vo.outputs['Color'],vp.inputs[0])
 ps=g.span(vp.outputs[1],0.,1.,.04,.2);pit=times(g.span(vo.outputs['Distance'],ps,g.math('ADD',ps,.05),1.,0.,True),g.span(vp.outputs[0],.88,.9,0.,1.),wallf)
 # Rain takes the dirt of the top down the face, further in some places than in others.
 reach=g.span(fog(mul(d,5.),3.),.25,.75,.08,.62,True);thin=g.math('MAXIMUM',g.span(fog(mul(d,44.),mul(h,1.3),2.,.6),.52,.68,0.,1.,True),g.span(fog(mul(d,17.),mul(h,.8),1.,.5),.56,.7,0.,.8,True))
 streak=times(thin,g.span(dn,0.,reach,1.,0.,True),g.span(fog(mul(d,.45),5.),.36,.64,.5,1.,True),longf)   # in stretches: water leaves the top where it lies lowest
 wash=times(g.span(dn,0.,.1,1.,0.,True),g.span(fog(mul(d,.9),1.),.3,.7,.3,1.,True),longf)
 # Against the foot: rubber dust and dirt on the track side, soil off the lawn on the back.
 lift=g.math('ADD',sway(fog(mul(d,2.3),11.,2.,.6),.1),sway(fog(mul(d,19.),4.,2.,.6),.03));low=g.math('ADD',h,lift);grime=g.math('MULTIPLY',g.math('MAXIMUM',g.span(low,.01,.15,.8,0.,True),g.span(g.math('ADD',h,mul(lift,.2)),.006,.03,1.,0.,True)),inner);splash=g.math('MULTIPLY',g.span(low,0.,.24,1.,0.,True),outer)
 jd=g.math('MINIMUM',w,g.math('SUBTRACT',PITCH-.02,w));leak=times(g.span(g.math('ADD',jd,sway(fog(mul(h,9.),mul(blk,1.7)),.05)),0.,.07,1.,0.,True),g.span(h,.1,.75,1.,.25),g.span(fog(mul(h,3.),mul(blk,5.3)),.3,.6,.2,1.,True),longf)
 # Burnouts: smoke greys the wall beside the water box and the line, and crumbs of rubber stick to it.
 haze=times(g.span(d,-24.,-15.,0.,1.,True),g.span(d,6.,40.,1.,0.,True),inner,g.span(h,0.,.7,1.,.35),g.span(fog(mul(d,.7),mul(h,2.)),.3,.7,.4,1.,True))
 bit=g.node('TexVoronoi',feature='F1',voronoi_dimensions='2D');g.put(bit,'Scale',28.);g.L.new(xy(d,h),bit.inputs['Vector']);pk=g.node('SeparateXYZ');g.L.new(bit.outputs['Color'],pk.inputs[0])
 size=g.span(pk.outputs[1],0.,1.,.04,.15);fleck=times(g.span(bit.outputs['Distance'],size,g.math('ADD',size,.06),1.,0.,True),g.span(pk.outputs[0],.88,.9,0.,1.),haze)
 # A tire rubbed along the wall leaves a black smear that wanders, in fine lines; metal leaves a pale scrape.
 hs=g.math('ADD',h,sway(fog(mul(d,.5),2.),.06));some=g.span(fog(mul(d,.06),9.),.5,.62,0.,1.,True);band=g.math('MULTIPLY',g.span(h,.1,.22,0.,1.,True),g.span(h,.5,.66,1.,0.,True))
 scuff=times(g.span(fog(mul(d,.32),mul(hs,8.5),1.,.5),.66,.73,0.,1.,True),g.span(fog(mul(d,1.7),mul(h,150.),1.,.5),.3,.7,.45,1.,True),some,band,inner)
 scrape=times(g.span(fog(mul(d,.45),mul(hs,70.),0.,.5),.71,.75,0.,1.,True),some,band,inner)
 # A hair crack from top to foot in about every second length, with a damp line beside it.
 wc=g.math('ADD',1.1,mul(rand(blk,g.math('ADD',sgn,3.)),1.9));has=g.math('GREATER_THAN',rand(blk,g.math('ADD',sgn,7.)),.55)
 cd=off(g.math('ADD',w,g.math('ADD',sway(fog(mul(h,7.),mul(blk,3.1)),.05),sway(fog(mul(h,60.),blk),.006))),wc)
 crack=times(g.span(cd,.0006,.0018,1.,0.,True),has,longf);damp=times(g.span(cd,0.,.02,1.,0.,True),has,longf,g.span(fog(mul(h,5.),blk),.3,.7,.3,1.,True))
 # Colour: concrete in soft clouds, pour by pour and sheet by sheet, the weathered top, then what lies on it.
 tone=times(pour,ply,g.span(g.noise(.6,3.,.55),.3,.7,.93,1.07),g.span(g.noise(9.,2.,.6,(4,1,8)),.3,.7,.955,1.045),g.span(g.noise(2.4,3.,.6,(6,2,3)),.3,.7,.95,1.05),g.span(g.noise(150.,2.,.6,(2,2,5)),.3,.7,.96,1.04))
 tone=g.math('MULTIPLY',tone,g.math('ADD',1.,mul(topf,g.math('SUBTRACT',g.span(g.noise(2.2,3.,.6,(7,7,1)),.3,.7,.72,.98,True),1.))))
 col=g.vec('SCALE',WALL,scale=times(tone,less(streak,.3),less(wash,.12),less(run,.14),less(leak,.16),less(fin,.1),less(pit,.55),less(hole,.7),less(damp,.12),less(crack,.5),less(haze,.2),g.math('ADD',1.,mul(scrape,.3))))
 col=g.mix(mul(grime,.72),col,(.06,.058,.055,1));col=g.mix(mul(splash,.5),col,(.13,.10,.06,1));col=g.mix(mul(scuff,.85),col,(.016,.016,.018,1));col=g.mix(mul(fleck,.6),col,(.02,.02,.021,1))
 rough=g.math('SUBTRACT',g.math('ADD',g.span(g.noise(1.3,2.,.5,(1,5,2)),.3,.7,.72,.86),g.math('ADD',mul(topf,.08),mul(grime,.06))),mul(scuff,.2))
 height=g.math('SUBTRACT',g.math('ADD',mul(fin,.0012),mul(g.noise(420.,2.,.6,(3,3,3)),.00025)),g.math('ADD',g.math('ADD',mul(pit,.003),mul(hole,.006)),mul(crack,.001)))
 g.set(Base_Color=col,Roughness=rough,Normal=g.bump(height,1.,1.))
 print('STRIP WALL %d lengths of %.2f m cast again with a %.0f mm chamfer, %d joints filled, pad at %.3f m, first length from %.2f m (%d faces of the boxes taken out)'%(len(blocks),PITCH-.02,C*1000,joints,FOOT,RUN0,gone),flush=True)
POOL_LIP=None   # how high the tile of the pool's walls goes: real_coping sets it, to the mortar under its stones, and real_pool reads it
def real_coping():
 # The stone edge round the pool, 3.7 m in front of a visitor at `pool` and below the eye. The walk stands 52 plain
 # blocks on the deck for it (pavilion.js): each 24 cm high and 40 cm wide, knife sharp, one flat ivory from the
 # deck to the top, with an open slit between two of them, and a bar of blue light stuck on their inner face. So
 # the pool read as a tank with toy bricks round it. Here it is built as a pool is built, at the walk's place and to
 # the walk's height:
 #   coping   precast concrete coping stones on a bed of mortar (Stepstone, Square Modular Pool Coping: straights of
 #            16 x 24 x 2 1/2 in and corners of 16 x 16 x 2 1/2 in, "4,000 PSI Hardrock Concrete", "Stippled or
 #            Sandblast", "All sizes are nominal"). They hang 1 in over the water (Belgard: "a consistent 1-inch
 #            overhang"), level, with 1/2 in of mortar between two stones and under them (Unilock, How to install
 #            pool coping: "1/2\" mortar joint or butt joint", "accommodate 1/2\" (12mm) mortar between it and the
 #            coping"). A side is laid from full stones, with the cut ones a mason needs to close it. No two stones
 #            lie to the same hair
 #   riser    the low wall under the stones, toward the deck, faced with the same maker's riser tile (6 x 12 x 1 in),
 #            1/4 in of grout between two tiles, 3/4 in back from the edge of the stones, its foot behind the boards
 #   tile     the tile of the basin runs up to the mortar under the stones, so a band of it shows over the water
 #   light    the walk's line of blue light as a slim strip tucked up under the nose of the stones
 # Wear and weather are colour, shine and relief in the skin: every stone a shade apart, sand and small stones at
 # the sandblasted surface, clouds from the mould, dirt beside each joint and in a streak down the faces under it,
 # damp patches along the nose where water was splashed, small chips along the arrises, dust at the foot of the
 # riser. The 3/16 in of the eased arris, the 3/4 in, the cut stones, the joint of the riser tiles and every mark
 # are this lane's: no sheet gives them. A kerb that is not as the walk has it stays the walk's, and the run says
 # so. WITHOUT=coping leaves the walk's blocks, to compare.
 global POOL_LIP
 if 'coping' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;Z=np.array((0.,0.,1.))
 def world(o):
  me=o.data;k=len(me.vertices);co=np.empty(k*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);return co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 named=lambda o,n_:o.type=='MESH' and len(o.data.materials)>0 and o.data.materials[0] is not None and o.data.materials[0].name.startswith(n_)
 water=next((o for o in b.data.objects if named(o,'Pool water')),None)
 if not water:return
 w=world(water);x0,y0,lo=w.min(0);x1,y1,hi=w.max(0);cx,cy,level=(x0+x1)/2,(y0+y1)/2,(lo+hi)/2;A,B_=(x1-x0)/2,(y1-y0)/2
 kerb=None;line=None
 for o in b.data.objects:
  if not (named(o,'Finish') or named(o,'LED')):continue
  w=world(o)
  if len(w)<24:continue
  d=np.maximum(np.abs(w[:,0]-cx)-A,np.abs(w[:,1]-cy)-B_)
  if named(o,'LED'):
   if d.min()>-.06 and d.max()<.05 and abs(w[:,2].mean()-level)<.15:line=o
   continue
  ok=(d>-.05)&(d<.6)&(w[:,2]>level-.2)&(w[:,2]<level+.25)
  if ok.sum()>=24*40 and (kerb is None or ok.sum()>kerb[1].sum()):kerb=(o,ok,w)
 WC,MOD,TC,J,OV,BED,EASE=16*in_,24*in_,2.5*in_,.5*in_,1*in_,.5*in_,.1875*in_;RT,RL,RH,RJ,SET=1*in_,12*in_,6*in_,.25*in_,.75*in_
 ai,bi=A-OV,B_-OV;ao,bo=ai+WC,bi+WC
 if kerb:
  o,ok,w=kerb;TOP=float(w[ok,2].max());FOOT=float(w[ok,2].min());OX=float(np.abs(w[ok,0]-cx).max());OY=float(np.abs(w[ok,1]-cy).max());U=TOP-TC;LIP=U-BED
 if not kerb or not (abs(ao-OX)<.06 and abs(bo-OY)<.06 and LIP>level+.015 and FOOT<LIP-RH+.02):
  print('POOL COPING not built: the kerb round the pool in pavilion.js %s, so it stays as the walk draws it'%('was not found' if not kerb else 'has changed (%.3f %.3f | %.3f %.3f | %.3f %.3f)'%(FOOT,TOP,OX,OY,ao,bo)),flush=True);return
 # The deck beside the kerb: the top of the boards.
 b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get();DK=[]
 for px,py in ((cx,cy-OY-.06),(cx,cy+OY+.06),(cx-OX-.06,cy),(cx+OX+.06,cy)):
  hit,loc,*_=s.ray_cast(dep,Vector((px,py,TOP+.3)),Vector((0,0,-1)))
  if hit and FOOT-.05<loc.z<TOP-.05:DK.append(float(loc.z))
 DECK=float(np.median(DK)) if DK else FOOT+.025
 rnd=np.random.default_rng(47);V=[];F=[];P=[];E=[];NO=[];n=0;VG=[];FG=[];VL=[];FL=[]
 def section(w_,z0,z1,r):
  # A stone cut across: (metres from its front edge, height), every arris eased to r.
  out=[]
  for uc,zc,q0 in ((r,z0+r,math.pi),(w_-r,z0+r,1.5*math.pi),(w_-r,z1-r,0.),(r,z1-r,.5*math.pi)):out+=[(uc+r*math.cos(q0+q),zc+r*math.sin(q0+q)) for q in np.linspace(0,math.pi/2,4)]
  return np.array(out)
 at=lambda p0,t,nn,s_,u:(p0[0]+s_*t[0]+u*nn[0],p0[1]+s_*t[1]+u*nn[1])
 def piece(p0,t,nn,L,sec,tag,wet=None):
  # One stone or tile: its section from one end to the other. Each point knows how far it is from the nearer end
  # (Edge) and from the front edge (Nose), for the dirt at the joints and the damp at the water.
  nonlocal n
  m=len(sec);t_=np.array((t[0],t[1],0.));n_=np.array((nn[0],nn[1],0.));q0=np.array((p0[0],p0[1],0.))
  for s_,e in ((0.,0.),(L/2,L/2),(L,0.)):V.append(q0+s_*t_+sec[:,0:1]*n_+sec[:,1:2]*Z);E.extend([e]*m);NO.extend(sec[:,0].tolist() if wet is None else [wet]*m)
  for i in range(2):
   for p in range(m):q=(p+1)%m;F.append((n+i*m+p,n+(i+1)*m+p,n+(i+1)*m+q,n+i*m+q));P.append(tag)
  F.append(tuple(n+p for p in range(m)));F.append(tuple(n+2*m+p for p in reversed(range(m))));P.extend((tag,tag));n+=3*m
 def block_(c1,c2,z0,z1,V_=None,F_=None):
  V_=VG if V_ is None else V_;F_=FG if F_ is None else F_
  xa,xb=sorted((c1[0],c2[0]));ya,yb=sorted((c1[1],c2[1]));k=8*len(V_)
  V_.append(np.array([(xa,ya,z0),(xb,ya,z0),(xb,yb,z0),(xa,yb,z0),(xa,ya,z1),(xb,ya,z1),(xb,yb,z1),(xa,yb,z1)]));F_.extend(tuple(k+i for i in f) for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
 def run(S):
  # Full stones from one end and the cut ones that close the side: one, or two halves where one would be a sliver.
  k=int((S-J)//MOD);rem=S-J-k*MOD
  if rem<.004:return [MOD-J+rem/max(k,1)]*k
  if rem-J>=.25:return [MOD-J]*k+[rem-J]
  return [(rem+MOD)/2-J]+[MOD-J]*(k-1)+[(rem+MOD)/2-J]
 # ---- The coping: four sides between four corner stones, the nose 1 in over the water.
 sec=section(WC,U,TOP,EASE);stones=0;cut=[]
 for i,(p0,t,nn,S) in enumerate((((cx-ai,cy-bi),(1,0),(0,-1),2*ai),((cx+ai,cy+bi),(-1,0),(0,1),2*ai),((cx+ai,cy-bi),(0,1),(1,0),2*bi),((cx-ai,cy+bi),(0,-1),(-1,0),2*bi))):
  Ls=run(S);Ls=Ls[::-1] if i%2 else Ls;s_=0.
  for L in Ls:
   block_(at(p0,t,nn,s_-.0008,.002),at(p0,t,nn,s_+J+.0008,WC-.002),U+.001,TOP-.002)
   piece(at(p0,t,nn,s_+J,rnd.uniform(-.0015,.0015)),t,nn,L,sec+np.array((0.,rnd.uniform(-.001,.001))),rnd.uniform());s_+=J+L;stones+=1
   if L<MOD-J-.001:cut.append(L)
  block_(at(p0,t,nn,S-J-.0008,.002),at(p0,t,nn,S+.0008,WC-.002),U+.001,TOP-.002)
 for sx in (-1,1):
  for sy in (-1,1):piece((cx+sx*ai,cy+sy*bi),(sx,0),(0,sy),WC,sec+np.array((0.,rnd.uniform(-.001,.001))),rnd.uniform(),wet=.3)
 # ---- The riser under it, toward the deck: tiles on a wall, and the bed of mortar the stones lie in.
 RFx,RFy=ao-SET,bo-SET;rsec=section(RT,LIP-RH,LIP,.002);tiles=0
 for i,(p0,t,nn,S) in enumerate((((cx-RFx,cy-RFy),(1,0),(0,1),2*RFx),((cx+RFx,cy+RFy),(-1,0),(0,-1),2*RFx),((cx+RFx,cy-RFy),(0,1),(-1,0),2*RFy),((cx-RFx,cy+RFy),(0,-1),(1,0),2*RFy))):
  block_(at(p0,t,nn,0.,.002),at(p0,t,nn,S,RT+.02),FOOT,LIP);Ls=[];pos=0.
  while pos<S-.03:L=min(RL-RJ,S-pos);Ls.append(L);pos+=L+RJ
  Ls=Ls[::-1] if i%2 else Ls;pos=0.
  for L in Ls:piece(at(p0,t,nn,pos,rnd.uniform(-.0006,.0006)),t,nn,L,rsec,rnd.uniform(),wet=1.);pos+=L+RJ;tiles+=1
 e=.004
 for sy in (-1,1):block_((cx-RFx+e,cy+sy*(B_+e)),(cx+RFx-e,cy+sy*(RFy-e)),LIP-e,U+.0015)
 for sx in (-1,1):block_((cx+sx*(A+e),cy-B_-e),(cx+sx*(RFx-e),cy+B_+e),LIP-e,U+.0015)
 # ---- Skins.
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);minus=lambda p,q:g.math('SUBTRACT',p,q);DUST=(.33,.30,.25,1)
 tone=lambda k,d:tuple(float(v) for v in os.getenv(k,d).split(','))
 stone=b.data.materials.new('Pool coping stone');g=Nodes(stone);att=lambda k:g.node('Attribute',attribute_name=k).outputs['Fac'];who,edge,nose=att('Piece'),att('Edge'),att('Nose')
 up=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],up.inputs[0]);nz=up.outputs[2];xyz=g.node('SeparateXYZ');g.L.new(g.spot,xyz.inputs[0]);h=xyz.outputs[2]
 top=g.span(nz,.55,.9,0.,1.,True);face=minus(1.,top);arris=times(g.span(nz,.2,.45,0.,1.,True),g.span(nz,.8,.95,1.,0.,True))
 sand=g.span(g.noise(620.,2.,.5,(1,4,7)),.3,.7,.92,1.08);dark=g.span(g.noise(230.,2.,.5,(6,1,3)),.66,.72,1.,.74,True);pale=g.span(g.noise(260.,2.,.5,(2,9,5)),.68,.74,1.,1.14,True)
 cloud=times(g.span(g.noise(2.6,4.,.6,(4,6,1)),.3,.7,.94,1.06),g.span(g.noise(11.,3.,.6,(7,7,3)),.3,.7,.96,1.04))
 col=g.vec('SCALE',tone('COPING','.60,.58,.50'),scale=times(times(times(g.span(who,0.,1.,.94,1.06),sand),times(dark,pale)),cloud))
 wav=times(minus(g.noise(34.,3.,.6,(3,8,1)),.5),.012);grime=times(g.span(plus(edge,wav),0.,.016,1.,0.,True),g.span(g.noise(7.,3.,.6,(5,5,2)),.42,.72,0.,1.,True))
 run_=times(times(g.span(plus(edge,times(wav,2.)),0.,.03,1.,0.,True),face),g.span(g.noise(9.,3.,.6,(8,1,6)),.35,.65,.2,1.,True))
 damp=times(times(top,g.span(plus(nose,times(minus(g.noise(8.,3.,.6,(2,2,9)),.5),.12)),.03,.17,1.,0.,True)),g.span(g.noise(1.1,3.,.6,(8,2,2)),.50,.64,0.,1.,True))
 chip=times(arris,g.span(g.noise(70.,2.,.5,(9,6,2)),.70,.76,0.,1.,True));foot=times(face,g.span(plus(h,times(minus(g.noise(14.,3.,.6,(1,7,7)),.5),.03)),DECK,DECK+.06,1.,0.,True))
 c2=g.mix(times(damp,env('COPING_DAMP',.3)),col,g.vec('SCALE',col,scale=.7));c2=g.mix(times(grime,.3),c2,(.10,.095,.085,1));c2=g.mix(times(run_,.18),c2,(.12,.115,.10,1));c2=g.mix(chip,c2,g.vec('SCALE',col,scale=1.18));c2=g.mix(times(foot,.3),c2,DUST)
 g.set(Base_Color=c2,Metallic=0.,Roughness=minus(plus(.82,times(grime,.05)),times(damp,.5)),Normal=g.bump(plus(times(g.noise(900.,2.,.5,(3,3,3)),.6),times(chip,-1.)),.35,.0006))
 grout=b.data.materials.new('Pool coping mortar');g=Nodes(grout);cloud=g.noise(40.,3.,.6,(3,3,8));grit=g.span(g.noise(300.,2.,.5,(5,2,6)),.6,.72,0.,1.,True)
 g.set(Base_Color=g.mix(times(grit,.4),g.vec('SCALE',tone('MORTAR','.38,.365,.33'),scale=g.span(cloud,.3,.7,.82,1.12)),(.16,.15,.13,1)),Roughness=.92,Metallic=0.)
 # ---- The walk's blocks go, the stones come; the line of light moves up under the nose.
 faces=[p.index for p in o.data.polygons if all(ok[v] for v in p.vertices)];gone=len(faces)
 bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in faces],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
 me=b.data.meshes.new('Pool coping');me.from_pydata(np.concatenate(V).tolist(),[],F);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();me.update()
 me.attributes.new('Piece','FLOAT','FACE').data.foreach_set('value',np.asarray(P,np.float32));me.attributes.new('Edge','FLOAT','POINT').data.foreach_set('value',np.asarray(E,np.float32));me.attributes.new('Nose','FLOAT','POINT').data.foreach_set('value',np.asarray(NO,np.float32))
 stand(me,stone,None,'Pool coping')
 me=b.data.meshes.new('Pool coping mortar');me.from_pydata(np.concatenate(VG).tolist(),[],FG);me.update();stand(me,grout,None,'Pool coping mortar')
 if line:
  for sy in (-1,1):block_((cx-A+.05,cy+sy*(B_-.012)),(cx+A-.05,cy+sy*(B_-.002)),U-.005,U,VL,FL)
  for sx in (-1,1):block_((cx+sx*(A-.012),cy-B_+.05),(cx+sx*(A-.002),cy+B_-.05),U-.005,U,VL,FL)
  me=line.data;me.clear_geometry();me.from_pydata(np.concatenate(VL).tolist(),[],FL);me.update();line.matrix_world=Matrix.Identity(4)
 POOL_LIP=LIP
 print('POOL COPING round a pool of %.2f x %.2f m: %d stones of %.0f x %.0f x %.1f mm and 4 corner stones, %d of them cut (%s mm), the nose %.0f mm over the water and %.0f mm above it, arrises eased to %.1f mm, %.1f mm of mortar between two and under them; a riser of %d tiles of %.0f x %.0f mm with %.1f mm of grout, %.0f mm back from the edge of the stones, %.0f mm of it above the deck, which is %.0f mm up; the tile of the basin to %.0f mm above the water; the line of light %s; %d faces for %d taken out'%(2*A,2*B_,stones,WC*1000,(MOD-J)*1000,TC*1000,len(cut),', '.join('%.0f'%(L*1000) for L in sorted(set(round(L,3) for L in cut))),OV*1000,(U-level)*1000,EASE*1000,J*1000,tiles,RL*1000-RJ*1000,RH*1000,RJ*1000,SET*1000,(LIP-DECK)*1000,DECK*1000,(LIP-level)*1000,'under the nose' if line else 'not found',len(F)+len(FG)+len(FL),gone),flush=True)

def pool_ripples(x0,x1,y0,y1,depth):
 # The face of the pool's water at one moment, and the light it throws on the tiles under it. The water lay as a flat
 # sheet with a soft bump drawn on it, and the net of light was a second drawing on the tiles that knew nothing of the
 # ripples above it: pale blotches half a metre wide, which also lay in every shadow. Here the face is worked out
 # first, as a sum of waves with heights and lengths of their own: wind ripples a foot long (RIPPLE) that run mostly
 # one way and back from the walls (WIND, degrees from east), finer ones a finger long and a slow swell a metre long.
 # Their slopes together are RIPPLES (.034: two degrees). Then the sun is sent through that face, four rays to a dot:
 # each ray is bent as water bends it (1.333) and followed down to the floor of the basin, where the rays are counted.
 # Under a hollow of the face they spread and the floor is dim; under a bulge they meet in bright lines. That is the
 # net of light, as sharp as the sun's disc (half a degree) lets it be. The picture has the two slopes of the face and
 # that light, so the ripples a visitor sees mirror the sky and the stage, bend the tiles, and throw exactly this net.
 Lx,Ly=x1-x0,y1-y0;near=math.hypot(stop['eye'][0]-(x0+x1)/2,-stop['eye'][2]-(y0+y1)/2)<60.;nx=4096 if near else 1024;ny=2*max(1,round(nx*Ly/Lx/2));dx,dy=Lx/nx,Ly/ny
 rng=np.random.default_rng(int(env('RIPPLE_SEED',7)));kx=2*np.pi*np.fft.rfftfreq(nx,dx)[None,:];ky=2*np.pi*np.fft.fftfreq(ny,dy)[:,None];k=np.hypot(kx,ky);k[0,0]=1.;lie=np.arctan2(ky,kx)
 band=lambda length,wide:np.exp(-np.log(k*length/(2*np.pi))**2/(2*wide*wide));wind=math.radians(env('WIND',30.))
 A=(band(env('RIPPLE',.30),.5)*(.45+.55*np.cos(lie-wind)**2)+env('RIPPLE_FINE',.2)*band(.07,.4)+env('RIPPLE_SWELL',.25)*band(1.,.4))/k**2;A[0,0]=0.;A[k>2*np.pi/.025]=0.
 H=A*(rng.standard_normal(k.shape)+1j*rng.standard_normal(k.shape));field=lambda F,sx=0.,sy=0.:np.fft.irfft2(F*np.exp(1j*(kx*sx+ky*sy)),s=(ny,nx))
 hx,hy=field(1j*kx*H),field(1j*ky*H);gain=env('RIPPLES',.034)/math.sqrt(float((hx*hx+hy*hy).mean()));H*=gain;hx*=gain;hy*=gain;high=field(H)
 L=-np.array(sun_dir);eta=1/1.333;C=np.zeros(nx*ny);xs=(np.arange(nx)+.5)[None,:]
 for ox,oy in ((-.25,-.25),(.25,-.25),(-.25,.25),(.25,.25)):
  SX,SY=field(1j*kx*H,ox*dx,oy*dy),field(1j*ky*H,ox*dx,oy*dy)
  for r0 in range(0,ny,512):
   sx,sy=SX[r0:r0+512],SY[r0:r0+512];ys=(np.arange(r0,r0+len(sx))+.5)[:,None];inv=1/np.sqrt(sx*sx+sy*sy+1);nX,nY,nZ=-sx*inv,-sy*inv,inv
   ci=-(L[0]*nX+L[1]*nY+L[2]*nZ);ct=np.sqrt(1-eta*eta*(1-ci*ci));f=eta*ci-ct;t=depth/-(eta*L[2]+f*nZ)
   X=xs+ox+(eta*L[0]+f*nX)*t/dx-.5;Y=ys+oy+(eta*L[1]+f*nY)*t/dy-.5;rs=(ci-1.333*ct)/(ci+1.333*ct);rp=(1.333*ci-ct)/(1.333*ci+ct);w=ci*(1-.5*(rs*rs+rp*rp))
   i=np.floor(X).astype(np.int64);j=np.floor(Y).astype(np.int64);fx,fy=X-i,Y-j
   for di,dj,part in ((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):C+=np.bincount((((j+dj)%ny)*nx+(i+di)%nx).ravel(),weights=(w*part).ravel(),minlength=nx*ny)
 # The sun is a disc half a degree wide, so a line of the net is as wide as that disc is, seen from the floor.
 soft=depth/math.cos(math.asin(eta*math.hypot(sun_dir.x,sun_dir.y)))*math.tan(math.radians(.265))/2
 C=np.clip(np.fft.irfft2(np.fft.rfft2(C.reshape(ny,nx))*np.exp(-.5*(soft*k)**2),s=(ny,nx)),0,None);C/=C.mean()
 # A shadow ray climbs from the floor straight to the sun, and asks the face of the water how much light came down to its foot.
 px=np.ones((ny,nx,4),np.float32);px[...,0]=hx;px[...,1]=hy;px[...,2]=np.roll(C,(round(sun_dir.y/sun_dir.z*depth/dy),round(sun_dir.x/sun_dir.z*depth/dx)),axis=(0,1))
 im=b.data.images.new('Pool ripples',nx,ny,float_buffer=True,is_data=True);im.pixels.foreach_set(px.ravel())
 print('RIPPLES',nx,'x',ny,'dots of',round(dx*1e3,1),'mm: slope',round(math.degrees(math.sqrt(float((hx*hx+hy*hy).mean()))),2),'degrees, height',round(float(high.std())*1e3,2),'mm and at most',round(float(np.abs(high).max())*1e3,1),'mm; light on the floor',round(float(C.min()),2),'to',round(float(C.max()),2),'of what flat water sends down, a tenth of the floor over',round(float(np.percentile(C,90)),2),'and a tenth under',round(float(np.percentile(C,10)),2),flush=True)
 return im
def real_pool():
 # A tiled basin 1.35 m deep under clear water. The water bends the view and mirrors what stands round it; the sun
 # comes down through its face and the sky lights the floor straight through it. The ripples of that face, and the
 # net of light they throw on the tiles, are one thing: pool_ripples works both out. WITHOUT=ripples leaves the
 # water as it was, a soft bump drawn on a flat sheet and a net of light drawn on the tiles, to compare.
 old='ripples' in os.getenv('WITHOUT','')
 water=[o for o in b.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('Pool water')]
 if not water:return
 box=[water[0].matrix_world@Vector(c) for c in water[0].bound_box];x0,x1=min(c.x for c in box),max(c.x for c in box);y0,y1=min(c.y for c in box),max(c.y for c in box);top=sum(c.z for c in box)/8;deep=top-1.35;tile=SCAN+'/pool-tile'
 for o in water:b.data.objects.remove(o)
 # Whatever lies flat under the water in the walk is cut away inside the basin.
 cutters=[((x0,0,0),(1,0,0)),((x1,0,0),(1,0,0)),((0,y0,0),(0,1,0)),((0,y1,0),(0,1,0))];opened=0
 for o in b.data.objects:
  if o.type!='MESH' or o.instance_type!='NONE' or o.name.startswith(('Forest','Far','Piece','Tree')):continue
  M=np.array(o.matrix_world);me=o.data;v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
  if not len(v) or v[:,0].min()>x1 or v[:,0].max()<x0 or v[:,1].min()>y1 or v[:,1].max()<y0 or v[:,2].min()>top+.03:continue
  bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
  def low(f):
   q=v[[k.index for k in f.verts]];lo,hi=q.min(0),q.max(0);return hi[2]<top+.03 and lo[2]>deep-1. and lo[0]<x1-1e-4 and hi[0]>x0+1e-4 and lo[1]<y1-1e-4 and hi[1]>y0+1e-4
  faces=[f for f in bm.faces if low(f)]
  if not faces:bm.free();continue
  if not np.allclose(M,np.eye(4),atol=1e-5):bm.transform(o.matrix_world)
  geom=list({e for f in faces for e in (*f.verts,*f.edges)})+faces
  for co,no in cutters:geom=[e for e in bmesh.ops.bisect_plane(bm,geom=geom,dist=1e-5,plane_co=co,plane_no=no)['geom'] if e.is_valid]
  gone=[]
  for f in [f for f in geom if isinstance(f,bmesh.types.BMFace)]:
   c=f.calc_center_median()
   if x0<c.x<x1 and y0<c.y<y1 and c.z<top+.03:gone.append(f)
  bmesh.ops.delete(bm,geom=gone,context='FACES')
  if not np.allclose(M,np.eye(4),atol=1e-5):bm.transform(o.matrix_world.inverted())
  bm.to_mesh(me);bm.free();opened+=1
 m=b.data.materials.new('Pool tiles');g=Nodes(m);c=g.node('TexCoord');V=[];F=[];U=[]
 def wall(a,c_,d,e,w_,h_):
  n=len(V);V.extend([a,c_,d,e]);F.append((n,n+1,n+2,n+3));U.extend([(0,0),(w_,0),(w_,h_),(0,h_)])
 W_,H_=x1-x0,y1-y0;lip=POOL_LIP if POOL_LIP is not None else top+.012;tall=round(lip-deep,4)   # the tile goes up to the mortar under the coping stones, where real_coping has laid them
 wall((x0,y0,deep),(x1,y0,deep),(x1,y1,deep),(x0,y1,deep),W_,H_)
 wall((x0,y1,deep),(x1,y1,deep),(x1,y1,lip),(x0,y1,lip),W_,tall);wall((x1,y0,deep),(x0,y0,deep),(x0,y0,lip),(x1,y0,lip),W_,tall)
 wall((x0,y0,deep),(x0,y1,deep),(x0,y1,lip),(x0,y0,lip),H_,tall);wall((x1,y1,deep),(x1,y0,deep),(x1,y0,lip),(x1,y1,lip),H_,tall)
 basin=stand(mesh_of('Pool basin',np.array(V),np.array(F),np.array(U)),m)
 uv=g.vec('SCALE',g.node('UVMap').outputs[0],scale=1/1.2)
 def tex(f,linear=False):
  t=g.node('TexImage');t.image=picture(f,linear);g.L.new(uv,t.inputs[0]);return t.outputs[0]
 col=g.mix(1.,tex(tile+'.jpg'),(1.15,1.02,.92,1),'MULTIPLY');hs=g.node('HueSaturation');g.put(hs,'Saturation',.62);g.put(hs,'Value',1.12);g.put(hs,'Color',col);col=hs.outputs[0]
 # The band of tile above the water, up to the coping stones, is dry and a shade paler. The tiles under the water
 # carry no drawn light: the net comes down with the sun, through the face of the water.
 xyz=g.node('SeparateXYZ');g.L.new(g.spot,xyz.inputs[0]);wet=g.span(xyz.outputs[2],top-.012,top+.004,1.,0.,True)
 if old:
  wob=g.vec('SCALE',g.node('TexNoise').outputs[1],scale=.0);net=None
  for scale,shift in ((2.1,(3.,1.,0.)),(2.9,(11.,7.,0.))):
   bend=g.node('TexNoise');g.put(bend,'Scale',1.7);g.L.new(g.vec('ADD',g.spot,shift),bend.inputs['Vector']);v=g.node('TexVoronoi',feature='DISTANCE_TO_EDGE');g.put(v,'Scale',scale);g.L.new(g.vec('ADD',g.vec('ADD',g.spot,shift),g.vec('SCALE',bend.outputs[1],scale=.55)),v.inputs['Vector'])
   line=g.math('POWER',g.span(v.outputs[0],0.,.20,1.,0.,True),2.6);net=line if net is None else g.math('MAXIMUM',net,line)
  g.set(Base_Color=g.vec('SCALE',col,scale=g.math('ADD',g.math('MULTIPLY',g.math('ADD',.74,g.math('MULTIPLY',net,1.15)),wet),g.math('MULTIPLY',g.math('SUBTRACT',1.,wet),.9))),Roughness=.35,Normal=g.normal(tex(tile+'-bumps.jpg',True),.5))
 else:g.set(Base_Color=g.vec('SCALE',col,scale=g.span(wet,0.,1.,.9,env('POOL_TILE',1.))),Roughness=.35,Normal=g.normal(tex(tile+'-bumps.jpg',True),.5))
 # The body of the water reaches a little into the tiles: with a gap of air there, light bounces off the foot of the water and the tiles go black.
 e=.05;box=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];foot=[(x0-e,y0-e),(x1+e,y0-e),(x1+e,y1+e),(x0-e,y1+e)];V=np.array([(x,y,deep-e) for x,y in foot]+[(x,y,top) for x,y in box]);F=np.array([(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 m=b.data.materials.new('Clear water');g=Nodes(m);g.set(Base_Color=(1,1,1,1),Roughness=0.,IOR=1.333);g.bs.inputs['Transmission Weight'].default_value=1.
 if old:rip=g.math('ADD',g.noise(1.9,3.,.5,(1,5,0)),g.math('MULTIPLY',g.noise(7.5,3.,.5,(4,2,0)),.28));g.set(Normal=g.bump(rip,.13,.10))
 else:
  # The face leans as the ripples lean, so it mirrors and bends the view as they do. A shadow ray on its way up to the
  # sun is let through with the share of sunlight that the ripples sent down to its foot; that share grows from the
  # face of the water down to the floor, where the net is sharp. A ray to the sky or to a lamp goes through as it is.
  t=g.node('TexImage',interpolation='Cubic');t.image=pool_ripples(x0,x1,y0,y1,top-deep);g.L.new(g.vec('MULTIPLY',g.vec('SUBTRACT',g.spot,(x0,y0,0.)),(1/(x1-x0),1/(y1-y0),0.)),t.inputs[0])
  rgb=g.node('SeparateXYZ');g.L.new(t.outputs[0],rgb.inputs[0]);face=g.node('SeparateXYZ');g.L.new(g.where.outputs['True Normal'],face.inputs[0]);up=g.math('GREATER_THAN',face.outputs[2],.5)
  lean=g.node('CombineXYZ');g.put(lean,0,g.math('MULTIPLY',rgb.outputs[0],-1.));g.put(lean,1,g.math('MULTIPLY',rgb.outputs[1],-1.));g.put(lean,2,1.)
  g.set(Normal=g.mix(up,g.where.outputs['True Normal'],g.vec('NORMALIZE',lean.outputs[0])))
  path=g.node('LightPath');toward=g.node('VectorMath',operation='DOT_PRODUCT');g.L.new(g.where.outputs['Incoming'],toward.inputs[0]);toward.inputs[1].default_value=tuple(-sun_dir)
  share=g.math('MULTIPLY',g.math('MULTIPLY',g.math('GREATER_THAN',toward.outputs['Value'],math.cos(math.radians(1.2))),up),g.span(path.outputs['Ray Length'],0.,(top-deep)/sun_dir.z,0.,1.))
  clear=g.node('BsdfTransparent');g.L.new(g.math('ADD',1.,g.math('MULTIPLY',g.math('SUBTRACT',rgb.outputs[2],1.),share)),clear.inputs['Color'])
  both=g.node('MixShader');g.L.new(path.outputs['Is Shadow Ray'],both.inputs[0]);g.L.new(g.bs.outputs[0],both.inputs[1]);g.L.new(clear.outputs[0],both.inputs[2]);g.L.new(both.outputs[0],g.end.inputs[0])
  if hasattr(m,'use_transparent_shadow'):m.use_transparent_shadow=True
 drink=g.node('VolumeAbsorption');drink.inputs['Color'].default_value=(.42,.80,.88,1);drink.inputs['Density'].default_value=env('POOL_WATER',.55);g.L.new(drink.outputs[0],g.end.inputs[1])
 o=stand(mesh_of('Water',V,F),m);o.visible_shadow=not old;o.visible_diffuse=False
 print('POOL',round(x1-x0,2),'x',round(y1-y0,2),'cut out of',opened,'surfaces',flush=True)

def real_paving():
 # Outside the dome cast stone at its true size: chips of 6 to 14 mm in a grey binder that a scan of real concrete
 # stains a little.
 court=[o for o in b.data.objects if o.type=='MESH' and o.name.startswith('Surface') and 100.<o.dimensions.x<120. and 100.<o.dimensions.y<120. and o.dimensions.z<.01 and abs(o.bound_box[0][2])<.01]
 flat={sl.material for o in court for sl in o.material_slots if sl.material}
 for m in list(b.data.materials):
  round_=m.name.startswith('Terrazzo')
  if not (round_ or m in flat or m.name.startswith('Walk paving')) or not m.use_nodes:continue
  g=Nodes(m);far=g.node('CameraData').outputs['View Distance'];near=g.span(far,2.,7.,1.,0.,True)
  chip=g.node('TexVoronoi');g.put(chip,'Scale',150.);g.L.new(g.vec('ADD',g.spot,g.vec('SCALE',g.node('TexNoise').outputs[1],scale=.004)),chip.inputs['Vector'])
  sep=g.node('SeparateColor');g.L.new(chip.outputs['Color'],sep.inputs[0]);pick,tone=sep.outputs[0],sep.outputs[1]
  grain=g.math('ADD',g.span(tone,0.,1.,.90,1.08),g.math('ADD',g.math('MULTIPLY',g.math('LESS_THAN',pick,.10),-.26),g.math('MULTIPLY',g.math('GREATER_THAN',pick,.92),.16)))
  grain=g.math('ADD',1.,g.math('MULTIPLY',g.math('SUBTRACT',grain,.977),near))
  bw=g.node('RGBToBW');g.L.new(g.scan(SCAN+'/concrete.jpg',3.3),bw.inputs[0]);bw2=g.node('RGBToBW');g.L.new(g.scan(SCAN+'/concrete.jpg',1.27,turn=1.1),bw2.inputs[0])
  stain=g.math('MULTIPLY',g.span(bw.outputs[0],.36,.62,.86,1.12),g.span(bw2.outputs[0],.36,.62,.94,1.06));k=g.math('MULTIPLY',grain,stain)
  warm=g.mix(g.math('MULTIPLY',g.span(sep.outputs[2],0.,1.,0.,.10),near),(1,1,1,1),(1.,.86,.72,1))
  if round_:
   # Under the dome the walk has polished terrazzo (atmosphere-ground.js): the same picture, 80 cm to a tile, in two
   # directions that take turns, so no pattern repeats.
   way=g.span(g.noise(1.1,2.,.5,(5,5,0)),.46,.54,0.,1.,True);new=g.vec('SCALE',g.mix(way,g.scan(base+'/mats/terrazzo.webp',.8),g.scan(base+'/mats/terrazzo.webp',.8,at=g.vec('ADD',g.spot,(.34,.34,0.)),turn=.681)),scale=g.math('MULTIPLY',g.span(g.noise(.31,2.),.3,.7,.92,1.05),g.span(stain,.8,1.2,.95,1.04)))
   for t in [n for n in g.N if n.type=='TEX_IMAGE' and n.image and not n.image.name.startswith(('concrete','terrazzo'))]:
    for l in list(t.outputs[0].links):
     to=l.to_socket;g.L.remove(l);g.L.new(stain if to.node.type=='BUMP' else new,to)
  else:g.set(Base_Color=g.vec('SCALE',g.mix(1.,g.colour(),warm,'MULTIPLY'),scale=g.math('MULTIPLY',k,.80)))

def real_trail():
 # The 4x4 ground. render/export.cjs writes down what lies where (red clay, green sand, blue wet) and the
 # two earth pictures of the walk. Between the tread the ground is turf like the lawns.
 folder=base+'/render/exported/trail-'
 for m in b.data.materials:
  if not m.name.startswith('4x4 earth') or not m.use_nodes:continue
  g=Nodes(m);sep=g.node('SeparateXYZ');g.L.new(g.spot,sep.inputs[0])
  at=g.node('CombineXYZ');wob=g.math('MULTIPLY',g.math('SUBTRACT',g.noise(1.6,4.,.6),.5),.7)
  g.put(at,0,g.math('DIVIDE',g.math('ADD',g.math('SUBTRACT',sep.outputs[0],213.),wob),74.));g.put(at,1,g.math('DIVIDE',g.math('ADD',g.math('ADD',sep.outputs[1],379.),wob),172.))
  t=g.node('TexImage',extension='EXTEND',interpolation='Cubic');t.image=picture(folder+'where.png',True);g.L.new(at.outputs[0],t.inputs[0]);rgb=g.node('SeparateColor');g.L.new(t.outputs[0],rgb.inputs[0]);clay,sand,wet=rgb.outputs
  rough=g.noise(3.2,4.,.62,(6,2,1));clay_=g.scan(folder+'clay.png',3.4);clay2=g.scan(folder+'clay.png',5.9,turn=.9)
  earth=g.mix(g.span(g.noise(.5,3.),.4,.6,.2,.8),clay_,clay2);earth=g.vec('SCALE',g.vec('MULTIPLY',earth,(.80,.76,.72)),scale=g.math('MULTIPLY',g.span(g.noise(.22,4.,.6,(1,9,0)),.3,.7,.70,1.12),g.span(rough,.3,.7,.82,1.14)))
  turf=g.turf();edge=g.span(g.math('ADD',clay,g.math('MULTIPLY',g.math('SUBTRACT',rough,.5),.9)),.30,.52,0.,1.,True)
  col=g.mix(edge,turf,earth);col=g.mix(g.span(g.math('ADD',sand,g.math('MULTIPLY',g.math('SUBTRACT',rough,.5),.6)),.3,.55,0.,1.,True),col,g.vec('SCALE',g.scan(folder+'sand.png',3.),scale=.86))
  damp=g.span(wet,.12,.7,0.,1.,True);col=g.vec('SCALE',col,scale=g.math('SUBTRACT',1.,g.math('MULTIPLY',damp,.52)))
  grit=g.math('ADD',g.math('MULTIPLY',g.noise(26.,4.,.65),.5),rough)
  g.set(Base_Color=col,Roughness=g.math('SUBTRACT',.95,g.math('MULTIPLY',damp,.55)),Normal=g.bump(grit,.75,.05));g.put(g.bs,'Specular IOR Level',g.math('MULTIPLY',damp,.5))
 for m in b.data.materials:
  if m.name.startswith('Sign timber') and m.use_nodes:g=Nodes(m);g.set(Base_Color=g.vec('SCALE',g.colour(),scale=.55),Roughness=.85)
  if m.name.startswith('Field stone') and m.use_nodes:
   g=Nodes(m);own=g.where.outputs['Random Per Island'];stone=g.vec('MULTIPLY',g.scan3(SCAN+'/rock.jpg',1.5),(1.75,1.6,1.38));stone=g.vec('SCALE',stone,scale=g.span(own,0.,1.,.72,1.3))
   up=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],up.inputs[0]);moss=g.math('MULTIPLY',g.span(up.outputs[2],.35,.9,0.,.55,True),g.span(g.noise(2.6,4.,.6),.5,.66,0.,1.,True))
   g.set(Base_Color=g.mix(moss,stone,(.055,.075,.022,1)),Roughness=.9,Normal=g.bump(g.noise(9.,5.,.62),.9,.035))
def real_lakes():
 # Open water: dark, clear at the feet, and mostly a mirror of the sky and the trees.
 for m in b.data.materials:
  if not m.name.startswith(('Lake water','Brook water')):continue
  g=Nodes(m);rip=g.math('ADD',g.noise(.9,3.,.55,(3,1,0)),g.math('MULTIPLY',g.noise(5.,2.,.5,(8,2,0)),.3))
  g.set(Base_Color=(.012,.024,.020,1),Roughness=.03,Metallic=0.,IOR=1.333,Normal=g.bump(rip,.10,.12));g.bs.inputs['Specular IOR Level'].default_value=.5
def real_windows():
 # By day an office window is dark, coated glass with the sky in it. The walk paints some of them lit.
 for m in b.data.materials:
  if not m.name.startswith('Curtain wall') or not m.use_nodes:continue
  g=Nodes(m);old=g.colour();bw=g.node('RGBToBW');g.L.new(old,bw.inputs[0]);lit=g.span(bw.outputs[0],.18,.42,0.,1.,True)
  dim=g.vec('SCALE',old,scale=.55);room=g.mix(.9,g.vec('SCALE',old,scale=.16),(.075,.080,.084,1));glass=g.math('SUBTRACT',1.,g.span(bw.outputs[0],.03,.05,0.,1.,True))
  g.set(Base_Color=g.mix(lit,dim,room),Metallic=0.,Roughness=.06,IOR=2.3);g.bs.inputs['Specular IOR Level'].default_value=.5;g.bs.inputs['Coat Weight'].default_value=.6;g.bs.inputs['Coat Roughness'].default_value=.02;g.bs.inputs['Emission Strength'].default_value=0.
def real_block():
 # Painted block walls, with the worked-out relief the walk shows (render/bake-surfaces.py): red and green the
 # lean of the surface, blue its tone.
 for m in b.data.materials:
  if not m.name.startswith(('Block wall','Champion cinderblock')) or not m.use_nodes:continue
  g=Nodes(m);t=g.node('TexImage');t.image=picture(base+'/mats/block-paint.webp',True);g.L.new(g.vec('MULTIPLY',g.node('TexCoord').outputs['UV'],(1.6,1.,1.)),t.inputs[0]);sep=g.node('SeparateColor');g.L.new(t.outputs[0],sep.inputs[0])
  lean=g.node('CombineColor');g.put(lean,0,sep.outputs[0]);g.put(lean,1,sep.outputs[1]);lean.inputs[2].default_value=1.
  g.set(Base_Color=g.vec('SCALE',(.0175,.039,.121),scale=sep.outputs[2]),Roughness=.5,Metallic=0.,Normal=g.normal(lean.outputs[0],1.1))
def no_painted_skyline():
 # The walk hangs a picture of a far city on the horizon. The photographed sky and the haze take its place.
 for o in list(b.data.objects):
  if o.type=='MESH' and o.dimensions.z>120 and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('Sign'):b.data.objects.remove(o)

def real_finish():
 # Nothing in a real building is one flat colour. Paint, steel and stone vary a little in tone and shine,
 # hold dust where they meet the ground, and catch light on edges that are never knife sharp.
 for m in b.data.materials:
  if not m.name.startswith('Finish') or not m.use_nodes:continue
  g=Nodes(m)
  if g.bs is None or g.bs.inputs['Emission Strength'].default_value>0 and max(g.bs.inputs['Emission Color'].default_value[:3])>0:continue
  col=g.colour()
  if not isinstance(col,b.types.NodeSocket) and max(col[:3])<.045:
   # Navy and charcoal are drawn close to black for the walk's simple lights. Real paint returns a little more.
   k=1.+(.045/max(max(col[:3]),.004)-1.)*.7;col=tuple(v*min(k,3.)+.001 for v in col[:3])
  rough=g.bs.inputs['Roughness'].default_value if not g.bs.inputs['Roughness'].is_linked else None
  a=g.noise(.7,4.,.6,(3,8,1));f=g.noise(11.,3.,.65,(7,2,5))
  g.set(Base_Color=g.vec('SCALE',col if isinstance(col,b.types.NodeSocket) else tuple(col[:3]),scale=g.math('MULTIPLY',g.span(a,.3,.7,.88,1.12),g.span(f,.3,.7,.96,1.04))))
  if rough is not None:g.set(Roughness=g.math('MULTIPLY',rough,g.math('MULTIPLY',g.span(a,.3,.7,.8,1.25),g.span(f,.3,.7,.93,1.07))))
  if env('BEVEL',1)>0 and not g.bs.inputs['Normal'].is_linked:
   e=g.node('Bevel',samples=int(env('BEVEL_SAMPLES',2)));e.inputs[0].default_value=env('BEVEL_WIDE',.006);g.set(Normal=e.outputs[0])

def real_halls():
 # The ground floor of the halls comes from its own models (render/interiors), the ones the rooms' pictures are
 # taken in: the shop, reception, waiting, classroom, with their lamps. Halls A and C take one model, B and D
 # the other. The doors are the model's too, the first of each hall open, as in the walk. The lecture hall stands
 # where lecture.js puts it.
 os.environ.pop('LOW',None);sys.path.insert(0,base+'/render/interiors');import hall,lecture
 for o in [o for o in b.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('Overhead door')]:b.data.objects.remove(o)
 eye=pos(*stop['eye']);lift=[env(k,v) for k,v in zip(('HALLS','HALL_LINES'),stop['halls'])];share=4.6/15;old=set(b.data.materials);n=lamps=0   # 15 is the sun of the rooms' own pictures, 4.6 the sun here.
 for kind,places in (('a',(0,2)),('b',(1,3)),('lecture',(4,))):
  have=set(b.data.objects);hall.build(kind) if kind in 'ab' else lecture.build();made_=[o for o in b.data.objects if o not in have];stay=[]
  for o in made_:
   if o.get('proto') or o.get('zone')=='out':continue
   stay.append((o,o.matrix_basis.copy()))
  for k in places:
   turn=place_of(k);near=((turn@Vector((0,43 if k<4 else 0,0)))-eye).length<45.
   for o,at in stay:
    # Far halls keep their strong lamps only, and no hall those of its rear rooms: they cost grain and nobody sees them.
    if o.type=='LIGHT' and o.data.energy<(0. if k==stop.get('hall') else 45. if near else 300.):continue
    q=o.copy();s.collection.objects.link(q);q.matrix_basis=turn@at;q['hall']=1;n+=1;lamps+=o.type=='LIGHT'
  for d in {o.data for o,_ in stay if o.type=='LIGHT'}:d.energy*=share*lift[0]
  b.data.batch_remove(made_)
 for m in set(b.data.materials)-old:
  for e in m.node_tree.nodes:
   if e.type=='EMISSION':e.inputs[1].default_value*=share*lift[1]
  if m.name!='led':m.cycles.emission_sampling='NONE'
 print('HALLS',n,'pieces,',lamps,'lamps at',lift,flush=True)

def real_stone():
 # Cast stone on any face: planters, kerbs, treads. The stains of a concrete scan, clouds of tone from the mixer and
 # small pits. The sunken lounge and the classrooms have a floor of ground stone in slabs, the counters terrazzo.
 # The lecture hall shows the grain of the boards it was poured against.
 for m in b.data.materials:
  if not m.use_nodes:continue
  if m.name.startswith('Cast stone'):
   g=Nodes(m);col=g.colour();bw=g.node('RGBToBW');g.L.new(g.scan3(SCAN+'/concrete.jpg',1.7),bw.inputs[0])
   pits=g.noise(70.,3.,.6,(3,5,1));tone=g.math('MULTIPLY',g.span(bw.outputs[0],.36,.62,.80,1.14),g.math('MULTIPLY',g.span(g.noise(.8,4.,.6,(2,8,5)),.3,.7,.88,1.10),g.span(pits,.28,.40,.78,1.,True)))
   g.set(Base_Color=g.vec('SCALE',tuple(col[:3]) if not isinstance(col,b.types.NodeSocket) else col,scale=tone),Roughness=g.span(bw.outputs[0],.36,.62,.88,.72),Normal=g.bump(g.math('ADD',g.math('MULTIPLY',pits,.5),bw.outputs[0]),.45,.004))
  if m.name.startswith('Counter stone'):
   g=Nodes(m);t=g.node('TexImage',projection='BOX',projection_blend=.1);t.image=picture(base+'/mats/terrazzo.webp',False);g.L.new(g.vec('SCALE',g.spot,scale=1.25),t.inputs[0]);g.set(Base_Color=t.outputs[0],Roughness=.2,Metallic=0.)
  if m.name.startswith(('Lounge floor','Classroom floor')):
   size,tint,dull=(.9,(.150,.147,.139),.34) if m.name.startswith('Lounge') else (3.92,(.345,.338,.322),.30);g=Nodes(m)
   sep=g.node('SeparateXYZ');g.L.new(g.spot,sep.inputs[0]);cell=[g.math('DIVIDE',sep.outputs[k],size) for k in (0,1)]
   edge=g.math('MULTIPLY',g.math('MINIMUM',*[g.math('ABSOLUTE',g.math('SUBTRACT',k,g.math('ROUND',k))) for k in cell]),size)
   own=g.node('CombineXYZ');[g.put(own,i,g.math('FLOOR',k)) for i,k in enumerate(cell)];pour=g.node('TexWhiteNoise');g.L.new(own.outputs[0],pour.inputs['Vector'])
   joint=g.span(edge,.0016,.0034,1.,0.,True);dirt=g.math('MULTIPLY',g.span(edge,0.,.09,1.,0.,True),g.noise(3.,3.,.6));mid=g.noise(1.7,4.,.55,(3,9,1))
   tone=g.math('MULTIPLY',g.span(pour.outputs['Value'],0.,1.,.94,1.06),g.math('MULTIPLY',g.span(mid,.3,.7,.90,1.08),g.span(g.noise(19.,3.,.6),.3,.7,.965,1.03)));tone=g.math('MULTIPLY',tone,g.math('SUBTRACT',1.,g.math('MULTIPLY',dirt,.16)))
   g.set(Base_Color=g.mix(joint,g.vec('SCALE',tint,scale=tone),(.02,.02,.021,1.)),Roughness=g.math('ADD',g.span(mid,.3,.7,dull-.05,dull+.06),g.math('MULTIPLY',joint,.4)),Metallic=0.,Normal=g.bump(g.math('SUBTRACT',g.math('MULTIPLY',g.noise(2.1,2.,.5,(5,1,7)),.05),joint),.35,.0022))
  if m.name.startswith('Mulch'):
   g=Nodes(m);bw=g.node('RGBToBW');g.L.new(g.scan(SCAN+'/forest_floor.jpg',1.1),bw.inputs[0]);k=g.math('POWER',g.math('DIVIDE',bw.outputs[0],.155),1.5)
   g.set(Base_Color=g.vec('SCALE',(.082,.050,.030),scale=g.math('MULTIPLY',k,g.span(g.noise(2.3,3.),.3,.7,.78,1.12))),Roughness=.95,Normal=g.bump(bw.outputs[0],.9,.03))
  if m.name.startswith('Lecture hall concrete'):
   g=Nodes(m);uv=g.vec('MULTIPLY',g.node('UVMap').outputs[0],(33,3.5,1));t=g.node('TexImage');t.image=picture(base+'/mats/in/boards.jpg');g.L.new(uv,t.inputs[0]);bw=g.node('RGBToBW');g.L.new(t.outputs[0],bw.inputs[0])
   g.set(Base_Color=g.mix(1.,g.vec('SCALE',t.outputs[0],scale=g.span(g.noise(.5,4.,.6),.3,.7,.84,1.12)),(.266,.309,.392,1),'MULTIPLY'),Roughness=.86,Normal=g.bump(bw.outputs[0],.5,.006))

def real_wood():
 # Cedar, oak, walnut and deck boards at their true size, from the scan the walk uses (mats/wood.webp). The grain
 # runs along each piece. No two pieces show the same spot of the scan and none is quite as light as its neighbour.
 b.context.view_layer.update()
 for m in b.data.materials:
  if not m.use_nodes or not m.name.startswith(('Cedar','Oak','Walnut','Deck ')):continue
  worn={'Cedar':.45,'Deck ':.7}.get(m.name[:5],0.);faces=0
  for o in b.data.objects:
   if o.type!='MESH' or len(o.data.materials)!=1 or o.data.materials[0]!=m:continue
   me=o.data;n=len(me.vertices);t=len(me.polygons);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]
   ix=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',ix)
   if len(ix)!=t*3:continue
   T=co[ix].reshape(-1,3,3);k=np.arange(t);edge=T[:,[1,2,0]]-T;size=np.linalg.norm(edge,axis=2);flat=np.cross(edge[:,0],edge[:,1]);flat/=np.linalg.norm(flat,axis=1)[:,None]+1e-12
   # Two triangles that follow each other and share a side are one board: its grain runs along the longer of its
   # own sides, never along the cut between the two. A triangle by itself takes its longer leg.
   two=np.zeros(t,bool);n2=t//2*2;same=(np.linalg.norm(T[0:n2:2,:,None]-T[1:n2:2,None,:],axis=3)<1e-4);pair_=same.any(2).sum(1)==2;pair_&=(np.abs((flat[0:n2:2]*flat[1:n2:2]).sum(1))>.9);two[0:n2]=np.repeat(pair_,2)
   far_=same.any(2);oth=same.any(1);size=size.copy()
   for tri,own in ((np.arange(0,n2,2),far_),(np.arange(1,n2,2),oth)):
    shared=own&own[:,[1,2,0]];size[tri]=np.where(shared&pair_[:,None],-1.,size[tri])
   lone=k[~two];size[lone,size[lone].argmax(1)]=-1.
   along=edge[k,size.argmax(1)].copy();a=k[0:n2:2][pair_];c_=a+1;swap_=size[c_].max(1)>size[a].max(1);along[a[swap_]]=along[c_[swap_]];along[c_]=along[a];along/=np.linalg.norm(along,axis=1)[:,None]+1e-12
   flat[c_]=flat[a];cross=np.cross(flat,along);pu,pv=(T*along[:,None]).sum(2),(T*cross[:,None]).sum(2);lu,lv,mid=pu.min(1),pv.min(1),T.mean(1)
   for v_,f in ((lu,np.minimum),(lv,np.minimum)):v_[a]=v_[c_]=f(v_[a],v_[c_])
   mid[a]=mid[c_]=(mid[a]+mid[c_])/2;r=np.abs(np.sin(np.round(mid,2)@np.array([12.9898,78.233,37.719]))*43758.5453)%1.
   U=(pu-lu[:,None])/.8+(r*7.31)[:,None];V=(pv-lv[:,None])/.8+(r*3.77)[:,None]
   me.uv_layers.new(name='Grain').data.foreach_set('uv',np.stack([U,V],-1).astype(np.float32).ravel());me.attributes.new('Piece','FLOAT','FACE').data.foreach_set('value',r.astype(np.float32));faces+=t
  if not faces:continue
  g=Nodes(m);col=g.colour();at=g.node('UVMap');at.uv_map='Grain';who=g.node('Attribute',attribute_name='Piece').outputs['Fac']
  def scan(size):
   x=g.node('TexImage',interpolation='Cubic');x.image=picture(base+'/mats/wood.webp');g.L.new(g.vec('MULTIPLY',at.outputs[0],size),x.inputs[0]);bw=g.node('RGBToBW');g.L.new(x.outputs[0],bw.inputs[0]);return g.math('DIVIDE',bw.outputs[0],.42)
  near=scan((1,1,1));v=g.math('MULTIPLY',near,g.math('ADD',.38,g.math('MULTIPLY',scan((.21,.137,1)),.62)));p=g.node('CombineXYZ')
  for i,e in enumerate((1.,1.22,1.5)):g.put(p,i,g.math('POWER',v,e))
  tone=g.math('MULTIPLY',g.span(who,0.,1.,.78,1.16),g.span(g.noise(.6,3.,.6,(6,1,3)),.3,.7,.9,1.08))
  g.set(Base_Color=g.vec('SCALE',g.vec('MULTIPLY',tuple(col[:3]),p.outputs[0]),scale=tone),Roughness=g.math('ADD',.44+.3*worn-.12,g.math('MULTIPLY',g.math('SUBTRACT',1.2,v),.14)),Metallic=0.,Normal=g.bump(near,.10+.35*worn,.0015))
  print('WOOD',m.name,faces,'faces',flush=True)

RAIL_JOINTS=[]   # The middle of every sealed joint in a railing kerb, at the foot of the kerb (real_railing fills it, real_deck reads it).
def real_railing():
 # The steel railing of the bridge, the ramps and the overlook (railing() in approach.js). The walk draws it with boxes:
 # a flat bar on top, three thin bars, square posts that end on a plain kerb. On the bridge a visitor stands a hand from
 # it, and boxes do not hold there. Here it is built the way a fabricator builds one, at the same places and heights:
 #   top rail   HSS 3-1/2 x 2-1/2 x 3/16 laid flat (88.9 x 63.5 mm, outside corner radius twice the wall, AISC Manual
 #              Table 1-11), in lengths of three bays with a 6 mm field splice over a sleeve
 #   posts      HSS 2-1/2 x 2-1/2 x 3/16 (63.5 mm square), plumb, on a 6 x 6 x 1/2 in base plate over 20 mm of grout,
 #              held by four 5/8 in galvanized anchor rods with hex nuts (15/16 in across flats) and washers (1-5/16 in)
 #   rails      1 in Schedule 40 pipe (33.4 mm outside, ASME B36.10) between the posts, a fillet weld round every end
 #   kerb       cast concrete, 300 x 260 mm, 20 mm chamfers, a sealed 12 mm joint in every second bay
 # Black paint with dust on what faces up, a rubbed top where hands slide, chips and rust low down, and rust and rain
 # marks down the kerb under each base plate. Nuts and welds are left out further than `far` metres from the eye.
 if 'railing' in os.getenv('WITHOUT',''):return
 BAR,THIN,POST,KERB=(.06,.09),(.025,.03),(.06,.06,.86),(.26,.30);far=env('RAIL_NEAR',45.)
 def boxes(o):
  # Every box in a mesh the export has merged. Corners are joined by place first, then what hangs together is one part.
  # Two bars laid end to end share a face and come out as one part with a section in the middle.
  me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);co=co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
  me.calc_loop_triangles();t=len(me.loop_triangles);tri=np.empty(t*3,np.int32);me.loop_triangles.foreach_get('vertices',tri);tri=tri.reshape(-1,3);face=np.empty(t,np.int32);me.loop_triangles.foreach_get('polygon_index',face)
  key,inv=np.unique(np.round(co,4),axis=0,return_inverse=True);inv=inv.ravel();lab=np.arange(len(key));q=inv[tri]
  while True:
   new=lab.copy();low=lab[q].min(1)
   for k in range(3):np.minimum.at(new,q[:,k],low)
   new=new[new]
   if (new==lab).all():break
   lab=new
  tl=lab[q[:,0]];order=np.argsort(tl,kind='stable');_,starts,counts=np.unique(tl[order],return_index=True,return_counts=True)
  for st,cn in zip(starts,counts):
   if cn%12:continue
   pick=order[st:st+cn];T=co[tri[pick]];P=np.unique(np.round(T.reshape(-1,3),4),axis=0)
   if len(P)%4 or len(P)<8:continue
   E=T[:,[1,2,0]]-T;L=np.linalg.norm(E,axis=2);leg=np.ones_like(L,bool);leg[np.arange(len(L)),L.argmax(1)]=False;E,L=E[leg],L[leg]
   u=E[L.argmax()]/L.max();side=np.abs(E@u)<.05*L+1e-4;E,L=E[side],L[side]
   if not len(E):continue
   v=E[L.argmax()]/L.max();d1=float(L.max());rest=np.abs(E@v)<.05*L+1e-4
   if not rest.any():continue
   d0=float(L[rest].max());along=P@u;by=np.argsort(along);cut=np.concatenate([[0],np.cumsum(np.diff(along[by])>.005)])
   if (np.bincount(cut)!=4).any():continue
   mid=[P[by[cut==k]].mean(0) for k in range(cut[-1]+1)]
   yield tuple(sorted((d0,d1))),[(mid[k],mid[k+1]) for k in range(len(mid)-1)],face[pick]
 same=lambda a,c:all(abs(x-y)<.003 for x,y in zip(a,c))
 runs=[];gone=0;kerb_skin=None
 for o in list(b.data.objects):
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith(('Finish 0d1116','Cast stone b4b1a8')):continue
  steel=o.data.materials[0].name.startswith('Finish');drop=[]
  for dims,spans,faces in boxes(o):
   long=max(np.linalg.norm(c-a) for a,c in spans)
   if steel and same(dims,BAR) and long>1.:runs+=spans;drop.append(faces)
   elif steel and (same(dims,THIN) and long>1. or same(dims,POST[:2]) and abs(long-POST[2])<.003):drop.append(faces)
   elif not steel and same(dims,KERB) and long>1.:drop.append(faces);kerb_skin=o.data.materials[0]
  if drop:
   bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();out={int(i) for i in np.concatenate(drop)};gone+=len(out)
   bmesh.ops.delete(bm,geom=[bm.faces[i] for i in out],context='FACES');bm.to_mesh(o.data);bm.free()
 if not runs or kerb_skin is None:print('RAILING none found: railing() in approach.js has changed, so it stays as the walk draws it',flush=True);return
 # ---- Shapes. A part is points, their facings, where it lies along its member (u) and what it is (v), and faces.
 bins={}
 def add(skin,P,Q,faces,u=0.,v=0.):
  V,N,U,F,n=bins.setdefault(skin,[[],[],[],[],0]);P=np.asarray(P,float);k=len(P);V.append(P);N.append(np.broadcast_to(np.asarray(Q,float),(k,3)))
  uv=np.empty((k,2));uv[:,0]=u;uv[:,1]=v;U.append(uv);F+=[tuple(i+n for i in f) for f in faces];bins[skin][4]=n+k
 unit=lambda a:a/np.linalg.norm(a)
 def bar(skin,p0,p1,ax,prof,nor=None,v=0.,ends=True,u=None):
  # One cross-section from p0 to p1. `prof` runs anticlockwise seen from p1; with `nor` the sides are round, without flat.
  d=unit(p1-p0);ay=np.cross(d,ax);k=len(prof);ring=prof[:,:1]*ax+prof[:,1:]*ay;uu=(0.,float(np.linalg.norm(p1-p0))) if u is None else u
  if nor is not None:
   q=nor[:,:1]*ax+nor[:,1:]*ay;add(skin,np.concatenate([p0+ring,p1+ring]),np.concatenate([q,q]),[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],np.repeat(uu,k),v)
  else:
   for i in range(k):
    j=(i+1)%k;add(skin,[p0+ring[i],p0+ring[j],p1+ring[j],p1+ring[i]],unit(np.cross(ring[j]-ring[i],d)),[(0,1,2,3)],[uu[0],uu[0],uu[1],uu[1]],v)
  if ends:add(skin,p0+ring,-d,[tuple(range(k-1,-1,-1))],uu[0],v);add(skin,p1+ring,d,[tuple(range(k))],uu[1],v)
 def tube(wide,high,r,seg=5):
  a=np.concatenate([q*math.pi/2+np.arange(seg+1)*math.pi/2/seg for q in range(4)]);cx=np.repeat([wide/2-r,-wide/2+r,-wide/2+r,wide/2-r],seg+1);cy=np.repeat([high/2-r,high/2-r,-high/2+r,-high/2+r],seg+1)
  n=np.stack([np.cos(a),np.sin(a)],1);return np.stack([cx,cy],1)+r*n,n
 def round_(r,n=20,turn=0.):
  a=turn+np.arange(n)*2*math.pi/n;n_=np.stack([np.cos(a),np.sin(a)],1);return n_*r,n_
 def seam(skin,at,out,up,size,rnd,v=0.):
  # A fillet weld along a closed line in a corner: `out` and `up` are the two legs of the corner at each point.
  k=len(at);mid=at.mean(0)
  if np.cross(at-mid,np.roll(at,-1,0)-mid).sum(0)@up.mean(0)<0:at,out,up=at[::-1],out[::-1],up[::-1]
  size=size*(1+rnd.uniform(-.22,.22,k));a=np.linspace(0,math.pi/2,4);rows=[at+out*(size*math.cos(t))[:,None]+up*(size*math.sin(t))[:,None] for t in a]
  P=np.concatenate(rows);Q=np.concatenate([out*math.cos(t)+up*math.sin(t) for t in a]);add(skin,P,Q,[(i+j*k,(i+1)%k+j*k,(i+1)%k+(j+1)*k,i+(j+1)*k) for j in range(3) for i in range(k)],0.,v)
 # ---- The pieces of one run.
 Z=np.array((0.,0.,1.));eye=np.array(pos(*stop['eye']));rnd=np.random.default_rng(29);in_=25.4e-3
 top_p,top_n=tube(3.5*in_,2.5*in_,2*.174*in_);post_p,post_n=tube(2.5*in_,2.5*in_,2*.174*in_,4);pipe_p,pipe_n=round_(1.315*in_/2,18)
 sq=lambda half:np.array([(half,half),(-half,half),(-half,-half),(half,-half)])
 kerb_p=np.array([(.15,0.),(.15,.24),(.13,.26),(-.13,.26),(-.15,.24),(-.15,0.)]);placed=[];counts=dict(posts=0,near=0,splices=0,joints=0)
 runs=[(a,c) if (round(a[1],2),-round(a[0],2))>=(round(c[1],2),-round(c[0],2)) else (c,a) for a,c in runs];runs.sort(key=lambda r:(round(-r[0][1],2),round(r[0][0],2)))
 for k,(a,c) in enumerate(runs):
  a=a-Z*(1.12-.0007*k);c=c-Z*(1.12-.0007*k)   # The line the walk gives railing(): the foot of the kerb. Each run a hair higher, so no two lie in one plane.
  u=unit(c-a);flat=np.array((u[0],u[1],0.));run=float(np.linalg.norm((c-a)[:2]));uh=unit(flat);h=np.cross(Z,uh);w=np.cross(u,h);n=max(1,round(run/2.4));step=float(np.linalg.norm(c-a))/n
  # Kerb: lengths with a joint between them in every second bay, half-way between two posts. u counts posts, v is the drop below the top.
  cuts=[-.15]+[(i+.5)*step for i in range(0,n,2) if n>1]+[n*step+.15];drops=np.array([.26,.02,0.,0.,.02,.26])
  for i in range(len(cuts)-1):
   p0=a+u*(cuts[i]+(.006 if i else 0.));p1=a+u*(cuts[i+1]-(.006 if i<len(cuts)-2 else 0.))
   ring=kerb_p[:,:1]*h+kerb_p[:,1:]*w
   for j in range(5):
    add('kerb',[p0+ring[j],p0+ring[j+1],p1+ring[j+1],p1+ring[j]],unit(np.cross(ring[j+1]-ring[j],u)),[(0,1,2,3)],[cuts[i]/step,cuts[i]/step,cuts[i+1]/step,cuts[i+1]/step],[drops[j],drops[j+1],drops[j+1],drops[j]])
   add('kerb',p0+ring,-u,[(5,4,3,2,1,0)],cuts[i]/step,.1);add('kerb',p1+ring,u,[(0,1,2,3,4,5)],cuts[i+1]/step,.1)
   if i<len(cuts)-2:bar('filler',p1-u*.001,p1+u*.013,h,np.array([(.145,0.),(.145,.238),(.128,.255),(-.128,.255),(-.145,.238),(-.145,0.)]),ends=False);counts['joints']+=1;RAIL_JOINTS.append(p1+u*.006)
  # Top rail: three bays to a length, a splice 150 mm past the post.
  cuts=[-.04]+[i*step+.15 for i in range(3,n,3)]+[n*step+.04]
  for i in range(len(cuts)-1):
   bar('paint',a+Z*1.12+u*(cuts[i]+(.003 if i else 0.)),a+Z*1.12+u*(cuts[i+1]-(.003 if i<len(cuts)-2 else 0.)),h,top_p,top_n,1.,u=(cuts[i],cuts[i+1]))
   if i<len(cuts)-2:bar('paint',a+Z*1.12+u*(cuts[i+1]-.05),a+Z*1.12+u*(cuts[i+1]+.05),h,top_p*np.array([(3.5*in_-.0096)/(3.5*in_),(2.5*in_-.0096)/(2.5*in_)]),top_n,4.,ends=False);counts['splices']+=1
  for y in (.5,.72,.94):bar('paint',a+Z*y,c+Z*y,h,pipe_p,pipe_n,0.)
  for i in range(n+1):
   foot=a+u*(i*step)
   if any(np.linalg.norm(foot-q)<.05 for q in placed):continue   # Two runs that meet end to end share a post.
   placed.append(foot);counts['posts']+=1;near=np.linalg.norm(foot-eye)<far;counts['near']+=near
   seat=foot+Z*(.26/w[2]);plate=seat+w*.02;base_=plate+w*.5*in_;post0=foot+Z*((.28+.5*in_)/w[2]);head=foot+Z*(1.12-1.25*in_)
   # Grout with a sloped shoulder, the base plate, the post.
   lo,hi=sq(.1),sq(.079);g0=seat+lo[:,:1]*u+lo[:,1:]*h;g1=plate+hi[:,:1]*u+hi[:,1:]*h
   for j in range(4):
    j1=(j+1)%4;add('grout',[g0[j],g0[j1],g1[j1],g1[j]],unit(np.cross(g0[j1]-g0[j],g1[j]-g0[j])),[(0,1,2,3)])
   bar('paint',plate,base_,u,sq(3*in_),None,3.);bar('paint',post0-Z*.004,head+Z*.03,uh,post_p,post_n,2.,ends=False)
   if not near:continue
   ring=post_p[:,:1]*uh+post_p[:,1:]*h;out=post_n[:,:1]*uh+post_n[:,1:]*h
   seam('paint',post0+ring,out,np.tile(Z,(len(ring),1)),.006,rnd,3.);seam('paint',head+ring,out,np.tile(-Z,(len(ring),1)),.005,rnd,2.)
   for y in (.5,.72,.94):
    for way in (-1.,1.):
     if (i==0 and way<0) or (i==n and way>0):continue
     at=foot+Z*y+uh*way*(1.25*in_);rim=pipe_n[:,:1]*h+pipe_n[:,1:]*np.cross(uh,h)
     seam('paint',at+rim*(1.315*in_/2),rim,np.tile(uh*way,(len(rim),1)),.004,rnd,0.)
   for sx in (-1,1):
    for sy in (-1,1):
     at=base_+u*(sx*2*in_)+h*(sy*2*in_);tall=rnd.uniform(.008,.024);turn=rnd.uniform(0,math.pi/3)
     wp,wn=round_(1.3125*in_/2,14);bar('zinc',at,at+w*.095*in_,u,wp,wn,0.);hp,_=round_(15/16*in_/math.sqrt(3),6,turn);bar('zinc',at+w*.095*in_,at+w*(.095+35/64)*in_,u,hp,None,1.)
     tp,tn=round_(5/16*in_,10);bar('zinc',at+w*(.095+35/64)*in_,at+w*((.095+35/64)*in_+tall),u,tp,tn,2.)
 # ---- Skins.
 def skin_of(name):m=b.data.materials.new(name);return m,Nodes(m)
 paint,g=skin_of('Railing paint');uv=g.node('SeparateXYZ');g.L.new(g.node('UVMap').outputs[0],uv.inputs[0]);part=uv.outputs[1];up=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],up.inputs[0])
 top=g.span(up.outputs[2],.25,.9,0.,1.,True);cloud=g.noise(2.6,4.,.6,(4,1,7));fine=g.noise(55.,3.,.6,(2,5,3));hand=g.math('MULTIPLY',g.span(part,.5,.9,0.,1.),g.math('MULTIPLY',g.span(part,1.1,1.5,1.,0.),top))
 dust=g.math('MULTIPLY',g.math('MULTIPLY',top,g.span(cloud,.3,.72,.3,1.,True)),g.math('SUBTRACT',1.,g.math('MULTIPLY',hand,.7)))
 low=g.span(part,1.5,2.6,0.,1.);chip=g.math('MULTIPLY',g.span(g.noise(210.,2.,.5,(8,3,1)),.70,.74,0.,1.,True),g.span(g.noise(9.,3.,.6,(1,6,2)),.52,.66,0.,1.,True))
 chip=g.math('MULTIPLY',chip,g.math('ADD',.25,g.math('MULTIPLY',low,.75)));rust=g.mix(g.span(g.noise(30.,2.,.5,(5,5,9)),.4,.6,0.,1.,True),(.085,.078,.072,1),(.115,.040,.016,1))
 col=g.vec('SCALE',(.0135,.0165,.0215),scale=g.math('MULTIPLY',g.span(cloud,.3,.7,.86,1.14),g.span(fine,.3,.7,.95,1.05)));col=g.mix(g.math('MULTIPLY',dust,.40),col,(.150,.140,.122,1));col=g.mix(chip,col,rust)
 rough=g.math('ADD',g.math('ADD',g.span(cloud,.3,.7,.24,.34),g.math('MULTIPLY',dust,.38)),g.math('SUBTRACT',g.math('MULTIPLY',chip,.4),g.math('MULTIPLY',hand,.07)))
 g.set(Base_Color=col,Roughness=rough,Metallic=0.,Normal=g.bump(g.math('SUBTRACT',g.math('MULTIPLY',g.noise(420.,2.,.5),.25),chip),.25,.0004));g.bs.inputs['Specular IOR Level'].default_value=.5
 zinc,g=skin_of('Railing anchors');cloud=g.noise(26.,3.,.6,(3,3,8));age=g.span(g.noise(7.,3.,.6,(6,2,2)),.5,.75,0.,1.,True)
 g.set(Base_Color=g.mix(g.math('MULTIPLY',age,.7),g.vec('SCALE',(.42,.43,.44),scale=g.span(cloud,.3,.7,.8,1.15)),(.16,.075,.035,1)),Metallic=g.math('SUBTRACT',1.,g.math('MULTIPLY',age,.8)),Roughness=g.span(cloud,.3,.7,.42,.62))
 grout,g=skin_of('Railing grout');g.set(Base_Color=g.vec('SCALE',(.36,.35,.33),scale=g.span(g.noise(40.,3.,.6),.3,.7,.85,1.12)),Roughness=.92,Normal=g.bump(g.noise(260.,2.,.5),.5,.001));g.bs.inputs['Specular IOR Level'].default_value=.2
 filler,g=skin_of('Railing joint filler');g.set(Base_Color=g.vec('SCALE',(.075,.070,.064),scale=g.span(g.noise(90.,2.,.5),.3,.7,.7,1.3)),Roughness=.95);g.bs.inputs['Specular IOR Level'].default_value=.1
 # The kerb keeps the cast stone it had (real_stone has run) and takes the marks of the posts: rust and rain down both
 # faces under every base plate, wet dirt along the foot, and a little soot on top.
 kerb=kerb_skin.copy();kerb.name='Railing kerb';g=Nodes(kerb);old=g.colour();uv=g.node('SeparateXYZ');g.L.new(g.node('UVMap').outputs[0],uv.inputs[0]);along,drop=uv.outputs[0],uv.outputs[1]
 off=g.math('MULTIPLY',g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('ADD',along,.5)),.5)),2.4);wob=g.noise(5.,3.,.6,(1,9,4));thin_=g.noise(70.,2.,.5,(7,1,3))
 run_=g.math('MULTIPLY',g.span(g.math('ADD',off,g.math('MULTIPLY',g.math('SUBTRACT',wob,.5),.12)),.035,.105,1.,0.,True),g.math('MULTIPLY',g.span(drop,.004,.03,0.,1.,True),g.span(drop,.03,.26,1.,.35)))
 run_=g.math('MULTIPLY',run_,g.span(thin_,.25,.75,.45,1.));foot=g.math('MULTIPLY',g.span(drop,.16,.26,0.,1.,True),g.span(wob,.3,.7,.35,1.))
 stain=g.mix(g.math('MULTIPLY',run_,.78),(1.,1.,1.,1),(.50,.36,.24,1));stain=g.vec('SCALE',stain,scale=g.math('SUBTRACT',1.,g.math('MULTIPLY',foot,.34)))
 g.set(Base_Color=g.vec('MULTIPLY',old if isinstance(old,b.types.NodeSocket) else tuple(old[:3]),stain))
 skins=dict(paint=paint,zinc=zinc,grout=grout,filler=filler,kerb=kerb);faces=0
 for name,(V,N,U,F,n) in bins.items():
  me=b.data.meshes.new('Railing '+name);me.from_pydata(np.concatenate(V).tolist(),[],F);me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));U=np.concatenate(U)
  ix=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',ix);me.uv_layers.new(name='UV').data.foreach_set('uv',U[ix].astype(np.float32).ravel());me.update()
  me.normals_split_custom_set_from_vertices(np.concatenate(N).tolist());stand(me,skins[name],None,'Railing '+name);faces+=len(F)
 print('RAILING',len(runs),'runs,',counts['posts'],'posts,',int(counts['near']),'of them near with nuts and welds,',counts['splices'],'splices,',counts['joints'],'kerb joints,',faces,'faces for',gone,'taken out',flush=True)

def parts_of(o):
 # What hangs together in a mesh the export has merged: its corners low and high, and its faces.
 me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);co=co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 me.calc_loop_triangles();t=len(me.loop_triangles);tri=np.empty(t*3,np.int32);me.loop_triangles.foreach_get('vertices',tri);tri=tri.reshape(-1,3);face=np.empty(t,np.int32);me.loop_triangles.foreach_get('polygon_index',face)
 key,inv=np.unique(np.round(co,4),axis=0,return_inverse=True);inv=inv.ravel();lab=np.arange(len(key));q=inv[tri]
 while True:
  new=lab.copy();low=lab[q].min(1)
  for k in range(3):np.minimum.at(new,q[:,k],low)
  new=new[new]
  if (new==lab).all():break
  lab=new
 tl=lab[q[:,0]];order=np.argsort(tl,kind='stable');_,starts,counts=np.unique(tl[order],return_index=True,return_counts=True)
 for st,cn in zip(starts,counts):
  pick=order[st:st+cn];P=key[np.unique(q[pick])];yield P.min(0),P.max(0),face[pick]

def real_lamps():
 # The street lamps of the boulevard and the parking fields (pole() in approach.js). The walk draws one as a ten-sided
 # stick on a cone, with flat bars for arms and a lit cream plate for a lamp, and the bars of its banners end a hand
 # short of the pole. Here each one is a pole a maker lists, standing on its own foundation at the same place:
 #   pole      Hapco RTS30B80-4, a 30 ft round tapered steel pole: 8.0 in at the butt, 3.8 in at the top (.14 in to the
 #             foot), an 11 in square base plate, an 11 to 12 in bolt circle, a 4 x 6-1/2 in handhole with a cover and
 #             one stainless screw (its middle 18 in up, as Current's RTS-A sheet has it), welded to the plate all round
 #   anchors   four 1 in galvanized anchor bolts that stand 4-7/8 in out of the concrete, each with two hex nuts (1-1/2 in
 #             across flats, 55/64 in high, ASME B18.2.2) and two 2 in washers: the plate rides on the lower nuts
 #   pier      a cast foundation 24 in across that stands 4 in out of the lawn, its rim chamfered 3/4 in
 #   arms      NPS 2 pipe (2-3/8 in outside, ASME B36.10) both ways from a sleeve of NPS 4 pipe over the pole top
 #   heads     Lithonia D-Series Size 0 on its mast arm adapter: 26.18 x 14.06 in, 2.26 in high at the rim, 7.59 in at
 #             the arm, 32.17 in long with the adapter, 40 LEDs. They are dark: a street lamp is off at noon
 #   banners   each bar is a 1 in rod from a bracket on the pole, held by two steel bands
 # Black powder coat with dust on what faces up, dirt and chips low down, zinc that has dulled, concrete with soil at
 # its foot. `WITHOUT=streetlight` leaves the lamps of the walk, to compare.
 if 'streetlight' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;Z=np.array((0.,0.,1.));unit=lambda a:np.asarray(a,float)/np.linalg.norm(a);same=lambda a,c:all(abs(x-y)<.004 for x,y in zip(a,c))
 parts=parts_of
 found=[];poles=[]
 for o in list(b.data.objects):
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith(('Finish 0d1116','LED warm street')):continue
  led=o.data.materials[0].name.startswith('LED')
  for lo,hi,faces in parts(o):
   d=hi-lo;mid=(lo+hi)/2;size=(*sorted(d[:2]),d[2])
   kind=('led' if same(size,(.22,.6,.026)) else None) if led else 'pole' if same(size[:2],(.48,.48)) and d[2]>6. else 'arm' if same(size,(.08,1.58,.07)) else 'head' if same(size,(.3,.72,.07)) else 'bar' if same(size,(.07,.98,.06)) else None
   if kind=='pole':poles.append(mid[:2])
   if kind:found.append((kind,o,mid,faces))
 if not poles:print('STREET LAMPS none found: pole() in approach.js has changed, so they stay as the walk draws them',flush=True);return
 at=np.array(poles);drop={};mine=[dict(arms=[],bars=[]) for _ in poles]
 for kind,o,mid,faces in found:
  k=int(np.argmin(np.linalg.norm(at-mid[:2],axis=1)));off=mid[:2]-at[k];far=float(np.linalg.norm(off))
  if far>2.2:continue
  drop.setdefault(o.name,[]).append(faces)
  if kind=='arm':mine[k]['arms'].append(np.array((*unit(off),0.)))
  if kind=='bar':mine[k]['bars'].append((np.array((*unit(off),0.)),far+.49,float(mid[2])))
 gone=0
 for name,fs in drop.items():
  o=b.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();out={int(i) for i in np.concatenate(fs)};gone+=len(out)
  bmesh.ops.delete(bm,geom=[bm.faces[i] for i in out],context='FACES');bm.to_mesh(o.data);bm.free()
 b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get()
 # ---- Shapes. A part is points, their facings, a height for the dirt (v) and faces.
 bins={}
 def add(skin,P,Q,faces,v=0.,u=0.):
  V,N,U,F,n=bins.setdefault(skin,[[],[],[],[],0]);P=np.asarray(P,float).reshape(-1,3);k=len(P);V.append(P);N.append(np.broadcast_to(np.asarray(Q,float),(k,3)))
  uv=np.empty((k,2));uv[:,0]=u;uv[:,1]=v;U.append(uv);F+=[tuple(i+n for i in f) for f in faces];bins[skin][4]=n+k
 def frame(w):
  w=unit(w);ax=unit(np.cross(w,Z if abs(w[2])<.9 else (1.,0.,0.)));return w,ax,np.cross(w,ax)
 def spin(skin,c,w,rows,n=32,v=None,cap=0):
  # Rows of (radius, how far along the axis, facing out, facing along) joined into a skin turned round the axis w.
  w,ax,ay=frame(w);a=np.arange(n)*2*math.pi/n;rad=np.outer(np.cos(a),ax)+np.outer(np.sin(a),ay);P=[];Q=[];H=[]
  for r,h,qo,qa in rows:
   q=math.hypot(qo,qa);P.append(c+w*h+rad*r);Q.append(rad*(qo/q)+w*(qa/q));H.append(np.full(n,h))
  F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rows)-1) if abs(rows[j][0]-rows[j+1][0])+abs(rows[j][1]-rows[j+1][1])>1e-7 for i in range(n)]
  add(skin,np.concatenate(P),np.concatenate(Q),F,np.concatenate(H) if v is None else v)
  if cap:r,h=rows[-1][:2];add(skin,c+w*h+rad*r,w,[tuple(range(n))],h if v is None else v)
 def nut(c,af,h,turn):
  r=af/math.sqrt(3);a=turn+np.arange(6)*math.pi/3;ring=np.stack([np.cos(a)*r,np.sin(a)*r,np.zeros(6)],1)
  for i in range(6):
   j=(i+1)%6;add('zinc',[c+ring[i],c+ring[j],c+ring[j]+Z*h,c+ring[i]+Z*h],unit(ring[i]+ring[j]),[(0,1,2,3)])
  add('zinc',c+Z*h+ring,Z,[tuple(range(6))])
 def box(skin,c,ax,ay,az,hx,hy,hz,v=0.):
  for d0,d1,d2,h0,h1,h2 in ((ax,ay,az,hx,hy,hz),(ay,az,ax,hy,hz,hx),(az,ax,ay,hz,hx,hy)):
   for sgn in (1.,-1.):
    p=c+d0*h0*sgn;e1=d1*h1*sgn;e2=d2*h2;add(skin,[p-e1-e2,p+e1-e2,p+e1+e2,p-e1+e2],d0*sgn,[(0,1,2,3)],v)
 def prism(skin,c,ax,ay,az,line,h0,h1,v=0.,flat=False):
  # An outline in (ax, ay), anticlockwise seen from az, pushed from h0 to h1 along az. Round sides unless `flat`.
  line=np.asarray(line,float);k=len(line);ring=np.outer(line[:,0],ax)+np.outer(line[:,1],ay)
  if flat:
   for i in range(k):
    j=(i+1)%k;e=line[j]-line[i];add(skin,[c+ring[i]+az*h0,c+ring[j]+az*h0,c+ring[j]+az*h1,c+ring[i]+az*h1],unit(ax*e[1]-ay*e[0]),[(0,1,2,3)],v)
  else:
   e=np.roll(line,-1,0)-np.roll(line,1,0);q=np.outer(e[:,1],ax)-np.outer(e[:,0],ay);q/=np.linalg.norm(q,axis=1)[:,None]
   add(skin,np.concatenate([c+ring+az*h0,c+ring+az*h1]),np.concatenate([q,q]),[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],v)
  add(skin,c+ring+az*h1,az,[tuple(range(k))],v);add(skin,c+ring+az*h0,-az,[tuple(range(k-1,-1,-1))],v)
 def rrect(hx,hy,r,seg=4):
  a=np.concatenate([q*math.pi/2+np.arange(seg+1)*math.pi/2/seg for q in range(4)]);cx=np.repeat([hx-r,-hx+r,-hx+r,hx-r],seg+1);cy=np.repeat([hy-r,hy-r,-hy+r,-hy+r],seg+1)
  return np.stack([cx+r*np.cos(a),cy+r*np.sin(a)],1)
 rnd=np.random.default_rng(31);LONG=30*12*in_;heads=rods=0;rad=lambda h:4*in_-.07/12*(h-in_)   # The shaft's radius, h above the underside of the plate.
 for k,(x,y) in enumerate(poles):
  hit,loc,*_=s.ray_cast(dep,Vector((x,y,1.2)),Vector((0,0,-1)));ground=float(loc.z) if hit and -.5<loc.z<1. else 0.
  arms=mine[k]['arms'] or [np.array((1.,0.,0.))];d=arms[0]*(1. if arms[0][0]+arms[0][1]>0 else -1.);sd=np.cross(Z,d);G=np.array((x,y,ground));top=4*in_;B=G+Z*(top+1.284*in_)
  # The pier, the anchors, the plate, the shaft with its weld and its handhole.
  spin('pier',G,Z,[(12*in_,-.08,1,0),(12*in_,top-.019,1,0),(12*in_,top-.019,1,1),(12*in_-.019,top,1,1)],48,cap=1)
  for sx in (-1,1):
   for sy in (-1,1):
    c=G+Z*top+(d*sx+sd*sy)*(11.5/2/math.sqrt(2)*in_);lift=.3*in_
    spin('zinc',c,Z,[(.5*in_,0.,1,0),(.5*in_,4.875*in_,1,0)],14,cap=1);nut(c+Z*lift,1.5*in_,55/64*in_,rnd.uniform(0,1.05))
    spin('zinc',c+Z*(lift+55/64*in_),Z,[(1*in_,0.,1,0),(1*in_,.125*in_,1,0)],18,cap=1);spin('zinc',c+Z*(2.284*in_),Z,[(1*in_,0.,1,0),(1*in_,.125*in_,1,0)],18,cap=1)
    nut(c+Z*(2.409*in_),1.5*in_,55/64*in_,rnd.uniform(0,1.05))
  box('paint',B+Z*.5*in_,d,sd,Z,5.5*in_,5.5*in_,.5*in_,0.)
  spin('paint',B,Z,[(rad(in_),in_,1,.0058),(rad(in_+LONG),in_+LONG,1,.0058)],40)
  spin('paint',B,Z,[(4*in_+.009,in_,.5,.87),(4*in_+.0042,in_+.0042,.71,.71),(4*in_,in_+.009,.87,.5)],40)
  z0,hw,hh,rows,cols=18*in_,2.3*in_,3.55*in_,15,7;P=[];Q=[];H=[];edge=[]
  for j in range(rows):
   zz=(-.985+1.97*j/(rows-1))*hh;e=abs(zz)-(hh-hw);sw=hw if e<=0 else math.sqrt(max(hw*hw-e*e,1e-8));r=rad(z0+zz)+.007
   for i in range(cols):
    th=(-1+2*i/(cols-1))*sw/r;q=d*math.cos(th)+sd*math.sin(th);P.append(B+q*r+Z*(z0+zz));Q.append(q);H.append(z0+zz)
    if i in (0,cols-1):
     t=(sd*math.cos(th)-d*math.sin(th))*(1 if i else -1);edge.append((B+q*r+Z*(z0+zz),B+q*(r-.009)+Z*(z0+zz),unit(t*(sw/hw)+Z*(math.copysign(max(e,0.),zz)/hw)),z0+zz))
  add('paint',P,Q,[(j*cols+i,j*cols+i+1,(j+1)*cols+i+1,(j+1)*cols+i) for j in range(rows-1) for i in range(cols-1)],np.array(H),1.)
  for side in (0,1):
   run=edge[side::2]
   for (a0,a1,n0,h0),(c0,c1,n1,h1) in zip(run,run[1:]):add('paint',[a0,a1,c1,c0] if side else [a1,a0,c0,c1],[n0,n0,n1,n1],[(0,1,2,3)],[h0,h0,h1,h1])
  spin('zinc',B+d*(rad(z0)+.007)+Z*z0,d,[(.0075,0.,1,0),(.0075,.004,1,0)],10,cap=1)
  # The sleeve over the pole top, and from it an arm, an adapter and a head each way the walk has one.
  T=B+Z*(in_+LONG);A=T-Z*3*in_;spin('paint',T,Z,[(1.95*in_,-6*in_,0,-1),(2.25*in_,-6*in_,0,-1),(2.25*in_,-6*in_,1,0),(2.25*in_,.006,1,0)],28,v=9.,cap=1)
  for a in arms:
   w=np.cross(Z,a);low,rim,high=-.1368,-.0794,.056;heads+=1
   spin('paint',A,a,[(1.1875*in_,2.1*in_,1,0),(1.1875*in_,1.02,1,0)],20,v=9.);box('paint',A+a*1.044,a,w,Z,.076,.046,.056,9.)
   prism('paint',A,a,Z,-w,[(1.12,rim-.002),(1.42,rim-.002),(1.235,high),(1.12,high)],-.089,.089,9.,flat=True)
   prism('paint',A+a*1.4525,a,w,Z,rrect(.3325,.1786,.03),low,rim,9.)
   for side in (-1,1):
    c=A+a*1.506+w*side*.0737+Z*(low-.0006);add('lens',[c-a*.0508-w*.0635,c-a*.0508+w*.0635,c+a*.0508+w*.0635,c+a*.0508-w*.0635],-Z,[(0,1,2,3)],[0,0,4,4],[0,5,5,0])
  # A banner hangs between two rods. Each rod runs from a bracket on the pole, and two bands hold the brackets of a pair.
  banded=set()
  for a,reach,z in mine[k]['bars']:
   z=z-.035 if z>7 else z+.035;h=z-B[2];c=np.array((x,y,z));r=rad(h);rods+=1
   spin('paint',c,a,[(.5*in_,r-.004,1,0),(.5*in_,reach,1,0)],14,v=9.,cap=1);box('paint',c+a*(r+.018),a,np.cross(Z,a),Z,.025,.032,.076,9.)
   if round(z,2) not in banded:
    banded.add(round(z,2))
    for up in (-.05,.05):spin('zinc',c+Z*up,Z,[(rad(h+up)+.0015,-.0095,1,0),(rad(h+up)+.0015,.0095,1,0)],40)
 # ---- Skins.
 def skin_of(name):m=b.data.materials.new(name);return m,Nodes(m)
 paint,g=skin_of('Street lamp paint');uv=g.node('SeparateXYZ');g.L.new(g.node('UVMap').outputs[0],uv.inputs[0]);high=uv.outputs[1];up=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],up.inputs[0])
 top=g.span(up.outputs[2],.25,.9,0.,1.,True);cloud=g.noise(2.6,4.,.6,(4,1,7));fine=g.noise(55.,3.,.6,(2,5,3));low=g.span(high,.02,.6,1.,0.,True)
 dust=g.math('MAXIMUM',g.math('MULTIPLY',top,g.span(cloud,.3,.72,.3,1.,True)),g.math('MULTIPLY',low,g.span(g.noise(14.,3.,.6,(5,2,8)),.3,.75,.1,.75,True)))
 chip=g.math('MULTIPLY',g.math('MULTIPLY',g.span(g.noise(210.,2.,.5,(8,3,1)),.70,.74,0.,1.,True),g.span(g.noise(9.,3.,.6,(1,6,2)),.5,.66,0.,1.,True)),g.span(high,0.,.4,1.,0.))
 rust=g.mix(g.span(g.noise(30.,2.,.5,(5,5,9)),.4,.6,0.,1.,True),(.085,.078,.072,1),(.115,.040,.016,1))
 col=g.vec('SCALE',(.0135,.0165,.0215),scale=g.math('MULTIPLY',g.math('MULTIPLY',g.span(cloud,.3,.7,.86,1.14),g.span(fine,.3,.7,.95,1.05)),g.span(uv.outputs[0],0.,1.,1.,1.45)));col=g.mix(g.math('MULTIPLY',dust,.42),col,(.150,.140,.122,1));col=g.mix(chip,col,rust)
 rough=g.math('ADD',g.math('ADD',g.span(cloud,.3,.7,.26,.36),g.math('MULTIPLY',dust,.38)),g.math('MULTIPLY',chip,.4));e=g.node('Bevel',samples=2);e.inputs[0].default_value=.0025
 g.set(Base_Color=col,Roughness=rough,Metallic=0.,Normal=g.bump(g.math('SUBTRACT',g.math('MULTIPLY',g.noise(420.,2.,.5),.25),chip),.25,.0004,under=e.outputs[0]));g.bs.inputs['Specular IOR Level'].default_value=.5
 zinc,g=skin_of('Street lamp anchors');cloud=g.noise(26.,3.,.6,(3,3,8));age=g.span(g.noise(7.,3.,.6,(6,2,2)),.5,.75,0.,1.,True)
 g.set(Base_Color=g.mix(g.math('MULTIPLY',age,.45),g.vec('SCALE',(.42,.43,.44),scale=g.span(cloud,.3,.7,.8,1.15)),(.16,.075,.035,1)),Metallic=g.math('SUBTRACT',1.,g.math('MULTIPLY',age,.6)),Roughness=g.span(cloud,.3,.7,.42,.62))
 pier,g=skin_of('Street lamp pier');uv=g.node('SeparateXYZ');g.L.new(g.node('UVMap').outputs[0],uv.inputs[0]);cloud=g.noise(3.,4.,.6,(2,9,4));fine=g.noise(60.,3.,.6,(7,3,1));holes=g.span(g.noise(140.,2.,.5,(4,4,6)),.72,.78,0.,1.,True)
 foot=g.math('MULTIPLY',g.span(uv.outputs[1],.0,.05,1.,0.,True),g.span(g.noise(9.,3.,.6,(3,1,5)),.25,.7,.35,1.,True))
 col=g.vec('SCALE',(.40,.39,.365),scale=g.math('MULTIPLY',g.span(cloud,.3,.7,.8,1.14),g.span(fine,.3,.7,.93,1.07)));col=g.mix(g.math('MULTIPLY',foot,.6),col,(.15,.12,.08,1));col=g.mix(g.math('MULTIPLY',holes,.5),col,(.2,.2,.19,1))
 g.set(Base_Color=col,Roughness=.9,Normal=g.bump(g.math('SUBTRACT',g.math('MULTIPLY',fine,.4),holes),.5,.0012));g.bs.inputs['Specular IOR Level'].default_value=.25
 # The lens sheet of a head: a pale board, a yellow LED under each clear dome, four rows of five to a side.
 lens,g=skin_of('Street lamp lens');uv=g.node('SeparateXYZ');g.L.new(g.node('UVMap').outputs[0],uv.inputs[0]);fu=g.math('SUBTRACT',g.math('FRACT',uv.outputs[0]),.5);fv=g.math('SUBTRACT',g.math('FRACT',uv.outputs[1]),.5)
 far=g.math('SQRT',g.math('ADD',g.math('MULTIPLY',fu,fu),g.math('MULTIPLY',fv,fv)));led=g.span(g.math('MAXIMUM',g.math('ABSOLUTE',fu),g.math('ABSOLUTE',fv)),.08,.11,1.,0.);dome=g.span(far,.3,.46,1.,0.,True)
 g.set(Base_Color=g.mix(led,(.56,.57,.56,1),(.78,.60,.10,1)),Roughness=g.math('SUBTRACT',.5,g.math('MULTIPLY',dome,.4)),Metallic=0.,Normal=g.bump(dome,.8,.004));g.bs.inputs['Coat Weight'].default_value=.6;g.bs.inputs['Coat Roughness'].default_value=.05
 skins=dict(paint=paint,zinc=zinc,pier=pier,lens=lens);faces=0
 for name,(V,N,U,F,n) in bins.items():
  me=b.data.meshes.new('Street lamp '+name);me.from_pydata(np.concatenate(V).tolist(),[],F);me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));U=np.concatenate(U)
  ix=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',ix);me.uv_layers.new(name='UV').data.foreach_set('uv',U[ix].astype(np.float32).ravel());me.update()
  me.normals_split_custom_set_from_vertices(np.concatenate(N).tolist());stand(me,skins[name],None,'Street lamp '+name);faces+=len(F)
 print('STREET LAMPS',len(poles),'poles,',heads,'heads,',rods,'banner rods,',faces,'faces for',gone,'taken out',flush=True)

def real_kerb():
 # The kerb round the median of the boulevard. The walk builds the median as one box 22 cm high with the lawn laid on
 # it (approach.js), so its kerb is a pale band 20 cm wide with a knife edge, 178 m long without a joint. At
 # `boulevard` it lies 1.75 m from the visitor. Here it is cast the way a kerb is cast, on the same line and to the
 # same height:
 #   section  8 in wide at the foot; the face leans back 1 in; the front edge is rounded to 1 in; the top stands 19 cm
 #            above the road, as the walk has it
 #   joints   a contraction joint about every 10 ft and an expansion joint with a 1/2 in filler board about every
 #            90 ft; none is sealed, because this kerb has no gutter cast on it
 #   finish   a light broom finish with the brush marks along the kerb line, a smooth band where the edger ran, a
 #            formed face with blow holes; the line wavers a few millimetres, within 1/4 in under a 10 ft straightedge
 #   wear     road spray and tire rubber on the face, rain streaks under the top edge, dirt in the joints and under
 #            them, a hair crack across one piece in five, soil where the lawn lies against it and silt at its foot
 # The round noses of the median are cast with it. WITHOUT=median leaves the box of the walk, to compare.
 if 'median' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;LEAN,EDGE,PITCH,EVERY,GROOVE,LIP=1*in_,1*in_,120*in_,9,1.5*in_,.003;HALF={'g':.0025,'x':.25*in_}
 Z=np.array((0.,0.,1.));rnd=np.random.default_rng(53);box=lawn=None
 for o in list(b.data.objects):
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith(('Cast stone','Mown lawn')):continue
  stone=o.data.materials[0].name.startswith('Cast')
  for lo,hi,faces in parts_of(o):
   d=hi-lo
   if d[1]<60.:continue
   if stone and abs(d[0]-6.)<.02 and abs(d[2]-.22)<.004:box=(o,lo,hi,faces)
   if not stone and abs(d[0]-5.6)<.02 and abs(d[2]-.03)<.004:lawn=(lo,hi)
 if not box or not lawn:print('MEDIAN KERB none found: the median of the boulevard in approach.js has changed, so it stays as the walk draws it',flush=True);return
 o,lo,hi,faces=box;bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();gone={int(i) for i in faces}
 bmesh.ops.delete(bm,geom=[bm.faces[i] for i in gone],context='FACES');bm.to_mesh(o.data);bm.free()
 b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get()
 X0,X1,TOP=float(lo[0]),float(hi[0]),float(hi[2]);R=(X1-X0)/2;XC=(X0+X1)/2;YS,YN=float(lo[1])+R,float(hi[1])-R;BAND=float(lawn[0][0])-X0;LAWN=float(lawn[1][2]);BACK=BAND+.012
 hit,loc,*_=s.ray_cast(dep,Vector((X1+.3,(YS+YN)/2,TOP+.3)),Vector((0,0,-1)));ROAD=float(loc.z) if hit and 0.<loc.z<TOP-.1 else .03;H=TOP-ROAD
 # The line of the kerb, once round: the east side northward, the north nose, the west side southward, the south nose.
 LS=YN-YS;LA=math.pi*R
 runs=[('line',np.array((X1,YS,0.)),np.array((0.,1.,0.)),np.array((1.,0.,0.)),LS),('arc',np.array((XC,YN,0.)),0.,R,LA),
       ('line',np.array((X0,YN,0.)),np.array((0.,-1.,0.)),np.array((-1.,0.,0.)),LS),('arc',np.array((XC,YS,0.)),math.pi,R,LA)]
 def along_(run,S):
  # Points on the foot of the kerb face, the way the kerb runs there and the way out to the road.
  S=np.atleast_1d(np.asarray(S,float))
  if run[0]=='line':return run[1]+np.outer(S,run[2]),np.tile(run[2],(len(S),1)),np.tile(run[3],(len(S),1))
  a=run[2]+S/run[3];n=np.stack([np.cos(a),np.sin(a),np.zeros(len(S))],1);return run[1]+n*run[3],np.stack([-np.sin(a),np.cos(a),np.zeros(len(S))],1),n
 ph=rnd.uniform(0,6.28,6)
 def waver(S):
  # No kerb is laid to a ruler: a few millimetres out and in, up and down, slowly.
  S=np.asarray(S,float);return .003*np.sin(S*.86+ph[0])+.0015*np.sin(S*2.17+ph[1])+.0006*np.sin(S*7.9+ph[2]),.0025*np.sin(S*.71+ph[3])+.0012*np.sin(S*2.6+ph[4])+.0005*np.sin(S*9.3+ph[5])
 # The section: points (out from the foot of the face, up), their facings, and how far each lies from the front edge
 # (unrolled: below zero on top, above zero down the face).
 tilt=math.atan2(LEAN,H-EDGE);arc=np.linspace(0.,math.pi/2-tilt,7);tc=-LEAN-EDGE;nf=np.array((math.cos(tilt),math.sin(tilt)))
 E=np.array((tc+EDGE*nf[0],TOP-EDGE+EDGE*nf[1]));down=np.array((0.,ROAD))-E;down/=np.linalg.norm(down);B=np.array((0.,ROAD))+down*(.05/abs(down[1]))
 P0=np.array([(-BACK,TOP-.03),(-BACK,TOP),(-BACK,TOP)]+[(tc+EDGE*math.sin(x),TOP-EDGE+EDGE*math.cos(x)) for x in arc]+[tuple(B)])
 N0=np.array([(-1.,0.),(-1.,0.),(0.,1.)]+[(math.sin(x),math.cos(x)) for x in arc]+[tuple(nf)])
 Q0=np.array([-(tc+BACK)-.03,-(tc+BACK),-(tc+BACK)]+[EDGE*x for x in arc]+[EDGE*arc[-1]+float(np.linalg.norm(B-E))]);K=len(P0);QUADS=[i for i in range(K-1) if i!=1]
 def ring(sink):
  P=P0-N0*sink
  if sink>EDGE*.8:
   e=E-nf*sink;P[3:3+len(arc)]=e+down*((TOP-sink-e[1])/down[1])   # Deep in a joint the rounded edge has closed to a corner.
  return P
 bins={k:[[],[],[],[],0] for k in ('kerb','filler','soil','silt')}
 def add(skin,P,Q,A,faces):
  V,N,U,F,n=bins[skin];P=np.asarray(P,float).reshape(-1,3);V.append(P);N.append(np.asarray(Q,float).reshape(-1,3));U.append(np.asarray(A,float).reshape(len(P),-1));F.extend(tuple(i+n for i in f) for f in faces);bins[skin][4]=n+len(P)
 def rows_(run,soff,stations,pour,crack,s0):
  # Sections one after the other. A station: where, how far sunk, which way its facing leans, metres to the nearest joint.
  S=np.array([st[0] for st in stations]);C,T,Nn=along_(run,S);dn,dz=waver(soff+S);out=[]
  for j,(at,sink,lean,near) in enumerate(stations):
   P=ring(sink);X=C[j]+np.outer(P[:,0]+dn[j],Nn[j])+np.outer(P[:,1]+dz[j],Z);Q=np.outer(N0[:,0],Nn[j])+np.outer(N0[:,1],Z)
   if lean:Q=Q+T[j]*lean;Q=Q/np.linalg.norm(Q,axis=1)[:,None]
   out.append((X,Q,np.column_stack([Q0,np.full(K,soff+at),np.full(K,near),np.full(K,pour),P0[:,0]+BAND,P0[:,1]-ROAD,np.full(K,at-s0),np.full(K,crack)]),T[j]))
  return out
 def length_(skin,rows):
  for (Xa,Qa,Aa,_),(Xb,Qb,Ab,_) in zip(rows,rows[1:]):add(skin,np.concatenate([Xa,Xb]),np.concatenate([Qa,Qb]),np.concatenate([Aa,Ab]),[(i,i+1,i+1+K,i+K) for i in QUADS])
 def cap(row,way):
  X,Q,A,t=row;keep=[0,1]+list(range(3,K));pts=np.vstack([X[keep],(X[0]-Z*(H+.02))[None]]);m=len(pts);order=list(range(m))
  if float(sum(np.cross(pts[i],pts[(i+1)%m]) for i in range(m))@t)*way<0:order.reverse()
  add('kerb',pts,np.tile(t*way,(m,1)),np.vstack([A[keep],A[:1]]),[tuple(order)])
 count=dict(pieces=0,grooves=0,boards=0,cracks=0);soff=0.
 for r,run in enumerate(runs):
  L=run[4];m=max(1,round(L/PITCH));step=.75 if run[0]=='line' else .2;first=(5,0,2,0)[r];pour=rnd.random()
  marks=[(L*j/m,'x' if run[0]=='line' and j%EVERY==first else 'g') for j in range(m)]+[(L,'g')]
  for (sa,ka),(sb,kb) in zip(marks,marks[1:]):
   if ka=='x':pour=rnd.random()
   a0,a1=sa+HALF[ka],sb-HALF[kb];crack=rnd.random();near=lambda at:min(at-a0,a1-at)
   st=[(a0,LIP,-1.,0.)]+[(at,0.,0.,near(at)) for at in np.linspace(a0+LIP,a1-LIP,max(2,int(math.ceil((a1-a0)/step))+1))]+[(a1,LIP,1.,0.)]
   rows=rows_(run,soff,st,pour,crack,a0);length_('kerb',rows);cap(rows[0],-1.);cap(rows[-1],1.);count['pieces']+=1;count['cracks']+=crack<.2
   # The bottom of a groove, and in an expansion joint the filler board, 6 mm down.
   if ka=='g':length_('kerb',rows_(run,soff,[(sa-HALF['g']-.001,GROOVE,0.,0.),(sa+HALF['g']+.001,GROOVE,0.,0.)],.5,1.,sa));count['grooves']+=1
   else:length_('filler',rows_(run,soff,[(sa-HALF['x']-.001,.006,0.,0.),(sa+HALF['x']+.001,.006,0.,0.)],.5,1.,sa));count['boards']+=1
  if run[0]=='line':
   # Soil and thatch where the lawn lies against the back of the kerb: the turf stands 2 cm above the concrete.
   S=np.arange(.2,L-.2,.04);n=len(S);C,T,Nn=along_(run,S);dn,dz=waver(soff+S);knots=np.arange(0.,L+.2,.13);wide=np.interp(S,knots,.006+.034*rnd.random(len(knots))**1.5);lift=TOP+dz+(LAWN-TOP)*np.interp(S,knots,rnd.uniform(.5,.9,len(knots)))
   P=np.stack([C-Nn*(BAND+.015)+Z*(LAWN-.003),C+Nn*(.35*wide-BAND)[:,None]+np.outer(lift,Z),C+Nn*(wide-BAND)[:,None]+np.outer(TOP+dz+.0004,Z)],1)
   Q=np.stack([np.tile(Z,(n,1)),Nn*.45+Z*.9,Nn*.8+Z*.6],1);Q/=np.linalg.norm(Q,axis=2)[...,None]
   add('soil',P,Q,np.zeros((n*3,8)),[(j*3+i,j*3+i+1,j*3+i+4,j*3+i+3) for j in range(n-1) for i in (0,1)])
   # Silt and grit in patches at the foot of the face, where the sweeper does not reach.
   S=np.arange(0.,L,.05);n=len(S);C,T,Nn=along_(run,S);dn,dz=waver(soff+S);knots=np.arange(0.,L+.5,.4);wide=np.interp(S,knots,.004+.055*np.clip((rnd.random(len(knots))-.35)*1.6,0.,1.)**1.3);tall=np.minimum(.007,wide*.22)
   P=np.stack([C+Nn*(dn-.004)[:,None]+np.outer(ROAD+tall,Z),C+Nn*(dn+wide*.45)[:,None]+np.outer(ROAD+tall*.45+.0006,Z),C+Nn*(dn+wide)[:,None]+np.outer(np.full(n,ROAD+.0006),Z)],1)
   Q=np.stack([Nn*.3+Z,Nn*.25+Z,np.tile(Z,(n,1))],1);Q/=np.linalg.norm(Q,axis=2)[...,None]
   add('silt',P,Q,np.zeros((n*3,8)),[(j*3+i,j*3+i+1,j*3+i+4,j*3+i+3) for j in range(n-1) for i in (0,1)])
  soff+=L
 # The noses are paved inside the kerb, a little under its top.
 for C_,a0,way in ((np.array((XC,YN,0.)),0.,1.),(np.array((XC,YS,0.)),math.pi,-1.)):
  a=a0+np.linspace(0.,math.pi,41);rc=R-BAND-.006;end=float(lawn[1][1])-.03 if way>0 else float(lawn[0][1])+.03
  P=np.concatenate([C_+np.stack([np.cos(a),np.sin(a),np.zeros(41)],1)*rc,[(XC-way*rc,end,0.),(XC+way*rc,end,0.)]])+Z*(TOP-.006)
  add('kerb',P,np.tile(Z,(43,1)),np.column_stack([np.full(43,-.12),P[:,0],np.full(43,9.),np.full(43,.5),np.full(43,.5),np.full(43,H),np.zeros(43),np.ones(43)]),[tuple(range(43))])
 # ---- Skins. The concrete knows of a point: how far it is from the front edge and along the kerb (UV), how far from
 # the nearest joint and which pour it is (Joint), how far from the lawn and how high above the road (Back), and
 # where in its piece it lies, with a number that says whether the piece has cracked (Piece).
 kerb=b.data.materials.new('Median kerb');g=Nodes(kerb)
 def pair_(name):
  n=g.node('UVMap');n.uv_map=name;x=g.node('SeparateXYZ');g.L.new(n.outputs[0],x.inputs[0]);return x.outputs[0],x.outputs[1]
 def weave(a,ka,c,kc,detail=2.,rough=.5):
  comb=g.node('CombineXYZ');g.put(comb,0,g.math('MULTIPLY',a,ka));g.put(comb,1,g.math('MULTIPLY',c,kc));n=g.node('TexNoise');g.put(n,'Scale',1.);g.put(n,'Detail',detail);g.put(n,'Roughness',rough);g.L.new(comb.outputs[0],n.inputs['Vector']);return n.outputs[0]
 q,along=pair_('UV');near,pour=pair_('Joint');back,high=pair_('Back');sl,crk=pair_('Piece')
 big=g.noise(.7,4.,.6,(3,8,1));mid=g.noise(6.,3.,.6,(6,1,4));fine=g.noise(140.,2.,.5,(2,2,9));wob=g.noise(8.,3.,.6,(5,5,2))
 face=g.span(q,.012,.04,0.,1.,True);smooth=g.math('MAXIMUM',g.span(near,.03,.045,1.,0.,True),g.span(q,-.04,-.024,0.,1.,True))   # the formed face; where the jointer and the edger ran
 spray=g.math('MULTIPLY',g.span(high,0.,.11,1.,0.,True),g.span(wob,.3,.7,.5,1.))
 rubber=g.math('MULTIPLY',g.math('MULTIPLY',g.span(weave(along,.8,q,26.,3.,.6),.66,.76,0.,1.,True),g.span(q,0.,.02,0.,1.,True)),g.span(q,.07,.13,1.,0.,True))
 streak=g.math('MULTIPLY',g.span(weave(along,45.,q,2.),.55,.78,0.,1.,True),face)
 corner=g.math('MULTIPLY',g.span(g.math('ADD',back,g.math('MULTIPLY',g.math('SUBTRACT',wob,.5),.06)),0.,.075,1.,0.,True),g.span(g.noise(1.9,3.,.6,(9,2,6)),.3,.7,.45,1.,True))
 seam=g.span(near,0.,.012,1.,0.,True);drip=g.math('MULTIPLY',face,g.span(g.math('ADD',near,g.math('MULTIPLY',g.math('SUBTRACT',wob,.5),.03)),0.,.045,1.,0.,True))
 stain=g.math('MULTIPLY',g.span(g.noise(1.1,4.,.65,(11,3,5)),.54,.7,0.,1.,True),g.math('SUBTRACT',1.,face))
 holes=g.math('MULTIPLY',g.span(g.noise(150.,2.,.5,(4,4,6)),.73,.79,0.,1.,True),face)
 wander=g.math('MULTIPLY',g.math('SUBTRACT',weave(q,28.,pour,60.,3.,.6),.5),.07)
 crack=g.math('MULTIPLY',g.span(g.math('ABSOLUTE',g.math('SUBTRACT',g.math('ADD',sl,wander),g.span(pour,0.,1.,.9,2.2))),.0005,.0017,1.,0.),g.span(crk,.2,.21,1.,0.))
 tone=g.math('MULTIPLY',g.math('MULTIPLY',g.span(big,.38,.62,.84,1.12),g.span(mid,.35,.65,.92,1.07)),g.math('MULTIPLY',g.span(fine,.25,.75,.93,1.07),g.span(pour,0.,1.,.9,1.08)))
 for mark,share in ((smooth,.06),(stain,.2),(spray,.3),(streak,.2),(drip,.18),(seam,.45),(holes,.35),(crack,.6)):tone=g.math('MULTIPLY',tone,g.math('SUBTRACT',1.,g.math('MULTIPLY',mark,share)))
 col=g.mix(g.math('MULTIPLY',spray,.3),g.vec('SCALE',(.40,.39,.365),scale=tone),(.15,.13,.105,1));col=g.mix(g.math('MULTIPLY',rubber,.6),col,(.024,.024,.026,1));col=g.mix(g.math('MULTIPLY',corner,.8),col,(.075,.066,.052,1))
 lines=weave(q,330.,along,5.);height=g.math('SUBTRACT',g.math('ADD',g.math('MULTIPLY',lines,g.math('SUBTRACT',1.,smooth)),g.math('MULTIPLY',g.noise(520.,2.,.5,(1,4,4)),.35)),g.math('ADD',g.math('MULTIPLY',holes,1.5),g.math('MULTIPLY',crack,2.)))
 g.set(Base_Color=col,Roughness=g.math('ADD',g.math('SUBTRACT',.84,g.math('MULTIPLY',smooth,.14)),g.math('MULTIPLY',corner,.1)),Metallic=0.,Normal=g.bump(height,.8,.002));g.bs.inputs['Specular IOR Level'].default_value=.35
 board=b.data.materials.new('Kerb joint filler');g=Nodes(board);g.set(Base_Color=g.vec('SCALE',(.05,.047,.043),scale=g.span(g.noise(90.,2.,.5),.3,.7,.7,1.3)),Roughness=.95);g.bs.inputs['Specular IOR Level'].default_value=.1
 soil=b.data.materials.new('Kerb soil');g=Nodes(soil);g.set(Base_Color=g.mix(g.span(g.noise(60.,3.,.6,(2,6,1)),.3,.7,0.,1.,True),(.028,.022,.015,1),(.072,.058,.040,1)),Roughness=.95,Normal=g.bump(g.noise(170.,3.,.6,(5,1,8)),.9,.004));g.bs.inputs['Specular IOR Level'].default_value=.1
 silt=b.data.materials.new('Kerb silt');g=Nodes(silt);grit=g.span(g.noise(260.,2.,.5,(1,7,3)),.62,.72,0.,1.,True)
 g.set(Base_Color=g.mix(g.math('MULTIPLY',grit,.6),g.vec('SCALE',(.20,.18,.15),scale=g.span(g.noise(40.,3.,.6,(3,1,2)),.3,.7,.75,1.2)),(.05,.042,.033,1)),Roughness=.95,Normal=g.bump(g.noise(300.,2.,.5,(4,4,1)),.7,.002));g.bs.inputs['Specular IOR Level'].default_value=.15
 skins=dict(kerb=kerb,filler=board,soil=soil,silt=silt);total=0
 for name,(V,N,U,F,n) in bins.items():
  if not F:continue
  me=b.data.meshes.new('Median kerb '+name);me.from_pydata(np.concatenate(V).tolist(),[],F);me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));U=np.concatenate(U)
  ix=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',ix)
  for j,layer in enumerate(('UV','Joint','Back','Piece')):me.uv_layers.new(name=layer).data.foreach_set('uv',U[ix][:,2*j:2*j+2].astype(np.float32).ravel())
  me.update();me.normals_split_custom_set_from_vertices(np.concatenate(N).tolist());stand(me,skins[name],None,'Median kerb '+name);total+=len(F)
 print('MEDIAN KERB',count['pieces'],'pieces,',count['grooves'],'grooves,',count['boards'],'joints with a board,',int(count['cracks']),'hair cracks, %.0f mm above the road,'%(H*1000),total,'faces for',len(gone),'taken out',flush=True)

def real_roadside():
 # The kerb between the boulevard and its sidewalks. In the walk each roadway is a flat ribbon and the sidewalk lies
 # beside it 2 cm higher, with nothing between them (approach.js), so the lane ran into the walk like paint. At
 # `boulevard` that edge lies 5.25 m to the right. Here it is built the way a street is built:
 #   road     each roadway falls from the median to the outer kerb, 12 cm in 7 m (1.8 %), so water runs to the kerb
 #            and the kerb can stand 6 in out of the road with the sidewalk where the walk has it. Over the last 12 m
 #            at both ends the road comes back up, to a dropped kerb where people cross
 #   section  a vertical kerb like the median's, with no gutter cast on it: 6 in out of the road, 6 in wide on top,
 #            a face that leans back 1 in, a front edge rounded to 1 in
 #   joints   a contraction joint about every 10 ft and an expansion joint with a filler board about every 90 ft, and
 #            a 1/2 in board all along the back, where the sidewalk slab is cast against the kerb
 #   wear     the concrete of the median kerb (real_kerb): broom marks along the kerb, road spray and tire rubber on
 #            the face, dirt in the joints, a hair crack in one piece in five, silt in patches at its foot
 # The sidewalk gives up the 7-1/2 in the kerb and its joint take. The turf sheet of the valley is cut away under the
 # two roadways, because the low side of the road lies under it. WITHOUT=roadside leaves the edge as the walk has it.
 if 'roadside' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;REVEAL,LEAN,EDGE,TOPW,GAP,PITCH,EVERY,GROOVE,LIP,EASE,UNDER=6*in_,1*in_,1*in_,6*in_,.5*in_,120*in_,9,1.5*in_,.003,12.,.03;HALF={'g':.0025,'x':.25*in_}
 Z=np.array((0.,0.,1.));rnd=np.random.default_rng(71);BACK=LEAN+TOPW
 skins={k:b.data.materials.get(n) for k,n in (('kerb','Median kerb'),('filler','Kerb joint filler'),('silt','Kerb silt'))}
 named=lambda start:next((o for o in b.data.objects if o.type=='MESH' and not o.name.startswith('Rim of') and any(sl.material and sl.material.name.startswith(start) for sl in o.material_slots)),None)
 road,walk,turf=named('Road lanes'),named('Walk paving'),named('Spring turf');sides=[]
 if road and walk and all(skins.values()):
  walks=[w for w in parts_of(walk) if abs(w[1][0]-w[0][0]-3.5)<.02 and w[1][1]-w[0][1]>60.]
  for lo,hi,_ in parts_of(road):
   if abs(hi[0]-lo[0]-7.)>.02 or hi[1]-lo[1]<60.:continue
   for wlo,whi,wfaces in walks:
    for n,xk,xm in ((1.,hi[0],lo[0]),(-1.,lo[0],hi[0])):
     if abs((wlo[0] if n>0 else whi[0])-xk)<.02:sides.append(dict(n=n,xk=float(xk),xm=float(xm),ya=float(max(wlo[1],lo[1])),yb=float(min(whi[1],hi[1])),walk=float(whi[2]),road=float(hi[2]),faces=wfaces))
 if not sides:print('ROADSIDE KERB none built: the roadways or the sidewalks of the boulevard in approach.js have changed, or the median kerb was left out (it lends its concrete)',flush=True);return
 fall=lambda d:(lambda t:t*t*(3.-2.*t))(np.clip(np.asarray(d,float)/EASE,0.,1.))
 whole=lambda bm:bm.verts[:]+bm.edges[:]+bm.faces[:]
 # The roadways: cut across where the fall changes, then let the outer edge down. It runs 3 cm in under the kerb.
 bm=bmesh.new();bm.from_mesh(road.data);M=road.matrix_world.copy();bm.transform(M);steps=np.arange(.75,EASE+.01,.75)
 for y in sorted({round(float(y),3) for sd in sides for y in [sd['ya'],sd['yb']]+list(sd['ya']+steps)+list(sd['yb']-steps)}):bmesh.ops.bisect_plane(bm,geom=whole(bm),dist=1e-5,plane_co=(0.,y,0.),plane_no=(0.,1.,0.))
 for v in bm.verts:
  for sd in sides:
   t=(v.co.x-sd['xm'])/(sd['xk']-sd['xm'])
   if -1e-4<t<1.0001 and sd['ya']-1e-4<v.co.y<sd['yb']+1e-4:
    v.co.z-=(REVEAL-(sd['walk']-sd['road']))*float(fall(min(v.co.y-sd['ya'],sd['yb']-v.co.y)))*t
    if t>.999:v.co.x+=sd['n']*UNDER
 bm.transform(M.inverted());bm.to_mesh(road.data);bm.free()
 # The turf of the valley is one flat sheet 9 cm under the road. Where the road now lies lower it is cut away.
 cut=0
 if turf:
  bm=bmesh.new();bm.from_mesh(turf.data);M=turf.matrix_world.copy();bm.transform(M)
  for sd in sides:
   x0,x1=sorted((sd['xm']+sd['n']*.1,sd['xk']+sd['n']*.08));y0,y1=sd['ya']+.3,sd['yb']-.3
   for co,no in (((x0,0.,0.),(1.,0.,0.)),((x1,0.,0.),(1.,0.,0.)),((0.,y0,0.),(0.,1.,0.)),((0.,y1,0.),(0.,1.,0.))):bmesh.ops.bisect_plane(bm,geom=whole(bm),dist=1e-5,plane_co=co,plane_no=no)
   gone=[f for f in bm.faces if x0<f.calc_center_median().x<x1 and y0<f.calc_center_median().y<y1];cut+=len(gone);bmesh.ops.delete(bm,geom=gone,context='FACES')
  bm.transform(M.inverted());bm.to_mesh(turf.data);bm.free()
 # The sidewalk ends at the back of the kerb's joint, and the rim real_walks gave its old edge goes.
 me=walk.data;M=walk.matrix_world.copy();Mi=M.inverted()
 for sd in sides:
  for i in {int(v) for f in sd['faces'] for v in me.polygons[int(f)].vertices}:
   p=M@me.vertices[i].co
   if abs(p.x-sd['xk'])<.005:p.x+=sd['n']*(BACK+GAP);me.vertices[i].co=Mi@p
 me.update()
 for o in list(b.data.objects):
  if not o.name.startswith('Rim of Walk paving'):continue
  bm=bmesh.new();bm.from_mesh(o.data);gone=[f for f in bm.faces if any(all(abs(v.co.x-sd['xk'])<.005 and sd['ya']-.01<v.co.y<sd['yb']+.01 for v in f.verts) for sd in sides)]
  bmesh.ops.delete(bm,geom=gone,context='FACES');bm.to_mesh(o.data);bm.free()
 # The section, measured from the foot of the face (out to the road, up from the top of the kerb), as in real_kerb.
 tilt=math.atan2(LEAN,REVEAL-EDGE);arc=np.linspace(0.,math.pi/2-tilt,7);tc=-LEAN-EDGE;nf=np.array((math.cos(tilt),math.sin(tilt)))
 E=np.array((tc+EDGE*nf[0],-EDGE+EDGE*nf[1]));down=np.array((0.,-REVEAL))-E;down/=np.linalg.norm(down);B=np.array((0.,-REVEAL))+down*(.05/abs(down[1]))
 P0=np.array([(-BACK,-.03),(-BACK,0.),(-BACK,0.)]+[(tc+EDGE*math.sin(x),-EDGE+EDGE*math.cos(x)) for x in arc]+[tuple(B)])
 N0=np.array([(-1.,0.),(-1.,0.),(0.,1.)]+[(math.sin(x),math.cos(x)) for x in arc]+[tuple(nf)])
 Q0=np.array([-(tc+BACK)-.03,-(tc+BACK),-(tc+BACK)]+[EDGE*x for x in arc]+[EDGE*arc[-1]+float(np.linalg.norm(B-E))]);K=len(P0);QUADS=[i for i in range(K-1) if i!=1]
 def ring(sink):
  P=P0-N0*sink
  if sink>EDGE*.8:
   e=E-nf*sink;P[3:3+len(arc)]=e+down*((-sink-e[1])/down[1])   # Deep in a joint the rounded edge has closed to a corner.
  return P
 bins={k:[[],[],[],[],0] for k in skins}
 def add(skin,P,Q,A,faces):
  V,N,U,F,n=bins[skin];P=np.asarray(P,float).reshape(-1,3);V.append(P);N.append(np.asarray(Q,float).reshape(-1,3));U.append(np.asarray(A,float).reshape(len(P),-1));F.extend(tuple(i+n for i in f) for f in faces);bins[skin][4]=n+len(P)
 count=dict(pieces=0,grooves=0,boards=0,cracks=0)
 for k,sd in enumerate(sides):
  # The kerb runs with the road on its left hand, so its faces look up and out: southward on the east side.
  n,L,TOP,soff=sd['n'],sd['yb']-sd['ya'],sd['walk'],600.*k;T=np.array((0.,-n,0.));Nn=np.array((-n,0.,0.));C0=np.array((sd['xk'],sd['yb'] if n>0 else sd['ya'],0.));ph=rnd.uniform(0,6.28,6);DROP=REVEAL-(TOP-sd['road'])
  roadz=lambda S:sd['road']-DROP*fall(np.minimum(S,L-np.asarray(S,float)))
  def waver(S):
   S=np.asarray(S,float);return .003*np.sin(S*.86+ph[0])+.0015*np.sin(S*2.17+ph[1])+.0006*np.sin(S*7.9+ph[2]),.0025*np.sin(S*.71+ph[3])+.0012*np.sin(S*2.6+ph[4])+.0005*np.sin(S*9.3+ph[5])
  def rows_(stations,pour,crack,s0):
   # Sections one after the other. A station: where, how far sunk, which way its facing leans, metres to the nearest joint.
   S=np.array([st[0] for st in stations]);dn,dz=waver(S);rz=roadz(S);out=[]
   for j,(at,sink,lean,near) in enumerate(stations):
    P=ring(sink);X=C0+T*at+np.outer(P[:,0]+dn[j],Nn)+np.outer(TOP+P[:,1]+dz[j],Z);Q=np.outer(N0[:,0],Nn)+np.outer(N0[:,1],Z)
    if lean:Q=Q+T*lean;Q=Q/np.linalg.norm(Q,axis=1)[:,None]
    out.append((X,Q,np.column_stack([Q0,np.full(K,soff+at),np.full(K,near),np.full(K,pour),P0[:,0]+BACK+.055,TOP+P0[:,1]-rz[j],np.full(K,at-s0),np.full(K,crack)])))
   return out
  def length_(skin,rows):
   for (Xa,Qa,Aa),(Xb,Qb,Ab) in zip(rows,rows[1:]):add(skin,np.concatenate([Xa,Xb]),np.concatenate([Qa,Qb]),np.concatenate([Aa,Ab]),[(i,i+1,i+1+K,i+K) for i in QUADS])
  def cap(row,way):
   X,Q,A=row;keep=[0,1]+list(range(3,K));pts=np.vstack([X[keep],(X[0]-Z*(REVEAL+.05))[None]]);m=len(pts);order=list(range(m))
   if float(sum(np.cross(pts[i],pts[(i+1)%m]) for i in range(m))@T)*way<0:order.reverse()
   add('kerb',pts,np.tile(T*way,(m,1)),np.vstack([A[keep],A[:1]]),[tuple(order)])
  m=max(1,round(L/PITCH));first=int(rnd.integers(0,EVERY));pour=rnd.random()
  marks=[(L*j/m,'x' if j%EVERY==first else 'g') for j in range(m)]+[(L,'g')]
  for (sa,ka),(sb,kb) in zip(marks,marks[1:]):
   if ka=='x':pour=rnd.random()
   a0,a1=sa+HALF[ka],sb-HALF[kb];crack=rnd.random();near=lambda at:min(at-a0,a1-at)
   st=[(a0,LIP,-1.,0.)]+[(at,0.,0.,near(at)) for at in np.linspace(a0+LIP,a1-LIP,max(2,int(math.ceil((a1-a0)/.75))+1))]+[(a1,LIP,1.,0.)]
   rows=rows_(st,pour,crack,a0);length_('kerb',rows);cap(rows[0],-1.);cap(rows[-1],1.);count['pieces']+=1;count['cracks']+=crack<.2
   # The bottom of a groove, and in an expansion joint the filler board, 6 mm down.
   if sa>0 and ka=='g':length_('kerb',rows_([(sa-HALF['g']-.001,GROOVE,0.,0.),(sa+HALF['g']+.001,GROOVE,0.,0.)],.5,1.,sa));count['grooves']+=1
   elif sa>0:length_('filler',rows_([(sa-HALF['x']-.001,.006,0.,0.),(sa+HALF['x']+.001,.006,0.,0.)],.5,1.,sa));count['boards']+=1
  # The board between the kerb and the sidewalk slab, 6 mm down, all along the back.
  S=np.linspace(0.,L,int(L/.75)+2);q=len(S);dn,dz=waver(S);C=C0+np.outer(S,T)
  P=np.stack([C+Nn*(-BACK-GAP-.004)+Z*(TOP-.006),C+Nn*(dn-BACK+.002)[:,None]+Z*(TOP-.006)],1)
  add('filler',P,np.tile(Z,(q*2,1)),np.zeros((q*2,8)),[(j*2,j*2+1,j*2+3,j*2+2) for j in range(q-1)])
  # Silt and grit in patches at the foot of the face, where the road runs its water and the sweeper does not reach.
  S=np.arange(0.,L,.05);q=len(S);dn,dz=waver(S);rz=roadz(S);C=C0+np.outer(S,T);knots=np.arange(0.,L+.5,.4);wide=np.interp(S,knots,.006+.07*np.clip((rnd.random(len(knots))-.25)*1.4,0.,1.)**1.3);tall=np.minimum(.008,wide*.2);rise=(sd['road']-rz)/abs(sd['xk']-sd['xm'])
  P=np.stack([C+Nn*(dn-.03)[:,None]+np.outer(rz+tall,Z),C+Nn*(dn+wide*.45)[:,None]+np.outer(rz+tall*.45+.0006+rise*wide*.45,Z),C+Nn*(dn+wide)[:,None]+np.outer(rz+.0006+rise*wide,Z)],1)
  Q=np.stack([np.tile(Nn*.3+Z,(q,1)),np.tile(Nn*.25+Z,(q,1)),np.tile(Z,(q,1))],1);Q/=np.linalg.norm(Q,axis=2)[...,None]
  add('silt',P,Q,np.zeros((q*3,8)),[(j*3+i,j*3+i+1,j*3+i+4,j*3+i+3) for j in range(q-1) for i in (0,1)])
 total=0
 for name,(V,N,U,F,n) in bins.items():
  if not F:continue
  me=b.data.meshes.new('Roadside kerb '+name);me.from_pydata(np.concatenate(V).tolist(),[],F);me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));U=np.concatenate(U)
  ix=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',ix)
  for j,layer in enumerate(('UV','Joint','Back','Piece')):me.uv_layers.new(name=layer).data.foreach_set('uv',U[ix][:,2*j:2*j+2].astype(np.float32).ravel())
  me.update();me.normals_split_custom_set_from_vertices(np.concatenate(N).tolist());stand(me,skins[name],None,'Roadside kerb '+name);total+=len(F)
 # Nothing may lie over the low side of the road: look down on it in sixty places a side.
 b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get();over=0
 for sd in sides:
  for y in np.linspace(sd['ya']+1.,sd['yb']-1.,60):
   for t in (.6,.8,.97):
    hit,loc,_,_,ob,_=s.ray_cast(dep,Vector((sd['xm']+(sd['xk']-sd['xm'])*t,y,sd['road']+.01)),Vector((0,0,-1)),distance=.5);over+=bool(hit and ob is not road)
 print('ROADSIDE KERB',len(sides),'sides,',count['pieces'],'pieces,',count['grooves'],'grooves,',count['boards'],'joints with a board,',int(count['cracks']),'hair cracks, %.0f mm out of the road, the road falls %.0f mm to it,'%(REVEAL*1000,(REVEAL-(sides[0]['walk']-sides[0]['road']))*1000),total,'faces,',cut,'faces of turf cut away,',over,'of',len(sides)*180,'places with something over the road'+(' (LOOK: the turf shows through there)' if over else ''),flush=True)

def real_rim():
 # The kerb round the outside of the ring road at the roundabout. In the walk the ring road is a flat ribbon whose
 # rim hangs over the lawn, and the half metre of lawn between road and sidewalk lies 11 cm below both, like a
 # trench (approach.js). At `roundabout` that rim lies 1.75 m from the visitor. Here it is built the way the outside
 # of a roundabout is built:
 #   road     the ring road falls from the island to its outer edge, 13 cm in 8 m (1.6 %), so water runs to the kerb
 #            and the kerb can stand 6 in out of the road with its top level with the sidewalk. Where another road
 #            joins there is no kerb, and over the last 4 m before it the outer edge comes back up, so the kerb runs
 #            out to a lip of 1 in where the sidewalk crosses that road
 #   section  the vertical kerb of the boulevard (real_roadside): 6 in out of the road, 6 in wide on top, a face that
 #            leans back 1 in, a front edge rounded to 1 in, a contraction joint about every 10 ft
 #   verge    the strip of lawn between kerb and sidewalk is brought up level with both, with soil and thatch where it
 #            meets the back of the kerb; real_grass grows its blades on it
 #   wear     the concrete of the median kerb (real_kerb), and silt in patches at the foot of the face
 # The turf of the valley and the mown lawns are cut away under the ring road, because its low side lies under them.
 # It is found by its shape: a closed ribbon of Road edge with a closed ribbon of Walk paving round it.
 # WITHOUT=ringkerb leaves the rim as the walk has it, to compare.
 if 'ringkerb' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;REVEAL,LEAN,EDGE,TOPW,PITCH,EVERY,GROOVE,LIP,EASE,UNDER,FINE=6*in_,1*in_,1*in_,6*in_,120*in_,9,1.5*in_,.003,4.,.008,384;HALF={'g':.0025,'x':.25*in_}
 Z=np.array((0.,0.,1.));rnd=np.random.default_rng(83);BACK=LEAN+TOPW;TAU=2*math.pi;FACE=LEAN/(REVEAL-EDGE)   # how far the face leans back for a metre of height
 skins={k:b.data.materials.get(n) for k,n in (('kerb','Median kerb'),('filler','Kerb joint filler'),('silt','Kerb silt'),('soil','Kerb soil'))}
 named=lambda start:next((o for o in b.data.objects if o.type=='MESH' and not o.name.startswith('Rim of') and any(sl.material and sl.material.name.startswith(start) for sl in o.material_slots)),None)
 road,walk,turf=named('Road edge'),named('Walk paving'),named('Spring turf')
 def rings_of(o):
  # Closed ribbons whose two edges are circles round one middle: the middle, both radii and the height.
  me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);co=co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3];out=[]
  for lo,hi,faces in parts_of(o):
   if len(faces)<60:continue
   idx=np.unique([v for f in faces for v in me.polygons[int(f)].vertices]);c=(lo[:2]+hi[:2])/2;r=np.hypot(co[idx,0]-c[0],co[idx,1]-c[1]);ri,ro=float(r.min()),float(r.max())
   if ri>3. and ro-ri>1. and float(np.minimum(r-ri,ro-r).max())<.02:out.append((c,ri,ro,float(co[idx,2].max())))
  return out
 found=None
 if road and walk and turf and all(skins.values()):
  for c,ri,ro,z in rings_of(road):
   for wc,wri,wro,wz in rings_of(walk):
    if float(np.hypot(*(wc-c)))<.05 and .1<wri-ro<1.5:found=(c,ri,ro,z,wri,wz)
 if not found:print('RING KERB none built: no ring road with a walk round it, or the median kerb was left out (it lends its concrete)',flush=True);return
 c,RI,RO,ROAD,WALK,TOP=found;DROP=REVEAL-(TOP-ROAD);LAWN=TOP+.006;C3=np.array((c[0],c[1],0.))
 # Where another road joins the ring there is no kerb: look down on the strip beside the road, all the way round.
 # The wood on the hills stands aside meanwhile, as in real_grass, or every ray is tried against 12,000 trees.
 woods=[o for o in b.data.objects if o.name.startswith(('Forest ','Far forest '))]
 for o in woods:o.hide_viewport=True
 b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get();N=2880;rows=(RO+.08,RO+BACK,(RO+BACK+WALK)/2,WALK-.02);lawn=np.ones((N,len(rows)),bool)
 def lawn_at(x,y):
  hit,loc,_,ix,ob,_=s.ray_cast(dep,Vector((x,y,TOP+.4)),Vector((0,0,-1)),distance=1.)
  if not hit:return True
  ms=ob.data.materials if ob.type=='MESH' else None;m=ms[ob.data.polygons[ix].material_index if ix<len(ob.data.polygons) else 0] if ms else None
  return bool(m and m.name.startswith(('Spring turf','Mown lawn')))
 for k in range(N):
  a=k*TAU/N
  for i,r in enumerate(rows):lawn[k,i]=lawn_at(c[0]+r*math.cos(a),c[1]+r*math.sin(a))
 # The kerb runs as far as lawn lies at the edge of the road. The verge behind it ends a little sooner or later at each
 # distance from the road, because the road that joins there does not come in square to the ring.
 runs=[];ends=[];shut=lawn[:,0]
 if shut.any() and not shut.all():
  k0=int(np.argmin(shut));seq=np.roll(shut,-k0);j=0
  while j<N:
   if not seq[j]:j+=1;continue
   e=j
   while e<N and seq[e]:e+=1
   if (e-1-j)*TAU/N*RO>3.:
    runs.append(((j+k0)*TAU/N,(e-1+k0)*TAU/N));mid=(j+e-1)//2+k0;span=[]
    for i in range(1,len(rows)):
     a0=a1=mid
     while a0>mid-N//2 and lawn[(a0-1)%N,i]:a0-=1
     while a1<mid+N//2 and lawn[(a1+1)%N,i]:a1+=1
     span.append(((a0-1)*TAU/N,(a1+1)*TAU/N))
    ends.append(span)
   j=e
 if not runs:
  for o in woods:o.hide_viewport=False
  print('RING KERB none built: no road joins the ring, or no lawn lies beside it',flush=True);return
 fall=lambda d:(lambda t:t*t*(3.-2.*t))(np.clip(np.asarray(d,float)/EASE,0.,1.))
 def drop_at(a):
  # How far the outer edge of the road lies under the walk's own road, at an angle round the ring.
  a=np.atleast_1d(np.asarray(a,float));out=np.zeros(len(a))
  for lo,hi in runs:
   t=(a-lo)%TAU;out=np.where(t<=hi-lo,DROP*fall(RO*np.minimum(t,hi-lo-t)),out)
  return out
 whole=lambda bm:bm.verts[:]+bm.edges[:]+bm.faces[:]
 def with_edges(faces):return faces+list({e for f in faces for e in f.edges})+list({v for f in faces for v in f.verts})
 # The ring road: cut finer round the ring, then let its outer edge down. It ends 8 mm inside the face of the kerb.
 bm=bmesh.new();bm.from_mesh(road.data);M=road.matrix_world.copy();bm.transform(M);near=lambda v:math.hypot(v.co.x-c[0],v.co.y-c[1])<RO+.5
 for j in range(FINE//2):
  a=j*TAU/FINE;bmesh.ops.bisect_plane(bm,geom=with_edges([f for f in bm.faces if all(near(v) for v in f.verts)]),dist=1e-5,plane_co=(c[0],c[1],0.),plane_no=(-math.sin(a),math.cos(a),0.))
 for v in bm.verts:
  dx,dy=v.co.x-c[0],v.co.y-c[1];r=math.hypot(dx,dy)
  if r>RO+.5:continue
  a=math.atan2(dy,dx);t=min(1.,max(0.,(r-RI)/(RO-RI)));d=float(drop_at(a)[0]);v.co.z-=d*t
  if t>.997 and any((a-lo)%TAU<=hi-lo for lo,hi in runs):
   # Where the road has come up, it meets the face higher, and the face leans back.
   reach=RO+UNDER+FACE*(DROP-d);v.co.x,v.co.y=c[0]+reach*dx/r,c[1]+reach*dy/r
 bm.transform(M.inverted());bm.to_mesh(road.data);bm.free()
 # The turf of the valley, the mown lawns and the rims real_walks gave them go from under the ring road: a round
 # hole with 192 sides, its edge under the kerb.
 RC=RO+BACK-.008;SQ=RO+1.;cut=0;GROUND=-.06
 for o in list(b.data.objects):
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith(('Spring turf','Mown lawn')):continue
  M=o.matrix_world.copy()
  if max((M@Vector(q)).z for q in o.bound_box)>.1:continue   # The lawns of the island and of the median sit in their own kerbs.
  bm=bmesh.new();bm.from_mesh(o.data);bm.transform(M)
  for co,no in (((c[0]-SQ,0.,0.),(1.,0.,0.)),((c[0]+SQ,0.,0.),(1.,0.,0.)),((0.,c[1]-SQ,0.),(0.,1.,0.)),((0.,c[1]+SQ,0.),(0.,1.,0.))):bmesh.ops.bisect_plane(bm,geom=whole(bm),dist=1e-5,plane_co=co,plane_no=no)
  box_=lambda f:(lambda p:abs(p.x-c[0])<SQ and abs(p.y-c[1])<SQ)(f.calc_center_median())
  for j in range(192):
   a=(j+.5)*TAU/192;geom=[f for f in bm.faces if box_(f)]
   if not geom:break
   bmesh.ops.bisect_plane(bm,geom=with_edges(geom),dist=1e-5,plane_co=(c[0]+RC*math.cos(a),c[1]+RC*math.sin(a),0.),plane_no=(math.cos(a),math.sin(a),0.))
  gone=[f for f in bm.faces if box_(f) and all(math.hypot(v.co.x-c[0],v.co.y-c[1])<RC*1.00014+1e-4 for v in f.verts)]
  if o is turf and gone:GROUND=float(gone[0].verts[0].co.z)
  cut+=len(gone);bmesh.ops.delete(bm,geom=gone,context='FACES');bm.transform(M.inverted());bm.to_mesh(o.data);bm.free()
 mt=turf.data.materials[0]
 # A bed of turf from under the road's edge to under the kerb's back, so nothing is open where a road joins.
 NA=768;a=np.arange(NA)*TAU/NA;rad=np.stack([np.cos(a),np.sin(a),np.zeros(NA)],1);low=np.minimum(GROUND,ROAD-drop_at(a)-.03)
 stand(mesh_of('Ring kerb bed',np.concatenate([C3+rad*(RO-.06)+np.outer(low,Z),C3+rad*(RO+BACK+.03)+Z*(GROUND+.001)]),np.array([(k,k+NA,(k+1)%NA+NA,(k+1)%NA) for k in range(NA)])),mt,None,'Ring kerb bed')
 # The section, measured from the foot of the face (out to the road, up from the top of the kerb), as in real_roadside.
 tilt=math.atan2(LEAN,REVEAL-EDGE);arc=np.linspace(0.,math.pi/2-tilt,7);tc=-LEAN-EDGE;nf=np.array((math.cos(tilt),math.sin(tilt)))
 E=np.array((tc+EDGE*nf[0],-EDGE+EDGE*nf[1]));down=np.array((0.,-REVEAL))-E;down/=np.linalg.norm(down);B=np.array((0.,-REVEAL))+down*(.05/abs(down[1]))
 P0=np.array([(-BACK,-.06),(-BACK,0.),(-BACK,0.)]+[(tc+EDGE*math.sin(x),-EDGE+EDGE*math.cos(x)) for x in arc]+[tuple(B)])
 N0=np.array([(-1.,0.),(-1.,0.),(0.,1.)]+[(math.sin(x),math.cos(x)) for x in arc]+[tuple(nf)])
 Q0=np.array([-(tc+BACK)-.06,-(tc+BACK),-(tc+BACK)]+[EDGE*x for x in arc]+[EDGE*arc[-1]+float(np.linalg.norm(B-E))]);K=len(P0);QUADS=[i for i in range(K-1) if i!=1]
 def sect(sink):
  P=P0-N0*sink
  if sink>EDGE*.8:
   e=E-nf*sink;P[3:3+len(arc)]=e+down*((-sink-e[1])/down[1])   # Deep in a joint the rounded edge has closed to a corner.
  return P
 bins={k:[[],[],[],[],0] for k in skins}
 def add(skin,P,Q,A,faces):
  V,Nq,U,F,n=bins[skin];P=np.asarray(P,float).reshape(-1,3);V.append(P);Nq.append(np.asarray(Q,float).reshape(-1,3));U.append(np.asarray(A,float).reshape(len(P),-1));F.extend(tuple(i+n for i in f) for f in faces);bins[skin][4]=n+len(P)
 count=dict(pieces=0,grooves=0,boards=0,cracks=0);length=0.;verge=0
 for k,(lo,hi) in enumerate(runs):
  # The kerb runs clockwise, with the road on the same hand as in real_roadside, so its faces look up and out.
  L=(hi-lo)*RO;soff=1300.+300.*k;ph=rnd.uniform(0,6.28,6);length+=L
  def frame(S):
   # Points on the foot of the kerb face, the way the kerb runs there and the way out to the road.
   a=hi-np.atleast_1d(np.asarray(S,float))/RO;rad=np.stack([np.cos(a),np.sin(a),np.zeros(len(a))],1);return C3+rad*RO,np.stack([np.sin(a),-np.cos(a),np.zeros(len(a))],1),-rad
  roadz=lambda S:ROAD-DROP*fall(np.minimum(S,L-np.asarray(S,float)))
  def waver(S):
   S=np.asarray(S,float);return .003*np.sin(S*.86+ph[0])+.0015*np.sin(S*2.17+ph[1])+.0006*np.sin(S*7.9+ph[2]),.0025*np.sin(S*.71+ph[3])+.0012*np.sin(S*2.6+ph[4])+.0005*np.sin(S*9.3+ph[5])
  def rows_(stations,pour,crack,s0):
   # Sections one after the other. A station: where, how far sunk, which way its facing leans, metres to the nearest joint.
   S=np.array([st[0] for st in stations]);C,T,Nn=frame(S);dn,dz=waver(S);rz=roadz(S);out=[]
   for j,(at,sink,lean,near_) in enumerate(stations):
    P=sect(sink);X=C[j]+np.outer(P[:,0]+dn[j],Nn[j])+np.outer(TOP+P[:,1]+dz[j],Z);Q=np.outer(N0[:,0],Nn[j])+np.outer(N0[:,1],Z)
    if lean:Q=Q+T[j]*lean;Q=Q/np.linalg.norm(Q,axis=1)[:,None]
    out.append((X,Q,np.column_stack([Q0,np.full(K,soff+at),np.full(K,near_),np.full(K,pour),P0[:,0]+BACK,TOP+P0[:,1]-rz[j],np.full(K,at-s0),np.full(K,crack)]),T[j]))
   return out
  def length_(skin,rows):
   for (Xa,Qa,Aa,_),(Xb,Qb,Ab,_) in zip(rows,rows[1:]):add(skin,np.concatenate([Xa,Xb]),np.concatenate([Qa,Qb]),np.concatenate([Aa,Ab]),[(i,i+1,i+1+K,i+K) for i in QUADS])
  def cap(row,way):
   X,Q,A,t=row;keep=[0,1]+list(range(3,K));pts=np.vstack([X[keep],(X[0]-Z*(REVEAL+.05))[None]]);m_=len(pts);order=list(range(m_))
   if float(sum(np.cross(pts[i],pts[(i+1)%m_]) for i in range(m_))@t)*way<0:order.reverse()
   add('kerb',pts,np.tile(t*way,(m_,1)),np.vstack([A[keep],A[:1]]),[tuple(order)])
  m=max(1,round(L/PITCH));first=int(rnd.integers(0,EVERY));pour=rnd.random()
  marks=[(L*j/m,'x' if j and j%EVERY==first else 'g') for j in range(m)]+[(L,'g')]
  for (sa,ka),(sb,kb) in zip(marks,marks[1:]):
   if ka=='x':pour=rnd.random()
   a0,a1=sa+HALF[ka],sb-HALF[kb];crack=rnd.random();near_=lambda at:min(at-a0,a1-at)
   st=[(a0,LIP,-1.,0.)]+[(at,0.,0.,near_(at)) for at in np.linspace(a0+LIP,a1-LIP,max(2,int(math.ceil((a1-a0)/.3))+1))]+[(a1,LIP,1.,0.)]
   rows=rows_(st,pour,crack,a0);length_('kerb',rows);cap(rows[0],-1.);cap(rows[-1],1.);count['pieces']+=1;count['cracks']+=crack<.2
   # The bottom of a groove, and in an expansion joint the filler board, 6 mm down.
   if sa>0 and ka=='g':length_('kerb',rows_([(sa-HALF['g']-.001,GROOVE,0.,0.),(sa+HALF['g']+.001,GROOVE,0.,0.)],.5,1.,sa));count['grooves']+=1
   elif sa>0:length_('filler',rows_([(sa-HALF['x']-.001,.006,0.,0.),(sa+HALF['x']+.001,.006,0.,0.)],.5,1.,sa));count['boards']+=1
  # Soil and thatch where the verge lies against the back of the kerb: the turf stands 6 mm above the concrete.
  S=np.arange(.04,L-.04,.04);q=len(S);C,T,Nn=frame(S);dn,dz=waver(S);knots=np.arange(0.,L+.2,.13);wide=np.interp(S,knots,.006+.034*rnd.random(len(knots))**1.5);lift=TOP+dz+(LAWN-TOP)*np.interp(S,knots,rnd.uniform(.5,.9,len(knots)))
  P=np.stack([C-Nn*(BACK+.015)+Z*(LAWN-.003),C+Nn*(.35*wide-BACK)[:,None]+np.outer(lift,Z),C+Nn*(wide-BACK)[:,None]+np.outer(TOP+dz+.0004,Z)],1)
  Q=np.stack([np.tile(Z,(q,1)),Nn*.45+Z*.9,Nn*.8+Z*.6],1);Q/=np.linalg.norm(Q,axis=2)[...,None]
  add('soil',P,Q,np.zeros((q*3,8)),[(j*3+i,j*3+i+1,j*3+i+4,j*3+i+3) for j in range(q-1) for i in (0,1)])
  # Silt and grit in patches at the foot of the face, where the road runs its water and the sweeper does not reach.
  S=np.arange(0.,L,.05);q=len(S);C,T,Nn=frame(S);dn,dz=waver(S);rz=roadz(S);knots=np.arange(0.,L+.5,.4);wide=np.interp(S,knots,.006+.07*np.clip((rnd.random(len(knots))-.25)*1.4,0.,1.)**1.3);tall=np.minimum(.008,wide*.2);rise=(ROAD-rz)/(RO-RI)
  P=np.stack([C+Nn*(dn-.03)[:,None]+np.outer(rz+tall,Z),C+Nn*(dn+wide*.45)[:,None]+np.outer(rz+tall*.45+.0006+rise*wide*.45,Z),C+Nn*(dn+wide)[:,None]+np.outer(rz+.0006+rise*wide,Z)],1)
  Q=np.stack([Nn*.3+Z,Nn*.25+Z,np.tile(Z,(q,1))],1);Q/=np.linalg.norm(Q,axis=2)[...,None]
  add('silt',P,Q,np.zeros((q*3,8)),[(j*3+i,j*3+i+1,j*3+i+4,j*3+i+3) for j in range(q-1) for i in (0,1)])
  # The verge: the strip of lawn between the back of the kerb and the sidewalk, level with both, never quite flat.
  q=max(2,int(L/.12)+1);u=np.linspace(0.,1.,q);a=np.stack([e1-u*(e1-e0) for e0,e1 in ends[k]],1);rad=np.stack([np.cos(a),np.sin(a),np.zeros((q,3))],2);rr=np.array((RO+BACK,(RO+BACK+WALK)/2,WALK));up=np.array((LAWN,LAWN+.002,TOP+.004))
  V=(C3+rad*rr[None,:,None]+Z*(up[None,:,None]+rnd.uniform(-.0015,.0015,(q,3,1)))).reshape(-1,3);F=[(j*3+i,(j+1)*3+i,(j+1)*3+i+1,j*3+i+1) for j in range(q-1) for i in (0,1)]
  for j in (0,q-1):
   n0=len(V);V=np.concatenate([V,V[j*3:j*3+3]*(1.,1.,0.)+Z*(GROUND-.03)]);F+=[(j*3+i,j*3+i+1,n0+i+1,n0+i) for i in (0,1)]
  stand(mesh_of('Ring verge %d'%k,V,np.array(F)),mt,None,'Ring verge %d'%k);verge+=len(F)
 total=0
 for name,(V,Nq,U,F,n) in bins.items():
  if not F:continue
  me=b.data.meshes.new('Ring kerb '+name);me.from_pydata(np.concatenate(V).tolist(),[],F);me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));U=np.concatenate(U)
  ix=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',ix)
  for j,layer in enumerate(('UV','Joint','Back','Piece')):me.uv_layers.new(name=layer).data.foreach_set('uv',U[ix][:,2*j:2*j+2].astype(np.float32).ravel())
  me.update();me.normals_split_custom_set_from_vertices(np.concatenate(Nq).tolist());stand(me,skins[name],None,'Ring kerb '+name);total+=len(F)
 # Nothing may lie over the low side of the road: look down on it in forty places a run.
 b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get();over=tried=0
 for lo,hi in runs:
  for a in np.linspace(lo+.02,hi-.02,40):
   for t in (.7,.85,.97):
    r=RI+(RO-RI)*t;tried+=1;hit,loc,_,_,ob,_=s.ray_cast(dep,Vector((c[0]+r*math.cos(a),c[1]+r*math.sin(a),ROAD+.02)),Vector((0,0,-1)),distance=.5);over+=bool(hit and ob is not road)
 for o in woods:o.hide_viewport=False
 print('RING KERB middle x %.1f z %.1f,'%(c[0],-c[1]),len(runs),'runs, %.1f m of kerb,'%length,count['pieces'],'pieces,',count['grooves'],'grooves,',count['boards'],'joints with a board,',int(count['cracks']),'hair cracks, %.0f mm out of the road, the road falls %.0f mm to it,'%(REVEAL*1000,DROP*1000),total,'faces of kerb,',verge,'of verge,',cut,'faces of lawn cut away,',over,'of',tried,'places with something over the road'+(' (LOOK: the lawn shows through there)' if over else ''),flush=True)

def real_deck():
 # The raised walks of the bridge and of its two ramps. The walk only paints them on the asphalt (pavement('deck') in
 # approach.js: the outer 13 % of the ribbon on each side, pale, flush with the road, a line every 2 m). At `span` a
 # visitor stands on one and looks down at it, and paint does not hold there. Here each one is cast the way a bridge
 # sidewalk is cast, on the same strip:
 #   slab     6 in (152 mm) above the road at the kerb, falling 1.5 % to the road from the foot of the railing kerb
 #   kerb     one piece with the slab: the face leans back 1 in, the top edge is rounded to 3/4 in
 #   joints   a tooled groove 1 in deep about every 5 ft, and a 1/2 in joint with a filler board wherever the railing
 #            kerb has its sealed joint, so the lines of the walk and of the kerb meet
 #   finish   broomed across the walk, a smooth band where the edger and the jointer ran, every pour a shade apart,
 #            dirt in the corner at the railing kerb and in the joints, road spray low on the kerb face, silt in the gutter
 #   ends     an end that meets no other walk runs down to the road over 6 ft, 1 in 12
 # WITHOUT=sidewalk leaves the paint of the walk, to compare.
 if 'sidewalk' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;HIGH,FALL,LEAN,EDGE,T0,SHARE,PITCH=6*in_,.015,1*in_,.75*in_,.318,.13,60*in_;RUN=12*HIGH;HALF={'g':.003,'x':.25*in_,None:0.}
 Z=np.array((0.,0.,1.));unit=lambda a:a/np.linalg.norm(a);rnd=np.random.default_rng(41);ribbons=[]
 for o in b.data.objects:
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Road deck') or not o.data.uv_layers:continue
  me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);co=co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
  ix=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',ix);raw=np.empty(len(me.loops)*2,np.float32);me.uv_layers[0].data.foreach_get('uv',raw);uv=np.zeros((n,2));uv[ix]=raw.reshape(-1,2)
  lab=np.arange(n);moved=True
  while moved:
   moved=False
   for p in me.polygons:
    low=min(lab[v] for v in p.vertices)
    for v in p.vertices:
     if lab[v]!=low:lab[v]=low;moved=True
  for k in sorted(set(lab.tolist())):
   rows={}
   for v in np.where(lab==k)[0]:rows.setdefault(round(float(uv[v,1]),3),{})[int(round(float(uv[v,0])))]=co[v]
   rows=[rows[key] for key in sorted(rows) if len(rows[key])==2]
   if len(rows)>1:ribbons.append(rows)
 if not ribbons:print('SIDEWALK none found: the Road deck of approach.js has changed, so its walks stay painted',flush=True);return
 ends=[(r,rows[e][uu]) for r,rows in enumerate(ribbons) for e in (0,-1) for uu in (0,1)]
 joined=lambda p,r:any(k!=r and np.linalg.norm(q-p)<.2 for k,q in ends)
 bins={'slab':[[],[],[],[],0],'filler':[[],[],[],[],0]}
 def add(skin,P,Q,A,faces):
  V,N,U,F,n=bins[skin];P=np.asarray(P,float);V.append(P);N.append(np.broadcast_to(np.asarray(Q,float),P.shape));U.append(np.asarray(A,float));F.extend(tuple(i+n for i in f) for f in faces);bins[skin][4]=n+len(P)
 def ring(wide,f,sink=0.):
  # The section across the walk, from the railing kerb to the foot of the kerb face: points (across, up), their facings,
  # and for the skin how far each lies from the top edge of the kerb (unrolled, below zero on top) and from the back.
  hf=HIGH*f+.002;hb=hf+FALL*(wide-T0)*f;r=max(min(EDGE,hf*.45),.0005);lean=LEAN*f;tc=wide-lean-r;top=hf+(hb-hf)*(wide-tc)/(wide-T0);tilt=math.atan2(lean,max(hf-r,1e-4));a=np.linspace(0.,math.pi/2-tilt,6)
  P=np.array([(T0,hb)]+[(tc+r*math.sin(x),top-r+r*math.cos(x)) for x in a]+[(wide,-.02)]);Nn=np.array([(0.,1.)]+[(math.sin(x),math.cos(x)) for x in a]+[(math.cos(tilt),math.sin(tilt))])
  return P-Nn*sink,Nn,np.array([T0-tc]+[r*x for x in a]+[r*a[-1]+hf+.02]),P[:,0]-T0
 def length(base,ud,c,wide,stations,f,pour,soff,skin='slab'):
  # Sections one after the other along the walk, joined. A station: where, how far sunk, which way its facing leans, metres to the nearest joint.
  flip=float(np.cross(c,ud)[2])<0;rows=[]
  for at,sink,lean,near in stations:
   P,Nn,q,back=ring(wide,f(at),sink);X=base+ud*at+np.outer(P[:,0],c)+np.outer(P[:,1],Z);Q=np.outer(Nn[:,0],c)+np.outer(Nn[:,1],Z)
   if lean:Q=Q+ud*lean;Q=Q/np.linalg.norm(Q,axis=1)[:,None]
   k=len(P);rows.append((X,Q,np.column_stack([q,np.full(k,soff+at),np.full(k,near),np.full(k,pour),back,np.full(k,post(at))])))
  k=len(rows[0][0])
  for (X0,Q0,A0),(X1,Q1,A1) in zip(rows,rows[1:]):
   add(skin,np.concatenate([X0,X1]),np.concatenate([Q0,Q1]),np.concatenate([A0,A1]),[(i,i+k,i+1+k,i+1) if flip else (i,i+1,i+1+k,i+k) for i in range(k-1)])
  return rows
 def cap(base,ud,c,row,at,way):
  X,Q,A=row;pts=np.vstack([X,(base+ud*at+c*T0-Z*.02)[None]]);order=list(range(len(pts)))
  if float(np.cross(pts[1]-pts[0],pts[-1]-pts[0])@ud)*way<0:order.reverse()
  add('slab',pts,np.tile(ud*way,(len(pts),1)),np.vstack([A,A[:1]]),[tuple(order)])
 def piece(base,ud,c,wide,s0,s1,f,pour,soff,j0,j1):
  # One slab between two joints. Its lips at a joint are rounded by the jointing tool (3 mm).
  lip=.003;near=lambda at:min(at-s0 if j0 else 9.,s1-at if j1 else 9.);mid=(s0+s1)/2
  rows=length(base,ud,c,wide,[(s0,lip if j0 else 0.,-1. if j0 else 0.,near(s0)),(s0+lip,0.,0.,near(s0+lip)),(mid,0.,0.,near(mid)),(s1-lip,0.,0.,near(s1-lip)),(s1,lip if j1 else 0.,1. if j1 else 0.,near(s1))],f,pour,soff)
  cap(base,ud,c,rows[0],s0,-1.);cap(base,ud,c,rows[-1],s1,1.)
 count=dict(slabs=0,grooves=0,boards=0)
 for r,rows in enumerate(ribbons):
  for uu in (0,1):
   soff=0.;pour=rnd.random()
   for i in range(len(rows)-1):
    A0,A1,B0=rows[i][uu],rows[i+1][uu],rows[i][1-uu];wide=SHARE*float(np.linalg.norm(B0-A0));c=unit(np.array((B0[0]-A0[0],B0[1]-A0[1],0.)));ud=unit(A1-A0);L=float(np.linalg.norm(A1-A0))
    free0=i==0 and not joined(A0,r);free1=i==len(rows)-2 and not joined(A1,r)
    f=lambda at,L=L,free0=free0,free1=free1:max(0.,min(1.,at/RUN if free0 else 1.,(L-at)/RUN if free1 else 1.))
    # Where the railing kerb beside this walk has its sealed joints: the walk takes a joint with a filler board there,
    # and tooled grooves at even steps of about 5 ft between them.
    E=[]
    for J in RAIL_JOINTS:
     rel=J-A0;at=float(rel@ud);rest=rel-ud*at
     if .3<at<L-.3 and abs(float(rest@c)-.17)<.12 and abs(float(rest@Z)+.035)<.2:E.append(at)
    E.sort();marks=[];bay=(E[1]-E[0])/2 if len(E)>1 else 2.4;post=(lambda at,e=E[0],bay=bay:(at-e)/bay+.5) if E else (lambda at:9.5)   # A whole number at every railing post.
    if E:
     step=(E[1]-E[0])/max(1,round((E[1]-E[0])/PITCH)) if len(E)>1 else PITCH;at=E[0]-step
     while at>.6:marks.append((at,'g'));at-=step
     for e0,e1 in zip(E,E[1:]):
      m=max(1,round((e1-e0)/PITCH));marks+=[(e0+(e1-e0)*j/m,'g') for j in range(1,m)]
     at=E[-1]+step
     while at<L-.6:marks.append((at,'g'));at+=step
     marks+=[(e,'x') for e in E]
    else:
     m=max(1,round(L/PITCH));marks=[(L*j/m,'g') for j in range(1,m)]
    marks=[(0.,None if free0 else 'x')]+sorted(marks)+[(L,None if free1 else 'x')]
    for (sa,ka),(sb,kb) in zip(marks,marks[1:]):
     if ka=='x':pour=rnd.random()
     piece(A0,ud,c,wide,sa+HALF[ka],sb-HALF[kb],f,pour,soff,ka is not None,kb is not None);count['slabs']+=1
    for at,kind in marks[1:]:
     # The bottom of a groove, 1 in down, and the filler board, 6 mm down.
     if kind=='g':length(A0,ud,c,wide,[(at-.004,1*in_,0.,0.),(at+.004,1*in_,0.,0.)],f,.5,soff);count['grooves']+=1
     elif kind=='x':length(A0,ud,c,wide,[(at-HALF['x']-.001,.006,0.,0.),(at+HALF['x']+.001,.006,0.,0.)],f,.5,soff,'filler');count['boards']+=1
    soff+=L
 # ---- Skins. The concrete knows three things about a point: how far it is from the top edge of the kerb and along
 # the walk (UV), how far from the nearest joint and which pour it is (Joint), and how far from the railing kerb (Back).
 slab=b.data.materials.new('Bridge sidewalk');g=Nodes(slab)
 def pair_(name):
  n=g.node('UVMap');n.uv_map=name;x=g.node('SeparateXYZ');g.L.new(n.outputs[0],x.inputs[0]);return x.outputs[0],x.outputs[1]
 q,along=pair_('UV');near,pour=pair_('Joint');back,phase=pair_('Back')
 big=g.noise(.7,4.,.6,(3,8,1));mid=g.noise(6.,3.,.6,(6,1,4));fine=g.noise(140.,2.,.5,(2,2,9));wob=g.noise(8.,3.,.6,(5,5,2))
 smooth=g.math('MAXIMUM',g.span(near,.032,.046,1.,0.,True),g.span(q,-.046,-.032,0.,1.,True))   # where the jointer and the edger ran, and the formed face
 face=g.span(q,.03,.05,0.,1.,True);low=g.math('MULTIPLY',g.span(q,.07,.17,0.,1.,True),g.span(wob,.3,.7,.5,1.))
 # Rain runs off every base plate of the railing, down its kerb and out over the slab: a rusty mark that fades toward the road.
 post=g.math('MULTIPLY',g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('ADD',phase,.5)),.5)),2.4)
 rain=g.math('MULTIPLY',g.math('MULTIPLY',g.span(g.math('ADD',post,g.math('MULTIPLY',g.math('SUBTRACT',wob,.5),.1)),.02,.13,1.,0.,True),g.span(back,0.,.42,1.,0.,True)),g.span(g.noise(60.,2.,.5,(7,1,3)),.25,.75,.5,1.))
 corner=g.math('MULTIPLY',g.span(g.math('ADD',back,g.math('MULTIPLY',g.math('SUBTRACT',wob,.5),.1)),0.,.11,1.,0.,True),g.span(g.noise(1.9,3.,.6,(9,2,6)),.3,.7,.45,1.,True))
 seam=g.span(near,0.,.02,1.,0.,True);drip=g.math('MULTIPLY',face,g.span(g.math('ADD',near,g.math('MULTIPLY',g.math('SUBTRACT',wob,.5),.03)),0.,.05,1.,0.,True))
 stain=g.math('MULTIPLY',g.span(g.noise(1.1,4.,.65,(11,3,5)),.54,.7,0.,1.,True),g.math('SUBTRACT',1.,face))
 tone=g.math('MULTIPLY',g.math('MULTIPLY',g.span(big,.38,.62,.84,1.12),g.span(mid,.35,.65,.92,1.07)),g.math('MULTIPLY',g.span(fine,.25,.75,.93,1.07),g.span(pour,0.,1.,.88,1.1)))
 for mark,share in ((smooth,.08),(stain,.16),(low,.15),(drip,.15),(seam,.4)):tone=g.math('MULTIPLY',tone,g.math('SUBTRACT',1.,g.math('MULTIPLY',mark,share)))
 col=g.mix(g.math('MULTIPLY',rain,.42),g.vec('SCALE',(.40,.39,.365),scale=tone),(.24,.16,.09,1));col=g.mix(g.math('MULTIPLY',corner,.85),col,(.075,.066,.052,1))
 comb=g.node('CombineXYZ');g.put(comb,0,g.math('MULTIPLY',q,4.));g.put(comb,1,g.math('MULTIPLY',along,330.));lines=g.node('TexNoise');g.put(lines,'Scale',1.);g.put(lines,'Detail',2.);g.put(lines,'Roughness',.5);g.L.new(comb.outputs[0],lines.inputs['Vector'])
 height=g.math('ADD',g.math('MULTIPLY',lines.outputs[0],g.math('SUBTRACT',1.,smooth)),g.math('MULTIPLY',g.noise(520.,2.,.5,(1,4,4)),.35))
 g.set(Base_Color=col,Roughness=g.math('ADD',g.math('SUBTRACT',.84,g.math('MULTIPLY',smooth,.2)),g.math('MULTIPLY',corner,.1)),Metallic=0.,Normal=g.bump(height,.8,.002));g.bs.inputs['Specular IOR Level'].default_value=.35
 board=b.data.materials.new('Sidewalk joint filler');g=Nodes(board);g.set(Base_Color=g.vec('SCALE',(.05,.047,.043),scale=g.span(g.noise(90.,2.,.5),.3,.7,.7,1.3)),Roughness=.95);g.bs.inputs['Specular IOR Level'].default_value=.1
 # The gutter. No wheel runs between the edge line and the kerb, so what traffic and rain move off the road stays
 # there: sand and fines against the foot of the kerb, thick in the corner and thinning out into the hollows between
 # the stones, a hand wide in one stretch and out to the edge line in the next, a film of dust past it, and the
 # asphalt damp and dark right at the kerb. WITHOUT=gutter leaves the thin silt of 2026-12-27, to compare.
 for m in b.data.materials:
  if not m.name.startswith('Road deck') or not m.use_nodes:continue
  g=Nodes(m);old=g.colour()
  if not isinstance(old,b.types.NodeSocket):continue
  uv=g.node('SeparateXYZ');g.L.new(g.node('UVMap').outputs[0],uv.inputs[0]);off=g.math('MULTIPLY',g.math('SUBTRACT',.5-SHARE,g.math('ABSOLUTE',g.math('SUBTRACT',uv.outputs[0],.5))),11.)
  if 'gutter' in os.getenv('WITHOUT',''):
   silt=g.math('MULTIPLY',g.span(g.math('ADD',off,g.math('MULTIPLY',g.math('SUBTRACT',g.noise(1.6,3.,.6,(2,9,4)),.5),.16)),0.,.17,1.,0.,True),g.span(g.noise(.45,3.,.6,(7,7,1)),.35,.65,.3,1.,True))
   g.set(Base_Color=g.vec('SCALE',g.mix(g.math('MULTIPLY',silt,.55),old,(.17,.155,.13,1)),scale=g.span(off,0.,.035,.6,1.,True)));continue
  # How far the sand reaches from the kerb at this place along the road, in metres: it changes over a few metres,
  # and its rim is ragged by the hand's width.
  reach=g.math('MAXIMUM',g.math('ADD',g.span(g.noise(.3,2.,.5,(7,7,1)),.34,.66,GUTTER[0],GUTTER[1],True),g.math('MULTIPLY',g.math('SUBTRACT',g.noise(2.6,3.,.6,(2,9,4)),.5),.12)),.03)
  cover=g.span(off,0.,reach,1.,0.,True)
  # Thin sand lies in the hollows between the stones first, so the stones of real_ground show through it.
  cell=g.node('TexVoronoi',feature='DISTANCE_TO_EDGE',voronoi_dimensions='2D');g.put(cell,'Scale',STONE);g.L.new(g.spot,cell.inputs['Vector'])
  lie=g.math('ADD',g.math('ADD',g.math('MULTIPLY',g.span(cell.outputs['Distance'],0.,.3,1.,0.,True),.13),g.math('MULTIPLY',g.noise(48.,2.,.55,(4,4,9)),.5)),g.math('MULTIPLY',g.noise(230.,1.,.5,(6,1,3)),.2))
  sand=g.span(g.math('ADD',lie,cover),.72,1.02,0.,1.,True);dust=g.math('MULTIPLY',g.span(off,0.,g.math('ADD',reach,.28),1.,0.,True),.16)
  tan=g.vec('SCALE',(.185,.17,.142),scale=g.math('MULTIPLY',g.span(g.noise(7.,2.,.6,(1,5,2)),.3,.7,.8,1.16),g.span(g.noise(330.,1.,.5,(8,2,2)),.25,.75,.86,1.14)))
  col=g.mix(g.math('MULTIPLY',sand,.94),g.mix(dust,old,(.14,.13,.11,1)),tan)
  rs=g.bs.inputs['Roughness'];was=rs.links[0].from_socket if rs.is_linked else rs.default_value
  g.set(Base_Color=g.vec('SCALE',col,scale=g.span(off,0.,.035,.6,1.,True)),Roughness=g.math('ADD',g.math('MULTIPLY',was,g.math('SUBTRACT',1.,sand)),g.math('MULTIPLY',sand,.97)))
 skins=dict(slab=slab,filler=board);faces=0
 for name,(V,N,U,F,n) in bins.items():
  if not F:continue
  me=b.data.meshes.new('Bridge sidewalk '+name);me.from_pydata(np.concatenate(V).tolist(),[],F);me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));U=np.concatenate(U)
  ix=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',ix)
  for j,layer in enumerate(('UV','Joint','Back')):me.uv_layers.new(name=layer).data.foreach_set('uv',U[ix][:,2*j:2*j+2].astype(np.float32).ravel())
  me.update();me.normals_split_custom_set_from_vertices(np.concatenate(N).tolist());stand(me,skins[name],None,'Bridge sidewalk '+name);faces+=len(F)
 print('SIDEWALK',len(ribbons),'ribbons,',count['slabs'],'slabs,',count['grooves'],'grooves,',count['boards'],'joints with a board (%d kerb joints known),'%len(RAIL_JOINTS),faces,'faces',flush=True)

MEETS=[]   # where a sidewalk has been cast against the ring walk: (middle x, middle y, first angle, last angle), for real_ring
def real_meet():
 # Where a sidewalk of the boulevard meets the walk round the roundabout. In the walk each sidewalk of the boulevard is
 # a straight ribbon that ends square at one line (approach.js, B0), and the ring walk is a circle that passes that
 # line at a slant. So the sidewalk ended like a sheet of plywood laid on the lawn: its square end stood 12 cm out of
 # the grass a step short of the walk it leads to, with a wedge of lawn up to 1.9 m deep between the two, and its
 # other corner lay under the ring walk, 11 mm lower. At `roundabout` that end lies 4 m from the visitor, on the way
 # they came. Here the two walks are joined the way a crew joins them:
 #   slab     the sidewalk is cut back to its last joint clear of the ring, and from there one closing slab is cast
 #            across its whole width up to the ring walk, its end following the curve. It is struck off between the
 #            two walks it joins, so it is flush with both: it rises the 8 to 11 mm between them over its length
 #   joint    where the sidewalk joins the ring walk, a 1/2 in expansion joint with a filler board 6 mm down, the
 #            same board the kerbs have. Toward the lawn the board ends between the two slabs
 #   joints   the two joints along the sidewalk run on to the curve. The joint across it is cut from the lawn side
 #            to the nearer of those and stops there, not out to a point at the curve, and the corner at the lawn
 #            is not cut off: no piece ends in a splinter
 #   finish   broomed across the walk like the ring walk beside it, smooth where the edger and the jointer ran,
 #            grit in patches against the expansion joint, soil and thatch where the lawn meets the slab
 #   edge     on the lawn side the slab has a face down into the ground, as real_walks gives every sidewalk, and the
 #            ring walk holds no soil along the stretch where concrete lies against it now and not lawn
 # It is found by its shape: a straight ribbon of Walk paving running north and south, 2 to 5 m wide, with one corner
 # of an end outside the ring walk and less than 3 m from it. It runs after real_walks and real_roadside (it reads
 # the heights and the edge they left) and before real_ring and real_grass. WITHOUT=meet leaves the end as it was.
 del MEETS[:]
 if 'meet' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;GAP,SINK,PITCH,LINE,CLEAR,ROWS=.5*in_,.006,1.5,6./512.,.9,14
 walk=next((o for o in b.data.objects if o.type=='MESH' and not o.name.startswith('Rim of') and any(sl.material and sl.material.name.startswith('Walk paving') for sl in o.material_slots)),None)
 if walk is None:print('MEET none built: no Walk paving',flush=True);return
 paving=next(sl.material for sl in walk.material_slots if sl.material and sl.material.name.startswith('Walk paving'))
 filler=b.data.materials.get('Kerb joint filler')
 if filler is None:
  filler=b.data.materials.new('Kerb joint filler');g=Nodes(filler);g.set(Base_Color=(.045,.04,.035,1.),Roughness=.9)
 me=walk.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(walk.matrix_world);co=co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 parts=[(lo,hi,np.unique([v for f in np.unique(faces) for v in me.polygons[int(f)].vertices])) for lo,hi,faces in parts_of(walk)];rings=[]
 for lo,hi,vs in parts:
  if len(vs)<60:continue
  c=(lo[:2]+hi[:2])/2;r=np.hypot(co[vs,0]-c[0],co[vs,1]-c[1]);ri,ro=float(r.min()),float(r.max())
  if ri>5. and 1.<ro-ri<5. and float(np.minimum(r-ri,ro-r).max())<.02:rings.append((c,ro,float(hi[2]),co[vs[r>ro-.02]][:,:2]))
 dep=b.context.evaluated_depsgraph_get();lawns=('Spring turf','Mown lawn','Finish 66733f');made=[];moved=[]
 def ground(x,y,top):
  hit,loc,_,ix,ob,_=s.ray_cast(dep,Vector((x,y,top+.5)),Vector((0,0,-1)),distance=1.5)
  if not hit or ob.type!='MESH' or not ob.data.materials:return None
  m=ob.data.materials[ob.data.polygons[ix].material_index if ix<len(ob.data.polygons) else 0]
  return float(loc.z) if m and m.name.startswith(lawns) else None
 bins={'slab':[[],[]],'face':[[],[]],'board':[[],[]]}
 def add(skin,P,F):
  V,Q=bins[skin];k=sum(len(v) for v in V);V.append(np.asarray(P,float).reshape(-1,3));Q.extend(tuple(i+k for i in f) for f in F)
 for c,ro,hr,rim in rings:
  for lo,hi,vs in parts:
   x0,x1,hs=float(lo[0]),float(hi[0]),float(hi[2])
   if len(vs)>8 or not 2.<x1-x0<5. or hi[1]-lo[1]<20. or hi[2]-lo[2]>.005:continue
   ye=float(hi[1] if abs(hi[1]-c[1])<abs(lo[1]-c[1]) else lo[1]);sy=1. if ye>c[1] else -1.;rc=[math.hypot(x-c[0],ye-c[1]) for x in (x0,x1)]
   if abs(ye-c[1])<ro*.5 or max(rc)<=ro+.02 or min(rc)>ro+3. or max(abs(x0-c[0]),abs(x1-c[0]))>=ro-.5:continue
   # The edge of the ring walk on this side, as it is drawn: straight from corner to corner of the ribbon.
   near=rim[(rim[:,1]-c[1])*sy>0];near=near[np.argsort(near[:,0])];edge=lambda x:np.interp(x,near[:,0],near[:,1])
   xs=np.unique(np.concatenate([np.linspace(x0,x1,72),near[(near[:,0]>x0)&(near[:,0]<x1),0]]));ey=edge(xs);lean=np.gradient(ey,xs);py=ey+sy*GAP*np.sqrt(1.+lean*lean)
   # The slab is cut back to the first joint of the square grid that lies CLEAR of the ring walk all the way across.
   far=-(c[1]+sy*(float((sy*(py-c[1])).max())+CLEAR));k=math.ceil((far-LINE)/PITCH) if sy<0 else math.floor((far-LINE)/PITCH);cut=-(LINE+PITCH*k)   # far: the campus z that lies CLEAR beyond the joint
   if sy*(cut-ye)<-1e-6 and abs(cut-ye)>PITCH*4:continue
   # Which side is lawn: the slab gets a face into the ground there. The other side has the kerb.
   mid=(cut+float(py.mean()))/2;sides=[(x,d,ground(x+d*.06,mid,hs)) for x,d in ((x0,-1.),(x1,1.))]
   # The slab: rows from the cut joint to the expansion joint, each column struck off from one walk to the other.
   t=np.linspace(0.,1.,ROWS+1);rise=t*t*(3.-2.*t);J=len(xs)
   P=np.stack([np.stack([np.full(ROWS+1,x),cut+(yp-cut)*t,hs+(hr-hs)*rise],1) for x,yp in zip(xs,py)])   # column, row, xyz
   flip=sy>0;quad=lambda a,b_,c_,d:(a,d,c_,b_) if flip else (a,b_,c_,d)
   add('slab',P,[quad(j*(ROWS+1)+i,(j+1)*(ROWS+1)+i,(j+1)*(ROWS+1)+i+1,j*(ROWS+1)+i+1) for j in range(J-1) for i in range(ROWS)])
   # Its face at the expansion joint, 3 cm down, and the board between the two walks, 6 mm down.
   W=np.stack([np.column_stack([xs,py,np.full(J,hr)]),np.column_stack([xs,py,np.full(J,hr-.03)])],1)
   add('face',W,[quad(j*2,j*2+2,j*2+3,j*2+1) for j in range(J-1)])
   Bd=np.stack([np.column_stack([xs,ey-sy*.004,np.full(J,hr-SINK)]),np.column_stack([xs,py+sy*.004,np.full(J,hr-SINK)])],1)
   add('board',Bd,[quad(j*2,j*2+1,j*2+3,j*2+2) for j in range(J-1)])
   for x,d,g0 in sides:
    if g0 is None:continue
    j=0 if d<0 else J-1;col=P[j];low=col.copy();low[:,2]=g0-.03
    add('face',np.stack([col,low],1),[(i*2,i*2+1,i*2+3,i*2+2) if d*sy<0 else (i*2,i*2+2,i*2+3,i*2+1) for i in range(ROWS)])
    add('board',[(x,ey[j],hr-SINK),(x,py[j],hr-SINK),(x,py[j],g0-.03),(x,ey[j],g0-.03)],[(0,1,2,3)])
   # The old end goes back to the cut joint, and so do the faces real_walks hung on it.
   for i in vs:
    if abs(co[i,1]-ye)<.005:moved.append((int(i),cut))
   for o in list(b.data.objects):
    if not o.name.startswith('Rim of Walk paving'):continue
    Mo=o.matrix_world.copy();Moi=Mo.inverted()
    for v in o.data.vertices:
     q=Mo@v.co
     if x0-.25<q.x<x1+.25 and abs(q.y-ye)<.005:q.y=cut;v.co=Moi@q
    o.data.update()
   # The joints of this slab: the grid of the sidewalk, without the cuts that would leave a splinter.
   skin=paving.copy();skin.name=paving.name+' closing';nt=skin.node_tree;qa=sy*(cut-c[1])-PITCH;stop_=None
   cross=xs[np.where(np.diff(np.sign(sy*(py-c[1])-qa))!=0)[0]]
   lawn=next((d for x,d,g0 in sides if g0 is not None),-1. if rc[0]>rc[1] else 1.)
   if len(cross):stop_=LINE+PITCH*(math.floor((float(cross[0])-LINE)/PITCH) if lawn<0 else math.ceil((float(cross[0])-LINE)/PITCH))
   def calc(op,one,two):
    nd=nt.nodes.new('ShaderNodeMath');nd.operation=op
    for i,v in enumerate((one,two)):
     if isinstance(v,b.types.NodeSocket):nt.links.new(v,nd.inputs[i])
     else:nd.inputs[i].default_value=v
    return nd.outputs[0]
   for node in [nd for nd in nt.nodes if nd.bl_idname=='ShaderNodeSeparateXYZ' and nd.inputs[0].is_linked and nd.inputs[0].links[0].from_node.bl_idname=='ShaderNodeNewGeometry']:
    # The grid is worked out from where a point lies. Past the last joint that is kept, a point is taken to lie in the
    # middle of its slab, so no joint is drawn there: beyond the joint across on the lawn side, beyond the cut on the other.
    links=[l.to_socket for l in node.outputs['Y'].links]
    if not links:continue
    lim=float(c[1]+sy*(qa-PITCH/2))
    if stop_ is not None:lim=calc('ADD',calc('MULTIPLY',calc('GREATER_THAN' if lawn<0 else 'LESS_THAN',node.outputs['X'],float(stop_)),float(sy*PITCH)),lim)
    held=calc('MINIMUM' if sy<0 else 'MAXIMUM',node.outputs['Y'],lim)
    for to in links:nt.links.new(held,to)
   # The finish. The sidewalks of the walk are cast stone with chips of 6 to 14 mm that show within 7 m (real_paving),
   # and this slab lies 2 m from the eye. A slab cast in place is broomed across the walk, like the ring walk beside it:
   # fine lines and bands a finger and a hand wide, smooth where the edger ran along its edges and the jointer along
   # its joints. Grit lies in patches against the expansion joint, and soil and thatch where the lawn meets the slab.
   g=Nodes(skin);col=g.colour()
   for nd in g.N:
    if nd.bl_idname=='ShaderNodeMapRange' and nd.inputs['Value'].is_linked and nd.inputs['Value'].links[0].from_node.bl_idname=='ShaderNodeCameraData' and abs(nd.inputs['From Min'].default_value-2.)<1e-4 and abs(nd.inputs['From Max'].default_value-7.)<1e-4:nd.inputs['To Min'].default_value=0.
   if isinstance(col,b.types.NodeSocket):
    xyz=g.node('SeparateXYZ');g.L.new(g.spot,xyz.inputs[0]);X,Y=xyz.outputs[0],xyz.outputs[1];xl,xk=(x0,x1) if lawn<0 else (x1,x0)
    dx=g.math('SUBTRACT',X,float(c[0]));dy=g.math('SUBTRACT',Y,float(c[1]));off=g.math('SUBTRACT',g.math('SQRT',g.math('ADD',g.math('MULTIPLY',dx,dx),g.math('MULTIPLY',dy,dy))),ro)
    to=lambda v,at:g.math('ABSOLUTE',g.math('SUBTRACT',v,float(at)))
    gx=g.math('DIVIDE',g.math('SUBTRACT',X,LINE),PITCH);along=g.math('MULTIPLY',g.math('ABSOLUTE',g.math('SUBTRACT',gx,g.math('ROUND',gx))),PITCH);across=to(Y,c[1]+sy*qa)
    if stop_ is not None:across=g.math('ADD',across,g.math('GREATER_THAN' if lawn<0 else 'LESS_THAN',X,float(stop_)))
    tool=g.math('MINIMUM',g.math('MINIMUM',along,across),g.math('MINIMUM',to(Y,cut),g.math('MINIMUM',to(X,xl),g.math('MINIMUM',to(X,xk),g.math('MAXIMUM',off,0.)))))
    smooth=g.span(tool,.032,.046,1.,0.,True);broomed=g.math('SUBTRACT',1.,smooth)
    def brush(a,l,detail=2.):
     v=g.node('CombineXYZ');g.put(v,0,g.math('MULTIPLY',X,a));g.put(v,1,g.math('MULTIPLY',Y,l));w=g.node('TexNoise');g.put(w,'Scale',1.);g.put(w,'Detail',detail);g.put(w,'Roughness',.5);g.L.new(v.outputs[0],w.inputs['Vector']);return w.outputs[0]
    finger,hand=brush(2.,70.),brush(1.2,22.);tone=g.math('SUBTRACT',1.,g.math('MULTIPLY',smooth,.07))
    for value,share in ((finger,.1),(hand,.07)):tone=g.math('MULTIPLY',tone,g.math('ADD',1.,g.math('MULTIPLY',g.math('MULTIPLY',g.math('SUBTRACT',value,.5),share),broomed)))
    grit=g.math('MULTIPLY',g.span(off,.01,g.span(g.noise(2.3,3.,.6,(4,9,2)),.3,.7,.025,.075),1.,0.,True),g.span(g.noise(5.1,3.,.6,(13,5,7)),.3,.66,.3,1.,True))
    soil=g.math('MULTIPLY',g.span(g.math('ADD',to(X,xl),g.math('MULTIPLY',g.math('SUBTRACT',g.noise(8.,3.,.6,(5,5,2)),.5),.08)),0.,.11,1.,0.,True),g.span(g.noise(1.9,3.,.6,(9,2,6)),.3,.7,.5,1.,True))
    soil=g.math('MULTIPLY',soil,g.span(to(Y,cut),.2,2.2,0.,1.,True))   # the sidewalk it is cast on to has a clean edge: the soil thins out toward it
    col=g.mix(g.math('MULTIPLY',grit,.3),g.vec('SCALE',col,scale=tone),(.075,.065,.05,1.));col=g.mix(g.math('MULTIPLY',soil,.85),col,(.085,.07,.05,1.))
    under=g.bs.inputs['Normal'].links[0].from_socket if g.bs.inputs['Normal'].is_linked else None
    g.set(Base_Color=col,Normal=g.bump(g.math('MULTIPLY',g.math('ADD',brush(4.,330.),g.math('MULTIPLY',finger,.9)),broomed),.8,.002,under=under))
   made.append((x0,x1,ye,cut,hs,hr,stop_,lawn,next((g0 for _,_,g0 in sides if g0 is not None),None),sum(len(q) for _,q in bins.values())))
   a=np.arctan2(ey-c[1],xs-c[0])+math.pi;MEETS.append((float(c[0]),float(c[1]),float(a.min()),float(a.max())))
   # Each end: its slab, the faces at its lawn side and in the joint (the plain concrete of the sidewalk), its board.
   for name,mat in (('slab',skin),('face',paving),('board',filler)):
    V,Q=bins[name]
    if not Q:continue
    m_=b.data.meshes.new('Walk meets ring '+name);m_.from_pydata(np.concatenate(V).tolist(),[],Q);m_.polygons.foreach_set('use_smooth',np.zeros(len(Q),bool));m_.update();stand(m_,mat,None,'Walk meets ring '+name);bins[name]=[[],[]]
 Mi=np.linalg.inv(M)
 for i,cut in moved:
  q=co[i].copy();q[1]=cut;me.vertices[i].co=(Mi[:3,:3]@q+Mi[:3,3]).tolist()
 me.update();b.context.view_layer.update()
 if not made:print('MEET none built: no sidewalk of the boulevard ends a step short of a ring walk (approach.js has changed, or the ring was not found)',flush=True);return
 for x0,x1,ye,cut,hs,hr,stop_,lawn,g0,faces in made:
  print('MEET sidewalk x %.2f to %.2f: cut back from z %.2f to the joint at z %.3f, one slab cast from there to the ring walk, rising %.0f mm, the joint across it stops at %s, the lawn is on the %s side%s, %d faces'%(x0,x1,-ye,-cut,(hr-hs)*1000,('x %.3f'%stop_) if stop_ is not None else 'no joint',('west' if lawn<0 else 'east'),(', %.0f cm under the slab'%((hs-g0)*100)) if g0 is not None else '',faces),flush=True)

def real_ring():
 # The walk round the roundabout. Every sidewalk of the grounds takes its joints from one square grid, 1.5 m wide,
 # that follows the halls (the walk does the same: api.slabs). On a straight walk that runs with the grid it reads as
 # slabs. On the ring round the tower the grid cuts across the curve at every angle, so under the feet at `roundabout`
 # the joints met in crosses and wedges that no crew would ever cut. Here the ring is laid out the way a curved
 # sidewalk is placed, on the same ribbon:
 #   joints   a groove 1 in deep across the walk, on a line to the middle of the ring, about every 5 ft along the middle
 #            of the walk, and a 1/2 in joint with a filler board in place of every ninth one, under 50 ft apart
 #   finish   broomed across the walk in fine lines and in bands a finger and a hand wide, a smooth band where the
 #            edger ran along both edges and the jointer along every joint, every pour a shade apart and every slab a
 #            little, sand that shows as grain, a pit or a dark speck here and there
 #   wear     dirt in the grooves and beside them, soil and thatch along both edges where the lawn meets the slab, damp
 #            patches, and a hair crack across one slab in eight (the same slabs in every picture)
 # It is found by its shape: a closed ribbon of Walk paving whose two edges are circles round one middle.
 # WITHOUT=ringwalk leaves the grid, to compare.
 if 'ringwalk' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;PITCH,EVERY,GROOVE,BOARD,LIP=60*in_,600*in_,.375*in_,.5*in_,.125*in_;made=0
 for o in list(b.data.objects):
  if o.type!='MESH' or not any(sl.material and sl.material.name.startswith('Walk paving') for sl in o.material_slots):continue
  me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);co=co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
  lab=np.arange(n);moved=True
  while moved:
   moved=False
   for p in me.polygons:
    low=min(lab[v] for v in p.vertices)
    for v in p.vertices:
     if lab[v]!=low:lab[v]=low;moved=True
  for k in sorted(set(lab.tolist())):
   part=np.where(lab==k)[0]
   if len(part)<60:continue
   c=(co[part,:2].min(0)+co[part,:2].max(0))/2;r=np.hypot(co[part,0]-c[0],co[part,1]-c[1]);ri,ro=float(r.min()),float(r.max())
   if ri<5. or not 1.<ro-ri<5. or float(np.minimum(r-ri,ro-r).max())>.02:continue
   wide,mid=ro-ri,(ri+ro)/2;pours=math.ceil(2*math.pi*mid/EVERY);E=max(1,round(2*math.pi*mid/pours/PITCH));N=pours*E;step=2*math.pi/N
   m=b.data.materials.new('Ring walk');g=Nodes(m)
   xyz=g.node('SeparateXYZ');g.L.new(g.spot,xyz.inputs[0]);dx=g.math('SUBTRACT',xyz.outputs[0],float(c[0]));dy=g.math('SUBTRACT',xyz.outputs[1],float(c[1]))
   rad=g.math('SQRT',g.math('ADD',g.math('MULTIPLY',dx,dx),g.math('MULTIPLY',dy,dy)));th=g.math('ADD',g.math('ARCTAN2',dy,dx),math.pi);along=g.math('MULTIPLY',th,mid)
   uv=g.node('SeparateXYZ');g.L.new(g.node('UVMap').outputs[0],uv.inputs[0]);edge=g.math('MULTIPLY',g.math('MINIMUM',uv.outputs[0],g.math('SUBTRACT',1.,uv.outputs[0])),wide)   # metres to the nearer edge
   def line(every):
    # Which piece this is, and metres to the nearest joint between such pieces, measured along the walk where the point lies.
    t=g.math('DIVIDE',th,every);f=g.math('FRACT',t);return t,f,g.math('MULTIPLY',g.math('MULTIPLY',g.math('MINIMUM',f,g.math('SUBTRACT',1.,f)),every),rad)
   def luck(t,seed,turn=.6180339887):
    # A number from 0 to 1 for every piece, spread evenly round the ring and the same in every picture.
    return g.math('FRACT',g.math('ADD',g.math('MULTIPLY',g.math('FLOOR',t),turn),seed))
   t,f,near=line(step);tp,_,nearx=line(step*E);less=lambda mark,share:g.math('SUBTRACT',1.,g.math('MULTIPLY',mark,share))
   big=g.noise(.7,4.,.6,(3,8,1));midn=g.noise(6.,3.,.6,(6,1,4));fine=g.noise(140.,2.,.5,(2,2,9));wob=g.noise(8.,3.,.6,(5,5,2));sway=lambda by:g.math('MULTIPLY',g.math('SUBTRACT',wob,.5),by)
   board=g.span(nearx,BOARD/2,BOARD/2+.0015,1.,0.,True);groove=g.math('MAXIMUM',g.span(near,GROOVE/2,GROOVE/2+LIP,1.,0.,True),board)
   smooth=g.math('MAXIMUM',g.span(near,.032,.046,1.,0.,True),g.span(edge,.032,.046,1.,0.,True))   # where the jointer and the edger ran
   seam=g.math('MULTIPLY',g.span(g.math('ADD',near,sway(.03)),.004,.05,1.,0.,True),g.span(g.noise(3.3,3.,.6,(23,3,8)),.3,.66,.3,1.,True))
   rim=g.math('MULTIPLY',g.span(g.math('ADD',edge,sway(.08)),0.,.11,1.,0.,True),g.span(g.noise(1.9,3.,.6,(9,2,6)),.3,.7,.5,1.,True))
   stain=g.span(g.noise(1.1,4.,.65,(11,3,5)),.54,.7,0.,1.,True)
   for mx,my,a0,a1 in MEETS:
    # Where a sidewalk is cast against the outer edge (real_meet) there is concrete beside the ring walk, not lawn: no soil.
    if abs(mx-c[0])<.01 and abs(my-c[1])<.01:rim=g.math('MULTIPLY',rim,g.math('SUBTRACT',1.,g.math('MULTIPLY',g.math('MULTIPLY',g.math('GREATER_THAN',th,a0),g.math('LESS_THAN',th,a1)),g.math('GREATER_THAN',rad,mid))))
   # A hair crack across one slab in eight, somewhere in its middle third, wandering as it goes.
   at=g.math('ADD',g.math('ADD',.34,g.math('MULTIPLY',luck(t,.53,.7548776662),.32)),g.math('MULTIPLY',g.math('SUBTRACT',g.noise(1.6,3.,.6,(4,7,2)),.5),.22))
   off=g.math('MULTIPLY',g.math('MULTIPLY',g.math('ABSOLUTE',g.math('SUBTRACT',f,at)),step),rad);split=g.math('GREATER_THAN',luck(t,.51),.875)
   crack=g.math('MULTIPLY',g.span(off,.0005,.0015,1.,0.,True),split);damp=g.math('MULTIPLY',g.span(off,.002,.012,1.,0.,True),split)
   tone=g.math('MULTIPLY',g.math('MULTIPLY',g.span(big,.38,.62,.86,1.1),g.span(midn,.35,.65,.93,1.06)),g.math('MULTIPLY',g.span(fine,.25,.75,.93,1.07),g.math('MULTIPLY',g.span(luck(tp,.37,.7548776662),0.,1.,.9,1.08),g.span(luck(t,.71,.569840291),0.,1.,.95,1.05))))
   # The broom leaves fine lines, and bands of them a finger and a hand wide where it was lifted and set down again.
   # Sand shows as grain, and here and there a pit or a dark speck.
   def brush(across,lines,detail=2.):
    v=g.node('CombineXYZ');g.put(v,0,g.math('MULTIPLY',rad,across));g.put(v,1,g.math('MULTIPLY',along,lines));w=g.node('TexNoise');g.put(w,'Scale',1.);g.put(w,'Detail',detail);g.put(w,'Roughness',.5);g.L.new(v.outputs[0],w.inputs['Vector']);return w.outputs[0]
   broomed=g.math('SUBTRACT',1.,smooth);finger,hand=brush(2.,70.),brush(1.2,22.);pit=g.span(g.noise(55.,2.,.5,(8,3,7)),.7,.78,0.,1.,True)
   for value,share in ((finger,.1),(hand,.07)):tone=g.math('MULTIPLY',tone,g.math('ADD',1.,g.math('MULTIPLY',g.math('MULTIPLY',g.math('SUBTRACT',value,.5),share),broomed)))
   for mark,share in ((smooth,.07),(stain,.2),(seam,.3),(damp,.1),(pit,.16),(crack,.75)):tone=g.math('MULTIPLY',tone,less(mark,share))
   col=g.mix(g.math('MULTIPLY',rim,.85),g.vec('SCALE',(.42,.41,.385),scale=tone),(.085,.07,.05,1));col=g.mix(g.math('MULTIPLY',groove,.85),col,(.05,.045,.04,1));col=g.mix(board,col,(.045,.04,.035,1))
   # Broom marks run across the walk, so toward the middle of the ring: fine along the walk, long across it.
   height=g.math('ADD',g.math('MULTIPLY',g.math('ADD',brush(4.,330.),g.math('MULTIPLY',finger,.9)),broomed),g.math('SUBTRACT',g.math('MULTIPLY',g.noise(520.,2.,.5,(1,4,4)),.35),g.math('MULTIPLY',pit,.6)))
   g.set(Base_Color=col,Roughness=g.math('ADD',g.math('ADD',g.math('SUBTRACT',.84,g.math('MULTIPLY',smooth,.2)),g.math('MULTIPLY',rim,.1)),g.math('MULTIPLY',groove,.1)),Metallic=0.,
    Normal=g.bump(g.math('SUBTRACT',1.,groove),1.,.004,under=g.bump(height,.8,.002)));g.bs.inputs['Specular IOR Level'].default_value=.35
   me.materials.append(m);slot=len(me.materials)-1;inside=set(part.tolist());faces=0
   for p in me.polygons:
    if all(v in inside for v in p.vertices):p.material_index=slot;faces+=1
   made+=1;print('RING WALK middle x %.1f z %.1f, %.2f m wide round a middle line of %.2f m: %d slabs of %.3f m along it, %d grooves, %d joints with a board every %.2f m, %d hair cracks, %d faces'%(c[0],-c[1],wide,mid,N,mid*step,N-pours,pours,mid*step*E,sum((k*.6180339887+.51)%1>.875 for k in range(N)),faces),flush=True)
 if not made:print('RING WALK none found: no closed ring of Walk paving, so the walk round the roundabout keeps the square grid',flush=True)

clock=time.time()
SHOULDER=[]   # what real_shoulder leaves for real_fringe: both edges of the road, station by station
def real_shoulder():
 # The edge of the road at the Main entrance. In the walk the road to the outside world is a flat ribbon 9 cm above
 # the valley's turf (approach.js), so in a picture the asphalt met the lawn in a ruler line, 4.9 m from the visitor
 # on both sides: no shoulder, no worn edge, mown blades up to a knife cut. Here the edge is built the way the side
 # of a two-lane road is:
 #   shoulder  the ground beside the road is brought up flush with the edge of the asphalt (FHWA: "the best practice
 #             is to pull the adjacent material flush with height of the pavement surface") and falls away from it at
 #             8 %, the most a turf shoulder may have (NCDOT Roadway Design Manual 1-2B), until it meets the valley
 #             floor 1.2 m out, so the rim of the road no longer hangs in the air
 #   bare      beside the asphalt a band of packed soil and crushed stone where no grass holds, 5 to 70 cm wide and
 #             never the same for a metre, with more stone toward the road, a rut up to 14 mm deep in stretches, where
 #             wheels have dropped off the edge, and soil washed up to a hand's width onto the asphalt, so the edge of
 #             the road is no longer a straight line
 #   grass     real_grass grows the lawn's blades on the shoulder (a tuft now lies in the plane of the ground it grows
 #             on), and real_fringe adds the longer grass a mower leaves along the edge
 # It is found by its shape: a straight ribbon of Road two more than 300 m long. From the eye it follows the outer
 # edge of the asphalt north and south, looking down every 25 cm, as far as flat turf lies beside the road and the
 # edge runs on without a jump (north to where the kerbed roadways of the boulevard end, south 60 m).
 # WITHOUT=shoulder leaves the edge as the walk has it, to compare.
 del SHOULDER[:]
 if 'shoulder' in os.getenv('WITHOUT',''):return
 SLOPE,PROUD,NORTH,SOUTH,STEP=.08,.004,40.,60.,.25;rnd=np.random.default_rng(29);eye=pos(*stop['eye']);road=None
 for o in b.data.objects:
  if o.type!='MESH' or not any(sl.material and sl.material.name.startswith('Road two') for sl in o.material_slots):continue
  for lo,hi,_ in parts_of(o):
   if hi[1]-lo[1]>300. and 6.<hi[0]-lo[0]<12.:road=(lo,hi)
 mt=next((m for m in b.data.materials if m.name.startswith('Spring turf')),None)
 if not road or not mt or not (road[0][1]<eye.y<road[1][1]) or abs(eye.x-(road[0][0]+road[1][0])/2)>40.:
  print('SHOULDER none built: no long straight road of Road two near this stop',flush=True);return
 lo,hi=road;mid=(lo[0]+hi[0])/2
 woods=[o for o in b.data.objects if o.name.startswith(('Forest ','Far forest '))]
 for o in woods:o.hide_viewport=True
 b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get()
 def under(x,y):
  hit,loc,_,ix,ob,_=s.ray_cast(dep,Vector((x,y,hi[2]+.5)),Vector((0,0,-1)),distance=1.5)
  if not hit or ob.type!='MESH' or not ob.data.materials:return '',0.
  m=ob.data.materials[ob.data.polygons[ix].material_index if ix<len(ob.data.polygons) else 0];return (m.name if m else ''),loc.z
 def edge(y,sg):
  # The outermost asphalt on one side at one place along the road, its height, and the ground beside it.
  a,c_=mid,mid+sg*11.
  if not under(a,y)[0].startswith('Road'):return None
  for _ in range(15):
   m_=(a+c_)/2
   if under(m_,y)[0].startswith('Road'):a=m_
   else:c_=m_
  g1,z1=under(a+sg*.35,y);g2,z2=under(a+sg*1.3,y)
  if not (g1.startswith('Spring turf') and g2.startswith('Spring turf') and abs(z1-z2)<.01):return None
  return a,under(a-sg*.012,y)[1],z1
 soil=b.data.materials.new('Shoulder soil');g=Nodes(soil);P=g.spot;uv=g.node('UVMap');uv.uv_map='UV';across=g.node('SeparateXYZ');g.L.new(uv.outputs[0],across.inputs[0]);u=across.outputs[0]
 def cells(scale,feature):
  n=g.node('TexVoronoi',feature=feature,voronoi_dimensions='2D');g.put(n,'Scale',scale);g.L.new(P,n.inputs['Vector']);return n
 tone=g.node('SeparateXYZ');g.L.new(cells(60.,'F1').outputs['Color'],tone.inputs[0]);r1,r2,r3=tone.outputs[0],tone.outputs[1],tone.outputs[2]
 # Crushed stone lies thick beside the asphalt and thins out toward the grass; between the stones packed soil, pale where it has dried.
 stone=g.math('MULTIPLY',g.span(g.math('SUBTRACT',cells(60.,'DISTANCE_TO_EDGE').outputs['Distance'],g.math('ADD',.04,g.math('MULTIPLY',r3,.2))),0.,.06,0.,1.,True),g.math('LESS_THAN',r2,g.span(u,0.,.75,.62,.14)))
 earth=g.mix(g.span(g.noise(2.6,3.,.6,(4,1,7)),.32,.68,0.,1.,True),(.046,.034,.024,1),(.105,.080,.054,1));earth=g.mix(g.span(g.noise(11.,2.,.6,(8,2,5)),.5,.75,0.,.45,True),earth,(.17,.145,.11,1))
 earth=g.vec('SCALE',earth,scale=g.math('MULTIPLY',g.span(g.noise(230.,2.,.6,(1,5,9)),.25,.75,.78,1.22),g.span(u,.55,1.,1.,.72,True)))
 col=g.mix(stone,earth,g.vec('SCALE',(.20,.195,.18),scale=g.span(r1,0.,1.,.5,1.3)))
 g.set(Base_Color=col,Roughness=.95,Normal=g.bump(g.math('ADD',g.math('MULTIPLY',stone,.005),g.math('MULTIPLY',g.noise(150.,3.,.6,(6,3,2)),.003)),1.,1.));g.bs.inputs['Specular IOR Level'].default_value=.15
 smooth=lambda t:(lambda t:t*t*(3.-2.*t))(np.clip(t,0.,1.))
 faces=0;said=[]
 for sg,name in ((1.,'east'),(-1.,'west')):
  # Coarse: follow the edge away from the eye both ways while it runs on.
  rows={}
  for way,far in ((1.,NORTH),(-1.,SOUTH)):
   last=None
   for k in range(0 if way>0 else 1,int(far/STEP)+1):
    y=eye.y+way*k*STEP;e=edge(y,sg)
    if e is None or (last is not None and abs(e[0]-last)>.2):break
    rows[y]=e;last=e[0]
  if len(rows)<40:continue
  ys=np.array(sorted(rows));zs=-ys[::-1];xs,hs,gs=(np.array([rows[y][i] for y in ys[::-1]]) for i in range(3))   # zs runs south, as the walk counts it
  st=[zs[0]]
  while st[-1]<zs[-1]:st.append(st[-1]+min(.6,max(.04,math.hypot(float(np.interp(st[-1],zs,xs))-eye.x,-st[-1]-eye.y)/160.)))
  zz=np.array(st[:-1]);xe=np.interp(zz,zs,xs);h=np.interp(zz,zs,hs);gr=np.interp(zz,zs,gs);n=len(zz)
  S=np.concatenate([[0.],np.cumsum(np.hypot(np.diff(xe),np.diff(zz)))]);D=np.stack([np.gradient(xe,zz),-np.ones(n),np.zeros(n)],1);D/=np.linalg.norm(D,axis=1)[:,None]
  Nn=sg*np.stack([-D[:,1],D[:,0],np.zeros(n)],1);C=np.stack([xe,-zz,h],1);dist=np.hypot(xe-eye.x,-zz-eye.y)
  knots=lambda step,draw:(lambda k:np.interp(S,k,draw(len(k))))(np.arange(0.,S[-1]+step,step))
  bare=np.clip(.09+.42*knots(2.3,lambda q:rnd.random(q)**1.7)+.07*knots(.37,lambda q:rnd.uniform(-1,1,q))+rnd.uniform(-.02,.02,n),.05,.7)
  lap=np.clip(.012+.15*knots(.9,lambda q:rnd.random(q)**3.)+.02*knots(.2,lambda q:rnd.random(q))+rnd.uniform(-.005,.005,n),.004,.17)
  rut=.014*knots(1.9,lambda q:np.clip(rnd.random(q)*1.7-.6,0.,1.));ease=smooth(S/3.)*smooth((S[-1]-S)/8.);bare=bare*(.3+.7*ease)
  line=lambda d:h+PROUD-SLOPE*np.maximum(d,0.);W=(h+PROUD-gr)/SLOPE
  def lift(z):return (gr-.006)+(z-(gr-.006))*ease
  def sheet(what,ds,zs_,us,skin):
   K=len(ds);V=np.stack([C[:,:2]+Nn[:,:2]*d[:,None] for d in ds],1);V=np.concatenate([V,np.stack([lift(z) for z in zs_],1)[...,None]],2).reshape(-1,3)
   F=np.array([((j*K+i,(j+1)*K+i,(j+1)*K+i+1,j*K+i+1) if sg>0 else (j*K+i,j*K+i+1,(j+1)*K+i+1,(j+1)*K+i)) for j in range(n-1) for i in range(K-1)])
   me=mesh_of(what,V,F,np.stack([np.stack([np.full(n,u_),S],1) for u_ in us],1).reshape(-1,2));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.update();stand(me,skin,None,what);return len(F)
  part=[0.,.25,.5,.75,1.]
  faces+=sheet('Shoulder soil '+name,[-lap]+[bare*t for t in part],[h+.0012]+[line(bare*t)-rut*math.sin(math.pi*t) for t in part],[0.]+[.04+.96*t for t in part],soil)
  faces+=sheet('Shoulder turf '+name,[bare,(bare+W)/2,W+.02,W+.2],[line(bare),line((bare+W)/2),line(W+.02),gr-.03],[0.,.5,1.,1.],mt)
  SHOULDER.append(dict(C=C,D=D,Nn=Nn,S=S,bare=bare,rut=rut,ease=ease,dist=dist,gr=gr,slope=SLOPE,proud=PROUD))
  said.append('%s z %.1f to %.1f (%.0f m, %d stations), %.0f cm from the eye at the nearest, bare %.0f to %.0f cm'%(name,zz[0],zz[-1],S[-1],n,dist.min()*100,bare[dist<12].min()*100 if (dist<12).any() else 0,bare[dist<12].max()*100 if (dist<12).any() else 0))
 for o in woods:o.hide_viewport=False
 print('SHOULDER',('; '.join(said)+', falling %.0f %%, %d faces'%(SLOPE*100,faces)) if said else 'none built: no edge of the road with flat turf beside it',flush=True)

def real_fringe():
 # The longer grass along the edge of the road: where a mower leaves it, at the rim of the bare band of the
 # shoulder (real_shoulder), with a few clumps in the band and a few that lean out over the asphalt. Real blades
 # up to 20 cm long, most of them 5 to 12 cm, in the lawn's own skin, out to 27 m from the eye. It runs after real_grass, which makes that skin.
 blade=b.data.materials.get('Grass blades')
 if not SHOULDER or not blade:return
 rnd=np.random.default_rng(31)
 def clump(name,blades,wide,tall):
  V,F=[],[]
  for k in range(blades):
   x,y=rnd.normal(0,.33,2)*wide;a=rnd.uniform(0,6.28);h=tall*rnd.uniform(.4,1.15);lean=rnd.uniform(.15,.95)*h;t=rnd.uniform(.0017,.0032);n=len(V);dx,dy=math.cos(a),math.sin(a)
   for f,u,q in ((0.,0.,1.),(.55,.25,.85),(.85,.6,.55)):V+=[(x+dx*lean*u-dy*t*q,y+dy*lean*u+dx*t*q,h*f),(x+dx*lean*u+dy*t*q,y+dy*lean*u-dx*t*q,h*f)]
   V.append((x+dx*lean,y+dy*lean,h));F+=[(n,n+1,n+3),(n,n+3,n+2),(n+2,n+3,n+5),(n+2,n+5,n+4),(n+4,n+5,n+6)]
  return mesh_of(name,np.array(V),np.array(F))
 at=[]
 for e in SHOULDER:
  S,dist=e['S'],e['dist'];knot=np.arange(0.,S[-1]+1.6,1.6);patch=np.interp(S,knot,2.2*rnd.random(len(knot))**1.5)   # a mower takes the edge in stretches and leaves it in others
  per=np.where(dist<9.,24.,np.where(dist<17.,13.,np.where(dist<27.,7.,0.)))*patch*np.gradient(S)*e['ease']*e.get('much',1.);total=int(per.sum())
  if total<1:continue
  k=rnd.choice(len(S),total,p=per/per.sum());kind=rnd.random(total);b_=e['bare'][k]
  d=np.where(kind<.55,b_+rnd.normal(0,.05,total),np.where(kind<.75,b_+np.abs(rnd.normal(0,.12,total)),np.where(kind<.92,rnd.uniform(.05,1.,total)*b_,rnd.uniform(-.03,.04,total))))
  size=np.where(kind<.75,rnd.uniform(.6,1.25,total),rnd.uniform(.4,.8,total));along=rnd.uniform(-.5,.5,total)*np.gradient(S)[k]
  # Each clump stands on the shoulder where it is: on the fall of the ground, in the rut, or on the asphalt's edge.
  zf=e['C'][k,2]+e['proud']-e['slope']*np.maximum(d,0.)-e['rut'][k]*np.sin(math.pi*np.clip(d/b_,0.,1.));base=e['gr'][k]-.006;z=base+(zf-base)*e['ease'][k]-.004
  p=e['C'][k,:2]+e['Nn'][k,:2]*d[:,None]+e['D'][k,:2]*along[:,None];at.append(np.column_stack([p,z,size]))
 if not at:return
 at=np.concatenate(at);which=rnd.integers(0,3,len(at));a=rnd.uniform(0,6.28,len(at))
 for v,(blades,wide,tall) in enumerate(((16,.09,.11),(11,.06,.08),(22,.12,.14))):
  q=at[which==v]
  if not len(q):continue
  c,q_=np.cos(a[which==v])*q[:,3]/2,np.sin(a[which==v])*q[:,3]/2
  V=np.stack([np.stack([q[:,0]+sx*c-sy*q_,q[:,1]+sx*q_+sy*c,q[:,2]],1) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))],1).reshape(-1,3)
  o=stand(mesh_of('Edge grass places %d'%v,V,np.arange(len(V)).reshape(-1,4)),None);o.instance_type='FACES';o.use_instance_faces_scale=True;o.show_instancer_for_render=False
  t=stand(clump('Edge grass %d'%v,blades,wide,tall),blade);t.parent=o
 print('FRINGE',len(at),'clumps of longer grass along the edge of the road',flush=True)

def real_trackside():
 # The red and white kerbs of the circuit and the ground behind them, 5 to 7 m from a visitor at `bridge` and `track`.
 # The walk sweeps the kerb along the track as two ribbons with one small picture on them (track.js): flat red and
 # white with a ruled line every 39 cm, and behind it a dark slope 76 cm wide that dives under the lawn. So a kerb
 # read as a printed band with a navy skirt, and the lawn stopped at a ruler's edge a hand below the kerb. Here:
 #   kerb   cast concrete, painted. It keeps the walk's section (a ramp 59 cm wide that rises 5.3 cm, a back that falls
 #          6 cm in 14) and its red and white blocks where the walk has them. The paint is a film on the concrete: each
 #          block a shade apart, chalked by the sun, chipped to the concrete in patches, most along the foot of the
 #          ramp, where tires run, and along the crown. Rubber lies in streaks along the foot, grime in patches, soil
 #          on the back, and a joint crosses the kerb about every 10 ft, with dirt in it. No ruled lines.
 #   verge  the ground behind the kerb is at the level of the kerb's lower side, with no step up (FIM Standards for
 #          Circuits 2024, 4.8.2: verges "at the same level as the racetrack asphalt or the lower side of the kerbs
 #          avoiding any kind of positive step", "negative steps are permitted with a maximum of 2.5 cm"): the lawn
 #          comes up to the back of the kerb, 6 to 14 mm under its edge, and falls to the valley floor over 1.4 m.
 #          Soil and old clippings lie against the back of the kerb in a band 1 to 16 cm wide, never the same for a
 #          metre, and a little way up it. The dark slope of the walk is taken out. real_grass grows the lawn's
 #          blades on the verge and real_fringe the longer grass a mower leaves against a kerb.
 #   line   the white line at the edge of the track (17 cm, the walk's own) is paint on the track's stones, worn in
 #          patches, with rubber and dust on it.
 # It finds the kerb by its shape: a mesh with a picture on it whose corners lie at three heights only, 5, 10.3 and
 # 4.3 cm. WITHOUT=trackside leaves kerb and slope as the walk has them, to compare.
 if 'trackside' in os.getenv('WITHOUT',''):return
 RAMP,BACK,W,JOINT=.59,.14,1.4,.155;rnd=np.random.default_rng(41);eye=pos(*stop['eye']);ko=None
 mt=next((m for m in b.data.materials if m.name.startswith('Spring turf')),None)
 def world(o):
  me=o.data;V=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',V);M=np.array(o.matrix_world);return V.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 for o in b.data.objects:
  if o.type!='MESH' or not o.data.uv_layers or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Surface'):continue
  V=world(o);hs=np.unique(np.round(V[:,2],3))
  if len(hs)==3 and np.allclose(hs,(.043,.05,.103),atol=.0015):ko=o;break
 old=next((n.image for n in ko.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE'),None) if ko else None
 if ko is None or mt is None or old is None:print('TRACKSIDE none built: no kerb with corners at 5, 10.3 and 4.3 cm in this scene',flush=True);return
 me=ko.data;L=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',L);U=np.empty(len(me.loops)*2,np.float32);me.uv_layers[0].data.foreach_get('uv',U);uvv=np.zeros(len(V));uvv[L]=U.reshape(-1,2)[:,1]
 low,top_,front=np.abs(V[:,2]-.043)<.002,np.abs(V[:,2]-.103)<.002,np.abs(V[:,2]-.05)<.002;key=np.round(uvv,3)
 bi=np.flatnonzero(low);bi=bi[np.argsort(key[bi],kind='stable')];ks,kn=np.unique(key[bi],return_counts=True)
 ci=np.flatnonzero(top_);ci=ci[np.argsort(key[ci],kind='stable')];cs,cn=np.unique(key[ci],return_counts=True)
 if not ((kn==2).all() and (cn==4).all() and len(ks)==len(cs)):print('TRACKSIDE none built: the kerb is not two ribbons a side any more (track.js)',flush=True);return
 Bp,Cp=V[bi].reshape(-1,2,3),V[ci].reshape(-1,4,3);sides=[]
 for first in (0,1):
  B=[Bp[0,first]]
  for i in range(1,len(Bp)):B.append(Bp[i,int(np.linalg.norm(Bp[i,:,:2]-B[-1][:2],axis=1).argmin())])
  B=np.array(B);sides.append((B,np.array([Cp[i,int(np.linalg.norm(Cp[i,:,:2]-B[i,:2],axis=1).argmin())] for i in range(len(B))])))
 # The dark slope behind the kerb goes: every face of that graphite that runs from 4.3 cm up to 5.5 cm down.
 gone=0
 for o in b.data.objects:
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Finish 29333b'):continue
  G=world(o);lo_,hi_=np.abs(G[:,2]+.055)<.002,np.abs(G[:,2]-.043)<.002
  if not (lo_.any() and hi_.any()):continue
  bm=bmesh.new();bm.from_mesh(o.data);kill=[f for f in bm.faces if all(lo_[v.index] or hi_[v.index] for v in f.verts) and any(lo_[v.index] for v in f.verts) and any(hi_[v.index] for v in f.verts)];gone+=len(kill)
  bmesh.ops.delete(bm,geom=kill,context='FACES');bm.to_mesh(o.data);bm.free()
 # Soil against the back of the kerb: dark where it is damp, with old clippings and thatch on it.
 soil=b.data.materials.new('Verge soil');q=Nodes(soil)
 earth=q.mix(q.span(q.noise(2.6,3.,.6,(4,1,7)),.32,.68,0.,1.,True),(.040,.030,.021,1),(.092,.070,.047,1));earth=q.mix(q.span(q.noise(150.,2.,.6,(8,2,5)),.55,.75,0.,.6,True),earth,(.21,.18,.11,1))
 q.set(Base_Color=q.vec('SCALE',earth,scale=q.span(q.noise(260.,2.,.6,(1,5,9)),.25,.75,.75,1.25)),Roughness=.95,Normal=q.bump(q.noise(170.,3.,.6,(6,3,2)),1.,.004));q.bs.inputs['Specular IOR Level'].default_value=.15
 woods=[o for o in b.data.objects if o.name.startswith(('Forest ','Far forest '))]
 for o in woods:o.hide_viewport=True
 b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get()
 def under(x,y):
  hit,loc,_,ix,ob,_=s.ray_cast(dep,Vector((x,y,1.2)),Vector((0,0,-1)),distance=2.4)
  if not hit or ob.type!='MESH' or not ob.data.materials:return '',0.
  m=ob.data.materials[ob.data.polygons[ix].material_index if ix<len(ob.data.polygons) else 0];return (m.name if m else ''),loc.z
 smooth=lambda t:(lambda t:t*t*(3.-2.*t))(np.clip(t,0.,1.));faces=0;said=[];length=0.
 def sheet(what,P2,Nn,ds,zs,us,S,skin):
  K,n=len(ds),len(S);Vs=np.stack([np.column_stack([P2+Nn*np.broadcast_to(d,(n,))[:,None],np.broadcast_to(z,(n,))]) for d,z in zip(ds,zs)],1).reshape(-1,3)
  F=np.array([(j*K+i,(j+1)*K+i,(j+1)*K+i+1,j*K+i+1) for j in range(n-1) for i in range(K-1)])
  if np.cross(Vs[F[0,1]]-Vs[F[0,0]],Vs[F[0,3]]-Vs[F[0,0]])[2]<0:F=F[:,::-1].copy()
  m_=mesh_of(what,Vs,F,np.stack([np.column_stack([np.full(n,u_),S]) for u_ in us],1).reshape(-1,2));m_.polygons.foreach_set('use_smooth',np.ones(len(F),bool));m_.update();stand(m_,skin,None,what);return len(F)
 for k,(B,C) in enumerate(sides):
  S0=np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(B[:,:2],axis=0).T))]);out=(B-C)[:,:2];wide=np.linalg.norm(out,axis=1);out/=wide[:,None];sl=float(np.median((C[:,2]-B[:,2])/wide));length+=S0[-1]/2
  # Is there lawn beside the kerb, and how high? Looked at 1.6 m out from every corner of the ribbon.
  seen=[under(*(B[i,:2]+out[i]*1.6)) for i in range(len(B))];lawn=np.array([float(n_.startswith(('Spring turf','Mown lawn')) and abs(z_)<.12) for n_,z_ in seen]);g0=np.array([z_ for n_,z_ in seen]);g0=np.where(lawn>.5,g0,np.median(g0[lawn>.5]) if (lawn>.5).any() else 0.)
  st=[0.]
  while st[-1]<S0[-1]:st.append(st[-1]+min(.6,max(.04,math.hypot(float(np.interp(st[-1],S0,B[:,0]))-eye.x,float(np.interp(st[-1],S0,B[:,1]))-eye.y)/160.)))
  S=np.array(st[:-1]+[S0[-1]]);n=len(S);P2=np.column_stack([np.interp(S,S0,B[:,0]),np.interp(S,S0,B[:,1])]);Nn=np.column_stack([np.interp(S,S0,out[:,0]),np.interp(S,S0,out[:,1])]);Nn/=np.linalg.norm(Nn,axis=1)[:,None]
  hb=np.interp(S,S0,B[:,2]);gr=np.interp(S,S0,g0);ease=smooth(np.interp(S,S0,lawn));dist=np.hypot(P2[:,0]-eye.x,P2[:,1]-eye.y)
  knots=lambda step,draw:(lambda kk:np.interp(S,kk,draw(len(kk))))(np.arange(0.,S[-1]+step,step))
  bare=np.clip(.012+.12*knots(1.9,lambda c:rnd.random(c)**1.8)+.025*knots(.31,lambda c:rnd.uniform(-1,1,c))+rnd.uniform(-.005,.005,n),.008,.16)
  lap=np.clip(.006+.03*knots(.8,lambda c:rnd.random(c)**2.)+rnd.uniform(-.003,.003,n),.003,.045);drop=.006+.008*knots(2.7,lambda c:rnd.random(c));top=hb-drop
  t=lambda d:gr+(top-gr)*(1.-smooth(d/W));lift=lambda z:(gr-.006)+(z-(gr-.006))*ease;heap=hb+.003-top
  faces+=sheet('Verge soil %d'%k,P2,Nn,[-lap,0.,bare*.35,bare*.7,bare],[lift(hb+lap*sl+.0015),lift(hb+.003),lift(t(bare*.35)+heap*.42),lift(t(bare*.7)+heap*.09),lift(t(bare))],[0.,.1,.4,.7,1.],S,soil)
  far=[bare+(W-bare)*f for f in (0.,.2,.45,.7,1.)]
  faces+=sheet('Verge turf %d'%k,P2,Nn,far+[W+.15],[lift(t(d)) for d in far]+[gr-.03],[0.,.2,.45,.7,1.,1.],S,mt)
  D=np.column_stack([np.gradient(P2[:,0],S),np.gradient(P2[:,1],S)]);D/=np.maximum(np.linalg.norm(D,axis=1),1e-9)[:,None]
  SHOULDER.append(dict(C=np.column_stack([P2,top]),D=D,Nn=Nn,S=S,bare=bare,rut=np.zeros(n),ease=ease,dist=dist,gr=gr,slope=float(np.median(top-gr))/W,proud=0.,much=.55))
  said.append('%.0f m, %d stations, %.1f m from the eye at the nearest, lawn %.0f to %.0f mm under the back of the kerb, %d of %d corners without lawn beside them'%(S0[-1],n,dist.min(),(hb-gr).min()*1000,(hb-gr).max()*1000,int((lawn<.5).sum()),len(B)))
 for o in woods:o.hide_viewport=False
 # The kerb's skin. `across` says how far a place is from the foot of the ramp, in metres, round the crown and down the back.
 at=me.attributes.new('across','FLOAT','POINT');at.data.foreach_set('value',np.where(front,0.,np.where(top_,RAMP,RAMP+BACK)).astype(np.float32));rep=length/max(float(ks[-1]-ks[0]),1.)
 def tools(g):
  def fog(scale,detail=2.,rough=.5,shift=(0,0,0),at=None):
   n=g.node('TexNoise',noise_dimensions='2D');g.put(n,'Scale',scale);g.put(n,'Detail',detail);g.put(n,'Roughness',rough);g.L.new(g.vec('ADD',at if at is not None else g.spot,shift),n.inputs['Vector']);return n.outputs[0]
  def xy(x,y):
   n=g.node('CombineXYZ');g.put(n,0,x);g.put(n,1,y);return n.outputs[0]
  def times(*v):
   o_=v[0]
   for x in v[1:]:o_=g.math('MULTIPLY',o_,x)
   return o_
  return fog,xy,times
 km=b.data.materials.new('Circuit kerb');g=Nodes(km);fog,xy,times=tools(g)
 uv=g.node('SeparateXYZ');g.L.new(g.node('UVMap').outputs[0],uv.inputs[0]);v=uv.outputs[1];along=g.math('MULTIPLY',v,rep);acr=g.node('Attribute',attribute_name='across').outputs['Fac']
 # Which block a place is in is read from the walk's own picture (white is light in green, red is not), so the blocks
 # stay where the walk has them. The edge of a block wavers a few millimetres, as paint cut in by hand does.
 look=xy(.5,g.math('ADD',v,g.math('MULTIPLY',g.math('SUBTRACT',fog(34.,1.),.5),.012/rep)));tex=g.node('TexImage');tex.image=old;g.L.new(look,tex.inputs[0]);ch=g.node('SeparateXYZ');g.L.new(tex.outputs[0],ch.inputs[0])
 white=g.span(ch.outputs[1],.25,.4,0.,1.);blk=g.node('TexWhiteNoise',noise_dimensions='1D');g.put(blk,'W',g.math('FLOOR',g.math('MULTIPLY',v,2.)));own=blk.outputs['Value']
 red=g.mix(g.span(fog(1.3,2.,.6,(2,5,1)),.35,.75,0.,.5,True),g.vec('SCALE',(.31,.017,.02),scale=g.span(own,0.,1.,.8,1.15)),(.36,.075,.062,1))
 paint=g.mix(white,red,g.vec('SCALE',(.71,.70,.655),scale=g.span(own,0.,1.,.9,1.05)))
 conc=g.vec('SCALE',(.34,.33,.30),scale=g.math('MULTIPLY',g.span(fog(55.,2.,.6,(3,1,4)),.25,.75,.8,1.2),g.span(fog(700.,1.,.5,(7,2,2)),.2,.8,.84,1.16)))
 # Where the paint is gone: in patches, more along the foot of the ramp and along the crown, and beside every joint.
 jd=g.math('MULTIPLY',g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('ADD',v,JOINT)),.5)),rep)
 foot=g.span(acr,0.,.34,1.,0.,True);crown=g.span(g.math('ABSOLUTE',g.math('SUBTRACT',acr,RAMP)),0.,.035,1.,0.,True);seam=g.span(jd,0.,.03,1.,0.,True)
 need=g.math('SUBTRACT',g.math('SUBTRACT',g.math('SUBTRACT',.67,g.math('MULTIPLY',foot,.12)),g.math('MULTIPLY',crown,.1)),g.math('ADD',g.math('MULTIPLY',seam,.09),g.math('MULTIPLY',g.math('SUBTRACT',fog(.3,2.,.6,(1,6,3)),.5),.16)))
 chip=g.span(g.math('SUBTRACT',fog(24.,3.,.7,(5,8,2)),need),-.015,.015,0.,1.,True)
 streak=g.span(fog(1.,2.,.55,at=xy(g.math('MULTIPLY',acr,70.),g.math('MULTIPLY',along,.4))),.42,.7,0.,1.,True)
 rubber=times(streak,g.span(acr,.03,.5,1.,0.,True),g.span(fog(.22,2.,.6,(4,4,9)),.3,.65,.2,1.,True))
 # and in smears a hand wide and a few metres long, where a car has run wide
 rubber=g.math('MAXIMUM',rubber,times(g.span(fog(1.,2.,.6,at=xy(g.math('MULTIPLY',acr,8.),g.math('MULTIPLY',along,.55))),.5,.68,0.,.7,True),g.span(acr,0.,.46,1.,0.,True)))
 grime=g.span(fog(3.2,3.,.65,(6,1,8)),.42,.75,0.,1.,True);back=g.math('MULTIPLY',g.span(acr,RAMP+.01,RAMP+BACK,.15,1.,True),g.span(fog(9.,2.,.6,(2,2,7)),.25,.7,.35,1.,True))
 groove=g.span(jd,.003,.0055,1.,0.,True)
 col=g.mix(chip,paint,conc);col=g.mix(g.math('MULTIPLY',grime,.4),col,(.15,.13,.10,1));col=g.mix(g.math('MULTIPLY',rubber,.72),col,(.018,.018,.02,1))
 col=g.mix(g.math('MULTIPLY',back,.6),col,(.10,.08,.055,1));col=g.mix(g.math('MULTIPLY',g.math('MAXIMUM',groove,g.math('MULTIPLY',seam,.25)),.85),col,(.035,.03,.026,1))
 height=g.math('SUBTRACT',g.math('ADD',g.math('MULTIPLY',g.math('SUBTRACT',1.,chip),.0005),g.math('MULTIPLY',fog(800.,2.,.6,(9,9,1)),.0004)),g.math('MULTIPLY',groove,.005))
 g.set(Base_Color=col,Roughness=g.math('SUBTRACT',g.span(chip,0.,1.,.5,.88),g.math('MULTIPLY',rubber,.08)),Normal=g.bump(height,1.,1.));me.materials[0]=km
 # The white line at the edge of the track: every flat face at the track's own height in the white of the kerbs.
 lm=b.data.materials.new('Circuit edge line');g=Nodes(lm);fog,xy,times=tools(g);lined=0
 def cells(feature):
  n=g.node('TexVoronoi',feature=feature,voronoi_dimensions='2D');g.put(n,'Scale',STONE);g.L.new(g.spot,n.inputs['Vector']);return n
 tone=g.node('SeparateXYZ');g.L.new(cells('F1').outputs['Color'],tone.inputs[0]);r1,r3=tone.outputs[0],tone.outputs[2]
 body=g.span(g.math('SUBTRACT',cells('DISTANCE_TO_EDGE').outputs['Distance'],g.math('ADD',.02,g.math('MULTIPLY',r3,.16))),0.,.045,0.,1.,True);gap=g.math('SUBTRACT',1.,body)
 worn=g.math('MULTIPLY',g.span(fog(13.,2.,.6,(5,8,2)),.6,.76,0.,1.,True),g.span(r3,.25,.6,0.,1.,True))
 col=g.mix(worn,g.vec('SCALE',(.70,.70,.66),scale=g.math('MULTIPLY',g.span(fog(3.,2.,.6,(6,6,1)),.3,.7,.86,1.04),g.math('SUBTRACT',1.,g.math('MULTIPLY',gap,.16)))),g.vec('SCALE',CIRCUIT,scale=g.math('MULTIPLY',g.span(r1,0.,1.,.62,1.4),g.math('SUBTRACT',1.,g.math('MULTIPLY',gap,.48)))))
 col=g.mix(g.math('MULTIPLY',g.span(fog(.6,2.,.6,(7,7,1)),.3,.68,0.,1.,True),.3),col,(.14,.125,.10,1));col=g.mix(g.math('MULTIPLY',g.span(fog(1.7,3.,.65,(3,9,5)),.52,.78,0.,1.,True),.45),col,(.02,.02,.022,1))
 g.set(Base_Color=col,Roughness=g.span(worn,0.,1.,.62,.88),Normal=g.bump(g.math('MULTIPLY',body,g.span(worn,0.,1.,.0005,.0011)),1.,1.))
 for o in b.data.objects:
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or 'e8e9e5' not in o.data.materials[0].name:continue
  G=world(o);flat=np.abs(G[:,2]-.05)<.0005
  if flat.sum()<1000:continue
  o.data.materials.append(lm);slot=len(o.data.materials)-1
  for p in o.data.polygons:
   if all(flat[i] for i in p.vertices):p.material_index=slot;lined+=1
 print('TRACKSIDE kerb of %.0f m a side as painted concrete, a joint every %.2f m; %d faces of dark slope taken out; verge and soil in %d faces (%s); %d faces of edge line as paint'%(length,rep,gone,faces,'; '.join(said),lined),flush=True)

def real_barrier():
 # The concrete wall round the outside of the circuit (track.js): 7.7 m to the right of a visitor on the grid at
 # `track`, across the track from `bridge`. The walk sweeps it along the track as three ribbons: two faces that wear
 # one small picture, 512 x 128 dots (a grey with printed specks, a ruled line every 4 m, a navy band and a red line
 # along the top), and a top of bare metal. Its track face leans back 11 cm and no length has an end. So the wall
 # read as a printed band. Here it is a wall of cast lengths, on the same line and to the same height:
 #   shape    a length wherever the walk rules a line, 4 m on the straights, 31 cm thick (the walk's top) and plumb
 #            on both faces (FIA Appendix O, 7.8: "where the estimated impact angle is low a continuous, vertical
 #            barrier is required"); every edge broken by a 3/4 in chamfer, so a joint is a groove, with a dark
 #            filler board set back in its 20 mm; each length goes 5 cm into the ground, and no two stand to the
 #            same hair
 #   paint    the walk's navy band and its red line are paint on the concrete of both faces: a film the sun has
 #            chalked in patches, chipped to the concrete beside the joints, along the top edge and here and there
 #   weather  each length a shade apart, soft clouds in the concrete, dirt run down from the top edge in thin
 #            streaks (pale dust on the navy, dark on the concrete), a darker top, dirt beside the joints
 #   ground   soil splashed up the foot from the lawn and damp low down, the longer grass a mower leaves against a
 #            wall (real_fringe), and in a few places the black smear of a tire that has rubbed along the track face
 # It finds the wall by its shape: a mesh with a picture on it whose corners lie at two heights only, -6 cm and
 # 1.04 m. It runs before real_grass, so blades grow up to the plumb face. WITHOUT=barrier leaves the ribbons.
 if 'barrier' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;C,SINK,GAP,BAND,LINE=.75*in_,.05,.02,.223,.043;rnd=np.random.default_rng(58);eye=pos(*stop['eye']);wo=None
 def world(o):
  me=o.data;V=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',V);M=np.array(o.matrix_world);return V.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 for o in b.data.objects:
  if o.type!='MESH' or not o.data.uv_layers or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Surface'):continue
  V=world(o);hs=np.unique(np.round(V[:,2],3))
  if len(hs)==2 and np.allclose(hs,(-.06,1.04),atol=.002) and len(V)>400:wo=o;break
 if wo is None:print('BARRIER none built: no wall with corners at -6 cm and 1.04 m in this scene',flush=True);return
 me=wo.data;Lp=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',Lp);U=np.empty(len(me.loops)*2,np.float32);me.uv_layers[0].data.foreach_get('uv',U);uu=np.zeros(len(V));uu[Lp]=U.reshape(-1,2)[:,0]
 key=np.round(uu,3);high=V[:,2]>.5;rows=[]
 for k in np.unique(key):
  i=np.flatnonzero(key==k);t,f=i[high[i]],i[~high[i]]
  if len(t)!=2 or len(f)!=2:rows=None;break
  # The back stands plumb in the walk, so its top lies over its foot: the other top is the track side's.
  off=[min(float(np.linalg.norm(V[a,:2]-V[c,:2])) for c in f) for a in t];bk,fr=t[int(np.argmin(off))],t[int(np.argmax(off))];rows.append((k,V[fr,0],V[fr,1],V[bk,0],V[bk,1],V[fr,2]))
 if not rows:print('BARRIER none built: the wall is not two ribbons with a line every 4 m any more (track.js)',flush=True);return
 R=np.array(rows);ends=np.arange(math.ceil(R[0,0]-1e-6),math.floor(R[-1,0]+1e-6)+1.);E=np.column_stack([np.interp(ends,R[:,0],R[:,j]) for j in (1,2,3,4)]);TOP=float(np.median(R[:,5]));n=len(ends)-1
 if n<8:print('BARRIER none built: the wall has no line every 4 m to cut it by (track.js)',flush=True);return
 # The ribbons go: both faces, and the metal top, every face of that metal that lies flat at the wall's height.
 gone=len(me.polygons);b.data.objects.remove(wo,do_unlink=True)
 for o in list(b.data.objects):
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Finish 97a0a6'):continue
  G=world(o);flat=np.abs(G[:,2]-TOP)<.002
  if flat.sum()<400:continue
  bm=bmesh.new();bm.from_mesh(o.data);kill=[f for f in bm.faces if all(flat[v.index] for v in f.verts)];gone+=len(kill);bmesh.ops.delete(bm,geom=kill,context='FACES');bm.to_mesh(o.data);bm.free()
 woods=[o for o in b.data.objects if o.name.startswith(('Forest ','Far forest '))]
 for o in woods:o.hide_viewport=True
 b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get()
 def under(x,y):
  hit,loc,_,ix,ob,_=s.ray_cast(dep,Vector((x,y,1.2)),Vector((0,0,-1)),distance=2.4)
  if not hit or ob.type!='MESH' or not ob.data.materials:return '',0.
  m=ob.data.materials[ob.data.polygons[ix].material_index if ix<len(ob.data.polygons) else 0];return (m.name if m else ''),loc.z
 Vq,Jq,A_,boards,tins,lawns,g0s,lens=[],[],[],[],[],[],[],[];run=0.
 for k in range(n):
  a_in,b_in,a_out,b_out=E[k,:2],E[k+1,:2],E[k,2:],E[k+1,2:];u_in=(b_in-a_in)/np.linalg.norm(b_in-a_in);u_out=(b_out-a_out)/np.linalg.norm(b_out-a_out)
  p0,p1,q0,q1=a_in+u_in*GAP/2,b_in-u_in*GAP/2,a_out+u_out*GAP/2,b_out-u_out*GAP/2;L=float(np.linalg.norm(p1-p0));mid=(p0+p1)/2;nrm=(q0+q1)/2-mid;nrm/=np.linalg.norm(nrm)
  # Is there lawn at the foot on the track side, and how high does it lie?
  what,gz=under(*(mid-nrm*.2));lawn=what.startswith(('Spring turf','Mown lawn')) and abs(gz)<.2;g0=float(gz) if lawn else -.06
  shift=rnd.uniform(-.0015,.0015);zt=TOP+rnd.uniform(-.002,.002);zb=g0-SINK;secs=[];ends_=[]
  for t,inset in ((0.,1),(C/L,0),(1.-C/L,0),(1.,1)):
   I=p0+(p1-p0)*t;O=q0+(q1-q0)*t;ac=O-I;T=float(np.linalg.norm(ac));ac=ac/T;I=I+ac*shift
   prof=[(C,zb),(C,zt-C),(C,zt-C),(T-C,zt-C),(T-C,zt-C),(T-C,zb)] if inset else [(0.,zb),(0.,zt-C),(C,zt),(T-C,zt),(T,zt-C),(T,zb)]
   secs.append(([(I[0]+ac[0]*x,I[1]+ac[1]*x,z) for x,z in prof],t,ac))
   # The filler board in the joint: 6 mm behind the foot of the chamfers and a centimetre under the top.
   if inset:ends_.append([(I[0]+ac[0]*x,I[1]+ac[1]*x,z) for x,z in ((C+.006,zb),(C+.006,zt-C-.01),(T-C-.006,zt-C-.01),(T-C-.006,zb))])
  for (Pa,ta,na),(Pb,tb,nb) in zip(secs,secs[1:]):
   for i in range(5):Vq+=[Pa[i],Pa[i+1],Pb[i+1],Pb[i]];A_+=[(run+ta*L,ta*L,L,k,-na[0],-na[1])]*2+[(run+tb*L,tb*L,L,k,-nb[0],-nb[1])]*2
  for Pc,tc,nc in (secs[0],secs[-1]):Vq+=[Pc[0],Pc[1],Pc[3],Pc[5]];A_+=[(run+tc*L,tc*L,L,k,-nc[0],-nc[1])]*4
  boards.append(ends_);tins.append(-nrm);lawns.append(float(lawn));g0s.append(g0);lens.append(L);run+=L+GAP
 for o in woods:o.hide_viewport=False
 for k in range(n):
  a,c=boards[k-1][1],boards[k][0]
  if math.dist(a[0],c[0])<.08:
   for i in range(3):Jq+=[a[i],a[i+1],c[i+1],c[i]]
 cast=b.data.materials.new('Circuit wall cast');board=b.data.materials.new('Circuit wall joint');A_=np.array(A_,np.float32)
 wm=mesh_of('Circuit wall cast',np.array(Vq,float),np.arange(len(Vq)).reshape(-1,4))
 for j,nm in enumerate(('run','in_length','length','which')):wm.attributes.new(nm,'FLOAT','POINT').data.foreach_set('value',np.ascontiguousarray(A_[:,j]))
 tv=np.zeros((len(A_),3),np.float32);tv[:,:2]=A_[:,4:6];wm.attributes.new('to_track','FLOAT_VECTOR','POINT').data.foreach_set('vector',tv.ravel());stand(wm,cast)
 if Jq:stand(mesh_of('Circuit wall joints',np.array(Jq,float),np.arange(len(Jq)).reshape(-1,4)),board)
 g=Nodes(board);g.set(Base_Color=(.035,.03,.026,1),Roughness=.95)
 # What real_fringe needs to stand longer grass against the foot of the track face, in stretches.
 Pc=E[:,:2];Sc=np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(Pc,axis=0).T))]);tn=np.array(tins);lw=np.array(lawns);gg=np.array(g0s)
 cn=np.vstack([tn[:1],(tn[:-1]+tn[1:])/2,tn[-1:]]);cl=np.concatenate([lw[:1],np.minimum(lw[:-1],lw[1:]),lw[-1:]]);cg=np.concatenate([gg[:1],(gg[:-1]+gg[1:])/2,gg[-1:]]);st=[0.]
 while st[-1]<Sc[-1]:st.append(st[-1]+min(.6,max(.04,math.hypot(float(np.interp(st[-1],Sc,Pc[:,0]))-eye.x,float(np.interp(st[-1],Sc,Pc[:,1]))-eye.y)/160.)))
 S=np.array(st[:-1]+[Sc[-1]]);m_=len(S);P2=np.column_stack([np.interp(S,Sc,Pc[:,0]),np.interp(S,Sc,Pc[:,1])]);Nn=np.column_stack([np.interp(S,Sc,cn[:,0]),np.interp(S,Sc,cn[:,1])]);Nn/=np.linalg.norm(Nn,axis=1)[:,None]
 D=np.column_stack([np.gradient(P2[:,0],S),np.gradient(P2[:,1],S)]);D/=np.maximum(np.linalg.norm(D,axis=1),1e-9)[:,None];gr=np.interp(S,Sc,cg);dist=np.hypot(P2[:,0]-eye.x,P2[:,1]-eye.y)
 knots=lambda step,draw:(lambda kk:np.interp(S,kk,draw(len(kk))))(np.arange(0.,S[-1]+step,step))
 bare=np.clip(.05+.07*knots(2.3,lambda c:rnd.random(c)**1.5)+rnd.uniform(-.008,.008,m_),.03,.14)
 SHOULDER.append(dict(C=np.column_stack([P2,gr]),D=D,Nn=Nn,S=S,bare=bare,rut=np.zeros(m_),ease=np.interp(S,Sc,cl),dist=dist,gr=gr,slope=0.,proud=0.,much=env('WALL_GRASS',.6)))
 # The skin. On the wall, in metres: d along it, w from the near end of a length, h above the lawn, dn down from the top.
 FOOT=float(np.median(gg));TOPH=TOP-FOOT;g=Nodes(cast)
 def xy(x,y):
  q=g.node('CombineXYZ');g.put(q,0,x);g.put(q,1,y);return q.outputs[0]
 def fog(x,y,detail=2.,rough=.55):
  q=g.node('TexNoise',noise_dimensions='2D');g.put(q,'Scale',1.);g.put(q,'Detail',detail);g.put(q,'Roughness',rough);g.L.new(xy(x,y),q.inputs['Vector']);return q.outputs[0]
 def rand(x,y):
  q=g.node('TexWhiteNoise',noise_dimensions='2D');g.L.new(xy(x,y),q.inputs['Vector']);return q.outputs['Value']
 def times(*v):
  out=v[0]
  for x in v[1:]:out=g.math('MULTIPLY',out,x)
  return out
 mul=lambda v,k_:g.math('MULTIPLY',v,k_);less=lambda mark,share:g.math('SUBTRACT',1.,g.math('MULTIPLY',mark,share));sway=lambda value,by:g.math('MULTIPLY',g.math('SUBTRACT',value,.5),by)
 att=lambda nm:g.node('Attribute',attribute_name=nm).outputs['Fac'];d,w,ln,blk=att('run'),att('in_length'),att('length'),att('which')
 sp=g.node('SeparateXYZ');g.L.new(g.spot,sp.inputs[0]);nn=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],nn.inputs[0])
 dot=g.node('VectorMath',operation='DOT_PRODUCT');g.L.new(g.where.outputs['Normal'],dot.inputs[0]);g.L.new(g.node('Attribute',attribute_name='to_track').outputs['Vector'],dot.inputs[1]);to=dot.outputs['Value']
 h=g.math('SUBTRACT',sp.outputs[2],FOOT);dn=g.math('SUBTRACT',TOPH,h);topf=g.math('GREATER_THAN',nn.outputs[2],.9);wallf=g.math('LESS_THAN',nn.outputs[2],.3)
 inner=mul(wallf,g.math('GREATER_THAN',to,.5));outer=mul(wallf,g.math('LESS_THAN',to,-.5));longf=g.math('ADD',inner,outer);jd=g.math('MINIMUM',w,g.math('SUBTRACT',ln,w))
 # Rain takes the dirt of the top down the face, further in some places than in others, and leaves it beside the joints.
 reach=g.span(fog(mul(d,4.),3.),.25,.75,.18,.95,True);thin=g.math('MAXIMUM',g.span(fog(mul(d,40.),mul(h,1.2),2.,.6),.52,.68,0.,1.,True),g.span(fog(mul(d,15.),mul(h,.8),1.,.5),.56,.7,0.,.8,True))
 streak=times(thin,g.span(dn,0.,reach,1.,0.,True),g.span(fog(mul(d,.4),5.),.36,.64,.5,1.,True),longf);wash=times(g.span(dn,0.,.12,1.,0.,True),g.span(fog(mul(d,.8),1.),.3,.7,.3,1.,True),longf)
 leak=times(g.span(g.math('ADD',jd,sway(fog(mul(h,9.),mul(blk,1.7)),.05)),0.,.08,1.,0.,True),g.span(fog(mul(h,3.),mul(blk,5.3)),.3,.6,.2,1.,True),longf)
 # Against the foot: soil the rain has splashed up from the lawn, and damp low down.
 lift=g.math('ADD',sway(fog(mul(d,2.1),11.,2.,.6),.12),sway(fog(mul(d,17.),4.,2.,.6),.04));low=g.math('ADD',h,lift);splash=mul(g.span(low,0.,.26,1.,0.,True),longf);damp=mul(g.span(low,0.,.09,1.,0.,True),longf)
 # A tire rubbed along the track face leaves a black smear that wanders, in fine lines.
 hs=g.math('ADD',h,sway(fog(mul(d,.5),2.),.08));some=g.span(fog(mul(d,.05),9.),.5,.6,0.,1.,True);reachh=mul(g.span(h,.12,.24,0.,1.,True),g.span(h,.5,.68,1.,0.,True))
 scuff=times(g.span(fog(mul(d,.3),mul(hs,8.5),1.,.5),.64,.72,0.,1.,True),g.span(fog(mul(d,1.7),mul(h,150.),1.,.5),.3,.7,.45,1.,True),some,reachh,inner)
 # The paint: a navy band along the top of both faces and a red line under it, where the walk has them. Its lower
 # edges waver a few millimetres. The film is chalked in patches and gone in chips, most beside the joints and along the top edge.
 edge=g.math('ADD',dn,sway(fog(mul(d,26.),2.),.004));painted=mul(g.math('LESS_THAN',nn.outputs[2],.8),g.math('LESS_THAN',edge,BAND+LINE));isred=g.math('GREATER_THAN',edge,BAND)
 chalk=g.span(fog(mul(d,.9),mul(h,2.3),2.,.6),.3,.72,0.,1.,True);navy=g.mix(mul(chalk,.45),g.vec('SCALE',NAVY,scale=g.span(rand(blk,9.),0.,1.,.9,1.12)),(.062,.085,.118,1))
 film=g.mix(isred,navy,g.mix(mul(chalk,.45),(.30,.018,.02,1),(.36,.08,.066,1)))
 seam=g.span(jd,0.,.035,1.,0.,True);rim=g.span(dn,0.,.03,1.,0.,True)
 need=g.math('SUBTRACT',g.math('SUBTRACT',.75,g.math('ADD',mul(seam,.13),mul(rim,.10))),g.math('ADD',mul(scuff,.2),sway(fog(mul(d,.3),mul(h,.3),2.,.6),.14)))
 chip=g.span(g.math('SUBTRACT',fog(mul(d,22.),mul(h,22.),3.,.7),need),-.012,.012,0.,1.,True);paint=mul(painted,g.math('SUBTRACT',1.,chip))
 # Colour: concrete in soft clouds, length by length, the weathered top, the film of paint with dust on it, then what lies on both.
 tone=times(g.span(rand(blk,3.),0.,1.,.87,1.08),less(g.span(fog(mul(d,.22),mul(h,.9),3.,.6),.45,.75,0.,1.,True),.14),g.span(g.noise(.5,3.,.55),.3,.7,.93,1.07),g.span(g.noise(7.,2.,.6,(4,1,8)),.3,.7,.955,1.045),g.span(g.noise(2.1,3.,.6,(6,2,3)),.3,.7,.95,1.05),g.span(g.noise(140.,2.,.6,(2,2,5)),.3,.7,.96,1.04))
 tone=g.math('MULTIPLY',tone,g.math('ADD',1.,mul(topf,g.math('SUBTRACT',g.span(g.noise(2.,3.,.6,(7,7,1)),.3,.7,.70,.97,True),1.))))
 conc=g.vec('SCALE',BARRIER,scale=times(tone,less(streak,.42),less(wash,.16),less(leak,.2)));film=g.mix(mul(g.math('MAXIMUM',streak,mul(wash,.6)),.3),film,(.20,.19,.17,1))
 col=g.mix(paint,conc,film);col=g.mix(mul(splash,.6),col,(.12,.095,.058,1));col=g.mix(mul(damp,.5),col,(.05,.045,.035,1));col=g.mix(mul(scuff,.85),col,(.016,.016,.018,1))
 rough=g.math('SUBTRACT',g.math('ADD',g.span(g.noise(1.3,2.,.5,(1,5,2)),.3,.7,.72,.86),mul(topf,.06)),g.math('ADD',mul(paint,.2),mul(scuff,.2)))
 g.set(Base_Color=col,Roughness=rough,Normal=g.bump(g.math('ADD',mul(g.noise(400.,2.,.6,(3,3,3)),.00025),mul(paint,.0003)),1.,1.))
 print('BARRIER %d lengths of %.2f to %.2f m cast with a %.0f mm chamfer, %d joints filled, %.2f m above the lawn and %.0f cm thick, lawn at the foot of %d, %.1f m from the eye at the nearest (%d faces of the ribbons taken out)'%(n,min(lens),max(lens),C*1000,len(Jq)//12,TOPH,float(np.linalg.norm(E[0,2:]-E[0,:2]))*100,int(lw.sum()),float(dist.min()),gone),flush=True)

def real_cut():
 # The banks of the cut where the road leaves the valley, behind a visitor at the Main entrance. The walk lays the
 # hills as one smooth sheet with a picture of a forest floor on it, and no tree stands in the cut (landscape.js). So
 # both banks were bare and smooth like a carpet, 33 m and more from the visitor, and met the mown lawn in a ruler
 # line. A cut bank is seeded when the road is built and then left alone. Here it is grown over the way such a bank
 # is after some years:
 #   ground  soil with old thatch on it, a little relief, and rills that run down the bank where rain has washed it
 #   grass   rough grass that nobody mows, in clumps 20 to 70 cm tall, and in patches the straw of last year's
 #           broomsedge: a clumping, erect grass 2 to 4 ft tall and 1 to 2 ft wide, often found along roadbeds and
 #           on poor soil, whose upright leaves stay standing through the year (NC State Extension). Built at
 #           65 cm to 1.2 m tall and 32 to 55 cm wide. Thin or bare in places and along the rills, thinner under
 #           the first trees. It starts on the flat lawn before the foot of the bank, in a ragged line, because a
 #           mower stops short. Every clump keeps its true size; further than 75 m there are fewer of them
 #   brush   bushes and young oak, ash and pine on the upper part of the bank, where the wood comes back
 # It runs after real_grass, whose blades it wears. Only for a stop that stands at the cut. WITHOUT=cut leaves the
 # banks as they were, to compare.
 if 'cut' in os.getenv('WITHOUT',''):return
 hills=next((o for o in b.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('Wooded hills')),None)
 blade=b.data.materials.get('Grass blades');eye=pos(*stop['eye']);MIDX,HALF,RISE,SOUTH,REACH=46.,18.,34.,130.,200.
 if not hills or not blade or -eye.y<SOUTH+250. or abs(eye.x-MIDX)>70.:
  print('CUT none built: this stop does not stand at the cut',flush=True);return
 rnd=np.random.default_rng(37);smooth=lambda t:(lambda t:t*t*(3.-2.*t))(np.clip(t,0.,1.))
 # How well the bank is grown over, place by place: thin or bare in patches and along rills that run down the bank. The
 # ground and the clumps both read it, so soil shows where no grass stands.
 def cloud(x,y,seed):
  r=np.random.default_rng(seed).random((64,64));i=np.floor(x).astype(int);j=np.floor(y).astype(int);fx,fy=smooth(x-i),smooth(y-j);a=lambda di,dj:r[(i+di)%64,(j+dj)%64]
  return (a(0,0)*(1-fx)+a(1,0)*fx)*(1-fy)+(a(0,1)*(1-fx)+a(1,1)*fx)*fy
 grown=lambda x,zw:smooth((.7*cloud(x/7.,zw/7.,1)+.3*cloud(x/1.7,zw/1.7,2)-.2)/.22)*(1.-.9*smooth((cloud(x/9.,(zw+1.6*cloud(x/3.5,zw/5.,6))/.6,3)-.72)/.1))
 X0,X1,Z0,Z1,CELL=MIDX-HALF-RISE-12.,MIDX+HALF+RISE+12.,SOUTH+250.,SOUTH+580.,.25;gx,gz=np.meshgrid(np.arange(X0,X1,CELL)+CELL/2,np.arange(Z0,Z1,CELL)+CELL/2)
 im=b.data.images.new('Cut cover',gx.shape[1],gx.shape[0],float_buffer=True,is_data=True);px=np.ones(gx.shape+(4,),np.float32);px[...,:3]=grown(gx,gz)[...,None];im.pixels.foreach_set(px.ravel())
 im.filepath_raw=base+'/render/exported/cut-cover.exr';im.file_format='OPEN_EXR';im.save()
 # The ground, in the hills' own skin: soil and old thatch on the open bank, leaf litter under the trees beside it,
 # and the skin as it was further than 94 m from the middle of the road.
 m=hills.data.materials[0];g=Nodes(m);old=g.colour();P=g.spot;xyz=g.node('SeparateXYZ');g.L.new(P,xyz.inputs[0]);off=g.math('ABSOLUTE',g.math('SUBTRACT',xyz.outputs[0],MIDX))
 t=g.span(off,HALF,HALF+RISE,0.,1.,True);here=g.math('MULTIPLY',g.span(off,HALF+RISE+42.,HALF+RISE+90.,1.,0.,True),g.math('LESS_THAN',xyz.outputs[1],-SOUTH))
 mp=g.node('Mapping',vector_type='POINT');g.L.new(P,mp.inputs['Vector']);mp.inputs['Scale'].default_value=(1/(X1-X0),-1/(Z1-Z0),1.);mp.inputs['Location'].default_value=(-X0/(X1-X0),-Z0/(Z1-Z0),0.)
 tex=g.node('TexImage',extension='EXTEND',interpolation='Cubic');tex.image=picture(im.filepath_raw,True);g.L.new(mp.outputs[0],tex.inputs[0]);bw=g.node('RGBToBW');g.L.new(tex.outputs[0],bw.inputs[0]);cov=bw.outputs[0]
 soil=g.mix(g.span(g.noise(2.2,4.,.6,(5,2,9)),.3,.7,0.,1.,True),(.062,.034,.019,1),(.165,.092,.05,1))
 under=g.mix(g.span(g.noise(.5,4.,.6,(3,8,1)),.36,.66,0.,1.,True),(.032,.055,.015,1),(.078,.086,.032,1))
 litter=g.mix(g.span(g.noise(.3,4.,.6,(8,3,3)),.52,.72,0.,.5,True),g.vec('MULTIPLY',g.scan3(SCAN+'/forest_floor.jpg',4.),(.36,.3,.2)),(.03,.045,.015,1))
 col=g.vec('SCALE',g.mix(g.span(t,.42,.8,0.,1.,True),g.mix(g.span(cov,.15,.6,0.,1.,True),soil,under),litter),scale=g.span(g.noise(34.,3.,.65,(1,4,6)),.25,.75,.72,1.28))
 g.set(Base_Color=g.mix(here,old,col),Normal=g.bump(g.math('MULTIPLY',here,g.math('ADD',g.math('MULTIPLY',g.noise(.8,4.,.6,(6,1,3)),.22),g.math('MULTIPLY',cov,.05))),1.,1.))
 # Where the hills lie: every place on them near the cut, spread evenly, with the height of the lawn they rise out of.
 dep=b.context.evaluated_depsgraph_get();hit,loc,*_=s.ray_cast(dep,Vector((MIDX+12.,eye.y-40.,eye.z+2.)),Vector((0,0,-1)));turf=loc.z if hit else -.1
 me=hills.data;me.calc_loop_triangles();n=len(me.loop_triangles);ix=np.empty(n*3,np.int32);me.loop_triangles.foreach_get('vertices',ix)
 v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);M=np.array(hills.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];T=v[ix.reshape(-1,3)];c=T.mean(1)
 T=T[(-c[:,1]>SOUTH+270.)&(np.abs(c[:,0]-MIDX)<HALF+RISE+40.)&(np.hypot(c[:,0]-eye.x,c[:,1]-eye.y)<REACH+90.)];area=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2
 def places(each):
  n=int(area.sum()/each);k=rnd.choice(len(T),n,p=area/area.sum());r1,r2=np.sqrt(rnd.random(n)),rnd.random(n);p=T[k,0]*(1-r1)[:,None]+T[k,1]*(r1*(1-r2))[:,None]+T[k,2]*(r1*r2)[:,None]
  return p,smooth((np.abs(p[:,0]-MIDX)-HALF)/RISE),np.hypot(p[:,0]-eye.x,p[:,1]-eye.y)
 def clump(name,blades,wide,tall,thick,lean_):
  V,F=[],[]
  for k in range(blades):
   x,y=rnd.normal(0,.3,2)*wide;a=rnd.uniform(0,6.28);h=tall*rnd.uniform(.5,1.05);lean=rnd.uniform(*lean_)*h;t_=thick*rnd.uniform(.7,1.3);n=len(V);dx,dy=math.cos(a),math.sin(a)
   # A clump stands plumb on a bank that falls away under it, so its blades start 12 cm under the place it grows on.
   for f,u,q in ((0.,0.,1.),(.55,.25,.85),(.85,.6,.55)):V+=[(x+dx*lean*u-dy*t_*q,y+dy*lean*u+dx*t_*q,h*f-.12*(1-f)),(x+dx*lean*u+dy*t_*q,y+dy*lean*u-dx*t_*q,h*f-.12*(1-f))]
   V.append((x+dx*lean,y+dy*lean,h));F+=[(n,n+1,n+3),(n,n+3,n+2),(n+2,n+3,n+5),(n+2,n+5,n+4),(n+4,n+5,n+6)]
  return mesh_of(name,np.array(V),np.array(F))
 straw=b.data.materials.new('Dry grass');g=Nodes(straw);col=g.mix(g.span(g.where.outputs['Random Per Island'],0,1,0,1),(.24,.155,.062,1),(.46,.34,.155,1))
 g.set(Base_Color=col,Roughness=.6);tr=g.node('BsdfTranslucent');g.put(tr,'Color',col);both=g.node('MixShader');both.inputs[0].default_value=.3;g.L.new(g.bs.outputs[0],both.inputs[1]);g.L.new(tr.outputs[0],both.inputs[2]);g.L.new(both.outputs[0],g.end.inputs[0])
 p,ps,dist=places(.1);x,zw,h=p[:,0],-p[:,1],p[:,2]
 near=np.where(dist<75.,1.,np.where(dist<130.,.4,np.where(dist<REACH,.145,0.)))
 shade=(1.-.82*smooth((ps-.38)/.35))*(ps<.99);foot=np.clip(1.-(turf-h)/.3,0.,1.)**1.5*np.where(h<turf,.25+.75*cloud(x/2.3,zw/2.3,4),1.)
 keep=rnd.random(len(p))<near*grown(x,zw)*shade*foot;p,dist,x,zw=p[keep],dist[keep],x[keep],zw[keep];p[:,2]=np.maximum(p[:,2],turf)
 dry=rnd.random(len(p))<.05+.5*smooth((cloud(x/11.,zw/11.,5)-.5)/.2);size=np.where(dry,rnd.uniform(.8,1.05,len(p)),rnd.uniform(.7,1.3,len(p)));a=rnd.uniform(0,6.28,len(p));which=rnd.integers(0,3,len(p))
 for v_,(name,mat,is_dry,blades,wide,tall,thick,lean_) in enumerate((('Rough grass',blade,False,46,.35,.42,.004,(.25,.9)),('Rough grass',blade,False,34,.28,.30,.004,(.3,1.)),('Rough grass',blade,False,58,.42,.50,.0045,(.2,.8)),
   ('Broomsedge',straw,True,60,.16,.95,.0022,(.04,.3)),('Broomsedge',straw,True,44,.13,.78,.002,(.04,.32)),('Broomsedge',straw,True,70,.2,1.1,.0024,(.04,.28)))):
  q=(dry==is_dry)&(which==v_%3)
  if not q.any():continue
  c_,q_=np.cos(a[q])*size[q]/2,np.sin(a[q])*size[q]/2
  V=np.stack([np.stack([p[q,0]+sx*c_-sy*q_,p[q,1]+sx*q_+sy*c_,p[q,2]],1) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))],1).reshape(-1,3)
  o=stand(mesh_of('%s places %d'%(name,v_),V,np.arange(len(V)).reshape(-1,4)),None);o.instance_type='FACES';o.use_instance_faces_scale=True;o.show_instancer_for_render=False
  stand(clump('%s %d'%(name,v_),blades,wide,tall,thick,lean_),mat).parent=o
 # Brush: more of it the nearer the wood, none on the lowest part of the bank.
 w,ws,wd=places(13.);ok=(ws>.1)&(ws<.99)&(wd<REACH+60.)&(rnd.random(len(w))<(.2+.8*smooth((ws-.1)/.35))*np.where(ws>.75,.5,1.))&(w[:,2]>turf+.3);w=w[ok];w[:,2]-=.1
 scatter('Cut brush',w,[('bush-rich',.4,.95,3.),('oak',.1,.28,1.6),('oak-2',.09,.24,1.2),('ash',.1,.28,1.6),('pine',.07,.2,2.2),('pine-2',.06,.15,1.2)],9)
 print('CUT both banks: %d clumps of rough grass and %d of broomsedge out to %.0f m, the nearest %.0f m from the eye, %d bushes and young trees, lawn at %.3f'%((~dry).sum(),dry.sum(),REACH,dist.min() if len(dist) else 0.,len(w),turf),flush=True)

def real_border():
 # The border of the floor under the dome, at the feet of a visitor at `foodtruck`, `simulators`, `electronics` and
 # `headquarters`. The walk lays it as two flat rings (commons.js): a navy sheet 30 cm wide that hangs 6 mm above the
 # terrazzo and 9 mm above the slabs of the plaza, and a brass sheet 5.5 cm wide 2 mm above that. So it read as a
 # strip of tape with a printed gold line, 107 m long without a joint. Here it is the border a terrazzo floor has, at
 # the same place and to the same widths, ground flush with the field:
 #   border   navy terrazzo: broken marble of 2 to 13 mm in a navy binder, most of it blue-black and slate, one chip in ten pale,
 #            ground flat and honed like the field, each panel a shade apart
 #   strips   a brass divider strip 1/4 in wide across the border wherever a joint of the field meets it (56 of
 #            them, 1.91 m apart: NTMA G-25 puts the strips of a bonded floor at 6 or 8 ft), and one along the outer
 #            edge, where the terrazzo ends (G-29: strips serve "as terminations and to separate colors"). Brass,
 #            because the floor lies outdoors (G-25: "For exterior use, plastic and brass strips are recommended.")
 #   band     the walk's brass band, 5.5 cm wide, as flat bar let in flush: lengths cut from 12 ft stock, a hair line
 #            where two meet and each a tone apart, brushed streaks, and a trace of the swirl marks a grinder leaves (G-12)
 #   joint    a 1/2 in joint filled with grey sealant between the terrazzo and the slabs of the plaza (G-25: "a
 #            flexible sealant on all working joints"), a little hollow, its far side at the level of the slabs
 #   wear     the hone is duller where soles have rubbed across it, brass is bright where people cross and brown
 #            along its edges and where nobody steps, grit lies in the sealant and against it, and dust against the
 #            foot of each column of the dome, where no foot and no machine reaches
 # It is found by its shape: a flat ring of the navy finish at floor level, 16.5 to 17.6 m from the middle of the
 # Commons, with a ring of the brass finish in it. WITHOUT=border leaves the rings of the walk, to compare.
 if 'border' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;TAU=2*math.pi;STRIP,JOINT,STOCK=.25*in_,.5*in_,144*in_
 def world(o):
  me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);return co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 def flat_ring(prefix,zlo,zhi):
  for o in b.data.objects:
   if o.type!='MESH' or not any(sl.material and sl.material.name.startswith(prefix) for sl in o.material_slots):continue
   co=world(o);r=np.hypot(co[:,0],co[:,1]);ok=(r>16.5)&(r<17.6)&(co[:,2]>zlo)&(co[:,2]<zhi)
   if ok.sum()<64:continue
   faces=[p.index for p in o.data.polygons if all(ok[v] for v in p.vertices)]
   if len(faces)>=64:return o,faces,float(r[ok].min()),float(r[ok].max())
  return None
 navy=flat_ring('Finish 0c1923',.006,.012);gold=flat_ring('Finish caa56a',.0095,.0125)
 if not navy or not gold:print('BORDER none found: no flat ring of navy with a ring of brass in it round the Commons, so the border stays as the walk draws it',flush=True);return
 R0,R1,B0,B1=navy[2],navy[3],gold[2],gold[3];gone=0;field=.003
 for o,faces,_,_ in (navy,gold):
  bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in faces],context='FACES');bm.to_mesh(o.data);bm.free();gone+=len(faces)
 for o in b.data.objects:
  # The height of the terrazzo where it ends: the border is ground with it, so it lies at the same level.
  if o.type=='MESH' and any(sl.material and sl.material.name.startswith('Terrazzo') for sl in o.material_slots):
   co=world(o);at=(np.abs(np.hypot(co[:,0],co[:,1])-R0)<.02)&(np.abs(co[:,2])<.05)
   if at.any():field=float(co[at,2].max())
 # The ring: the terrazzo with its strips, then the sealant, which runs down to the slabs of the plaza.
 N=1440;Z=field+.0006;a=np.arange(N)*TAU/N;rings=((R0-.004,Z),(R1,Z),(R1+JOINT,.0004));i=np.arange(N);j=(i+1)%N
 V=np.concatenate([np.stack([r*np.cos(a),r*np.sin(a),np.full(N,z)],1) for r,z in rings]);F=np.concatenate([np.stack([k*N+i,(k+1)*N+i,(k+1)*N+j,k*N+j],1) for k in range(len(rings)-1)])
 LENGTHS=math.ceil(TAU*(B0+B1)/2/STOCK);TURN=math.radians(105.)   # the angle is counted from a line that runs under a column, far from every stop
 MATRIX,DARK,BLUE,SLATE,PALE,WHITE=(.008,.017,.036,1),(.006,.012,.026,1),(.020,.040,.085,1),(.055,.078,.120,1),(.17,.20,.25,1),(.46,.45,.43,1);BRIGHT,BROWN,DUST=(.72,.50,.19,1),(.22,.13,.055,1),(.33,.30,.25,1)
 m=b.data.materials.new('Dome border');g=Nodes(m)
 xyz=g.node('SeparateXYZ');g.L.new(g.spot,xyz.inputs[0]);x,y=xyz.outputs[0],xyz.outputs[1];cs,sn=math.cos(TURN),math.sin(TURN)
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);minus=lambda p,q:g.math('SUBTRACT',p,q);less=lambda mark,share:minus(1.,times(mark,share));blend=lambda f,p,q:plus(p,times(f,minus(q,p)))
 rad=g.math('SQRT',plus(times(x,x),times(y,y)));th=plus(g.math('ARCTAN2',plus(times(x,sn),times(y,cs)),minus(times(x,cs),times(y,sn))),math.pi);along=times(th,(R0+R1)/2)
 def line(every,at=0.):
  # Which piece along the ring this is, and metres along the ring to the nearest line between two such pieces. One of the lines lies at the angle `at`.
  t=g.math('DIVIDE',minus(th,(at+math.pi+TURN)%every),every);f=g.math('FRACT',t);return t,times(times(g.math('MINIMUM',f,minus(1.,f)),every),rad)
 def luck(t,seed,turn=.6180339887):return g.math('FRACT',plus(times(g.math('FLOOR',t),turn),seed))
 def within(v,lo,hi,soft=.0007):return times(g.span(v,lo-soft,lo+soft,0.,1.,True),g.span(v,hi-soft,hi+soft,1.,0.,True))
 def stretched(by,across,detail=2.):
  # A cloud that is long one way: so many to the metre along the ring, and so many across it.
  v=g.node('CombineXYZ');g.put(v,0,times(along,by));g.put(v,1,times(rad,across));w=g.node('TexNoise');g.put(w,'Scale',1.);g.put(w,'Detail',detail);g.put(w,'Roughness',.5);g.L.new(v.outputs[0],w.inputs['Vector']);return w.outputs[0]
 sway=lambda by,scale=9.:times(minus(g.noise(scale,3.,.6,(5,5,2)),.5),by)
 # What lies where: the band of flat bar, the strip that ends the terrazzo, the strips across the border, the sealant.
 bar=within(rad,B0,B1);rim=within(rad,R1-STRIP,R1+.0003,.0005);seal=g.span(rad,R1+.0002,R1+.0010,0.,1.,True)
 tp,near=line(TAU/56);cross=times(g.span(near,STRIP/2-.0005,STRIP/2+.0005,1.,0.,True),minus(1.,bar));metal=times(g.math('MINIMUM',plus(plus(bar,rim),cross),1.),minus(1.,seal))
 # Marble chips in a navy binder: two sizes, each chip its own stone.
 wob=g.node('TexNoise');g.put(wob,'Scale',35.);g.L.new(g.spot,wob.inputs['Vector']);P=g.vec('ADD',g.spot,g.vec('SCALE',wob.outputs[1],scale=.004))
 def chips(scale,shift,share,gap):
  # Broken stone has corners: a chip is a cell of a net, a little smaller than its cell, so the binder shows between two, and only a share of the cells is a chip.
  at=g.vec('ADD',P,shift);v=g.node('TexVoronoi',voronoi_dimensions='2D');g.put(v,'Scale',scale);g.L.new(at,v.inputs['Vector']);sep=g.node('SeparateColor');g.L.new(v.outputs['Color'],sep.inputs[0])
  e=g.node('TexVoronoi',voronoi_dimensions='2D',feature='DISTANCE_TO_EDGE');g.put(e,'Scale',scale);g.L.new(at,e.inputs['Vector'])
  return times(g.span(e.outputs['Distance'],gap,gap+.04,0.,1.,True),g.math('LESS_THAN',sep.outputs[1],share)),sep.outputs[0],sep.outputs[2]
 def marble(pick,tone):
  col=g.mix(g.math('LESS_THAN',pick,.58),DARK,BLUE);col=g.mix(g.math('LESS_THAN',pick,.28),col,SLATE);col=g.mix(g.math('LESS_THAN',pick,.10),col,PALE);col=g.mix(g.math('LESS_THAN',pick,.028),col,WHITE);return g.vec('SCALE',col,scale=g.span(tone,0.,1.,.78,1.22))
 big,p1,t1=chips(78.,(0,0,0),.36,.05);small,p2,t2=chips(215.,(7.3,2.1,0),.72,.06)
 stone=g.mix(times(small,minus(1.,big)),MATRIX,marble(p2,t2));stone=g.mix(big,stone,marble(p1,t1))
 stone=g.vec('SCALE',stone,scale=times(g.span(luck(tp,.37,.7548776662),0.,1.,.90,1.10),g.span(g.noise(.9,4.,.6,(3,8,1)),.3,.7,.92,1.08)))
 # Wear and dirt: dull marks where a sole has rubbed across the border, stretches where more people cross, grit
 # against the sealant, dust round the foot of each column (commons.js: .72 m wide, its outer face 16.975 m out).
 scuff=g.span(stretched(46.,7.),.66,.75,0.,1.,True);path=g.span(g.noise(.45,3.,.6,(11,3,5)),.42,.62,0.,1.,True)
 grit=times(g.span(plus(minus(R1,rad),sway(.03)),-.02,.045,1.,0.,True),g.span(g.noise(2.7,3.,.6,(9,2,6)),.3,.66,.2,1.,True))
 _,nearc=line(TAU/12,TAU/24);dx=g.math('MAXIMUM',minus(nearc,.36),0.);dy=g.math('MAXIMUM',minus(rad,16.975),0.);away=g.math('SQRT',plus(times(dx,dx),times(dy,dy)))
 foot=times(g.span(plus(away,sway(.02,14.)),0.,.075,1.,0.,True),g.span(g.noise(6.,3.,.6,(4,7,2)),.25,.6,.4,1.,True));dust=g.math('MINIMUM',plus(grit,foot),1.)
 # Brass: bright where soles keep it so, brown along its edges and where nobody steps, each length a tone apart.
 tl,nearl=line(TAU/LENGTHS,.37*TAU/LENGTHS);edge=g.math('MINIMUM',g.math('ABSOLUTE',minus(rad,B0)),g.math('ABSOLUTE',minus(rad,B1)))
 brown=g.math('MAXIMUM',g.span(plus(edge,sway(.006,30.)),.001,.014,.85,0.,True),g.span(g.noise(1.7,4.,.6,(13,1,8)),.40,.72,0.,.75,True))
 brown=blend(bar,g.span(g.noise(5.,3.,.6,(2,9,4)),.3,.7,.3,.7),brown);brown=g.math('MINIMUM',plus(times(brown,less(path,.55)),times(luck(tl,.21),.16)),1.)
 swirls=g.node('TexVoronoi',voronoi_dimensions='2D');g.put(swirls,'Scale',6.);g.L.new(g.spot,swirls.inputs['Vector']);swirl=g.math('SINE',times(swirls.outputs['Distance'],TAU*8.))
 brass=g.vec('SCALE',g.mix(brown,BRIGHT,BROWN),scale=times(g.span(stretched(240.,14.),.3,.7,.86,1.14),g.span(stretched(30.,60.,3.),.3,.7,.95,1.05)))
 hair=times(g.math('MAXIMUM',g.span(nearl,.0004,.0013,1.,0.,True),g.span(edge,0.,.0018,1.,0.,True)),bar)   # where two lengths meet, and where brass meets stone
 brass=g.mix(times(hair,.8),brass,(.02,.015,.01,1))
 speck=g.span(g.noise(420.,2.,.5,(8,3,7)),.56,.68,0.,1.,True);sealant=g.vec('SCALE',(.150,.150,.145),scale=times(g.span(g.noise(30.,3.,.6,(2,2,9)),.3,.7,.8,1.15),less(speck,.45)))
 stone=g.mix(times(dust,.6),stone,DUST);stone=g.mix(times(scuff,.16),stone,(.25,.25,.25,1));brass=g.mix(times(dust,.45),brass,DUST)
 col=g.mix(metal,stone,brass);col=g.mix(seal,col,g.mix(times(grit,.5),sealant,DUST))
 rough=blend(metal,plus(plus(g.span(g.noise(1.3,3.,.6,(6,1,4)),.3,.7,.30,.40),times(path,.06)),plus(times(scuff,.2),times(dust,.38))),plus(plus(.17,times(brown,.24)),plus(times(swirl,.012),times(dust,.3))))
 s_=g.math('MINIMUM',g.math('MAXIMUM',g.math('DIVIDE',minus(rad,R1),JOINT),0.),1.);hollow=times(seal,g.math('SINE',times(s_,math.pi)))
 g.set(Base_Color=col,Roughness=blend(seal,rough,.88),Metallic=times(metal,g.span(brown,0.,1.,1.,.8)),
  Normal=g.bump(minus(minus(times(g.noise(700.,2.,.5,(1,4,4)),.04),hollow),times(hair,.25)),1.,.0015))
 stand(mesh_of('Dome border',V,F),m)
 print('BORDER navy terrazzo from %.3f to %.3f m round the Commons, %.1f mm above the plaza, flush with the field: 56 strips of %.2f mm across it, %.2f m apart, and one along its edge; the brass band from %.3f to %.3f m in %d lengths of %.2f m; a joint of %.1f mm with sealant; %d faces for %d taken out'%(R0,R1,Z*1000,STRIP*1000,TAU*(R0+R1)/2/56,B0,B1,LENGTHS,TAU*(B0+B1)/2/LENGTHS,JOINT*1000,len(F),gone),flush=True)

def real_foot():
 # The foot of each of the twelve columns that carry the dome, 3.6 m behind a visitor at `foodtruck` and beside one at
 # `headquarters`. The walk stands the column on a plain dark box, 72 x 85 cm and 30.4 cm high, with a brass slab 4 cm
 # thick on top (commons.js). So nothing said what carried the column or how it met the floor. Here the foot is built
 # the way a steel column is set on its foundation, at the same place, to the same plan and the same height:
 #   pier     a cast concrete pier, the walk's 72 x 85 cm, 10 in out of the floor, every edge broken by a 3/4 in
 #            chamfer, painted the walk's dark grey. The paint is worn to the concrete along the arrises and chipped at
 #            the floor, where carts and floor machines knock it; soles have left dull marks low on its faces; a grey
 #            film from washing the floor stands a few centimetres up; dust lies on what faces up
 #   band     the walk's brass, as a band of flat bar 1-1/2 in high on each face of the pier, under its top chamfer:
 #            brushed, brown along its edges and in patches, with three screws to a length
 #   grout    a bed of grout 1-1/2 in thick between pier and plate, struck off steep at the plate's edge (OSHA
 #            1926.755(a)(3): columns are set on "pre-grouted leveling plates, leveling nuts, or shim packs")
 #   plate    a steel base plate 25 x 29 x 1-1/2 in, painted navy with the column, and a 5/16 in fillet weld all round
 #            the column's foot. AISC, 7.2 Base Plates: "Grouting of base plates can be accomplished for common
 #            base-plate sizes without the need for grout holes."
 #   anchors  four 3/4 in galvanized anchor rods, two on each side of the column (OSHA 1926.755(a)(1): "All columns
 #            shall be anchored by a minimum of 4 anchor rods (anchor bolts)."), each with a washer and a heavy hex nut
 #            1-1/4 in across the flats and 47/64 in high (ASME B18.2.2), the rod 3/4 in out of the nut
 #   joint    a 1/2 in joint with grey sealant where the floor meets the pier
 # The oak battens on the column's outer face, which ran down into the box, end 4 mm above the plate.
 # The feet are found by their shape: boxes of the walk's dark steel, 30.4 cm high, 16.55 m from the middle of the
 # Commons, each with a slab of the brass finish on it. WITHOUT=foot leaves the boxes of the walk, to compare.
 if 'foot' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;Z=np.array((0.,0.,1.));unit=lambda a:np.asarray(a,float)/np.linalg.norm(a)
 feet=[];drop={};caps=0
 for o in list(b.data.objects):
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0]:continue
  name=o.data.materials[0].name;kind='foot' if name.startswith('Finish 262f33') else 'cap' if name.startswith('Finish caa56a') else None
  if not kind:continue
  for lo,hi,faces in parts_of(o):
   mid=(lo+hi)/2
   if abs(math.hypot(mid[0],mid[1])-16.55)>.06:continue
   if kind=='foot' and abs(lo[2])<.02 and abs(hi[2]-.304)<.02:feet.append(mid[:2]);drop.setdefault(o.name,[]).append(faces)
   if kind=='cap' and abs(lo[2]-.292)<.02 and abs(hi[2]-.332)<.02:caps+=1;drop.setdefault(o.name,[]).append(faces)
 if not feet or caps!=len(feet):print('COLUMN FEET none found: the feet of the dome\'s columns in commons.js have changed (%d boxes, %d brass slabs), so they stay as the walk draws them'%(len(feet),caps),flush=True);return
 gone=0
 for name,fs in drop.items():
  o=b.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();out={int(i) for i in np.concatenate(fs)};gone+=len(out)
  bmesh.ops.delete(bm,geom=[bm.faces[i] for i in out],context='FACES');bm.to_mesh(o.data);bm.free()
 # Heights above the plaza, and the plan of each part (half sizes: along the ring, then out from the middle).
 HX,HY,CH=.36,.425,.75*in_;ZP=10*in_;ZG=ZP+1.5*in_;ZT=ZG+1.5*in_;PX,PY=12.5*in_,14.5*in_;CX,CY=.255,.3325;WELD=.3125*in_
 ROD,AF,NUT,WASH,WT,OUT=.375*in_,1.25*in_,47/64*in_,.734*in_,.136*in_,.75*in_;JOINT=.5*in_;ZS=.0046;B1=ZP-CH-.012;B0=B1-1.5*in_
 raised=0
 for o in b.data.objects:
  # The battens of the outer face end above the plate.
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Oak'):continue
  me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);w=co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
  low=(np.abs(np.hypot(w[:,0],w[:,1])-16.89)<.08)&(w[:,2]>.15)&(w[:,2]<ZT+.004)
  if low.any():w[low,2]=ZT+.004;me.vertices.foreach_set('co',((w-M[:3,3])@np.linalg.inv(M[:3,:3]).T).astype(np.float32).ravel());me.update();raised+=int(low.sum())
 bins={}
 def add(skin,P,Q,U=None,W=None):
  # One face: its corners, its facing, (across the face, height) and (half the face's width, which kind of face) at each corner.
  B=bins.setdefault(skin,dict(V=[],N=[],U=[],W=[],F=[],n=0));P=np.asarray(P,float).reshape(-1,3);k=len(P);two=lambda a:np.broadcast_to(np.zeros(2) if a is None else np.asarray(a,float),(k,2)).copy()
  B['V'].append(P);B['N'].append(np.broadcast_to(np.asarray(Q,float),(k,3)).copy());B['U'].append(two(U));B['W'].append(two(W));B['F'].append(tuple(range(B['n'],B['n']+k)));B['n']+=k
 octa=lambda hx,hy,c:[(hx,-hy+c),(hx,hy-c),(hx-c,hy),(-hx+c,hy),(-hx,hy-c),(-hx,-hy+c),(-hx+c,-hy),(hx-c,-hy)]
 rect=lambda hx,hy:[(hx,-hy),(hx,hy),(-hx,hy),(-hx,-hy)]
 rnd=np.random.default_rng(47);nuts=0
 for cx,cy in feet:
  rr=unit((cx,cy,0.));tt=np.cross(rr,Z);C=np.array((cx,cy,0.))   # along the ring, out from the middle, up: a right-handed frame, so every face turns the way it faces
  at=lambda p:C+np.asarray(p,float).reshape(-1,3)@np.stack([tt,rr,Z])
  way=lambda q:np.asarray(q,float).reshape(-1,3)@np.stack([tt,rr,Z])
  def loft(skin,A,za,B_,zb,kind=0.,kinds=None):
   # Flat faces between two outlines, both anticlockwise seen from above.
   k=len(A)
   for i in range(k):
    j=(i+1)%k;P=at([(*A[i],za),(*A[j],za),(*B_[j],zb),(*B_[i],zb)]);w=float(np.linalg.norm(P[1]-P[0]))/2
    add(skin,P,unit(np.cross(P[1]-P[0],P[3]-P[0])),[(-w,za),(w,za),(w,zb),(-w,zb)],(w,kinds[i] if kinds else kind))
  def lid(skin,A,z,U=None,W=None):add(skin,at([(*p,z) for p in A]),Z,U,W)
  # The pier: its faces with a chamfer down each arris, the chamfer round its top, and the top.
  loft('pier',octa(HX,HY,CH),-.03,octa(HX,HY,CH),ZP-CH,kinds=[0.,1.]*4);loft('pier',octa(HX,HY,CH),ZP-CH,octa(HX-CH,HY-CH,CH),ZP,2.);lid('pier',octa(HX-CH,HY-CH,CH),ZP,(0.,.21),(1.,3.))
  # The walk's brass, as a band of flat bar on each face of the pier.
  A8=octa(HX,HY,CH)
  for i in (0,2,4,6):
   p0,p1=np.array(A8[i]),np.array(A8[i+1]);d=(p1-p0)/np.linalg.norm(p1-p0);n=np.array((d[1],-d[0]));w=float(np.linalg.norm(p1-p0))/2;q0,q1=p0+n*.001,p1+n*.001
   add('brass',at([(*q0,B0),(*q1,B0),(*q1,B1),(*q0,B1)]),way([(n[0],n[1],0.)])[0],[(-w,B0),(w,B0),(w,B1),(-w,B1)],(w,7.))
  # Grout, plate and weld.
  loft('grout',rect(PX+.012,PY+.012),ZP,rect(PX+.003,PY+.003),ZG);lid('grout',rect(PX+.003,PY+.003),ZG)
  loft('plate',rect(PX,PY),ZG,rect(PX,PY),ZT,1.);lid('plate',rect(PX,PY),ZT);loft('plate',rect(CX+WELD,CY+WELD),ZT,rect(CX,CY),ZT+WELD,5.)
  # Four anchor rods, each with a washer and a heavy hex nut.
  for sx in (-1,1):
   for sy in (-1,1):
    c0=np.array((sx*(CX+(PX-CX)/2),sy*.21));a=np.arange(16)*2*math.pi/16;turn=rnd.uniform(0,1.05);z1=ZT+WT;z2=z1+NUT;z3=z2+OUT*rnd.uniform(.8,1.25);nuts+=1
    for r,za,zb,n in ((WASH,ZT,z1,16),(ROD,z2,z3,12)):
     a=np.arange(n)*2*math.pi/n;ring=[(c0[0]+r*math.cos(t),c0[1]+r*math.sin(t)) for t in a]
     for i in range(n):
      j=(i+1)%n;q=way([(math.cos(a[i]),math.sin(a[i]),0.),(math.cos(a[j]),math.sin(a[j]),0.)]);add('zinc',at([(*ring[i],za),(*ring[j],za),(*ring[j],zb),(*ring[i],zb)]),[q[0],q[1],q[1],q[0]])
     lid('zinc',ring,zb)
    hexa=[(c0[0]+AF/math.sqrt(3)*math.cos(turn+k*math.pi/3),c0[1]+AF/math.sqrt(3)*math.sin(turn+k*math.pi/3)) for k in range(6)];loft('zinc',hexa,z1,hexa,z2);lid('zinc',hexa,z2)
  # The sealant in the joint between floor and pier.
  A,B_=octa(HX,HY,CH),octa(HX+JOINT,HY+JOINT,CH+.586*JOINT)
  for i in range(8):
   j=(i+1)%8;add('seal',at([(*A[i],ZS),(*B_[i],ZS),(*B_[j],ZS),(*A[j],ZS)]),Z)
 # ---- Skins.
 def skin_of(name):m=b.data.materials.new(name);return m,Nodes(m)
 def marks(g):
  # What the mesh tells the skin: across the face and height, half the face's width and its kind, and how far it faces up.
  a=g.node('SeparateXYZ');g.L.new(g.node('UVMap',uv_map='UV').outputs[0],a.inputs[0]);c=g.node('SeparateXYZ');g.L.new(g.node('UVMap',uv_map='UV2').outputs[0],c.inputs[0]);up=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],up.inputs[0])
  return a.outputs[0],a.outputs[1],c.outputs[0],c.outputs[1],up.outputs[2]
 DUST,CONCRETE,PAINT,NAVYP=(.33,.30,.25,1),(.37,.36,.335),(.0253,.0366,.0424),(.0090,.0221,.0375)
 pier,g=skin_of('Column pier');u,h,wd,kind,nz=marks(g)
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);minus=lambda p,q:g.math('SUBTRACT',p,q);most=lambda p,q:g.math('MAXIMUM',p,q)
 cloud=g.noise(3.2,4.,.6,(2,9,4));fine=g.noise(70.,3.,.6,(7,3,1));patch=g.noise(34.,4.,.62,(3,1,7));big=g.noise(9.,3.,.6,(6,6,2));pits=g.span(g.noise(150.,2.,.5,(4,4,6)),.72,.78,0.,1.,True)
 # How near an arris a point is: 1 on it, 0 two centimetres into a face. A chamfer is all arris.
 edge=most(most(g.span(minus(wd,g.math('ABSOLUTE',u)),0.,.022,1.,0.,True),g.span(minus(ZP-CH,h),0.,.022,1.,0.,True)),times(g.math('GREATER_THAN',kind,.5),g.math('LESS_THAN',kind,2.5)))
 low=g.span(h,0.,.035,1.,0.,True)
 bare=most(g.span(plus(plus(times(edge,.75),times(patch,.5)),times(times(edge,g.span(h,0.,.16,1.,0.,True)),.04)),.995,1.04,0.,1.,True),g.span(plus(times(low,.7),times(big,.5)),.93,.98,0.,1.,True))
 xyz=g.node('SeparateXYZ');g.L.new(g.spot,xyz.inputs[0]);v=g.node('CombineXYZ');g.put(v,0,plus(times(u,5.),plus(times(xyz.outputs[0],2.3),times(xyz.outputs[1],1.7))));g.put(v,1,times(h,80.));g.put(v,2,minus(times(xyz.outputs[0],.9),times(xyz.outputs[1],1.1)))
 streak=g.node('TexNoise');g.put(streak,'Scale',1.);g.put(streak,'Detail',3.);g.put(streak,'Roughness',.55);g.L.new(v.outputs[0],streak.inputs['Vector'])
 scuff=times(times(times(g.span(streak.outputs[0],.58,.70,0.,1.,True),g.span(h,.015,.15,1.,0.,True)),g.span(g.noise(5.,3.,.6,(9,4,4)),.44,.6,0.,1.,True)),minus(1.,bare))
 film=times(g.span(plus(h,times(minus(g.noise(7.,3.,.6,(1,5,9)),.5),.05)),.02,.075,1.,0.,True),g.span(g.noise(11.,3.,.6,(3,1,5)),.25,.7,.35,1.,True))
 dust=times(g.span(nz,.3,.9,0.,1.,True),g.span(g.noise(6.,3.,.6,(4,7,2)),.25,.7,.45,1.,True))
 col=g.vec('SCALE',PAINT,scale=times(g.span(cloud,.3,.7,.88,1.12),g.span(fine,.3,.7,.96,1.04)));col=g.mix(times(scuff,.4),col,(.15,.15,.15,1));col=g.mix(times(film,.42),col,(.21,.20,.18,1))
 stone=g.vec('SCALE',CONCRETE,scale=times(g.span(cloud,.3,.7,.84,1.12),g.span(fine,.3,.7,.9,1.1)));stone=g.mix(times(pits,.5),stone,(.18,.18,.17,1))
 col=g.mix(bare,col,stone);col=g.mix(times(dust,.5),col,DUST)
 rough=plus(g.span(cloud,.3,.7,.36,.46),plus(times(scuff,.22),plus(times(film,.3),times(dust,.36))));rough=g.math('MINIMUM',plus(rough,times(bare,.5)),.93)
 g.set(Base_Color=col,Roughness=rough,Metallic=0.,Normal=g.bump(minus(minus(times(fine,.3),times(bare,1.2)),times(pits,times(bare,.8))),.45,.0008))
 grout,g=skin_of('Column grout');u,h,wd,kind,nz=marks(g)
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);minus=lambda p,q:g.math('SUBTRACT',p,q)
 cloud=g.noise(5.,4.,.6,(1,7,3));sand=g.noise(520.,2.,.5,(5,2,8));cr=g.node('TexVoronoi',feature='DISTANCE_TO_EDGE');g.put(cr,'Scale',19.);g.L.new(g.spot,cr.inputs['Vector'])
 crack=times(g.span(cr.outputs['Distance'],0.,.012,1.,0.,True),g.span(g.noise(4.,3.,.6,(8,8,1)),.5,.62,0.,1.,True))
 foot=times(g.span(minus(h,ZP),0.,.014,1.,0.,True),g.span(g.noise(13.,3.,.6,(2,6,6)),.25,.7,.4,1.,True));stain=times(g.span(minus(ZG,h),0.,.016,1.,0.,True),g.span(g.noise(9.,3.,.6,(7,1,3)),.45,.7,0.,1.,True))
 col=g.vec('SCALE',(.44,.42,.375),scale=times(g.span(cloud,.3,.7,.85,1.12),g.span(sand,.3,.7,.9,1.1)));col=g.mix(times(foot,.55),col,(.13,.12,.10,1));col=g.mix(times(stain,.4),col,(.21,.11,.05,1));col=g.mix(times(crack,.6),col,(.09,.09,.085,1))
 g.set(Base_Color=col,Roughness=.92,Metallic=0.,Normal=g.bump(minus(times(sand,.5),crack),.5,.0009));g.bs.inputs['Specular IOR Level'].default_value=.3
 plate,g=skin_of('Column plate');u,h,wd,kind,nz=marks(g)
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);minus=lambda p,q:g.math('SUBTRACT',p,q)
 cloud=g.noise(2.6,4.,.6,(4,1,7));fine=g.noise(55.,3.,.6,(2,5,3));weld=g.math('GREATER_THAN',kind,4.)
 dust=times(g.span(nz,.75,.97,0.,1.,True),g.span(g.noise(7.,3.,.6,(5,2,8)),.25,.7,.4,1.,True))
 chip=times(times(g.span(g.noise(210.,2.,.5,(8,3,1)),.68,.73,0.,1.,True),g.span(g.noise(9.,3.,.6,(1,6,2)),.46,.62,0.,1.,True)),g.math('GREATER_THAN',kind,.5))
 rust=g.mix(g.span(g.noise(30.,2.,.5,(5,5,9)),.4,.6,0.,1.,True),(.085,.078,.072,1),(.115,.040,.016,1))
 col=g.vec('SCALE',NAVYP,scale=times(g.span(cloud,.3,.7,.86,1.14),g.span(fine,.3,.7,.95,1.05)));col=g.mix(times(dust,.5),col,DUST);col=g.mix(chip,col,rust)
 bead=times(weld,g.math('SINE',times(u,820.)));e=g.node('Bevel',samples=2);e.inputs[0].default_value=.002
 g.set(Base_Color=col,Roughness=plus(plus(g.span(cloud,.3,.7,.28,.38),times(dust,.4)),times(chip,.4)),Metallic=0.,Normal=g.bump(plus(minus(times(g.noise(420.,2.,.5),.25),chip),times(bead,.6)),.3,.0005,under=e.outputs[0]))
 zinc,g=skin_of('Column anchors');cloud=g.noise(26.,3.,.6,(3,3,8));age=g.span(g.noise(7.,3.,.6,(6,2,2)),.5,.75,0.,1.,True)
 g.set(Base_Color=g.mix(g.math('MULTIPLY',age,.4),g.vec('SCALE',(.42,.43,.44),scale=g.span(cloud,.3,.7,.8,1.15)),(.16,.075,.035,1)),Metallic=g.math('SUBTRACT',1.,g.math('MULTIPLY',age,.6)),Roughness=g.span(cloud,.3,.7,.42,.62))
 brass,g=skin_of('Column brass');u,h,wd,kind,nz=marks(g)
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);minus=lambda p,q:g.math('SUBTRACT',p,q)
 xyz=g.node('SeparateXYZ');g.L.new(g.spot,xyz.inputs[0]);v=g.node('CombineXYZ');g.put(v,0,times(u,9.));g.put(v,1,times(h,700.));g.put(v,2,plus(xyz.outputs[0],xyz.outputs[1]))
 st=g.node('TexNoise');g.put(st,'Scale',1.);g.put(st,'Detail',2.);g.put(st,'Roughness',.5);g.L.new(v.outputs[0],st.inputs['Vector'])
 rim=g.math('MINIMUM',minus(h,B0),minus(B1,h));ends=minus(wd,g.math('ABSOLUTE',u));au=g.math('ABSOLUTE',u);du=g.math('MINIMUM',au,g.math('ABSOLUTE',minus(au,minus(wd,.06))));dh=minus(h,(B0+B1)/2)
 head=g.span(g.math('SQRT',plus(times(du,du),times(dh,dh))),.0035,.0048,1.,0.,True)
 brown=g.math('MAXIMUM',g.span(rim,.001,.009,.8,0.,True),g.span(g.noise(6.,4.,.6,(13,1,8)),.38,.7,0.,.8,True))
 col=g.vec('SCALE',g.mix(brown,(.72,.50,.19,1),(.22,.13,.055,1)),scale=g.span(st.outputs[0],.3,.7,.86,1.14));col=g.mix(times(g.span(ends,0.,.0015,1.,0.,True),.8),col,(.02,.015,.01,1));col=g.mix(times(head,.4),col,(.05,.035,.02,1))
 g.set(Base_Color=col,Roughness=plus(.2,times(brown,.25)),Metallic=minus(1.,times(brown,.2)),Normal=g.bump(minus(times(st.outputs[0],.2),times(head,.5)),.3,.0004))
 seal,g=skin_of('Column sealant');speck=g.span(g.noise(420.,2.,.5,(8,3,7)),.56,.68,0.,1.,True);grit=g.span(g.noise(2.7,3.,.6,(9,2,6)),.3,.66,.15,.6,True)
 g.set(Base_Color=g.mix(grit,g.vec('SCALE',(.150,.150,.145),scale=g.math('MULTIPLY',g.span(g.noise(30.,3.,.6,(2,2,9)),.3,.7,.8,1.15),g.math('SUBTRACT',1.,g.math('MULTIPLY',speck,.45)))),DUST),Roughness=.88,Metallic=0.)
 skins=dict(pier=pier,grout=grout,plate=plate,zinc=zinc,seal=seal,brass=brass);faces=0
 for name,B in bins.items():
  me=b.data.meshes.new('Column foot '+name);me.from_pydata(np.concatenate(B['V']).tolist(),[],B['F']);me.polygons.foreach_set('use_smooth',np.ones(len(B['F']),bool))
  ix=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',ix)
  for layer,key in (('UV','U'),('UV2','W')):me.uv_layers.new(name=layer).data.foreach_set('uv',np.concatenate(B[key])[ix].astype(np.float32).ravel())
  me.update();me.normals_split_custom_set_from_vertices(np.concatenate(B['N']).tolist());stand(me,skins[name],None,'Column foot '+name);faces+=len(B['F'])
 print('COLUMN FEET %d: a pier %.0f x %.0f cm, %.1f cm out of the floor, with %.0f mm chamfers; %.0f mm of grout; a plate %.1f x %.1f x %.1f cm with a %.1f mm weld round the column; %d anchor rods of %.1f mm with nuts %.2f mm across the flats; a joint of %.1f mm; %d batten corners raised; %d faces for %d taken out'%(len(feet),HX*200,HY*200,ZP*100,CH*1000,(ZG-ZP)*1000,PX*200,PY*200,(ZT-ZG)*100,WELD*1000,nuts,ROD*2000,AF*1000,JOINT*1000,raised,faces,gone),flush=True)

def real_surround():
 # The dark band with its brass line round the sunken lounge, where the terrazzo under the dome ends at the steps
 # down: 1.5 m in front of a visitor at `commons`. The walk lays it as two flat rings (commons.js): a sheet of dark
 # steel 28 cm wide that hangs 4 mm above the top step, and a brass sheet 5 cm wide 2 mm above that, 50 m round
 # without a joint. So it read as a strip of dark tape with a printed gold line. Here it is the border a terrazzo
 # floor has where it ends, at the same place and to the same widths, ground flush with the field, the twin of the
 # border at the foot of the dome (real_border):
 #   border   navy terrazzo: broken marble of 2 to 13 mm in a navy binder, most of it blue-black and slate, one chip
 #            in ten pale, honed like the field, each panel a shade apart. Dark against the pale field and the grey
 #            slate, so the top of the steps shows (Access Board, Guide to the ADA Standards, Stairways: "Visual
 #            contrast on stair nosings or the leading edges of treads is helpful for people with low vision";
 #            it is "not required by the Standards except at escalators")
 #   strips   a brass divider strip 1/4 in wide across the border at every second joint of the field (28 of them,
 #            1.78 m apart: NTMA G-25 puts the strips of a bonded floor at "6 or 8 ft. centers"), and one along
 #            its inner edge, where the terrazzo ends (Guide Detail E-7: "A divider strip can be used as a
 #            termination of a Terrazzo topping, to separate colors or as an aesthetic feature")
 #   band     the walk's brass band, 5 cm wide, as flat bar let in flush between the field and the border: lengths
 #            cut from 12 ft stock, a hair line where two meet and each a tone apart, brushed streaks; the strips of
 #            the field butt against it
 #   joint    a 1/2 in joint filled with grey sealant between the terrazzo and the slate of the top step, a little
 #            hollow, its far side at the level of the slate (G-25: strips "provide a neat transition between
 #            terrazzo and other materials"; "a flexible sealant on all working joints")
 #   wear     everybody who goes down to the seats crosses it: the hone is duller where soles have rubbed, brass is
 #            bright where people cross and brown along its edges and where nobody steps, fine grit lies in the
 #            sealant and against it
 # It is found by its shape: a flat ring of the walk's dark steel at floor level, 7.7 to 8.2 m from the middle of the
 # Commons, with a ring of the brass finish at its outer edge. WITHOUT=surround leaves the rings of the walk, to compare.
 if 'surround' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;TAU=2*math.pi;STRIP,JOINT,STOCK=.25*in_,.5*in_,144*in_
 def world(o):
  me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);return co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 def flat_ring(prefix,zlo,zhi):
  for o in b.data.objects:
   if o.type!='MESH' or not any(sl.material and sl.material.name.startswith(prefix) for sl in o.material_slots):continue
   co=world(o);r=np.hypot(co[:,0],co[:,1]);ok=(r>7.7)&(r<8.2)&(co[:,2]>zlo)&(co[:,2]<zhi)
   if ok.sum()<64:continue
   faces=[p.index for p in o.data.polygons if all(ok[v] for v in p.vertices)]
   if len(faces)>=64:return o,faces,float(r[ok].min()),float(r[ok].max())
  return None
 dark=flat_ring('Finish 262f33',.002,.006);gold=flat_ring('Finish caa56a',.004,.008)
 if not dark or not gold:print('SURROUND none found: no flat ring of dark steel with a ring of brass at its edge round the lounge, so the band stays as the walk draws it',flush=True);return
 S0,S1,B0,B1=dark[2],dark[3],gold[2],gold[3];gone=0;field=.003;step=0.;hole=S0
 for o,faces,_,_ in (dark,gold):
  bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in faces],context='FACES');bm.to_mesh(o.data);bm.free();gone+=len(faces)
 for o in b.data.objects:
  # The height of the terrazzo where it ends, and of the slate of the top step: the border is ground with the one and sealed against the other.
  if o.type!='MESH':continue
  names=[sl.material.name for sl in o.material_slots if sl.material]
  for prefix,r_ in (('Terrazzo',B1),('Lounge floor',S0)):
   if not any(n.startswith(prefix) for n in names):continue
   co=world(o);at=(np.abs(np.hypot(co[:,0],co[:,1])-r_)<.02)&(np.abs(co[:,2])<.05)
   if at.any():
    if prefix=='Terrazzo':field=float(co[at,2].max())
    else:step=float(co[at,2].max())
 # Where the plaza's own slab ends at the lounge: it lies in the plane of the slate and under its outer 2 cm, and
 # two faces in one plane shade each other, so a black line ran along the step there. The border covers that rim.
 for o in b.data.objects:
  if o.type=='MESH' and o.name.startswith('Surface') and o.dimensions.x>100.:
   co=world(o);r=np.hypot(co[:,0],co[:,1]);at=(r>S0-.3)&(r<S0+.001)&(np.abs(co[:,2]-step)<.002)
   if at.sum()>=32:hole=min(hole,float(r[at].min()))
 # The ring: the sealant, which comes up from the slate of the top step, then the terrazzo with its strips, then the flat bar.
 # It laps 4 mm over the slate and a millimetre over the field: each ends in a rim of straight pieces.
 N=1440;Z=field+.0006;a=np.arange(N)*TAU/N;J0=hole-.004;T0=J0+JOINT;rings=((J0,step+.0004),(T0,Z),(B1+.0012,Z));i=np.arange(N);j=(i+1)%N
 V=np.concatenate([np.stack([r*np.cos(a),r*np.sin(a),np.full(N,z)],1) for r,z in rings]);F=np.concatenate([np.stack([k*N+i,(k+1)*N+i,(k+1)*N+j,k*N+j],1) for k in range(len(rings)-1)])
 LENGTHS=math.ceil(TAU*(B0+B1)/2/STOCK);TURN=math.radians(105.)   # the angle is counted from a line on the far side of the lounge from `commons`
 MATRIX,DARK,BLUE,SLATE,PALE,WHITE=(.008,.017,.036,1),(.006,.012,.026,1),(.020,.040,.085,1),(.055,.078,.120,1),(.17,.20,.25,1),(.46,.45,.43,1);BRIGHT,BROWN,DUST=(.72,.50,.19,1),(.22,.13,.055,1),(.33,.30,.25,1)
 m=b.data.materials.new('Lounge border');g=Nodes(m)
 xyz=g.node('SeparateXYZ');g.L.new(g.spot,xyz.inputs[0]);x,y=xyz.outputs[0],xyz.outputs[1];cs,sn=math.cos(TURN),math.sin(TURN)
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);minus=lambda p,q:g.math('SUBTRACT',p,q);less=lambda mark,share:minus(1.,times(mark,share));blend=lambda f,p,q:plus(p,times(f,minus(q,p)))
 rad=g.math('SQRT',plus(times(x,x),times(y,y)));th=plus(g.math('ARCTAN2',plus(times(x,sn),times(y,cs)),minus(times(x,cs),times(y,sn))),math.pi);along=times(th,(S0+B1)/2)
 def line(every,at=0.):
  # Which piece along the ring this is, and metres along the ring to the nearest line between two such pieces. One of the lines lies at the angle `at`.
  t=g.math('DIVIDE',minus(th,(at+math.pi+TURN)%every),every);f=g.math('FRACT',t);return t,times(times(g.math('MINIMUM',f,minus(1.,f)),every),rad)
 def luck(t,seed,turn=.6180339887):return g.math('FRACT',plus(times(g.math('FLOOR',t),turn),seed))
 def within(v,lo,hi,soft=.0007):return times(g.span(v,lo-soft,lo+soft,0.,1.,True),g.span(v,hi-soft,hi+soft,1.,0.,True))
 def stretched(by,across,detail=2.):
  # A cloud that is long one way: so many to the metre along the ring, and so many across it.
  v=g.node('CombineXYZ');g.put(v,0,times(along,by));g.put(v,1,times(rad,across));w=g.node('TexNoise');g.put(w,'Scale',1.);g.put(w,'Detail',detail);g.put(w,'Roughness',.5);g.L.new(v.outputs[0],w.inputs['Vector']);return w.outputs[0]
 sway=lambda by,scale=9.:times(minus(g.noise(scale,3.,.6,(5,5,2)),.5),by)
 # What lies where, from the steps outward: the sealant, the strip that ends the terrazzo, the border with the strips across it, the flat bar.
 seal=g.span(rad,T0-.0010,T0-.0002,1.,0.,True);rim=within(rad,T0-.0003,T0+STRIP,.0005);bar=g.span(rad,B0-.0007,B0+.0007,0.,1.,True)
 tp,near=line(TAU/28);cross=times(g.span(near,STRIP/2-.0005,STRIP/2+.0005,1.,0.,True),minus(1.,bar));metal=times(g.math('MINIMUM',plus(plus(bar,rim),cross),1.),minus(1.,seal))
 # Marble chips in a navy binder: two sizes, each chip its own stone (as in real_border, so the two borders are one floor).
 wob=g.node('TexNoise');g.put(wob,'Scale',35.);g.L.new(g.spot,wob.inputs['Vector']);P=g.vec('ADD',g.spot,g.vec('SCALE',wob.outputs[1],scale=.004))
 def chips(scale,shift,share,gap):
  at=g.vec('ADD',P,shift);v=g.node('TexVoronoi',voronoi_dimensions='2D');g.put(v,'Scale',scale);g.L.new(at,v.inputs['Vector']);sep=g.node('SeparateColor');g.L.new(v.outputs['Color'],sep.inputs[0])
  e=g.node('TexVoronoi',voronoi_dimensions='2D',feature='DISTANCE_TO_EDGE');g.put(e,'Scale',scale);g.L.new(at,e.inputs['Vector'])
  return times(g.span(e.outputs['Distance'],gap,gap+.04,0.,1.,True),g.math('LESS_THAN',sep.outputs[1],share)),sep.outputs[0],sep.outputs[2]
 def marble(pick,tone):
  col=g.mix(g.math('LESS_THAN',pick,.58),DARK,BLUE);col=g.mix(g.math('LESS_THAN',pick,.28),col,SLATE);col=g.mix(g.math('LESS_THAN',pick,.10),col,PALE);col=g.mix(g.math('LESS_THAN',pick,.028),col,WHITE);return g.vec('SCALE',col,scale=g.span(tone,0.,1.,.78,1.22))
 big,p1,t1=chips(78.,(0,0,0),.36,.05);small,p2,t2=chips(215.,(7.3,2.1,0),.72,.06)
 stone=g.mix(times(small,minus(1.,big)),MATRIX,marble(p2,t2));stone=g.mix(big,stone,marble(p1,t1))
 stone=g.vec('SCALE',stone,scale=times(g.span(luck(tp,.37,.7548776662),0.,1.,.90,1.10),g.span(g.noise(.9,4.,.6,(3,8,1)),.3,.7,.92,1.08)))
 # Wear and dirt: dull marks where a sole has rubbed across the border, stretches where more people go down, and
 # fine grit against the sealant, thinner than at the foot of the dome: here soles sweep it along.
 scuff=g.span(stretched(46.,7.),.64,.74,0.,1.,True);path=g.span(g.noise(.45,3.,.6,(11,3,5)),.42,.62,0.,1.,True)
 grit=times(times(g.span(plus(minus(rad,T0),sway(.03)),-.02,.04,1.,0.,True),g.span(g.noise(2.7,3.,.6,(9,2,6)),.3,.66,.15,1.,True)),less(path,.5))
 # Brass: bright where soles keep it so, brown along its edges and where nobody steps, each length a tone apart.
 tl,nearl=line(TAU/LENGTHS,.37*TAU/LENGTHS);edge=g.math('MINIMUM',g.math('ABSOLUTE',minus(rad,B0)),g.math('ABSOLUTE',minus(rad,B1)))
 brown=g.math('MAXIMUM',g.span(plus(edge,sway(.006,30.)),.001,.014,.85,0.,True),g.span(g.noise(1.7,4.,.6,(13,1,8)),.40,.72,0.,.75,True))
 brown=blend(bar,g.span(g.noise(5.,3.,.6,(2,9,4)),.3,.7,.3,.7),brown);brown=g.math('MINIMUM',plus(times(brown,less(path,.55)),times(luck(tl,.21),.16)),1.)
 swirls=g.node('TexVoronoi',voronoi_dimensions='2D');g.put(swirls,'Scale',6.);g.L.new(g.spot,swirls.inputs['Vector']);swirl=g.math('SINE',times(swirls.outputs['Distance'],TAU*8.))
 # The brushed streaks lie across the bar, 4 mm apart, the grain of the hone is finer still, and the grinder's swirl
 # marks are rings 2 cm apart in the shine: from more than two metres the first two are finer than a dot of the
 # picture and came out as a row of dashes, and the rings stood in the glare of the sun as a chain of dark dots
 # along the bar. So on the brass all three fade with distance, as the grain of the paving does.
 close=g.span(g.node('CameraData').outputs['View Distance'],1.2,2.2,1.,0.,True)
 brass=g.vec('SCALE',g.mix(brown,BRIGHT,BROWN),scale=times(blend(close,1.,g.span(stretched(240.,14.),.3,.7,.86,1.14)),g.span(stretched(30.,60.,3.),.3,.7,.95,1.05)))
 hair=times(g.math('MAXIMUM',g.span(nearl,.0004,.0013,1.,0.,True),g.span(edge,0.,.0018,1.,0.,True)),bar)   # where two lengths meet, and where brass meets stone
 brass=g.mix(times(hair,.8),brass,(.02,.015,.01,1))
 speck=g.span(g.noise(420.,2.,.5,(8,3,7)),.56,.68,0.,1.,True);sealant=g.vec('SCALE',(.150,.150,.145),scale=times(g.span(g.noise(30.,3.,.6,(2,2,9)),.3,.7,.8,1.15),less(speck,.45)))
 stone=g.mix(times(grit,.6),stone,DUST);stone=g.mix(times(scuff,.16),stone,(.25,.25,.25,1));brass=g.mix(times(grit,.45),brass,DUST)
 col=g.mix(metal,stone,brass);col=g.mix(seal,col,g.mix(times(grit,.5),sealant,DUST))
 rough=blend(metal,plus(plus(g.span(g.noise(1.3,3.,.6,(6,1,4)),.3,.7,.30,.40),times(path,.06)),plus(times(scuff,.2),times(grit,.38))),plus(plus(.17,times(brown,.24)),plus(times(times(swirl,.012),close),times(grit,.3))))
 s_=g.math('MINIMUM',g.math('MAXIMUM',g.math('DIVIDE',minus(rad,J0),JOINT),0.),1.);hollow=times(seal,g.math('SINE',times(s_,math.pi)))
 g.set(Base_Color=col,Roughness=blend(seal,rough,.88),Metallic=times(metal,g.span(brown,0.,1.,1.,.8)),
  Normal=g.bump(minus(minus(times(times(g.noise(700.,2.,.5,(1,4,4)),.04),less(metal,minus(1.,close))),hollow),times(hair,.25)),1.,.0015))
 stand(mesh_of('Lounge border',V,F),m)
 print('SURROUND navy terrazzo from %.3f to %.3f m round the lounge, %.1f mm above the slate of the top step, flush with the field: 28 strips of %.2f mm across it, %.2f m apart, and one along its inner edge; the brass band from %.3f to %.3f m in %d lengths of %.2f m; a joint of %.1f mm with sealant against the slate; %d faces for %d taken out'%(T0,B0,(Z-step)*1000,STRIP*1000,TAU*(T0+B0)/2/28,B0,B1,LENGTHS,TAU*(B0+B1)/2/LENGTHS,JOINT*1000,len(F),gone),flush=True)

def real_steps():
 # The four steps down into the sunken lounge: 1.7 m behind a visitor at `detail`, who sits below them and looks at
 # their risers, and 2 m in front of one at `commons`. The walk draws each step as a flat ring of slate with a flat
 # brass ring 29 mm wide lying 4 mm on its edge, a near-black band for a riser and a band of light 18 mm high printed
 # on that (commons.js). So from the seats they were black stripes with white lines drawn across them. Here each step
 # is built the way a stone step is, at the same place and to the walk's heights and depths:
 #   tread    a slab of the lounge's slate 1-1/4 in thick that stands 1 in out over the riser (Access Board, Guide to
 #            the ADA Standards, Stairways: "Nosings cannot project more than 1½ inches over the tread"), its leading
 #            edge rounded to 3/8 in ("The radius of curvature at the leading edge of the tread must be ½ inches
 #            maximum") and the arris under it cut back at 31 degrees ("the underside of the leading edge of the
 #            nosing must be curved or beveled"). Stones of ten degrees round each (36 to a step, 1.1 to
 #            1.4 m long), with a 1/8 in joint that runs out from the middle and down the edge, each step's joints
 #            half a stone from those of the next; the walk's square net of joints lay across the treads slantwise
 #   brass    the walk's brass, as flat bar 2 in wide let into the tread flush, 3/4 in behind the edge (the Guide:
 #            "Providing visual contrast (light-on-dark or dark-on-light) on the top and bottom steps that is
 #            approximately 2 inches wide ... located either on nosings or at the leading edges of treads is
 #            helpful for people with low vision"; here on every step). Three grooves 1/8 in wide along it for the
 #            sole to grip, lengths from 12 ft stock with a hair line where two meet, bright where soles rub and
 #            brown in the grooves, along its edges and where nobody steps
 #   riser    honed black slate in stones that carry on the joints of the tread above, where the walk had a band
 #            darker than any stone. Grit lies along its foot and toes have left dull marks low on it
 #   light    the walk's line of light, as an LED channel in the corner under the tread's edge, against the riser:
 #            black aluminium 5/8 in wide and 3/8 in high (aspectLED, GloTread guide: the channel "adds approximately
 #            ⅜ inch" under the edge and sits "flush against the stair tread edge") with a frosted lens 3/8 in wide
 #            that looks down (KLUS STEKO at Super Bright LEDs: "Lens Type | Frosted", "Compatible Strip Width | 7 mm
 #            (0.28 in.)"). The lamp is not seen from above: its light lies on the riser and on the back of the
 #            tread below, where the shade lets it show
 #   wear     dust in the corner where a riser stands on a tread, the rounded edge a little paler with a nick here
 #            and there
 # They are found by their shape: four flat rings of the brass finish 2.9 cm wide, 6.4 to 7.6 m from the middle of
 # the Commons, with a band of the walk's dark finish and a band of light under each. WITHOUT=steps leaves the steps
 # of the walk, to compare. STEP_LIGHT is how bright the lens is (4.5: three times the other light lines of the courtyard).
 if 'steps' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;TAU=2*math.pi;NOSE,RADIUS,THICK,SET,BAR,GROOVE,CW,CH,LENS,JOINT,STOCK=1.*in_,.375*in_,1.25*in_,.75*in_,2.*in_,.125*in_,.625*in_,.375*in_,.375*in_,.125*in_,144*in_
 def world(o):
  me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);return co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 def part(prefix,zlo,zhi,rlo=6.4,rhi=7.6,at=None,off=0.):
  # The faces of one finish that lie wholly in the ring of the steps, and with `at` only those that stand at one of those distances from the middle.
  out=[]
  for o in b.data.objects:
   if o.type!='MESH' or not any(sl.material and sl.material.name.startswith(prefix) for sl in o.material_slots):continue
   co=world(o);r=np.hypot(co[:,0],co[:,1]);ok=(r>rlo)&(r<rhi)&(co[:,2]>zlo)&(co[:,2]<zhi)
   if at is not None:ok&=np.abs(r[:,None]-(np.asarray(at)[None]+off)).min(1)<.003
   if ok.sum()<64:continue
   faces=[p.index for p in o.data.polygons if all(ok[v] for v in p.vertices)]
   if faces:out.append((o,faces,co,r))
  return out
 gold=part('Finish caa56a',-.5,.02);found={}
 for o,faces,co,r in gold:
  for i in faces:
   for v in o.data.polygons[i].vertices:
    z_=round(float(co[v,2]),4);lo,hi=found.get(z_,(99.,0.));found[z_]=(min(lo,float(r[v])),max(hi,float(r[v])))
 steps=sorted((lo,z_-.004) for z_,(lo,hi) in found.items() if abs(hi-lo-.029)<.004);E=[r for r,_ in steps];Y=[y for _,y in steps]
 dark=part('Finish 222626',-.65,.02,at=E) if steps else [];lamp=part('LED',-.55,0.,at=E,off=-.004) if steps else [];slate=part('Lounge floor',-.5,.02,6.45,7.9);floor=None
 for o in b.data.objects:
  if o.type=='MESH' and any(sl.material and sl.material.name.startswith('Lounge floor') for sl in o.material_slots):
   co=world(o);low=(np.hypot(co[:,0],co[:,1])<6.45)&(co[:,2]<-.3)
   if low.any():floor=float(co[low,2].max())
 if len(steps)!=4 or not dark or not lamp or not slate or floor is None:print('STEPS none found: the steps of the lounge in commons.js have changed (%d brass rings, %d risers, %d lights), so they stay as the walk draws them'%(len(steps),len(dark),len(lamp)),flush=True);return
 glow=(1.,.74,.42,1.)
 for sl in lamp[0][0].material_slots:
  bs=next((n for n in sl.material.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if sl.material and sl.material.use_nodes else None
  if bs and not bs.inputs['Emission Color'].is_linked:glow=tuple(bs.inputs['Emission Color'].default_value)
 gone=0
 for o,faces,_,_ in gold+dark+lamp:
  bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in faces],context='FACES');bm.to_mesh(o.data);bm.free();gone+=len(faces)
 # The section of a step, band by band round the lounge: (metres in front of the riser, height), from the tread over the edge and down.
 N=720;a=np.arange(N)*TAU/N;ca,sa=np.cos(a),np.sin(a);i=np.arange(N);j=(i+1)%N;bins={}
 def strip(kind,ri,A,B,nA=None,nB=None):
  d=np.array(B,float)-np.array(A,float);n=np.array((-d[1],d[0]))/np.hypot(*d);nA=n if nA is None else nA;nB=n if nB is None else nB
  ring=lambda p:np.stack([(ri-p[0])*ca,(ri-p[0])*sa,np.full(N,p[1])],1);face=lambda q:np.stack([-q[0]*ca,-q[0]*sa,np.full(N,q[1])],1)
  B_=bins.setdefault(kind,dict(V=[],Q=[],F=[],n=0));k=B_['n'];B_['V']+=[ring(A),ring(B)];B_['Q']+=[face(nA),face(nB)];B_['F'].append(np.stack([k+i,k+j,k+N+j,k+N+i],1));B_['n']+=2*N
 turn=np.linspace(0.,math.pi/2,6)
 for k,(ri,y) in enumerate(steps):
  ylow=(floor if k==0 else Y[k-1])+.0004;top=y+.0004;under=y-THICK;half=y-THICK/2;e=(CW-LENS)/2
  strip('stone',ri,(-.06,top),(NOSE-RADIUS,top))
  for q in range(5):strip('stone',ri,(NOSE-RADIUS+RADIUS*math.sin(turn[q]),top-RADIUS+RADIUS*math.cos(turn[q])),(NOSE-RADIUS+RADIUS*math.sin(turn[q+1]),top-RADIUS+RADIUS*math.cos(turn[q+1])),np.array((math.sin(turn[q]),math.cos(turn[q]))),np.array((math.sin(turn[q+1]),math.cos(turn[q+1]))))
  strip('stone',ri,(NOSE,top-RADIUS),(NOSE,half));strip('stone',ri,(NOSE,half),(CW,under))
  strip('metal',ri,(CW,under),(CW,under-CH));strip('metal',ri,(CW,under-CH),(CW-e,under-CH));strip('lens',ri,(CW-e,under-CH),(e,under-CH));strip('metal',ri,(e,under-CH),(0.,under-CH))
  strip('riser',ri,(0.,under-CH),(0.,ylow))
  if k:strip('stone',ri,(0.,ylow),(.004,ylow))
 # ---- Skins. Each finds its step by its height, and its place on the step by its distance from the middle.
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);minus=lambda p,q:g.math('SUBTRACT',p,q);most=lambda p,q:g.math('MAXIMUM',p,q);least=lambda p,q:g.math('MINIMUM',p,q)
 less=lambda mark,share:minus(1.,times(mark,share));blend=lambda f,p,q:plus(p,times(f,minus(q,p)))
 def polar():
  xyz=g.node('SeparateXYZ');g.L.new(g.spot,xyz.inputs[0]);x,y_,z=xyz.outputs[0],xyz.outputs[1],xyz.outputs[2];up=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],up.inputs[0])
  return g.math('SQRT',plus(times(x,x),times(y_,y_))),plus(g.math('ARCTAN2',y_,x),math.pi),z,up.outputs[2]
 def line(count,shift=0.):
  # Which piece along the ring this is, of `count` all the way round, and metres along the ring to the nearest line between two.
  t=times(g.math('FRACT',g.math('DIVIDE',plus(th,shift),TAU)),count);f=g.math('FRACT',t);return t,times(times(least(f,minus(1.,f)),TAU/count),rad)
 def luck(p,q,r_=0.):
  v=g.node('CombineXYZ');g.put(v,0,p);g.put(v,1,q);g.put(v,2,r_);w=g.node('TexWhiteNoise',noise_dimensions='3D');g.L.new(v.outputs[0],w.inputs['Vector']);return w.outputs['Value']
 def within(v,lo,hi,soft=.0007):return times(g.span(v,lo-soft,lo+soft,0.,1.,True),g.span(v,hi-soft,hi+soft,1.,0.,True))
 COUNT=36;LENGTHS=math.ceil(TAU*E[-1]/STOCK);MID=[(Y[k-1]+Y[k])/2 for k in range(1,4)];LOWS=[floor]+Y[:-1]
 TINT,RISER,DUST,BRIGHT,BROWN=(.150,.147,.139),(.085,.087,.092),(.33,.30,.25,1),(.72,.50,.19,1),(.22,.13,.055,1)
 step_=b.data.materials.new('Lounge step');g=Nodes(step_);rad,th,z,nz=polar();flat=g.span(nz,.90,.98,0.,1.,True)
 ri,rnext,k_=E[0],E[1],0.
 for k in range(1,4):
  on=g.math('GREATER_THAN',z,MID[k-1]);ri=plus(ri,times(on,E[k]-E[k-1]));rnext=plus(rnext,times(on,(E[k+1] if k<3 else 99.)-E[k]));k_=plus(k_,on)
 rho=minus(ri,rad);far=g.node('CameraData').outputs['View Distance'];close=g.span(far,3.,6.,1.,0.,True)
 ts,near=line(COUNT,times(k_,TAU/COUNT/2));joint=g.span(near,JOINT/2-.0005,JOINT/2+.0005,1.,0.,True);own=luck(g.math('FLOOR',ts),k_,3.)
 # The brass bar with its three grooves. From further off the grooves are finer than a dot of the picture: there the bar is only a little darker.
 B0,B1=NOSE-SET-BAR,NOSE-SET;bar=times(within(rho,B0,B1),flat);off_=g.math('ABSOLUTE',minus(rho,(B0+B1)/2));dg=least(off_,g.math('ABSOLUTE',minus(off_,.5*in_)))
 groove=times(times(g.span(dg,GROOVE/2-.0004,GROOVE/2+.0004,1.,0.,True),bar),close)
 tl,nearl=line(LENGTHS,plus(times(k_,.21),.4));edge=least(g.math('ABSOLUTE',minus(rho,B0)),g.math('ABSOLUTE',minus(rho,B1)));path=g.span(g.noise(.45,3.,.6,(11,3,5)),.42,.62,0.,1.,True)
 brown=most(g.span(edge,.001,.010,.85,0.,True),g.span(g.noise(1.7,4.,.6,(13,1,8)),.40,.72,0.,.75,True));brown=most(least(plus(times(brown,less(path,.6)),times(luck(g.math('FLOOR',tl),k_,7.),.16)),1.),times(groove,.9))
 hair=times(most(g.span(nearl,.0004,.0012,1.,0.,True),g.span(edge,0.,.0016,1.,0.,True)),bar)
 brass=g.mix(times(hair,.8),g.mix(brown,BRIGHT,BROWN),(.02,.015,.01,1));brass=g.vec('SCALE',g.mix(times(groove,.55),brass,(.035,.028,.02,1)),scale=blend(close,.88,1.))
 # The slate: each stone a tone apart, dust in the corner under the next riser, the rounded edge paler and nicked.
 mid=g.noise(1.7,4.,.55,(3,9,1));fine=g.noise(19.,3.,.6);tone=times(times(g.span(own,0.,1.,.93,1.07),g.span(mid,.3,.7,.90,1.08)),g.span(fine,.3,.7,.965,1.03))
 corner=times(times(g.span(plus(minus(rnext,rad),times(minus(g.noise(9.,3.,.6,(5,5,2)),.5),.02)),0.,.04,1.,0.,True),g.span(g.noise(2.7,3.,.6,(9,2,6)),.3,.66,.25,1.,True)),flat)
 round_=g.span(rho,NOSE-RADIUS-.003,NOSE-RADIUS+.004,0.,1.,True)
 chip=times(times(g.span(g.noise(170.,2.,.5,(4,4,6)),.69,.73,0.,1.,True),g.span(g.noise(12.,3.,.6,(1,6,2)),.52,.62,0.,1.,True)),times(round_,g.span(nz,.15,.5,0.,1.,True)))
 stone=g.mix(times(round_,.22),g.vec('SCALE',TINT,scale=tone),(.20,.20,.19,1));stone=g.mix(chip,stone,(.34,.34,.33,1));stone=g.mix(times(corner,.55),stone,DUST);seam=times(joint,minus(1.,bar));stone=g.mix(seam,stone,(.02,.02,.021,1))
 g.set(Base_Color=g.mix(bar,stone,brass),Roughness=blend(bar,plus(plus(g.span(mid,.3,.7,.30,.41),times(seam,.4)),plus(times(corner,.4),times(chip,.5))),plus(plus(.22,times(brown,.24)),times(groove,.3))),
  Metallic=times(times(bar,g.span(brown,0.,1.,1.,.8)),less(groove,.8)),Normal=g.bump(minus(minus(minus(times(g.noise(2.1,2.,.5,(5,1,7)),.05),seam),times(groove,.6)),plus(times(hair,.25),times(chip,.5))),.35,.0022))
 # The riser: which one by the tread it stands on, and how high above that tread.
 riser=b.data.materials.new('Lounge riser');g=Nodes(riser);rad,th,z,nz=polar();k_,ylow=0.,LOWS[0]
 for k in range(1,4):
  on=g.math('GREATER_THAN',z,LOWS[k]+.001);k_=plus(k_,on);ylow=plus(ylow,times(on,LOWS[k]-LOWS[k-1]))
 h=minus(z,ylow);ts,near=line(COUNT,times(k_,TAU/COUNT/2));joint=g.span(near,JOINT/2-.0005,JOINT/2+.0005,1.,0.,True);own=luck(g.math('FLOOR',ts),k_,5.)
 mid=g.noise(1.9,4.,.55,(7,2,4));fine=g.noise(23.,3.,.6,(1,8,3));tone=times(times(g.span(own,0.,1.,.88,1.12),g.span(mid,.3,.7,.88,1.10)),g.span(fine,.3,.7,.95,1.05))
 foot=times(g.span(plus(h,times(minus(g.noise(8.,3.,.6,(5,5,2)),.5),.012)),0.,.022,1.,0.,True),g.span(g.noise(2.7,3.,.6,(9,2,6)),.3,.66,.3,1.,True))
 v=g.node('CombineXYZ');g.put(v,0,times(times(th,rad),30.));g.put(v,1,times(h,90.));g.put(v,2,k_);w=g.node('TexNoise');g.put(w,'Scale',1.);g.put(w,'Detail',2.);g.put(w,'Roughness',.5);g.L.new(v.outputs[0],w.inputs['Vector'])
 path=g.span(g.noise(.45,3.,.6,(11,3,5)),.42,.62,.35,1.,True);scuff=times(times(g.span(w.outputs[0],.60,.70,0.,1.,True),g.span(h,.01,.10,1.,0.,True)),path)
 col=g.mix(times(scuff,.35),g.vec('SCALE',RISER,scale=tone),(.16,.155,.15,1));col=g.mix(times(foot,.6),col,DUST);col=g.mix(joint,col,(.012,.012,.013,1))
 g.set(Base_Color=col,Roughness=plus(plus(g.span(mid,.3,.7,.36,.46),times(scuff,.25)),plus(times(foot,.35),times(joint,.3))),Metallic=0.,Normal=g.bump(minus(times(fine,.04),joint),.35,.002))
 metal=b.data.materials.new('Lounge step light channel');g=Nodes(metal);g.set(Base_Color=(.012,.012,.014,1.),Roughness=.42,Metallic=0.)
 lens=b.data.materials.new('Lounge step light');g=Nodes(lens);g.set(Base_Color=(.8,.8,.8,1.),Roughness=.5,Metallic=0.);g.bs.inputs['Emission Color'].default_value=glow;g.bs.inputs['Emission Strength'].default_value=env('STEP_LIGHT',4.5);lens.cycles.emission_sampling='FRONT'
 # The treads the walk laid keep their place and take the skin of the steps, so stone and joints run on from tread to edge.
 for o,faces,_,_ in slate:
  o.data.materials.append(step_);slot=len(o.data.materials)-1
  for f in faces:o.data.polygons[f].material_index=slot
 skins=dict(stone=step_,riser=riser,metal=metal,lens=lens);made=0
 for kind,B_ in bins.items():
  F=np.concatenate(B_['F']);me=b.data.meshes.new('Lounge step '+kind);me.from_pydata(np.concatenate(B_['V']).tolist(),[],F.tolist());me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
  me.update();me.normals_split_custom_set_from_vertices(np.concatenate(B_['Q']).tolist());stand(me,skins[kind],None,'Lounge step '+kind);made+=len(F)
 print('STEPS %d round the lounge, at %s m: slate %.1f mm thick, %.1f mm out over the riser, the edge rounded to %.1f mm, %d stones to a step with joints of %.1f mm; a brass bar %.1f mm wide, %.1f mm behind the edge, with three grooves of %.1f mm, in %d lengths; risers of black slate; a light channel %.1f x %.1f mm under each edge with a lens of %.1f mm, %.1f bright; %d faces for %d taken out'%(len(steps),', '.join('%.3f'%r for r in E),THICK*1000,NOSE*1000,RADIUS*1000,COUNT,JOINT*1000,BAR*1000,SET*1000,GROOVE*1000,LENGTHS,CW*1000,CH*1000,LENS*1000,env('STEP_LIGHT',4.5),made,gone),flush=True)

HOOPS=(9.55,11.,12.5,14.,15.5,16.896-.125*25.4e-3)   # where the ring strips of the terrazzo field lie, metres from the middle of the Commons: five as commons.js has them, the sixth where the navy border begins
def field_joints(take=False):
 # The joints of the terrazzo under the dome as the walk draws them (commons.js): 56 dark bars out from the middle,
 # boxes 1.7 cm wide and 3 mm thick that hang 1.5 mm above the floor, and six steel rings 2 cm wide, 6 mm above it.
 # Are they there, as they were? With `take` they are taken out, and the number of faces that went comes back.
 # Nothing is found with WITHOUT=dividers, so the bars and rings of the walk stay, to compare.
 if 'dividers' in os.getenv('WITHOUT',''):return 0
 walk=np.array((9.55,11.,12.5,14.,15.5,16.88));found=[];bars=0;seen=set()
 for o in b.data.objects:
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0]:continue
  name=o.data.materials[0].name;kind='bar' if name.startswith('Finish 4b4845') else 'ring' if name.startswith('Finish 262f33') else None
  if not kind:continue
  me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);co=co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3];r=np.hypot(co[:,0],co[:,1])
  if kind=='bar':ok=(r>8.)&(r<17.)&(co[:,2]>.002)&(co[:,2]<.012)
  else:k=np.abs(r[:,None]-walk[None]).argmin(1);ok=(np.abs(co[:,2]-.009)<.0015)&(np.abs(r-walk[k])<.012)
  if not ok.any():continue
  faces=[p.index for p in me.polygons if all(ok[v] for v in p.vertices)]
  if not faces:continue
  found.append((o,faces))
  if kind=='bar':bars+=len(faces)//12
  else:seen|={int(k[v]) for i in faces for v in me.polygons[i].vertices}
 if bars!=56 or len(seen)!=6:return 0
 if not take:return 1
 gone=0
 for o,faces in found:
  bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in faces],context='FACES');bm.to_mesh(o.data);bm.free();gone+=len(faces)
 return gone

def real_strips():
 # The joints of the terrazzo under the dome: under the feet at `commons` and across the floor of every picture of the
 # courtyard. The walk draws them as dark bars and steel rings that lie on top of the floor (see field_joints), so
 # in a traced picture each one stood up with a shadow beside it, as wide as a thumb and black: lines drawn on the
 # floor with a marker. A terrazzo floor is cast in panels between metal divider strips, and floor and strips are
 # ground flat together. Here the joints are those strips, on the same lines:
 #   strips   brass, 1/4 in wide, ground flush with the floor: no height and no shadow. NTMA G-25: "For exterior
 #            use, plastic and brass strips are recommended."; G-12 gives a "heavy top/wider metal divider strip 1/8
 #            inch to 1/4 inch". 56 run out from the middle and six run round it, so a panel is at most 1.9 x 1.5 m
 #            (G-25: in a bonded floor "the strips can be positioned to the expanded spacing of 6 or 8 ft. centers")
 #   edge     the sixth ring strip lies where the navy border begins (G-29: strips serve "as terminations and to
 #            separate colors"); the walk had its ring a centimetre short of the navy, with a sliver of pale floor between
 #   joints   a ring strip runs through and each strip from the middle butts against it with a hair line; a ring
 #            is set in lengths of 12 ft, with a hair line where two meet; a hair line where brass meets stone
 #   wear     brass is bright where soles keep it so and brown where nobody steps, and every length is a tone apart
 # The dirt the paving kept beside every bar is fainter (STRIP_DIRT): nothing stands up for it to lie against.
 # It is the skin of the floor, not built: the strips are found by where the walk has its bars and rings.
 # WITHOUT=dividers leaves the bars and rings of the walk, to compare.
 gone=field_joints(True)
 if not gone:
  if 'dividers' not in os.getenv('WITHOUT',''):print('DIVIDER STRIPS none found: the bars and rings in the terrazzo of commons.js have changed, so the joints stay as the walk draws them',flush=True)
  return
 in_=25.4e-3;TAU=2*math.pi;STRIP,STOCK=.25*in_,144*in_;half,soft=STRIP/2,.0004;BRIGHT,BROWN=(.72,.50,.19,1),(.22,.13,.055,1);skins=0
 for m in [m for m in b.data.materials if m.use_nodes and m.name.startswith('Terrazzo')]:
  g=Nodes(m)
  if not g.bs:continue
  now=lambda k:g.bs.inputs[k].links[0].from_socket if g.bs.inputs[k].is_linked else g.bs.inputs[k].default_value
  col0,rough0=now('Base Color'),now('Roughness');under=g.bs.inputs['Normal'].links[0].from_socket if g.bs.inputs['Normal'].is_linked else None
  xyz=g.node('SeparateXYZ');g.L.new(g.spot,xyz.inputs[0]);x,y=xyz.outputs[0],xyz.outputs[1]
  times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);minus=lambda p,q:g.math('SUBTRACT',p,q);most=lambda p,q:g.math('MAXIMUM',p,q);blend=lambda f,p,q:plus(p,times(f,minus(q,p)))
  # Metres to the nearest strip from the middle and to the nearest ring strip, and which length of strip this is.
  rad=g.math('SQRT',plus(times(x,x),times(y,y)));ang=g.math('ARCTAN2',y,x);u=g.math('DIVIDE',ang,TAU/56);k=g.math('ROUND',u);across=times(g.math('ABSOLUTE',minus(u,k)),times(rad,TAU/56))
  along=None;band=0.;ring=0.
  for ri in HOOPS:
   d=g.math('ABSOLUTE',minus(rad,ri));along=d if along is None else g.math('MINIMUM',along,d);band=plus(band,g.math('GREATER_THAN',rad,ri));ring=plus(ring,g.math('GREATER_THAN',rad,ri-.02))
  field=times(g.math('GREATER_THAN',rad,8.1),g.math('LESS_THAN',rad,HOOPS[-1]+half))
  hoop=g.span(along,half-soft,half+soft,1.,0.,True);spoke=times(g.span(across,half-soft,half+soft,1.,0.,True),field);metal=most(hoop,spoke)
  def luck(p,q,r_):
   v=g.node('CombineXYZ');g.put(v,0,p);g.put(v,1,q);g.put(v,2,r_);w=g.node('TexWhiteNoise',noise_dimensions='3D');g.L.new(v.outputs[0],w.inputs['Vector']);return w.outputs['Value']
  piece=g.math('DIVIDE',plus(times(plus(ang,math.pi),rad),times(ring,1.731)),STOCK);fp=g.math('FRACT',piece);meet=times(g.math('MINIMUM',fp,minus(1.,fp)),STOCK)
  own=blend(hoop,luck(k,band,0.),luck(g.math('FLOOR',piece),ring,1.))
  # Brass: bright where people cross, brown where nobody steps, each length a tone apart.
  path=g.span(g.noise(.45,3.,.6,(11,3,5)),.42,.62,0.,1.,True);brown=times(most(g.span(g.noise(1.7,4.,.6,(13,1,8)),.38,.70,0.,.8,True),times(own,.35)),minus(1.,times(path,.6)))
  brass=g.vec('SCALE',g.mix(brown,BRIGHT,BROWN),scale=times(g.span(own,0.,1.,.9,1.1),g.span(g.noise(260.,2.,.5,(4,9,2)),.3,.7,.9,1.1)))
  # Hair lines: where brass meets stone, where a strip from the middle butts against a ring strip, where two lengths of a ring meet.
  hair=most(most(times(times(g.span(g.math('ABSOLUTE',minus(across,half)),0.,.0007,1.,0.,True),minus(1.,hoop)),field),g.span(g.math('ABSOLUTE',minus(along,half)),0.,.0007,1.,0.,True)),times(hoop,g.span(meet,.0003,.0010,1.,0.,True)))
  col=g.mix(times(hair,.75),g.mix(metal,col0,brass),(.02,.015,.01,1))
  g.set(Base_Color=col,Roughness=plus(blend(metal,rough0,plus(.2,times(brown,.22))),times(hair,.3)),Metallic=times(metal,g.span(brown,0.,1.,1.,.8)),Normal=g.bump(times(hair,-.3),1.,.0012,under=under));skins+=1
 print('DIVIDER STRIPS in the terrazzo under the dome: 56 out from the middle and %d round it (at %s m), brass, %.2f mm wide, flush with the floor, in %d skin; %d faces of the walk\'s bars and rings taken out'%(len(HOOPS),', '.join('%.3f'%r for r in HOOPS),STRIP*1000,skins,gone),flush=True)

def real_toolboard():
 # The board the wrenches hang on at the Tool wall, an arm and a half from a visitor at `toolwall`. The walk hangs
 # each wrench in the air, 8 mm clear of a dark board, with nothing that holds it (plaza.js), and the strip over the
 # board was so strong here (40) that the dark board came out as a pale sheet with grey wrench shapes on it. Here
 # the wrenches hang the way a shop hangs them, on magnetic tool holders screwed to the board, at the same places
 # and the same way up:
 #   holders  three Master Magnetics heavy-duty magnetic tool holders end to end across the board, 24, 18 and 24 in
 #            (AM1PLC and AM4PLC): each 3/4 in high and 1-1/8 in out of the board, 1-5/8 in high with its two
 #            welded mounting tabs, a 1/4 in hole in each, black powder coat with the maker's yellow stripe down
 #            the face. The maker has the holes 16 in apart on the 24 in holder and 14 in on the 18 in
 #   wrenches every wrench is moved 19 to 22 mm out of the board, so the back of its handle lies on the holder
 #   board    the walk's board, 1.68 x .46 m and 12 mm thick, as a painted panel held by six screws in cup washers
 #   lamp     the strip over the board at TOOL_LAMP (6), where it was 40
 # Wear: the powder coat rubbed to the steel on the two rails of each holder where a handle sits, dust on what
 # faces up, grime on the yellow stripe, smoother patches on the paint where fingers reach for a wrench, and fine
 # pale scratches under each wrench, where its ring swings against the board as it comes off.
 # The board is found by its finish and its size, the wrenches by their steel. WITHOUT=toolboard leaves all of it
 # as the walk has it, to compare.
 global TOOL_BOARD
 if 'toolboard' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;Z=np.array((0.,0.,1.))
 def world_of(o):
  me=o.data;k=len(me.vertices);co=np.empty(k*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);return co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3],M
 found=None
 for o in b.data.objects:
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Finish 24282c') or len(o.data.vertices)!=24:continue
  w,_=world_of(o);C=(w.min(0)+w.max(0))/2;_,_,vt=np.linalg.svd(w-C,full_matrices=False);size=[float(2*np.abs((w-C)@v).max()) for v in vt]
  if abs(size[0]-1.68)<.02 and abs(size[1]-.46)<.02 and abs(size[2]-.012)<.004:found=(o,C,vt[2],size)
 sizes=re.search(r'const WRENCHES=(\[\[[\d.,\[\]]+\]\]);',open(base+'/plaza.js').read())
 if not found or not sizes:print('TOOL BOARD not found: the board of the tool wall or its wrenches in plaza.js have changed, so they stay as the walk draws them',flush=True);return
 board,C,n,size=found;n=np.array((n[0],n[1],0.));n/=np.linalg.norm(n)
 if n[:2]@C[:2]<0:n=-n   # into the wall, away from the middle of the Commons
 r=np.cross(n,Z);T=size[2];FACE=C-n*T/2;sizes=json.loads(sizes.group(1))
 # A point by how far it is across the board (to the visitor's right), out of the board's face and up.
 def at(p):
  p=np.asarray(p,float).reshape(-1,3);return FACE+p[:,0:1]*r-p[:,1:2]*n+(p[:,2:3]-C[2])*Z
 DEPTH,HIGH,TABH,TABW,TABT,HOLE=1.125*in_,.75*in_,.875*in_,1.*in_,.125*in_,.25*in_;GAP=.001;PITCH=.102;FIRST=-.765
 # ---- The wrenches come out to the face of the holders.
 moved=0;mids=[]
 for o in b.data.objects:
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Chrome vanadium'):continue
  w,M=world_of(o);a=(w-FACE)@r;e=-((w-FACE)@n);h=w[:,2];near=(np.abs(a)<size[0]/2)&(e>-.01)&(e<.06)&(np.abs(h-C[2])<size[1]/2)
  if not near.any():continue
  idx=np.round((a-FIRST)/PITCH).astype(int)
  for i in np.unique(idx[near]):
   if i<0 or i>=len(sizes):continue
   pick=near&(idx==i);top=h[pick].max();low=h[pick].min();jaw=pick&(h>top-.004-.15*(top-low))
   plane=(e[jaw].max()+e[jaw].min())/2;half=(.3*sizes[i][0]+1.)/2000.;w[pick]-=n*(DEPTH+half+.0002-plane);moved+=1;mids.append((top+low)/2)
  o.data.vertices.foreach_set('co',((w-M[:3,3])@np.linalg.inv(M[:3,:3]).T).astype(np.float32).ravel());o.data.update()
 if moved!=len(sizes):print('TOOL BOARD: %d wrenches found for the %d sizes of plaza.js'%(moved,len(sizes)),flush=True)
 HB=float(np.median(mids)) if mids else C[2]+.025
 # ---- Holders, tabs, screws.
 bins={}
 def solid(skin,P,F):
  # A closed piece: every face is turned to look away from the middle of the piece.
  B=bins.setdefault(skin,dict(V=[],F=[],n=0));mid=P.mean(0)
  for f in F:
   q=P[list(f)];B['F'].append(tuple(B['n']+i for i in (f if np.cross(q[1]-q[0],q[2]-q[0])@(q.mean(0)-mid)>0 else f[::-1])))
  B['V'].append(P);B['n']+=len(P)
 def box(skin,a0,a1,e0,e1,h0,h1):solid(skin,at([(a,e,h) for a in (a0,a1) for e in (e0,e1) for h in (h0,h1)]),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
 def head(skin,a,h,R,e0,e1,R1=None,k=14):
  t=np.arange(k)*2*math.pi/k;R1=R if R1 is None else R1
  solid(skin,at([(a+R*math.cos(q),e0,h+R*math.sin(q)) for q in t]+[(a+R1*math.cos(q),e1,h+R1*math.sin(q)) for q in t]),[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(range(k,2*k))])
 L24,L18=24*in_,18*in_;x=-(2*L24+L18+2*GAP)/2;holders=[];screws=0
 for L,holes in ((L24,16*in_),(L18,14*in_),(L24,16*in_)):
  box('holder',x,x+L,0.,DEPTH,HB-HIGH/2,HB+HIGH/2);holders.append((x,x+L))
  for q in (-1,1):
   c=x+L/2+q*holes/2;box('holder',c-TABW/2,c+TABW/2,0.,TABT,HB+HIGH/2-.002,HB+HIGH/2+TABH);head('screw',c,HB+HIGH/2+TABH/2,.0058,TABT,TABT+.0034,.0046);screws+=1
  x+=L+GAP
 # Six screws in cup washers hold the board.
 for a in (-size[0]/2+.03,0.,size[0]/2-.03):
  for h in (C[2]-size[1]/2+.018,C[2]+size[1]/2-.018):head('screw',a,h,.0062,0.,.002,.004);screws+=1
 # ---- Skins. Each one knows where a point is: across the board, out of its face, how high, and which way the face looks.
 def skin_of(name):m=b.data.materials.new(name);return m,Nodes(m)
 def local(g):
  d=g.node('VectorMath',operation='SUBTRACT');g.L.new(g.spot,d.inputs[0]);d.inputs[1].default_value=tuple(FACE)
  def dot(v,k):
   q=g.node('VectorMath',operation='DOT_PRODUCT');g.L.new(v,q.inputs[0]);q.inputs[1].default_value=tuple(k);return q.outputs['Value']
  up=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],up.inputs[0]);hh=g.node('SeparateXYZ');g.L.new(g.spot,hh.inputs[0])
  return dot(d.outputs[0],r),dot(d.outputs[0],-n),hh.outputs[2],dot(g.where.outputs['Normal'],-n),up.outputs[2]
 def beside(g,a_):
  # How far a point is, across the board, from the middle of the nearest wrench.
  return g.math('MULTIPLY',g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('ADD',g.math('MULTIPLY',g.math('SUBTRACT',a_,FIRST),1/PITCH),.5)),.5)),PITCH)
 DUST=(.33,.30,.25,1)
 holder,g=skin_of('Magnetic tool holder');a_,e_,h_,nf,nu=local(g)
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);minus=lambda p,q:g.math('SUBTRACT',p,q);most=lambda p,q:g.math('MAXIMUM',p,q)
 face=times(g.math('GREATER_THAN',nf,.9),g.math('GREATER_THAN',e_,DEPTH-.001));v=g.math('ABSOLUTE',minus(h_,HB))
 tape=times(face,g.span(v,.0054,.0058,1.,0.,True));groove=times(times(face,minus(1.,tape)),g.span(v,.0060,.0065,1.,0.,True));rail=times(face,minus(1.,most(tape,groove)))
 cloud=g.noise(9.,3.,.6,(2,6,1));fine=g.noise(600.,2.,.5,(4,1,9));patch=g.noise(70.,3.,.6,(8,3,3));grime=g.span(g.noise(26.,4.,.65,(5,9,2)),.42,.72,0.,1.,True)
 near=g.span(plus(beside(g,a_),times(minus(patch,.5),.012)),.004,.013,1.,0.,True)
 worn=times(rail,most(times(near,g.span(patch,.3,.5,.55,1.,True)),g.span(g.noise(160.,2.,.5,(1,1,5)),.70,.76,0.,.8,True)))
 dust=times(g.span(nu,.5,.95,0.,1.,True),g.span(g.noise(12.,3.,.6,(7,7,1)),.25,.7,.45,1.,True))
 col=g.vec('SCALE',(.0105,.0105,.0115),scale=times(g.span(cloud,.3,.7,.85,1.15),g.span(fine,.3,.7,.9,1.1)))
 yellow=g.vec('SCALE',(.66,.45,.03),scale=g.span(cloud,.3,.7,.9,1.08));yellow=g.mix(times(grime,.55),yellow,(.17,.12,.035,1));yellow=g.mix(times(near,.3),yellow,(.10,.08,.04,1))
 col=g.mix(tape,col,yellow);col=g.mix(groove,col,(.004,.004,.004,1));col=g.mix(worn,col,g.vec('SCALE',(.46,.46,.47),scale=g.span(patch,.3,.7,.8,1.1)));col=g.mix(times(dust,.55),col,DUST)
 rough=plus(plus(g.span(cloud,.3,.7,.36,.48),times(dust,.4)),times(tape,.06));rough=minus(rough,times(worn,.1))
 edge=g.node('Bevel',samples=2);edge.inputs[0].default_value=.0012
 g.set(Base_Color=col,Roughness=rough,Metallic=worn,Normal=g.bump(minus(minus(times(fine,.25),times(groove,1.5)),times(worn,.3)),.35,.0004,under=edge.outputs[0]))
 zinc,g=skin_of('Tool board screws');cloud=g.noise(90.,3.,.6,(3,3,8));g.set(Base_Color=g.vec('SCALE',(.50,.50,.51),scale=g.span(cloud,.3,.7,.8,1.12)),Metallic=1.,Roughness=g.span(cloud,.3,.7,.30,.46))
 edge=g.node('Bevel',samples=2);edge.inputs[0].default_value=.0008;g.set(Normal=edge.outputs[0])
 paint,g=skin_of('Tool board');a_,e_,h_,nf,nu=local(g)
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);minus=lambda p,q:g.math('SUBTRACT',p,q)
 cloud=g.noise(2.2,4.,.6,(3,1,8));fine=g.noise(240.,2.,.5,(5,5,2));roll=g.noise(900.,2.,.5,(1,7,3))
 reach=g.span(g.math('ABSOLUTE',minus(h_,HB)),.02,.12,1.,0.,True);smudge=times(reach,g.span(g.noise(15.,3.,.6,(8,2,2)),.48,.68,0.,1.,True))
 lines=g.node('CombineXYZ');g.put(lines,0,times(a_,700.));g.put(lines,1,times(h_,22.));g.put(lines,2,times(a_,3.))
 st=g.node('TexNoise');g.put(st,'Scale',1.);g.put(st,'Detail',2.);g.put(st,'Roughness',.5);g.L.new(lines.outputs[0],st.inputs['Vector'])
 swing=times(times(g.span(beside(g,a_),.004,.024,1.,0.,True),g.span(minus(HB,h_),.02,.05,0.,1.,True)),g.span(minus(HB,h_),.10,.16,1.,0.,True))
 scratch=times(times(g.span(st.outputs[0],.62,.69,0.,1.,True),swing),g.span(g.noise(31.,2.,.5,(2,4,4)),.4,.6,0.,1.,True))
 col=g.vec('SCALE',(.028,.034,.040),scale=times(g.span(cloud,.3,.7,.9,1.1),g.span(fine,.3,.7,.95,1.05)));col=g.mix(times(scratch,.4),col,(.17,.17,.17,1));col=g.mix(times(smudge,.2),col,(.016,.019,.022,1))
 edge=g.node('Bevel',samples=2);edge.inputs[0].default_value=.002
 g.set(Base_Color=col,Roughness=plus(minus(g.span(cloud,.3,.7,.74,.84),times(smudge,.24)),times(scratch,.1)),Metallic=0.,Normal=g.bump(minus(times(roll,.3),times(scratch,.6)),.25,.0003,under=edge.outputs[0]))
 board.data.materials[0]=paint
 skins=dict(holder=holder,screw=zinc);faces=0
 for name,B in bins.items():
  me=b.data.meshes.new('Tool board '+name);me.from_pydata(np.concatenate(B['V']).tolist(),[],B['F']);me.update();stand(me,skins[name],None,'Tool board '+name);faces+=len(B['F'])
 # ---- The strip over the board, as bright as an LED strip is beside daylight.
 lamp=env('TOOL_LAMP',6.)
 for m in b.data.materials:
  if m.name.startswith('LED warm tools') and m.use_nodes:
   bs=next((q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'),None)
   if bs:bs.inputs['Emission Strength'].default_value=lamp
 TOOL_BOARD=dict(FACE=FACE,r=r,n=n,C=C,size=size,HB=HB,FIRST=FIRST,PITCH=PITCH,sizes=sizes)
 print('TOOL BOARD: %d wrenches out to the face of %d holders (%.1f, %.1f and %.1f cm long, %.1f mm high, %.1f mm out of the board, tabs to %.1f mm), their middle %.3f m up; %d screws; the lamp at %.1f; %d faces'%(moved,len(holders),L24*100,L18*100,L24*100,HIGH*1000,DEPTH*1000,(HIGH+TABH)*1000,HB,screws,lamp,faces),flush=True)

def real_toollamp():
 # The lamp over the board of the tool wall, in the first look of a visitor at `toolwall`, an arm and a half off and
 # a hand above the eye. The walk has a steel plate 3 cm thick that hangs in the air, 2.4 cm clear of the wall, with a
 # box of light 5 cm wide under it (plaza.js): in the picture a dark bar with a bare white line. Here it is the lamp
 # a shop builds over a tool board, at the same place and with the same front:
 #   hood     one sheet of 14 gauge steel (.0747 in) folded twice: a flange 40 mm high that lies on the wall and is
 #            screwed to it, a top that comes 184 mm out of the wall, and a front lip 30 mm high, which is the walk's
 #            front edge. The lip hangs lower than the light, so a visitor sees the lit board and not the lamp
 #   light    a KLUS PDS4-ALU channel under the top, behind the lip, where the walk's box of light hangs: an
 #            aluminium extrusion .63 in wide and .5 in high, cut to the length of the walk's box from 2 m stock, a
 #            frosted cover that looks down, an end cap at each end, five steel mounting brackets, and a cable from
 #            one end back into the wall
 # The cover is a quarter as wide as the walk's box of light, so it is that much brighter: 4.8 times, which is .865
 # of what the box sent out, since all of it goes down now and the board is to be lit as it was (TOOL_LENS sets
 # another number). Wear on the hood: powder coat with a fine orange peel, a sheet that is not dead flat, finger
 # marks on the lip where hands reach under it for a wrench, a few nicks down to the steel along its lower edge,
 # dust on the top. The plate is found by its finish and its size, the box of light by its name. WITHOUT=toollamp
 # leaves both as the walk has them, to compare.
 if 'toollamp' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;Z=np.array((0.,0.,1.))
 def world_of(o):
  me=o.data;k=len(me.vertices);co=np.empty(k*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);return co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 def measure(o):
  w=world_of(o);C=(w.min(0)+w.max(0))/2;_,_,vt=np.linalg.svd(w-C,full_matrices=False);return C,vt,[float(2*np.abs((w-C)@v).max()) for v in vt]
 glow=plate=None
 for o in b.data.objects:
  if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('LED warm tools') and len(o.data.vertices)==24:glow=(o,)+tuple(measure(o))
 if glow and abs(glow[3][0]-1.66)<.02 and abs(glow[3][1]-.05)<.005 and abs(glow[3][2]-.008)<.002:
  lamp,CG,vg,sg=glow;n=np.array((vg[1][0],vg[1][1],0.));n/=np.linalg.norm(n)
  if n[:2]@CG[:2]<0:n=-n   # into the wall, away from the middle of the Commons
  r=np.cross(n,Z);PC=CG+Z*.017+n*.014   # the plate lies 17 mm higher and 14 mm nearer the wall than its box of light
  # The walk's steel is one mesh: the plate is the 24 corners of it that lie in the plate's place.
  for o in b.data.objects:
   if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Finish 0d1116'):continue
   w=world_of(o)-PC;ok=(np.abs(w@r)<.874)&(np.abs(w@n)<.084)&(np.abs(w[:,2])<.019)
   if ok.sum()!=24:continue
   faces=[f.index for f in o.data.polygons if all(ok[v] for v in f.vertices)];q=w[ok];ext=[(float((q@k).min()),float((q@k).max())) for k in (r,n,Z)]
   size=[hi-lo for lo,hi in ext]
   if faces and abs(size[0]-1.74)<.02 and abs(size[1]-.16)<.01 and abs(size[2]-.03)<.004:plate=(o,faces,PC+sum(k*(lo+hi)/2 for k,(lo,hi) in zip((r,n,Z),ext)),size)
 if not plate:print('TOOL LAMP not found: the plate over the tool board or its box of light in plaza.js have changed, so they stay as the walk draws them',flush=True);return
 old,gone,C,size=plate;TOP=C[2]+size[2]/2;LIP=size[2];A=size[0]/2
 # The wall behind: the walk leaves 2.4 cm of air between it and the plate. A ray from under the plate finds it.
 gap=.024
 try:
  b.context.view_layer.update();hit=s.ray_cast(b.context.view_layer.depsgraph,tuple(C+n*(size[1]/2-.001)-Z*(LIP/2+.006)),tuple(n),distance=.2)
  if hit[0] and abs((np.array(hit[1])-C)@n-size[1]/2-gap)<.03:gap=float((np.array(hit[1])-C)@n-size[1]/2)
 except Exception as why:print('TOOL LAMP: the wall was not measured (%s), so it is taken 2.4 cm behind the plate'%why,flush=True)
 WALL=C+n*(size[1]/2+gap);D=size[1]+gap
 # A point by how far it is along the wall (to the visitor's right), out of the wall and up.
 def at(p):
  p=np.asarray(p,float).reshape(-1,3);return WALL+p[:,0:1]*r-p[:,1:2]*n+(p[:,2:3]-C[2])*Z
 bins={}
 def solid(skin,P,F):
  # A closed piece that bulges nowhere inward: every face is turned to look away from its middle.
  B=bins.setdefault(skin,dict(V=[],F=[],n=0));mid=P.mean(0)
  for f in F:
   q=P[list(f)];B['F'].append(tuple(B['n']+i for i in (f if np.cross(q[1]-q[0],q[2]-q[0])@(q.mean(0)-mid)>0 else f[::-1])))
  B['V'].append(P);B['n']+=len(P)
 def box(skin,a0,a1,e0,e1,h0,h1):solid(skin,at([(a,e,h) for a in (a0,a1) for e in (e0,e1) for h in (h0,h1)]),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
 def prism(skin,a0,a1,outline):
  k=len(outline);solid(skin,at([(a,e,h) for a in (a0,a1) for e,h in outline]),[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)])
 def head(skin,a,h,R,e0,e1,R1=None,k=14):
  t=np.arange(k)*2*math.pi/k;R1=R if R1 is None else R1
  solid(skin,at([(a+R*math.cos(q),e0,h+R*math.sin(q)) for q in t]+[(a+R1*math.cos(q),e1,h+R1*math.sin(q)) for q in t]),[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(range(k,2*k))])
 # ---- The hood: flange, bend, top, bend, lip. A bend in 14 gauge has about the sheet's thickness as its inner radius.
 T=.0747*in_;RO=2*T;FLANGE=.040;BOT=TOP-LIP
 box('hood',-A,A,0.,T,TOP-FLANGE,TOP-RO);box('hood',-A,A,RO,D-RO,TOP-T,TOP);box('hood',-A,A,D-T,D,BOT,TOP-RO)
 for ce,q0 in ((RO,math.pi/2),(D-RO,0.)):
  for i in range(5):
   t0=q0+i*math.pi/10;t1=t0+math.pi/10
   prism('hood',-A,A,[(ce+R*math.cos(t),TOP-RO+R*math.sin(t)) for R,t in ((RO,t0),(RO,t1),(RO-T,t1),(RO-T,t0))])
 screws=[q*A*k for q in (-1,1) for k in (.28,.84)]
 for a in screws:head('screw',a,TOP-.023,.0048,T,T+.0032,.0036)
 # ---- The channel under the top, where the walk's box of light hangs.
 L=sg[0];EC=float((WALL-CG)@n);CW,CH,BR,CAP=.63*in_,.5*in_,.001,.002
 ctop=TOP-T-BR;cbot=ctop-CH;LW=.012
 box('channel',-L/2+CAP,L/2-CAP,EC-CW/2,EC+CW/2,cbot,ctop);box('lens',-L/2+CAP,L/2-CAP,EC-LW/2,EC+LW/2,cbot-.0006,cbot+.0006)
 for q in (-1,1):box('cap',q*L/2-(CAP if q>0 else 0.),q*L/2+(CAP if q<0 else 0.),EC-CW/2-.0003,EC+CW/2+.0003,cbot-.0003,ctop)
 clips=[L*k for k in (-.43,-.215,0.,.215,.43)]
 for a in clips:
  box('clip',a-.006,a+.006,EC-CW/2-.0012,EC+CW/2+.0012,ctop,ctop+BR)
  for q in (-1,1):box('clip',a-.006,a+.006,EC+q*(CW/2+.0006)-.0006,EC+q*(CW/2+.0006)+.0006,ctop-.0045,ctop)
 box('cable',-L/2-.0050,-L/2-.0018,.003,EC,cbot+.0045,cbot+.0077);box('cable',-L/2-.0075,-L/2+.0007,0.,.004,cbot+.002,cbot+.0102)
 # ---- Skins.
 def skin_of(name):m=b.data.materials.new(name);return m,Nodes(m)
 hood,g=skin_of('Tool lamp hood')
 d=g.node('VectorMath',operation='SUBTRACT');g.L.new(g.spot,d.inputs[0]);d.inputs[1].default_value=tuple(WALL)
 def dot(v,k):
  q=g.node('VectorMath',operation='DOT_PRODUCT');g.L.new(v,q.inputs[0]);q.inputs[1].default_value=tuple(k);return q.outputs['Value']
 up=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],up.inputs[0]);hh=g.node('SeparateXYZ');g.L.new(g.spot,hh.inputs[0])
 a_,h_,nf,nu=dot(d.outputs[0],r),hh.outputs[2],dot(g.where.outputs['Normal'],-n),up.outputs[2]
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);minus=lambda p,q:g.math('SUBTRACT',p,q)
 cloud=g.noise(2.6,4.,.6,(4,2,9));fine=g.noise(260.,2.,.5,(6,3,1));peel=g.noise(1500.,2.,.5,(2,8,5));wave=g.noise(4.5,2.,.5,(1,6,2))
 front=g.span(nf,.5,.8,0.,1.,True);above=minus(h_,BOT)
 smudge=times(front,times(g.span(above,.003,.028,1.,.25,True),g.span(g.noise(14.,3.,.6,(9,1,4)),.50,.70,0.,1.,True)))
 nick=times(times(g.span(above,.0005,.0035,1.,0.,True),g.span(nu,-.2,.4,1.,0.,True)),g.span(g.noise(230.,2.,.5,(3,3,7)),.70,.75,0.,1.,True))
 dust=times(g.span(nu,.5,.95,0.,1.,True),g.span(g.noise(11.,3.,.6,(7,5,2)),.25,.7,.5,1.,True))
 col=g.vec('SCALE',(.0058,.0070,.0092),scale=times(g.span(cloud,.3,.7,.88,1.12),g.span(fine,.3,.7,.95,1.05)))
 col=g.mix(times(smudge,.22),col,(.013,.013,.013,1));col=g.mix(nick,col,(.36,.36,.37,1));col=g.mix(times(dust,.6),col,(.33,.30,.25,1))
 rough=plus(minus(g.span(cloud,.3,.7,.38,.48),times(smudge,.14)),times(dust,.38))
 edge=g.node('Bevel',samples=2);edge.inputs[0].default_value=.0005
 g.set(Base_Color=col,Roughness=rough,Metallic=nick,Normal=g.bump(minus(plus(times(peel,.1),times(wave,1.5)),times(nick,.6)),.3,.0004,under=edge.outputs[0]))
 def plain(name,colour,rough,metal):
  m,g=skin_of(name);g.set(Base_Color=colour,Roughness=rough,Metallic=metal);return m
 skins=dict(hood=hood,lens=lamp.data.materials[0],screw=b.data.materials.get('Tool board screws') or plain('Tool lamp screws',(.50,.50,.51,1.),.38,1.),
  channel=plain('Tool lamp channel',(.78,.79,.80,1.),.34,1.),cap=plain('Tool lamp end cap',(.30,.30,.31,1.),.5,0.),clip=plain('Tool lamp bracket',(.62,.62,.63,1.),.3,1.),cable=plain('Tool lamp cable',(.012,.012,.012,1.),.5,0.))
 # ---- As much light as the walk's box gave: what of it looked out, over what of the cover looks out.
 bs=next((q for q in skins['lens'].node_tree.nodes if q.type=='BSDF_PRINCIPLED'),None) if skins['lens'].use_nodes else None
 was=L*sg[1]+2*L*sg[2]+2*sg[1]*sg[2];now=(L-2*CAP)*LW;share=env('TOOL_LENS',.865*was/now)
 if bs:bs.inputs['Emission Strength'].default_value*=share
 faces=0
 for name,B in bins.items():
  me=b.data.meshes.new('Tool lamp '+name);me.from_pydata(np.concatenate(B['V']).tolist(),[],B['F']);me.update();stand(me,skins[name],None,'Tool lamp '+name);faces+=len(B['F'])
 bm=bmesh.new();bm.from_mesh(old.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in gone],context='FACES');bm.to_mesh(old.data);bm.free();b.data.objects.remove(lamp,do_unlink=True)
 print('TOOL LAMP: a hood of %.1f mm sheet %.2f m long, %.1f cm out of the wall (%.1f cm of air closed), lip %.0f mm, flange %.0f mm with %d screws; the channel %.1f x %.1f mm and %.2f m long, %.1f cm out of the wall, its cover at %.3f m, %d brackets; the light at %.1f (%.2f times the box); %d faces'%(T*1000,2*A,D*100,gap*100,LIP*1000,FLANGE*1000,len(screws),CW*1000,CH*1000,L,EC*100,cbot,len(clips),bs.inputs['Emission Strength'].default_value if bs else 0.,share,faces),flush=True)

def real_toolbench():
 # The bench under the board of wrenches at the Tool wall: the nearest built thing to a visitor at `toolwall`, a metre
 # in front of the feet and below the hand. The walk lays one box of walnut 2.2 m long, 50 cm deep and 6 cm thick on
 # two steel slabs 5 cm thick, which run 2 cm up into the wood and 5 cm back into the plinth of the wall (plaza.js).
 # Here it is a bench as a maker builds one (Factory Furniture, TORD Bench, 2300 x 400 x 450 mm: "Slats manufactured
 # from FSC® certified hardwood", "Bolted onto 2 no. bases", "all welded fabrication", "4 off M10 x 160mm resin stud
 # anchors" under cap nuts, two to a base; Streetlife, Rough&Ready Crosswise Benches: "Standard seating depths are
 # ca.40, 50 or 60 cm"), at the walk's place, length, depth, height and thickness:
 #   planks   five of the walk's walnut, 95 mm wide and the walk's 60 mm thick, with 1/4 in of air between two so rain
 #            runs off, each a hair higher or lower than the next and its ends not quite in line, the grain along
 #            every plank and a figure of its own in each, the top edges eased to 3/16 in, end grain darker
 #   bases    the walk's two, each welded from 50 x 50 mm box section: a bearer under all five planks, a post at the
 #            front and one at the back, which stands clear of the plinth of the wall, on a sole plate 60 x 8 mm that
 #            two M10 studs under cap nuts hold to the floor, 160 mm apart (the maker's 160 mm)
 #   tie      a flat bar 50 x 8 mm under the middle of the planks, so they carry a sitter together
 # Wear: the oil rubbed thin and the wood paler and smoother where people sit and along the front edge, grime beside
 # every gap, dust and grit along the back, by the wall; on the steel dust on what faces up, pale scuffs low on the
 # posts and chips to the metal on the edges of the sole plates. None of the makers' sheets gives the section of a
 # plank, the gap, a steel section, the size of a sole plate or of a cap nut, so those are this lane's.
 # The top and the legs are found by their finish and their place: 1.12 m beyond the middle of the station, which
 # lies .12 m beyond the eye of the stop. WITHOUT=toolbench leaves them as the walk has them, to compare.
 if 'toolbench' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;TAU=2*math.pi;Z=np.array((0.,0.,1.))
 def world(o):
  me=o.data;k=len(me.vertices);co=np.empty(k*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);return co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 E,A=(np.array(STOPS['toolwall'][k],float) for k in ('eye','ahead'));n=np.array((A[0]-E[0],-(A[2]-E[2]),0.));n/=np.linalg.norm(n);r=np.cross(n,Z);C=np.array((E[0],-E[2],0.))+n*1.24
 def part(prefix,test,count):
  # The faces of one finish whose corners all lie in a place, if as many corners lie there as the walk puts there.
  for o in b.data.objects:
   if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith(prefix):continue
   w=world(o)-C;ok=test(w@r,-(w@n),w[:,2])
   if ok.sum()==count:return o,[p.index for p in o.data.polygons if all(ok[v] for v in p.vertices)],w[ok]
  return None
 wood=part('Walnut',lambda u,d,z:(np.abs(u)<1.12)&(np.abs(d)<.27)&(z>.38)&(z<.52),24)
 legs=part('Finish 0d1116',lambda u,d,z:(np.abs(np.abs(u)-.98)<.035)&(np.abs(d)<.24)&(z>-.03)&(z<.47),48)
 size=[float(np.ptp(wood[2]@k)) for k in (r,n,Z)] if wood else None
 if not wood or not legs or abs(size[0]-2.2)>.02 or abs(size[1]-.5)>.02 or abs(size[2]-.06)>.006:
  print('TOOL BENCH not found: the bench under the tool board in plaza.js has changed (top %s, legs %s, size %s), so it stays as the walk draws it'%(bool(wood),bool(legs),size),flush=True);return
 q=wood[2];L,DEPTH,T=size;ql=legs[2];SB=float(np.abs(ql@r).mean());LD1=float((-(ql@n)).max())
 # The floor in front of each base, and the face of the plinth at the foot of the wall behind the bench.
 b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get();FL=[]
 for sg in (-1,1):
  for d_ in (.30,.36):
   p=C+r*sg*SB-n*d_;hit,loc,*_=s.ray_cast(dep,Vector((p[0],p[1],.3)),Vector((0,0,-1)))
   if hit and -.05<loc.z<.08:FL.append(float(loc.z))
 FLOOR=float(np.median(FL)) if FL else float(ql[:,2].min());C0=np.array((C[0],C[1],FLOOR));TOP=float(q[:,2].max())-FLOOR;UNDER=TOP-T
 hit,loc,*_=s.ray_cast(dep,Vector(C0+Z*.07),Vector(n),distance=.6);BACK=-float((np.array(loc)-C0)@n) if hit else -DEPTH/2-.01
 N=5;PW=.095;GAP=(DEPTH-N*PW)/(N-1);W=.05;BT=.008;SW=.06;UT=UNDER-.0007;B0=max(BACK+.006,-DEPTH/2+.02);MID=(B0+W+LD1-W)/2;rnd=np.random.default_rng(23)
 at=lambda p:(lambda p:C0+p[:,0:1]*r-p[:,1:2]*n+p[:,2:3]*Z)(np.asarray(p,float).reshape(-1,3))
 # ---- The planks: corners face by face, where each lies in the scan of the wood, and a number of its own for each plank.
 BV,BUV,BP=[],[],[];quads=((4,5,6,7),(0,3,2,1),(1,2,6,5),(0,4,7,3),(0,1,5,4),(3,7,6,2))
 for k in range(N):
  d0=-DEPTH/2+k*(PW+GAP);d1=d0+PW;e0=-L/2+rnd.uniform(-.0015,.0015);e1=L/2+rnd.uniform(-.0015,.0015);dz=rnd.uniform(-.0006,.0006)
  P=np.array([(u,d,z_) for z_ in (UNDER+dz,TOP+dz) for u,d in ((e0,d0),(e0,d1),(e1,d1),(e1,d0))]);mid=P.mean(0);o1,o2,tag=rnd.uniform(0,7.31),rnd.uniform(0,3.77),rnd.uniform()
  for fi,fq in enumerate(quads):
   f4=P[list(fq)]
   if np.cross(f4[1]-f4[0],f4[2]-f4[0])@(f4.mean(0)-mid)<0:f4=f4[::-1]
   uv=f4[:,(0,1)] if fi<2 else f4[:,(0,2)] if fi<4 else f4[:,(2,1)]
   BV.append(at(f4));BUV.append(uv/.8+(o1,o2));BP.append(tag)
 # ---- Bases, tie and anchors.
 bins={}
 def solid(skin,P,F):
  # A closed piece that bulges nowhere inward: every face is turned to look away from its middle.
  B=bins.setdefault(skin,dict(V=[],F=[],n=0));mid=P.mean(0)
  for f_ in F:
   f4=P[list(f_)];B['F'].append(tuple(B['n']+i for i in (f_ if np.cross(f4[1]-f4[0],f4[2]-f4[0])@(f4.mean(0)-mid)>0 else f_[::-1])))
  B['V'].append(P);B['n']+=len(P)
 def box(skin,u0,u1,t0,t1,z0,z1):solid(skin,at([(u,t,z_) for u in (u0,u1) for t in (t0,t1) for z_ in (z0,z1)]),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
 def turned(skin,u,t,prof,k=16,turn=0.):
  # A piece turned on a lathe that stands on the sole plate: rings of a section (radius, height), closed at both ends.
  a=turn+np.arange(k)*TAU/k;m=len(prof);P=at([(u+R*math.cos(x),t+R*math.sin(x),z_) for R,z_ in prof for x in a])
  solid(skin,P,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(m-1) for j in range(k)]+[tuple(range(k)),tuple(range((m-1)*k,m*k))])
 anchors=0
 for sg in (-1,1):
  u=sg*SB;box('frame',u-W/2,u+W/2,-DEPTH/2+.015,LD1,UT-W,UT);box('frame',u-W/2,u+W/2,LD1-W,LD1,BT,UT-W);box('frame',u-W/2,u+W/2,B0,B0+W,BT,UT-W);box('frame',u-SW/2,u+SW/2,B0-.004,LD1+.006,0.,BT)
  for t in (MID-.08,MID+.08):
   turned('anchor',u,t,[(.0105,BT),(.0105,BT+.002)],18);turned('anchor',u,t,[(.0098,BT+.002),(.0098,BT+.010)],6,rnd.uniform(0,1))
   turned('anchor',u,t,[(.0080,BT+.010),(.0078,BT+.0135),(.0066,BT+.0165),(.0042,BT+.019),(.0012,BT+.020)],14);anchors+=1
 box('frame',-W/2,W/2,-DEPTH/2+.015,LD1,UT-.008,UT)
 # ---- Skins. Each knows how far a point is along the bench, out of the wall and above the floor, and which way its face looks.
 times=lambda p,v:g.math('MULTIPLY',p,v);plus=lambda p,v:g.math('ADD',p,v);minus=lambda p,v:g.math('SUBTRACT',p,v);most=lambda p,v:g.math('MAXIMUM',p,v);least=lambda p,v:g.math('MINIMUM',p,v)
 def frame_():
  def dot(v,k):
   d_=g.node('VectorMath',operation='DOT_PRODUCT');g.put(d_,0,v);d_.inputs[1].default_value=tuple(float(x) for x in k);return d_.outputs['Value']
  rel=g.vec('SUBTRACT',g.spot,tuple(float(x) for x in C0));face=g.where.outputs['Normal'];return dot(rel,r),dot(rel,-n),dot(rel,Z),dot(face,Z),dot(face,r)
 DUST=(.33,.30,.25,1)
 walnut=wood[0].data.materials[0].copy();walnut.name='Tool wall bench walnut';g=Nodes(walnut);al,out,z,nz,ns=frame_();col=g.colour();rough_=g.bs.inputs['Roughness'];rough=rough_.links[0].from_socket if rough_.is_linked else rough_.default_value
 top=g.span(nz,.85,.97,0.,1.,True);f_=g.math('FRACT',g.math('DIVIDE',plus(out,DEPTH/2+GAP/2),PW+GAP));near=times(least(f_,minus(1.,f_)),PW+GAP)
 grime=times(times(g.span(plus(near,times(minus(g.noise(40.,3.,.6,(3,8,1)),.5),.006)),GAP/2+.0005,GAP/2+.011,1.,0.,True),top),g.span(out,DEPTH/2-.03,DEPTH/2-.012,1.,0.,True))
 sat=times(times(g.span(out,-DEPTH/2+.10,-DEPTH/2+.22,0.,1.,True),g.span(g.noise(.9,3.,.6,(4,7,2)),.36,.62,.15,1.,True)),g.span(g.noise(14.,3.,.6,(6,2,5)),.25,.7,.55,1.,True))
 lip=times(g.span(out,DEPTH/2-.045,DEPTH/2-.004,0.,1.,True),g.span(g.noise(3.1,3.,.6,(8,1,6)),.3,.62,.35,1.,True));worn=times(most(times(sat,.6),lip),top)
 inner=times(times(g.span(plus(out,times(minus(g.noise(7.,3.,.6,(2,2,9)),.5),.08)),-DEPTH/2,-DEPTH/2+.09,1.,0.,True),g.span(g.noise(31.,3.,.65,(5,3,3)),.35,.7,.3,1.,True)),top)
 end=g.span(g.math('ABSOLUTE',ns),.6,.85,0.,1.,True);rings=g.span(g.noise(260.,2.,.5,(7,7,1)),.3,.7,.42,.72)
 if isinstance(col,tuple):col=g.vec('SCALE',col[:3],scale=1.)
 # The figure of the wood from an arm and a half off: streaks a finger wide and bands a hand wide that run along each plank, its own in every one.
 uv=g.node('UVMap');uv.uv_map='Grain';su=g.node('SeparateXYZ');g.L.new(uv.outputs[0],su.inputs[0]);who=g.node('Attribute',attribute_name='Piece').outputs['Fac']
 def streaks(along,across,shift):
  v=g.node('CombineXYZ');g.put(v,0,times(su.outputs[0],along));g.put(v,1,times(su.outputs[1],across));g.put(v,2,plus(times(who,37.),shift));w=g.node('TexNoise');g.put(w,'Scale',1.);g.put(w,'Detail',3.);g.put(w,'Roughness',.55);g.L.new(v.outputs[0],w.inputs['Vector']);return w.outputs[0]
 col=g.vec('SCALE',col,scale=times(g.span(streaks(1.,48.,0.),.3,.7,.80,1.20),times(g.span(streaks(.5,14.,5.),.3,.7,.88,1.12),g.span(who,0.,1.,.90,1.10))))
 c2=g.mix(times(worn,.34),col,(.30,.215,.145,1));c2=g.mix(times(grime,.5),c2,(.028,.021,.016,1));c2=g.mix(times(inner,.2),c2,DUST);c2=g.mix(end,c2,g.vec('SCALE',col,scale=rings))
 r2=plus(minus(plus(rough,plus(times(inner,.12),times(end,.16))),times(worn,.13)),times(grime,.08));edge=g.node('Bevel',samples=4);edge.inputs[0].default_value=.1875*in_
 g.set(Base_Color=c2,Roughness=r2)
 if g.bs.inputs['Normal'].is_linked and 'Normal' in g.bs.inputs['Normal'].links[0].from_node.inputs:g.L.new(edge.outputs[0],g.bs.inputs['Normal'].links[0].from_node.inputs['Normal'])
 else:g.set(Normal=edge.outputs[0])
 def skin_of(name):m=b.data.materials.new(name);return m,Nodes(m)
 paint=(.0194,.0284,.0331);old=legs[0].data.materials[0];bs=next((x for x in old.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None) if old.use_nodes else None
 if bs and not bs.inputs['Base Color'].is_linked:paint=tuple(bs.inputs['Base Color'].default_value)[:3]
 steel,g=skin_of('Tool wall bench steel');al,out,z,nz,ns=frame_();cloud=g.noise(3.,4.,.6,(5,2,8));fine=g.noise(900.,2.,.5,(3,6,1));h=z
 dust=times(g.span(nz,.5,.95,0.,1.,True),g.span(g.noise(11.,3.,.6,(7,5,2)),.25,.7,.5,1.,True));scuff=times(times(g.span(h,.012,.13,1.,0.,True),g.span(h,.009,.012,0.,1.,True)),g.span(g.noise(38.,3.,.6,(1,9,4)),.55,.70,0.,1.,True))
 chip=times(g.span(h,.006,.0085,0.,1.,True),times(g.span(h,.0085,.011,1.,0.,True),g.span(g.noise(210.,2.,.5,(8,8,3)),.65,.71,0.,1.,True)))
 col=g.vec('SCALE',paint,scale=times(g.span(cloud,.3,.7,.88,1.12),g.span(fine,.3,.7,.95,1.05)));col=g.mix(times(scuff,.3),col,(.12,.12,.12,1));col=g.mix(chip,col,(.30,.29,.28,1));col=g.mix(times(dust,.26),col,DUST)
 edge=g.node('Bevel',samples=2);edge.inputs[0].default_value=.003
 g.set(Base_Color=col,Roughness=plus(g.span(cloud,.3,.7,.38,.48),times(dust,.3)),Metallic=chip,Normal=g.bump(minus(times(fine,.1),times(chip,.5)),.3,.0004,under=edge.outputs[0]))
 zinc=b.data.materials.get('Tool board screws')
 if not zinc:
  zinc,g=skin_of('Tool wall bench anchors');cloud=g.noise(90.,3.,.6,(3,3,8));g.set(Base_Color=g.vec('SCALE',(.50,.50,.51),scale=g.span(cloud,.3,.7,.8,1.12)),Metallic=1.,Roughness=g.span(cloud,.3,.7,.30,.46))
 # ---- The walk's box and slabs go, the bench comes.
 gone=0
 for o,faces,_ in (wood,legs):
  bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in faces],context='FACES');bm.to_mesh(o.data);bm.free();gone+=len(faces)
 V=np.concatenate(BV);me=mesh_of('Tool wall bench planks',V,np.arange(len(V)).reshape(-1,4),np.concatenate(BUV));me.uv_layers[0].name='Grain';me.attributes.new('Piece','FLOAT','FACE').data.foreach_set('value',np.asarray(BP,np.float32));stand(me,walnut,None,'Tool wall bench planks');made=len(BV)
 skins=dict(frame=steel,anchor=zinc)
 for name,B in bins.items():
  me=b.data.meshes.new('Tool wall bench '+name);me.from_pydata(np.concatenate(B['V']).tolist(),[],B['F']);me.update();stand(me,skins[name],None,'Tool wall bench '+name);made+=len(B['F'])
 print('TOOL BENCH under the tool board: %d planks of walnut %.0f x %.0f mm and %.2f m long with %.2f mm between two, the seat %.0f mm above the floor (the floor %.0f mm up); two bases of %.0f mm box section %.2f m apart, the back post %.0f mm in front of the plinth (its face %.0f mm behind the middle of the bench), on sole plates of %.0f x %.0f mm with %d anchors %.0f mm apart; %d faces for %d taken out'%(N,PW*1000,T*1000,L,GAP*1000,TOP*1000,FLOOR*1000,W*1000,2*SB,(B0-BACK)*1000,-BACK*1000,SW*1000,BT*1000,anchors,160,made,gone),flush=True)

TOOL_BOARD=None   # the board of the tool wall as real_toolboard found it, its wrenches and where they hang: real_toollabels reads it
def real_toollabels():
 # The size under each wrench at the Tool wall, an arm and a half from a visitor at `toolwall`. The walk letters each
 # size in the air 2 mm in front of the board, in white that gives light of its own (plaza.js, the shared sheet of
 # signs), so the sizes glowed in the shade of the lamp like figures on a screen. Here each size is a printed label,
 # the kind a shop prints on its label printer and sticks under the tool by hand:
 #   tape    Brother P-touch laminated tape, black on white, 24 mm (0.94 in) wide (TZe-251), cut square
 #   print   the walk's own sizes (WRENCHES in plaza.js), one to a label, in black, the label as long as its figures
 #   by hand each label a hair off the line, up to a degree and a bit out of level, a millimetre or two up, down or aside
 # Wear: the laminate shines and catches the lamp, less where fingers have dulled it; a little grey from the shop
 # on the white, more on some labels than on others. The walk's figures are found on the board by their finish
 # (Sign) and their place. WITHOUT=toollabels leaves them as the walk letters them, to compare.
 if 'toollabels' in os.getenv('WITHOUT',''):return
 T_=TOOL_BOARD;font=next((f for f in ('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(f)),None)
 if not T_ or not font:print('TOOL LABELS not made: %s, so the sizes stay as the walk letters them'%('the board of the tool wall was not found' if not T_ else 'no bold sans-serif face is installed'),flush=True);return
 from PIL import Image, ImageDraw, ImageFont
 FACE,r,n,C,size,HB,FIRST,PITCH,sizes=(T_[k] for k in ('FACE','r','n','C','size','HB','FIRST','PITCH','sizes'));Z=np.array((0.,0.,1.))
 def world_of(o):
  me=o.data;k=len(me.vertices);co=np.empty(k*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);return co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 # ---- The walk's figures under the wrenches: four corners to a size, on the board, under the longest wrench.
 found=[]
 for o in b.data.objects:
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Sign'):continue
  w=world_of(o);a=(w-FACE)@r;e=-((w-FACE)@n);h=w[:,2];ok=(np.abs(a)<size[0]/2)&(e>-.004)&(e<.02)&(h>C[2]-size[1]/2)&(h<HB-.12)
  if ok.any():found.append((o,ok,h[ok]))
 count=sum(int(f[1].sum()) for f in found)
 if count!=4*len(sizes):print('TOOL LABELS not made: %d corners of lettering lie on the board under the wrenches where %d sizes need %d, so the sizes stay as the walk letters them'%(count,len(sizes),4*len(sizes)),flush=True);return
 hs=np.concatenate([f[2] for f in found]);ROW=float((hs.max()+hs.min())/2);gone=0
 for o,ok,_ in found:
  out=[p.index for p in o.data.polygons if all(ok[v] for v in p.vertices)]
  bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in out],context='FACES');bm.to_mesh(o.data);bm.free();gone+=len(out)
 # ---- The print: one sheet for all the labels, 20 dots to a millimetre, each label as long as its figures and two margins.
 MM=.001;TAPE=24*MM;TT=env('LABEL_THICK',.16)*MM;PX=20;FIG=env('LABEL_FIGURE',17.);MARGIN=5.;COLS=4;HEAVY=int(round(env('LABEL_HEAVY',.25)*PX))   # the printer's bold: a quarter millimetre more on every side of a stroke
 probe=ImageFont.truetype(font,1000);x0,y0,x1,y1=probe.getbbox('0');face=ImageFont.truetype(font,int(round(1000*FIG*PX/(y1-y0))))
 words=[str(int(row[0])) for row in sizes];boxes=[face.getbbox(t,stroke_width=HEAVY) for t in words];LEN=[max(TAPE/MM,math.ceil((x1-x0)/PX+2*MARGIN)) for x0,y0,x1,y1 in boxes]
 CW,CH=int(max(LEN)*PX),int(TAPE/MM*PX);ROWS=-(-len(words)//COLS);AW,AH=COLS*CW,ROWS*CH;sheet=Image.new('RGB',(AW,AH),(238,238,233));pen=ImageDraw.Draw(sheet)
 for i,(t,(x0,y0,x1,y1)) in enumerate(zip(words,boxes)):
  cx=(i%COLS)*CW+LEN[i]*PX/2;cy=(i//COLS)*CH+CH/2;pen.text((cx-(x0+x1)/2,cy-(y0+y1)/2),t,font=face,fill=(24,24,26),stroke_width=HEAVY,stroke_fill=(24,24,26))
 im=b.data.images.new('Tool wall size labels',AW,AH);px=np.ones((AH,AW,4),np.float32);px[...,:3]=np.asarray(sheet,np.float32)[::-1]/255.;im.pixels.foreach_set(px.ravel());im.update()
 # ---- The labels: a top and four cut edges each, stuck on the face of the board by hand.
 at=lambda p:(lambda p:FACE+p[:,0:1]*r-p[:,1:2]*n+(p[:,2:3]-C[2])*Z)(np.asarray(p,float).reshape(-1,3))
 rnd=np.random.default_rng(31);V=[];UV=[];off=[]
 for i in range(len(words)):
  L=LEN[i]*MM;a0=FIRST+i*PITCH+rnd.uniform(-.002,.002);h0=ROW+rnd.uniform(-.0015,.0015);q=rnd.uniform(-.021,.021);c_,s_=math.cos(q),math.sin(q);off.append(math.degrees(q))
  cor=[(a0+x*c_-y*s_,h0+x*s_+y*c_) for x,y in ((-L/2,-TAPE/2),(L/2,-TAPE/2),(L/2,TAPE/2),(-L/2,TAPE/2))]
  u0=(i%COLS)*CW/AW;u1=u0+LEN[i]*PX/AW;v1=1-(i//COLS)*CH/AH;v0=v1-CH/AH
  V.append(at([(a,TT,h) for a,h in cor]));UV.append([(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
  for k in range(4):
   p,p2=cor[k],cor[(k+1)%4];V.append(at([(p[0],0.,p[1]),(p2[0],0.,p2[1]),(p2[0],TT,p2[1]),(p[0],TT,p[1])]));UV.append([(u0+2/AW,v0+2/AH)]*4)
 m=b.data.materials.new('Tool wall size label');g=Nodes(m);uv=g.node('UVMap');t=g.node('TexImage');t.image=im;t.extension='EXTEND';g.L.new(uv.outputs[0],t.inputs[0])
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q)
 cloud=g.noise(13.,3.,.6,(4,2,7));smear=g.span(g.noise(60.,3.,.6,(1,8,3)),.46,.72,0.,1.,True);fine=g.noise(420.,2.,.5,(6,6,1))
 col=g.vec('SCALE',t.outputs['Color'],scale=g.span(cloud,.3,.7,.92,1.));col=g.mix(times(smear,.16),col,(.30,.28,.24,1))
 g.set(Base_Color=col,Metallic=0.,Roughness=plus(g.span(cloud,.3,.7,.14,.24),times(smear,.22)),Normal=g.bump(fine,.10,.0002))
 Vs=np.concatenate(V);me=mesh_of('Tool wall size labels',Vs,np.arange(len(Vs)).reshape(-1,4),np.concatenate(UV));stand(me,m,None,'Tool wall size labels')
 print('TOOL LABELS under the wrenches: %d labels of %.0f mm tape %.2f mm thick, %.0f to %.0f mm long, figures %.0f mm high (%s to %s), their middle %.3f m up and %.0f mm under the middle of the wrenches, up to %.1f degrees out of level; a sheet of %d x %d dots; %d faces for %d taken out'%(len(words),TAPE/MM,TT/MM,min(LEN),max(LEN),FIG,words[0],words[-1],ROW,(HB-ROW)*1000,max(abs(v) for v in off),AW,AH,len(Vs)//4,gone),flush=True)

def real_toolletters():
 # The word TOOLS on the wall over the board at the Tool wall: the upper third of the first look of a visitor at
 # `toolwall`, 1.7 m from the eye and above it. The walk letters it on a sheet in the air 10 mm in front of the wall,
 # in white that gives light of its own (plaza.js, the shared sheet of signs), so the word shone flat and razor sharp
 # in the shade, with a soft halo round it, like a word on a screen. Here it is the same word in the same face at
 # the same place and size, as a sign shop cuts and hangs it:
 #   letters  flat cut aluminium letters (Gemini: alloy 5052, in 1/8 to 1 in plate), each one piece of 1/2 in plate,
 #            every edge eased (the maker eases letters of 6 to 30 in from 1/4 in plate up) and painted white
 #   studs    each letter drilled and tapped for 10-24 studs, three to a letter and four to an O, each stud in an
 #            aluminium spacer 1/2 in long, raw as the maker sends them: a letter stands 1/2 in clear of the wall
 #   by hand  hung from the paper pattern that comes with the letters: each up to half a millimetre off its place
 #            and a tenth of a degree out of level
 # Wear: satin paint with the fine peel of a spray gun, a little dust on what faces up. No light of their own: the
 # day lights them, and they throw their shadow on the navy. The walk's word is found on the wall by its finish
 # (Sign) and its place over the board, and the wall behind it by a ray. WITHOUT=toolletters leaves the word as the
 # walk letters it, to compare.
 if 'toolletters' in os.getenv('WITHOUT',''):return
 T_=TOOL_BOARD;font=next((f for f in ('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(f)),None)
 if not T_ or not font:print('TOOL LETTERS not made: %s, so the word stays as the walk letters it'%('the board of the tool wall was not found' if not T_ else 'no bold sans-serif face is installed'),flush=True);return
 from PIL import Image, ImageDraw, ImageFont, ImageFilter
 FACE,r,n,C=(T_[k] for k in ('FACE','r','n','C'));Z=np.array((0.,0.,1.));in_=25.4e-3;WORD='TOOLS'
 THICK,OFF,EASE,OD=env('LETTER_THICK',.5)*in_,env('LETTER_OFF',.5)*in_,env('LETTER_EASE',1/32)*in_,.5*in_
 def world_of(o):
  me=o.data;k=len(me.vertices);co=np.empty(k*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);return co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 # A point by how far it is across the wall (to the visitor's right), out of the board's face and up.
 at=lambda p:(lambda p:FACE+p[:,0:1]*r-p[:,1:2]*n+(p[:,2:3]-C[2])*Z)(np.asarray(p,float).reshape(-1,3))
 # ---- The walk's word: one sheet of four corners on the wall, over the board.
 found=[]
 for o in b.data.objects:
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Sign'):continue
  w=world_of(o);a=(w-FACE)@r;e=-((w-FACE)@n);h=w[:,2];ok=(np.abs(a)<.62)&(e>-.06)&(e<-.012)&(h>C[2]+.55)&(h<C[2]+1.2)
  if ok.any():found.append((o,ok,a[ok],e[ok],h[ok]))
 if sum(int(f[1].sum()) for f in found)!=4:print('TOOL LETTERS not made: %d corners of lettering lie on the wall over the board where one word needs 4, so the word stays as the walk letters it'%sum(int(f[1].sum()) for f in found),flush=True);return
 o,ok,a_,e_,h_=found[0];A0,A1,H0,H1,E=(float(v) for v in (a_.min(),a_.max(),h_.min(),h_.max(),e_.mean()))
 out=[p.index for p in o.data.polygons if all(ok[v] for v in p.vertices)]
 bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in out],context='FACES');bm.to_mesh(o.data);bm.free();gone=len(out)
 # ---- The face of the wall behind it: three rays from in front of the board. The walk has it 10 mm behind its sheet.
 b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get();hits=[]
 for a in (A0+.1,(A0+A1)/2,A1-.1):
  hit,loc,*_=s.ray_cast(dep,Vector(at((a,.3,(H0+H1)/2))[0]),Vector(n),distance=.6)
  if hit:hits.append(-float((np.array(loc)-FACE)@n))
 rayed=bool(hits) and abs(float(np.median(hits))-(E-.01))<.02;WALL=float(np.median(hits)) if rayed else E-.01;BACK=WALL+OFF
 # ---- Where the walk writes the word on its sheet (label() in studio.js): bold, .88 of the sheet's height to an em,
 # in the middle of the sheet, with the middle of the em .535 of the height down from the top.
 WIDE,HIGH=A1-A0,H1-H0;ratio=WIDE/HIGH;W_=min(2048,max(128,math.ceil(ratio*112-1e-4)));H_=max(32,round(W_/ratio));EM=round(H_*.88)*HIGH/H_
 P=2000;face=ImageFont.truetype(font,P);asc,desc=face.getmetrics();pens=[face.getlength(WORD[:i])/P for i in range(len(WORD)+1)]
 BASE=H1-.535*HIGH-(asc-desc)/2/P*EM;LEFT=(A0+A1)/2-pens[-1]*EM/2;CAP=-face.getbbox('T',anchor='ls')[1]/P*EM
 # ---- The letters: the outline of the face, cut from plate, with eased edges. Blender sizes a face its own way, so a T is measured first.
 vf=b.data.fonts.load(font)
 def cut(ch,size,thick=0.,ease=0.):
  cu=b.data.curves.new('Tool wall letter','FONT');cu.body=ch;cu.font=vf;cu.size=size;cu.align_x='LEFT';cu.resolution_u=16;cu.fill_mode='BOTH'
  if thick:cu.extrude=thick/2-ease;cu.bevel_depth=ease;cu.bevel_resolution=2;cu.offset=-ease
  o=b.data.objects.new('Tool wall letter',cu);s.collection.objects.link(o);b.context.view_layer.update()
  me=b.data.meshes.new_from_object(o.evaluated_get(b.context.evaluated_depsgraph_get()));b.data.objects.remove(o);b.data.curves.remove(cu)
  k=len(me.vertices);co=np.empty(k*3,np.float32);me.vertices.foreach_get('co',co);return me,co.reshape(-1,3).astype(np.float64)
 me,co=cut('T',1.);SIZE=CAP/float(co[:,1].max()-co[:,1].min());b.data.meshes.remove(me)
 def studs(ch):
  # Where the studs go: in the middle of the stroke, clear of every edge by the spacer and 4 mm more.
  want=dict(T=((.12,.91),(.88,.91),(.5,.10)),O=((.5,.94),(.5,.06),(.07,.5),(.93,.5)),L=((.11,.90),(.11,.09),(.85,.09)),S=((.5,.94),(.5,.5),(.5,.06))).get(ch,((.5,.9),(.15,.1),(.85,.1)))
  D=200;f2=ImageFont.truetype(font,D);x0,y0,x1,y1=f2.getbbox(ch,anchor='ls');pad=4;im=Image.new('L',(x1-x0+2*pad,y1-y0+2*pad),0)
  ImageDraw.Draw(im).text((pad-x0,pad-y0),ch,font=f2,fill=255,anchor='ls');k=max(1,int(round((OD/2+.004)/EM*D)));core=np.asarray(im.filter(ImageFilter.MinFilter(2*k+1)))>127
  if not core.any():core=np.asarray(im)>127
  ys,xs=np.nonzero(core);got=[]
  for fx,fy in want:
   j=int(np.argmin((xs-pad-fx*(x1-x0))**2+(ys-pad-(1-fy)*(y1-y0))**2));got.append(((xs[j]+.5-pad+x0)/D*EM,-(ys[j]+.5-pad+y0)/D*EM))
  return got
 paint=b.data.materials.new('Tool wall letter paint');g=Nodes(paint);times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q)
 up=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],up.inputs[0]);cloud=g.noise(9.,3.,.55,(2,6,4));peel=g.noise(1100.,2.,.5,(5,1,8))
 dust=times(g.span(up.outputs['Z'],.45,.95,0.,1.,True),g.span(g.noise(60.,3.,.6,(3,9,1)),.3,.7,.35,.9,True))
 col=g.mix(dust,g.vec('SCALE',tuple(float(v) for v in os.getenv('LETTER_WHITE','.87,.87,.85').split(',')),scale=g.span(cloud,.3,.7,.975,1.)),(.40,.38,.34,1))
 g.set(Base_Color=col,Metallic=0.,Roughness=plus(g.span(cloud,.3,.7,.30,.38),times(dust,.4)),Normal=g.bump(peel,.05,.0002))
 alu=b.data.materials.new('Tool wall letter spacer');ga=Nodes(alu);ga.set(Base_Color=(.80,.81,.82,1),Metallic=1.,Roughness=.38)
 rnd=np.random.default_rng(37);faces=0;off=[];V=[];F=[];N=[];K=16
 for i,ch in enumerate(WORD):
  me,co=cut(ch,SIZE,THICK,EASE);da,dh,q=rnd.uniform(-.0005,.0005),rnd.uniform(-.0005,.0005),rnd.uniform(-.0018,.0018);off.append((math.hypot(da,dh)*1000,abs(math.degrees(q))))
  mx,my=(co[:,0].min()+co[:,0].max())/2,(co[:,1].min()+co[:,1].max())/2;c_,s_=math.cos(q),math.sin(q)
  hung=lambda x,y:(LEFT+pens[i]*EM+mx+(x-mx)*c_-(y-my)*s_+da,BASE+my+(x-mx)*s_+(y-my)*c_+dh)
  x,y=hung(co[:,0],co[:,1]);me.vertices.foreach_set('co',at(np.stack([x,BACK+THICK/2+co[:,2],y],1)).astype(np.float32).ravel())
  me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=math.radians(40));me.update();faces+=len(me.polygons);stand(me,paint,None,'Tool wall letter '+ch)
  for sx,sy in studs(ch):
   x,y=hung(sx,sy);k0=sum(len(v) for v in V);ring=[(math.cos(t),math.sin(t)) for t in np.arange(K)*2*math.pi/K]
   V.append(at([(x+OD/2*c,e,y+OD/2*d) for e in (WALL,BACK) for c,d in ring]));N.append(np.array([c*r+d*Z for _ in (0,1) for c,d in ring]))
   for k in range(K):
    f=(k0+k,k0+(k+1)%K,k0+K+(k+1)%K,k0+K+k);p=V[-1][[k,(k+1)%K,K+(k+1)%K]];F.append(f if np.cross(p[1]-p[0],p[2]-p[0])@N[-1][k]>0 else f[::-1])
 Vs=np.concatenate(V);stand(mesh_of('Tool wall letter spacers',Vs,np.array(F),None,np.concatenate(N)),alu,None,'Tool wall letter spacers')
 print('TOOL LETTERS over the board: %s in %d letters of %.1f mm plate with edges eased %.1f mm, %.0f mm high and %.0f mm from end to end, their feet %.3f m up; %d studs in spacers %.1f mm long and %.1f mm across, so the backs stand %.1f mm clear of the wall and the faces %.1f mm, the wall %.0f mm behind the face of the board (%s); up to %.2f mm and %.2f degrees off the pattern; %d faces for %d taken out'%(WORD,len(WORD),THICK*1000,EASE*1000,CAP*1000,(pens[-1])*EM*1000,BASE,len(Vs)//(2*K),OFF*1000,OD*1000,OFF*1000,(OFF+THICK)*1000,-WALL*1000,'found by a ray' if rayed else 'taken from the walk: no ray found it',max(v[0] for v in off),max(v[1] for v in off),faces+len(F),gone),flush=True)

PLANTER_RIM=None   # where the stone of the lounge's bed stands at a height, metres from the tree: real_planter sets it and real_bench reads it
def real_planter():
 # The stone bed of the tree in the sunken lounge: the pale rim behind the seat is the middle of the first look of a
 # visitor at `detail`, 2.4 m off and below the eye, and what shows of the bed under the seat is its foot. The walk
 # turns the bed as one drum 52 cm high without a joint, lays a flat ring 30 cm wide on it for a rim, a sheet without
 # thickness that hangs 12 mm above the drum, juts 4 cm out past its top and lies 4.5 mm above the inner ends of the
 # seat's boards, which run on into the stone (commons.js). So the rim read as a strip of pale paper laid on wood and
 # mulch. Here the bed is a ring of precast concrete in lengths, as a maker casts a round tree planter (URBASTYLE,
 # Planter Round: "Six separate elements combine to create a large round border", "Height: 51cm"; its Large circular
 # precast concrete bench has 8 parts at 5 m across and 9 at 6 m), at the walk's place and to the walk's height:
 #   lengths  nine, 40 degrees each, 1.86 m along the foot. One section all the way: the walk's outer face, which
 #            leans in 4 cm on its way up (the draft a mould needs), a top 26 cm wide at the height of the walk's ring,
 #            and both top arrises rounded to 3/4 in. No two lengths stand to the same hair
 #   joints   3/8 in between two lengths, up the face and across the top, closed with grey sealant that sits 3 mm
 #            back (Cast Stone Institute, Technical Bulletin 43: "exposed top joints" are to be "soft" sealant joints
 #            on a foam rod "placed to a depth approximately equal to the width of the joint"). They stand half-way
 #            between two legs of the seat. A bead of the same sealant runs round the foot, on the slate
 #   seat     real_bench cuts the slats 1/2 in short of the stone, so nothing runs into it (PLANTER_RIM)
 # Wear and weather are colour, shine and relief in the skin: every length a shade apart, sand and small stones at
 # the surface, dirt beside each joint and in a streak down the face under it, damp patches, soil washed onto the
 # top from the bed and crumbs of bark on it, the top smoother where hands and cups rest, small chips along the
 # arrises, dust at the foot and the dark marks of heels low on the face. No sheet gives a wall thickness, an
 # arris, a joint width or a finish for this ring, so the 3/4 in, the 3/8 in, the nine and every mark are this lane's.
 # The bed is found as the cast stone within 2.8 m of the tree. WITHOUT=planter leaves it as the walk has it.
 global PLANTER_RIM
 if 'planter' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;TAU=2*math.pi
 def world(o):
  me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);return co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 bed=None
 for o in b.data.objects:
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Cast stone'):continue
  co=world(o);r_=np.hypot(co[:,0],co[:,1]);ok=(r_<2.8)&(co[:,2]>-.7)&(co[:,2]<.1)
  if ok.sum()>=400:bed=(o,co,r_,ok);break
 why=None
 if not bed:why='no cast stone stands round the tree'
 else:
  o,co,r_,ok=bed;z_=co[ok,2];rr=r_[ok];FLOOR=float(z_.min());TOP=float(z_.max());rim=rr[np.abs(z_-TOP)<.002];mid=(z_>FLOOR+.002)&(z_<TOP-.002)
  if not mid.any() or len(rim)<8:why='its drum or its ring is not there'
  else:
   LID=float(z_[mid].max());R_IN=float(rim.min());R_RING=float(rim.max());R_BOT=float(rr[np.abs(z_-FLOOR)<.002].max());R_TOP=float(rr[np.abs(z_-LID)<.002].max())
   if not (.3<TOP-FLOOR<.8 and 0<TOP-LID<.05 and .15<R_RING-R_IN<.45 and R_IN+.12<R_TOP<=R_BOT<R_TOP+.12):why='its sizes are not the walk\'s (%.3f %.3f %.3f | %.3f %.3f %.3f %.3f)'%(FLOOR,LID,TOP,R_IN,R_TOP,R_BOT,R_RING)
 if why:print('PLANTER not found: the stone bed of the lounge in commons.js has changed (%s), so it stays as the walk draws it'%why,flush=True);return
 N=9;JOINT=.375*in_;RHO=.75*in_;SET=.003;K=(R_BOT-R_TOP)/(LID-FLOOR);BETA=math.atan(K);CB=math.cos(BETA);DR,DZ=.0015,.001;SUNK=.004;rnd=np.random.default_rng(23)
 def section(dr=0.,dz=0.,back=0.):
  # A length cut across, from its outer foot up the face, over both rounded arrises and down the inner face:
  # (metres from the tree, height). `back` sets the whole skin that far in, for the sealant.
  top=TOP+dz-back;rho=RHO-back;zc=top-rho;rc=R_BOT+dr-(back+rho)/CB-K*(zc-FLOOR);ri=R_IN+dr+back+rho
  out=[(R_BOT+dr-back/CB+K*SUNK,FLOOR-SUNK)]+[(rc+rho*math.cos(t),zc+rho*math.sin(t)) for t in np.linspace(BETA,math.pi/2,7)]
  return np.array(out+[(ri+rho*math.cos(t),zc+rho*math.sin(t)) for t in np.linspace(math.pi/2,math.pi,7)]+[(R_IN+dr+back,FLOOR-SUNK)])
 V,F,P=[],[],[];n=0
 def sweep(rings,tag):
  # Rings of one section, one after the other round the tree, closed at both ends.
  nonlocal n
  m=len(rings[0])
  for i in range(len(rings)-1):
   for p in range(m):q=(p+1)%m;F.append((n+i*m+p,n+(i+1)*m+p,n+(i+1)*m+q,n+i*m+q));P.append(tag)
  F.append(tuple(n+p for p in range(m)));F.append(tuple(n+(len(rings)-1)*m+p for p in reversed(range(m))));P.extend((tag,tag))
  V.extend(rings);n+=len(rings)*m
 def ring(sec,a,along=0.):
  # A section stood at an angle round the tree, moved `along` the ring so that the end of a length is one flat plane.
  e=np.array((math.cos(a),math.sin(a),0.));f=np.array((-e[1],e[0],0.));return sec[:,0:1]*e+along*f+sec[:,1:2]*np.array((0.,0.,1.))
 stone_faces=0;steps=round(360/N)
 for j in range(N):
  a0,a1=j*TAU/N,(j+1)*TAU/N;sec=section(rnd.uniform(-DR,DR),rnd.uniform(-DZ,DZ));h0,h1=JOINT/2+rnd.uniform(-.0006,.0006,2)
  sweep([ring(sec,a0,h0)]+[ring(sec,a) for a in np.linspace(a0,a1,steps+1)[1:-1]]+[ring(sec,a1,-h1)],rnd.uniform())
 stone_faces=len(F);VS,FS,PS=V,F,P;V,F,P=[],[],[];n=0
 seal=section(back=SET)
 for j in range(N):sweep([ring(seal,j*TAU/N,-JOINT/2-.0008),ring(seal,j*TAU/N,JOINT/2+.0008)],0.)
 # The bead round the foot, on the slate: a cove 3/8 in wide.
 M_=360;tt=np.arange(M_)*TAU/M_;cove=((R_BOT-.002,FLOOR+.0035),(R_BOT+.004,FLOOR+.0016),(R_BOT+JOINT,FLOOR+.0004))
 for A,B_ in zip(cove,cove[1:]):
  V.extend([np.stack([p[0]*np.cos(tt),p[0]*np.sin(tt),np.full(M_,p[1])],1) for p in (A,B_)]);F.extend((n+p,n+(p+1)%M_,n+M_+(p+1)%M_,n+M_+p) for p in range(M_));n+=2*M_
 # ---- Skins. Each knows how far a point is from the tree, how far along the ring from the nearest joint, how high, and which way its face looks.
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);minus=lambda p,q:g.math('SUBTRACT',p,q);most=lambda p,q:g.math('MAXIMUM',p,q);least=lambda p,q:g.math('MINIMUM',p,q)
 def polar():
  xyz=g.node('SeparateXYZ');g.L.new(g.spot,xyz.inputs[0]);x,y_,z=xyz.outputs[0],xyz.outputs[1],xyz.outputs[2];up=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],up.inputs[0])
  rad=g.math('SQRT',plus(times(x,x),times(y_,y_)));th=g.math('ARCTAN2',y_,x);f_=g.math('FRACT',g.math('DIVIDE',th,TAU/N));return rad,th,z,up.outputs[2],times(times(least(f_,minus(1.,f_)),TAU/N),rad)
 def at(a,c_,d):v=g.node('CombineXYZ');g.put(v,0,a);g.put(v,1,c_);g.put(v,2,d);return v.outputs[0]
 DUST=(.33,.30,.25,1);stone=o.data.materials[0].copy();stone.name='Lounge bed stone';g=Nodes(stone);rad,th,z,nz,near=polar();col=g.colour();h=minus(z,FLOOR)
 rough_=g.bs.inputs['Roughness'];rough=rough_.links[0].from_socket if rough_.is_linked else rough_.default_value
 if isinstance(col,tuple):col=g.vec('SCALE',col[:3],scale=1.)
 top=g.span(nz,.55,.9,0.,1.,True);face=minus(1.,top);arris=times(g.span(nz,.2,.45,0.,1.,True),g.span(nz,.8,.95,1.,0.,True));who=g.node('Attribute',attribute_name='Piece').outputs['Fac']
 # Sand and small stones at the surface of the cast, a shade to each length, and clouds from the mould.
 sand=g.span(g.noise(520.,2.,.5,(1,4,7)),.3,.7,.93,1.07);dark=g.span(g.noise(170.,2.,.5,(6,1,3)),.66,.72,1.,.74,True);pale=g.span(g.noise(210.,2.,.5,(2,9,5)),.68,.74,1.,1.16,True)
 cloud=times(g.span(g.noise(3.2,4.,.6,(4,6,1)),.3,.7,.93,1.07),g.span(g.noise(13.,3.,.6,(7,7,3)),.3,.7,.96,1.04))
 col=g.vec('SCALE',col,scale=times(times(times(g.span(who,0.,1.,.93,1.07),sand),times(dark,pale)),cloud))
 # Dirt beside each joint, and in a streak down the face under it; damp patches on the top.
 wav=times(minus(g.noise(34.,3.,.6,(3,8,1)),.5),.014);grime=times(g.span(plus(near,wav),JOINT/2,JOINT/2+.028,1.,0.,True),g.span(g.noise(6.,3.,.6,(5,5,2)),.3,.7,.35,1.,True))
 run=times(times(g.span(plus(near,times(wav,2.5)),JOINT/2,JOINT/2+.06,1.,0.,True),face),g.span(g.noise(1.,3.,.6,at=at(times(near,90.),times(h,5.),who)),.35,.65,.2,1.,True))
 damp=times(top,g.span(g.noise(2.1,4.,.6,(8,2,2)),.44,.66,0.,1.,True))
 # Soil washed out of the bed onto the top, and crumbs of bark; the top smoother where hands and cups rest.
 soil=times(times(top,g.span(plus(rad,times(minus(g.noise(9.,3.,.6,(2,2,9)),.5),.09)),R_IN+.02,R_IN+.16,1.,0.,True)),g.span(g.noise(31.,3.,.65,(5,3,3)),.3,.7,.25,1.,True))
 crumb=times(times(top,g.span(plus(rad,times(minus(g.noise(5.,3.,.6,(7,1,4)),.5),.16)),R_IN+.03,R_IN+.19,1.,0.,True)),g.span(g.noise(120.,2.,.5,(4,4,9)),.66,.70,0.,1.,True))
 hands=times(times(top,g.span(rad,R_TOP-.17,R_TOP-.05,0.,1.,True)),g.span(g.noise(1.4,3.,.6,(3,3,1)),.4,.62,0.,1.,True))
 chip=times(arris,g.span(g.noise(75.,2.,.5,(9,6,2)),.70,.76,0.,1.,True))
 # Low on the face, under the seat: dust at the foot and the dark marks heels leave.
 foot=times(face,g.span(plus(h,times(minus(g.noise(14.,3.,.6,(1,7,7)),.5),.03)),.0,.06,1.,0.,True))
 heel=times(times(times(face,g.span(h,.012,.035,0.,1.,True)),g.span(h,.10,.24,1.,0.,True)),g.span(g.noise(1.,3.,.55,at=at(times(times(th,R_BOT),13.),times(h,95.),.5)),.66,.72,0.,1.,True))
 c2=g.mix(times(damp,.22),col,g.vec('SCALE',col,scale=.78));c2=g.mix(times(grime,.42),c2,(.085,.08,.07,1));c2=g.mix(times(run,.3),c2,(.10,.095,.085,1));c2=g.mix(times(soil,.55),c2,(.17,.125,.085,1))
 c2=g.mix(chip,c2,g.vec('SCALE',col,scale=1.22));c2=g.mix(times(foot,.32),c2,DUST);c2=g.mix(times(heel,.55),c2,(.03,.03,.032,1));c2=g.mix(crumb,c2,(.045,.03,.02,1))
 r2=minus(plus(rough,plus(times(soil,.06),times(grime,.05))),plus(times(damp,.07),times(hands,.12)));under=g.bs.inputs['Normal'].links[0].from_socket if g.bs.inputs['Normal'].is_linked else None
 g.set(Base_Color=c2,Roughness=r2,Normal=g.bump(minus(times(crumb,1.),times(chip,.6)),.6,.0025,under=under))
 def skin_of(name):m=b.data.materials.new(name);return m,Nodes(m)
 sealant,g=skin_of('Lounge bed sealant');cloud=g.noise(60.,3.,.6,(3,3,8));grit=g.span(g.noise(240.,2.,.5,(5,2,6)),.62,.72,0.,1.,True)
 g.set(Base_Color=g.mix(times(grit,.5),g.vec('SCALE',(.200,.196,.186),scale=g.span(cloud,.3,.7,.8,1.15)),DUST),Roughness=plus(g.span(cloud,.3,.7,.42,.58),times(grit,.2)),Metallic=0.)
 # ---- The walk's drum and ring go, the lengths come.
 faces=[p.index for p in o.data.polygons if all(ok[v] for v in p.vertices)]
 bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in faces],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
 me=b.data.meshes.new('Lounge bed lengths');me.from_pydata(np.concatenate(VS).tolist(),[],FS);me.update();me.attributes.new('Piece','FLOAT','FACE').data.foreach_set('value',np.asarray(PS,np.float32));stand(me,stone,None,'Lounge bed lengths')
 me=b.data.meshes.new('Lounge bed sealant');me.from_pydata(np.concatenate(V).tolist(),[],F);me.update();stand(me,sealant,None,'Lounge bed sealant')
 PLANTER_RIM=lambda height:R_BOT-K*(height-FLOOR)+DR
 print('PLANTER of the lounge: %d lengths of precast concrete, %.2f m along the foot, %.0f mm high, the top %.0f mm wide (the walk\'s ring %.0f), from %.3f m to %.3f m from the tree at the foot and %.3f m at the top, arrises rounded to %.0f mm; joints of %.1f mm with sealant %.0f mm back and a bead round the foot; %d faces for %d taken out'%(N,TAU*R_BOT/N,(TOP-FLOOR)*1000,(R_BOT-K*(TOP-FLOOR)-R_IN)*1000,(R_RING-R_IN)*1000,R_IN,R_BOT,R_BOT-K*(TOP-FLOOR),RHO*1000,JOINT*1000,SET*1000,stone_faces+len(F),len(faces)),flush=True)

def real_bench():
 # The timber seat round the tree in the sunken lounge: the nearest built thing in the first look of a visitor at
 # `detail`, two metres off and below the eye, and the middle of the first look at `commons`. The walk lays 72 boxes of
 # walnut 23 cm wide round the tree, which run into each other at their inner ends and stand 4 cm apart at their outer
 # ends, 2.5 mm above 18 steel slabs 5 cm thick that carry only every fourth of them, with a ring of light hanging in
 # the air under them that showed through the gaps (commons.js). Here it is a bench as a maker builds one (Factory
 # Furniture, Tree Radial Bench: "Slats - FSC® certified hardwood" on a "Frame / Base" of steel; Streetlife,
 # Rough&Ready Circular Benches: "Frame and supports made from galvanised, powder-coated or corten steel"), at the
 # same place and to the walk's height, depth and thickness:
 #   slats    two for each of the walk's boards, cut to a taper from 6 in boards so the 1/4 in gap between two is the
 #            same from end to end: 106 mm wide at the planter and 131 mm at the front, each a hair higher or lower
 #            than its neighbour and its ends not quite in line. The walk's walnut, its grain along every slat, the
 #            top edges eased to 1/8 in, end grain darker
 #   rails    two rings of 2 x 5/16 in flat bar under the slats, 14 cm from their inner ends and where the walk's ring
 #            of light hangs, which carry every slat
 #   legs     the walk's 18, each a 1/2 in plate under both rails, welded to a base plate 4 in wide and 5/16 in thick
 #            that two anchors hold to the floor (Factory Furniture: "2 off Resin fixed anchors per base"): a washer,
 #            a nut and the end of the stud. The plate is notched where the light passes
 #   light    the walk's ring of light as an LED channel under the outer rail, 5/8 x 3/8 in of black aluminium with a
 #            frosted lens 3/8 in wide that looks down (the channel of the lounge's steps): from above the lamp is not
 #            seen, its light lies on the floor under the front of the seat
 # Wear: the oil rubbed thin and the wood paler and smoother where people sit and along the front edge, grime beside
 # every gap, dust from the bed on the inner ends; on the steel dust on what faces up, pale scuffs low on the legs
 # and chips to the metal on the edges of the base plates. None of the makers' sheets gives the section of a slat,
 # the gap, a steel section or how the slats are held, so those are this lane's.
 # The slats, the legs and the light are found by their finish and their place. WITHOUT=bench leaves them as the walk
 # has them, to compare. BENCH_LIGHT is how bright the lens is (4.5, as under the steps).
 if 'bench' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;TAU=2*math.pi;Z=np.array((0.,0.,1.))
 def world(o):
  me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);return co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 def part(prefix,test,count):
  # The faces of one finish whose corners all lie in a place, if as many corners lie there as the walk puts there.
  for o in b.data.objects:
   if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith(prefix):continue
   co=world(o);ok=test(np.hypot(co[:,0],co[:,1]),co[:,2])
   if ok.sum()==count:return o,[p.index for p in o.data.polygons if all(ok[v] for v in p.vertices)],co[ok]
  return None
 wood=part('Walnut',lambda r,z:(r<3.3)&(z>-.2)&(z<0.),72*24);legs=part('Finish 262f33',lambda r,z:(r>2.55)&(r<3.2)&(z>-.62)&(z<-.09),18*24);belt=part('LED',lambda r,z:(np.abs(r-3.02)<.006)&(z>-.14)&(z<-.11),258)
 size=None
 if wood:q=wood[2][:24];C=(q.min(0)+q.max(0))/2;_,_,vt=np.linalg.svd(q-C,full_matrices=False);size=sorted(float(2*np.abs((q-C)@v).max()) for v in vt)
 if not wood or not legs or not belt or abs(size[0]-.045)>.004 or abs(size[1]-.232)>.01 or abs(size[2]-.56)>.02:
  print('BENCH not found: the seat round the tree of the lounge in commons.js has changed (boards %s, legs %s, light %s), so it stays as the walk draws it'%(bool(wood),bool(legs),bool(belt)),flush=True);return
 cw=wood[2];TOP=float(cw[:,2].max());UNDER=float(cw[:,2].min());rr=np.hypot(cw[:,0],cw[:,1]);R0=math.sqrt(rr.min()**2-(size[1]/2)**2);R1=math.sqrt(rr.max()**2-(size[1]/2)**2)
 # Where real_planter has built the stone of the bed, the slats stop 1/2 in short of it; the walk's boards ran on into the stone.
 S0=max(R0,PLANTER_RIM(UNDER)+.5*in_) if PLANTER_RIM else R0
 cl=legs[2].reshape(-1,24,3);LEGS=[math.atan2(m[1],m[0]) for m in cl.mean(1)];FLOOR=float(cl[...,2].min());L1=float(np.hypot(cl[...,0],cl[...,1]).max());L1=math.sqrt(L1**2-.025**2)
 RL=float(np.hypot(belt[2][:,0],belt[2][:,1]).mean());RI=R0+.14
 N=2*len(cw)//24;dth=TAU/N;GAP=.25*in_;RW,RT,PL,BW,BT=2*in_,.3125*in_,.5*in_,4*in_,.3125*in_;CW,CH,LENS=.625*in_,.375*in_,.375*in_
 RAILTOP=UNDER-.0007;RAILBOT=RAILTOP-RT;LS0=RI-RW/2-.01;LS1=L1;rnd=np.random.default_rng(11)
 # ---- The slats: corners face by face, where each lies in the scan of the wood, and a number of its own for each slat.
 BV,BUV,BP=[],[],[];quads=((4,5,6,7),(0,3,2,1),(1,2,6,5),(0,4,7,3),(0,1,5,4),(3,7,6,2))
 for k in range(N):
  a=(k+.5)*dth;e=np.array((math.cos(a),math.sin(a)));f=np.array((-e[1],e[0]));g0,g1=GAP/2+rnd.uniform(-.0006,.0006,2);s0=S0+rnd.uniform(-.001,.001);s1=R1+rnd.uniform(-.0015,.0015);dz=rnd.uniform(-.0005,.0005)
  def side(sign,half,s_):
   # Where the side of the slat that looks along the ring (sign 1) or against it crosses the cut s_ metres out.
   t=a+sign*dth/2;u=np.array((math.cos(t),math.sin(t)));v=np.array((-u[1],u[0]));return (s_+sign*half*(v@e))/(u@e)*u-sign*half*v
  P2=[side(-1,g0,s0),side(1,g1,s0),side(1,g1,s1),side(-1,g0,s1)];P=np.array([(p[0],p[1],z_) for z_ in (UNDER+dz,TOP+dz) for p in P2]);mid=P.mean(0);o1,o2,tag=rnd.uniform(0,7.31),rnd.uniform(0,3.77),rnd.uniform()
  for fi,fq in enumerate(quads):
   q=P[list(fq)]
   if np.cross(q[1]-q[0],q[2]-q[0])@(q.mean(0)-mid)<0:q=q[::-1]
   s_,t_,z_=q[:,:2]@e,q[:,:2]@f,q[:,2];uv=np.stack([s_,t_],1) if fi<2 else np.stack([s_,z_],1) if fi<4 else np.stack([z_,t_],1)
   BV.append(q);BUV.append(uv/.8+(o1,o2));BP.append(tag)
 # ---- Rails, legs, base plates, anchors, the light channel.
 bins={}
 def solid(skin,P,F):
  # A closed piece that bulges nowhere inward: every face is turned to look away from its middle.
  B=bins.setdefault(skin,dict(V=[],F=[],n=0));mid=P.mean(0)
  for f_ in F:
   q=P[list(f_)];B['F'].append(tuple(B['n']+i for i in (f_ if np.cross(q[1]-q[0],q[2]-q[0])@(q.mean(0)-mid)>0 else f_[::-1])))
  B['V'].append(P);B['n']+=len(P)
 M_=360;tt=np.arange(M_)*TAU/M_;ct,st=np.cos(tt),np.sin(tt);ii=np.arange(M_);jj=(ii+1)%M_
 def band(skin,A,B_):
  # A strip all the way round the tree, from one point of a section (metres from the middle, height) to the next.
  B=bins.setdefault(skin,dict(V=[],F=[],n=0));k=B['n'];B['V']+=[np.stack([p[0]*ct,p[0]*st,np.full(M_,p[1])],1) for p in (A,B_)];B['F']+=[(k+p,k+q,k+M_+q,k+M_+p) for p,q in zip(ii.tolist(),jj.tolist())];B['n']+=2*M_
 def hoop(skin,r0,r1,z0,z1):
  for A,B_ in (((r0,z0),(r1,z0)),((r1,z0),(r1,z1)),((r1,z1),(r0,z1)),((r0,z1),(r0,z0))):band(skin,A,B_)
 def box(skin,at,s0,s1,t0,t1,z0,z1):solid(skin,at([(s,t,z_) for s in (s0,s1) for t in (t0,t1) for z_ in (z0,z1)]),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
 def stud(skin,at,s,t,R,z0,z1,k=6,turn=0.):
  q=turn+np.arange(k)*TAU/k;solid(skin,at([(s+R*math.cos(x),t+R*math.sin(x),z0) for x in q]+[(s+R*math.cos(x),t+R*math.sin(x),z1) for x in q]),[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(range(k,2*k))]+[tuple(range(k))])
 hoop('frame',RI-RW/2,RI+RW/2,RAILBOT,RAILTOP);hoop('frame',RL-RW/2,RL+RW/2,RAILBOT,RAILTOP)
 zb=RAILBOT-CH;NOTCH=RL-CW/2-.003
 for A,B_ in (((RL-CW/2,zb),(RL-CW/2,RAILBOT)),((RL+CW/2,RAILBOT),(RL+CW/2,zb)),((RL-CW/2,zb),(RL-LENS/2,zb)),((RL+LENS/2,zb),(RL+CW/2,zb))):band('channel',A,B_)
 band('lens',(RL-LENS/2,zb),(RL+LENS/2,zb));anchors=0
 for n_,A in enumerate(LEGS):
  e=np.array((math.cos(A),math.sin(A),0.));f=np.array((-e[1],e[0],0.))
  at=lambda p,e=e,f=f:(lambda p:p[:,0:1]*e+p[:,1:2]*f+p[:,2:3]*Z)(np.asarray(p,float).reshape(-1,3))
  box('frame',at,LS0,NOTCH,-PL/2,PL/2,FLOOR+BT,RAILBOT);box('frame',at,NOTCH,LS1,-PL/2,PL/2,FLOOR+BT,zb-.003);box('frame',at,LS0-.012,LS1+.012,-BW/2,BW/2,FLOOR,FLOOR+BT)
  for s,t in ((LS0+.05,.03),(LS1-.05,-.03)):
   stud('anchor',at,s,t,.011,FLOOR+BT,FLOOR+BT+.002,16);stud('anchor',at,s,t,.0098,FLOOR+BT+.002,FLOOR+BT+.010,6,rnd.uniform(0,1));stud('anchor',at,s,t,.005,FLOOR+BT+.010,FLOOR+BT+.014,10);anchors+=1
 # ---- Skins. Each knows how far a point is from the tree, where on the ring, how high, and which way its face looks.
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);minus=lambda p,q:g.math('SUBTRACT',p,q);most=lambda p,q:g.math('MAXIMUM',p,q);least=lambda p,q:g.math('MINIMUM',p,q)
 def polar():
  xyz=g.node('SeparateXYZ');g.L.new(g.spot,xyz.inputs[0]);x,y_,z=xyz.outputs[0],xyz.outputs[1],xyz.outputs[2];up=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],up.inputs[0])
  rad=g.math('SQRT',plus(times(x,x),times(y_,y_)));return rad,plus(g.math('ARCTAN2',y_,x),math.pi),z,up.outputs[2],g.math('DIVIDE',plus(times(up.outputs[0],x),times(up.outputs[1],y_)),rad)
 DUST=(.33,.30,.25,1)
 walnut=wood[0].data.materials[0].copy();walnut.name='Lounge bench walnut';g=Nodes(walnut);rad,th,z,nz,nr=polar();col=g.colour();rough_=g.bs.inputs['Roughness'];rough=rough_.links[0].from_socket if rough_.is_linked else rough_.default_value
 top=g.span(nz,.85,.97,0.,1.,True);f_=g.math('FRACT',times(g.math('FRACT',g.math('DIVIDE',th,TAU)),N));near=times(times(least(f_,minus(1.,f_)),dth),rad)
 grime=times(g.span(plus(near,times(minus(g.noise(40.,3.,.6,(3,8,1)),.5),.006)),GAP/2+.0005,GAP/2+.011,1.,0.,True),top)
 sat=times(times(g.span(rad,R0+.10,R0+.22,0.,1.,True),g.span(g.noise(.9,3.,.6,(4,7,2)),.36,.62,.15,1.,True)),g.span(g.noise(14.,3.,.6,(6,2,5)),.25,.7,.55,1.,True))
 lip=times(g.span(rad,R1-.045,R1-.004,0.,1.,True),g.span(g.noise(3.1,3.,.6,(8,1,6)),.3,.62,.35,1.,True));worn=times(most(times(sat,.6),lip),top)
 inner=times(times(g.span(plus(rad,times(minus(g.noise(7.,3.,.6,(2,2,9)),.5),.08)),R0+.02,R0+.15,1.,0.,True),g.span(g.noise(31.,3.,.65,(5,3,3)),.35,.7,.3,1.,True)),top)
 end=g.span(g.math('ABSOLUTE',nr),.6,.85,0.,1.,True);rings=g.span(g.noise(260.,2.,.5,(7,7,1)),.3,.7,.42,.72)
 if isinstance(col,tuple):col=g.vec('SCALE',col[:3],scale=1.)
 # The figure of the wood from two metres off: streaks a finger wide and bands a hand wide that run along each slat, its own in every one.
 uv=g.node('UVMap');uv.uv_map='Grain';su=g.node('SeparateXYZ');g.L.new(uv.outputs[0],su.inputs[0]);who=g.node('Attribute',attribute_name='Piece').outputs['Fac']
 def streaks(along,across,shift):
  v=g.node('CombineXYZ');g.put(v,0,times(su.outputs[0],along));g.put(v,1,times(su.outputs[1],across));g.put(v,2,plus(times(who,37.),shift));w=g.node('TexNoise');g.put(w,'Scale',1.);g.put(w,'Detail',3.);g.put(w,'Roughness',.55);g.L.new(v.outputs[0],w.inputs['Vector']);return w.outputs[0]
 col=g.vec('SCALE',col,scale=times(g.span(streaks(1.,48.,0.),.3,.7,.84,1.16),g.span(streaks(.5,14.,5.),.3,.7,.91,1.09)))
 c2=g.mix(times(worn,.34),col,(.30,.215,.145,1));c2=g.mix(times(grime,.5),c2,(.028,.021,.016,1));c2=g.mix(times(inner,.5),c2,DUST);c2=g.mix(end,c2,g.vec('SCALE',col,scale=rings))
 r2=plus(minus(plus(rough,plus(times(inner,.22),times(end,.16))),times(worn,.13)),times(grime,.08));edge=g.node('Bevel',samples=4);edge.inputs[0].default_value=.125*in_
 g.set(Base_Color=c2,Roughness=r2)
 if g.bs.inputs['Normal'].is_linked and 'Normal' in g.bs.inputs['Normal'].links[0].from_node.inputs:g.L.new(edge.outputs[0],g.bs.inputs['Normal'].links[0].from_node.inputs['Normal'])
 else:g.set(Normal=edge.outputs[0])
 def skin_of(name):m=b.data.materials.new(name);return m,Nodes(m)
 paint=(.0194,.0284,.0331);old=legs[0].data.materials[0];bs=next((n for n in old.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if old.use_nodes else None
 if bs and not bs.inputs['Base Color'].is_linked:paint=tuple(bs.inputs['Base Color'].default_value)[:3]
 steel,g=skin_of('Lounge bench steel');rad,th,z,nz,nr=polar();cloud=g.noise(3.,4.,.6,(5,2,8));fine=g.noise(900.,2.,.5,(3,6,1));h=minus(z,FLOOR)
 dust=times(g.span(nz,.5,.95,0.,1.,True),g.span(g.noise(11.,3.,.6,(7,5,2)),.25,.7,.5,1.,True));scuff=times(times(g.span(h,.012,.13,1.,0.,True),g.span(h,.009,.012,0.,1.,True)),g.span(g.noise(38.,3.,.6,(1,9,4)),.55,.70,0.,1.,True))
 chip=times(g.span(h,.006,.0085,0.,1.,True),times(g.span(h,.0085,.011,1.,0.,True),g.span(g.noise(210.,2.,.5,(8,8,3)),.65,.71,0.,1.,True)))
 col=g.vec('SCALE',paint,scale=times(g.span(cloud,.3,.7,.88,1.12),g.span(fine,.3,.7,.95,1.05)));col=g.mix(times(scuff,.3),col,(.12,.12,.12,1));col=g.mix(chip,col,(.30,.29,.28,1));col=g.mix(times(dust,.26),col,DUST)
 edge=g.node('Bevel',samples=2);edge.inputs[0].default_value=.001
 g.set(Base_Color=col,Roughness=plus(g.span(cloud,.3,.7,.38,.48),times(dust,.3)),Metallic=chip,Normal=g.bump(minus(times(fine,.1),times(chip,.5)),.3,.0004,under=edge.outputs[0]))
 zinc=b.data.materials.get('Tool board screws')
 if not zinc:
  zinc,g=skin_of('Lounge bench anchors');cloud=g.noise(90.,3.,.6,(3,3,8));g.set(Base_Color=g.vec('SCALE',(.50,.50,.51),scale=g.span(cloud,.3,.7,.8,1.12)),Metallic=1.,Roughness=g.span(cloud,.3,.7,.30,.46))
 channel,g=skin_of('Lounge bench light channel');g.set(Base_Color=(.012,.012,.014,1.),Roughness=.42,Metallic=0.)
 lens=belt[0].data.materials[0].copy();lens.name='Lounge bench light';g=Nodes(lens);g.bs.inputs['Emission Strength'].default_value=env('BENCH_LIGHT',4.5);lens.cycles.emission_sampling='FRONT'
 # ---- The walk's boards, slabs and ring of light go, the bench comes.
 gone=0
 for o,faces,_ in (wood,legs,belt):
  bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in faces],context='FACES');bm.to_mesh(o.data);bm.free();gone+=len(faces)
 V=np.concatenate(BV);me=mesh_of('Lounge bench slats',V,np.arange(len(V)).reshape(-1,4),np.concatenate(BUV));me.uv_layers[0].name='Grain';me.attributes.new('Piece','FLOAT','FACE').data.foreach_set('value',np.asarray(BP,np.float32));stand(me,walnut,None,'Lounge bench slats');made=len(BV)
 skins=dict(frame=steel,anchor=zinc,channel=channel,lens=lens)
 for name,B in bins.items():
  me=b.data.meshes.new('Lounge bench '+name);me.from_pydata(np.concatenate(B['V']).tolist(),[],B['F']);me.update();stand(me,skins[name],None,'Lounge bench '+name);made+=len(B['F'])
 print('BENCH round the tree of the lounge: %d slats of walnut %.0f mm thick, %.0f mm wide at the planter and %.0f mm at the front, %.3f to %.2f m from the middle (the walk\'s boards from %.2f m), a gap of %.1f mm, the seat %.0f mm above the floor; two rails of %.0f x %.1f mm flat bar at %.2f and %.2f m; %d legs of %.1f mm plate on base plates of %.0f x %.1f mm with %d anchors; a light channel of %.1f x %.1f mm with a lens of %.1f mm, %.1f bright; %d faces for %d taken out'%(N,(TOP-UNDER)*1000,(TAU*S0/N-GAP)*1000,(TAU*R1/N-GAP)*1000,S0,R1,R0,GAP*1000,(TOP-FLOOR)*1000,RW*1000,RT*1000,RI,RL,len(LEGS),PL*1000,BW*1000,BT*1000,anchors,CW*1000,CH*1000,LENS*1000,env('BENCH_LIGHT',4.5),made,gone),flush=True)

def real_islands():
 # The timber seats round the trees of the four planted islands of the Commons: the seat round the cherry tree is the
 # nearest built thing in the first look of a visitor at `gallery`, three metres off and below the eye. The walk lays
 # 44 boxes of walnut 23 cm wide round each stone bed, which touch at their inner ends and stand 6 cm apart at the
 # front, 2.5 mm above 11 steel slabs 5 cm thick that carry only every fourth of them, and their inner ends run
 # through the stone rim of the bed (commons.js): wide brown slabs with gaps as wide as a hand on black blocks. Here
 # each is a bench of the same make as the lounge's (real_bench, which names the makers' sheets: slats of hardwood
 # on a frame of steel that anchors hold to the floor), at the walk's place, height, thickness and outer edge:
 #   slats    96, cut to a taper so the 1/4 in gap between two is the same from end to end: 103 mm wide at the bed and
 #            129 mm at the front, as wide as the lounge's, each a hair higher or lower than its neighbour and its
 #            ends not quite in line. They stop 1/2 in short of the stone rim of the bed, where the walk's boards ran
 #            on through it, so the seat is 397 mm deep. The walk's walnut, its grain along every slat, the top edges
 #            eased to 1/8 in, end grain darker
 #   rails    two rings of 2 x 5/16 in flat bar under the slats, 7 cm from their inner ends and 9 cm from the front,
 #            which carry every slat
 #   legs     the walk's 11, each a 1/2 in plate under both rails, welded to a base plate 4 in wide and 5/16 in thick
 #            that two anchors hold to the floor: a washer, a nut and the end of the stud
 # The walk has no light under these seats, so none is built. Wear as on the lounge's: the oil rubbed thin where
 # people sit and along the front edge, grime beside every gap, dust from the bed on the inner ends; dust on the
 # steel that faces up, pale scuffs low on the legs and chips to the metal on the edges of the base plates. No
 # maker's sheet gives the section of a slat, the gap, a steel section or how the slats are held: those are this
 # lane's, and so are the number of slats and the half inch of air at the stone.
 # The boards and the legs are found by their finish and their place at each island; an island where they are not as
 # the walk has them keeps the walk's seat. WITHOUT=islands leaves all four as the walk has them, to compare.
 if 'islands' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;TAU=2*math.pi;Z=np.array((0.,0.,1.));K=12.7/math.sqrt(2)   # The islands stand 12.7 m from the middle of the Commons, on its diagonals.
 def world(o):
  me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);return co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 def part(prefix,C0,test,count):
  # The corners of one finish that lie in a place at one island, if as many lie there as the walk puts there.
  for o in b.data.objects:
   if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith(prefix):continue
   co=world(o);ok=test(np.hypot(co[:,0]-C0[0],co[:,1]-C0[1]),co[:,2])
   if ok.sum()==count:return o,ok,co[ok]
  return None
 found=[]
 for C0 in ((K,-K),(-K,-K),(-K,K),(K,K)):
  wood=part('Walnut',C0,lambda r,z:(r<2.4)&(z>.38)&(z<.50),44*24);legs=part('Finish 262f33',C0,lambda r,z:(r>1.62)&(r<2.06)&(((z>-.01)&(z<.0005))|((z>.41)&(z<.43))),11*24);size=None
  if wood:q=wood[2][:24];Cq=(q.min(0)+q.max(0))/2;_,_,vt=np.linalg.svd(q-Cq,full_matrices=False);size=sorted(float(2*np.abs((q-Cq)@v).max()) for v in vt)
  if not wood or not legs or abs(size[0]-.045)>.004 or abs(size[1]-.232)>.01 or abs(size[2]-.46)>.02:
   print('ISLAND SEAT not found at %.1f, %.1f: the seat round the tree of this island in commons.js has changed (boards %s, legs %s), so it stays as the walk draws it'%(C0[0],C0[1],bool(wood),bool(legs)),flush=True);continue
  found.append((wood[2][:,:2].mean(0),wood,legs,size))
 if not found:return
 N=96;dth=TAU/N;GAP=.25*in_;RW,RT,PL,BW,BT=2*in_,.3125*in_,.5*in_,4*in_,.3125*in_;rnd=np.random.default_rng(17)
 quads=((4,5,6,7),(0,3,2,1),(1,2,6,5),(0,4,7,3),(0,1,5,4),(3,7,6,2));M_=360;tt=np.arange(M_)*TAU/M_;ct,st=np.cos(tt),np.sin(tt);ii=np.arange(M_);jj=(ii+1)%M_
 b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get();built=[];note=None
 for C,wood,legs,size in found:
  cw=wood[2];rr=np.hypot(cw[:,0]-C[0],cw[:,1]-C[1]);R0=math.sqrt(rr.min()**2-(size[1]/2)**2);R1=math.sqrt(rr.max()**2-(size[1]/2)**2)
  cl=legs[2].reshape(-1,24,3);mids=cl.mean(1);LEGS=sorted(math.atan2(m[1]-C[1],m[0]-C[0]) for m in mids);L1=float(np.hypot(cl[...,0]-C[0],cl[...,1]-C[1]).max());L1=math.sqrt(L1**2-.025**2)
  # The floor at the feet, just outside each of the walk's legs, and the rim of the stone bed.
  FL=[]
  for A in LEGS:
   hit,loc,*_=s.ray_cast(dep,Vector((C[0]+(L1+.03)*math.cos(A),C[1]+(L1+.03)*math.sin(A),.3)),Vector((0,0,-1)))
   if hit and -.05<loc.z<.08:FL.append(float(loc.z))
  FLOOR=float(np.median(FL)) if FL else float(cl[...,2].min());TOP=float(cw[:,2].max())-FLOOR;UNDER=float(cw[:,2].min())-FLOOR;RIM=R0+.05
  for o in b.data.objects:
   if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Cast stone'):continue
   co=world(o);r_=np.hypot(co[:,0]-C[0],co[:,1]-C[1]);ok=(r_<R1)&(co[:,2]>FLOOR+UNDER-.1)&(co[:,2]<FLOOR+TOP+.1)
   if ok.any():RIM=float(r_[ok].max())
  S0=RIM+.5*in_;RI,RO=S0+.07,R1-.09;RAILTOP=UNDER-.0007;RAILBOT=RAILTOP-RT;LS0=RI-RW/2-.01;LS1=L1
  # ---- The slats: corners face by face, where each lies in the scan of the wood, and a number of its own for each slat.
  BV,BUV,BP=[],[],[]
  for k in range(N):
   a=(k+.5)*dth;e=np.array((math.cos(a),math.sin(a)));f=np.array((-e[1],e[0]));g0,g1=GAP/2+rnd.uniform(-.0006,.0006,2);s0=S0+rnd.uniform(-.001,.001);s1=R1+rnd.uniform(-.0015,.0015);dz=rnd.uniform(-.0005,.0005)
   def side(sign,half,s_):
    # Where the side of the slat that looks along the ring (sign 1) or against it crosses the cut s_ metres out.
    t=a+sign*dth/2;u=np.array((math.cos(t),math.sin(t)));v=np.array((-u[1],u[0]));return (s_+sign*half*(v@e))/(u@e)*u-sign*half*v
   P2=[side(-1,g0,s0),side(1,g1,s0),side(1,g1,s1),side(-1,g0,s1)];P=np.array([(p[0],p[1],z_) for z_ in (UNDER+dz,TOP+dz) for p in P2]);mid=P.mean(0);o1,o2,tag=rnd.uniform(0,7.31),rnd.uniform(0,3.77),rnd.uniform()
   for fi,fq in enumerate(quads):
    q=P[list(fq)]
    if np.cross(q[1]-q[0],q[2]-q[0])@(q.mean(0)-mid)<0:q=q[::-1]
    s_,t_,z_=q[:,:2]@e,q[:,:2]@f,q[:,2];uv=np.stack([s_,t_],1) if fi<2 else np.stack([s_,z_],1) if fi<4 else np.stack([z_,t_],1)
    BV.append(q);BUV.append(uv/.8+(o1,o2));BP.append(tag)
  # ---- Rails, legs, base plates and anchors, in metres from the middle of the island and above its floor.
  bins={}
  def solid(skin,P,F):
   # A closed piece that bulges nowhere inward: every face is turned to look away from its middle.
   B=bins.setdefault(skin,dict(V=[],F=[],n=0));mid=P.mean(0)
   for f_ in F:
    q=P[list(f_)];B['F'].append(tuple(B['n']+i for i in (f_ if np.cross(q[1]-q[0],q[2]-q[0])@(q.mean(0)-mid)>0 else f_[::-1])))
   B['V'].append(P);B['n']+=len(P)
  def band(skin,A,B_):
   # A strip all the way round the tree, from one point of a section (metres from the middle, height) to the next.
   B=bins.setdefault(skin,dict(V=[],F=[],n=0));k=B['n'];B['V']+=[np.stack([p[0]*ct,p[0]*st,np.full(M_,p[1])],1) for p in (A,B_)];B['F']+=[(k+p,k+q,k+M_+q,k+M_+p) for p,q in zip(ii.tolist(),jj.tolist())];B['n']+=2*M_
  def hoop(skin,r0,r1,z0,z1):
   for A,B_ in (((r0,z0),(r1,z0)),((r1,z0),(r1,z1)),((r1,z1),(r0,z1)),((r0,z1),(r0,z0))):band(skin,A,B_)
  def box(skin,at,s0,s1,t0,t1,z0,z1):solid(skin,at([(s_,t,z_) for s_ in (s0,s1) for t in (t0,t1) for z_ in (z0,z1)]),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
  def stud(skin,at,s_,t,R,z0,z1,k=6,turn=0.):
   q=turn+np.arange(k)*TAU/k;solid(skin,at([(s_+R*math.cos(x),t+R*math.sin(x),z0) for x in q]+[(s_+R*math.cos(x),t+R*math.sin(x),z1) for x in q]),[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(range(k,2*k))]+[tuple(range(k))])
  hoop('frame',RI-RW/2,RI+RW/2,RAILBOT,RAILTOP);hoop('frame',RO-RW/2,RO+RW/2,RAILBOT,RAILTOP);anchors=0
  for A in LEGS:
   e=np.array((math.cos(A),math.sin(A),0.));f=np.array((-e[1],e[0],0.))
   at=lambda p,e=e,f=f:(lambda p:p[:,0:1]*e+p[:,1:2]*f+p[:,2:3]*Z)(np.asarray(p,float).reshape(-1,3))
   box('frame',at,LS0,LS1,-PL/2,PL/2,BT,RAILBOT);box('frame',at,LS0-.012,LS1+.012,-BW/2,BW/2,0.,BT)
   for s_,t in ((LS0+.05,.03),(LS1-.05,-.03)):
    stud('anchor',at,s_,t,.011,BT,BT+.002,16);stud('anchor',at,s_,t,.0098,BT+.002,BT+.010,6,rnd.uniform(0,1));stud('anchor',at,s_,t,.005,BT+.010,BT+.014,10);anchors+=1
  built.append((C,FLOOR,BV,BUV,BP,bins));ISLAND_LEGS.append((C,LEGS));note=note or (TOP,UNDER,R0,R1,S0,RIM,RI,RO,len(LEGS),anchors,FLOOR)
 TOP,UNDER,R0,R1,S0,RIM,RI,RO,nlegs,anchors,FLOOR=note
 # ---- Skins, one set for the four seats. Each knows how far a point is from its own tree, where on the ring, how high above its floor, and which way its face looks.
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);minus=lambda p,q:g.math('SUBTRACT',p,q);most=lambda p,q:g.math('MAXIMUM',p,q);least=lambda p,q:g.math('MINIMUM',p,q)
 def polar():
  tc=g.node('TexCoord');xyz=g.node('SeparateXYZ');g.L.new(tc.outputs['Object'],xyz.inputs[0]);x,y_,z=xyz.outputs[0],xyz.outputs[1],xyz.outputs[2];up=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],up.inputs[0])
  rad=g.math('SQRT',plus(times(x,x),times(y_,y_)));return rad,plus(g.math('ARCTAN2',y_,x),math.pi),z,up.outputs[2],g.math('DIVIDE',plus(times(up.outputs[0],x),times(up.outputs[1],y_)),rad)
 DUST=(.33,.30,.25,1)
 walnut=found[0][1][0].data.materials[0].copy();walnut.name='Island bench walnut';g=Nodes(walnut);rad,th,z,nz,nr=polar();col=g.colour();rough_=g.bs.inputs['Roughness'];rough=rough_.links[0].from_socket if rough_.is_linked else rough_.default_value
 top=g.span(nz,.85,.97,0.,1.,True);f_=g.math('FRACT',times(g.math('FRACT',g.math('DIVIDE',th,TAU)),N));near=times(times(least(f_,minus(1.,f_)),dth),rad)
 grime=times(g.span(plus(near,times(minus(g.noise(40.,3.,.6,(3,8,1)),.5),.006)),GAP/2+.0005,GAP/2+.011,1.,0.,True),top)
 sat=times(times(g.span(rad,S0+.05,S0+.15,0.,1.,True),g.span(g.noise(.9,3.,.6,(4,7,2)),.36,.62,.15,1.,True)),g.span(g.noise(14.,3.,.6,(6,2,5)),.25,.7,.55,1.,True))
 lip=times(g.span(rad,R1-.045,R1-.004,0.,1.,True),g.span(g.noise(3.1,3.,.6,(8,1,6)),.3,.62,.35,1.,True));worn=times(most(times(sat,.6),lip),top)
 inner=times(times(g.span(plus(rad,times(minus(g.noise(7.,3.,.6,(2,2,9)),.5),.06)),S0+.01,S0+.10,1.,0.,True),g.span(g.noise(31.,3.,.65,(5,3,3)),.35,.7,.3,1.,True)),top)
 end=g.span(g.math('ABSOLUTE',nr),.6,.85,0.,1.,True);rings=g.span(g.noise(260.,2.,.5,(7,7,1)),.3,.7,.42,.72)
 if isinstance(col,tuple):col=g.vec('SCALE',col[:3],scale=1.)
 # The figure of the wood from three metres off: streaks a finger wide and bands a hand wide that run along each slat, its own in every one.
 uv=g.node('UVMap');uv.uv_map='Grain';su=g.node('SeparateXYZ');g.L.new(uv.outputs[0],su.inputs[0]);who=g.node('Attribute',attribute_name='Piece').outputs['Fac']
 def streaks(along,across,shift):
  v=g.node('CombineXYZ');g.put(v,0,times(su.outputs[0],along));g.put(v,1,times(su.outputs[1],across));g.put(v,2,plus(times(who,37.),shift));w=g.node('TexNoise');g.put(w,'Scale',1.);g.put(w,'Detail',3.);g.put(w,'Roughness',.55);g.L.new(v.outputs[0],w.inputs['Vector']);return w.outputs[0]
 col=g.vec('SCALE',col,scale=times(g.span(streaks(1.,48.,0.),.3,.7,.84,1.16),g.span(streaks(.5,14.,5.),.3,.7,.91,1.09)))
 c2=g.mix(times(worn,.34),col,(.30,.215,.145,1));c2=g.mix(times(grime,.5),c2,(.028,.021,.016,1));c2=g.mix(times(inner,.5),c2,DUST);c2=g.mix(end,c2,g.vec('SCALE',col,scale=rings))
 r2=plus(minus(plus(rough,plus(times(inner,.22),times(end,.16))),times(worn,.13)),times(grime,.08));edge=g.node('Bevel',samples=4);edge.inputs[0].default_value=.125*in_
 g.set(Base_Color=c2,Roughness=r2)
 if g.bs.inputs['Normal'].is_linked and 'Normal' in g.bs.inputs['Normal'].links[0].from_node.inputs:g.L.new(edge.outputs[0],g.bs.inputs['Normal'].links[0].from_node.inputs['Normal'])
 else:g.set(Normal=edge.outputs[0])
 def skin_of(name):m=b.data.materials.new(name);return m,Nodes(m)
 paint=(.0194,.0284,.0331);old=found[0][2][0].data.materials[0];bs=next((n for n in old.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if old.use_nodes else None
 if bs and not bs.inputs['Base Color'].is_linked:paint=tuple(bs.inputs['Base Color'].default_value)[:3]
 steel,g=skin_of('Island bench steel');rad,th,h,nz,nr=polar();cloud=g.noise(3.,4.,.6,(5,2,8));fine=g.noise(900.,2.,.5,(3,6,1))
 dust=times(g.span(nz,.5,.95,0.,1.,True),g.span(g.noise(11.,3.,.6,(7,5,2)),.25,.7,.5,1.,True));scuff=times(times(g.span(h,.012,.13,1.,0.,True),g.span(h,.009,.012,0.,1.,True)),g.span(g.noise(38.,3.,.6,(1,9,4)),.55,.70,0.,1.,True))
 chip=times(g.span(h,.006,.0085,0.,1.,True),times(g.span(h,.0085,.011,1.,0.,True),g.span(g.noise(210.,2.,.5,(8,8,3)),.65,.71,0.,1.,True)))
 col=g.vec('SCALE',paint,scale=times(g.span(cloud,.3,.7,.88,1.12),g.span(fine,.3,.7,.95,1.05)));col=g.mix(times(scuff,.3),col,(.12,.12,.12,1));col=g.mix(chip,col,(.30,.29,.28,1));col=g.mix(times(dust,.26),col,DUST)
 edge=g.node('Bevel',samples=2);edge.inputs[0].default_value=.001
 g.set(Base_Color=col,Roughness=plus(g.span(cloud,.3,.7,.38,.48),times(dust,.3)),Metallic=chip,Normal=g.bump(minus(times(fine,.1),times(chip,.5)),.3,.0004,under=edge.outputs[0]))
 zinc=b.data.materials.get('Lounge bench anchors') or b.data.materials.get('Tool board screws')
 if not zinc:
  zinc,g=skin_of('Island bench anchors');cloud=g.noise(90.,3.,.6,(3,3,8));g.set(Base_Color=g.vec('SCALE',(.50,.50,.51),scale=g.span(cloud,.3,.7,.8,1.12)),Metallic=1.,Roughness=g.span(cloud,.3,.7,.30,.46))
 # ---- The walk's boards and slabs go, the benches come: each stands at its own island, on its own floor.
 gone=0;masks={}
 for C,wood,legs,size in found:
  for o,ok,_ in (wood,legs):masks[o.name]=masks[o.name]|ok if o.name in masks else ok.copy()
 for name,ok in masks.items():
  o=b.data.objects[name];faces=[p.index for p in o.data.polygons if all(ok[v] for v in p.vertices)]
  bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in faces],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update();gone+=len(faces)
 made=0;skins=dict(frame=steel,anchor=zinc)
 for n_,(C,FLOOR_,BV,BUV,BP,bins) in enumerate(built):
  here=Matrix.Translation((float(C[0]),float(C[1]),FLOOR_));V=np.concatenate(BV);me=mesh_of('Island bench %d slats'%n_,V,np.arange(len(V)).reshape(-1,4),np.concatenate(BUV));me.uv_layers[0].name='Grain';me.attributes.new('Piece','FLOAT','FACE').data.foreach_set('value',np.asarray(BP,np.float32));stand(me,walnut,here,'Island bench %d slats'%n_);made+=len(BV)
  for name,B in bins.items():
   me=b.data.meshes.new('Island bench %d %s'%(n_,name));me.from_pydata(np.concatenate(B['V']).tolist(),[],B['F']);me.update();stand(me,skins[name],here,'Island bench %d %s'%(n_,name));made+=len(B['F'])
 print('ISLAND SEATS round the trees of %d islands: %d slats of walnut %.0f mm thick, %.0f mm wide at the bed and %.0f mm at the front, %.3f to %.2f m from the tree (the walk: %d boards from %.2f m), %.1f mm short of the stone rim at %.2f m, a gap of %.1f mm, the seat %.0f mm deep and %.0f mm above the floor, which is %.0f mm up; two rails of %.0f x %.1f mm flat bar at %.2f and %.2f m; %d legs of %.1f mm plate on base plates of %.0f x %.1f mm with %d anchors; %d faces for %d taken out'%(len(built),N,(TOP-UNDER)*1000,(TAU*S0/N-GAP)*1000,(TAU*R1/N-GAP)*1000,S0,R1,len(found[0][1][2])//24,R0,(S0-RIM)*1000,RIM,GAP*1000,(R1-S0)*1000,TOP*1000,FLOOR*1000,RW*1000,RT*1000,RI,RO,nlegs,PL*1000,BW*1000,BT*1000,anchors,made,gone),flush=True)

ISLAND_LEGS=[]   # where the legs of each island's seat stand, as angles round its tree: real_islands fills it and real_beds reads it
def real_beds():
 # The stone beds of the four planted islands of the Commons: the bed of the cherry tree is the middle of the first
 # look of a visitor at `gallery`, 3.5 m off and below the eye, behind the seat that real_islands builds. The walk
 # turns each bed as one drum 44 cm high without a joint, 1.66 m from the tree at the foot and 1.62 m at the top, and
 # lays a flat ring 26 cm wide on it for a rim, a sheet without thickness that hangs 6 mm above the drum and juts
 # 4 cm out past its top (commons.js). So the rim read as a strip of pale paper round the mulch. Here each bed is a
 # ring of precast concrete in lengths, of the same make as the lounge's (real_planter, which names the maker's pages
 # and the bulletins on joints), at the walk's place and to the walk's height:
 #   lengths  five, 72 degrees each, 2.09 m along the foot, as long as the maker's own (URBASTYLE, Planter Round:
 #            six elements to a ring 4 m across; its circular bench has 5 parts at 3 m and 6 at 4 m). One section all
 #            the way: an outer face that stands plumb at the foot of the walk's drum, which is also the outer edge
 #            of the walk's ring, so the top is as wide as that ring, 26 cm, and the slats of the seat still stop
 #            1/2 in short of the stone; both top arrises rounded to 3/4 in. No two lengths stand to the same hair
 #   joints   3/8 in between two lengths, up the face and across the top, closed with grey sealant that sits 3 mm
 #            back, as at the lounge. Each island has them at its own places, none behind a leg of its seat. A bead
 #            of the same sealant runs round the foot, on the floor, which is found by a ray beside each bed
 # Wear and weather are colour, shine and relief in the skin, one for the four beds, which knows where a point lies
 # round its own tree: every length a shade apart, sand and small stones at the surface, dirt beside each joint and
 # in a streak down the face under it, damp patches, soil washed onto the top from the bed and crumbs of bark on it,
 # the outer half of the top smoother where hands and cups rest behind the seat, small chips along the arrises, dust
 # at the foot and a few dark marks of heels low on the face. The five, the plumb face, the 3/4 in, the 3/8 in and
 # every mark are this lane's: no sheet gives them. A bed that is not as the walk has it stays the walk's, and the
 # run says so. WITHOUT=beds leaves all four as the walk has them, to compare.
 if 'beds' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;TAU=2*math.pi;K=12.7/math.sqrt(2);Z=np.array((0.,0.,1.))
 def world(o):
  me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);return co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get();found=[]
 for C0 in ((K,-K),(-K,-K),(-K,K),(K,K)):
  why='no cast stone stands round the tree'
  for o in b.data.objects:
   if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Cast stone'):continue
   co=world(o);r_=np.hypot(co[:,0]-C0[0],co[:,1]-C0[1]);ok=(r_<1.9)&(co[:,2]>-.1)&(co[:,2]<.6)
   if ok.sum()<200:continue
   z_=co[ok,2];rr=r_[ok];BASE=float(z_.min());TOP=float(z_.max());rim=rr[np.abs(z_-TOP)<.002];mid=(z_>BASE+.002)&(z_<TOP-.002)
   if not mid.any() or len(rim)<8:why='its drum or its ring is not there';break
   LID=float(z_[mid].max());R_IN=float(rim.min());R_RING=float(rim.max());R_BOT=float(rr[np.abs(z_-BASE)<.002].max());R_TOP=float(rr[np.abs(z_-LID)<.002].max())
   if not (.3<TOP-BASE<.6 and 0<TOP-LID<.05 and .15<R_RING-R_IN<.45 and R_IN+.12<R_TOP<=R_BOT<R_TOP+.12 and abs(R_RING-R_BOT)<.03):why='its sizes are not the walk\'s (%.3f %.3f %.3f | %.3f %.3f %.3f %.3f)'%(BASE,LID,TOP,R_IN,R_TOP,R_BOT,R_RING);break
   # The floor beside the bed, between the stone and the base plates of the seat.
   FL=[]
   for A in np.arange(12)*TAU/12+.13:
    hit,loc,*_=s.ray_cast(dep,Vector((C0[0]+(R_BOT+.02)*math.cos(A),C0[1]+(R_BOT+.02)*math.sin(A),BASE+.3)),Vector((0,0,-1)))
    if hit and BASE-.05<loc.z<BASE+.08:FL.append(float(loc.z))
   why=None;found.append((C0,o,ok,float(np.median(FL)) if FL else BASE,BASE,TOP,R_IN,max(R_BOT,R_RING),R_TOP));break
  if why:print('ISLAND BED not found at %.1f, %.1f: the stone bed of this island in commons.js has changed (%s), so it stays as the walk draws it'%(C0[0],C0[1],why),flush=True)
 if not found:return
 N=5;JOINT=.375*in_;RHO=.75*in_;SET=.003;DR,DZ=.0015,.001;SUNK=.004;DROP=.03;rnd=np.random.default_rng(29);steps=round(360/N);M_=360;tt=np.arange(M_)*TAU/M_
 # The mulch: the walk's mound, 30 mm lower, so that it lies an inch and a half under the top and the inner face of the stone shows.
 sunk=0
 for o in b.data.objects:
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Mulch'):continue
  me=o.data;co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);M=np.array(o.matrix_world);w=co.astype(np.float64)@M[:3,:3].T+M[:3,3];down=np.linalg.inv(M[:3,:3])@np.array((0.,0.,-DROP));moved=False
  for C0,_,_,_,BASE,TOP,R_IN,_,_ in found:
   ok=(np.hypot(w[:,0]-C0[0],w[:,1]-C0[1])<R_IN+.05)&(w[:,2]>TOP-.05)&(w[:,2]<TOP+.12)
   if ok.any():co[ok]+=down.astype(np.float32);sunk+=1;moved=True
  if moved:me.vertices.foreach_set('co',co.ravel());me.update()
 def ring(sec,a,along=0.):
  # A section stood at an angle round the tree, moved `along` the ring so that the end of a length is one flat plane.
  e=np.array((math.cos(a),math.sin(a),0.));f=np.array((-e[1],e[0],0.));return sec[:,0:1]*e+along*f+sec[:,1:2]*Z
 built=[];note=None
 for C0,o,ok,FLOOR,BASE,TOP,R_IN,R_OUT,R_TOP in found:
  top_=TOP-FLOOR
  def section(dr=0.,dz=0.,back=0.):
   # A length cut across, from its outer foot up the plumb face, over both rounded arrises and down the inner face:
   # (metres from the tree, height above the floor). `back` sets the whole skin that far in, for the sealant.
   t=top_+dz-back;rho=RHO-back;zc=t-rho;ro=R_OUT+dr-back-rho;ri=R_IN+dr+back+rho
   out=[(R_OUT+dr-back,-SUNK)]+[(ro+rho*math.cos(q),zc+rho*math.sin(q)) for q in np.linspace(0,math.pi/2,7)]
   return np.array(out+[(ri+rho*math.cos(q),zc+rho*math.sin(q)) for q in np.linspace(math.pi/2,math.pi,7)]+[(R_IN+dr+back,-SUNK)])
  V,F,P=[],[],[];n=0
  def sweep(rings,tag):
   # Rings of one section, one after the other round the tree, closed at both ends.
   nonlocal n
   m=len(rings[0])
   for i in range(len(rings)-1):
    for p in range(m):q=(p+1)%m;F.append((n+i*m+p,n+(i+1)*m+p,n+(i+1)*m+q,n+i*m+q));P.append(tag)
   F.append(tuple(n+p for p in range(m)));F.append(tuple(n+(len(rings)-1)*m+p for p in reversed(range(m))));P.extend((tag,tag))
   V.extend(rings);n+=len(rings)*m
  for j in range(N):
   a0,a1=j*TAU/N,(j+1)*TAU/N;sec=section(rnd.uniform(-DR,DR),rnd.uniform(-DZ,DZ));h0,h1=JOINT/2+rnd.uniform(-.0006,.0006,2)
   sweep([ring(sec,a0,h0)]+[ring(sec,a) for a in np.linspace(a0,a1,steps+1)[1:-1]]+[ring(sec,a1,-h1)],rnd.uniform())
  VS,FS,PS=V,F,P;V,F,P=[],[],[];n=0
  seal=section(back=SET)
  for j in range(N):sweep([ring(seal,j*TAU/N,-JOINT/2-.0008),ring(seal,j*TAU/N,JOINT/2+.0008)],0.)
  # The bead round the foot, on the floor: a cove 3/8 in wide.
  cove=((R_OUT-.002,.0035),(R_OUT+.004,.0016),(R_OUT+JOINT,.0004))
  for A,B_ in zip(cove,cove[1:]):
   V.extend([np.stack([p[0]*np.cos(tt),p[0]*np.sin(tt),np.full(M_,p[1])],1) for p in (A,B_)]);F.extend((n+p,n+(p+1)%M_,n+M_+(p+1)%M_,n+M_+p) for p in range(M_));n+=2*M_
  # Where the joints stand: at this island's own places, as far from the legs of its seat as a throw of 48 finds.
  legs=next((L for Cq,L in ISLAND_LEGS if math.hypot(Cq[0]-C0[0],Cq[1]-C0[1])<.5),None);clear=lambda p:min(abs((p+j*TAU/N-A+math.pi)%TAU-math.pi) for j in range(N) for A in legs)
  PHASE=max(rnd.uniform(0,TAU/N,48).tolist(),key=clear) if legs else float(rnd.uniform(0,TAU/N))
  built.append((C0,FLOOR,PHASE,VS,FS,PS,V,F));note=note or (top_,R_IN,R_OUT,R_TOP,FLOOR-BASE,math.degrees(clear(PHASE)) if legs else -1.)
 top_,R_IN,R_OUT,R_TOP,UP,CLEAR=note
 # ---- Skins, one set for the four beds. Each knows how far a point is from its own tree, how far along the ring from the nearest joint, how high above its floor, and which way its face looks.
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);minus=lambda p,q:g.math('SUBTRACT',p,q);most=lambda p,q:g.math('MAXIMUM',p,q);least=lambda p,q:g.math('MINIMUM',p,q)
 def polar():
  tc=g.node('TexCoord');xyz=g.node('SeparateXYZ');g.L.new(tc.outputs['Object'],xyz.inputs[0]);x,y_,z=xyz.outputs[0],xyz.outputs[1],xyz.outputs[2];up=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],up.inputs[0])
  rad=g.math('SQRT',plus(times(x,x),times(y_,y_)));th=g.math('ARCTAN2',y_,x);f_=g.math('FRACT',g.math('DIVIDE',th,TAU/N));return rad,th,z,up.outputs[2],times(times(least(f_,minus(1.,f_)),TAU/N),rad)
 def at(a,c_,d):v=g.node('CombineXYZ');g.put(v,0,a);g.put(v,1,c_);g.put(v,2,d);return v.outputs[0]
 DUST=(.33,.30,.25,1);stone=found[0][1].data.materials[0].copy();stone.name='Island bed stone';g=Nodes(stone);rad,th,h,nz,near=polar();col=g.colour()
 rough_=g.bs.inputs['Roughness'];rough=rough_.links[0].from_socket if rough_.is_linked else rough_.default_value
 if isinstance(col,tuple):col=g.vec('SCALE',col[:3],scale=1.)
 top=g.span(nz,.55,.9,0.,1.,True);face=minus(1.,top);arris=times(g.span(nz,.2,.45,0.,1.,True),g.span(nz,.8,.95,1.,0.,True));who=g.node('Attribute',attribute_name='Piece').outputs['Fac']
 # Sand and small stones at the surface of the cast, a shade to each length, and clouds from the mould.
 sand=g.span(g.noise(520.,2.,.5,(1,4,7)),.3,.7,.93,1.07);dark=g.span(g.noise(170.,2.,.5,(6,1,3)),.66,.72,1.,.74,True);pale=g.span(g.noise(210.,2.,.5,(2,9,5)),.68,.74,1.,1.16,True)
 cloud=times(g.span(g.noise(3.2,4.,.6,(4,6,1)),.3,.7,.93,1.07),g.span(g.noise(13.,3.,.6,(7,7,3)),.3,.7,.96,1.04))
 col=g.vec('SCALE',col,scale=times(times(times(g.span(who,0.,1.,.93,1.07),sand),times(dark,pale)),cloud))
 # Dirt beside each joint, and in a streak down the face under it; damp patches on the top.
 wav=times(minus(g.noise(34.,3.,.6,(3,8,1)),.5),.014);grime=times(g.span(plus(near,wav),JOINT/2,JOINT/2+.028,1.,0.,True),g.span(g.noise(6.,3.,.6,(5,5,2)),.3,.7,.35,1.,True))
 run=times(times(g.span(plus(near,times(wav,2.5)),JOINT/2,JOINT/2+.06,1.,0.,True),face),g.span(g.noise(1.,3.,.6,at=at(times(near,90.),times(h,5.),who)),.35,.65,.2,1.,True))
 damp=times(top,g.span(g.noise(2.1,4.,.6,(8,2,2)),.44,.66,0.,1.,True))
 # Soil washed out of the bed onto the top, and crumbs of bark; the outer half of the top smoother where hands and cups rest.
 soil=times(times(top,g.span(plus(rad,times(minus(g.noise(9.,3.,.6,(2,2,9)),.5),.09)),R_IN+.02,R_IN+.16,1.,0.,True)),g.span(g.noise(31.,3.,.65,(5,3,3)),.3,.7,.25,1.,True))
 crumb=times(times(top,g.span(plus(rad,times(minus(g.noise(5.,3.,.6,(7,1,4)),.5),.16)),R_IN+.03,R_IN+.19,1.,0.,True)),g.span(g.noise(120.,2.,.5,(4,4,9)),.66,.70,0.,1.,True))
 hands=times(times(top,g.span(rad,R_OUT-.17,R_OUT-.05,0.,1.,True)),g.span(g.noise(1.4,3.,.6,(3,3,1)),.4,.62,0.,1.,True))
 chip=times(arris,g.span(g.noise(75.,2.,.5,(9,6,2)),.70,.76,0.,1.,True))
 # The inner face above the mulch: damp soil on it, more of it low down.
 inside=times(times(g.span(rad,R_IN+.012,R_IN+.03,1.,0.,True),g.span(nz,.75,.95,1.,0.,True)),times(g.span(h,top_-.045,top_-.004,1.,.25,True),g.span(g.noise(26.,3.,.6,(6,3,9)),.3,.7,.45,1.,True)))
 # Low on the face, under the seat: dust at the foot and the dark marks heels leave.
 foot=times(face,g.span(plus(h,times(minus(g.noise(14.,3.,.6,(1,7,7)),.5),.03)),.0,.06,1.,0.,True))
 heel=times(times(times(face,g.span(h,.012,.035,0.,1.,True)),g.span(h,.10,.24,1.,0.,True)),g.span(g.noise(1.,3.,.55,at=at(times(times(th,R_OUT),13.),times(h,95.),.5)),.68,.74,0.,1.,True))
 c2=g.mix(times(damp,.22),col,g.vec('SCALE',col,scale=.78));c2=g.mix(times(grime,.42),c2,(.085,.08,.07,1));c2=g.mix(times(run,.3),c2,(.10,.095,.085,1));c2=g.mix(times(soil,.55),c2,(.17,.125,.085,1))
 c2=g.mix(chip,c2,g.vec('SCALE',col,scale=1.22));c2=g.mix(times(foot,.32),c2,DUST);c2=g.mix(times(heel,.45),c2,(.03,.03,.032,1));c2=g.mix(times(inside,.6),c2,(.12,.085,.058,1));c2=g.mix(crumb,c2,(.045,.03,.02,1))
 r2=minus(plus(rough,plus(times(soil,.06),times(grime,.05))),plus(times(damp,.07),times(hands,.12)));under=g.bs.inputs['Normal'].links[0].from_socket if g.bs.inputs['Normal'].is_linked else None
 g.set(Base_Color=c2,Roughness=r2,Normal=g.bump(minus(times(crumb,1.),times(chip,.6)),.6,.0025,under=under))
 sealant=b.data.materials.get('Lounge bed sealant')
 if not sealant:
  sealant=b.data.materials.new('Island bed sealant');g=Nodes(sealant);cloud=g.noise(60.,3.,.6,(3,3,8));grit=g.span(g.noise(240.,2.,.5,(5,2,6)),.62,.72,0.,1.,True)
  g.set(Base_Color=g.mix(times(grit,.5),g.vec('SCALE',(.200,.196,.186),scale=g.span(cloud,.3,.7,.8,1.15)),DUST),Roughness=plus(g.span(cloud,.3,.7,.42,.58),times(grit,.2)),Metallic=0.)
 # ---- The walk's drums and rings go, the lengths come: each ring stands at its own island, on its own floor, turned to its own joints.
 gone=0;masks={}
 for C0,o,ok,*_ in found:masks[o.name]=masks[o.name]|ok if o.name in masks else ok.copy()
 for name,ok in masks.items():
  o=b.data.objects[name];faces=[p.index for p in o.data.polygons if all(ok[v] for v in p.vertices)]
  bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in faces],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update();gone+=len(faces)
 made=0
 for n_,(C0,FLOOR,PHASE,VS,FS,PS,V,F) in enumerate(built):
  here=Matrix.Translation((float(C0[0]),float(C0[1]),FLOOR))@Matrix.Rotation(PHASE,4,'Z')
  me=b.data.meshes.new('Island bed %d lengths'%n_);me.from_pydata(np.concatenate(VS).tolist(),[],FS);me.update();me.attributes.new('Piece','FLOAT','FACE').data.foreach_set('value',np.asarray(PS,np.float32));stand(me,stone,here,'Island bed %d lengths'%n_)
  me=b.data.meshes.new('Island bed %d sealant'%n_);me.from_pydata(np.concatenate(V).tolist(),[],F);me.update();stand(me,sealant,here,'Island bed %d sealant'%n_);made+=len(FS)+len(F)
 print('ISLAND BEDS of %d islands: %d lengths of precast concrete each, %.2f m along the foot, %.0f mm above the floor, which is %.0f mm up; the top %.0f mm wide, from %.3f m to %.3f m from the tree, on a plumb face (the walk\'s drum leaned in to %.3f m), arrises rounded to %.0f mm; joints of %.1f mm with sealant %.0f mm back and a bead round the foot, the nearest joint %.1f degrees from a leg of the seat; the mulch of %d mounds %.0f mm lower; %d faces for %d taken out'%(len(built),N,TAU*R_OUT/N,top_*1000,UP*1000,(R_OUT-R_IN)*1000,R_IN,R_OUT,R_TOP,RHO*1000,JOINT*1000,SET*1000,CLEAR,sunk,DROP*1000,made,gone),flush=True)

def mounds():
 # The mounds of mulch the walk draws in the planted beds of the Commons, as they lie now: the middle, how far out the
 # mound runs, its height at the rim and in the middle, and its mesh with the points that belong to it.
 K=12.7/math.sqrt(2);found=[]
 for o in b.data.objects:
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Mulch'):continue
  n=len(o.data.vertices);co=np.empty(n*3,np.float32);o.data.vertices.foreach_get('co',co);M=np.array(o.matrix_world);w=co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
  for C,far in (((0.,0.),2.6),((K,-K),1.6),((-K,-K),1.6),((-K,K),1.6),((K,K),1.6)):
   r=np.hypot(w[:,0]-C[0],w[:,1]-C[1]);ok=r<far
   if ok.sum()<60:continue
   R=float(r[ok].max());found.append((C,R,float(np.median(w[ok&(r>R-.01),2])),float(w[ok&(r<.02),2].max()),o,ok))
 return found
FOOT=None   # the foot of the oak in the lounge as real_trunk built it: its middle, the bare soil round it, how far out it stands at an angle, and its points low down. real_mulch lays the bark round it and over its roots
def real_trunk():
 # The trunk of the oak in the lounge, and how it goes into the ground: the middle of the first look at `detail`, 4.5 m
 # from the eye. The walk's tree (exhibits/props/oak.bin, made with ez-tree) has for a trunk a pipe with seven flat
 # sides, 41 cm across at the foot, that runs dead straight into the mulch, 14 cm deep, with one picture of bark round
 # it stretched to five times its height. So it read as a post stuck in a brown sheet, which is how a tree looks that
 # is planted wrong (NC State Extension, Trunk Flare: "If your tree goes straight into the ground like a telephone
 # pole, the trunk flare is buried too deep."). Its leaves have the rounded lobes of a white oak, so that is the bark
 # it gets here (NC State Extension on Quercus alba: "whitish or light ashy gray, scaly. shallowly furrowed and
 # divided into flat narrow plates or vertical blocks"):
 #   trunk  on the walk's axis and to the walk's thickness at every height (33 cm at breast height), up to 3.35 m, deep
 #          in the leaves; a hair out of round and out of line. Its bark is a mesh, a point every 2 by 4 mm: furrows
 #          at five sizes that run up the trunk, part and meet again, the long ones deepest, flat tops between them,
 #          and those broken across into blocks some 3 cm wide and 10 cm high, each at its own height and a little
 #          loose at its lower edge; and three round scars where limbs were taken off, with the rim of callus that
 #          closes over a cut
 #   foot   the trunk widens over the last half metre into six main roots, no two alike, that run out into the ground
 #          (the same page: "where the trunk meets the ground and flares out as the trunk transitions into the root
 #          system", "You should be able to see the trunk flare and even the top of the major roots coming off of the
 #          trunk."), and stands in bare soil 9 cm lower than the mulch stood against the pipe
 #   skin   ashy grey on the plates, a shade apart from plate to plate, dark in the furrows, green with algae low
 #          down on the side away from the sun, pale spots of lichen, soil splashed up the lowest hand's width
 # The limbs keep the walk's shape and picture, with the bark at its true height and in the same grey. Not from a
 # document: every measure of block, furrow, scar and root and the colours beyond "light ashy gray"; the pages that
 # were read name no size for a flare. An eye more than 30 m from the tree keeps the pipe. WITHOUT=trunk leaves it, to compare.
 global FOOT
 if 'trunk' in os.getenv('WITHOUT',''):return
 if math.hypot(stop['eye'][0],stop['eye'][2])>30.:return   # from the air, the roof and the halls it is a few dots wide
 TAU=2*math.pi;o=next((o for o in b.data.objects if o.type=='MESH' and o.name.startswith('Piece oak') and o.data.name.startswith('oak 0') and math.hypot(o.matrix_world.translation.x,o.matrix_world.translation.y)<.3 and -.4<o.matrix_world.translation.z<.3),None)
 bed=next((m for m in mounds() if math.hypot(*m[0])<.3),None);TOPR=5
 if o:
  n=len(o.data.vertices);co=np.empty(n*3,np.float32);o.data.vertices.foreach_get('co',co);M=np.array(o.matrix_world);w=co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
  q=w[:8*(TOPR+2)].reshape(-1,8,3);mid=q[:,:7].mean(1);rad=np.linalg.norm(q-mid[:,None],axis=2)
 if not o or not bed or np.ptp(q[:,:,2],axis=1).max()>.02 or np.ptp(rad,axis=1).max()>.01 or np.hypot(*(mid-mid[0])[:,:2].T).max()>.03:print('TRUNK not found: the oak of the lounge or its bed in commons.js has changed, so it stays as the walk draws it',flush=True);return
 C=mid[0,:2];ZZ=mid[:TOPR+1,2];RR=rad[:TOPR+1].mean(1);SOIL=bed[2]+.002;HT=ZZ[-1]-SOIL;N=576;th=np.arange(N)*TAU/N;rnd=np.random.default_rng(57)
 wrap=lambda a:(a+math.pi)%TAU-math.pi;ease=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0.,1.))
 # Six roots: where each leaves the trunk, how far it swells the foot, over what height and how broad, and how far it runs on just over the soil.
 ROOTS=np.radians([22.,-37.,-104.,-162.,130.,79.]);A1=np.array((.100,.082,.112,.074,.095,.070));L1=np.array((.20,.16,.23,.15,.19,.17));S1=np.array((.33,.30,.35,.30,.33,.28))
 A2=np.array((.27,.17,.30,.20,.24,.15));L2=np.array((.050,.042,.055,.044,.048,.040));S2=np.array((.185,.165,.20,.17,.18,.16));BEND=np.array((.16,-.22,-.14,.2,.18,-.12))
 def foot(h,t,run=1.):
  out=.036*np.exp(-h/.24)
  for a,p,l,g_,p2,l2,g2,bd in zip(ROOTS,A1,L1,S1,A2,L2,S2,BEND):e2=np.exp(-h/l2);d=wrap(t-a-bd*np.minimum(e2,1.4));out=out+p*np.exp(-h/l)*np.exp(-(d/g_)**2)+run*p2*e2*np.exp(-(d/g2)**2)
  return out
 # Rows of points up the trunk, 4 mm apart along the longest root and up the bark above it.
 fine=np.linspace(-.05,HT,24000);far=np.interp(fine+SOIL,ZZ,RR)+.10*np.exp(-fine/.2)+.26*np.exp(-fine/.05);run_=np.concatenate([[0.],np.cumsum(np.hypot(np.diff(fine),np.diff(far)))]);h=np.interp(np.arange(0.,run_[-1],.0038),run_,fine);h[-1]=HT;J=len(h)
 H_,T_=np.meshgrid(h,th,indexing='ij');R0=np.interp(H_+SOIL,ZZ,RR);still=ease(H_/.5)*(1-ease((H_-2.35)/.7))
 R=R0*(1+(.016*np.sin(2*T_+.7+.8*H_)+.011*np.sin(3*T_-1.1*H_+1.)+.006*np.sin(5*T_+2.*H_))*(1-ease((H_-2.7)/.5)))+foot(H_,T_)
 bump=np.zeros_like(R);scarred=np.zeros_like(R)
 for a,hh,p in ((-1.62,1.42,.052),(-.15,1.98,.043),(2.3,1.7,.05)):
  # Where a limb was taken off: a swelling, the rim of callus round the cut, and the cut sunk inside it.
  k=np.hypot(wrap(T_-a)*R0,(H_-hh)*.86)/p;bump+=.010*np.exp(-(k/1.8)**2)+.012*np.exp(-((k-1.)/.30)**2)-.012*np.exp(-(k/.62)**4);scarred=np.maximum(scarred,np.exp(-(k/1.12)**6))
 R=R+bump
 P=np.stack([C[0]+.012*np.sin(1.9*H_+.6)*still+R*np.cos(T_),C[1]+.013*np.sin(1.4*H_+2.1)*still+R*np.sin(T_),H_+SOIL],-1)
 dt=(np.roll(P,-1,1)-np.roll(P,1,1));dh=np.gradient(P,axis=0);nor=np.cross(dt,dh);nor/=np.maximum(np.linalg.norm(nor,axis=-1,keepdims=True),1e-9)
 along=np.concatenate([np.zeros((1,N)),np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=-1),0)]);along=along-along[-1:]+along[-1].max();RB=.185;U=T_*RB   # measured from the top down, so the plates lie level round the trunk and only stretch out over the roots
 def waves(seed,n,kmax,wmax):
  # A slow wander that closes round the trunk.
  r_=np.random.default_rng(seed);return sum(np.sin(r_.integers(1,kmax+1)*r_.choice((-1,1))*T_+r_.uniform(-wmax,wmax)*along+r_.uniform(0,TAU)) for _ in range(n))/math.sqrt(n/2)
 def plates(u,v,cu,cv,seed,jit=.86):
  # Bark as cells, one to a plate: how far a point is from the nearest seam between two of them, whether that seam runs
  # up the trunk (1) or across it (0), two numbers of the plate's own, and where on its plate the point lies.
  r_=np.random.default_rng(seed);nu=max(3,round(TAU*RB/cu));cu=TAU*RB/nu;nv=int(v.max()/cv)+6;tab=r_.random((nu,nv,4));shift=r_.random(nu);SQ=.72*cv/cu;iu=np.floor(u/cu).astype(int);pu,pv,wa,wb=[],[],[],[]
  for du in (-1,0,1):
   ju=iu+du;col=ju%nu;j0=np.floor(v/cv-shift[col]).astype(int)
   for dv in (-1,0,1):
    x=tab[col,(j0+dv)%nv];pu.append(((ju+.5+jit*(x[...,0]-.5))*cu-u).astype(np.float32));pv.append(((j0+dv+.5+shift[col]+jit*(x[...,1]-.5))*cv-v).astype(np.float32));wa.append(x[...,2].astype(np.float32));wb.append(x[...,3].astype(np.float32))
  pu,pv,wa,wb=map(np.stack,(pu,pv,wa,wb));d2=pu**2+(pv/SQ)**2;k=d2.argmin(0)[None];take=lambda a:np.take_along_axis(a,k,0)
  au,av=take(pu),take(pv);du,dv=pu-au,pv-av;f=d2-take(d2);dist=f/np.maximum(2*np.sqrt(du**2+(dv/SQ**2)**2),1e-9);np.put_along_axis(dist,k,1e9,0);m=dist.argmin(0)[None]
  pick=lambda a:np.take_along_axis(a,m,0)[0];side=np.abs(pick(du))/np.sqrt(pick(du)**2+(pick(dv)/SQ)**2+1e-12);return pick(dist),side**2,take(wa)[0],take(wb)[0],-au[0]/cu,-av[0]/cv
 def grain(u,v,cu,cv,seed):
  # A smooth noise with a grain up the trunk, cu wide and cv high, that closes round it. Where it passes through nought lies a furrow.
  r_=np.random.default_rng(seed);nu=max(3,round(TAU*RB/cu));x=u/(TAU*RB/nu);y=(v-v.min())/cv;nv=int(y.max())+3;tab=r_.normal(size=(nu,nv));i=np.floor(x).astype(int);j=np.floor(y).astype(int);fx,fy=x-i,y-j;sx,sy=(f*f*f*(f*(f*6-15)+10) for f in (fx,fy))
  return (tab[i%nu,j]*(1-sx)+tab[(i+1)%nu,j]*sx)*(1-sy)+(tab[i%nu,j+1]*(1-sx)+tab[(i+1)%nu,j+1]*sx)*sy
 u=U+.0085*waves(1,7,5,6.)+.0024*waves(2,9,22,30.);v=along+.02*waves(3,7,6,14.);deep=np.clip(.95+.22*waves(4,8,7,10.),.6,1.3)
 # Furrows at four sizes, the long ones deepest, with flat tops between them; blocks a finger high or a hand high, each at its own height and loose at its lower edge.
 step=np.maximum(np.gradient(along,axis=0),1e-6)
 def furrow(D,cu,cv,seed,share,wide):
  # As deep as D where the noise is nought, up to the flat within a share of the noise, and no wider than `wide` to a side.
  f=grain(u,v,cu,cv,seed);far_=np.abs(f)/np.maximum(np.hypot((np.roll(f,-1,1)-np.roll(f,1,1))/(2*TAU*RB/N),np.gradient(f,axis=0)/step),1e-6);return D*(1-np.clip(np.maximum(np.abs(f)/share,far_/wide),0.,1.))**1.2
 cut=sum(furrow(*k) for k in ((.0110,.029,.40,21,.44,.021),(.0070,.022,.26,26,.44,.015),(.0046,.0135,.15,22,.52,.010),(.0025,.0078,.075,23,.7,.007),(.0012,.0048,.036,24,1.,.005)))*deep
 d,side,who,lean,lu,lv=plates(u,v,.031,.105,11);crack=(1-ease(d/(.0022*side+.0036*(1-side))))*(.0012*side+.0060*(1-side));flat=np.clip(1-cut/.0085,0.,1.)
 seam=np.maximum(cut,crack);who2=np.clip(.5+.35*grain(u,v,.012,.045,25),0.,1.);scale=np.clip(cut/.0060,0.,1.)
 grit=rnd.normal(size=(J,N)).astype(np.float32)
 for ax,ks in ((0,(-2,-1,0,1,2)),(1,(-1,0,1))):grit=sum(np.roll(grit,k,ax) for k in ks)/len(ks)
 grit/=grit.std();rel=-seam+flat*((who-.5)*.0050+(lean-.5)*lu*.0100+np.clip(-lv-.08,0.,.5)*.0130*lean+(who2-.5)*.0022)+grit*.0005
 calm=(1-.55*np.clip((R-R0-.11)/.18,0.,1.))*(1-.75*scarred)*(1-ease((H_-HT+.14)/.12));P=P+nor*(rel*calm)[...,None]
 # The skin of bark ends inside the walk's own trunk, where the leaves hide it.
 P[-1,:,:2]=C+(P[-1,:,:2]-C)*.93
 ix=np.arange(J*N).reshape(J,N);nx=np.roll(ix,-1,1);F=np.stack([ix[:-1],nx[:-1],nx[1:],ix[1:]],-1).reshape(-1,4);me=mesh_of('Oak trunk',P.reshape(-1,3),F);me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
 for name,a in (('Furrow',np.clip((seam-.0022)/.0105,0.,1.)**1.15*(1-.8*scarred)),('Plate',who),('Scale',np.clip(.55*scale+.6*(who2-.5),0.,1.)),('Up',H_),('Scar',scarred),('Out',R-R0)):me.attributes.new(name,'FLOAT','POINT').data.foreach_set('value',np.asarray(a,np.float32).ravel())
 # ---- The skin.
 bark=b.data.materials.new('Oak bark');g=Nodes(bark);times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);at_=lambda k:g.node('Attribute',attribute_name=k).outputs['Fac']
 fur,own,sc,up,scar=map(at_,('Furrow','Plate','Scale','Up','Scar'));away=g.node('VectorMath',operation='DOT_PRODUCT');g.put(away,0,g.where.outputs['Normal']);g.put(away,1,tuple(-v for v in Vector((sun_dir.x,sun_dir.y,0.)).normalized()));shade=away.outputs['Value']
 cloud=g.noise(3.1,4.,.6,(2,7,4));fine_=g.noise(55.,4.,.65,(8,1,3));dots=g.noise(260.,2.,.5,(3,3,8))
 ASH,TAN,DEEP=[tuple(float(x) for x in os.getenv(k,d).split(','))+(1.,) for k,d in (('OAK_ASH','.430,.412,.375'),('OAK_TAN','.290,.245,.198'),('OAK_DEEP','.040,.031,.024'))]
 col=g.mix(times(g.span(cloud,.35,.68,.05,.75,True),g.span(own,0.,1.,.5,1.)),ASH,TAN);col=g.vec('SCALE',col,scale=times(times(g.span(own,0.,1.,.76,1.18),g.span(fine_,.3,.7,.80,1.16)),g.span(dots,.3,.7,.92,1.08)))
 col=g.mix(times(sc,.42),col,(.105,.086,.068,1.));col=g.mix(g.span(fur,.05,.80,0.,.95),col,DEEP)
 wood=g.mix(g.span(g.noise(38.,3.,.6,(1,5,5)),.3,.7,0.,1.),(.16,.125,.095,1),(.25,.215,.175,1));col=g.mix(times(scar,.55),col,wood)
 algae=times(times(g.span(shade,-.15,.75,0.,1.,True),g.span(up,.05,1.5,1.,.12,True)),g.span(g.noise(7.,4.,.65,(4,8,2)),.40,.66,0.,1.,True));col=g.mix(times(algae,.50),col,(.085,.105,.040,1))
 lichen=times(g.span(g.noise(17.,3.,.55,(9,2,6)),.645,.685,0.,1.,True),g.span(fur,.1,.4,1.,0.,True));col=g.mix(times(lichen,.55),col,(.41,.44,.36,1))
 soil=g.span(plus(up,times(g.math('SUBTRACT',g.noise(16.,3.,.6,(1,1,7)),.5),.10)),.015,.115,1.,0.,True);col=g.mix(times(soil,.62),col,(.082,.056,.036,1))
 g.set(Base_Color=col,Roughness=g.span(fine_,.3,.7,.84,.96),Normal=g.bump(plus(times(fine_,.7),times(dots,.4)),.55,.0022));g.bs.inputs['Specular IOR Level'].default_value=.3
 stand(me,bark,None,'Oak trunk')
 # ---- The limbs: the walk's picture of bark, which it stretches to several times its height, at its true height and in the ash of the trunk.
 limb=o.data.materials[0].copy();limb.name='Oak limbs';o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(limb);g=Nodes(limb);maps=[t for t in g.N if t.type=='TEX_IMAGE'];uv=g.vec('MULTIPLY',g.node('UVMap').outputs[0],(1.,6.,1.))
 for t in maps:g.L.new(uv,t.inputs[0])
 col=g.colour()
 if isinstance(col,b.types.NodeSocket):grey=g.node('HueSaturation');g.put(grey,'Saturation',.55);g.put(grey,'Value',1.35);g.put(grey,'Color',col);g.set(Base_Color=g.mix(1.,grey.outputs[0],(1.02,1.,.96,1),'MULTIPLY'))
 bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();gone=[f for f in bm.faces if all(v.index<8*(TOPR+1) for v in f.verts)];k=len(gone);bmesh.ops.delete(bm,geom=gone,context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
 low=P[h<.10].reshape(-1,3);tt=np.linspace(-math.pi,math.pi,721);stem=np.interp(SOIL+.02,ZZ,RR)+foot(np.full(721,.02),tt,0.)
 FOOT=dict(C=C,SOIL=SOIL,low=low,stem=lambda a:np.interp(wrap(a),tt,stem),wide=float(np.hypot(*(low[:,:2]-C).T).max()))
 at_soil=np.interp(SOIL,ZZ,RR)+foot(np.zeros(721),tt)
 print('TRUNK of the oak in the lounge: a mesh of %d faces for a pipe of %d; %.0f cm across at breast height, %.0f to %.0f cm from its middle at the soil over %d roots (the pipe: %.0f); bark in blocks of %.0f x %.0f mm, half of its furrows deeper than %.0f mm and one point in a hundred deeper than %.0f; bare soil %.0f mm under the mound the walk has there'%(len(F),k,200*float(np.interp(ZZ[0]+1.37,ZZ,RR)),100*at_soil.min(),100*at_soil.max(),len(ROOTS),100*RR[0],31,105,1000*float(np.median(seam[seam>.003])),1000*float(np.quantile(seam,.99)),1000*(bed[3]-SOIL)),flush=True)
def real_mulch():
 # What lies on the ground under the trees of the Commons: a bed of loose pine bark. The walk draws each bed as one smooth
 # mound, a lathe of six rings with a picture of a forest floor on it (commons.js), so it read as a brown sheet that
 # met stone, trunk and bushes in clean lines; at `detail` it is 2.7 m from the eye. Here the bark is there piece by
 # piece. Pine bark is among the most common mulches (NC State Extension, Franklin County: "Pine bark, hardwood
 # mulch, decomposed leaf mulch and pine needles are the most common organic mulches."), and its nuggets are 1.2 to
 # 3.5 in, reddish brown (Mulch and Soil Council, Mulch Selection Guide):
 #   nuggets  30 to 89 mm long, most of them 30 to 55, flat pieces with four to six corners, built up of three to five
 #            leaves of bark a little out of line with one another, each with a broken face, some cupped, 24 shapes; a
 #            few splinters of wood among them (the guide allows under 15 %) and broken bits of 12 to 28 mm in the gaps
 #   lie      a piece at a time: each comes down on what lies under it, takes its slope from there and rests on its high
 #            points, so pieces lean on one another as they do when they are raked out, and none hangs in the air.
 #            They lie on a mound of fine dark bark that rises and falls by a finger's width,
 #            57 mm under the top of the stone at the rim of the lounge's bed (the walk's sheet: 17), so the inner face
 #            of the stone shows over them
 #   trunk    where real_trunk has built a foot the bark thins out over a foot and stops some 4 in from it (Illinois Extension,
 #            Proper Mulching Techniques: "Keep mulch at least 4 inches away from the trunk.") and lies over the ends
 #            of the roots; in the ring that stays bare there is soil with a few crumbs on it
 #   strays   a few pieces on the stone round the bed, where a rake or a bird has thrown them, and some of last year's
 #            oak leaves, dry and curled, on the bark
 # Bark fades from the top (NC State Extension, Pender County: "Often only the top layer loses its bright
 # appearance."), so what faces up is greyer than the edges. Not from a document: the shapes, thickness and share of
 # each size, the bits, the leaves, every colour beyond "reddish brown", the rise and fall of the ground.
 # A mound within 13 m of the eye gets it; one that lies further off keeps the walk's sheet. It comes last of all in
 # real_materials: every ray that measures the ground would be tried against each piece (with the bark in the way the
 # kerb round the ring road alone took 312 s where it takes 11). WITHOUT=mulch leaves all of them.
 if 'mulch' in os.getenv('WITHOUT',''):return
 TAU=2*math.pi;eye=np.array(pos(*stop['eye']));beds=[m for m in mounds() if math.hypot(m[0][0]-eye[0],m[0][1]-eye[1])<env('MULCH_NEAR',13.)]
 if not beds:return
 rnd=np.random.default_rng(83);times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
 # ---- The pieces, each one long: leaves of bark one on the other, each with its own ragged outline.
 def nugget(seed,wood=False):
  r=np.random.default_rng(seed);K=13;V,F,A=[],[],[]
  asp,thick,L,m=(r.uniform(.13,.22),r.uniform(.06,.10),2,4) if wood else (r.uniform(.56,.92),r.uniform(.15,.27),int(r.integers(3,6)),int(r.integers(4,7)))
  a=np.sort(np.arange(K)/K*TAU+r.uniform(-.15,.15,K));ca=np.arange(m)/m*TAU+r.uniform(-.42,.42,m);off=r.uniform(.34,.5,m)
  R=np.minimum(np.min(off[None]/np.maximum(np.cos(a[:,None]-ca[None]),.12),1),.60)*r.uniform(.84,1.10,K);out=np.stack([R*np.cos(a),R*np.sin(a)*asp],1);out/=np.ptp(out[:,0]);out-=(out.max(0)+out.min(0))/2
  cup,twist=(r.uniform(-.5,.5),r.uniform(-.3,.3)) if not wood else (0.,r.uniform(-.2,.2));zs=np.linspace(-.5,.5,L+1)*thick
  lift=lambda p,z:np.column_stack([p,z+cup*(p[:,1]**2+.25*p[:,0]**2)+twist*p[:,0]*p[:,1]])
  for k in range(L):
   edge=(1-r.uniform(0.,.17,K)-(.16*r.random() if k in (0,L-1) else 0.))[:,None];ring=out*edge+r.uniform(-.022,.022,2)*(1,asp);n=len(V)
   # A leaf: its rim, a ring half-way in and its middle, no three of them in one plane, so its face is broken bark and not a cut slab.
   mid=ring.mean(0);rough=(.030,.026) if not wood else (.008,.006);low=lift(ring,zs[k]-.003);high=lift(ring*.975,zs[k+1]-.012+r.uniform(-.012,.010,K));half=lift(mid+(ring-mid)*r.uniform(.42,.64,K)[:,None],zs[k+1]-.004+r.uniform(-rough[0],rough[0],K))
   V.extend(low);V.extend(high);V.extend(half);V.extend(lift(mid[None],zs[k]));V.extend(lift(mid[None],zs[k+1]+r.uniform(-rough[1],rough[1])))
   for i in range(K):
    j=(i+1)%K;q_=k/(L-1)
    for f_,sd in (((n+i,n+j,n+K+j,n+K+i),1.),((n+j,n+i,n+3*K),0.),((n+K+i,n+K+j,n+2*K+j,n+2*K+i),0.),((n+2*K+i,n+2*K+j,n+3*K+1),0.)):F.append(f_);A.append((q_,sd))
  me=b.data.meshes.new('Bark piece %d'%seed);me.from_pydata([tuple(map(float,v)) for v in V],[],F);me.update();A=np.array(A,np.float32)
  me.attributes.new('Leaf','FLOAT','FACE').data.foreach_set('value',A[:,0]);me.attributes.new('Side','FLOAT','FACE').data.foreach_set('value',A[:,1]);me.attributes.new('Wood','FLOAT','FACE').data.foreach_set('value',np.full(len(F),float(wood),np.float32));me.materials.append(skin);return me,float(np.ptp(out[:,1])),thick
 skin=b.data.materials.new('Bark mulch');g=Nodes(skin);who=g.node('ObjectInfo').outputs['Random'];part=lambda k:g.math('FRACT',times(who,k));at_=lambda k:g.node('Attribute',attribute_name=k).outputs['Fac'];tc=g.node('TexCoord').outputs['Object']
 xyz=g.node('SeparateXYZ');g.L.new(tc,xyz.inputs[0]);thin=g.node('CombineXYZ')
 for k,f in enumerate((5.,5.,70.)):g.put(thin,k,times(xyz.outputs[k],f))
 up=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],up.inputs[0]);rough_=g.noise(9.,4.,.65,(3,1,7),at=tc);leafy=g.noise(1.,3.,.6,(1,6,2),at=thin.outputs[0])
 DARK,RED,TAN,GREY,WOOD=[tuple(float(x) for x in os.getenv(k,d).split(','))+(1.,) for k,d in (('BARK_DARK','.066,.035,.021'),('BARK_RED','.225,.098,.050'),('BARK_TAN','.330,.196,.108'),('BARK_GREY','.215,.168,.132'),('BARK_WOOD','.400,.285,.165'))]
 col=g.mix(part(7.31),DARK,RED);col=g.mix(times(g.math('GREATER_THAN',part(13.7),.86),.8),col,TAN)
 col=g.vec('SCALE',col,scale=times(g.span(rough_,.3,.7,.62,1.34),g.mix(at_('Side'),(1.,1.,1.,1.),g.span(leafy,.36,.64,.45,1.5))))
 col=g.mix(times(times(g.span(up.outputs[2],.35,.9,0.,1.,True),g.span(part(3.77),.30,.98,0.,.66)),g.span(rough_,.35,.6,.5,1.)),col,GREY)
 col=g.mix(at_('Wood'),col,g.vec('SCALE',WOOD[:3],scale=g.span(leafy,.3,.7,.7,1.15)))
 g.set(Base_Color=col,Roughness=g.span(rough_,.3,.7,.78,.95),Normal=g.bump(plus(rough_,times(leafy,.4)),.6,.0016));g.bs.inputs['Specular IOR Level'].default_value=.35
 kinds=[nugget(100+k) for k in range(24)]+[nugget(200+k,True) for k in range(3)];NK=24
 # ---- A dry oak leaf, one long with its stalk: rounded lobes, folded along the rib and curled.
 dry=b.data.materials.new('Dry oak leaf');g=Nodes(dry);who=g.node('ObjectInfo').outputs['Random'];uvx=g.node('SeparateXYZ');g.L.new(g.node('UVMap').outputs[0],uvx.inputs[0]);rib=g.span(g.math('ABSOLUTE',uvx.outputs[1]),0.,.10,1.,0.,True);tc=g.node('TexCoord').outputs['Object']
 col=g.mix(g.math('FRACT',times(who,5.13)),(.200,.105,.048,1),(.330,.215,.115,1));col=g.vec('SCALE',col,scale=g.span(g.noise(6.,3.,.6,(2,2,5),at=tc),.3,.7,.66,1.2));col=g.mix(times(rib,.5),col,(.42,.30,.17,1));g.set(Base_Color=col,Roughness=.72,Normal=g.bump(g.noise(16.,2.,.6,at=tc),.4,.001))
 tr=g.node('BsdfTranslucent');g.put(tr,'Color',col);both=g.node('MixShader');both.inputs[0].default_value=.22;g.L.new(g.bs.outputs[0],both.inputs[1]);g.L.new(tr.outputs[0],both.inputs[2]);g.L.new(both.outputs[0],g.end.inputs[0])
 def oakleaf(seed):
  r=np.random.default_rng(seed);n=34;t=np.linspace(0.,1.,n);lobes=r.uniform(3.4,4.4);e=np.sin(math.pi*np.clip((t-.10)/.90,0.,1.)**1.45)**.75;V,F,UV=[],[],[];fold,curl,roll=r.uniform(.15,.75),r.uniform(-.9,.9),r.uniform(-.8,1.6);sway=r.uniform(-.10,.10);ph=r.uniform(-.5,.5)
  for i,x in enumerate(t):
   for c_ in (-1.,-.5,0.,.5,1.):
    lob=.5-.5*math.cos(TAU*(lobes*max(x-.10,0.)/.90)+ph*np.sign(c_));wd=max(.30*e[i]*(.40+.60*lob**.55),.006);y=c_*wd;xx=x-.5+abs(y)*.42
    V.append((xx,y+sway*math.sin(math.pi*x),fold*abs(y)+curl*(x-.5)**2*.55+roll*abs(c_)**3*wd*.35+.012*math.sin(17*x+3*c_+seed)));UV.append((x,c_*wd/.3))
  F=[(i*5+k,(i+1)*5+k,(i+1)*5+k+1,i*5+k+1) for i in range(n-1) for k in range(4)];me=mesh_of('Dry oak leaf %d'%seed,np.array(V),np.array(F),np.array(UV));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.materials.append(dry);return me
 leaves=[oakleaf(k) for k in range(1,7)]
 # ---- The ground the bark lies on: fine dark bark, and bare soil in the ring round a trunk.
 earth=b.data.materials.new('Bark bed ground');g=Nodes(earth);cell=g.node('TexVoronoi');g.put(cell,'Scale',95.);g.L.new(g.spot,cell.inputs['Vector']);bw=g.node('RGBToBW');g.L.new(cell.outputs['Color'],bw.inputs[0]);bare=g.node('Attribute',attribute_name='Bare').outputs['Fac'];clod=g.noise(48.,4.,.65,(2,5,1))
 col=g.mix(bw.outputs[0],(.030,.017,.011,1),(.098,.051,.029,1));col=g.vec('SCALE',col,scale=g.span(g.noise(4.,3.,.6),.3,.7,.8,1.15));mud=g.vec('SCALE',(.118,.086,.058),scale=times(g.span(clod,.3,.7,.62,1.25),g.span(g.noise(7.,3.,.6,(6,6,1)),.3,.7,.85,1.12)));few=g.math('GREATER_THAN',bw.outputs[0],.70)
 g.set(Base_Color=g.mix(times(bare,g.math('SUBTRACT',1.,times(few,.75))),col,mud),Roughness=.95,Normal=g.bump(plus(g.math('SUBTRACT',1.,times(cell.outputs['Distance'],1.)),clod),.9,.006))
 cells=.004;tally=dict(nuggets=0,bits=0,wood=0,leaves=0,strays=0);nearest=9e9
 for C,R,ZR,ZM,o,ok in beds:
  foot_=FOOT if FOOT and math.hypot(FOOT['C'][0]-C[0],FOOT['C'][1]-C[1])<.3 else None;big=R>2.;DOWN=.040 if big else .012;own=np.random.default_rng(int(1000+37*C[0]+91*C[1])%99991)
  half=int(math.ceil((R+.03)/cells));gx=np.arange(-half,half+1)*cells;X,Y=np.meshgrid(gx,gx,indexing='ij');rr=np.hypot(X,Y);aa=np.arctan2(Y,X)
  crown=ZR+(.008 if big else .030);knots=np.array((0.,.42,.58,.80,.93,1.02))*R;level=np.array((crown,crown,crown-.004,ZR-DOWN+.022,ZR-DOWN+.008,ZR-DOWN-.003))
  ground=np.interp(rr,knots,level);stem=foot_['stem'](aa) if foot_ else np.full_like(rr,.13)
  if foot_:t=np.clip((rr-stem-.03)/.50,0.,1.);ground=foot_['SOIL']+(ground-foot_['SOIL'])*t*t*(3-2*t)
  w=np.zeros_like(rr)
  for _ in range(14):k=own.uniform(5.,34.);d=own.uniform(0,TAU);w+=np.sin(k*(math.cos(d)*X+math.sin(d)*Y)+own.uniform(0,TAU))*.030/k
  off=rr-stem;bare_=1-np.clip((off-.09)/.17+(w/.006)*.16,0.,1.);ground=ground+w*(1-.6*bare_);H=ground.copy()
  if foot_:
   # The roots stand out of the soil, and the bark lies over them.
   p=foot_['low'];i=np.round((p[:,0]-C[0])/cells).astype(int)+half;j=np.round((p[:,1]-C[1])/cells).astype(int)+half;m=(i>=0)&(i<len(gx))&(j>=0)&(j<len(gx));np.maximum.at(H,(i[m],j[m]),p[m,2])
   for ax in (0,1):H=np.maximum(H,np.minimum(np.roll(H,1,ax),np.roll(H,-1,ax)))
  # The ground as a mesh, a point every 12 mm, out into the stone.
  st=3;gz=ground[::st,::st];keep=rr[::st,::st]<R+.03;m_=gz.shape[0];ix=np.arange(m_*m_).reshape(m_,m_);q=keep[:-1,:-1]&keep[1:,:-1]&keep[1:,1:]&keep[:-1,1:];F=np.stack([ix[:-1,:-1],ix[1:,:-1],ix[1:,1:],ix[:-1,1:]],-1)[q]
  me=mesh_of('Bark bed ground',np.stack([X[::st,::st]+C[0],Y[::st,::st]+C[1],gz],-1).reshape(-1,3),F);me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.attributes.new('Bare','FLOAT','POINT').data.foreach_set('value',bare_[::st,::st].astype(np.float32).ravel());stand(me,earth,None,'Bark bed ground')
  area=math.pi*R*R;n1=int(area*env('MULCH_NUGGETS',1250.));n2=int(area*env('MULCH_BITS',900.));n3=int(area*22.)
  size=np.concatenate([np.clip(np.exp(own.normal(math.log(.042),.32,n1)),.030,.089),own.uniform(.012,.028,n2),own.uniform(.045,.085,n3)]);kind=np.concatenate([own.integers(0,NK,n1+n2),own.integers(NK,len(kinds),n3)]);sort=np.concatenate([np.zeros(n1),np.ones(n2),np.full(n3,2)])
  when=np.concatenate([own.random(n1),own.uniform(.35,1.,n2),own.uniform(.55,1.,n3)]);go=np.argsort(when);size,kind,sort=size[go],kind[go],sort[go];n=len(size)
  rad=np.sqrt(own.random(n))*(R-.004);an=own.uniform(-math.pi,math.pi,n);x,y,yaw=rad*np.cos(an),rad*np.sin(an),own.uniform(0,TAU,n);inside_=rad+size*.42<R
  gap=rad-(foot_['stem'](an) if foot_ else .13);edge_=.045*np.sin(3*an+1.1)+.03*np.sin(7*an+.4);chance=np.clip((gap-.075-edge_)/.30,0.,1.)**1.15;chance=np.where(sort==1,np.maximum(chance,.13*(gap>.0)),np.maximum(chance,.018*(gap>.03)));go=inside_&(own.random(n)<chance)
  size,kind,sort,x,y,yaw=[v[go] for v in (size,kind,sort,x,y,yaw)];asp=np.array([k[1] for k in kinds]);thk=np.array([k[2] for k in kinds]);tilt=own.normal(0.,.09,(len(size),2));put=np.zeros((len(size),3));nn=np.zeros((len(size),3));xx=np.zeros((len(size),3))
  def lay_down(px,py,ps,L_,B_,T_,tl,H):
   # One piece comes down: the slope of what lies under it, up until it rests on the high points, and its own thickness on top.
   c_,s_=math.cos(ps),math.sin(ps);e=max(L_,B_)/2;i0,i1=max(0,int((px-e)/cells)+half),min(len(gx),int((px+e)/cells)+half+2);j0,j1=max(0,int((py-e)/cells)+half),min(len(gx),int((py+e)/cells)+half+2);dx=gx[i0:i1,None]-px;dy=gx[None,j0:j1]-py;u=c_*dx+s_*dy;v=-s_*dx+c_*dy;hit=(u/(L_/2))**2+(v/(B_/2))**2<1.
   part_=H[i0:i1,j0:j1];z=part_[hit]
   if len(z)<4:z0=float(part_.max());gu=gv=0.
   else:
    u_,v_=u[hit],v[hit];z0=float(z.mean());gu=float((u_*(z-z0)).sum()/max((u_*u_).sum(),1e-9));gv=float((v_*(z-z0)).sum()/max((v_*v_).sum(),1e-9));sl=math.hypot(gu,gv);k=min(1.,.62/max(sl,1e-6));gu=gu*k+tl[0];gv=gv*k+tl[1];z0+=float(np.partition(z-(z0+gu*u_+gv*v_),-max(1,len(z)//9))[-max(1,len(z)//9)])
   part_[hit]=np.maximum(z,z0+gu*u[hit]+gv*v[hit]+T_*.92);gx_,gy_=c_*gu-s_*gv,s_*gu+c_*gv;l_=math.sqrt(1+gx_*gx_+gy_*gy_)
   return z0+T_*.5,(-gx_/l_,-gy_/l_,1/l_),(c_,s_,gu)
  for i in range(len(size)):
   L_=size[i];put[i,2],nn[i],xx[i]=lay_down(x[i],y[i],yaw[i],L_,L_*asp[kind[i]],L_*thk[kind[i]],tilt[i],H);put[i,0]=x[i];put[i,1]=y[i]
  put[:,:2]+=C;flip=own.random(len(size))<.4;nn=np.where(flip[:,None],-nn,nn)
  # Strays on the stone round the bed: flat on it, most of them close to its inner edge.
  stone=next((q_ for q_ in b.data.objects if q_.type=='MESH' and q_.name.startswith(('Lounge bed lengths','Island bed')) and 'sealant' not in q_.name and math.hypot(sum(v[0] for v in (q_.matrix_world@Vector(c__) for c__ in q_.bound_box))/8-C[0],sum(v[1] for v in (q_.matrix_world@Vector(c__) for c__ in q_.bound_box))/8-C[1])<.4),None)
  if stone:
   lid=max((stone.matrix_world@Vector(c__)).z for c__ in stone.bound_box);n4=int(TAU*R*3.4);a=own.uniform(-math.pi,math.pi,n4)+0.;a=np.where(own.random(n4)<.55,own.choice(own.uniform(-math.pi,math.pi,7),n4)+own.normal(0,.09,n4),a);d=R+.032+np.abs(own.normal(0,.055,n4));sz=own.uniform(.012,.040,n4);kd=own.integers(0,NK,n4);sp_=np.stack([C[0]+d*np.cos(a),C[1]+d*np.sin(a),lid-.0008+sz*thk[kd]*.5],1);ps=own.uniform(0,TAU,n4);tl=own.normal(0,.05,(n4,2));m=d<R+.20
   put=np.concatenate([put,sp_[m]]);nn=np.concatenate([nn,unit(np.column_stack([tl,np.ones(n4)]))[m]]);xx=np.concatenate([xx,np.column_stack([np.cos(ps),np.sin(ps),np.zeros(n4)])[m]]);size=np.concatenate([size,sz[m]]);kind=np.concatenate([kind,kd[m]]);sort=np.concatenate([sort,np.full(m.sum(),3)])
  xx=unit(xx-(xx*nn).sum(1,keepdims=True)*nn);yy=np.cross(nn,xx)
  def cast(name,me,pp,x_,y_,s_):
   d=(s_/2)[:,None];V4=np.stack([pp-d*x_-d*y_,pp+d*x_-d*y_,pp+d*x_+d*y_,pp-d*x_+d*y_],1).reshape(-1,3);sq=stand(mesh_of(name+' places',V4,np.arange(len(V4)).reshape(-1,4)),None,None,name+' places');sq.instance_type='FACES';sq.use_instance_faces_scale=True;sq.show_instancer_for_render=False;sq.show_instancer_for_viewport=False;stand(me,None,None,name).parent=sq
  for k,(me,_,_) in enumerate(kinds):
   m=kind==k
   if m.any():cast('Bark mulch %d'%k,me,put[m],xx[m],yy[m],size[m])
  nl=int(area*(2.6 if big else 1.6));rad=np.sqrt(own.random(nl))*(R-.09);an=own.uniform(-math.pi,math.pi,nl);m=rad>(foot_['stem'](an) if foot_ else .13)+.05;rad,an=rad[m],an[m];nl=len(rad);ls=own.uniform(.085,.145,nl);lp=np.zeros((nl,3));ln=np.zeros((nl,3));lx=np.zeros((nl,3));kl=own.integers(0,len(leaves),nl)
  if big or own.random()<0:
   for i in range(nl):
    px,py=rad[i]*math.cos(an[i]),rad[i]*math.sin(an[i]);z,ln[i],lx[i]=lay_down(px,py,own.uniform(0,TAU),ls[i],ls[i]*.5,.004,own.normal(0,.10,2),H);lp[i]=(px+C[0],py+C[1],z+.004)
   lx=unit(lx-(lx*ln).sum(1,keepdims=True)*ln);ly=np.cross(ln,lx)
   for k,me in enumerate(leaves):
    m=kl==k
    if m.any():cast('Dry oak leaf %d'%k,me,lp[m],lx[m],ly[m],ls[m])
   tally['leaves']+=nl
  for k,v in (('nuggets',0),('bits',1),('wood',2),('strays',3)):tally[k]+=int((sort==v).sum())
  nearest=min(nearest,float(np.linalg.norm(put-eye,axis=1).min()));cover=float((H-ground>.004)[(rr<R-.05)&(off>.25)].mean());deep_=float((H-ground)[(rr<R-.05)&(off>.25)].mean())
  bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(ok[v.index] for v in f.verts)],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
 print('MULCH in %d beds: %d nuggets of pine bark of 30 to 89 mm, %d broken bits, %d splinters of wood, %d pieces on the stone round the bed and %d dry leaves, laid down one by one; bark covers %.0f %% of the last bed, %.0f mm deep on its ground on average; the nearest piece %.2f m from the eye'%(len(beds),tally['nuggets'],tally['bits'],tally['wood'],tally['strays'],tally['leaves'],100*cover,1000*deep_,nearest),flush=True)
def real_stools():
 # The four stools at the coffee bar: the nearest built things in the first look of a visitor at `cafe`, two metres
 # off and below the eye. The walk turns each from a few solids (hangout.js): a puck of leather half a metre wide on
 # a flat brass ring, a brass cone for a post, a foot ring that one rod through the post carries, and a black disc
 # half a metre wide that hangs 2 cm above the floor. Here each is a stool as its makers build one, bolted to the
 # floor in the walk's place:
 #   seat      14.5 in across and 30 in above the floor (Richardson Seating, 6050-301: Seat diameter "14.5 in.",
 #             "round upholstered seat", "ribbed chrome seat band."; Vitro Seating Products, 1500-782: "30" Seat
 #             Height"). A pad pulled over a board, with a firm rounded shoulder, a hollow where people sit and small
 #             puckers where the leather is tucked in; round its edge the ribbed band, in the walk's brass
 #   swivel    Vitro: "Flat swivel w/ cup for seats without backs": a plate under the board and a cup on the column;
 #             Richardson: "360° swivel seat.", so every seat is turned its own way
 #   column    3.5 in across (Vitro: "3½" Column"; Richardson, 6070-424: "The pedestal column is 3.5 in. in diameter
 #             and made of 16-gauge steel."), in brass (Richardson: "Standard pedestal finishes: chrome, brass and
 #             black."), with the upper bushing as a collar at its top ("a cast-iron bell and upper bushing")
 #   bell      9 in across at the floor (Vitro: "9" Bell Bottom"), cast iron in the walk's dark paint. No bolt shows:
 #             the makers hold the stool down under the bell (Vitro: "a toggle bolt", "an anchor plate" or "an
 #             expansion shell")
 #   footrest  Richardson: "A cast aluminum footrest is optional."; Vitro lists a "404 Footring". No page gives its
 #             size, so it keeps the walk's ring and height: a ring cast with three spokes and a split hub that one
 #             bolt clamps round the column, in the walk's brass, each turned its own way
 # Wear: the leather darker and glossier where people sit and rubbed pale on the shoulder; the brass with smears,
 # brown tarnish and dark scuffs low down; the footrest rubbed to the bare metal where soles rest; dust, pale scuffs
 # and chips to the iron on the bell. Not from a document: the height of the band and its three ribs, the crown of
 # the pad, the height and the curve of the bell, the collar, the cup and the plate, all of the footrest but that
 # there is one, and every mark of wear.
 # The stools are found by their finish and their place. WITHOUT=stools leaves them as the walk has them, to compare.
 if 'stools' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;TAU=2*math.pi;Z=np.array((0.,0.,1.))
 def world(o):
  me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);return co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 def named(prefix):return [o for o in b.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith(prefix)]
 pads=None;AX=[]
 for o in named('Surface'):
  n=len(o.data.vertices)
  if not n or n%225 or n>225*12:continue
  co=world(o);q=co.reshape(-1,225,3);wide=q.max(1)-q.min(1)
  if co[:,2].min()>.6 and co[:,2].max()<.85 and (np.abs(wide[:,:2]-.502)<.01).all():pads=(o,list(range(len(o.data.polygons))),co);AX=[(float(a[0]),float(a[1])) for a in (q.max(1)+q.min(1))/2];break
 def part(prefix,count):
  # The faces of one finish whose corners all lie at a stool, if as many corners lie there as the walk puts there.
  for o in named(prefix):
   co=world(o);ok=np.zeros(len(co),bool)
   for x,y in AX:ok|=(np.hypot(co[:,0]-x,co[:,1]-y)<.30)&(co[:,2]>-.01)&(co[:,2]<.85)
   if ok.sum()==count*len(AX):return o,[p.index for p in o.data.polygons if all(ok[v] for v in p.vertices)],co[ok]
  return None
 metal=part('Finish caa56a',605) if pads else None;foot=part('Finish 131c24',244) if pads else None
 if not pads or not metal or not foot:
  print('STOOLS not found: the stools of the coffee bar in hangout.js have changed (pads %s, brass %s, bases %s), so they stay as the walk draws them'%(bool(pads),bool(metal),bool(foot)),flush=True);return
 SEATW=float(pads[2][:,2].max());BASEW=float(foot[2][:,2].min());mz=metal[2];md=np.min([np.hypot(mz[:,0]-x,mz[:,1]-y) for x,y in AX],0);at_ring=(mz[:,2]>.2)&(mz[:,2]<.45)
 RINGZ=float(np.median(mz[at_ring,2]));RINGR=float(md[at_ring].max())
 paint=(.0065,.0116,.0176);old=foot[0].data.materials[0];bs=next((n for n in old.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if old.use_nodes else None
 if bs and not bs.inputs['Base Color'].is_linked:paint=tuple(bs.inputs['Base Color'].default_value)[:3]
 # ---- The walk's pads, brass and discs go.
 gone=0
 for o,faces,_ in (pads,metal,foot):
  bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in faces],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update();gone+=len(faces)
 b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get();FL=[]
 for x,y in AX:
  hit,loc,*_=s.ray_cast(dep,Vector((x,y,.6)),Vector((0,0,-1)));FL.append(float(loc.z) if hit and -.05<loc.z<BASEW+.004 else BASEW)
 FLOOR=float(np.mean(FL))
 # ---- One stool, measured from the floor under it, its axis straight up.
 RS,H,RC,RB=7.25*in_,30*in_,1.75*in_,4.5*in_;HB,LIP,HBAND,CROWN=3*in_,.006,1.75*in_,.040
 zt=H-CROWN;zb=zt-HBAND;zu=zb+.003;zp=zu-.004;zc=zp-.028;ZB=zc-.024;RT=.5*in_;RF=RINGR-RT;ZF=RINGZ-FLOOR
 bins={}
 def add(key,V,F,smooth):
  B=bins.setdefault(key,dict(V=[],F=[],S=[],n=0));B['F']+=[tuple(B['n']+i for i in f) for f in F];B['S']+=[smooth]*len(F);B['V'].append(np.asarray(V,float));B['n']+=len(V)
 def lathe(key,prof,n=64,smooth=True,warp=None,tip=None):
  # A section turned round the axis, from its first point (metres from the axis, height) to its last. Seen with the
  # axis on the left it runs anticlockwise round the metal, so every face looks out of it.
  prof=np.asarray(prof,float);m=len(prof);a=np.arange(n)*TAU/n
  V=np.stack([np.outer(prof[:,0],np.cos(a)),np.outer(prof[:,0],np.sin(a)),np.repeat(prof[:,1:2],n,1)],-1).reshape(-1,3)
  F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)]
  if tip is not None:V=np.concatenate([V,[(0.,0.,tip)]]);F+=[((m-1)*n+j,(m-1)*n+(j+1)%n,m*n) for j in range(n)]
  add(key,warp(V) if warp else V,F,smooth)
 def solid(key,P,F,smooth=False):
  # A closed piece that bulges nowhere inward: every face is turned to look away from its middle.
  P=np.asarray(P,float);mid=P.mean(0);G=[]
  for f_ in F:
   q=P[list(f_)];G.append(tuple(f_) if np.cross(q[1]-q[0],q[2]-q[0])@(q.mean(0)-mid)>0 else tuple(f_)[::-1])
  add(key,P,G,smooth)
 BOXF=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
 def rod(key,p0,p1,r,n=12):
  p0,p1=np.asarray(p0,float),np.asarray(p1,float);d=(p1-p0)/np.linalg.norm(p1-p0);u=np.cross(d,Z);u=u/np.linalg.norm(u) if np.linalg.norm(u)>1e-6 else np.array((1.,0.,0.));v=np.cross(d,u);q=np.arange(n)*TAU/n
  ring=np.outer(np.cos(q),u)+np.outer(np.sin(q),v);solid(key,np.concatenate([p0+r*ring,p1+r*ring]),[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n)),tuple(range(n,2*n))])
 # The bell, the column, the collar of the bushing and the cup of the swivel.
 rn=RC+.008;bell_=[(RB,0.)]+[(rn+(RB-rn)*(1-x)**2.4,LIP+(HB-LIP)*x) for x in np.linspace(0.,1.,16)]+[(rn+.0015,HB+.004),(rn,HB+.008),(RC+.0008,HB+.0095)]
 lathe(('ped','iron'),bell_,72);lathe(('ped','brass'),[(RC,HB+.008),(RC,ZB)],56)
 lathe(('ped','brass'),[(RC,ZB),(RC+.0035,ZB+.003),(RC+.0035,ZB+.020),(RC+.0005,ZB+.024),(.0405,ZB+.024)],56);lathe(('ped','swivel'),[(.040,zc),(.040,zp)],40)
 # The seat: the plate of the swivel, the underside of the board, the band with its ribs, the pad.
 a_=3.25*in_;solid(('seat','swivel'),[(x,y,z_) for x in (-a_,a_) for y in (-a_,a_) for z_ in (zp,zu)],BOXF)
 lathe(('seat','under'),[(.03,zu),(RS-.004,zu)],48,False);lathe(('seat','brass'),[(RS-.004,zu),(RS-.004,zb),(RS-.0006,zb)],96,False)
 ss=np.linspace(0.,1.,25);ribs=[(RS-.0018+.0018*math.sin(math.pi*3*x)**2,zb+(zt-zb)*x) for x in ss];lathe(('seat','brass'),ribs,96);lathe(('seat','brass'),[(ribs[-1][0],zt),(RS-.003,zt)],96,False)
 a=RS+.003;z1=zt+.004;hc=H-z1;n_=2.6;pad=[(RS-.0025,zt-.0015),(a-.0012,z1-.003)]+[(a*math.cos(p)**(2/n_),z1+hc*math.sin(p)**(2/n_)) for p in np.linspace(0.,math.pi/2,24)[:-1]]
 def sat_in(V):
  # Nobody's seat is turned on a lathe: a hollow a little off the middle, low lumps, and puckers low on the shoulder.
  V=V.copy();x,y,z=V[:,0].copy(),V[:,1].copy(),V[:,2].copy();th=np.arctan2(y,x);up=np.clip((z-z1)/hc,0.,1.)
  V[:,2]+=(.0009*np.sin(31*x+1.3)*np.cos(27*y+.4)-.0038*np.exp(-((x-.012)**2+(y+.009)**2)/.085**2))*up
  w=np.clip(1-(z-z1)/(.55*hc),0.,1.)*np.clip((z-(zt-.002))/.004,0.,1.);pl=.0010*w*np.sin(23*th+.9*np.sin(3*th+1.3)+.6*np.sin(7*th));V[:,0]+=pl*np.cos(th);V[:,1]+=pl*np.sin(th);return V
 lathe(('seat','hide'),pad,96,True,sat_in,H)
 # The footrest: the ring, three spokes, the split hub, its lug and the bolt through it.
 nM,nm=96,18;al=np.arange(nM)*TAU/nM;be=np.arange(nm)*TAU/nm;rr=RF+RT*np.cos(be)
 add(('rest','cast'),np.stack([np.outer(np.cos(al),rr),np.outer(np.sin(al),rr),np.repeat((ZF+RT*np.sin(be))[None],nM,0)],-1).reshape(-1,3),[(i*nm+j,((i+1)%nM)*nm+j,((i+1)%nM)*nm+(j+1)%nm,i*nm+(j+1)%nm) for i in range(nM) for j in range(nm)],True)
 for k in range(3):
  A=k*TAU/3;e=np.array((math.cos(A),math.sin(A),0.));f=np.array((-e[1],e[0],0.))
  solid(('rest','cast'),[e*s_+f*t_*w_+Z*z_ for s_,w_ in ((RC+.006,.014),(RF-RT*.5,.010)) for t_ in (-1,1) for z_ in (ZF-.009,ZF+.004)],BOXF)
 lathe(('rest','cast'),[(RC+.0004,ZF-.019),(RC+.009,ZF-.019),(RC+.011,ZF-.017),(RC+.011,ZF+.017),(RC+.009,ZF+.019),(RC+.0004,ZF+.019)],48)
 A=TAU/6;e=np.array((math.cos(A),math.sin(A),0.));f=np.array((-e[1],e[0],0.))
 solid(('rest','cast'),[e*s_+f*t_+Z*z_ for s_ in (RC+.008,RC+.030) for t_ in (-.011,.011) for z_ in (ZF-.015,ZF+.015)],BOXF);rod(('rest','zinc'),e*(RC+.021)-f*.017+Z*ZF,e*(RC+.021)+f*.017+Z*ZF,.0055)
 # ---- Skins. Each knows where on its own stool a point is: how far from the axis, how high above the floor.
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);minus=lambda p,q:g.math('SUBTRACT',p,q);most=lambda p,q:g.math('MAXIMUM',p,q)
 def skin_of(name):m=b.data.materials.new(name);return m,Nodes(m)
 def own():
  tc=g.node('TexCoord');xyz=g.node('SeparateXYZ');g.L.new(tc.outputs['Object'],xyz.inputs[0]);x,y_,z=xyz.outputs[0],xyz.outputs[1],xyz.outputs[2];rad=g.math('SQRT',plus(times(x,x),times(y_,y_)))
  who=g.node('ObjectInfo').outputs['Random'];sh=g.node('CombineXYZ');g.put(sh,0,times(who,31.));g.put(sh,1,times(who,17.));g.put(sh,2,times(who,7.));up=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],up.inputs[0])
  return g.vec('ADD',tc.outputs['Object'],sh.outputs[0]),rad,z,up.outputs[2],x,y_
 def plain(name,col,rough,metal=0.):m,g_=skin_of(name);g_.set(Base_Color=col,Roughness=rough,Metallic=metal);return m
 DUST=(.33,.30,.25,1);tone=(.150,.037,.017);gold=(.78,.54,.23)
 hide,g=skin_of('Coffee bar stool leather');at,rad,z,nz,x,y_=own();cloud=g.noise(7.,3.,.6,(2,5,1),at);mott=g.noise(55.,3.,.6,(7,1,3),at)
 top=g.span(nz,.75,.97,0.,1.,True);sat=times(times(g.span(rad,.03,.15,1.,.25,True),top),g.span(g.noise(11.,3.,.6,(1,8,2),at),.3,.7,.45,1.,True))
 rub=times(times(g.span(nz,.15,.55,0.,1.,True),g.span(nz,.6,.9,1.,0.,True)),g.span(g.noise(26.,3.,.65,(6,3,8),at),.5,.72,0.,1.,True))
 col=g.vec('SCALE',tone,scale=times(g.span(cloud,.3,.7,.86,1.14),g.span(mott,.3,.7,.93,1.07)));col=g.mix(times(sat,.38),col,tuple(v*.55 for v in tone)+(1.,));col=g.mix(times(rub,.45),col,(.33,.17,.09,1.))
 far=most(rad,.01);ring=g.node('CombineXYZ');g.put(ring,0,g.math('DIVIDE',x,far));g.put(ring,1,g.math('DIVIDE',y_,far));g.put(ring,2,times(z,3.));pleat=g.noise(9.,2.,.5,(3,1,4),ring.outputs[0])
 g.set(Base_Color=col,Roughness=plus(minus(g.span(mott,.3,.7,.42,.52),times(sat,.07)),times(rub,.12)),Normal=g.bump(plus(times(pleat,g.span(nz,.05,.6,1.,0.,True)),times(g.noise(130.,2.,.5,(5,5,5),at),.08)),.5,.0015))
 def brassy(scuffed):
  cloud=g.noise(3.,2.,.5,(1,2,3),at);smear=g.noise(24.,3.,.6,(8,2,6),at);low=g.span(z,.08,.34,1.,0.,True)
  tarn=times(g.span(cloud,.45,.75,0.,1.,True),plus(.25,times(low,.75)));scuff=times(times(low,g.span(smear,.55,.72,0.,1.,True)),scuffed)
  col=g.vec('SCALE',gold,scale=g.span(cloud,.3,.7,.93,1.05));col=g.mix(times(tarn,.20),col,(.36,.21,.08,1.));col=g.mix(times(scuff,.32),col,(.13,.10,.07,1.))
  return col,plus(plus(g.span(smear,.3,.7,.17,.25),times(tarn,.08)),times(scuff,.18))
 brass,g=skin_of('Coffee bar stool brass');at,rad,z,nz,x,y_=own();col,rough=brassy(1.);g.set(Base_Color=col,Metallic=1.,Roughness=rough)
 cast,g=skin_of('Coffee bar stool footrest');at,rad,z,nz,x,y_=own();col,rough=brassy(0.)
 bare=times(g.span(nz,.15,.75,0.,1.,True),g.span(g.noise(22.,3.,.65,(4,1,7),at),.48,.68,0.,1.,True));grime=g.span(nz,-.7,-.2,1.,0.,True)
 col=g.mix(times(bare,.7),col,(.55,.55,.54,1.));col=g.mix(times(grime,.5),col,(.06,.05,.04,1.))
 g.set(Base_Color=col,Metallic=1.,Roughness=plus(plus(rough,times(bare,.22)),times(grime,.3)))
 bell,g=skin_of('Coffee bar stool bell');at,rad,z,nz,x,y_=own();cloud=g.noise(6.,3.,.6,(2,2,2),at)
 dust=times(g.span(nz,.35,.9,0.,1.,True),g.span(g.noise(14.,3.,.6,(7,5,2),at),.25,.7,.45,1.,True));scuff=times(g.span(z,.004,.05,1.,.2,True),g.span(g.noise(46.,3.,.6,(1,9,4),at),.56,.70,0.,1.,True))
 chip=times(g.span(z,.003,.0075,1.,0.,True),g.span(g.noise(240.,2.,.5,(8,8,3),at),.62,.70,0.,1.,True))
 col=g.vec('SCALE',paint,scale=g.span(cloud,.3,.7,.85,1.15));col=g.mix(times(scuff,.35),col,(.16,.16,.16,1.));col=g.mix(chip,col,(.28,.27,.26,1.));col=g.mix(times(dust,.30),col,DUST)
 g.set(Base_Color=col,Roughness=plus(g.span(cloud,.3,.7,.36,.48),times(dust,.3)),Metallic=chip,Normal=g.bump(g.noise(600.,2.,.5,(1,1,1),at),.25,.0003))
 skins=dict(iron=bell,brass=brass,cast=cast,hide=hide,zinc=plain('Coffee bar stool bolt',(.50,.50,.51,1.),.38,1.),swivel=plain('Coffee bar stool swivel',(.045,.047,.05,1.),.5,.8),under=plain('Coffee bar stool underside',(.012,.012,.013,1.),.9))
 # ---- Four of them, each seat and each footrest turned its own way, each seat with a little play.
 meshes={};rnd=np.random.default_rng(23);made=0
 for (grp,skin),B in bins.items():
  me=b.data.meshes.new('Coffee bar stool '+grp+' '+skin);me.from_pydata(np.concatenate(B['V']).tolist(),[],B['F']);me.polygons.foreach_set('use_smooth',np.asarray(B['S'],bool));me.update();me.materials.append(skins[skin]);meshes[(grp,skin)]=me
 for k,(x,y) in enumerate(AX):
  turn=dict(ped=0.,rest=rnd.uniform(0,TAU),seat=rnd.uniform(0,TAU));lean=Matrix.Rotation(math.radians(rnd.uniform(-.5,.5)),4,'X')
  for (grp,skin),me in meshes.items():
   stand(me,None,Matrix.Translation((x,y,FL[k]))@Matrix.Rotation(turn[grp],4,'Z')@(lean if grp=='seat' else Matrix.Identity(4)),'Coffee bar stool %d %s %s'%(k,grp,skin));made+=len(me.polygons)
 print('STOOLS at the coffee bar: %d, bolted down where the walk has them, the floor %.0f mm up (the walk hangs its disc %.0f mm above it); seat %.0f mm across and %.0f mm above the floor (the walk %.0f and %.0f), band %.0f mm, column %.1f mm, bell %.0f mm across and %.0f mm high, footrest ring %.0f mm across of %.1f mm bar, %.0f mm above the floor; %d faces for %d taken out'%(len(AX),FLOOR*1000,(BASEW-FLOOR)*1000,2*RS*1000,H*1000,502.,(SEATW-FLOOR)*1000,HBAND*1000,2*RC*1000,2*RB*1000,HB*1000,2*(RF+RT)*1000,2*RT*1000,ZF*1000,made,gone),flush=True)

def real_footrail():
 # The foot rail of the coffee bar: it runs across the first look of a visitor at `cafe`, two and a half metres off
 # and below the eye, behind the stools. The walk makes it from a brass cylinder 48 mm across that five plain rods
 # hold to the bar 255 mm up, over a bare box of light that hangs in front of the lower ends of the bar's ribs
 # (hangout.js), so the picture had a brass bar on a ladder of lit rib ends over a white line. Here it is a foot rail
 # as its maker sells one (KegWorks), along the walk's bar and of the walk's length:
 #   tube      2 in across ("2" outside diameter (OD) tubing ... in brass"), sold in "2', 4', 6' and 8' lengths": two
 #             lengths cut to meet inside the middle bracket, a domed cap in each end ("domed, flush, or decorative
 #             end caps")
 #   brackets  combination brackets, which stand on the floor and hold to the bar ("The weight on the bracket is
 #             distributed between the bar face and floor."). Spec sheet, 2 in OD: "Height 7.10"", "Width 7.25"",
 #             "Diameter 2.01"", "Center Point 1 6.13"", "Center Point 2 5.99"", and "Secures tubing 6" off the floor
 #             and 6-7" away from bar face.": the middle of the tube is 5.99 in above the floor and 6.13 in out of the
 #             face of the ribs, the ring round it 2.01 in inside and 2.22 in outside (7.10 less 5.99, twice). A leg
 #             down to the floor and an arm back to the bar, each with a round foot that one screw holds ("#10 1-1/2"
 #             Mounting Screws" (2)), and a set screw up through the ring ("#8 3/4" Self-Drilling Set Screw";
 #             "through hole in the bottom of bracket")
 #   places    the walk's five, each moved to the nearest rib so that its arm lands on solid timber (the maker asks
 #             "a solid backing at least 3/4" deep" of its bar mount bracket): 1.09 m apart and 12 cm from the ends
 #             ("a bracket 2-6 inches from the end of your tubing ... and an additional bracket every 3-4 feet
 #             thereafter")
 #   light     the walk's line of light as an LED channel on the bar under the ends of the ribs, 5/8 x 3/8 in of black
 #             aluminium with a frosted lens 3/8 in wide that looks down (the channel of the lounge's steps and
 #             bench): the lamp is not seen, its light lies on the floor at the foot of the bar
 # Wear: the top of the tube rubbed dull by soles, with dark scuffs; brown tarnish underneath and in the castings,
 # which are a little rougher than the drawn tube; grime low on the legs and round the feet on the floor. The sheet
 # does not say what its two centre points measure: they are read as out of the bar face and above the floor, which
 # fits its own "6" off the floor and 6-7" away". The maker's drawing of the bracket could not be opened, so the
 # section of the leg and the arm, the feet and where their screws sit, the width of the ring and the dome of the caps
 # are this lane's, and so are the channel, its place, how bright it is and every mark of wear.
 # The rail, the rods and the light are found by their finish and their place. WITHOUT=footrail leaves them as the
 # walk has them, to compare. RAIL_LIGHT is how bright the lens is (8; the lounge's steps have 4.5).
 if 'footrail' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;TAU=2*math.pi;BX,BY=-13.29,-3.47   # The bar in hangout.js: its front looks east, its length runs north to south.
 def world(o):
  me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);return co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 def named(prefix):return [o for o in b.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith(prefix)]
 def part(prefix,x0,x1,z0,z1,y=2.6):
  # The faces of one finish whose corners all lie in a box at the bar: metres out of its middle line, above the ground, along it.
  for o in named(prefix):
   if not len(o.data.vertices):continue
   co=world(o);ok=(co[:,0]>BX+x0)&(co[:,0]<BX+x1)&(co[:,2]>z0)&(co[:,2]<z1)&(np.abs(co[:,1]-BY)<y)
   faces=[p.index for p in o.data.polygons if all(ok[v] for v in p.vertices)] if ok.any() else []
   if faces:return o,faces,co[sorted({v for i in faces for v in o.data.polygons[i].vertices})]
  return None
 brass=part('Finish caa56a',1.21,1.45,.19,.32);glow=part('LED',1.24,1.29,.07,.125);ribs=part('Walnut',1.17,1.26,.05,1.03)
 RODS=[];L=0.
 if brass:
  co=brass[2];rail=co[co[:,0]>BX+1.37];back=co[co[:,0]<BX+1.33]
  if len(rail) and len(back):
   Y0,Y1=float(rail[:,1].min()),float(rail[:,1].max());L=Y1-Y0;ys=np.sort(back[:,1]);RODS=[float((q.min()+q.max())/2) for q in np.split(ys,np.where(np.diff(ys)>.2)[0]+1)]
   OLDX=float((rail[:,0].min()+rail[:,0].max())/2);OLDZ=float((rail[:,2].min()+rail[:,2].max())/2);OLDR=float(rail[:,2].max()-rail[:,2].min())/2
 if not brass or not glow or not 4.<L<5.2 or not 2<=len(RODS)<=9:
  print('FOOT RAIL not found: the foot rail of the coffee bar in hangout.js has changed (brass %s, light %s, length %.2f m, rods %d), so it stays as the walk draws it'%(bool(brass),bool(glow),L,len(RODS)),flush=True);return
 YM=(Y0+Y1)/2;gl=glow[2];G0,G1=float(gl[:,1].min()),float(gl[:,1].max())
 if ribs:
  # A rib shows as its two sides: corners in two planes 47 mm apart, and 52 mm of air to the next rib.
  rc=ribs[2];FACE=float(rc[:,0].max());RIBBOT=float(rc[:,2].min());ys=np.sort(rc[:,1]);side=[float((q.min()+q.max())/2) for q in np.split(ys,np.where(np.diff(ys)>.01)[0]+1)]
  RIBS=list(zip(side[::2],side[1::2])) if len(side)%2==0 else []
  if not RIBS or max(c-a for a,c in RIBS)-min(c-a for a,c in RIBS)>.004 or not .03<RIBS[0][1]-RIBS[0][0]<.08:ribs=None
 if not ribs:FACE=BX+1.247;RIBBOT=.0935;RIBS=[(BY+j*.099-.0235,BY+j*.099+.0235) for j in range(-23,24)]
 MID=[(a+c)/2 for a,c in RIBS];PLACES=sorted({min(MID,key=lambda m:abs(m-y)) for y in RODS});RIBW=float(np.median([c-a for a,c in RIBS]))
 # ---- The walk's cylinder, rods and box of light go.
 gone=0
 for o,faces,_ in (brass,glow):
  bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in faces],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update();gone+=len(faces)
 R,CX,CZ,RO,RB=1.*in_,6.13*in_,5.99*in_,(7.10-5.99)*in_,1.005*in_;RW=1.25*in_;RF,TF=13/16*in_,.005
 b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get();FL=[]
 for y in PLACES:
  hit,loc,*_=s.ray_cast(dep,Vector((FACE+CX,y,.6)),Vector((0,0,-1)));FL.append(float(loc.z) if hit and -.05<loc.z<.08 else .004)
 FLOOR=float(np.median(FL));k=len(MID)//2;gap=(RIBS[k][1]+RIBS[k+1][0])/2
 hit,loc,*_=s.ray_cast(dep,Vector((FACE+.05,gap,.5)),Vector((-1,0,0)));BODY=float(loc.x) if hit and FACE-.09<loc.x<FACE-.015 else FACE-.042
 bins={}
 def add(key,V,F,smooth):
  B=bins.setdefault(key,dict(V=[],F=[],S=[],n=0));B['F']+=[tuple(B['n']+i for i in f) for f in F];B['S']+=[smooth]*len(F);B['V'].append(np.asarray(V,float));B['n']+=len(V)
 def turned(key,prof,origin,axis,n=32,smooth=True,closed=False):
  # A section turned round an axis: (metres from the axis, metres along it) from its first point to its last. A
  # point on the axis is one corner, not a ring of them. `closed` joins the last point to the first.
  origin=np.asarray(origin,float);a=np.asarray(axis,float);e1=np.cross(a,(0.,0.,1.));e1=e1/np.linalg.norm(e1) if np.linalg.norm(e1)>1e-6 else np.array((1.,0.,0.));e2=np.cross(a,e1);q=np.arange(n)*TAU/n
  ring=np.outer(np.cos(q),e1)+np.outer(np.sin(q),e2);V=[];rows=[]
  for r,t in prof:
   if r<1e-7:rows.append([len(V)]);V.append(origin+a*t)
   else:rows.append(list(range(len(V),len(V)+n)));V+=list(origin+a*t+r*ring)
  F=[];pairs=list(zip(rows[:-1],rows[1:]))+([(rows[-1],rows[0])] if closed else [])
  for A,B_ in pairs:
   for j in range(n):
    if len(A)==1 and len(B_)==1:continue
    if len(A)==1:F.append((A[0],B_[(j+1)%n],B_[j]))
    elif len(B_)==1:F.append((A[j],A[(j+1)%n],B_[0]))
    else:F.append((A[j],A[(j+1)%n],B_[(j+1)%n],B_[j]))
  add(key,V,F,smooth)
 def arc(c,r,a0,a1,n=5):return [(c[0]+r*math.cos(a),c[1]+r*math.sin(a)) for a in np.linspace(math.radians(a0),math.radians(a1),n)]
 # The tube with a domed cap in each end, as one skin from tip to tip: seen from the side, a hair line where a cap meets it.
 h=L/2;DOME=.011;LIP=.003;cap=[(R*math.sin(p),-(h+LIP)-DOME*math.cos(p)) for p in np.linspace(0.,math.pi/2,9)]
 half=cap+[(R,-h-.0003),(R-.0005,-h),(R,-h+.0003)];steps=[(R,t) for t in np.linspace(-h+.02,h-.02,46)]
 turned(('rail','tube'),half+steps+[(r,-t) for r,t in half[::-1]],(CX,0.,CZ),(0.,1.,0.),40)
 # One bracket, cast in one piece: the ring, the leg with its foot on the floor, the arm with its foot on the bar.
 w=RW/2;e=.0022;ringp=[(RB,-w)]+arc((RO-e,-w+e),e,-90,0,4)+[(RO+.0006,0.)]+arc((RO-e,w-e),e,0,90,4)+[(RB,w)]
 turned(('bracket','cast'),ringp,(CX,0.,CZ),(0.,1.,0.),48,True,True)
 def limb(length,r0=.0085,r1=.0098):
  # From the mounting face to the ring: the foot, a fillet, a shaft that thickens a little, a flare into the ring.
  p=[(0.,0.),(RF-.0005,0.),(RF,.0005)]+[(RF,TF-.0016)]+arc((RF-.0016,TF-.0016),.0016,0,90,4)+[(r0+.0022,TF)]+arc((r0+.0022,TF+.0022),.0022,270,180,4)
  f0=length-.016;p+=[(r0+(r1-r0)*x,TF+.0022+(f0-TF-.0022)*x) for x in np.linspace(.15,1.,5)]+[(r1+.0045*x**2,f0+.016*x) for x in np.linspace(.25,1.,5)]+[(r1+.0045,length+.012)]
  return p
 turned(('bracket','cast'),limb(CZ-RO),(CX,0.,0.),(0.,0.,1.),28);turned(('bracket','cast'),limb(CX-RO),(0.,0.,CZ),(1.,0.,0.),28)
 def head(key,c,axis,r,rise):turned(key,[(r,-.0002),(r,rise*.35),(r*.72,rise*.85),(r*.3,rise),(0.,rise)],c,axis,14)
 head(('bracket','screw'),(CX,.0148,TF),(0.,0.,1.),.0046,.0016);head(('bracket','screw'),(TF,0.,CZ-.0148),(1.,0.,0.),.0046,.0016)
 q=math.radians(-58);d=np.array((math.cos(q),0.,math.sin(q)));head(('bracket','screw'),np.array((CX,0.,CZ))+d*RO,d,.0037,.0022)
 # The light channel on the bar under the ends of the ribs, and its lens.
 CW,CH,LENS=5/8*in_,3/8*in_,3/8*in_;x0=BODY-FACE;x1=x0+CW;z1=RIBBOT-FLOOR-.0005;z0=z1-CH;g0,g1=G0-YM,G1-YM
 P=[(x,y,z) for x in (x0,x1) for y in (g0,g1) for z in (z0,z1)];add(('light','channel'),P,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],False)
 xa=(x0+x1-LENS)/2;xb=xa+LENS;zl=z0-.0003;add(('light','lens'),[(xa,g0+.004,zl),(xa,g1-.004,zl),(xb,g1-.004,zl),(xb,g0+.004,zl)],[(0,1,2,3)],False)
 # ---- Skins. Each knows where on its own piece a point is: how far out of the bar, how far along it, how high.
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q);minus=lambda p,q:g.math('SUBTRACT',p,q)
 def skin_of(name):m=b.data.materials.new(name);return m,Nodes(m)
 def own():
  tc=g.node('TexCoord');xyz=g.node('SeparateXYZ');g.L.new(tc.outputs['Object'],xyz.inputs[0]);who=g.node('ObjectInfo').outputs['Random']
  sh=g.node('CombineXYZ');g.put(sh,0,times(who,31.));g.put(sh,1,times(who,17.));g.put(sh,2,times(who,7.));up=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],up.inputs[0])
  return g.vec('ADD',tc.outputs['Object'],sh.outputs[0]),xyz.outputs[2],up.outputs[2]
 gold=(.78,.54,.23);BROWN=(.36,.21,.08,1.);DARK=(.10,.085,.07,1.)
 tube,g=skin_of('Coffee bar foot rail tube');at,z,nz=own();cloud=g.noise(2.2,2.,.5,(1,2,3),at);smear=g.noise(21.,3.,.6,(8,2,6),at)
 top=g.span(nz,.25,.85,0.,1.,True);under=g.span(nz,-.15,-.8,0.,1.,True)
 long=g.node('Mapping',vector_type='POINT');g.L.new(at,long.inputs['Vector']);long.inputs['Scale'].default_value=(1.,.12,1.)
 dull=times(top,g.span(g.noise(7.,3.,.6,(3,9,1),at),.32,.62,.35,1.,True));scuff=times(top,g.span(g.noise(46.,3.,.65,(6,3,8),long.outputs[0]),.60,.74,0.,1.,True))
 tarn=times(g.span(cloud,.42,.72,0.,1.,True),plus(.2,times(under,.8)))
 col=g.vec('SCALE',gold,scale=g.span(cloud,.3,.7,.94,1.05));col=g.mix(times(tarn,.22),col,BROWN);col=g.mix(times(dull,.16),col,(.62,.50,.30,1.));col=g.mix(times(scuff,.38),col,DARK)
 g.set(Base_Color=col,Metallic=1.,Roughness=plus(plus(plus(g.span(smear,.3,.7,.15,.22),times(tarn,.08)),times(dull,.16)),times(scuff,.2)),Normal=g.bump(times(g.noise(260.,2.,.5,(4,4,4),long.outputs[0]),top),.12,.0002))
 cast,g=skin_of('Coffee bar foot rail bracket');at,z,nz=own();cloud=g.noise(9.,2.,.5,(2,7,3),at);smear=g.noise(60.,3.,.6,(1,5,2),at)
 low=g.span(z,.0,.045,1.,0.,True);tarn=times(g.span(cloud,.4,.7,0.,1.,True),plus(.35,times(low,.65)));grime=times(g.span(z,.0,.012,1.,0.,True),g.span(smear,.3,.6,.5,1.,True))
 col=g.vec('SCALE',(.74,.51,.22),scale=g.span(cloud,.3,.7,.92,1.05));col=g.mix(times(tarn,.26),col,BROWN);col=g.mix(times(grime,.55),col,DARK)
 g.set(Base_Color=col,Metallic=1.,Roughness=plus(plus(g.span(smear,.3,.7,.27,.36),times(tarn,.08)),times(grime,.3)),Normal=g.bump(g.noise(420.,2.,.5,(5,1,5),at),.2,.00025))
 screw,g=skin_of('Coffee bar foot rail screw');g.set(Base_Color=(.70,.52,.26,1.),Roughness=.33,Metallic=1.)
 channel,g=skin_of('Coffee bar light channel');g.set(Base_Color=(.012,.012,.014,1.),Roughness=.42,Metallic=0.)
 lens=glow[0].data.materials[0].copy();lens.name='Coffee bar foot light';g=Nodes(lens);g.bs.inputs['Emission Strength'].default_value=env('RAIL_LIGHT',8.);lens.cycles.emission_sampling='FRONT'
 skins=dict(tube=tube,cast=cast,screw=screw,channel=channel,lens=lens);meshes={};made=0
 for (grp,skin),B in bins.items():
  me=b.data.meshes.new('Coffee bar foot rail '+grp+' '+skin);me.from_pydata(np.concatenate(B['V']).tolist(),[],B['F']);me.polygons.foreach_set('use_smooth',np.asarray(B['S'],bool));me.update()
  if skin!='lens':
   bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free();me.update()
  me.materials.append(skins[skin]);meshes[(grp,skin)]=me
 for (grp,skin),me in meshes.items():
  for k_,y in enumerate(PLACES if grp=='bracket' else [YM]):
   stand(me,None,Matrix.Translation((FACE,y,FL[k_] if grp=='bracket' else FLOOR)),'Coffee bar foot rail %s %s %d'%(grp,skin,k_));made+=len(me.polygons)
 print('FOOT RAIL of the coffee bar: a tube %.1f mm across and %.3f m long, its middle %.1f mm above the floor and %.1f mm out of the ribs (the walk: %.0f mm across, %.0f and %.0f mm), the floor %.0f mm up; %d brackets with a ring %.1f mm across and %.1f mm wide, %.3f m apart and %.0f mm from the ends, each on one of %d ribs %.0f mm wide (the walk\'s rods moved by up to %.0f mm); a light channel of %.1f x %.1f mm, %.3f m long, on the bar %.0f mm behind the ribs, its lens %.1f mm wide and %.0f mm above the floor, %.1f bright; %d faces for %d taken out'%(2*R*1000,L,CZ*1000,CX*1000,2*OLDR*1000,(OLDZ-FLOOR)*1000,(OLDX-FACE)*1000,FLOOR*1000,len(PLACES),2*RO*1000,RW*1000,float(np.median(np.diff(PLACES))) if len(PLACES)>1 else 0.,(PLACES[0]-Y0)*1000,len(RIBS),RIBW*1000,max(abs(p-min(RODS,key=lambda r:abs(r-p))) for p in PLACES)*1000,CW*1000,CH*1000,G1-G0,(FACE-BODY)*1000,LENS*1000,(z0)*1000,env('RAIL_LIGHT',8.),made,gone),flush=True)

def real_billiards():
 # The billiards table: the middle of the first look of a visitor at `billiards`, its near corner 2.3 m from the eye
 # and below it. The walk builds its top from boxes (hangout.js): four rails that run through the corners, six strips
 # of cloth for cushions that leave no opening, and a brass ring on a dark disc lying on the rail for each pocket, so
 # no ball could ever drop. Its cushions stand 2,610 x 1,350 mm apart, which is no table size. Here the top is the
 # top of a 9 ft table as the rule book and a maker have it, on the walk's body, legs and bed height:
 #   field     World Pool-Billiard Association, Tournament Table & Equipment Specifications: "100 (+ 1/8) x 50 (+ 1/8)
 #             inches (except cushions)", taken between the noses of the cushions
 #   outside   Brunswick Billiards, Gold Crown VI sell sheet: "9 ft: 114.6" x 64.8" (291.1 x 164.6 cm)", so the rails
 #             are 7.3 and 7.4 in wide (WPA: "between 4 [10.16 cm] and 7 ½ inches [19.05 cm] including the rubber
 #             cushions")
 #   heights   the nose of a cushion 63.5% of a ball above the bed (WPA: "Rail height (nose-line to table-bed) should
 #             be 63 ½% (+1 %) or between 62 ½% and 64 ½ % of the diameter of the ball"), the top of the rails 1.8 in
 #             above it (Brunswick: floor to top of slate "30.5" (77.5 cm)", floor to top of rails "32.3" (82 cm)");
 #             the bed stays where the walk has it, inside the WPA's "between 29 ¼ inches [74.295 cm] and 31 inches
 #             [78.74 cm]"
 #   cushions  "triangular in shape", 2 in from the featherstrip to the nose (WPA: "between 1 7/8 [4.76 cm] and 2
 #             inches [5.40 cm]"), under the cloth of the bed, six lengths, each cut at a pocket as the WPA has it:
 #             "142 degrees (+1)" at a corner, "104 degrees (+1)" at a side, leaning back "12 degrees minimum to15
 #             degrees maximum"
 #   pockets   the mouth between the points of the cushions: corner "between 4.5 [11.43 cm] and 4.625 inches [11.75
 #             cm]", side "between 5 [12.7 cm] and 5.125 inches [13.0175 cm]"; the shelf to the cut of the slate:
 #             corner "between 1 [2.54 cm] and 2 ¼ inches [5.715 cm]", side "between 0 and .375 inches [.9525 cm]".
 #             The cloth runs to the cut and down into it. Behind it a liner ("The pocket liners and boots should be
 #             of long wearing plastic, rubber or leather.") set into a casting that joins the rails (Brunswick:
 #             "new corner and rail castings in a brushed nickel finish"), in the walk's brass
 #   sights    "18 sights (or 17 and a name plate)", "12 ½ inches [31.75 cm] from sight to sight on a 9-foot
 #             regulation table", their middles "3 11/16 (+ ) inches [93.6625 mm (+ 3.175 mm)] from the nose of the
 #             cushion", diamonds "between 1 x 7/16 [25.4 x 11.11 mm] and 1 ¼ x 5/8 inch [31.75 x 15.875 mm]", let
 #             flush into the rail caps
 #   rails     the walk's walnut (Brunswick has "High Pressure Laminate over Solid Hardwood"), one board to a rail,
 #             with a blind of the same wood under it and a brass cap round each corner of the blind
 #   balls     "2 ¼ (+.005) inches [5.715 cm (+ .127 mm)]" (the walk's are 62 mm), racked tight with the first ball
 #             on the foot spot, a quarter of the field from the foot cushion, and the chalk let down onto the rail
 # Not from a document: the size of the cut in the slate and where its middle lies, the liner's thickness, the
 # length of the castings and their rounded corner, the depth of the rail caps and the blind, the section of the
 # cushion under its nose, which way the diamonds lie, the brass and its brushed finish, the chalk marks in the cloth
 # and on the rails and every other mark of wear.
 # The table is found by its six cushions. WITHOUT=billiards leaves it as the walk has it, to compare.
 global BILLIARDS
 if 'billiards' in os.getenv('WITHOUT',''):return
 in_=25.4e-3;TAU=2*math.pi
 def world(o):
  me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);return co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 def named(prefix):return [o for o in b.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith(prefix)]
 cush=None
 for o in named('Finish 135e4a'):
  if len(o.data.vertices)!=144:continue
  co=world(o)
  if co[:,2].min()>.6 and co[:,2].max()<1.:cush=(o,co);break
 if not cush:print('BILLIARDS not found: the cushions of the table in hangout.js have changed, so it stays as the walk draws it',flush=True);return
 lo,hi=cush[1].min(0),cush[1].max(0);cx,cy=float(lo[0]+hi[0])/2,float(lo[1]+hi[1])/2;turned=bool(hi[1]-lo[1]>hi[0]-lo[0]);hx,hy=(.90,1.55) if turned else (1.55,.90)
 def here(co,z0,z1):return (np.abs(co[:,0]-cx)<hx)&(np.abs(co[:,1]-cy)<hy)&(co[:,2]>=z0)&(co[:,2]<=z1)
 def faces_in(o,ok):return [p.index for p in o.data.polygons if all(ok[v] for v in p.vertices)]
 slab=None
 for o in named('Surface'):
  if len(o.data.vertices)!=24:continue
  co=world(o)
  if here(co,.6,1.).all() and max(co[:,0].max()-co[:,0].min(),co[:,1].max()-co[:,1].min())>2.:slab=(o,co);break
 if not slab:print('BILLIARDS not found: the bed of the table in hangout.js has changed, so it stays as the walk draws it',flush=True);return
 BED=float(slab[1][:,2].max());take={cush[0].name:(cush[0],set(faces_in(cush[0],here(cush[1],0.,2.)))),slab[0].name:(slab[0],set(range(len(slab[0].data.polygons))))};count={};walnut=None;ZA=BED;RAILW=BED
 # The frame and the rails; the brass line round the frame and the rings of the pockets (the brass ring of the cue,
 # which lies on the bed between them, stays); the dark discs under the rings; the sights.
 for prefix,z0,z1 in (('Walnut',BED-.0915,BED+.07),('Finish caa56a',BED-.0915,BED-.075),('Finish caa56a',BED+.045,BED+.08),('Finish 131c24',BED+.03,BED+.07),('Finish ede6cf',BED+.04,BED+.07)):
  count.setdefault(prefix,0)
  for o in named(prefix):
   co=world(o);ok=here(co,z0,z1);fs=faces_in(o,ok) if ok.any() else []
   if not fs:continue
   take.setdefault(o.name,(o,set()))[1].update(fs);count[prefix]+=len(fs)
   if prefix=='Walnut':walnut=o.data.materials[0];ZA=min(ZA,float(co[ok][:,2].min()));RAILW=max(RAILW,float(co[ok][:,2].max()))
 if not walnut or not count['Finish caa56a'] or not count['Finish 131c24']:
  print('BILLIARDS not found: the rails and the pockets of the table in hangout.js have changed (%s), so it stays as the walk draws it'%count,flush=True);return
 gone=0
 for o,fs in take.values():
  bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in sorted(fs)],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update();gone+=len(fs)
 # ---- Measures, in metres. u runs along the table from its middle, v across it; heights are the walk's own.
 L,WD,f=50*in_,25*in_,2*in_;OL,OW=114.6*in_/2,64.8*in_/2;BALL=2.25*in_;ZN=BED+.635*BALL;ZT=BED+1.8*in_;ZC=ZT-1.75*in_
 MC,MS=4.5625*in_,5.0625*in_;a=MC/math.sqrt(2);hs=MS/2;RH=2.25*in_;RO=RH+.006;cc=1.75*in_/math.sqrt(2);dc=.25*in_+RH;LX,LC,ro=3.5*in_,4*in_,2*in_
 T52,T14,T13=(math.tan(math.radians(v)) for v in (52,14,13));SIGHT=3.6875*in_;STEP=12.5*in_
 bins={};WV=[];WUV=[];WP=[];rnd=np.random.default_rng(31)
 def nrm(P):
  Q=np.roll(P,-1,0);return np.array((((P[:,1]-Q[:,1])*(P[:,2]+Q[:,2])).sum(),((P[:,2]-Q[:,2])*(P[:,0]+Q[:,0])).sum(),((P[:,0]-Q[:,0])*(P[:,1]+Q[:,1])).sum()))
 def face(skin,P,toward=None,away=None):
  # One flat piece with corners of its own, turned to look the way asked: along `toward`, or away from the point `away`.
  P=np.asarray(P,float);d=np.asarray(toward,float) if toward is not None else P.mean(0)-np.asarray(away,float)
  if nrm(P)@d<0:P=P[::-1]
  B=bins.setdefault(skin,dict(V=[],F=[],n=0));B['F'].append(tuple(range(B['n'],B['n']+len(P))));B['V'].append(P);B['n']+=len(P)
 def board(P,UV,piece,toward=None,away=None):
  P=np.asarray(P,float);UV=np.asarray(UV,float);d=np.asarray(toward,float) if toward is not None else P.mean(0)-np.asarray(away,float)
  if nrm(P)@d<0:P,UV=P[::-1],UV[::-1]
  WV.append(P);WUV.append(UV);WP.append(piece)
 def prism(skin,p0,p1,out,prof,cut0=0.,cut1=0.,draft=0.):
  # A section (metres behind the nose line, height) drawn along a nose line from p0 to p1; `out` looks from the cloth
  # into the rail. Each end is cut on a slant: the further behind the nose and the higher, the nearer the pocket.
  p0,p1,out=np.asarray(p0,float),np.asarray(p1,float),np.asarray(out,float);t=(p1-p0)/np.linalg.norm(p1-p0)
  def end(p,way,cut):return [np.array((*(p+out*d+t*way*(d*cut+(z-ZN)*draft)),z)) for d,z in prof]
  A,B_=end(p0,-1.,cut0),end(p1,1.,cut1);mid=(np.mean(A,0)+np.mean(B_,0))/2;n=len(prof)
  for i in range(n):face(skin,[A[i],A[(i+1)%n],B_[(i+1)%n],B_[i]],away=mid)
  face(skin,A,away=mid);face(skin,B_,away=mid)
 def plank(p0,p1,out,prof,low=None):
  # A length of wood with its grain along it: the faces between the points of its section, one figure for the piece.
  p0,p1,out=np.asarray(p0,float),np.asarray(p1,float),np.asarray(out,float);n=float(np.linalg.norm(p1-p0));piece=float(rnd.uniform());r1,r2=rnd.uniform(0,7),rnd.uniform(0,3);run=0.
  mid=np.array((*((p0+p1)/2+out*np.mean([d for d,_ in prof])),np.mean([z for _,z in prof])-(.05 if low is None else low)))
  for (d0,z0),(d1,z1) in zip(prof[:-1],prof[1:]):
   w=math.hypot(d1-d0,z1-z0);board([(*(p0+out*d0),z0),(*(p1+out*d0),z0),(*(p1+out*d1),z1),(*(p0+out*d1),z1)],[(r1,r2+run/.8),(r1+n/.8,r2+run/.8),(r1+n/.8,r2+(run+w)/.8),(r1,r2+(run+w)/.8)],piece,away=mid);run+=w
 # ---- Cushions: six lengths under the cloth, cut at the pockets.
 nose=[(f,ZT-.0015),(.0030,ZN+.0020),(.0012,ZN+.0013),(.0002,ZN+.0004),(0.,ZN-.0006),(.0006,ZN-.0018),(.0020,ZN-.0032),(.0200,BED+.0090),(.0215,BED+.0030),(.0215,BED-.0005),(f,BED-.0005)]
 for sv in (1,-1):
  for su in (1,-1):prism('cloth',(su*hs,sv*WD),(su*(L-a),sv*WD),(0,sv),nose,T14,T52,T13)
 for su in (1,-1):prism('cloth',(su*L,-(WD-a)),(su*L,WD-a),(su,0),nose,T52,T52,T13)
 # ---- Rail caps and the blind under them, between the castings.
 def cap(W):
  rr=.006;return [(f,ZT)]+[(W-rr+rr*math.sin(q),ZT-rr+rr*math.cos(q)) for q in np.linspace(0.,math.pi/2,6)]+[(W,ZC)]
 for sv in (1,-1):
  for su in (1,-1):plank((su*LC,sv*WD),(su*(L-LX),sv*WD),(0,sv),cap(OW-WD))
  plank((-(OL-ro),sv*WD),(OL-ro,sv*WD),(0,sv),[(OW-WD-.004,ZC),(OW-WD-.004,ZA),(OW-WD-.094,ZA)],low=-.05)
 for su in (1,-1):
  plank((su*L,-(WD-LX)),(su*L,WD-LX),(su,0),cap(OL-L))
  plank((su*L,-(OW-ro)),(su*L,OW-ro),(su,0),[(OL-L-.004,ZC),(OL-L-.004,ZA),(OL-L-.094,ZA)],low=-.05)
 # ---- Pockets: the casting that joins the rails, the liner in it, the boot under the slate.
 UP=(0.,0.,1.)
 def pocket(to,mid,arc,inner,outer):
  # `to` takes a point of the pocket's own plan to the table; `mid` is the middle of the cut in the slate.
  top=[(*to(p),ZT) for p in inner+outer];face('brass',top,toward=UP);c3=np.array((*to(mid),ZT))
  for p,q in zip(outer[:-1],outer[1:]):face('brass',[(*to(p),ZT),(*to(q),ZT),(*to(q),ZC-.004),(*to(p),ZC-.004)],away=c3)
  ring=lambda r,z:[np.array((*to((mid[0]+r*math.cos(q),mid[1]+r*math.sin(q))),z)) for q in arc]
  lip0,lip1,deep=ring(RH,ZT-.0008),ring(RO,ZT-.0008),ring(RH,BED-.11)
  for i in range(len(arc)-1):
   face('rubber',[lip0[i],lip0[i+1],lip1[i+1],lip1[i]],toward=UP);q=[lip0[i],lip0[i+1],deep[i+1],deep[i]];face('rubber',q,toward=np.array((*to(mid),np.mean([p[2] for p in q])))-np.mean(q,0))
  full=np.linspace(0.,TAU,33);hi_=[np.array((*to((mid[0]+RH*math.cos(q),mid[1]+RH*math.sin(q))),BED-.027)) for q in full];lo_=[p-np.array((0.,0.,.083)) for p in hi_]
  for i in range(32):q=[hi_[i],hi_[i+1],lo_[i+1],lo_[i]];face('rubber',q,toward=np.array((*to(mid),q[0][2]-.04))-np.mean(q,0))
  face('rubber',lo_[:-1],toward=UP)
  # Under the straight inner edge of the casting, behind the cushion: where the cushion is cut back, the liner shows.
  for p,q in ((inner[0],inner[1]),(inner[-2],inner[-1])):
   p,q=np.array(to(p)),np.array(to(q));back=-(p+q)/np.linalg.norm(p+q)*.0003;p,q=p-back,q-back;face('rubber',[(*p,ZT-.0008),(*q,ZT-.0008),(*q,BED-.03),(*p,BED-.03)],toward=(*(-(p+q)),0.))
 for su in (1,-1):
  for sv in (1,-1):
   to=lambda p,su=su,sv=sv:(su*(L-p[0]),sv*(WD-p[1]));W1,W2=OW-WD,OL-L;xi=-cc+math.sqrt(RO**2-(f-cc)**2);t2=math.atan2(-(f-cc),xi+cc);arc=np.linspace(t2,math.pi/2-t2-TAU,49)
   inner=[(LX,-f)]+[(-cc+RO*math.cos(q),-cc+RO*math.sin(q)) for q in arc]+[(-f,LX)]
   outer=[(-W2,LX)]+[(-W2+ro+ro*math.cos(q),-W1+ro+ro*math.sin(q)) for q in np.linspace(math.pi,1.5*math.pi,9)]+[(LX,-W1)]
   pocket(to,(-cc,-cc),arc,inner,outer)
   # The brass cap round the corner of the blind.
   k=np.linspace(math.pi,1.5*math.pi,9);r_=ro-.0025;cap_=[to((-W2+ro+r_*math.cos(q),-W1+ro+r_*math.sin(q))) for q in k];c3=np.array((*to((-W2+ro,-W1+ro)),(ZC+ZA)/2))
   for p,q in zip(cap_[:-1],cap_[1:]):face('brass',[(*p,ZC-.004),(*q,ZC-.004),(*q,ZA-.003),(*p,ZA-.003)],away=c3)
 for sv in (1,-1):
  to=lambda p,sv=sv:(p[0],sv*(WD-p[1]));W1=OW-WD;xi=math.sqrt(RO**2-(dc-f)**2);t2=math.atan2(dc-f,xi);arc=np.linspace(t2,-math.pi-t2,49)
  pocket(to,(0.,-dc),arc,[(LC,-f)]+[(RO*math.cos(q),-dc+RO*math.sin(q)) for q in arc]+[(-LC,-f)],[(-LC,-W1),(LC,-W1)])
 # ---- The bed: the cloth out to the featherstrip, cut round at the six pockets, and down into each cut.
 A_,B_=L+f,WD+f;xc=-cc+math.sqrt(RH**2-(f-cc)**2);xs=math.sqrt(RH**2-(dc-f)**2);edge=[]
 def cut(mid,p,q):
  # Round the cut in the slate from p to q, on the side that looks at the middle of the table.
  mid=np.asarray(mid,float);a0=math.atan2(p[1]-mid[1],p[0]-mid[0]);sweep=(math.atan2(q[1]-mid[1],q[0]-mid[0])-a0)%TAU
  if math.cos(a0+sweep/2-math.atan2(-mid[1],-mid[0]))<0:sweep-=TAU
  pts=[(mid[0]+RH*math.cos(a0+sweep*k/20),mid[1]+RH*math.sin(a0+sweep*k/20)) for k in range(21)];edge.extend(pts)
  for p_,q_ in zip(pts[:-1],pts[1:]):
   w=[(*p_,BED),(*q_,BED),(*q_,BED-.028),(*p_,BED-.028)];face('cloth',w,toward=np.array((*mid,BED-.014))-np.mean(w,0))
 cut((0,-(WD+dc)),(-xs,-B_),(xs,-B_));cut((L+cc,-(WD+cc)),(L-xc,-B_),(A_,-(WD-xc)));cut((L+cc,WD+cc),(A_,WD-xc),(L-xc,B_))
 cut((0,WD+dc),(xs,B_),(-xs,B_));cut((-(L+cc),WD+cc),(-(L-xc),B_),(-A_,WD-xc));cut((-(L+cc),-(WD+cc)),(-A_,-(WD-xc)),(-(L-xc),-B_))
 face('cloth',[(*p,BED) for p in edge],toward=UP)
 # ---- Sights: eighteen diamonds, flush in the caps.
 for k in (-3,-2,-1,1,2,3):
  for sv in (1,-1):
   u,v=k*STEP,sv*(WD+SIGHT);face('pearl',[(u-.3125*in_,v,ZT+.0002),(u,v-.625*in_,ZT+.0002),(u+.3125*in_,v,ZT+.0002),(u,v+.625*in_,ZT+.0002)],toward=UP)
 for k in (-1,0,1):
  for su in (1,-1):
   u,v=su*(L+SIGHT),k*STEP;face('pearl',[(u-.625*in_,v,ZT+.0002),(u,v-.3125*in_,ZT+.0002),(u+.625*in_,v,ZT+.0002),(u,v+.3125*in_,ZT+.0002)],toward=UP)
 # ---- Skins.
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q)
 def skin_of(name):m=b.data.materials.new(name);return m,Nodes(m)
 def plain(name,col,rough,metal=0.):m,g_=skin_of(name);g_.set(Base_Color=col,Roughness=rough,Metallic=metal);return m
 cloth,g=skin_of('Billiards cloth');cloud=g.noise(2.6,3.,.6,(3,1,7));nap=g.noise(900.,2.,.5,(5,2,1));patch=g.span(g.noise(1.3,2.,.5,(8,4,2)),.35,.65,.15,1.,True)
 chalk=times(g.span(g.noise(75.,2.,.55,(1,6,3)),.69,.80,0.,1.,True),patch);rubbed=times(g.span(g.noise(7.,4.,.65,(2,9,5)),.60,.80,0.,1.,True),patch)
 col=g.vec('SCALE',(.0045,.110,.0735),scale=times(g.span(cloud,.3,.7,.93,1.07),g.span(nap,.3,.7,.95,1.05)));col=g.mix(times(rubbed,.10),col,(.020,.20,.15,1.));col=g.mix(times(chalk,.30),col,(.17,.36,.52,1.))
 g.set(Base_Color=col,Roughness=.94,Sheen_Weight=.04,Sheen_Roughness=.5)
 brass,g=skin_of('Billiards casting brass');cloud=g.noise(5.,2.,.5,(1,2,3));smear=g.noise(34.,3.,.6,(8,2,6));tarn=g.span(cloud,.48,.78,0.,1.,True)
 col=g.vec('SCALE',(.78,.54,.23),scale=g.span(cloud,.3,.7,.97,1.03));col=g.mix(times(tarn,.05),col,(.36,.21,.08,1.));edge_=g.node('Bevel',samples=4);edge_.inputs[0].default_value=.0015
 brush=g.noise(1.,2.,.5,(0,0,0),g.vec('MULTIPLY',g.spot,(9.,700.,9.)))
 g.set(Base_Color=col,Metallic=1.,Roughness=plus(plus(g.span(smear,.3,.7,.31,.37),times(tarn,.03)),g.span(brush,.3,.7,-.03,.03)),Normal=g.bump(brush,.12,.0002,edge_.outputs[0]))
 # The rails take the walk's walnut, with chalk dust where it settles on what faces up.
 caps=walnut.copy();caps.name='Billiards rail wood';g=Nodes(caps);col=g.colour()
 if not isinstance(col,tuple):
  up=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],up.inputs[0])
  dust=times(times(g.span(g.noise(46.,3.,.6,(4,4,9)),.62,.80,0.,1.,True),g.span(g.noise(2.2,2.,.5,(1,7,2)),.35,.65,.1,1.,True)),g.span(up.outputs[2],.5,.9,0.,1.,True));g.set(Base_Color=g.mix(times(dust,.26),col,(.20,.38,.52,1.)))
 skins=dict(cloth=cloth,brass=brass,rubber=plain('Billiards pocket liner',(.014,.014,.015,1.),.58),pearl=plain('Billiards sight',(.80,.79,.74,1.),.16))
 M=Matrix.Translation((cx,cy,0.))@(Matrix.Rotation(math.pi/2,4,'Z') if turned else Matrix.Identity(4));made=0
 for skin,B in bins.items():
  me=b.data.meshes.new('Billiards table '+skin);me.from_pydata(np.concatenate(B['V']).tolist(),[],B['F']);me.update();me.materials.append(skins[skin]);stand(me,None,M,'Billiards table '+skin);made+=len(me.polygons)
 V=np.concatenate(WV);me=mesh_of('Billiards table rails',V,np.arange(len(V)).reshape(-1,4),np.concatenate(WUV));me.uv_layers[0].name='Grain';me.attributes.new('Piece','FLOAT','FACE').data.foreach_set('value',np.asarray(WP,np.float32))
 me.materials.append(caps);stand(me,None,M,'Billiards table rails');made+=len(me.polygons)
 # ---- The balls at their true size, racked tight on the foot spot, and the chalk down on the rail.
 e=np.array((0.,1.) if turned else (1.,0.));side=np.array((-e[1],e[0]));racked='the balls stay as the walk has them'
 for o in named('Surface'):
  n=len(o.data.vertices)
  if n<800 or n%16:continue
  co=world(o)
  if not here(co,BED-.002,BED+.09).all():continue
  q=co.reshape(16,-1,3);mid=(q.max(1)+q.min(1))/2;wide=q.max(1)-q.min(1);r0=float(np.linalg.norm(q-mid[:,None,:],axis=2).mean());r1=BALL/2
  if not .028<r0<.034 or np.abs(wide-2*r0).max()>.004:continue
  rel=mid[:,:2]-np.array((cx,cy));al,ac=rel@e,rel@side;cue=int(np.abs(al-np.median(al)).argmax());rack=np.array([i for i in range(16) if i!=cue]);way=1. if np.median(al[rack])>0 else -1.
  first=rack[np.argmin(al[rack]*way)];row=np.round((al[rack]-al[first])*way/.055);off=np.round((ac[rack]-ac[first])/.0315);new=mid.copy();new[:,2]=BED+r1
  new[rack,:2]=np.array((cx,cy))+np.outer(way*(L/2+row*2*r1*math.sin(math.pi/3)),e)+np.outer(off*r1,side)
  out=(new[:,None,:]+(q-mid[:,None,:])*(r1/r0)).reshape(-1,3);Mi=np.array(o.matrix_world.inverted());o.data.vertices.foreach_set('co',(out@Mi[:3,:3].T+Mi[:3,3]).astype(np.float32).ravel());o.data.update()
  racked='16 balls %.1f mm across (the walk %.1f), the first on the foot spot'%(2*r1*1000,2*r0*1000);break
 for o in named('Finish 2d6599'):
  co=world(o)
  if len(co)==24 and here(co,BED,BED+.12).all():o.matrix_world=Matrix.Translation((0.,0.,ZT-float(co[:,2].min())))@o.matrix_world
 BILLIARDS=(cx,cy,turned)
 print('BILLIARDS table: field %.0f x %.0f mm between the noses (the walk %.0f x %.0f), outside %.0f x %.0f mm, bed %.0f mm up, noses %.1f mm and rail tops %.1f mm above it (the walk %.0f); corner mouths %.1f mm, side mouths %.1f mm, cuts in the slate %.0f mm across; 18 sights; %s; %d faces for %d taken out (%s)'%(2*L*1000,2*WD*1000,(max(hi[0]-lo[0],hi[1]-lo[1])-.1)*1000,(min(hi[0]-lo[0],hi[1]-lo[1])-.092)*1000,2*OL*1000,2*OW*1000,BED*1000,(ZN-BED)*1000,(ZT-BED)*1000,(RAILW-BED)*1000,MC*1000,MS*1000,2*RH*1000,racked,made,gone,', '.join('%s %d'%kv for kv in count.items())),flush=True)

BILLIARDS=None   # the middle of the billiards table as real_billiards found it and which way it lies: real_tablelegs reads it
def real_tablelegs():
 # The four legs of the billiards table: two of them stand in the first look of a visitor at `billiards`, the near
 # one 2.6 m from the eye and below it. The walk turns each from four solids (hangout.js): a plain cone of walnut,
 # a brass drum 22 cm across that hangs a centimetre above the floor, a dark disc under the body and a brass ring
 # round it. Nothing is under the drum: a table of half a ton stood on four cones. Here each is a leg as a table
 # maker turns and fits one, in the walk's place, on the walk's cone and to the walk's height:
 #   leveller  a pool table leg leveller: PoolDawg, Large Leg Leveler Set (TP5069): "Base is 6.25" in diameter",
 #             thread "1/2" x 13", "chrome finish"; Cue & Case, 5069 Leg Levelers: "Bright chrome reflective finish
 #             with protective rubber wrap around the base provides more grip to the floor.", "Easy to install
 #             levelers are threaded and screw into existing table legs"; Suzo-Happ, 49-0997-01: "Heavy-Duty die cast
 #             assembly.", "Rubber molding around base to prevent floor marring.", "2" long shank." So: a cast dome
 #             6.25 in across in chrome with a band of rubber round its rim, a hexagon on its hub for the wrench
 #             (Valley-Dynamo, Dynamo pool table manual: "Screw the leg leveler completely into the legs and turn the
 #             table upright.", "Position and level the table, using an adjustable wrench.") and a 1/2-13 stud up
 #             into the leg, screwed out by 7.5 mm (Brunswick, Black Wolf II installation manual: "Thread a foot
 #             leveler into the bottom of each leg foot.", "Level the table by adjusting the other three levelers as
 #             required.")
 #   leg       the walk's cone of walnut, turned: a brass cup over its foot with a rolled rim, a plain neck and a
 #             half-round bead over it, the taper, a cove that opens out under a half-round brass band, and a round
 #             capital in the walk's dark paint that bears on the body. A blank that thick is glued up from boards,
 #             so the grain runs up the leg in strips 1 3/4 in wide, each board with a figure and a tone of its own.
 #             How a maker holds a leg (Brunswick, Allenton installation manual: leg attach brackets with "5/16-18 x
 #             3/4” hex head cap screws and 5/16 washers", "securely tighten the center bolt to the leg") is inside
 #             the body and does not show
 # Wear: dust on the dome of each leveller and on everything else that faces up, scuffs on the rubber, marks that
 # run round the foot of the leg and its brass where shoes and a mop reach, dirt in the crease over the brass cup,
 # a little tarnish, small chips along the lower edge of the paint.
 # Not from a document: the shape and the height of the dome, the hexagon and its 3/4 in, how far a leveller is
 # screwed out, every measure of the cup, the bead, the cove, the band and the capital (the band and the capital
 # keep the walk's width and height), the boards of the blank, and every mark of wear. Brunswick's own sheet for
 # the table the top is built to (Gold Crown VI: "Foot Leveler Center (L x W)" "9 ft: 79.3" x 46.1" (201.3 x 117.1
 # cm)", "The new low-profile leg base and hidden stretcher") is for a base no page draws, so the legs stay where
 # the walk has them, and its "Quick Set Leveler" is not built.
 # The legs are found under the table real_billiards made. WITHOUT=tablelegs leaves them as the walk has them.
 if 'tablelegs' in os.getenv('WITHOUT',''):return
 if not BILLIARDS:print('TABLE LEGS not built: real_billiards made no table at this stop, so the legs stay as the walk draws them',flush=True);return
 in_=25.4e-3;TAU=2*math.pi;cx,cy,turned=BILLIARDS;hx,hy=(.90,1.55) if turned else (1.55,.90)
 def world(o):
  me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);return co.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
 def named(prefix):return [o for o in b.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith(prefix)]
 def under(co):return (np.abs(co[:,0]-cx)<hx)&(np.abs(co[:,1]-cy)<hy)
 # The walk's cones stand on the floor inside the table's outline, one in each quarter of it.
 cone=None;AX=[]
 for o in named('Walnut'):
  co=world(o);low=under(co)&(np.abs(co[:,2])<.03)
  if low.sum()>=12:cone=(o,co);break
 if cone:
  co=cone[1];low=under(co)&(np.abs(co[:,2])<.03)
  for sx in (-1,1):
   for sy in (-1,1):
    q=co[low&((co[:,0]-cx)*sx>0)&((co[:,1]-cy)*sy>0)]
    if len(q)>=3:AX.append((float(q[:,0].max()+q[:,0].min())/2,float(q[:,1].max()+q[:,1].min())/2))
 if len(AX)!=4:print('TABLE LEGS not found: the legs of the table in hangout.js have changed (%d of 4 stand on the floor), so they stay as the walk draws them'%len(AX),flush=True);return
 def near(co):return np.min([np.hypot(co[:,0]-x,co[:,1]-y) for x,y in AX],0)
 d=near(co);body=under(co)&(d>.2)&(co[:,2]>.1);U=float(co[body][:,2].min()) if body.any() else 0.
 leg=(d<.16)&(co[:,2]>-.03)&(co[:,2]<U+.09);zb,zt=float(co[leg][:,2].min()),float(co[leg][:,2].max());rb=float(d[leg&(co[:,2]<zb+.002)].max());rt=float(d[leg&(co[:,2]>zt-.002)].max())
 if not (.25<U<.6 and .05<rb<.11 and rb<rt<.16 and zt>U):print('TABLE LEGS not found: the legs of the table in hangout.js have changed (body %.3f m up, cone %.3f to %.3f m), so they stay as the walk draws them'%(U,rb,rt),flush=True);return
 walnut=cone[0].data.materials[0];take=[];count={}
 for prefix in ('Walnut','Finish caa56a','Finish 131c24'):
  count[prefix]=0
  for o in named(prefix):
   co=world(o);ok=(near(co)<.16)&(co[:,2]>-.03)&(co[:,2]<U+.09)
   fs=[p.index for p in o.data.polygons if all(ok[v] for v in p.vertices)] if ok.any() else []
   if fs:take.append((o,fs));count[prefix]+=len(fs)
 if not all(count.values()):print('TABLE LEGS not found: the legs of the table in hangout.js have changed (%s), so they stay as the walk draws them'%count,flush=True);return
 paint=(.0065,.0116,.0176);old=next(o for o,_ in take if o.data.materials[0].name.startswith('Finish 131c24')).data.materials[0];bs=next((n for n in old.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if old.use_nodes else None
 if bs and not bs.inputs['Base Color'].is_linked:paint=tuple(bs.inputs['Base Color'].default_value)[:3]
 gone=0
 for o,fs in take:
  bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i in fs],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update();gone+=len(fs)
 b.context.view_layer.update();dep=b.context.evaluated_depsgraph_get();FL=[]
 for x,y in AX:
  hit,loc,*_=s.ray_cast(dep,Vector((x,y,U-.02)),Vector((0,0,-1)));FL.append(float(loc.z) if hit and -.05<loc.z<.1 else 0.)
 FLOOR=float(np.mean(FL));H=U-FLOOR;slope=(rt-rb)/(zt-zb)
 def R(z):return rb+slope*(z+FLOOR-zb)   # the walk's cone, at a height above the floor
 # ---- Measures of one leg, in metres above the floor under it.
 RBASE=6.25*in_/2;RHUB=.021;ZRIM=.0112;ZD=.030;AF=.75*in_;ZHEX=ZD+.0095;STUD=.5*in_/2;OUT=.0075;ZL=ZHEX+OUT
 ZF=ZL+.066;ZA0=ZF+.006;ZA1=ZA0+.010;BEAD=.0045;RBAND=.008;RSEAT=.1355;RCAP=.138;RN=.130;HCAP=.046
 ZB1=H-HCAP;ZB0=ZB1-2*RBAND;ZC1=ZB0-.002;ZC0=ZC1-.022;SHEET=.0016;BOARD=1.75*in_;N=96
 bins={}
 def add(key,V,F,smooth):
  B=bins.setdefault(key,dict(V=[],F=[],S=[],n=0));B['F']+=[tuple(B['n']+i for i in f) for f in F];B['S']+=[smooth]*len(F);B['V'].append(np.asarray(V,float));B['n']+=len(V)
 def lathe(key,prof,n=N,smooth=True):
  # A section turned round the axis, from its first point (metres from the axis, height) to its last. Seen with the
  # axis on the left it runs anticlockwise round the piece, so every face looks out of it.
  prof=np.asarray(prof,float);m=len(prof);a=np.arange(n)*TAU/n
  V=np.stack([np.outer(prof[:,0],np.cos(a)),np.outer(prof[:,0],np.sin(a)),np.repeat(prof[:,1:2],n,1)],-1).reshape(-1,3)
  add(key,V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)],smooth)
 # The leveller: the band of rubber, the dome, its hub, the hexagon and the stud.
 lathe('rubber',[(RBASE-.011,0.),(RBASE-.0015,0.),(RBASE-.0004,.0012),(RBASE,.0035),(RBASE,.0075),(RBASE-.0008,.0100),(RBASE-.0026,.0114),(RBASE-.0044,ZRIM+.0004)])
 r0=RBASE-.0044;lathe('chrome',[(RHUB+(r0-RHUB)*t,ZRIM+(ZD-ZRIM)*(1-t)**1.5) for t in np.linspace(1.,0.,16)]+[(RHUB-.0020,ZD+.0011),(RHUB-.0048,ZD+.0015)])
 lathe('chrome',[(RHUB-.0048,ZD+.0015),(.0090,ZD+.0015)],48,False)
 rc=AF/2/math.cos(math.pi/6);hexa=[(rc*math.cos(k*TAU/6),rc*math.sin(k*TAU/6)) for k in range(6)]
 add('chrome',[(x,y,z) for z in (ZD+.0010,ZHEX) for x,y in hexa],[(k,(k+1)%6,6+(k+1)%6,6+k) for k in range(6)]+[tuple(range(6,12))],False)
 lathe('zinc',[(STUD,ZHEX),(STUD,ZL+.003)],20)
 # The leg: the brass cup over its foot, the band under the capital, the capital.
 Rf=lambda z:R(z)+SHEET
 lathe('brass',[(.0085,ZL),(Rf(ZL)-.0030,ZL)],N,False)
 lathe('brass',[(Rf(ZL)-.0030,ZL),(Rf(ZL)-.0012,ZL+.0006),(Rf(ZL)-.0002,ZL+.0020),(Rf(ZL+.0045),ZL+.0045),(Rf(ZL+.03),ZL+.03),(Rf(ZF-.0090),ZF-.0090)]+[(Rf(ZF)+a_,ZF-c_) for a_,c_ in ((.0010,.0080),(.0021,.0066),(.0026,.0048),(.0024,.0030),(.0015,.0014),(.0002,.0004))])
 lathe('brass',[(Rf(ZF)+.0002,ZF-.0004),(R(ZF)+.0002,ZF)],N,False)
 lathe('brass',[(RN+.0004,ZB0),(RSEAT,ZB0)],N,False);lathe('brass',[(RSEAT+RBAND*math.sin(q),ZB0+RBAND-RBAND*math.cos(q)) for q in np.linspace(0.,math.pi,13)])
 lathe('paint',[(RSEAT-.001,ZB1),(RCAP-.0030,ZB1)],N,False);lathe('paint',[(RCAP-.0030,ZB1),(RCAP-.0009,ZB1+.0009),(RCAP,ZB1+.0030),(RCAP,H-.0022),(RCAP-.0007,H-.0007),(RCAP-.0022,H)])
 rnd=np.random.default_rng(47)
 def timber(prof_runs):
  # The turned walnut of one leg, glued up from boards: every strip of the surface belongs to the board it was cut
  # from, with that board's own place in the scan and its own tone. The grain runs up the leg.
  a=np.arange(N+1)*TAU/N;mid=(a[:-1]+a[1:])/2;slab=np.round(.097*np.cos(mid)/BOARD).astype(int);ks=sorted(set(slab.tolist()));off={k:(rnd.uniform(0,7),rnd.uniform(0,3),rnd.uniform()) for k in ks}
  V=[];F=[];UV=[];P=[];n0=0
  for prof in prof_runs:
   prof=np.asarray(prof,float);m=len(prof);V.append(np.stack([np.outer(prof[:,0],np.cos(a[:-1])),np.outer(prof[:,0],np.sin(a[:-1])),np.repeat(prof[:,1:2],N,1)],-1).reshape(-1,3))
   run=np.concatenate([[0.],np.cumsum(np.hypot(np.diff(prof[:,0]),np.diff(prof[:,1])))])+prof[0,1]
   for i in range(m-1):
    for j in range(N):
     o1,o2,pc=off[int(slab[j])];F.append((n0+i*N+j,n0+i*N+(j+1)%N,n0+(i+1)*N+(j+1)%N,n0+(i+1)*N+j));P.append(pc)
     UV+=[(run[i]/.8+o1,.097*a[j]/.8+o2),(run[i]/.8+o1,.097*a[j+1]/.8+o2),(run[i+1]/.8+o1,.097*a[j+1]/.8+o2),(run[i+1]/.8+o1,.097*a[j]/.8+o2)]
   n0+=m*N
  me=b.data.meshes.new('Billiards leg timber');me.from_pydata(np.concatenate(V).tolist(),[],F);me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.update()
  me.uv_layers.new(name='Grain').data.foreach_set('uv',np.asarray(UV,np.float32).ravel());me.attributes.new('Piece','FLOAT','FACE').data.foreach_set('value',np.asarray(P,np.float32));return me,len(ks)
 runs=[[(R(ZF),ZF),(R(ZA0),ZA0)],[(R(ZA0+BEAD)+BEAD*math.sin(q),ZA0+.005-.005*math.cos(q)) for q in np.linspace(0.,math.pi,11)],
       [(R(z),z) for z in np.linspace(ZA1,ZC0,5)]+[(R(ZC0)+(RN-R(ZC0))*(1-math.cos(q)),ZC0+(ZC1-ZC0)*math.sin(q)) for q in np.linspace(0.,math.pi/2,12)[1:]],[(RN,ZC1),(RN,ZB0)]]
 # ---- Skins. Each knows where on its own leg a point is: how far from the axis, how high above the floor.
 times=lambda p,q:g.math('MULTIPLY',p,q);plus=lambda p,q:g.math('ADD',p,q)
 def skin_of(name):m=b.data.materials.new(name);return m,Nodes(m)
 def own():
  tc=g.node('TexCoord');xyz=g.node('SeparateXYZ');g.L.new(tc.outputs['Object'],xyz.inputs[0]);z=xyz.outputs[2]
  who=g.node('ObjectInfo').outputs['Random'];sh=g.node('CombineXYZ');g.put(sh,0,times(who,31.));g.put(sh,1,times(who,17.));g.put(sh,2,times(who,7.));up=g.node('SeparateXYZ');g.L.new(g.where.outputs['Normal'],up.inputs[0])
  at=g.vec('ADD',tc.outputs['Object'],sh.outputs[0]);return at,z,up.outputs[2],g.vec('MULTIPLY',at,(1.,1.,14.))
 DUST=(.33,.30,.25,1.);gold=(.78,.54,.23)
 def lying(at,nz,scale,seed,least=.35,first=.32):return times(g.span(nz,.3,.85,0.,1.,True),g.span(g.noise(scale,3.,.6,seed,at),first,.74,least,1.,True))
 wood=walnut.copy();wood.name='Billiards leg wood';g=Nodes(wood);col=g.colour()
 if not isinstance(col,tuple):
  at,z,nz,round_=own();low=g.span(z,ZF+.004,ZF+.13,1.,0.,True);scuff=times(low,g.span(g.noise(60.,3.,.6,(3,1,4),round_),.56,.70,0.,1.,True));dust=lying(at,nz,30.,(7,5,2));grime=g.span(z,ZF+.0005,ZF+.0060,1.,0.,True)
  col=g.mix(times(scuff,.24),col,(.34,.27,.20,1.));col=g.mix(times(grime,.55),col,(.035,.028,.022,1.));col=g.mix(times(dust,.42),col,DUST);rs=g.bs.inputs['Roughness'];rough=rs.links[0].from_socket if rs.is_linked else rs.default_value
  g.set(Base_Color=col,Roughness=plus(plus(rough,times(scuff,.18)),times(dust,.25)))
 brass,g=skin_of('Billiards leg brass');at,z,nz,round_=own();cloud=g.noise(4.,2.,.5,(1,2,3),at);smear=g.noise(28.,3.,.6,(8,2,6),at);low=g.span(z,ZL,ZF+.02,1.,0.,True)
 tarn=times(g.span(cloud,.45,.75,0.,1.,True),plus(.35,times(low,.65)));scuff=times(low,g.span(g.noise(60.,3.,.6,(5,3,1),round_),.54,.68,0.,1.,True));dust=lying(at,nz,30.,(2,5,7))
 spun=g.noise(1.,2.,.5,(0,0,0),g.vec('MULTIPLY',at,(6.,6.,1400.)))
 col=g.vec('SCALE',gold,scale=g.span(cloud,.3,.7,.95,1.04));col=g.mix(times(tarn,.16),col,(.36,.21,.08,1.));col=g.mix(times(scuff,.30),col,(.15,.11,.07,1.));col=g.mix(times(dust,.45),col,DUST)
 g.set(Base_Color=col,Metallic=g.span(dust,0.,1.,1.,.45),Roughness=plus(plus(plus(g.span(smear,.3,.7,.25,.33),times(tarn,.07)),times(scuff,.16)),times(dust,.30)),Normal=g.bump(spun,.10,.0002))
 cap,g=skin_of('Billiards leg capital');at,z,nz,round_=own();cloud=g.noise(5.,3.,.6,(2,2,2),at);chip=times(g.span(z,ZB1+.0004,ZB1+.0040,1.,0.,True),g.span(g.noise(170.,2.,.5,(8,8,3),at),.60,.70,0.,1.,True))
 col=g.vec('SCALE',paint,scale=g.span(cloud,.3,.7,.88,1.12));g.set(Base_Color=g.mix(chip,col,(.060,.030,.016,1.)),Roughness=g.span(cloud,.3,.7,.30,.40),Normal=g.bump(g.noise(500.,2.,.5,(1,1,1),at),.15,.0002))
 chrome,g=skin_of('Billiards leg leveller chrome');at,z,nz,round_=own();film=g.noise(9.,3.,.6,(4,1,7),at);dust=lying(at,nz,22.,(7,5,2),.06,.46)
 g.set(Base_Color=g.mix(times(dust,.60),(.86,.87,.88,1.),DUST),Metallic=g.span(dust,0.,1.,1.,.40),Roughness=plus(g.span(film,.3,.7,.05,.13),times(dust,.45)))
 rubber,g=skin_of('Billiards leg leveller rubber');at,z,nz,round_=own();dust=lying(at,nz,30.,(3,3,8));scuff=g.span(g.noise(50.,3.,.6,(6,1,1),round_),.58,.74,0.,1.,True)
 col=g.mix(times(scuff,.25),(.016,.016,.018,1.),(.11,.11,.11,1.));g.set(Base_Color=g.mix(times(dust,.50),col,DUST),Roughness=plus(.62,times(dust,.25)))
 zinc,g=skin_of('Billiards leg leveller stud');at,z,nz,round_=own();g.set(Base_Color=(.55,.55,.56,1.),Metallic=1.,Roughness=.36,Normal=g.bump(g.math('SINE',times(z,TAU*13/in_)),.6,.0005))
 skins=dict(rubber=rubber,chrome=chrome,zinc=zinc,brass=brass,paint=cap)
 # ---- Four of them: each leg and each leveller turned its own way, each leg from a blank of its own.
 meshes={};made=0;boards=0
 for skin,B in bins.items():
  me=b.data.meshes.new('Billiards leg '+skin);me.from_pydata(np.concatenate(B['V']).tolist(),[],B['F']);me.polygons.foreach_set('use_smooth',np.asarray(B['S'],bool));me.update();me.materials.append(skins[skin]);meshes[skin]=me
 for k,(x,y) in enumerate(AX):
  foot=Matrix.Translation((x,y,FL[k]))@Matrix.Rotation(rnd.uniform(0,TAU),4,'Z');post=Matrix.Translation((x,y,FL[k]))@Matrix.Rotation(rnd.uniform(0,TAU),4,'Z')
  for skin,me in meshes.items():stand(me,None,foot if skin in ('rubber','chrome','zinc') else post,'Billiards leg %d %s'%(k,skin));made+=len(me.polygons)
  me,boards=timber(runs);me.materials.append(wood);stand(me,None,post,'Billiards leg %d timber'%k);made+=len(me.polygons)
 print('TABLE LEGS: 4 where the walk has them, %.0f mm from the floor (%.0f mm up) to the body; leveller %.1f mm across and %.1f mm high with a %.1f mm stud, screwed out %.1f mm; brass cup %.0f mm high and %.0f mm across at its foot; walnut %.0f to %.0f mm across from %d boards of %.1f mm; band %.0f mm and capital %.0f mm across; %d faces for %d taken out (%s)'%(H*1000,FLOOR*1000,2*RBASE*1000,ZHEX*1000,2*STUD*1000,OUT*1000,(ZF-ZL)*1000,2*Rf(ZL)*1000,2*R(ZF)*1000,2*R(ZC0)*1000,boards,BOARD*1000,2*(RSEAT+RBAND)*1000,2*RCAP*1000,made,gone,', '.join('%s %d'%kv for kv in count.items())),flush=True)

def real_rug():
 # The red rug under the seats in the lobby of a hall, 3.40 x 8.10 m in halls A and C; its edge runs .8 m from the visitor
 # at `waiting` and it fills the lower half of the first look there. The model draws it as a box 12 mm high with a
 # picture of noise on it (render/interiors/hall.py): a red smear without a thread in it, cut off at the concrete in a
 # ruler line, that ran on under the ring of light round the platform. Here it is a wool loop-pile carpet, loop by loop:
 #   pile     3/8 gauge, so a row every 9.5 mm; pile 9.5 mm high, 12.5 mm with its backing (GH Commercial, Salisbury:
 #            "Textured Loop Pile", "10.5/10cm (3/8th Gauge)", "9.5 (+/- 1)mm", total "12.5 (+/- 1)mm", "Yarn: Wool"; its
 #            roll is 3.66 m wide, so 3.40 m is cut from one width and has no seam); a loop every 5.86 mm along the row
 #            (Unique Carpets, Troy II, a "large-scale Berber-loop": 26 stitches in 6 in). Three loops in ten are 2.6 mm lower,
 #            in runs of a few stitches, which is what makes a loop pile textured. The rows run the length of the rug
 #   yarn     heathered: each loop is somewhere between near-black and rose, most of them the walk's deep red, each row
 #            a shade apart, and the pile lies over in soft patches
 #   edge     serged: yarn wrapped round it in a roll 1/2 in wide (Stark, Fabrication, gives machine serging
 #            3/8 to 1/2 in: "a tightly-wrapped thread around the edges"), lower than the pile, that wanders by some
 #            2 mm as a cut edge does. Round the platform the rug is cut to the ring, 13 mm clear of its light
 #   wear     greyer where people walk from the door to the seats and where their feet rest before the sofas, soiled
 #            along the edge they step onto, and a dark ring where a leg or the foot of a table presses the pile down
 #            (Carpet and Rug Institute, technical bulletin of 27 July 2017: "Crushing is the restorable or
 #            non-restorable loss of pile thickness due to foot traffic.", "The weight of heavy pieces of furniture can
 #            put indentations in carpet."; CleanLink, Overcoming Shading: "Traffic Lanes Gray")
 # Not from a document: the shape of a loop, how many lie low and how low, every colour, the wander of the edge, the
 # 13 mm, where people walk and how much it shows. The loops stand in square pieces of some 42 cm, seven kinds in no
 # order, each piece with its own dyes; the few that the ring cuts are made one by one. Only a rug within 12 m of the
 # eye gets it (halls B and D have one of 3.10 x 7.20 m, 1 m behind the visitor at `reception`; `lobby` sees this one from 8.4 m). It comes after real_mulch, so no
 # ray that measures the ground is tried against the loops. WITHOUT=rug leaves the model's box.
 if 'rug' in os.getenv('WITHOUT','').split(',') or stop.get('hall') not in (0,1,2,3):return
 TAU=2*math.pi;turn=place_of(stop['hall']);back=turn.inverted();eye=back@pos(*stop['eye']);rnd=np.random.default_rng(61)
 made_of=lambda o:o.data.materials[0].name.split('.')[0] if o.type=='MESH' and len(o.data.materials) and o.data.materials[0] else ''
 def spread(o):
  p=np.array([back@(o.matrix_basis@Vector(c_)) for c_ in o.bound_box]);return p.min(0),p.max(0)
 inside_=[(o,)+spread(o) for o in b.data.objects if o.get('hall') and o.type=='MESH']
 olds=[(o,lo,hi) for o,lo,hi in inside_ if made_of(o)=='rug' and math.hypot(max(lo[0]-eye.x,eye.x-hi[0],0.),max(lo[1]-eye.y,eye.y-hi[1],0.))<12.]
 if not olds:print('RUG none within 12 m of the eye',flush=True);return
 old,lo,hi=olds[0];x0,y0,z0=lo;x1,y1,_=hi
 INCH=.0254;THICK,PILE,GAUGE,STITCH,SERGE,GAP=.0125,.0095,.375*INCH,6*INCH/26,.5*INCH,.013
 # ---- The outline, a point every 3 mm: a rectangle, cut round the lit platform where the walk runs it under the ring.
 ring=next(((lo_+hi_)/2 for o,lo_,hi_ in inside_ if made_of(o)=='warm' and abs(hi_[0]-lo_[0]-3.6)<.06 and abs(hi_[1]-lo_[1]-3.6)<.06),None);RC=1.80+GAP
 def run(p,q):n=max(2,int(math.dist(p,q)/.003));return [(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n) for i in range(n)]
 path=run((x0,y0),(x1,y0))+run((x1,y0),(x1,y1))+run((x1,y1),(x0,y1));bite=ring is not None and ring[0]<x0<ring[0]+RC-.002 and y0<ring[1]<y1
 if bite:
  a=math.acos((x0-ring[0])/RC);h=RC*math.sin(a);n=int(2*a*RC/.003);path+=run((x0,y1),(x0,ring[1]+h))+[(ring[0]+RC*math.cos(a-2*a*i/n),ring[1]+RC*math.sin(a-2*a*i/n)) for i in range(n)]+run((x0,ring[1]-h),(x0,y0))
 else:path+=run((x0,y1),(x0,y0))
 P=np.array(path);N=len(P);soft=lambda A,k:sum(np.roll(A,i,0) for i in range(-k,k+1))/(2*k+1)
 P=soft(soft(P,3),3);step=np.linalg.norm(np.roll(P,-1,0)-P,axis=1);along=np.concatenate([[0.],np.cumsum(step)]);whole=along[-1];s_=along[:-1]
 T=soft(np.roll(P,-1,0)-np.roll(P,1,0),2);T/=np.linalg.norm(T,axis=1)[:,None];IN=np.stack([-T[:,1],T[:,0]],1)
 wave=sum(rnd.uniform(.5,1.)*np.sin(TAU*k*s_/whole+rnd.uniform(0,TAU)) for k in rnd.integers(int(whole/2.4),int(whole/.45),12))*.00062;P=P+IN*wave[:,None]
 # ---- The edge: yarn wrapped round it, a half-round roll half an inch wide that stands on the floor.
 K=10;a=np.linspace(0.,math.pi,K);d=np.concatenate([[.0010],SERGE/2*(1-np.cos(a))]);z=np.concatenate([[.0003],.0016+.0088*np.sin(a)**.8]);z[-1]=.0030;K+=1
 V=np.concatenate([P[:,None]+IN[:,None]*d[None,:,None],np.broadcast_to((z0+z)[None,:,None],(N,K,1))],2).reshape(-1,3);ix=np.arange(N*K).reshape(N,K);nx_=np.roll(ix,-1,0)
 F=np.stack([ix[:,:-1],nx_[:,:-1],nx_[:,1:],ix[:,1:]],-1).reshape(-1,4)
 yarn=b.data.materials.new('Rug edge yarn');me=mesh_of('Rug edge',V,F);me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.attributes.new('Along','FLOAT','POINT').data.foreach_set('value',np.repeat(s_,K).astype(np.float32));me.attributes.new('Across','FLOAT','POINT').data.foreach_set('value',np.tile(np.arange(K)/(K-1.),N).astype(np.float32))
 stand(me,yarn,turn,'Rug edge')
 # ---- The backing under the loops.
 back_=b.data.materials.new('Rug backing');bm=bmesh.new();Q=(P+IN*.006)[::6];bm.faces.new([bm.verts.new((x,y,z0+THICK-PILE)) for x,y in Q]);bmesh.ops.triangulate(bm,faces=bm.faces[:]);me=b.data.meshes.new('Rug backing');bm.to_mesh(me);bm.free();stand(me,back_,turn,'Rug backing')
 # ---- The loops, in rows that run the length of the rug, in square pieces that repeat in no order.
 X0,X1,Y0,Y1=x0+SERGE-.0022,x1-SERGE+.0022,y0+SERGE-.0022,y1-SERGE+.0022;side_=env('RUG_PIECE',.42)
 nx=max(1,round((X1-X0)/side_));ny=max(1,round((Y1-Y0)/side_));wx,wy=(X1-X0)/nx,(Y1-Y0)/ny;rows,st=round(wx/GAUGE),round(wy/STITCH);gx,gy=wx/rows,wy/st
 seg=8;phi=np.radians((30.,61.,96.));th=np.arange(seg)/seg*TAU
 dome=np.concatenate([[(0.,0.,1.)]]+[np.stack([math.sin(p)*np.cos(th),math.sin(p)*np.sin(th),np.full(seg,math.copysign(abs(math.cos(p))**.85,math.cos(p)))],1) for p in phi]);tri=[(0,1+i,1+(i+1)%seg) for i in range(seg)]
 for k in range(2):tri+=[t_ for i in range(seg) for t_ in ((1+k*seg+i,1+(k+1)*seg+i,1+(k+1)*seg+(i+1)%seg),(1+k*seg+i,1+(k+1)*seg+(i+1)%seg,1+k*seg+(i+1)%seg))]
 tri=np.array(tri);phase=rnd.random(rows)*gy
 def drift(r,shape,k):
  # Runs along a row: noise that holds for some k stitches, even from 0 to 1.
  q=r.normal(size=shape);q=sum(np.roll(q,i,1) for i in range(k));o_=np.argsort(np.argsort(q.ravel()));return (o_/(o_.size-1.)).reshape(shape)
 def loops(seed,keep=None,at=(0.,0.)):
  r=np.random.default_rng(seed);R_,S_=np.meshgrid(np.arange(rows),np.arange(st),indexing='ij');n=rows*st
  cx=((R_+.5)*gx+r.normal(0,.00042,R_.shape)).ravel();cy=((S_*gy+phase[:,None])%wy+r.normal(0,.00040,R_.shape)).ravel()
  low=(drift(r,R_.shape,4)<env('RUG_LOW',.30)).ravel();tone=(.40*r.random(R_.shape)+.60*drift(r,R_.shape,4)).ravel();tone=np.argsort(np.argsort(tone))/(n-1.)
  ax_=.00445*(1+r.normal(0,.07,n));ay_=.0039*(1+r.normal(0,.08,n));top=THICK-low*.0026+np.clip(r.normal(0,.00042,n),-.001,.001);az_=np.full(n,.0062);tw=r.normal(0,.22,n);lx,ly=r.normal(0,.00055,n),-.0011+r.normal(0,.0006,n)
  if keep is not None:
   m=keep(cx+at[0],cy+at[1])
   if not m.any():return None
   cx,cy,low,tone,ax_,ay_,top,az_,tw,lx,ly=[v[m] for v in (cx,cy,low,tone,ax_,ay_,top,az_,tw,lx,ly)];n=len(cx)
  D=dome[None];c_,q_=np.cos(tw)[:,None],np.sin(tw)[:,None];u,v=D[...,0]*ax_[:,None],D[...,1]*ay_[:,None];w=D[...,2]
  V=np.stack([cx[:,None]+c_*u-q_*v+lx[:,None]*w,cy[:,None]+q_*u+c_*v+ly[:,None]*w,z0+(top-az_)[:,None]+az_[:,None]*w],-1);m_=len(dome)
  me=mesh_of('Rug loops',V.reshape(-1,3),(tri[None]+np.arange(n)[:,None,None]*m_).reshape(-1,3));me.polygons.foreach_set('use_smooth',np.ones(n*len(tri),bool));me.attributes.new('Tone','FLOAT','POINT').data.foreach_set('value',np.repeat(tone,m_).astype(np.float32));me.materials.append(wool);return me
 wool=b.data.materials.new('Rug wool loops');kinds=[loops(700+k) for k in range(int(env('RUG_KINDS',7)))];last=np.full((nx,ny),-1);cuts=0
 for i in range(nx):
  for j in range(ny):
   ox,oy=X0+i*wx,Y0+j*wy
   if bite:
    near=math.hypot(max(ox-ring[0],0.,ring[0]-ox-wx),max(oy-ring[1],0.,ring[1]-oy-wy));far=max(math.hypot(px-ring[0],py-ring[1]) for px in (ox,ox+wx) for py in (oy,oy+wy))
    if far<RC+SERGE:continue
    if near<RC+SERGE+.006:
     me=loops(9000+i*97+j,lambda x,y:np.hypot(x-ring[0],y-ring[1])>RC+SERGE-.0022,(ox,oy));cuts+=1
     if me:stand(me,None,turn@Matrix.Translation((ox,oy,0)),'Rug loops cut')
     continue
   k=int(rnd.choice([q for q in range(len(kinds)) if q not in (last[i-1,j] if i else -1,last[i,j-1] if j else -1)]));last[i,j]=k;stand(kinds[k],None,turn@Matrix.Translation((ox,oy,0)),'Rug loops')
 # ---- Where it is walked on, soiled and pressed down: a map of the whole rug, a dot every 5 mm.
 w_,h_=int((x1-x0)/.005),int((y1-y0)/.005);X,Y=np.meshgrid(x0+(np.arange(w_)+.5)*(x1-x0)/w_,y0+(np.arange(h_)+.5)*(y1-y0)/h_)
 def cloud(size,seed):
  q=np.random.default_rng(seed).normal(size=(h_,w_));fy,fx=np.fft.fftfreq(h_,.005)[:,None],np.fft.rfftfreq(w_,.005)[None];q=np.fft.irfft2(np.fft.rfft2(q)*np.exp(-(fx*fx+fy*fy)*(size*1.6)**2),(h_,w_));return (q-q.mean())/q.std()
 def way(points):
  D=np.full(X.shape,9.)
  for (ax,ay),(bx_,by_) in zip(points,points[1:]):
   vx,vy=bx_-ax,by_-ay;t_=np.clip(((X-ax)*vx+(Y-ay)*vy)/(vx*vx+vy*vy),0.,1.);D=np.minimum(D,np.hypot(X-ax-t_*vx,Y-ay-t_*vy))
  return D
 A=stop['hall'] in (0,2);ways=[[(20.0,42.35),(20.8,41.75),(22.2,41.35)],[(20.25,43.0),(20.7,41.7),(20.75,40.5),(21.55,39.4),(22.15,37.9),(22.2,36.6)],[(20.0,36.9),(20.55,36.4),(20.75,35.6),(21.2,35.2)]] if A else [[(11.4,42.0),(12.0,42.1),(13.3,42.1)],[(11.9,37.0),(12.1,38.6),(12.2,39.4),(13.2,40.0),(13.4,41.2)],[(11.4,38.6),(12.4,38.4),(13.3,38.2)]]
 worn=np.zeros_like(X)
 for w__ in ways:worn=np.maximum(worn,np.exp(-(way(w__)/(.33+.05*cloud(.5,5)))**2))
 for cx,cy in ([(22.28,41.4),(22.28,36.4)] if A else [(13.4,42.1),(13.4,38.2)]):worn=np.maximum(worn,.9*np.exp(-((X-cx)/.20)**2-((Y-cy)/.72)**4))
 worn=np.clip(worn*(.86+.16*cloud(.16,6)),0.,1.);edge=np.minimum(np.minimum(X-x0,x1-X),np.minimum(Y-y0,y1-Y));soil=np.clip(np.exp(-edge/.09)*(.35+.65*worn)*(1+.4*cloud(.12,7))+.30*worn+.10*np.clip(cloud(.22,8)-1.1,0.,1.),0.,1.)
 legs=[(l_,h__) for o,l_,h__ in inside_ if l_[2]<z0+.02 and h__[2]<z0+.9 and max(h__[0]-l_[0],h__[1]-l_[1])<.62 and x0<l_[0] and h__[0]<x1 and y0<l_[1] and h__[1]<y1 and o is not old]
 for l_,h__ in legs:
  r_=(h__[0]-l_[0])/2;D=np.hypot(X-(l_[0]+h__[0])/2,Y-(l_[1]+h__[1])/2)-r_;soil=np.maximum(soil,.8*np.exp(-(np.maximum(D,0.)/.012)**2))
 lay_=np.clip(.5+.5*np.tanh(1.3*(.75*cloud(.42,9)+.45*cloud(.15,10))),0.,1.)
 px=np.ones((h_,w_,4),np.float32);px[...,0],px[...,1],px[...,2]=worn,soil,lay_;wear=b.data.images.new('Rug wear',w_,h_,alpha=False,float_buffer=False);wear.colorspace_settings.name='Non-Color';wear.pixels.foreach_set(px.ravel());wear.update()
 # ---- Wool. Each loop has its own dye, each row is a shade apart, and the pile lies over in soft patches.
 X_AX,Y_AX,ORG=[tuple(v) for v in (turn.to_3x3()@Vector((1,0,0)),turn.to_3x3()@Vector((0,1,0)),turn.translation)]
 tone_=lambda k,d:tuple(float(v) for v in os.getenv(k,d).split(','))
 for m in (wool,yarn,back_):
  g=Nodes(m);times=lambda p,q:g.math('MULTIPLY',p,q);off=g.vec('SUBTRACT',g.spot,ORG)
  def axis(v):n=g.node('VectorMath',operation='DOT_PRODUCT');g.put(n,0,off);g.put(n,1,v);return n.outputs['Value']
  u,v=axis(X_AX),axis(Y_AX);at=g.node('CombineXYZ');g.put(at,0,g.span(u,x0,x1,0.,1.));g.put(at,1,g.span(v,y0,y1,0.,1.));t=g.node('TexImage',extension='EXTEND');t.image=wear;g.L.new(at.outputs[0],t.inputs[0]);rgb=g.node('SeparateColor');g.L.new(t.outputs[0],rgb.inputs[0]);walked,dirt,lie=rgb.outputs
  g.bs.inputs['Specular IOR Level'].default_value=.18;g.set(Roughness=.92,Sheen_Weight=env('RUG_SHEEN',.24),Sheen_Roughness=.5,Sheen_Tint=(1.,.78,.77,1.))
  if m==back_:g.set(Base_Color=(.011,.0030,.0040,1.));continue
  if m==wool:
   who=g.math('FRACT',g.math('ADD',g.node('Attribute',attribute_name='Tone').outputs['Fac'],g.node('ObjectInfo').outputs['Random']));ramp=g.node('ValToRGB');g.L.new(who,ramp.inputs[0]);e=ramp.color_ramp;e.interpolation='LINEAR'
   stops=((0.,tone_('RUG_DARK','.017,.0042,.0062')),(.16,tone_('RUG_DEEP','.062,.0068,.0100')),(.50,tone_('RUG_RED','.112,.0100,.0145')),(.84,tone_('RUG_PALE','.170,.0210,.0265')),(1.,tone_('RUG_FLECK','.275,.0800,.0790')))
   while len(e.elements)<len(stops):e.elements.new(.5)
   for q,(at_,c_) in zip(e.elements,stops):q.position=at_;q.color=(*c_,1.)
   row=g.math('FLOOR',g.math('DIVIDE',g.math('SUBTRACT',u,X0),gx));dye=g.node('TexWhiteNoise',noise_dimensions='1D');g.L.new(row,dye.inputs['W']);strand=g.node('CombineXYZ');g.put(strand,0,times(row,.73));g.put(strand,1,times(v,7.));run_=g.noise(1.,2.,.5,at=strand.outputs[0])
   col=g.vec('SCALE',ramp.outputs[0],scale=times(times(g.span(dye.outputs['Value'],0.,1.,.90,1.09),g.span(run_,.3,.7,.88,1.12)),g.span(lie,0.,1.,1.-env('RUG_LIE',.13),1.+env('RUG_LIE',.13))))
   g.set(Normal=g.bump(g.noise(620.,2.,.6),.5,.0007))
  else:
   s1,c1=g.node('Attribute',attribute_name='Along').outputs['Fac'],g.node('Attribute',attribute_name='Across').outputs['Fac'];turns=g.math('SINE',times(g.math('ADD',s1,times(c1,.0011)),TAU/.0031));col=g.vec('SCALE',tone_('RUG_EDGE','.118,.0130,.0180'),scale=times(g.span(turns,-1.,1.,.74,1.12),g.span(g.noise(6.,3.,.6),.3,.7,.84,1.14)));g.set(Normal=g.bump(turns,.7,.0005))
  col=g.mix(times(walked,env('RUG_WALKED',.26)),col,(.060,.028,.0275,1.));col=g.mix(times(dirt,env('RUG_SOIL',.42)),col,(.034,.0200,.0175,1.));g.set(Base_Color=col)
 old.hide_render=True   # hidden, not removed: real_materials still holds the pieces of the halls
 print('RUG %.2f x %.2f m, cut round the platform: %s; %d rows %.2f mm apart, a loop every %.2f mm, %.1f million loops in %d pieces of %d kinds and %d cut to the ring; edge %.1f m of wrapped yarn; %d legs and table feet pressed in; the nearest %.2f m from the eye'%(x1-x0,y1-y0,bite,nx*rows,gx*1000,gy*1000,nx*rows*ny*st/1e6,int((last>=0).sum()),len(kinds),cuts,whole,len(legs),math.sqrt(max(x0-eye.x,eye.x-x1,0.)**2+max(y0-eye.y,eye.y-y1,0.)**2+(eye.z-z0)**2)),flush=True)
def real_concrete():
 # The polished concrete under the halls: the shop, the lobby, the classroom, the corridor and the parts office. The model
 # lays one picture of 6 m over all of it (render/interiors, `floor`): a cloud of blotches without sand or stone in it, so
 # from standing height the floor of the shop was brown suede, and its joints were black strips 8 mm wide that stood .8 mm
 # proud of it, 6.0 x 5.0 m apart. Here the slab is made the way such a floor is:
 #   cut      ground until the sand shows, what the trade calls salt and pepper (ASCC, Concrete Polishing Council, Aggregate
 #            Exposure Chart of 6 February 2024, Class B, "Fine Aggregate (Salt and Pepper)": "85 - 95 % Fine Aggregate, 5 - 15 %
 #            Blend of Cement Fines and Coarse Aggregate"). Sand of 2 and 4 mm, grain by grain; crushed stone of 6 to 20 mm shows
 #            here and there, more of it where the grinder went deeper: in soft patches and where two of its passes lap
 #   shine    polished, not a mirror (Appearance Chart, Level 3, "Polished": "Images of objects being reflected do not have a sharp
 #            and crisp appearance but can be identified."); the slab is never quite flat, so a lamp in it wavers
 #   joints   sawn, 4 mm wide, and filled flush (Euclid Chemical, Joints Done Right, 12 August 2026: "semi-rigid joint fillers
 #            are typically shaved flush with the slab surface"), their edges chipped a little by wheels. In the shop they run
 #            off the corners of the lifts and halve what is left, so no slab is over 3.36 x 3.18 m (NRMCA, CIP 6: "a
 #            maximum of 15 feet", "All panels should be square or nearly so. The length should not exceed 1.5 times the width.")
 #   edges    a hand's width along the walls and round the steel of the lifts that the big machine cannot reach: ground by
 #            hand, so less stone and less shine; a bead of sealant between the slab and the steel
 #   use      rubber from the tires between the door and the lift, streaky, one car beside the other; a few old drips of oil;
 #            duller where people walk; dirt along the joints; a hairline crack here and there
 # Not from a document: the colours, how much stone, the 4 mm, the hand's width, where it is worn, stained and cracked.
 # A place is read from the piece's own picture coordinates, which are metres in the hall (kit.py), so the pattern lies the
 # same way in all four halls. Only what the eye sees straight on, or through glass, carries the detail: light that bounces
 # off the floor meets its plain colour. WITHOUT=concrete leaves the model's.
 if 'concrete' in os.getenv('WITHOUT','').split(','):return
 floors=[m for m in b.data.materials if re.fullmatch(r'floor(\.\d+)?',m.name) and m.use_nodes and m.users]
 if not floors:return
 gone=0
 for o in b.data.objects:
  if not o.get('hall') or o.type!='MESH' or len(o.data.vertices)!=8 or not o.data.materials[0].name.startswith('black'):continue
  p=np.array([v.co for v in o.data.vertices]);d=np.sort(np.ptp(p,axis=0))
  if d[0]<.0009 and d[1]<.0081 and d[2]>15.:o.hide_render=True;gone+=1   # hidden, not removed: real_materials still holds the pieces of the halls
 for m in floors:
  g=Nodes(m);uv=g.node('UVMap');uv.uv_map='UV';P=uv.outputs[0]
  def cells(scale,feature,at=None):
   n=g.node('TexVoronoi',feature=feature,voronoi_dimensions='2D');g.put(n,'Scale',scale);g.L.new(at if at is not None else P,n.inputs['Vector']);return n
  def fog(scale,detail=2.,rough=.5,shift=(0,0,0),at=None):
   n=g.node('TexNoise',noise_dimensions='2D');g.put(n,'Scale',scale);g.put(n,'Detail',detail);g.put(n,'Roughness',rough);g.L.new(g.vec('ADD',at if at is not None else P,shift),n.inputs['Vector']);return n.outputs[0]
  def xy(a,c):n=g.node('CombineXYZ');g.put(n,0,a);g.put(n,1,c);return n.outputs[0]
  def three(socket):n=g.node('SeparateColor');g.L.new(socket,n.inputs[0]);return n.outputs[0],n.outputs[1],n.outputs[2]
  def times(*v):
   out=v[0]
   for q in v[1:]:out=g.math('MULTIPLY',out,q)
   return out
  def plus(*v):
   out=v[0]
   for q in v[1:]:out=g.math('ADD',out,q)
   return out
  def least(*v):
   out=v[0]
   for q in v[1:]:out=g.math('MINIMUM',out,q)
   return out
  less=lambda mark,share:g.math('SUBTRACT',1.,g.math('MULTIPLY',mark,share))
  sway=lambda value,by:g.math('MULTIPLY',g.math('SUBTRACT',value,.5),by)
  off=lambda value,at:g.math('ABSOLUTE',g.math('SUBTRACT',value,at))
  top=lambda p,q:g.math('MAXIMUM',p,q)
  sp=g.node('SeparateXYZ');g.L.new(P,sp.inputs[0]);x,y=sp.outputs[0],sp.outputs[1]
  shop=g.math('LESS_THAN',x,0.);rooms=g.math('SUBTRACT',1.,shop)
  # ---- Where things stand, in metres: the middle of the nearest bay, the steel of its lift, the walls of the shop.
  bay=g.math('MULTIPLY',g.math('SUBTRACT',g.math('FRACT',g.math('DIVIDE',g.math('ADD',x,24.),6.)),.5),6.);aside=g.math('ABSOLUTE',bay)
  ax,ay=g.math('SUBTRACT',aside,1.32),g.math('SUBTRACT',off(y,40.5),2.75);ox,oy=top(ax,0.),top(ay,0.)
  steel=plus(g.math('SQRT',plus(times(ox,ox),times(oy,oy))),times(rooms,9.))
  wall=plus(least(g.math('ADD',x,23.72),g.math('SUBTRACT',-.10,x),g.math('SUBTRACT',52.8,y)),times(rooms,9.))
  # ---- Saw cuts. A blade follows a chalk line to a few millimetres.
  bend=sway(fog(.8,1.,.5,(3,1,0)),.006);rows=None
  for at in (35.475,37.75,40.5,43.25,46.43,49.6):q=off(y,at);rows=q if rows is None else g.math('MINIMUM',rows,q)
  cell=lambda v,first,wide:g.math('MULTIPLY',off(g.math('FRACT',g.math('ADD',g.math('DIVIDE',g.math('SUBTRACT',v,first),wide),.5)),.5),wide)
  near=plus(times(shop,g.math('MINIMUM',g.math('ABSOLUTE',ax),rows)),times(rooms,g.math('MINIMUM',cell(x,0.,3.),cell(y,33.2,2.925))));near=g.math('ABSOLUTE',g.math('ADD',near,bend))
  chips=plus(times(g.span(fog(70.,2.,.7,(2,8,0)),.45,.75,0.,1.),.0016),times(g.span(fog(21.,2.,.65,(9,4,0)),.60,.72,0.,1.,True),.0042))
  half=g.math('ADD',env('CUT',.0021),chips);joint=g.span(near,half,g.math('ADD',half,.0008),1.,0.,True)
  bead=times(g.span(steel,.007,.0085,1.,0.,True),shop)
  dirt=times(g.span(least(near,steel),.002,.045,1.,0.,True),g.span(fog(1.6,3.,.6,(2,9,4)),.32,.66,.15,1.,True))
  # ---- The band the big grinder leaves, and how deep it went elsewhere.
  hand=g.span(plus(least(wall,steel),sway(fog(4.,3.,.65,(6,6,1)),.11)),.050,.105,1.,0.,True)
  lap=g.span(g.math('ABSOLUTE',sway(g.math('FRACT',plus(g.math('DIVIDE',x,.71),sway(fog(.5,1.,.5,(8,2,0)),.25))),2.)),.80,.97,0.,1.,True)
  deep=g.math('MULTIPLY',g.span(plus(fog(.62,3.,.62,(1,5,0)),times(lap,.045)),.40,.70,0.,1.,True),less(hand,.70))
  # ---- Clouds in the paste, at three sizes, and the darker streaks the hardener leaves.
  tone=times(g.span(fog(.42,3.,.55),.3,.7,.84,1.15),g.span(fog(2.1,3.,.6,(5,1,0)),.3,.7,.88,1.11),g.span(fog(12.,3.,.65,(1,6,3)),.3,.7,.93,1.07),less(g.span(fog(1.05,4.,.66,(4,4,6)),.54,.70,0.,1.,True),.15))
  # ---- Sand: every grain of 2 mm a tone apart, one in eight dark, one in nine pale, and grains of 4 mm among them.
  r1,r2,_=three(cells(480.,'F1').outputs['Color']);fine=times(g.span(r1,0.,1.,.84,1.16),less(g.math('LESS_THAN',r2,.11),.46),g.math('ADD',1.,times(g.math('GREATER_THAN',r2,.90),.42)))
  big=cells(215.,'F1');s1,s2,s3=three(big.outputs['Color']);size=g.span(s3,0.,1.,.26,.50)
  sand=times(g.span(big.outputs['Distance'],size,g.math('ADD',size,.10),1.,0.,True),g.math('LESS_THAN',s1,g.span(deep,0.,1.,.20,.48)))
  grit=g.node('ValToRGB');g.L.new(s2,grit.inputs[0]);e=grit.color_ramp;e.interpolation='CONSTANT'
  sands=((0.,(.040,.040,.043)),(.24,(.100,.098,.096)),(.42,(.215,.190,.160)),(.60,(.330,.322,.305)),(.78,(.150,.125,.102)),(.88,(.480,.470,.445)))
  while len(e.elements)<len(sands):e.elements.new(.5)
  for q,(at,c_) in zip(e.elements,sands):q.position=at;q.color=(*c_,1.)
  # ---- Crushed stone, two sizes, cut flat: each keeps clear of the next by a rim of paste.
  warp=g.vec('ADD',P,g.vec('SCALE',xy(sway(fog(95.,1.,.5,(3,7,0)),1.),sway(fog(95.,1.,.5,(7,3,0)),1.)),scale=.0055))
  def stones(scale,seed,few,many):
   at=g.vec('ADD',warp,(seed*3.17,seed*1.31,0));one=cells(scale,'F1',at);t1,t2,t3=three(one.outputs['Color']);rim=cells(scale,'DISTANCE_TO_EDGE',at).outputs['Distance'];gap=g.span(t3,0.,1.,.07,.24)
   show=times(g.math('LESS_THAN',t1,g.span(deep,0.,1.,few,many)),g.span(rim,gap,g.math('ADD',gap,.03),0.,1.,True));ramp=g.node('ValToRGB');g.L.new(t2,ramp.inputs[0]);e=ramp.color_ramp;e.interpolation='CONSTANT'
   kinds=((0.,(.225,.228,.232)),(.26,(.125,.130,.137)),(.44,(.330,.318,.295)),(.62,(.265,.228,.190)),(.76,(.070,.072,.076)),(.86,(.440,.432,.410)))
   while len(e.elements)<len(kinds):e.elements.new(.5)
   for q,(at_,c_) in zip(e.elements,kinds):q.position=at_;q.color=(*c_,1.)
   return show,g.vec('SCALE',ramp.outputs[0],scale=g.span(fog(330.,2.,.6,(seed,2,0)),.3,.7,.80,1.20))
  small,smallc=stones(82.,1.,env('STONE_FEW',.018),env('STONE_MANY',.36));large,largec=stones(45.,2.,env('STONE_FEW',.018)*.4,env('STONE_MANY',.36)*.42)
  stone=g.math('MULTIPLY',top(small,large),less(hand,.55))
  pits=times(g.span(cells(120.,'F1',g.vec('ADD',P,(1.7,.4,0))).outputs['Distance'],.05,.11,1.,0.,True),g.span(fog(2.6,2.,.6,(5,8,0)),.46,.62,0.,1.,True))
  # ---- Rubber between the door and the lift: each car a little to one side of the last, with its own width and its own tires.
  rnd=random.Random(77);comb=g.span(fog(1.,2.,.6,at=xy(times(x,64.),times(y,1.1))),.30,.70,0.,1.,True);laid=None
  for i in range(6):
   by,gauge,tire,much,far=rnd.uniform(-.16,.16),rnd.uniform(.76,.84),rnd.uniform(.085,.125),rnd.uniform(.35,1.),rnd.uniform(34.2,36.6)
   drift=plus(by,sway(fog(1.,1.,.5,at=xy(times(y,.45),3.7*i)),.22),times(g.math('SUBTRACT',37.75,y),rnd.uniform(-.05,.05)));w=off(g.math('ABSOLUTE',g.math('SUBTRACT',bay,drift)),gauge)
   q=times(g.span(w,tire-.03,tire+.015,1.,0.,True),g.span(y,far-1.,far+1.3,.25,1.,True),much);laid=q if laid is None else g.math('ADD',laid,q)
  rubber=times(g.math('MINIMUM',laid,1.),g.span(comb,0.,1.,.25,1.),g.span(fog(3.4,3.,.65,(7,7,2)),.30,.62,.25,1.,True),g.math('LESS_THAN',y,37.75),shop,env('RUBBER',1.25))
  # ---- Old drips, near the lifts and along the way to the benches: a spot a finger wide with a ragged rim.
  wet=g.vec('ADD',P,g.vec('SCALE',xy(sway(fog(38.,2.,.6,(1,4,0)),1.),sway(fog(38.,2.,.6,(4,1,0)),1.)),scale=.022))
  drop=cells(3.4,'F1',wet);d1,d2,_=three(drop.outputs['Color']);dr=g.span(times(d2,d2),0.,1.,.018,.075)
  oil=times(g.span(drop.outputs['Distance'],dr,g.math('ADD',dr,.030),1.,0.,True),g.math('LESS_THAN',d1,.16),g.span(steel,.05,2.2,1.,.0),shop)
  # ---- A hairline crack that shows in stretches, and the ways people walk.
  crackle=g.vec('ADD',P,g.vec('SCALE',xy(plus(sway(fog(.7,2.,.5,(3,3,1)),1.),sway(fog(6.,2.,.6,(6,2,8)),.12)),plus(sway(fog(.7,2.,.5,(8,1,1)),1.),sway(fog(6.,2.,.6,(2,6,8)),.12))),scale=.9))
  crack=times(g.span(cells(.30,'DISTANCE_TO_EDGE',crackle).outputs['Distance'],.00014,.00036,1.,0.,True),g.span(fog(.24,1.,.5,(4,9,6)),.50,.60,0.,1.,True))
  aisle=top(g.span(off(y,46.6),.7,1.9,1.,0.,True),g.span(g.math('SUBTRACT',3.,aside),.35,1.1,1.,0.,True))
  worn=times(g.math('ADD',times(shop,aisle),times(rooms,.6)),g.span(fog(.55,3.,.6,(9,9,1)),.30,.66,.25,1.,True))
  # ---- Colour, from the paste up.
  paste=tuple(float(v) for v in os.getenv('PASTE','.238,.231,.218').split(','))
  col=g.vec('SCALE',(*paste,),scale=fine);col=g.mix(times(sand,.86),col,grit.outputs[0]);col=g.mix(stone,col,g.mix(large,smallc,largec));col=g.mix(times(hand,.32),col,(.226,.219,.206,1.))
  col=g.vec('SCALE',col,scale=times(tone,less(pits,.55),less(dirt,.22),less(oil,.52),less(worn,.05),less(crack,.55)))
  col=g.mix(rubber,col,(.030,.030,.032,1.));fill=g.vec('SCALE',(.064,.063,.062),scale=g.span(fog(30.,2.,.6,(3,3,3)),.3,.7,.7,1.4));col=g.mix(joint,col,fill);col=g.mix(bead,col,(.022,.022,.024,1.))
  # ---- Shine: stone takes a better polish than paste; hand work, wear, rubber and dirt take it away.
  rough=plus(g.span(fog(1.3,3.,.6,(6,3,0)),.3,.7,env('SHINE',.135)-.025,env('SHINE',.135)+.04),times(hand,.07),times(worn,.055),times(rubber,.20),times(dirt,.10),times(joint,.22),times(bead,.3));rough=g.math('SUBTRACT',rough,plus(times(stone,.035),times(oil,.03)))
  flat=plus(times(fog(1.5,1.,.4,(2,2,7)),env('WAVE',.0011)),times(fog(5.5,1.,.4,(7,1,7)),.00010));height=g.math('SUBTRACT',flat,plus(times(joint,.0007),times(pits,.0002),times(crack,.0002)))
  g.set(Base_Color=col,Roughness=g.math('MAXIMUM',rough,.08),Normal=g.bump(height,1.,1.))
  plain=g.node('BsdfPrincipled');g.put(plain,'Base Color',(paste[0]*.97,paste[1]*.97,paste[2]*.97,1.));g.put(plain,'Roughness',.24);both=g.node('MixShader');g.put(both,0,g.node('LightPath').outputs['Is Camera Ray']);g.L.new(plain.outputs[0],both.inputs[1]);g.L.new(g.bs.outputs[0],both.inputs[2]);g.L.new(both.outputs[0],g.end.inputs['Surface'])
 print('CONCRETE',len(floors),'floors polished, salt and pepper; saw cuts 4 mm wide, slabs of 2.64 and 3.36 by 2.28 to 3.20 m in the shop;',gone,'painted strips out',flush=True)

def real_blossom():
 # The blossom of a cherry tree a visitor stands under. At `gallery` the crown begins two metres from the eye and fills
 # the upper half of the first look. The walk and every other picture make a crown from 3,840 flat cards, up to half
 # a metre wide and crossed in twos, with a spray of some ninety flowers drawn on each (exhibits/props/
 # cherry-1-color.webp), so from arm's length it was sheets of printed paper that cut through one another. Here every
 # pair of cards is one real spray, at the card's own place, length and heading, as a Yoshino cherry carries its
 # flowers (Flora of China on Cerasus yedoensis, as kept by naturelib.net: "Inflorescences umbellate-racemose, 3- or
 # 4-flowered", "Pedicel 2–2.5 cm, pubescent.", "Hypanthium tubular, 7–8 × ca. 3 mm", "Stamens ca. 32, shorter than
 # petals.", "3–3.5 cm in diam.", "Flowers opening before leaves", "Branchlets pale purplish brown, glabrous"; Oregon
 # State University, Landscape Plants: "5-6 per cluster (raceme)", "Flowers pink in bud and white when expanded"; NC
 # State Extension: "Inflorescence is a congested corymb. it is 5-6 flowered.", 'Somei-Yoshino' "single flowers pale
 # pink fade to white"):
 #   shoot    a twig that leaves the branch where the card did and runs the card's length with a slight bend, 4 to 7 mm
 #            thick at the branch and under 3 at the tip, pale purplish brown, with two to six side twigs round it
 #   flowers  in bunches of three to five every 27 mm along each twig and at its tip, each on its own stalk of 20 to
 #            24 mm that leaves the twig sideways and hangs a little: a calyx tube 7 to 8 mm long and 3 mm thick, five
 #            sepals, five notched petals in a cup 30 to 35 mm across, pale pink to near white with a deeper middle,
 #            and sixteen stamens shorter than the petals, with yellow anthers; one in eight is still a bud, and
 #            pink. Four open flowers are modelled, from cupped to laid back, and one bud, and each stands where a
 #            small square says, so a crown of three hundred thousand flowers costs the memory of five
 # Nothing is drawn: petals let half the light through, as the cards did, each flower has a tone of its own and a
 # redder middle the older it is, and no leaf is out yet. The cards of that tree are not rendered. Not from a
 # document: the twigs and their thickness, how far apart the bunches stand, the sepals (5 mm), the notch and the
 # shape of a petal, sixteen stamens for some 32, the colours beyond pink, pale pink and white.
 # A stop asks for it with `blossom`: every cherry whose trunk stands within so many metres of the eye. WITHOUT=blossom
 # leaves the cards, to compare. It comes last in real_materials, after every ray that measures the ground.
 R=stop.get('blossom')
 if not R or 'pieces_list' not in globals():return
 TAU=2*math.pi;rnd=np.random.default_rng(41);eye=np.array(pos(*stop['eye']));Zup=np.array((0.,0.,1.))
 sp=pieces_list['cherry'];kk=next((i for i,p in enumerate(sp['parts']) if p.get('cut')),None)
 trees=[o for o in b.data.objects if kk is not None and o.type=='MESH' and o.name.startswith(('Piece cherry','Tree cherry')) and o.data.name.startswith('cherry %d'%kk) and math.hypot(o.matrix_world.translation.x-eye[0],o.matrix_world.translation.y-eye[1])<R]
 if not trees:print('BLOSSOM no cherry stands within %.0f m of the eye, so every crown stays as the walk has it'%R,flush=True);return
 p=sp['parts'][kk];raw=open(base+'/exhibits/props/'+sp.get('bin','cherry.bin'),'rb').read();n=p['v']
 P=np.frombuffer(raw,np.int16,n*4,p['position']).reshape(-1,4)[:,:3]/32767.*sp['half']+np.array(sp['mid']);P=np.stack([P[:,0],-P[:,2],P[:,1]],1)
 unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
 # ---- Skins: one for a flower, part by part, and one for the twigs.
 def skin_of(name):m=b.data.materials.new(name);return m,Nodes(m)
 skin,g=skin_of('Cherry flower');skin.cycles.emission_sampling='NONE';times=lambda q,v:g.math('MULTIPLY',q,v)
 part=g.node('Attribute',attribute_name='Part').outputs['Fac'];su=g.node('SeparateXYZ');g.L.new(g.node('UVMap').outputs[0],su.inputs[0]);u=su.outputs[0]
 who=g.node('ObjectInfo').outputs['Random'];age=g.math('FRACT',times(who,7.31));tone=g.span(g.math('FRACT',times(who,3.77)),0.,1.,.90,1.06);is_=lambda k:g.math('COMPARE',part,float(k),.25)
 PALE,WHITER,DEEP=[tuple(float(x) for x in os.getenv(k,d).split(','))+(1.,) for k,d in (('PETAL','.90,.64,.72'),('PETAL_WHITE','.94,.78,.82'),('PETAL_DEEP','.60,.07,.18'))]
 pet=g.mix(times(g.span(u,.05,.36,1.,0.,True),g.span(age,0.,1.,.45,.95)),g.mix(who,PALE,WHITER),DEEP)
 pet=g.vec('SCALE',pet,scale=times(times(tone,g.span(u,.55,1.,1.,1.06)),g.span(g.noise(300.,2.,.5,(4,9,2)),.3,.7,.95,1.05)));col=pet
 for k,cv in ((1,(.20,.065,.055,1)),(2,(.19,.15,.06,1)),(3,(.93,.80,.84,1)),(4,(.80,.58,.10,1))):col=g.mix(is_(k),col,cv)
 col=g.mix(is_(5),col,g.vec('SCALE',(.74,.26,.40),scale=tone))
 g.set(Base_Color=col,Roughness=.5);g.bs.inputs['Specular IOR Level'].default_value=.35
 tr=g.node('BsdfTranslucent');g.put(tr,'Color',col);both=g.node('MixShader');g.L.new(times(g.math('MAXIMUM',is_(0),is_(5)),env('PETAL_THROUGH',.5)),both.inputs[0]);g.L.new(g.bs.outputs[0],both.inputs[1]);g.L.new(tr.outputs[0],both.inputs[2]);g.L.new(both.outputs[0],g.end.inputs[0])
 bark,g=skin_of('Cherry twig');cloud=g.noise(60.,3.,.6,(3,1,4));dots=g.span(g.noise(900.,2.,.5,(7,2,9)),.66,.74,0.,1.,True)
 g.set(Base_Color=g.mix(times(dots,.6),g.vec('SCALE',(.125,.082,.084),scale=g.span(cloud,.3,.7,.75,1.3)),(.30,.24,.20,1)),Roughness=g.span(cloud,.3,.7,.42,.62))
 # ---- One flower, a corolla 1 across: the stalk begins where it leaves the twig and the flower looks along +z.
 D0=.0325;PED=.022/D0;HYP=.0076/D0;TOP=PED+HYP
 def flower(seed,e0,kc,curl,bud=False):
  r_=np.random.default_rng(seed);V=[];F=[];UV=[];PT=[]
  def add(pts,faces,what,uv=None):
   o=len(V);V.extend(pts);UV.extend(uv if uv is not None else [(0.,0.)]*len(pts));F.extend(tuple(o+i for i in f) for f in faces);PT.extend([what]*len(faces))
  def lathe(prof,k,what,turn=0.):
   a=turn+np.arange(k)*TAU/k;m=len(prof);add([(r*math.cos(t),r*math.sin(t),z) for z,r in prof for t in a],[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(m-1) for j in range(k)],what)
  lathe([(0.,.017),(PED-.03,.015)],4,2.);lathe([(PED-.03,.015),(PED+.04,.044),(TOP,.050)],6,1.)
  for i in range(5):
   # A sepal, 5 mm long, between two petals: laid back on an open flower, held up against a bud.
   a=(i+.5)*TAU/5;w=.55;lift=(.10 if bud else r_.uniform(-.06,.02));add([(.05*math.cos(a-w),.05*math.sin(a-w),TOP),(.05*math.cos(a+w),.05*math.sin(a+w),TOP),((.05+.15)*math.cos(a)*(.5 if bud else 1.),(.05+.15)*math.sin(a)*(.5 if bud else 1.),TOP+lift)],[(0,1,2)],1.)
  if bud:
   lathe([(TOP-.01,.05),(TOP+.07,.125),(TOP+.19,.16),(TOP+.31,.125),(TOP+.39,.05),(TOP+.41,.004)],7,5.,r_.uniform(0,1))
  else:
   xs=np.array((.03,.12,.24,.33,.42,.485,.50));ys=np.array((.012,.07,.145,.18,.165,.10,.045))
   for i in range(5):
    a=i*TAU/5+r_.uniform(-.07,.07);e=math.tan(math.radians(e0+r_.uniform(-5,5)));k_=kc*r_.uniform(.85,1.15);tw=r_.uniform(-.12,.12);c_,s_=math.cos(a),math.sin(a);pts=[];uv=[]
    for j,(x,y) in enumerate(zip(xs,ys)):
     for sd in (-1,0,1):
      xx=.455 if (j==len(xs)-1 and sd==0) else x;yy=sd*y;z=xx*e-k_*xx*xx+curl*sd*sd*.035*(x/.33)+tw*yy   # the notch, the cup, the curled rim, a slight twist
      pts.append((xx*c_-yy*s_,xx*s_+yy*c_,TOP+z));uv.append((xx/.5,float(sd)))
    add(pts,[(j*3+q,(j+1)*3+q,(j+1)*3+q+1,j*3+q+1) for j in range(len(xs)-1) for q in (0,1)],0.,uv)
   for i in range(16):
    # A stamen: a filament a third of a millimetre wide, shorter than the petals, and its anther.
    a=r_.uniform(0,TAU);lean=math.radians(r_.uniform(8,38));ln=r_.uniform(.24,.33);r0_=r_.uniform(.012,.04);c_,s_=math.cos(a),math.sin(a)
    foot=np.array((r0_*c_,r0_*s_,TOP+.005));head=foot+ln*np.array((math.sin(lean)*c_,math.sin(lean)*s_,math.cos(lean)));wd=np.array((-s_,c_,0.))*.006
    add([tuple(foot-wd),tuple(foot+wd),tuple(head+wd),tuple(head-wd)],[(0,1,2,3)],3.);q=.02;o=[tuple(head+np.array(v)*q) for v in ((1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,1.3),(0,0,-1.3))]
    add(o,[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)],4.)
  me=b.data.meshes.new('Cherry flower %d'%seed);me.from_pydata([tuple(float(x) for x in v) for v in V],[],F);me.update()
  li=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',li);me.uv_layers.new(name='UV').data.foreach_set('uv',np.asarray(UV,np.float32)[li].ravel())
  me.attributes.new('Part','FLOAT','FACE').data.foreach_set('value',np.asarray(PT,np.float32));me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.materials.append(skin);return me
 kinds=[flower(1,28.,.55,1.),flower(2,22.,.50,.8),flower(3,45.,.60,1.2),flower(4,14.,.45,.4),flower(5,0.,0.,0.,True)];share=(.30,.25,.20,.13,.12)
 NS=6;MR=6;K=5;GAP=env('BLOSSOM_GAP',.027);made=dict(sprays=0,twigs=0,flowers=0,buds=0,cards=0);near=[]
 for o in trees:
  M=np.array(o.matrix_world);q=(P@M[:3,:3].T+M[:3,3]).reshape(-1,4,3);A=q[0::2];S=len(A)
  root=(A[:,1]+A[:,2])/2;ax=A[:,0]-A[:,1];h=np.linalg.norm(ax,axis=1);ax=ax/h[:,None];e1=unit(A[:,3]-A[:,0]);e2=np.cross(ax,e1)
  # ---- The twigs: one along each pair of cards, from the branch outward, and two to six side twigs round it.
  phi=rnd.uniform(0,TAU,S);cm=np.cos(phi)[:,None]*e1+np.sin(phi)[:,None]*e2;kbm=rnd.uniform(0.,.22,S);Lm=.93*h
  ti=.10+.62*(np.arange(NS)[None,:]+rnd.uniform(.2,.8,(S,NS)))/NS
  X0=root[:,None,:]+Lm[:,None,None]*(ax[:,None,:]*ti[...,None]+(kbm[:,None]*ti*ti)[...,None]*cm[:,None,:]);T0=unit(ax[:,None,:]+(2*kbm[:,None]*ti)[...,None]*cm[:,None,:])
  a0=unit(e1[:,None,:]-(e1[:,None,:]*T0).sum(-1,keepdims=True)*T0);b0=np.cross(T0,a0)
  ph=rnd.uniform(0,TAU,(S,1))+np.arange(NS)[None,:]*2.39996+rnd.uniform(-.4,.4,(S,NS));al=np.radians(rnd.uniform(38,66,(S,NS)))
  ds=np.cos(al)[...,None]*T0+np.sin(al)[...,None]*(np.cos(ph)[...,None]*a0+np.sin(ph)[...,None]*b0)
  Ls=h[:,None]*rnd.uniform(.30,.50,(S,NS))*(1-.45*ti);cs=unit(T0-(T0*ds).sum(-1,keepdims=True)*ds);kbs=rnd.uniform(.12,.34,(S,NS))
  keep=np.arange(NS)[None,:]<np.clip(np.round(h/.075),2,NS)[:,None];ns=int(keep.sum())
  p0=np.concatenate([root,X0[keep]]);d=np.concatenate([ax,ds[keep]]);L=np.concatenate([Lm,Ls[keep]]);c=np.concatenate([cm,cs[keep]]);kb=np.concatenate([kbm,kbs[keep]])
  r0=np.concatenate([np.clip(.0075*h,.0018,.0036),np.full(ns,.0016)]);r1=np.concatenate([np.full(S,.0013),np.full(ns,.0010)]);first=np.concatenate([np.full(S,.035),np.full(ns,.018)]);n_=len(L);ref=unit(np.cross(d,c))
  def along(t):
   # Every twig at the shares t of its length: the points, the way it runs there, and a side of it.
   X=p0[:,None,:]+L[:,None,None]*(d[:,None,:]*t[...,None]+(kb[:,None]*t*t)[...,None]*c[:,None,:]);T=unit(d[:,None,:]+(2*kb[:,None]*t)[...,None]*c[:,None,:]);return X,T,np.cross(T,ref[:,None,:])
  t=np.broadcast_to(np.linspace(0.,1.,MR),(n_,MR));X,T,a=along(t);rr=r0[:,None]+(r1-r0)[:,None]*t;rr[:,-1]=.0004;th=np.arange(K)*TAU/K
  VT=X[:,:,None,:]+rr[:,:,None,None]*(np.cos(th)[None,None,:,None]*a[:,:,None,:]+np.sin(th)[None,None,:,None]*ref[:,None,None,:])
  ix=np.arange(n_*MR*K).reshape(n_,MR,K);nx=np.roll(ix,-1,2);me=mesh_of('Cherry twigs',VT.reshape(-1,3),np.stack([ix[:,:-1],nx[:,:-1],nx[:,1:],ix[:,1:]],-1).reshape(-1,4))
  me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));stand(me,bark,None,'Cherry twigs')
  # ---- The bunches: every GAP along a twig and one at its tip, and the flowers of each.
  J=int(math.ceil(float(L.max())/GAP))+1;sj=first[:,None]+GAP*(np.arange(J)[None,:]+rnd.uniform(-.3,.3,(n_,J)));ok=sj<(L[:,None]-.008)
  sj=np.concatenate([sj,L[:,None]-.002],1);ok=np.concatenate([ok,np.ones((n_,1),bool)],1);tip=np.zeros_like(ok);tip[:,-1]=True;sh=sj.shape
  Xc,Tc,ac=along(np.clip(sj/L[:,None],0.,1.));psi=rnd.uniform(0,TAU,(n_,1))+np.arange(J+1)[None,:]*2.39996+rnd.uniform(-.5,.5,sh)
  NF=5;cnt=np.where(tip,rnd.integers(4,6,sh),rnd.integers(3,6,sh));f_=np.arange(NF)[None,None,:];live=ok[...,None]&(f_<cnt[...,None])
  fan=np.where(tip[...,None],rnd.uniform(0,TAU,sh+(NF,)),psi[...,None]+(f_-(cnt[...,None]-1)/2)*.75+rnd.uniform(-.25,.25,sh+(NF,)))
  tilt=np.radians(np.where(tip[...,None],rnd.uniform(15,70,sh+(NF,)),rnd.uniform(50,95,sh+(NF,))))
  side=np.cos(fan)[...,None]*ac[:,:,None,:]+np.sin(fan)[...,None]*ref[:,None,None,:]
  face=unit(np.cos(tilt)[...,None]*Tc[:,:,None,:]+np.sin(tilt)[...,None]*side-rnd.uniform(.15,.5,sh+(NF,))[...,None]*Zup)
  rc=(r0[:,None]+(r1-r0)[:,None]*np.clip(sj/L[:,None],0.,1.))[...,None,None];spur=(Xc[:,:,None,:]+.8*rc*side)[live];face=face[live];nf=len(spur)
  size=rnd.uniform(.030,.035,nf);kind=rnd.choice(len(kinds),nf,p=share);x_=unit(np.cross(face,np.where(np.abs(face[:,2:3])<.9,Zup,np.array((1.,0.,0.)))));y_=np.cross(face,x_)
  for kd,fl in enumerate(kinds):
   mk=kind==kd
   if not mk.any():continue
   pp,xx,yy,dd=spur[mk],x_[mk],y_[mk],(size[mk]/2)[:,None];V4=np.stack([pp-dd*xx-dd*yy,pp+dd*xx-dd*yy,pp+dd*xx+dd*yy,pp-dd*xx+dd*yy],1).reshape(-1,3)
   sq=stand(mesh_of('Cherry blossom %d'%kd,V4,np.arange(len(V4)).reshape(-1,4)),None,None,'Cherry blossom');sq.instance_type='FACES';sq.use_instance_faces_scale=True;sq.show_instancer_for_render=False;sq.show_instancer_for_viewport=False
   stand(fl,None,None,'Cherry flower').parent=sq
  o.hide_render=True;made['sprays']+=S;made['twigs']+=n_;made['flowers']+=int((kind<4).sum());made['buds']+=int((kind==4).sum());made['cards']+=len(q)
  near.append(float(np.linalg.norm(spur+face*(TOP*.0325)-eye,axis=1).min()))
 print('BLOSSOM of %d cherry within %.0f m of the eye: %d sprays for %d cards, %d twigs, %d open flowers of 30 to 35 mm and %d buds in bunches of 3 to 5 every %.0f mm, on stalks of %.0f to %.0f mm; the nearest flower %.2f m from the eye; one flower has %d faces'%(len(trees),R,made['sprays'],made['cards'],made['twigs'],made['flowers'],made['buds'],GAP*1000,PED*30,PED*35,min(near),len(kinds[0].polygons)),flush=True)

def lap_(what):
 global clock
 print('TIME',what,round(time.time()-clock,1),'s',flush=True);clock=time.time()
def real_scene():
 if stop.get('halls'):real_halls();lap_('halls')
 no_painted_skyline();real_sky();lap_('sky');real_pieces();lap_('pieces');real_forest();lap_('forest')
def real_materials():
 # The furniture and the lamps of the halls stand aside while the ground is measured: every ray that looks down on a
 # road or a kerb is tried against each of them, and the kerb round the ring road alone took five minutes that way
 # at a stop of the courtyard. They come back before the picture is taken.
 halls_=[o for o in b.data.objects if o.get('hall')]
 for o in halls_:o.hide_viewport=True
 b.context.view_layer.update()
 for f in (real_stone,real_railing,real_lamps,real_kerb,real_wood,real_planter,real_bench,real_islands,real_beds,real_trunk,real_stools,real_footrail,real_billiards,real_tablelegs,real_paving,real_border,real_surround,real_steps,real_foot,real_strips,real_toolboard,real_toollamp,real_toolbench,real_toollabels,real_toolletters,real_walks,real_roadside,real_rim,real_ground,real_circuit,real_strip,real_wall,real_deck,real_meet,real_ring,real_trail,real_shoulder,real_trackside,real_barrier,real_grass,real_fringe,real_cut,real_coping,real_pool,real_lakes,real_windows,real_block,real_finish,real_blossom,real_mulch,real_rug,real_concrete):f();lap_(f.__name__)
 for o in halls_:o.hide_viewport=False
 b.context.view_layer.update()

# ---- The campus as exported, material by material.
def load(file):
 return b.data.images.load(os.path.join(base,'mats',file),check_existing=True)
real_scene()
hidden=('Painted light pool',)
for o in b.data.objects:
 if o.name.startswith(hidden):o.hide_render=True
for m in b.data.materials:
 if not m.use_nodes:continue
 nt=m.node_tree
 bs=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if bs is None:continue
 def val(k,f):bs.inputs[k].default_value=f
 col=bs.inputs['Base Color'].default_value
 m.cycles.emission_sampling='NONE'
 def lift(k):
  # The walk's colours are tuned for its simple lights. Real paint and concrete return more light.
  if bs.inputs['Base Color'].is_linked:
   src=bs.inputs['Base Color'].links[0].from_socket
   up=nt.nodes.new('ShaderNodeVectorMath');up.operation='MULTIPLY';up.inputs[1].default_value=(k,k,k)
   nt.links.new(src,up.inputs[0]);nt.links.new(up.outputs[0],bs.inputs['Base Color'])
  else:bs.inputs['Base Color'].default_value=(col[0]*k,col[1]*k,col[2]*k,1.)
 if m.name.startswith('Finish 161c23'):lift(env('CEILING',5.))
 if m.name.startswith('Finish 0c1923') and stop.get('navy'):
  # Headquarters' own navy is near black for the walk's simple lights. Under real lamps a stop can
  # lift it, each colour by its own factor, so the core wall and the glass frames read navy.
  bs.inputs['Base Color'].default_value=(col[0]*stop['navy'][0],col[1]*stop['navy'][1],col[2]*stop['navy'][2],1.)
 # Window glass is blue-grey. The fallen petals share the see-through kind and stay as they are.
 if m.name.startswith('Glass') and col[2]>col[0]:
  val('Alpha',.16);val('Metallic',.5);val('Roughness',.04)
 if m.name.startswith('LED'):
  val('Emission Strength',env('LED',1.5 if 'strips' not in stop and 'pendant' not in stop else 4.))
 if m.name.startswith(('LED warm kitchen','LED warm rigs','LED warm tools','LED warm hanging')):
  # The strips over the serving window light the kitchen of the food truck, those under the canopy the simulators, and
  # the one over the board the wrenches. The discs under the hanging shades light the coffee bar and the billiards table.
  val('Emission Strength',28. if 'kitchen' in m.name else env('HANGING',12.) if 'hanging' in m.name else 40.);m.cycles.emission_sampling='FRONT'
 if m.name.startswith('LED warm street'):
  val('Emission Strength',1.)
 if m.name.startswith('LED warm pendant'):
  # The lamp discs under the black shades are the real light sources indoors. A stop can give the
  # classroom discs their own strength with `pendant` and leave the shop lamps as they are.
  val('Emission Strength',env('PENDANT',stop['pendant']) if 'pendant' in stop else env('LAMP',14.));m.cycles.emission_sampling='FRONT'
 if m.name.startswith('Sign'):val('Emission Strength',1.)
 if m.name.startswith('Roof deck underside'):lift(env('ROOF_DECK',2.6))   # Painted steel deck over the bays.
 if m.name.startswith('Finish 475661') and env('DECK',stop.get('deck',0)):
  # The shop's steel roof deck and brackets read as painted steel, not as a dark mirror.
  val('Metallic',.15);val('Roughness',.72)
 t=next((n for n in nt.nodes if n.type=='TEX_IMAGE'),None)
 if t and m.name.startswith('Terrazzo'):
  bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.42;bump.inputs['Distance'].default_value=.005
  nt.links.new(t.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])

if stop.get('ceiling'):
 # The classroom ceilings share their charcoal with the bench bodies. A stop can lift the ceiling
 # alone, so the deck and its beams show above the lamps while the benches stay dark.
 for o in b.data.objects:
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Finish 161c23'):continue
  top=o.data.materials[0].copy();top.name='Classroom ceiling';paint=next(n for n in top.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color']
  k=stop['ceiling']/env('CEILING',5.);paint.default_value=(paint.default_value[0]*k,paint.default_value[1]*k,paint.default_value[2]*k,1.)
  o.data.materials.append(top);lifted=0
  for p in o.data.polygons:
   if (o.matrix_world@p.center).z>11.5:p.material_index=1;lifted+=1
  print('CEILING',o.name,lifted,'faces lifted of',len(o.data.polygons),flush=True)

if stop.get('strips'):
 # Headquarters: the long light lines under the ceiling are the lamps of an office floor. They
 # share their material with the glowing band round every floor edge, a slab as wide as the
 # building that must not be sampled as a light. So only the faces that look straight down from
 # between table-lamp and ceiling height on the visitor's own floor become lamps.
 low,high=stop['eye'][1]+1.1,stop['eye'][1]+2.45
 for o in b.data.objects:
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('LED ffdfa9'):continue
  strip=o.data.materials[0].copy();strip.name='Ceiling light line';strip.cycles.emission_sampling='FRONT'
  glow=next(n for n in strip.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs
  glow['Emission Strength'].default_value=env('STRIPS',stop['strips']);glow['Emission Color'].default_value=(1.,.86,.70,1.)
  o.data.materials.append(strip);turn=o.matrix_world.to_3x3();lamps=0
  for p in o.data.polygons:
   if (turn@p.normal).z<-.9 and low<(o.matrix_world@p.center).z<high:p.material_index=1;lamps+=1
  print('STRIPS',o.name,lamps,'faces are lamps of',len(o.data.polygons),flush=True)

def surface(m):
 # The helpers the office surfaces below are written with. `calc` does a sum, `span` maps one range
 # onto another, `noise` is a cloud around .5, `mixed` blends two colours, `chance` is a number from
 # 0 to 1 that stays the same for a slab, and `where` is the place in the world, in metres.
 nt=m.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 def put(n,k,v):
  if isinstance(v,b.types.NodeSocket):nt.links.new(v,n.inputs[k])
  else:n.inputs[k].default_value=v
 def calc(kind,one,two=0.):
  n=nt.nodes.new('ShaderNodeMath');n.operation=kind;put(n,0,one);put(n,1,two);return n.outputs[0]
 def span(value,a,c,lo,hi,smooth=False):
  n=nt.nodes.new('ShaderNodeMapRange')
  if smooth:n.interpolation_type='SMOOTHSTEP'
  for k,v in (('Value',value),('From Min',a),('From Max',c),('To Min',lo),('To Max',hi)):put(n,k,v)
  return n.outputs[0]
 def join(x,y,z=0.):
  n=nt.nodes.new('ShaderNodeCombineXYZ');put(n,0,x);put(n,1,y);put(n,2,z);return n.outputs[0]
 def noise(vector,scale=1.,detail=2.,rough=.5,shift=None):
  n=nt.nodes.new('ShaderNodeTexNoise');put(n,'Scale',scale);put(n,'Detail',detail);put(n,'Roughness',rough)
  if shift:
   move=nt.nodes.new('ShaderNodeVectorMath');move.operation='ADD';put(move,0,vector);move.inputs[1].default_value=shift;vector=move.outputs[0]
  put(n,'Vector',vector);return n.outputs[0]
 def mixed(fac,one,two):
  n=nt.nodes.new('ShaderNodeMix');n.data_type='RGBA'
  for k,v in ((0,fac),(6,one),(7,two)):put(n,k,(*v,1.) if isinstance(v,tuple) else v)
  return n.outputs[2]
 def scaled(colour,tone):
  n=nt.nodes.new('ShaderNodeVectorMath');n.operation='SCALE';put(n,0,colour);put(n,'Scale',tone);return n.outputs[0]
 def chance(x,y,z=0.):
  n=nt.nodes.new('ShaderNodeTexWhiteNoise');n.noise_dimensions='3D';put(n,'Vector',join(x,y,z));return n.outputs['Value']
 def times(*v):
  r=v[0]
  for k in v[1:]:r=calc('MULTIPLY',r,k)
  return r
 def bump(height,strength,distance):
  n=nt.nodes.new('ShaderNodeBump');put(n,'Strength',strength);put(n,'Distance',distance);put(n,'Height',height);put(bs,'Normal',n.outputs[0])
 def plain(colour,rough=.9):
  # Only what the eye sees straight on, or through glass, carries the detail. Light that bounces off
  # the surface meets its plain colour, which took the test render of the first stop to use it from 100 seconds to 82.
  end=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');flat=nt.nodes.new('ShaderNodeBsdfPrincipled');both=nt.nodes.new('ShaderNodeMixShader')
  put(flat,'Base Color',(*colour,1.));put(flat,'Roughness',rough);put(flat,'Specular IOR Level',.2)
  put(both,0,nt.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray']);nt.links.new(flat.outputs[0],both.inputs[1]);nt.links.new(bs.outputs[0],both.inputs[2]);nt.links.new(both.outputs[0],end.inputs['Surface'])
 geo=nt.nodes.new('ShaderNodeNewGeometry');sep=nt.nodes.new('ShaderNodeSeparateXYZ');put(sep,0,geo.outputs['Position'])
 cam=nt.nodes.new('ShaderNodeCameraData')
 from types import SimpleNamespace
 return SimpleNamespace(nt=nt,bs=bs,put=put,calc=calc,span=span,join=join,noise=noise,mixed=mixed,scaled=scaled,chance=chance,times=times,bump=bump,plain=plain,
  where=geo.outputs['Position'],toward=geo.outputs['Incoming'],x=sep.outputs[0],y=sep.outputs[1],z=sep.outputs[2],away=cam.outputs['View Distance'])

if stop.get('carpet'):
 # The office floors of Headquarters carry one small picture for the walk: a grid of threads two
 # centimetres apart, the same everywhere. Under traced light it fills the lower half of the
 # picture as a flat grey sheet of dots. `carpet` lays carpet tiles in its place and gives three
 # numbers: how wide a tile is in metres, how far apart in tone two tiles may be and how much
 # darker the carpet is where people walk. The tiles lie quarter-turned, as fitters lay them: the
 # yarn runs along one and across the next, so each catches the light its own way as the visitor
 # turns. The yarn is a heather of three slate blues with a pale thread here and there, with loops
 # and seams that show near the feet and melt into one tone where they are finer than a pixel. The
 # rugs under the lounges share that material and lie three centimetres higher: they get a deep
 # navy wool with a pale line inside the edge.
 size,apart,wear=stop['carpet'];b.context.view_layer.update()
 hit,top,_,_,under,_=s.ray_cast(b.context.evaluated_depsgraph_get(),pos(*stop['eye']),Vector((0,0,-1)))
 m=under.data.materials[0];g=surface(m);turn=under.matrix_world.to_3x3();rugs={}
 for p in under.data.polygons:
  if (turn@p.normal).z>.9 and .02<(under.matrix_world@p.center).z-top.z<.05:
   for v in p.vertices:
    w=under.matrix_world@under.data.vertices[v].co;rugs.setdefault(w.x>0,[]).append(w)
 c=g.calc;ix,iy=c('FLOOR',c('DIVIDE',g.x,size)),c('FLOOR',c('DIVIDE',g.y,size))
 quarter=c('FLOORED_MODULO',c('ADD',ix,iy),2.);other=c('SUBTRACT',1.,quarter)
 along=c('ADD',g.times(g.x,quarter),g.times(g.y,other));across=c('ADD',g.times(g.y,quarter),g.times(g.x,other))
 own=g.chance(ix,iy);seed=c('MULTIPLY',own,91.)
 fine=g.span(g.away,2.4,6.,1.,0.,True);broad=g.span(g.away,6.,15.,1.,0.,True)
 yarn=c('SUBTRACT',g.noise(g.join(c('MULTIPLY',across,190.),c('MULTIPLY',along,9.),seed),1.,2.,.55),.5)
 streak=c('SUBTRACT',g.noise(g.join(c('MULTIPLY',across,44.),c('MULTIPLY',along,2.4),c('ADD',seed,17.)),1.,3.,.55),.5)
 loop=c('SUBTRACT',g.noise(g.where,150.,1.,.5),.5)
 h=c('ADD',c('ADD',g.times(yarn,fine,1.7),g.times(streak,broad,1.0)),g.times(loop,fine,.9))
 mid=(.056,.071,.106);deep=(.020,.027,.046);pale=(.092,.115,.166)
 wool=g.mixed(g.span(h,-.42,.42,0.,1.),deep,pale)
 thread=g.times(g.span(g.noise(g.join(c('MULTIPLY',across,150.),c('MULTIPLY',along,22.),c('ADD',seed,41.)),1.,1.,.5),.72,.79,0.,1.,True),fine,.40)
 wool=g.mixed(thread,wool,(.20,.215,.24))
 edge=c('MULTIPLY',c('MINIMUM',c('ABSOLUTE',c('SUBTRACT',c('DIVIDE',g.x,size),c('ROUND',c('DIVIDE',g.x,size)))),c('ABSOLUTE',c('SUBTRACT',c('DIVIDE',g.y,size),c('ROUND',c('DIVIDE',g.y,size))))),size)
 seam=g.times(g.span(edge,.0008,.0034,1.,0.,True),g.span(g.noise(g.where,11.,2.,.6),.36,.62,.3,1.,True),g.span(g.away,3.,9.,1.,.25,True))
 walked=g.span(g.noise(g.where,.21,2.,.5,(3.,47.,1.)),.44,.66,0.,1.,True)
 split=g.nt.nodes.new('ShaderNodeSeparateXYZ');g.put(split,0,g.toward)
 lay=c('ADD',1.,g.times(c('ADD',g.times(split.outputs[0],quarter),g.times(split.outputs[1],other)),env('CARPET_LAY',.11)))
 tone=g.times(lay,g.span(own,0.,1.,1.-apart,1.+apart),g.span(g.noise(g.where,.24,4.,.55),.32,.68,.94,1.06),c('SUBTRACT',1.,g.times(walked,wear)),c('SUBTRACT',1.,g.times(seam,.55)))
 floor=g.scaled(wool,tone)
 if rugs:
  inside=None
  for pts in rugs.values():
   x0,x1,y0,y1=min(v.x for v in pts),max(v.x for v in pts),min(v.y for v in pts),max(v.y for v in pts)
   d=c('MINIMUM',c('MINIMUM',c('SUBTRACT',g.x,x0),c('SUBTRACT',x1,g.x)),c('MINIMUM',c('SUBTRACT',g.y,y0),c('SUBTRACT',y1,g.y)))
   inside=d if inside is None else c('MAXIMUM',inside,d)
  line=g.times(g.span(inside,.150,.156,0.,1.),g.span(inside,.184,.190,1.,0.))
  knot=g.span(c('ADD',g.times(c('SUBTRACT',g.noise(g.where,95.,2.,.6),.5),fine),g.times(c('SUBTRACT',g.noise(g.where,5.,3.,.55),.5),.5)),-.35,.35,.72,1.28)
  rug=g.scaled(g.mixed(line,(.014,.027,.066),(.34,.31,.26)),knot);floor=g.mixed(c('GREATER_THAN',g.z,top.z+.012),floor,rug)
 g.put(g.bs,'Base Color',floor);g.put(g.bs,'Roughness',.96);g.put(g.bs,'Metallic',0.);g.put(g.bs,'Specular IOR Level',.12)
 g.put(g.bs,'Sheen Weight',env('CARPET_SHEEN',.22));g.put(g.bs,'Sheen Roughness',.5);g.put(g.bs,'Sheen Tint',(.74,.84,1.,1.))
 g.bump(c('SUBTRACT',g.times(c('ADD',yarn,loop),fine,1.4),g.times(seam,.7)),.55,.0035)
 g.plain(mid)
 print('CARPET',m.name,'tiles of',size,'m,',apart,'apart, walked',wear,'darker, rugs:',len(rugs),flush=True)

if stop.get('panels'):
 # The ceiling of an office floor is one bare cream slab for the walk, with a shine like plastic,
 # and it fills the upper half of the picture. `panels` hangs acoustic panels there: how wide one is
 # in metres (a third of the way from one light line to the next, so the lines cover every third
 # joint), about how long it is, and how wide the dark joint between two is. Only the faces that
 # look straight down right above the visitor's floor are changed. The rest of the cream stays.
 wide,long,gap=stop['panels'];b.context.view_layer.update()
 hit,roof,_,_,over,_=s.ray_cast(b.context.evaluated_depsgraph_get(),pos(*stop['eye']),Vector((0,0,1)))
 turn=over.matrix_world.to_3x3();faces=[p for p in over.data.polygons if (turn@p.normal).z<-.9 and abs((over.matrix_world@p.center).z-roof.z)<.01 and p.area>1.]
 ys=[(over.matrix_world@over.data.vertices[v].co).y for p in faces for v in p.vertices];y0,y1=min(ys),max(ys);deep=(y1-y0)/max(1,round((y1-y0)/long))
 m=over.data.materials[faces[0].material_index].copy();m.name='Acoustic ceiling';g=surface(m);c=g.calc
 px,py=c('DIVIDE',g.x,wide),c('DIVIDE',c('SUBTRACT',g.y,y0),deep)
 near=c('MINIMUM',g.times(c('ABSOLUTE',c('SUBTRACT',px,c('ROUND',px))),wide),g.times(c('ABSOLUTE',c('SUBTRACT',py,c('ROUND',py))),deep))
 joint=g.span(near,gap*.40,gap*.62,1.,0.,True);soft=g.span(near,gap*.5,gap*.5+.035,1.,0.,True)
 own=g.chance(c('FLOOR',px),c('FLOOR',py),7.);close=g.span(g.away,3.,8.,1.,0.,True)
 fibre=c('SUBTRACT',g.noise(g.where,62.,4.,.65),.5)
 tone=g.times(g.span(own,0.,1.,.965,1.035),c('SUBTRACT',1.,g.times(soft,.10)),c('ADD',1.,g.times(fibre,close,.30)),g.span(g.noise(g.where,.5,3.,.5),.32,.68,.975,1.025))
 g.put(g.bs,'Base Color',g.mixed(joint,g.scaled((.83,.81,.765),tone),(.010,.010,.011)))
 g.put(g.bs,'Roughness',.92);g.put(g.bs,'Metallic',0.);g.put(g.bs,'Specular IOR Level',.15)
 g.bump(c('SUBTRACT',g.times(fibre,close,.5),joint),.5,.006)
 g.plain((.80,.78,.735));over.data.materials.append(m)
 for p in faces:p.material_index=len(over.data.materials)-1
 print('PANELS',over.name,len(faces),'faces are acoustic panels of',round(wide,3),'by',round(deep,3),'m',flush=True)

if stop.get('roofing'):
 # The roof of Headquarters is one flat grey sheet for the walk. Seen from a step above it, under
 # traced light, that is the first thing to give the picture away. A stop that stands on it can
 # make it a poured concrete deck: cut joints on the grid of the rail posts (`roofing` gives the
 # two bay sizes in metres), each bay poured a shade apart, trowel clouds, dried puddle marks
 # that are a little smoother, dirt along the joints and a fine grain near the visitor's feet.
 bx,bz=stop['roofing'][:2];floor=stop['eye'][1]-1.64
 for o in b.data.objects:
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith(('Finish 767e80','Roof deck')):continue
  turn=o.matrix_world.to_3x3();faces=[p for p in o.data.polygons if (turn@p.normal).z>.9 and abs((o.matrix_world@p.center).z-floor)<.25]
  if not faces:continue
  pts=[o.matrix_world@o.data.vertices[v].co for p in faces for v in p.vertices]
  cx=(min(v.x for v in pts)+max(v.x for v in pts))/2;cy=(min(v.y for v in pts)+max(v.y for v in pts))/2
  deck=o.data.materials[0].copy();deck.name='Roof deck';nt=deck.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
  def put(n,k,v):
   if isinstance(v,b.types.NodeSocket):nt.links.new(v,n.inputs[k])
   else:n.inputs[k].default_value=v
  def calc(kind,one,two=0.):
   n=nt.nodes.new('ShaderNodeMath');n.operation=kind;put(n,0,one);put(n,1,two);return n.outputs[0]
  def span(value,a,c,lo,hi,smooth=False):
   n=nt.nodes.new('ShaderNodeMapRange')
   if smooth:n.interpolation_type='SMOOTHSTEP'
   for k,v in (('Value',value),('From Min',a),('From Max',c),('To Min',lo),('To Max',hi)):put(n,k,v)
   return n.outputs[0]
  def cloud(scale,detail,rough,shift=(0.,0.,0.)):
   n=nt.nodes.new('ShaderNodeTexNoise');put(n,'Scale',scale);put(n,'Detail',detail);put(n,'Roughness',rough)
   move=nt.nodes.new('ShaderNodeVectorMath');move.operation='ADD';nt.links.new(where.outputs['Position'],move.inputs[0]);move.inputs[1].default_value=shift
   nt.links.new(move.outputs[0],n.inputs['Vector']);return n.outputs[0]
  where=nt.nodes.new('ShaderNodeNewGeometry');xyz=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(where.outputs['Position'],xyz.inputs[0])
  ux=calc('DIVIDE',calc('SUBTRACT',xyz.outputs['X'],cx),bx);uy=calc('DIVIDE',calc('SUBTRACT',xyz.outputs['Y'],cy),bz)
  near=calc('MINIMUM',calc('MULTIPLY',calc('ABSOLUTE',calc('SUBTRACT',ux,calc('ROUND',ux))),bx),calc('MULTIPLY',calc('ABSOLUTE',calc('SUBTRACT',uy,calc('ROUND',uy))),bz))
  joint=span(near,.005,.010,1.,0.,True);dirt=span(near,0.,.12,1.,0.,True)
  bay=nt.nodes.new('ShaderNodeCombineXYZ');put(bay,0,calc('FLOOR',ux));put(bay,1,calc('FLOOR',uy))
  pour=nt.nodes.new('ShaderNodeTexWhiteNoise');pour.noise_dimensions='3D';nt.links.new(bay.outputs[0],pour.inputs['Vector'])
  mid=cloud(1.7,3.,.5,(19.,7.,3.));puddle=span(cloud(.55,3.,.6,(37.,11.,5.)),.60,.72,0.,1.,True)
  tone=calc('MULTIPLY',span(cloud(.22,4.,.55),.32,.68,.88,1.10),span(mid,.3,.7,.95,1.05))
  tone=calc('MULTIPLY',tone,span(pour.outputs['Value'],0.,1.,.955,1.045))
  tone=calc('MULTIPLY',tone,span(cloud(9.,4.,.6,(5.,23.,9.)),.3,.7,.965,1.035))
  tone=calc('MULTIPLY',tone,calc('SUBTRACT',1.,calc('MULTIPLY',dirt,.09)));tone=calc('MULTIPLY',tone,calc('SUBTRACT',1.,calc('MULTIPLY',puddle,.13)))
  seen=nt.nodes.new('ShaderNodeCameraData');close=span(seen.outputs['View Distance'],2.5,8.,1.,0.,True);speck=cloud(55.,2.,.5);grain=calc('MULTIPLY',speck,calc('MULTIPLY',close,.25))
  tone=calc('MULTIPLY',tone,calc('ADD',1.,calc('MULTIPLY',calc('SUBTRACT',speck,.5),calc('MULTIPLY',close,.16))))
  col=(.181,.209,.216);pale=env('ROOFING',   # the grey of the walk's slab: its deck wears a picture now
   stop['roofing'][2] if len(stop['roofing'])>2 else 1.25)
  paint=nt.nodes.new('ShaderNodeVectorMath');paint.operation='SCALE';paint.inputs[0].default_value=(col[0]*1.17*pale,col[1]*1.03*pale,col[2]*.89*pale);nt.links.new(tone,paint.inputs['Scale'])
  seal=nt.nodes.new('ShaderNodeMix');seal.data_type='RGBA';nt.links.new(joint,seal.inputs[0]);nt.links.new(paint.outputs[0],seal.inputs[6]);seal.inputs[7].default_value=(.030,.032,.035,1.)
  nt.links.new(seal.outputs[2],bs.inputs['Base Color'])
  nt.links.new(calc('SUBTRACT',span(mid,.3,.7,.56,.74),calc('MULTIPLY',puddle,.16)),bs.inputs['Roughness'])
  bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.5;bump.inputs['Distance'].default_value=.004
  nt.links.new(calc('SUBTRACT',grain,joint),bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
  o.data.materials.append(deck)
  for p in faces:p.material_index=len(o.data.materials)-1
  print('ROOFING',o.name,len(faces),'faces are a concrete deck with joints every',bx,'by',bz,'m from',round(cx,2),round(cy,2),flush=True)

if stop.get('paving'):
 # The paving under the dome of the Commons is one speckled picture, repeated: every slab the same
 # tone and the same shine, clean to the edge. Under traced light that is the first thing to give
 # a picture from the Commons away. Its joints are known (commons.js): 56 dark strips that run out
 # from the middle and six steel rings. `paving` gives three numbers: how far apart in tone two
 # slabs may be, how dark the dirt along the joints is, and how much smoother the stone is where
 # people walk. Each slab then gets its own shade, soft clouds lie across the whole floor, dirt
 # gathers unevenly beside the strips and the rings, a few dried water marks stay, and the walked
 # band round the lounge and some loose paths across the floor are a little paler and more polished.
 shade,grime,wear=stop['paving'];tau=2*math.pi;rings=(9.55,11.,12.5,14.,15.5,16.88)
 if field_joints():rings=HOOPS;grime*=env('STRIP_DIRT',.4)   # divider strips ground flush (real_strips): the last one lies where the navy border begins, and no bar stands up for dirt to lie against
 for m in b.data.materials:
  if not m.use_nodes or not m.name.startswith('Terrazzo'):continue
  nt=m.node_tree;bs=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if bs is None or not bs.inputs['Base Color'].is_linked:continue
  def put(n,k,v):
   if isinstance(v,b.types.NodeSocket):nt.links.new(v,n.inputs[k])
   else:n.inputs[k].default_value=v
  def calc(kind,one,two=0.):
   n=nt.nodes.new('ShaderNodeMath');n.operation=kind;put(n,0,one);put(n,1,two);return n.outputs[0]
  def span(value,a,c,lo,hi,smooth=False):
   n=nt.nodes.new('ShaderNodeMapRange')
   if smooth:n.interpolation_type='SMOOTHSTEP'
   for k,v in (('Value',value),('From Min',a),('From Max',c),('To Min',lo),('To Max',hi)):put(n,k,v)
   return n.outputs[0]
  def cloud(scale,detail,rough,shift=(0.,0.,0.)):
   n=nt.nodes.new('ShaderNodeTexNoise');put(n,'Scale',scale);put(n,'Detail',detail);put(n,'Roughness',rough)
   move=nt.nodes.new('ShaderNodeVectorMath');move.operation='ADD';nt.links.new(where.outputs['Position'],move.inputs[0]);move.inputs[1].default_value=shift
   nt.links.new(move.outputs[0],n.inputs['Vector']);return n.outputs[0]
  where=nt.nodes.new('ShaderNodeNewGeometry');xyz=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(where.outputs['Position'],xyz.inputs[0])
  X,Y=xyz.outputs['X'],xyz.outputs['Y'];r=calc('SQRT',calc('ADD',calc('MULTIPLY',X,X),calc('MULTIPLY',Y,Y)))
  # Metres to the nearest strip and to the nearest ring, and which slab this is.
  u=calc('DIVIDE',calc('ARCTAN2',Y,X),tau/56);across=calc('MULTIPLY',calc('ABSOLUTE',calc('SUBTRACT',u,calc('ROUND',u))),calc('MULTIPLY',r,tau/56))
  along=None;band=0.
  for ri in rings:
   d=calc('ABSOLUTE',calc('SUBTRACT',r,ri));along=d if along is None else calc('MINIMUM',along,d);band=calc('ADD',band,calc('GREATER_THAN',r,ri))
  near=calc('MINIMUM',across,along)
  slab=nt.nodes.new('ShaderNodeCombineXYZ');put(slab,0,calc('FLOOR',u));put(slab,1,band)
  pour=nt.nodes.new('ShaderNodeTexWhiteNoise');pour.noise_dimensions='3D';nt.links.new(slab.outputs[0],pour.inputs['Vector'])
  wide=span(cloud(1.1,3.,.55,(7.,31.,2.)),.3,.7,.025,.14);patchy=span(cloud(3.3,3.,.6,(23.,3.,8.)),.32,.66,.25,1.,True)
  dirt=calc('MULTIPLY',span(near,0.,wide,1.,0.,True),patchy)
  mid=cloud(1.5,3.,.5,(19.,7.,3.));mark=span(cloud(.5,3.,.6,(37.,11.,5.)),.62,.72,0.,1.,True)
  walked=calc('MINIMUM',calc('ADD',span(r,8.3,11.6,.8,0.,True),span(cloud(.17,2.,.5,(3.,47.,1.)),.48,.66,0.,.8,True)),1.)
  tone=calc('MULTIPLY',span(pour.outputs['Value'],0.,1.,1.-shade,1.+shade),span(cloud(.2,4.,.55),.32,.68,.93,1.07))
  tone=calc('MULTIPLY',tone,span(mid,.3,.7,.965,1.035))
  tone=calc('MULTIPLY',tone,calc('SUBTRACT',1.,calc('MULTIPLY',dirt,grime)));tone=calc('MULTIPLY',tone,calc('SUBTRACT',1.,calc('MULTIPLY',mark,.07)))
  tone=calc('MULTIPLY',tone,calc('ADD',.985,calc('MULTIPLY',walked,.045)))
  paint=nt.nodes.new('ShaderNodeVectorMath');paint.operation='SCALE';nt.links.new(bs.inputs['Base Color'].links[0].from_socket,paint.inputs[0]);nt.links.new(tone,paint.inputs['Scale'])
  nt.links.new(paint.outputs[0],bs.inputs['Base Color'])
  rough=calc('ADD',calc('SUBTRACT',calc('SUBTRACT',span(mid,.3,.7,.27,.39),calc('MULTIPLY',walked,wear)),calc('MULTIPLY',mark,.07)),calc('MULTIPLY',dirt,.18))
  nt.links.new(rough,bs.inputs['Roughness'])
  print('PAVING',m.name,'slabs',shade,'apart, dirt',grime,'along 56 strips and',len(rings),'rings, walked stone smoother by',wear,flush=True)

walks=[m for m in b.data.materials if m.name.startswith('Walk paving') and m.use_nodes]
if stop.get('plaza') or walks:
 # The paving outside the dome is one picture of sixteen slabs, repeated every six metres: the
 # same sixteen tones over and over, every slab clean to its edge and equally dull, and the joints
 # a soft grey line where the picture is stretched near the feet. Its joints are known: a square
 # grid of slabs 1.5 m wide that follows the halls. `plaza` gives three numbers, as `paving` does
 # under the dome: how far apart in tone two slabs may be, how dark the dirt along the joints is,
 # and how much smoother the stone is where people walk. Each slab then gets a shade of its own,
 # soft clouds lie across the whole court, dirt gathers unevenly beside the joints, a few dried
 # water marks stay, the joints are cut sharp and sit a little low, and the band people walk round
 # the dome and some loose paths between the halls are a little paler and more polished.
 # The mesh is found by its shape (flat, at ground height, as wide as the court), not by its number.
 # The sidewalks of the grounds (Walk paving) are the same cast slabs in the walk (api.slabs, 1.5 m), and out of the
 # export they come as one pale sheet with a line every 3.5 m. Every stop gives them the slabs, the joints and the dirt.
 shade,grime,wear=stop.get('plaza',(.06,.22,.14));size=1.5;line=6./512.
 court=[o for o in b.data.objects if o.type=='MESH' and o.name.startswith('Surface') and 100.<o.dimensions.x<120. and 100.<o.dimensions.y<120. and o.dimensions.z<.01 and abs(o.bound_box[0][2])<.01] if stop.get('plaza') else []
 for m in list({sl.material for o in court for sl in o.material_slots if sl.material})+walks:
  nt=m.node_tree;bs=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if bs is not None and m in walks:
   one=nt.nodes.new('ShaderNodeRGB');one.outputs[0].default_value=(.47,.46,.432,1.);nt.links.new(one.outputs[0],bs.inputs['Base Color'])
  if bs is None or not bs.inputs['Base Color'].is_linked:continue
  def put(n,k,v):
   if isinstance(v,b.types.NodeSocket):nt.links.new(v,n.inputs[k])
   else:n.inputs[k].default_value=v
  def calc(kind,one,two=0.):
   n=nt.nodes.new('ShaderNodeMath');n.operation=kind;put(n,0,one);put(n,1,two);return n.outputs[0]
  def span(value,a,c,lo,hi,smooth=False):
   n=nt.nodes.new('ShaderNodeMapRange')
   if smooth:n.interpolation_type='SMOOTHSTEP'
   for k,v in (('Value',value),('From Min',a),('From Max',c),('To Min',lo),('To Max',hi)):put(n,k,v)
   return n.outputs[0]
  def cloud(scale,detail,rough,shift=(0.,0.,0.)):
   n=nt.nodes.new('ShaderNodeTexNoise');put(n,'Scale',scale);put(n,'Detail',detail);put(n,'Roughness',rough)
   move=nt.nodes.new('ShaderNodeVectorMath');move.operation='ADD';nt.links.new(where.outputs['Position'],move.inputs[0]);move.inputs[1].default_value=shift
   nt.links.new(move.outputs[0],n.inputs['Vector']);return n.outputs[0]
  where=nt.nodes.new('ShaderNodeNewGeometry');xyz=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(where.outputs['Position'],xyz.inputs[0])
  X,Y=xyz.outputs['X'],xyz.outputs['Y'];r=calc('SQRT',calc('ADD',calc('MULTIPLY',X,X),calc('MULTIPLY',Y,Y)))
  # Which slab this is, and metres to the middle of the nearest painted joint.
  gx=calc('DIVIDE',calc('SUBTRACT',X,line),size);gy=calc('DIVIDE',calc('SUBTRACT',calc('MULTIPLY',Y,-1.),line),size)
  near=calc('MULTIPLY',calc('MINIMUM',calc('ABSOLUTE',calc('SUBTRACT',gx,calc('ROUND',gx))),calc('ABSOLUTE',calc('SUBTRACT',gy,calc('ROUND',gy)))),size)
  slab=nt.nodes.new('ShaderNodeCombineXYZ');put(slab,0,calc('FLOOR',gx));put(slab,1,calc('FLOOR',gy))
  pour=nt.nodes.new('ShaderNodeTexWhiteNoise');pour.noise_dimensions='3D';nt.links.new(slab.outputs[0],pour.inputs['Vector'])
  seen=nt.nodes.new('ShaderNodeCameraData');far=span(seen.outputs['View Distance'],24.,44.,1.,0.,True);close=span(seen.outputs['View Distance'],3.,9.,1.,0.,True)
  wide=span(cloud(1.1,3.,.55,(7.,31.,2.)),.3,.7,.03,.16);patchy=span(cloud(3.3,3.,.6,(23.,3.,8.)),.32,.66,.25,1.,True)
  dirt=calc('MULTIPLY',span(near,0.,wide,1.,0.,True),patchy)
  mid=cloud(1.5,3.,.5,(19.,7.,3.));mark=span(cloud(.5,3.,.6,(37.,11.,5.)),.62,.72,0.,1.,True)
  walked=calc('MINIMUM',calc('ADD',span(r,17.4,21.5,.8,0.,True),span(cloud(.13,2.,.5,(3.,47.,1.)),.5,.68,0.,.8,True)),1.)
  tone=calc('ADD',1.,calc('MULTIPLY',calc('SUBTRACT',pour.outputs['Value'],.5),calc('MULTIPLY',far,2.*shade)))
  tone=calc('MULTIPLY',tone,span(cloud(.2,4.,.55),.32,.68,.93,1.07));tone=calc('MULTIPLY',tone,span(mid,.3,.7,.965,1.035))
  tone=calc('MULTIPLY',tone,calc('SUBTRACT',1.,calc('MULTIPLY',dirt,grime)));tone=calc('MULTIPLY',tone,calc('SUBTRACT',1.,calc('MULTIPLY',mark,.07)))
  tone=calc('MULTIPLY',tone,calc('ADD',.985,calc('MULTIPLY',walked,.045)))
  # The cut of the joint: sharp near the eye, where the picture's own line is a soft band.
  cut=calc('MULTIPLY',span(near,.004,.008,1.,0.,True),close);tone=calc('MULTIPLY',tone,calc('SUBTRACT',1.,calc('MULTIPLY',cut,.45)))
  paint=nt.nodes.new('ShaderNodeVectorMath');paint.operation='SCALE';nt.links.new(bs.inputs['Base Color'].links[0].from_socket,paint.inputs[0]);nt.links.new(tone,paint.inputs['Scale'])
  nt.links.new(paint.outputs[0],bs.inputs['Base Color'])
  rough=calc('ADD',calc('SUBTRACT',calc('SUBTRACT',span(mid,.3,.7,.62,.76),calc('MULTIPLY',walked,wear)),calc('MULTIPLY',mark,.07)),calc('MULTIPLY',dirt,.12))
  nt.links.new(rough,bs.inputs['Roughness'])
  bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.6;bump.inputs['Distance'].default_value=.004
  nt.links.new(calc('MULTIPLY',cut,-1.),bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
  print('PLAZA',m.name,'slabs',shade,'apart, dirt',grime,'along joints every',size,'m, walked stone smoother by',wear,flush=True)

real_materials()
cam=b.data.cameras.new('Look around');obj=b.data.objects.new('View',cam);s.collection.objects.link(obj);s.camera=obj
cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR';cam.clip_start=.05;cam.clip_end=12000
obj.location=pos(*stop['eye']);obj.rotation_euler=(pos(*stop['ahead'])-obj.location).to_track_quat('-Z','Y').to_euler()
if side:
 # One eye of a headset pair, merged toward the poles. The stop's main picture is the other eye
 # (the headset shows it to the left eye) and it was taken from the middle of the head. Blender
 # stands each eye half the spacing from the middle, so twice 64 mm puts this eye a full 64 mm
 # from the main picture. EYES sets another spacing in metres.
 s.render.use_multiview=True;s.render.views_format='STEREO_3D'
 s.render.views['left'].use=side=='left';s.render.views['right'].use=side=='right'
 cam.stereo.convergence_mode='PARALLEL';cam.stereo.interocular_distance=env('EYES',.128)
 cam.stereo.use_spherical_stereo=True;cam.stereo.use_pole_merge=True
 cam.stereo.pole_merge_angle_from=math.radians(60);cam.stereo.pole_merge_angle_to=math.radians(80)
 s.render.image_settings.views_format='INDIVIDUAL'
out=base+'/render/'+name+'-pano'+('-'+side if side else '')
if piece:
 s.render.use_border=True;s.render.use_crop_to_border=True;out+='-piece'
 s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=piece

# The picture comes out with its grain, and with the colour and the facing of every surface beside it.
import OpenEXR
started=time.time();c.seed=int(os.getenv('SEED',1));s.view_layers[0].cycles.denoising_store_passes=True
k=s.render.image_settings;k.media_type='MULTI_LAYER_IMAGE';k.file_format='OPEN_EXR_MULTILAYER';k.color_depth='16';k.exr_codec='ZIP'
os.makedirs(base+'/render/aux',exist_ok=True);raw=base+'/render/aux/raw-'+os.path.basename(out)
for f in glob.glob(raw+'*'):os.remove(f)
s.render.filepath=raw+'.exr';b.ops.render.render(write_still=True);took=time.time()-started;made=glob.glob(raw+'*.exr')[0]
with OpenEXR.File(made,separate_channels=True) as e:
 ch={k:v for part in e.parts for k,v in part.channels.items()};pick=lambda layer,axes:np.stack([np.asarray(ch['ViewLayer.'+layer+'.'+a].pixels,np.float32) for a in axes],-1)
 grain,colour,facing=pick('Combined','RGB'),pick('Denoising Albedo','RGB'),pick('Denoising Normal','XYZ')
os.remove(made);b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene;k=s.render.image_settings   # The campus is not needed any more: its memory goes to the denoiser.

# Open Image Denoise takes the grain out. The two ends of the picture meet behind the visitor, so each side
# is given a strip of the other first, and no line is left there. The two guides are cleaned before the
# picture, which keeps lettering, leaves and joints sharp.
tool=os.getenv('OIDN_BIN') or next(iter(glob.glob('/tmp/champion-denoise/*/bin/oidnDenoise')),None)
if not tool:print('No denoiser. Run bash render/oidn/install.sh, or set OIDN_BIN.');sys.exit(1)
lap=128 if not piece or piece[0]<=0. and piece[1]>=1. else 0;tmp=raw+'-'   # A piece that goes all the way round meets itself behind the visitor too.
def give(k,a):
 a=np.concatenate([a[:,-lap:],a,a[:,:lap]],1) if lap else a
 with open(tmp+k+'.pfm','wb') as o:o.write(b'PF\n%d %d\n-1.0\n'%(a.shape[1],a.shape[0]));o.write(a[::-1].astype('<f4').tobytes())
def run(*a):subprocess.run([tool,'--maxmem','1800',*a],check=True,stdout=subprocess.DEVNULL)
give('hdr',grain);give('alb',colour);give('nrm',facing)
run('--alb',tmp+'alb.pfm','-o',tmp+'alb2.pfm');run('--nrm',tmp+'nrm.pfm','-o',tmp+'nrm2.pfm')
run('--hdr',tmp+'hdr.pfm','--alb',tmp+'alb2.pfm','--nrm',tmp+'nrm2.pfm','--clean_aux','-o',tmp+'out.pfm')
with open(tmp+'out.pfm','rb') as o:
 o.readline();w,h=map(int,o.readline().split());o.readline();clean=np.frombuffer(o.read(),'<f4').reshape(h,w,3)[::-1,lap:w-lap if lap else w]
for f in glob.glob(tmp+'*.pfm'):os.remove(f)
OpenEXR.File({'compression':OpenEXR.DWAB_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':np.maximum(clean,0.).astype(np.float16)}).write(out+'.exr')

develop(out,stop)
print('SAVED',out+'.jpg',W,'wide,',spp,'samples, rendered in',round(took),'s, all in',round(time.time()-started),'s',flush=True)
