# Path-traced look-around views for the tour stops. Developer build only.
# The browser loads the finished JPEG from pano/, never this script or the GLB.
#
#   pip install --break-system-packages bpy        (Blender 5.3 as a Python module)
#   node render/export.cjs                         (writes render/exported/campus.glb)
#   python3 render/pano.py 4096 16 advisor         (width, samples, stop, then optional left|right)
#   python3 render/pano.py 4096 11 garage
#   python3 render/pano.py 4096 12 foodtruck
#   python3 render/pano.py 4096 12 owner
#   python3 render/pano.py 4096 11 tools
#   python3 render/pano.py 4096 12 pool
#   python3 render/pano.py 4096 40 roof
#   python3 render/pano.py 4096 18 office
#   python3 render/pano.py 4096 10 commons
#   python3 render/pano.py 4096 13 simulators
#   python3 render/pano.py 4096 16 electronics
#   python3 render/pano.py 4096 13 toolwall
#   python3 render/pano.py 4096 13 stairs
#   python3 render/pano.py 4096 10 cockpit
#   python3 render/pano.py 4096 16 gallery
#   python3 render/pano.py 4096 10 detail
#   python3 render/pano.py 4096 12 cafe
#   python3 render/pano.py 4096 18 billiards
#   python3 render/pano.py 4096 14 dvi right       (the right eye of a stop, 64 mm from the main picture)
#   python3 render/pano.py lay pool render/pool-pano-piece.jpg 3940 1130   (lay a many-sample piece into pano/pool.jpg, before mend)
#   python3 render/pano.py mend cockpit            (join the two ends of both pictures in pano/ behind the visitor)
#   python3 render/pano.py pair advisor            (do the two eyes in pano/ belong together?)
#
# Writes render/<stop>-pano.jpg for the page and render/<stop>-pano.exr for regrading.
# One sun and one sky light everything. The sun keeps the compass bearing of the walk
# (SUN in atmosphere.js) and can sit lower for interiors, so windows throw long shadows.
import bpy as b, sys, os, re, math, time
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
base=os.getcwd()

def pair(stop):
 # Do the two eyes of a stop belong together? Cuts the main picture (the left eye) into blocks and
 # finds each one in the right-eye picture. Near things must sit further left for the right eye,
 # far things must not move, nothing may sit a pixel higher or lower, and the poles must match.
 # What is left over after the shift shows anything that is in one eye only: a scene that changed
 # between the two renders, or lettering drawn with another font.
 import numpy as np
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
if args[0]=='pair':pair(args[1])

def mend(stop):
 # The denoiser does not know that the two ends of the picture meet behind the visitor. It leaves
 # a faint step there, strongest in the last three columns at each end: a line down a plain
 # surface, such as a seat back a hand away. This measures the step just inside those columns, row
 # by row and colour by colour, smooths it down the plain rows and shares it out over the last
 # sixty-fourth of the picture on each side, so both sides meet in the middle. Then it draws the
 # three end columns on each side again as a straight run between their inner neighbours, except
 # in rows where strong detail crosses the ends (see below). It does the same to both eyes in
 # pano/ and saves them again with the tables Blender saved them with.
 import numpy as np
 from PIL import Image
 for file in (stop+'.jpg',stop+'-right.jpg'):
  path=base+'/pano/'+file
  if not os.path.exists(path):continue
  a=np.asarray(Image.open(path).convert('RGB')).astype(np.float32);H,W=a.shape[:2];M=W//64;K=3
  before=float(np.abs(a[:,0]-a[:,-1]).mean())
  step=a[:,K:K+6].mean(1)-a[:,W-K-6:W-K].mean(1)
  # Only a plain row shows the denoiser's step. Where a band, a strip or a shadow edge crosses the
  # ends at a slant, the two sides differ because the picture does, and sharing that out drew a
  # step of its own down the band (the navy band round the dome at the Racing simulators: 8 grey
  # levels on average, 16 at most). So a row counts in full only while its step is under 6 grey
  # levels and neither side changes by more than 3 within its own six columns, and not at all
  # from 12 and 6. The step is the mean of the rows that count among the seventeen around, and
  # it fades out where fewer than half of them do.
  inner=np.maximum(np.abs(a[:,K:K+3].mean(1)-a[:,K+3:K+6].mean(1)),np.abs(a[:,W-K-6:W-K-3].mean(1)-a[:,W-K-3:W-K].mean(1))).max(1)
  plain=np.clip(1.-(np.maximum(np.abs(step).max(1),2.*inner)-6.)/6.,0.,1.);pad=np.pad(plain,(2,2),mode='edge')
  plain=np.min([pad[k:k+H] for k in range(5)],axis=0)
  pad=np.pad(step*plain[:,None],((8,8),(0,0)),mode='edge');count=np.pad(plain,(8,8),mode='edge')
  count=sum(count[k:k+H] for k in range(17))
  step=np.clip(sum(pad[k:k+H] for k in range(17))/np.maximum(count,1e-3)[:,None],-16.,16.)*np.clip(count/8.5,0.,1.)[:,None]
  fall=(1.-(np.arange(M)+.5)/M)[None,:,None]
  a[:,:M]-=step[:,None,:]/2.*fall;a[:,W-M:]+=step[:,None,:]/2.*fall[:,::-1]
  one,two=a[:,W-K-1].copy(),a[:,K].copy()
  cols=[(W-K+i)%W for i in range(2*K)];runs=[(1.-(i+1.)/(2*K+1.))*one+(i+1.)/(2*K+1.)*two for i in range(2*K)]
  # A strut or a post that crosses the two ends at a slant would be drawn twice by a straight run,
  # as a notch six pixels wide. So a row keeps its own end columns where the run would move them
  # by 24 grey levels or more on average, takes the run where that is under 12, and blends between.
  # A line thinner than the run (a dark joint between two ceiling panels) moves few of the six
  # columns, so its mean stays low and it came out with a grey nick: half of the column that moves
  # most counts as well.
  off=np.array([np.abs(a[:,c]-r).mean(1) for c,r in zip(cols,runs)]);far=np.maximum(off.mean(0),off.max(0)/2.);pad=np.pad(far,(2,2),mode='edge')
  keep=np.clip((np.max([pad[k:k+H] for k in range(5)],axis=0)-12.)/12.,0.,1.)[:,None]
  for c,r in zip(cols,runs):a[:,c]=keep*a[:,c]+(1.-keep)*r
  Image.fromarray(np.clip(a+.5,0,255).astype(np.uint8)).save(path,quality=90,subsampling=2)
  print('MENDED',file,': the two ends differed by %.2f grey levels and now differ by %.2f;'%(before,float(np.abs(a[:,0]-a[:,-1]).mean())),int((keep>0).sum()),'of',H,'rows keep their own end columns across strong detail, and',int((count<8.5).sum()),'are not plain enough to share a step out in full')
 sys.exit(0)
if args[0]=='mend':mend(args[1])

def lay(picture,pieces):
 # A surface that mirrors, seen at a flat angle from far off, can stay grainy at a sample count
 # that is enough for the rest of the picture: the slate floor of the lounge, seen through the gap
 # between its sofas from the Pool terrace & stage stop, came out as gold grain at 12 samples and
 # as a soft mirror at 600. Such a spot is rendered again alone with PIECE and many samples, and
 # this lays that piece into a picture in pano/ at its place (the pixel its upper left corner
 # belongs to), with an edge ten pixels soft on every side that does not lie on an end of the
 # picture. It saves the picture with the tables and the colour profile Blender saved it with, so
 # it still tells as unmended. Lay all the pieces of one picture in one call, then run mend.
 import numpy as np
 from PIL import Image
 path=base+'/pano/'+picture+'.jpg';im=Image.open(path);icc=im.info.get('icc_profile')
 a=np.asarray(im.convert('RGB')).astype(np.float32);H,W=a.shape[:2];F=10
 t=(np.arange(F)+.5)/F;soft=t*t*(3.-2.*t)
 for file,x,y in pieces:
  p=np.asarray(Image.open(file if os.path.isabs(file) else base+'/'+file).convert('RGB')).astype(np.float32);h,w=p.shape[:2]
  if x<0 or y<0 or x+w>W or y+h>H or w<=2*F or h<=2*F:print('NOT LAID',file,': a piece of',w,'x',h,'does not fit at',x,y);sys.exit(1)
  wx=np.ones(w,np.float32);wy=np.ones(h,np.float32)
  if x>0:wx[:F]=soft
  if x+w<W:wx[w-F:]=soft[::-1]
  if y>0:wy[:F]=soft
  if y+h<H:wy[h-F:]=soft[::-1]
  k=wy[:,None]*wx[None,:];was=a[y:y+h,x:x+w];apart=np.abs(p-was).mean(2)
  print('LAID',file,'into',picture+'.jpg at',x,y,': %d x %d pixels. Round the soft edge the two differ by %.2f grey levels, inside by %.2f'%(w,h,float(apart[(k>0)&(k<.5)].mean()) if ((k>0)&(k<.5)).any() else 0.,float(apart[k>=.999].mean())))
  a[y:y+h,x:x+w]=was*(1.-k[...,None])+p*k[...,None]
 keep=dict(icc_profile=icc) if icc else {}
 Image.fromarray(np.clip(a+.5,0,255).astype(np.uint8)).save(path,quality=90,subsampling=2,**keep)
 sys.exit(0)
if args[0]=='lay':lay(args[1],[(args[i],int(args[i+1]),int(args[i+2])) for i in range(2,len(args)-2,3)])

W,spp,name=int(args[0]),int(args[1]),args[2]
eye_side=args[3] if len(args)>3 else 'mono'
env=lambda k,d:float(os.getenv(k,d))
def pos(x,y,z): return Vector((x,-z,y))

# Eye position and the point straight ahead, in the walk's coordinates (metres, y up).
# These match the tour stops in campus.js so the page can open the view facing the same way.
# Optional per stop: sun_height in degrees (the walk's own height when left out), exposure in stops,
# block (the tint of the shop's painted block), concrete (shop floor lightness and roughness factor),
# lamp (strength of the lamp discs, which also makes the shop's dome pendants light sources),
# deck (the shop's steel roof deck as painted steel) and lines (with lamp, for a hall seen from
# outdoors: the strength of the thin light lines that share the lamps' material, so they stay warm).
# For a classroom lit by its own lamps: pendant (strength of the classroom lamp discs alone),
# wood (a tint for the walnut tables), polish (how rough the classroom floor is where it is dull
# and where it shines) and ceiling (the lift of the classroom ceiling alone).
# For a Headquarters office floor: strips (strength of the long light lines under the ceiling,
# which become the room's lamps), weave (the two distances in metres between which the carpet's
# fine weave fades into its plain colour) and navy (a lift for Headquarters' own navy, by colour).
# And for the surfaces of that floor: carpet (how wide a carpet tile is, how far apart in tone two
# may be and how much darker the walked ways are; it takes the place of weave), panels (how wide and
# how long the acoustic panels of the ceiling are and how wide the joint between them is) and veneer
# (how wide a sheet of walnut veneer is; it takes the place of wood).
# For a lounge: leather (a tint for the cognac leather of the sofas, by colour, with a soft sheen).
# For the sunken lounge of the Commons: lounge (cushion, a tint for the ribbed leather cushions, by
# colour; floor, a lift for its dark stone floor; and if wanted shine, how rough that floor is where
# it is most and least polished), so the sofas read as cognac leather and the floor as honed slate.
# For the paving under the dome of the Commons: paving (how far apart in tone two slabs may be, how
# dark the dirt beside the joints is and how much smoother the stone is where people walk), so the
# floor reads as laid, walked-on stone and not as one picture repeated.
# For the paving outside the dome, between the dome and the halls: plaza (the same three numbers),
# so its square slabs get a shade each, dirt beside the joints, sharp sunk joints and walked paths.
# For a stop beside the pool: water (the strength of the fine ripples and how many lie in a metre),
# which lays a clear surface that mirrors over the pool's painted floor.
# For a stop on the roof of Headquarters: roofing (the two bay sizes in metres of the cut joints,
# and optionally how pale the concrete is), which turns the flat grey roof into a poured deck.
# For the stop in the driver's seat: cabin (glass, trim, lamp, seat and liner), which lets light into
# the car the visitor sits in, deepens its leather, hangs a dome lamp and lines its roof.
STOPS={
 # Service Advisor Training, classroom floor: the gallery in front of the middle classroom.
 'advisor':dict(eye=(0,9.89,37.4),ahead=(0,9.89,47.4),sun_height=24,exposure=2.15,floor='C'),
 # Training garage: just inside the door of Bay 01, looking down the shop to the rear windows.
 'garage':dict(eye=(-18.92,1.64,-34.05),ahead=(-21.8561,1.64,-43.6093),sun_height=20,exposure=1.85,block=(.046,.125,.30),concrete=(1.15,.55),lamp=17.,deck=1),
 # Food truck, outdoors in the Commons under the walk's own sun: about 10 m from the truck, with
 # the stage screen and the pool terrace to its right and the lounge behind. The bays of the halls
 # are lit by their own lamps and the pool mirrors the stage, as at The Commons stop one step
 # before it in the tour, so the same halls and water look the same from both. It takes `lounge`
 # and `paving` with the numbers of The Commons stop, so the lounge and the floor under the dome
 # behind the visitor look as they do one step before, and `plaza`, which it is the first stop to
 # take: the visitor stands just outside the dome here, on the square slabs that run to the halls,
 # and they fill the lower half of the picture. 12 samples: the `2048 6` test took 84 seconds.
 'foodtruck':dict(eye=(15.7281,1.64,7.8985),ahead=(17.5720,1.64,17.7270),exposure=.4,block=(.046,.125,.30),concrete=(1.15,.55),lamp=32.,lines=4.,deck=1,water=(.12,7.),lounge=dict(cushion=(.48,.39,.39),floor=1.8,shine=(.09,.24)),paving=(.06,.22,.14),plaza=(.06,.22,.14)),
 # Headquarters, seen from the Commons 10 m from hall A under the walk's own sun. The bays are lit
 # by their own lamps, as in the training garage, and the thin light lines on the hall fronts keep
 # a low warm glow. It stands in the same courtyard as the Food truck stop, on the square slabs
 # between the dome and hall A, so it takes the same settings: `plaza` for the slabs, which fill
 # the lower half of the picture, `paving` and `lounge` for the floor under the dome and the lounge
 # behind the visitor, and `water` with them (the cars hide the pool from this spot). 16 samples:
 # the `2048 6` test took 61 seconds.
 'headquarters':dict(eye=(-9.5,1.64,-15.34),ahead=(-5.6519,1.64,-24.5700),exposure=.4,block=(.046,.125,.30),concrete=(1.15,.55),lamp=32.,lines=4.,deck=1,water=(.12,7.),lounge=dict(cushion=(.48,.39,.39),floor=1.8,shine=(.09,.24)),paving=(.06,.22,.14),plaza=(.06,.22,.14)),
 # DVI Training, inside Classroom 2 facing the screen. The room looks east over the Commons and
 # the sun stands in the west, so no sun reaches it: the eight lamp discs light the room, and the
 # sunlit Commons shows through the glass behind the visitor under the walk's own sun. 14 samples.
 'dvi':dict(eye=(-41.6,9.89,0),ahead=(-51.6,9.89,0),exposure=2.55,pendant=45.,wood=(.38,.38,.44),polish=(.20,.08),ceiling=12.),
 # Shop Owner Training, the first floor of Headquarters above hall A: beside the long table,
 # looking across it to the glass front and the Commons. The sun stands behind the building, so
 # the light lines under the ceiling light the floor and a lower sun reaches in through the west
 # glass and the gap beside the core. The floor is laid carpet tile (`carpet`), the ceiling hangs
 # in acoustic panels (`panels`), the counter, the tables and the walls behind the desks are walnut
 # veneer at its true size (`veneer`) and the sofas are a browner cognac than at the Executive
 # offices (`leather`). 12 samples: the `2048 6` test took 82 seconds.
 'owner':dict(eye=(4.8,9.89,-43.06),ahead=(-2.7233,9.89,-36.4721),sun_height=22,exposure=2.55,strips=12.,navy=(3.8,3.8,5.2),leather=(.5,.86,1.3),carpet=(.5,.05,.08),panels=(4.15/3,2.4,.012),veneer=.8),
 # Tools, inside Classroom 2 facing the screen. The room looks west over the Commons, toward the
 # sun, so a low sun comes through the gallery glass and the glass front behind the visitor, lies
 # across the floor as far as the first tables and climbs the side wall. The lamp discs are turned
 # down so the sun stays the brightest thing in the room. 11 samples.
 'tools':dict(eye=(41.6,9.89,0),ahead=(51.6,9.89,0),sun_height=16,exposure=2.15,pendant=18.,wood=(.38,.38,.44),polish=(.20,.08),ceiling=12.),
 # Pool terrace & stage, outdoors in the Commons under the walk's own sun: on the paving in front
 # of the pool, looking across the water to the stage and its screen. The hall behind the stage is
 # lit by its own lamps, as at Headquarters, and the pool mirrors what stands behind it. It stands
 # in the same courtyard as the Food truck stop, so it takes the same settings: the visitor stands
 # under the dome here, so `paving` is the floor at the feet and fills the lower half of the
 # picture, `lounge` is the lounge behind the visitor and `plaza` the square slabs on both sides
 # of the pool, past the dome's edge. 12 samples: the `2048 6` test took 80 seconds. At 12 samples
 # the slate floor of the lounge, seen through the gap in the sofas behind the visitor, is gold
 # grain: both eyes carry two pieces of it rendered with 600 samples and laid in with `lay`.
 'pool':dict(eye=(.45,1.64,14.3),ahead=(.0442,1.64,24.2918),exposure=.4,block=(.046,.125,.30),concrete=(1.15,.55),lamp=32.,lines=4.,deck=1,water=(.12,7.),lounge=dict(cushion=(.48,.39,.39),floor=1.8,shine=(.09,.24)),paving=(.06,.22,.14),plaza=(.06,.22,.14)),
 # Helipad, outdoors on the roof of Headquarters under the walk's own sun: a few steps from the
 # landing pad, with the helicopter ahead and the Commons, the dome and all four halls below the
 # glass rail. The roof is a poured concrete deck with cut joints, the stair head reads navy, the
 # hall bays are lit by their own lamps and the pool under the dome mirrors. 40 samples.
 'roof':dict(eye=(2.55,19.27,-32.55),ahead=(-3.4220,19.27,-40.5710),exposure=.4,block=(.046,.125,.30),concrete=(1.15,.55),lamp=32.,lines=4.,deck=1,navy=(3.8,3.8,5.2),water=(.12,7.),roofing=(2.9,3.19)),
 # Executive offices, the second floor of Headquarters above Shop Owner Training: in the lounge,
 # looking across the two sofas to the glass front and the Commons. The light lines under the
 # ceiling light the floor, as on the floor below, but twice as strong and with the exposure a
 # stop lower: here the sun lies across the carpet a few steps from the visitor, and at the lower
 # floor's exposure that patch burned white and the sky through the glass went pale. 18 samples.
 'office':dict(eye=(-12.1,14.58,-42.32),ahead=(-18.2831,14.58,-34.4607),sun_height=22,exposure=1.55,strips=24.,weave=(2.2,4.5),navy=(3.8,3.8,5.2),wood=(.5,.48,.52),leather=(.6,.5,.5)),
 # The Commons, outdoors under the dome and the walk's own sun: a few steps from the lounge, looking
 # across it and the turntable car to Headquarters. All four halls show from here, so their bays
 # are lit by their own lamps, as at Headquarters, and the pool behind the visitor mirrors the
 # stage. The sun falls through the dome and lays the shadows of its ribs on the paving. It takes
 # `lounge` with the numbers of the Turntable close-up, because the lounge lies right in front of
 # the visitor, and `paving`, so the slabs round the lounge read as laid, walked-on stone. With
 # `lounge` a sample costs 65 to 68 seconds at 4096 wide: 10 samples, about eleven minutes an eye.
 'commons':dict(eye=(0,1.64,9.68),ahead=(0,1.64,-.32),exposure=.4,block=(.046,.125,.30),concrete=(1.15,.55),lamp=32.,lines=4.,deck=1,water=(.12,7.),lounge=dict(cushion=(.48,.39,.39),floor=1.8,shine=(.09,.24)),paving=(.06,.22,.14)),
 # Racing simulators, outdoors in the Commons under the walk's own sun: on the west side under the
 # canopy ring, about 10 m from the three simulators. The pool, the loungers and the stage are to
 # the left and hall B with its lit bays is to the right. It is the step after the Food truck and
 # stands in the same courtyard, so it takes the same settings as the Food truck stop. The visitor
 # stands just outside the dome, on the square slabs, so `plaza` fills the lower half. 13 samples.
 'simulators':dict(eye=(-15.7281,1.64,7.8985),ahead=(-17.5720,1.64,17.7270),exposure=.4,block=(.046,.125,.30),concrete=(1.15,.55),lamp=32.,lines=4.,deck=1,water=(.12,7.),lounge=dict(cushion=(.48,.39,.39),floor=1.8,shine=(.09,.24)),paving=(.06,.22,.14),plaza=(.06,.22,.14)),
 # Electronics wall, outdoors in the Commons under the walk's own sun: on the east side under the
 # canopy ring, about 10 m from the wall with its counter and stools. Headquarters with its lit
 # bays stands behind the wall and hall D is to the right. It is the step after the Racing
 # simulators and stands in the same courtyard, so it takes the same settings as the Food truck
 # stop. The visitor stands just outside the dome, on the square slabs, so `plaza` fills the lower
 # half, and the floor under the dome and the lounge are behind and to the left. 16 samples: the
 # `2048 6` test took 58 seconds.
 'electronics':dict(eye=(15.7281,1.64,-7.8985),ahead=(17.5720,1.64,-17.7270),exposure=.4,block=(.046,.125,.30),concrete=(1.15,.55),lamp=32.,lines=4.,deck=1,water=(.12,7.),lounge=dict(cushion=(.48,.39,.39),floor=1.8,shine=(.09,.24)),paving=(.06,.22,.14),plaza=(.06,.22,.14)),
 # Tool wall, outdoors in the Commons under the walk's own sun: on the north-west side under the
 # canopy ring, about 10 m from the wall with its tools, its bench and its red chests. Hall B with
 # its lit bays is to the left, and Headquarters with its lit bays stands behind the wall and to
 # the right. It is the step after the Electronics wall and stands in the same courtyard, so it
 # takes the same settings as the Food truck stop. The visitor stands just outside the dome, on
 # the square slabs, so `plaza` fills the lower half, and the floor under the dome and the lounge
 # are behind. 13 samples: the `2048 6` test took 72 seconds.
 'toolwall':dict(eye=(-15.7281,1.64,-7.8985),ahead=(-17.5720,1.64,-17.7270),exposure=.4,block=(.046,.125,.30),concrete=(1.15,.55),lamp=32.,lines=4.,deck=1,water=(.12,7.),lounge=dict(cushion=(.48,.39,.39),floor=1.8,shine=(.09,.24)),paving=(.06,.22,.14),plaza=(.06,.22,.14)),
 # Stairs and elevator, outdoors in the Commons under the walk's own sun: in the south-west corner,
 # about 13 m from the glass elevator at the end of hall C, with the cherry in its round planter
 # beside it and the end of hall B to the right. The stage and the pool are to the left and behind,
 # and the simulators stand close on the right. It is the step after the Tool wall and stands in
 # the same courtyard, so it takes the same settings as the Food truck stop. The visitor stands
 # on the square slabs, further from the dome than at any other stop, so `plaza` fills the lower
 # half, and the floor under the dome and the lounge are behind, past the pool. 13 samples: the
 # `2048 6` test took 71 seconds.
 'stairs':dict(eye=(-14.5,1.64,24.5),ahead=(-21.9571,1.64,31.1628),exposure=.4,block=(.046,.125,.30),concrete=(1.15,.55),lamp=32.,lines=4.,deck=1,water=(.12,7.),lounge=dict(cushion=(.48,.39,.39),floor=1.8,shine=(.09,.24)),paving=(.06,.22,.14),plaza=(.06,.22,.14)),
 # Driver's seat, the stop after the Training garage: in the driver's seat of the fastback in
 # Bay 01, facing out through the windscreen and the open bay door to the Commons. The shop takes
 # the settings of the Training garage stop. The cabin takes `cabin`: clear glass, deeper leather,
 # a dome lamp under the roof and a headliner, with the exposure half a stop up, so the seats, the
 # dash and the gauges read while the shop and the Commons keep their colour. 10 samples. Both
 # eyes are in pano/, and the stop is not listed in around.js yet (see render/README.md).
 'cockpit':dict(eye=(-20.662,1.157,-40.841),ahead=(-21.7399,1.157,-30.8993),sun_height=20,exposure=2.3,block=(.046,.125,.30),concrete=(1.15,.55),lamp=17.,deck=1,cabin=dict(glass=.12,trim=(.72,.56,.54),lamp=5.,seat=.338,liner=(.045,.042,.04))),
 # Classic car gallery, the stop after the Driver's seat: outdoors in the Commons under the walk's
 # own sun, on the east side under the dome, about five metres from the teal coupe on its round
 # plinth. The stage screen, the pool and hall C stand behind the car, the food truck and hall D
 # are to the left, and the lounge with the turntable car is to the right. It stands in the same
 # courtyard as The Commons stop, so it takes the same settings, with `lounge`, `paving` and
 # `plaza` as at the Food truck stop: the visitor stands on the paving under the dome, the lounge
 # lies a few steps to the right and the square slabs begin past the dome's edge. 16 samples: the
 # `2048 6` test took 60 seconds, and a sample at 4096 wide then cost 40 to 42, so each eye took
 # about eleven minutes.
 'gallery':dict(eye=(10.56,1.64,4.08),ahead=(7.8388,1.64,13.7026),exposure=.4,block=(.046,.125,.30),concrete=(1.15,.55),lamp=32.,lines=4.,deck=1,water=(.12,7.),lounge=dict(cushion=(.48,.39,.39),floor=1.8,shine=(.09,.24)),paving=(.06,.22,.14),plaza=(.06,.22,.14)),
 # Turntable close-up, the stop after the Classic car gallery: outdoors in the Commons under the
 # walk's own sun, down in the sunken lounge under the dome, about three metres from the nose of
 # the fastback on its turntable, with the sofas all round and the four halls above the steps. It
 # takes the settings of The Commons stop, and `lounge` for the cushions and the stone floor, which
 # fill the lower half of the picture from down here. 10 samples: the `2048 6` test took 112
 # seconds here, more than at any other Commons stop.
 'detail':dict(eye=(2.9,1.05,3.8),ahead=(-3.1678,1.05,-4.1487),exposure=.4,block=(.046,.125,.30),concrete=(1.15,.55),lamp=32.,lines=4.,deck=1,water=(.12,7.),lounge=dict(cushion=(.48,.39,.39),floor=1.8,shine=(.09,.24))),
 # Pit Lane Coffee, the stop after the Turntable close-up: outdoors in the Commons under the walk's
 # own sun, on the paving on the west side of the lounge, a few steps from the coffee bar. Ahead
 # is the bar with its pendants, its counter and its stools in the shade of its own roof, with
 # hall B behind it. A gallery car stands on its plinth on each side, and the lounge with the
 # turntable car is behind the visitor under the dome. It takes the settings of The Commons stop,
 # and `lounge`, so the sofas and the stone floor look as they do at the Turntable close-up one
 # step before. 12 samples.
 'cafe':dict(eye=(-9.68,1.64,2.28),ahead=(-19.1997,1.64,5.342),exposure=.4,block=(.046,.125,.30),concrete=(1.15,.55),lamp=32.,lines=4.,deck=1,water=(.12,7.),lounge=dict(cushion=(.48,.39,.39),floor=1.8,shine=(.09,.24))),
 # Billiards, the stop after Pit Lane Coffee and the last one in the Commons: outdoors under the
 # walk's own sun, on the paving on the east side of the lounge, about two and a half metres from
 # the near rail of the table. Ahead is the table under its rail of three pendants, with a canopy
 # column right behind it, hall D behind that and the food truck a little to the right. An orange
 # gallery car stands on its plinth a step to the left, and the lounge with the turntable car is
 # behind on the right. It takes the settings of The Commons stop, and `lounge`, so the sofas and
 # the stone floor look as they do at the two stops before. 18 samples, which took eleven and a
 # half minutes for the left eye and a little over twelve for the right: take 16 next time.
 'billiards':dict(eye=(9.71,1.64,-4.89),ahead=(18.8523,1.64,-.8379),exposure=.4,block=(.046,.125,.30),concrete=(1.15,.55),lamp=32.,lines=4.,deck=1,water=(.12,7.),lounge=dict(cushion=(.48,.39,.39),floor=1.8,shine=(.09,.24))),
 # Places with no picture in pano/ yet (see log/views.md). The main entrance and the bridge view
 # were tried at 2048 wide with 6 samples: the entrance waits for hills that hold up when the
 # visitor turns round, and the bridge waits for the grass and the boulevard buildings.
 'entrance':dict(eye=(46,1.64,447),ahead=(42.4773,1.64,437.641),exposure=.4),
 'bridge':dict(eye=(24,1.64,81.5),ahead=(32.0850,1.64,87.3850),exposure=.4),
}
stop=dict(STOPS[name])
# Two helpers for trying a setting. WITHOUT=water,lamp renders the stop without those settings, to
# compare. PIECE=left,right,bottom,top (shares of the picture, 0 to 1, top is 1) renders only that
# piece at full size, in seconds, and saves it as render/<stop>-pano-piece.jpg.
for k in os.getenv('WITHOUT','').split(','):stop.pop(k,None)
piece=[float(v) for v in os.getenv('PIECE').split(',')] if os.getenv('PIECE') else None

b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=base+'/render/exported/campus.glb',merge_vertices=False)
s=b.context.scene
s.render.engine='CYCLES'
c=s.cycles
c.device='CPU';c.samples=spp;c.use_adaptive_sampling=False
c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL'
c.max_bounces=6;c.diffuse_bounces=2;c.glossy_bounces=2;c.transmission_bounces=2;c.transparent_max_bounces=10
c.sample_clamp_indirect=6.;c.sample_clamp_direct=0.;c.blur_glossy=.6
c.caustics_reflective=False;c.caustics_refractive=False
c.use_light_tree=True
s.render.threads_mode='AUTO'
s.render.resolution_x=W;s.render.resolution_y=W//2;s.render.resolution_percentage=100
s.render.use_persistent_data=True

# The sun: same bearing as the walk, optional lower height in degrees.
src=open(base+'/atmosphere.js').read()
sx,sy,sz=[float(v) for v in re.search(r'const SUN=\[([^\]]+)\]',src).group(1).split(',')]
flat=math.hypot(sx,sz)
asked=os.getenv('SUN_HEIGHT') or stop.get('sun_height')
height=math.radians(float(asked)) if asked else math.atan2(sy,flat)
sun_dir=Vector((sx/flat*math.cos(height),-sz/flat*math.cos(height),math.sin(height)))
sun=b.data.lights.new('Sun','SUN');sun.energy=env('SUN',4.6);sun.color=(1.,.93,.82);sun.angle=math.radians(env('SUN_SOFT',1.6))
so=b.data.objects.new('Sun',sun);s.collection.objects.link(so)
so.rotation_euler=(-sun_dir).to_track_quat('-Z','Y').to_euler()

# Sky: the clear spring blue of the walk, brighter toward the horizon and around the sun,
# with fair-weather cumulus. The camera sees it at full value, the scene is lit by a share.
w=b.data.worlds.new('Spring day');s.world=w;w.use_nodes=True;nt=w.node_tree;N=nt.nodes;L=nt.links
bg=N['Background'];co=N.new('ShaderNodeTexCoord');xyz=N.new('ShaderNodeSeparateXYZ');L.new(co.outputs['Generated'],xyz.inputs[0])
def mix(kind,fac,one,two):
 n=N.new('ShaderNodeMix');n.data_type='RGBA';n.blend_type=kind
 for k,v in ((0,fac),(6,one),(7,two)):
  if isinstance(v,b.types.NodeSocket):L.new(v,n.inputs[k])
  else:n.inputs[k].default_value=v
 return n.outputs[2]
def maths(kind,one,two):
 n=N.new('ShaderNodeMath');n.operation=kind
 for k,v in ((0,one),(1,two)):
  if isinstance(v,b.types.NodeSocket):L.new(v,n.inputs[k])
  else:n.inputs[k].default_value=v
 return n.outputs[0]
def ramp(value,*stops):
 n=N.new('ShaderNodeValToRGB');e=n.color_ramp.elements;L.new(value,n.inputs[0])
 e[0].position,e[0].color=stops[0];e[1].position,e[1].color=stops[-1]
 for at,colour in stops[1:-1]:e.new(at).color=colour
 return n.outputs['Color']
blue=ramp(xyz.outputs['Z'],(0.,(.74,.86,.97,1)),(.34,(.30,.56,.93,1)),(1.,(.10,.31,.76,1)))
dot=N.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';L.new(co.outputs['Generated'],dot.inputs[0]);dot.inputs[1].default_value=sun_dir
glow=maths('POWER',maths('MAXIMUM',dot.outputs['Value'],0.),9.)
warm=mix('ADD',glow,blue,(.5,.46,.38,1))
# Cumulus: stretch the view vector toward the horizon so clouds flatten with distance.
flatv=N.new('ShaderNodeVectorMath');flatv.operation='MULTIPLY';L.new(co.outputs['Generated'],flatv.inputs[0]);flatv.inputs[1].default_value=(1.5,2.3,0.)
dome=N.new('ShaderNodeVectorMath');dome.operation='DIVIDE';L.new(flatv.outputs[0],dome.inputs[0])
spread=N.new('ShaderNodeCombineXYZ');lift=maths('ADD',maths('MAXIMUM',xyz.outputs['Z'],0.),.2)
for k in range(3):L.new(lift,spread.inputs[k])
L.new(spread.outputs[0],dome.inputs[1])
puff=N.new('ShaderNodeTexNoise');puff.inputs['Scale'].default_value=1.15;puff.inputs['Detail'].default_value=5.;puff.inputs['Roughness'].default_value=.56
L.new(dome.outputs[0],puff.inputs['Vector'])
cover=ramp(puff.outputs[0],(.56,(0,0,0,1)),(.70,(1,1,1,1)))
body=ramp(puff.outputs[0],(.57,(.70,.76,.86,1)),(.84,(1.25,1.25,1.25,1)))
low=N.new('ShaderNodeMapRange');low.inputs['From Min'].default_value=.03;low.inputs['From Max'].default_value=.22;L.new(xyz.outputs['Z'],low.inputs['Value'])
thin=maths('MULTIPLY',maths('MULTIPLY',cover,low.outputs[0]),.92 if os.getenv('CLOUDS','1')=='1' else 0.)
clouds=mix('MIX',thin,warm,body)
path=N.new('ShaderNodeLightPath');share=N.new('ShaderNodeMapRange')
share.inputs['To Min'].default_value=env('SKY_LIGHT',.42);share.inputs['To Max'].default_value=env('SKY_SEEN',1.)
L.new(path.outputs['Is Camera Ray'],share.inputs['Value'])
L.new(clouds,bg.inputs['Color']);L.new(share.outputs[0],bg.inputs['Strength'])

def load(file):
 return b.data.images.load(os.path.join(base,'mats',file),check_existing=True)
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
 if m.name.startswith('Classroom floor'):lift(env('FLOOR',3.))
 if m.name.startswith('Block wall academy'):lift(env('NAVY',3.2))
 if m.name.startswith('Finish 161c23'):lift(env('CEILING',5.))
 if m.name.startswith('Finish 0c1923') and stop.get('navy'):
  # Headquarters' own navy is near black for the walk's simple lights. Under real lamps a stop can
  # lift it, each colour by its own factor, so the core wall and the glass frames read navy.
  bs.inputs['Base Color'].default_value=(col[0]*stop['navy'][0],col[1]*stop['navy'][1],col[2]*stop['navy'][2],1.)
 if m.name.startswith('Finish 9a4827') and stop.get('leather'):
  # The lounge sofas are a cognac leather that the walk draws bright for its simple lights. Right
  # under sampled lamps it turns a flat orange, so a stop can tint it down, each colour by its own
  # factor, and give it the soft sheen of leather.
  bs.inputs['Base Color'].default_value=(col[0]*stop['leather'][0],col[1]*stop['leather'][1],col[2]*stop['leather'][2],1.)
  val('Roughness',.46);val('Coat Weight',.25);val('Coat Roughness',.35)
  print('LEATHER',m.name,'tinted',stop['leather'],flush=True)
 if m.name.startswith('Lounge floor') and stop.get('lounge'):
  # The sunken lounge of the Commons has a dark stone floor that the walk draws for its simple
  # lights. Down in the lounge under traced light it fills the lower half of the picture close to
  # black and dead flat. `floor` lifts it to a honed dark slate, with soft clouds in its tone and a
  # shine that varies a little from place to place, so the turntable's light line, the sofas and
  # the sky through the dome mirror in it softly, as they would in stone that is walked on.
  k=env('LOUNGE_FLOOR',stop['lounge']['floor']);where=nt.nodes.new('ShaderNodeNewGeometry')
  def stone(scale,detail,shift,lo,hi):
   n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.55
   move=nt.nodes.new('ShaderNodeVectorMath');move.operation='ADD';move.inputs[1].default_value=shift;nt.links.new(where.outputs['Position'],move.inputs[0]);nt.links.new(move.outputs[0],n.inputs['Vector'])
   r=nt.nodes.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=.3;r.inputs['From Max'].default_value=.7;r.inputs['To Min'].default_value=lo;r.inputs['To Max'].default_value=hi
   nt.links.new(n.outputs[0],r.inputs['Value']);return r.outputs[0]
  tone=nt.nodes.new('ShaderNodeMath');tone.operation='MULTIPLY';nt.links.new(stone(.55,4.,(13.,5.,0.),.86,1.14),tone.inputs[0]);nt.links.new(stone(6.,3.,(3.,29.,0.),.95,1.05),tone.inputs[1])
  paint=nt.nodes.new('ShaderNodeVectorMath');paint.operation='SCALE';paint.inputs[0].default_value=(col[0]*k,col[1]*k,col[2]*k);nt.links.new(tone.outputs[0],paint.inputs['Scale'])
  nt.links.new(paint.outputs[0],bs.inputs['Base Color']);shine=[float(v) for v in os.getenv('LOUNGE_SHINE').split(',')] if os.getenv('LOUNGE_SHINE') else stop['lounge'].get('shine',(.26,.40))
  nt.links.new(stone(.8,3.,(41.,17.,0.),*shine),bs.inputs['Roughness'])
  print('LOUNGE',m.name,'lifted',k,'with clouds in tone and shine',flush=True)
 if m.name.startswith('Car paint'):
  val('Coat Weight',.84);val('Coat Roughness',.082);val('Roughness',.205)
 if m.name.startswith('Car glass'):
  val('Alpha',.57);val('Metallic',.28);val('Roughness',.07);val('Coat Weight',.97);val('Coat Roughness',.022)
 if m.name.startswith('Pool water') and stop.get('water'):
  # The pool is painted water for the walk. Under traced light a stop can lay a clear surface over
  # that painted floor: it mirrors the sky, the stage and its screen, faintly from above and
  # strongly at a flat angle, as water does, and small ripples break the mirror into streaks.
  # `water` gives the strength of those ripples and how many lie in a metre.
  val('Metallic',0.);val('Roughness',.6);val('Specular IOR Level',0.)
  val('Coat Weight',1.);val('Coat IOR',1.33);val('Coat Roughness',.02)
  where=nt.nodes.new('ShaderNodeNewGeometry');wave=nt.nodes.new('ShaderNodeTexNoise')
  wave.inputs['Scale'].default_value=stop['water'][1];wave.inputs['Detail'].default_value=2.;wave.inputs['Roughness'].default_value=.5
  nt.links.new(where.outputs['Position'],wave.inputs['Vector'])
  ripple=nt.nodes.new('ShaderNodeBump');ripple.inputs['Strength'].default_value=env('RIPPLE',stop['water'][0]);ripple.inputs['Distance'].default_value=.02
  nt.links.new(wave.outputs[0],ripple.inputs['Height']);nt.links.new(ripple.outputs[0],bs.inputs['Coat Normal'])
  print('WATER',m.name,'mirrors with ripples',stop['water'],flush=True)
 # Window glass is blue-grey. The fallen petals share the see-through kind and stay as they are.
 if m.name.startswith('Glass') and col[2]>col[0]:
  val('Alpha',.16);val('Metallic',.5);val('Roughness',.04)
 if m.name.startswith('LED'):
  val('Emission Strength',4.)
 if m.name.startswith('LED warm street'):
  val('Emission Strength',1.)
 if m.name.startswith('LED warm pendant'):
  # The lamp discs under the black shades are the real light sources indoors. A stop can give the
  # classroom discs their own strength with `pendant` and leave the shop lamps as they are.
  val('Emission Strength',env('PENDANT',stop['pendant']) if 'pendant' in stop else env('LAMP',stop.get('lamp',14.)));m.cycles.emission_sampling='FRONT'
 if m.name.startswith('LED ffe1b0') and stop.get('lamp'):
  # The shop's own dome pendants: their lamp discs light the bays.
  val('Emission Strength',env('LAMP',stop['lamp']));m.cycles.emission_sampling='FRONT'
 if m.name.startswith('Sign'):val('Emission Strength',1.)
 if m.name.startswith('Curtain wall'):
  # The boulevard buildings glow only at their lit windows in the walk. The exported scene has no
  # glow picture, so the whole wall would shine white. Here it is dark glass that mirrors the sky.
  val('Emission Strength',0.)
 if m.name.startswith('Finish 475661') and env('DECK',stop.get('deck',0)):
  # The shop's steel roof deck and brackets read as painted steel, not as a dark mirror.
  val('Metallic',.15);val('Roughness',.72)
 if m.name.startswith(('Champion cinderblock','Shop floor')):
  floor=m.name.startswith('Shop floor')
  v=nt.nodes.new('ShaderNodeTexCoord');scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY'
  nt.links.new(v.outputs['UV'],scale.inputs[0]);scale.inputs[1].default_value=(2.5,2.5,1) if floor else (1.6,1.,1.)
  def mapto(filename,linear=False):
   t=nt.nodes.new('ShaderNodeTexImage');t.image=load(filename+'.jpg')
   if linear:t.image.colorspace_settings.name='Non-Color'
   nt.links.new(scale.outputs[0],t.inputs[0])
   return t.outputs[0]
  shade=mapto('garage-floor' if floor else 'painted-block')
  mul=nt.nodes.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';nt.links.new(shade,mul.inputs[0]);lighter,polish=stop.get('concrete',(1.,.79))
  mul.inputs[1].default_value=(.854*lighter,.89*lighter,.90*lighter) if floor else stop.get('block',(.016,.046,.088))
  nt.links.new(mul.outputs[0],bs.inputs['Base Color'])
  bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.23 if floor else .55;bump.inputs['Distance'].default_value=.018
  nt.links.new(shade if floor else mapto('block-height',True),bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
  if floor:
   rough=nt.nodes.new('ShaderNodeMath');rough.operation='MULTIPLY';rough.inputs[1].default_value=polish
   nt.links.new(mapto('floor-rough',True),rough.inputs[0]);nt.links.new(rough.outputs[0],bs.inputs['Roughness'])
 t=next((n for n in nt.nodes if n.type=='TEX_IMAGE'),None)
 if t and stop.get('wood') and m.name.startswith('Surface') and tuple(t.image.size)==(128,512):
  # The walnut of the classroom tables is drawn bright for the walk's simple lights. Right under a
  # sampled lamp it turns orange, so a stop can tint it down to a deeper wood. The walnut is found
  # by its own picture: 128 x 512 and red-brown.
  import numpy as np
  px=np.empty(128*512*4,np.float32);t.image.pixels.foreach_get(px);r,g,bl=px.reshape(-1,4)[:,:3].mean(0)
  if r>1.4*g and g>1.2*bl:
   tint=nt.nodes.new('ShaderNodeVectorMath');tint.operation='MULTIPLY';tint.inputs[1].default_value=stop['wood']
   nt.links.new(bs.inputs['Base Color'].links[0].from_socket,tint.inputs[0]);nt.links.new(tint.outputs[0],bs.inputs['Base Color'])
   print('WOOD',m.name,'tinted',stop['wood'],flush=True)
 if t and stop.get('lounge') and m.name.startswith('Surface') and tuple(t.image.size)==(512,256):
  # The ribbed cushions of the lounge sofas in the Commons are a picture of stitched cognac leather
  # (512 x 256 and red-brown: found by that, because its number in the export can change). The
  # walk draws it bright for its simple lights, and under the open dome it came out a flat bright
  # orange. `cushion` tints it down, each colour by its own factor, gives it the soft sheen of
  # leather, and lets the stitched channels of the picture sink in a little, so the ribs catch light.
  import numpy as np
  px=np.empty(512*256*4,np.float32);t.image.pixels.foreach_get(px);r,g,bl=px.reshape(-1,4)[:,:3].mean(0)
  if r>1.4*g and g>1.2*bl:
   hide=[float(v) for v in os.getenv('LOUNGE_CUSHION').split(',')] if os.getenv('LOUNGE_CUSHION') else stop['lounge']['cushion']
   tint=nt.nodes.new('ShaderNodeVectorMath');tint.operation='MULTIPLY';tint.inputs[1].default_value=hide
   nt.links.new(bs.inputs['Base Color'].links[0].from_socket,tint.inputs[0]);nt.links.new(tint.outputs[0],bs.inputs['Base Color'])
   val('Roughness',.46);val('Coat Weight',.25);val('Coat Roughness',.35)
   bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=env('LOUNGE_RIBS',.35);bump.inputs['Distance'].default_value=.006
   nt.links.new(t.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
   print('LOUNGE',m.name,'cushions tinted',hide,flush=True)
 if t and m.name.startswith(('Terrazzo','Block wall')):
  school=m.name.startswith('Block wall academy')
  bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.5 if school else .42
  bump.inputs['Distance'].default_value=.012 if school else .13 if not m.name.startswith('Terrazzo') else .005
  nt.links.new(t.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
 if t and m.name.startswith('Classroom floor'):
  # Polished concrete: the trowel clouds in the picture also vary the shine a little.
  shine=nt.nodes.new('ShaderNodeMapRange');shine.inputs['From Min'].default_value=.35;shine.inputs['From Max'].default_value=.62
  shine.inputs['To Min'].default_value,shine.inputs['To Max'].default_value=stop.get('polish',(.30,.13))
  nt.links.new(t.outputs[0],shine.inputs['Value']);nt.links.new(shine.outputs[0],bs.inputs['Roughness'])
  bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.08;bump.inputs['Distance'].default_value=.004
  nt.links.new(t.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])

if stop.get('lamp') and stop.get('lines'):
 # The shop lamps share their colour, and so their material, with the thin light lines on the hall
 # fronts and under the benches. Seen from outdoors at lamp strength those lines burn white. Here
 # only the faces that look straight down from above head height stay lamps, and every other face
 # glows at the strength given in `lines`, so the lines keep their warm colour.
 for o in b.data.objects:
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('LED ffe1b0'):continue
  line=o.data.materials[0].copy();line.name='Light line';line.cycles.emission_sampling='NONE'
  next(n for n in line.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=stop['lines']
  o.data.materials.append(line);turn=o.matrix_world.to_3x3();lamps=0
  for p in o.data.polygons:
   if (turn@p.normal).z<-.9 and (o.matrix_world@p.center).z>3.5:lamps+=1
   else:p.material_index=1
  print('LAMPS',o.name,lamps,'faces stay lamps of',len(o.data.polygons),flush=True)

if stop.get('cabin'):
 # Driver's seat: the visitor sits inside a car. Its glass is drawn dark for the look from outside
 # (it blocks more than half the light), its trim is coloured for the walk's simple lights and the
 # inside of its roof is bare body paint, so under traced light the cabin came out close to black
 # and red all over against the sunlit shop. For the car the eye sits in, and only that car,
 # `cabin` gives: glass (how much of the glass is seen, the rest is clear), trim (a tint for the
 # seats, the dash and the carpet, by colour), lamp and seat (a dome lamp under the roof on the
 # car's centre line, in watts, and how far the seat is from that line in metres) and liner (the
 # colour of a headliner with stitched seams on the inside of the roof; the outside stays paint).
 cab=stop['cabin'];eye=pos(*stop['eye']);b.context.view_layer.update()
 ahead=pos(*stop['ahead'])-eye;ahead.z=0;ahead.normalize();right=Vector((ahead.y,-ahead.x,0))
 for o in b.data.objects:
  if o.type!='MESH' or not any(m and m.name.startswith('Car interior') for m in o.data.materials):continue
  box=[o.matrix_world@Vector(c) for c in o.bound_box]
  if not all(min(v[i] for v in box)<=eye[i]<=max(v[i] for v in box) for i in range(3)):continue
  for k,m in enumerate(o.data.materials):
   if not m or not m.name.startswith(('Car glass','Car interior')):continue
   own=m.copy();own.name='Cabin '+m.name;o.data.materials[k]=own;nt=own.node_tree
   bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
   if m.name.startswith('Car glass'):
    bs.inputs['Alpha'].default_value=env('CABIN_GLASS',cab['glass']);bs.inputs['Metallic'].default_value=0.
   else:
    # Leather and vinyl: a deeper colour and a soft sheen, as at the Executive offices stop.
    bs.inputs['Roughness'].default_value=.5;bs.inputs['Coat Weight'].default_value=.2;bs.inputs['Coat Roughness'].default_value=.35
    if bs.inputs['Base Color'].is_linked:
     up=nt.nodes.new('ShaderNodeVectorMath');up.operation='MULTIPLY';up.inputs[1].default_value=cab['trim']
     nt.links.new(bs.inputs['Base Color'].links[0].from_socket,up.inputs[0]);nt.links.new(up.outputs[0],bs.inputs['Base Color'])
    else:
     col=bs.inputs['Base Color'].default_value;bs.inputs['Base Color'].default_value=(col[0]*cab['trim'][0],col[1]*cab['trim'][1],col[2]*cab['trim'][2],1.)
  print('CABIN',o.name,'glass seen',env('CABIN_GLASS',cab['glass']),'trim tinted',cab['trim'],flush=True)
  if cab.get('liner') and os.getenv('CABIN_LINER','1')=='1':
   # The roof is one skin of body paint that faces into the cabin. Those faces get a headliner on
   # the side the visitor sees, with a stitched seam every 34 cm across the car, and stay paint on
   # the side that faces the shop.
   paint=next(k for k,m in enumerate(o.data.materials) if m and m.name.startswith('Car paint'));turn=o.matrix_world.to_3x3()
   faces=[f for f in o.data.polygons if f.material_index==paint and (turn@f.normal).normalized().z<-.3 and (o.matrix_world@f.center).z>eye.z+.08]
   liner=o.data.materials[paint].copy();liner.name='Cabin headliner';nt=liner.node_tree
   bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');end=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
   def calc(kind,one,two=0.):
    n=nt.nodes.new('ShaderNodeMath');n.operation=kind
    for k,v in ((0,one),(1,two)):
     if isinstance(v,b.types.NodeSocket):nt.links.new(v,n.inputs[k])
     else:n.inputs[k].default_value=v
    return n.outputs[0]
   cloth=nt.nodes.new('ShaderNodeBsdfPrincipled');cloth.inputs['Base Color'].default_value=(*cab['liner'],1.);cloth.inputs['Roughness'].default_value=.78
   where=nt.nodes.new('ShaderNodeNewGeometry');along=nt.nodes.new('ShaderNodeVectorMath');along.operation='DOT_PRODUCT'
   nt.links.new(where.outputs['Position'],along.inputs[0]);along.inputs[1].default_value=ahead
   u=calc('DIVIDE',calc('SUBTRACT',along.outputs['Value'],eye.dot(ahead)+.05),.34)
   near=calc('MULTIPLY',calc('ABSOLUTE',calc('SUBTRACT',u,calc('ROUND',u))),.34)
   seam=nt.nodes.new('ShaderNodeMapRange');seam.interpolation_type='SMOOTHSTEP'
   for k,v in (('From Min',.003),('From Max',.012),('To Min',1.),('To Max',0.)):seam.inputs[k].default_value=v
   nt.links.new(near,seam.inputs['Value'])
   grain=nt.nodes.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=260.;grain.inputs['Detail'].default_value=2.;nt.links.new(where.outputs['Position'],grain.inputs['Vector'])
   bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.6;bump.inputs['Distance'].default_value=.004
   nt.links.new(calc('SUBTRACT',calc('MULTIPLY',grain.outputs[0],.12),seam.outputs[0]),bump.inputs['Height']);nt.links.new(bump.outputs[0],cloth.inputs['Normal'])
   both=nt.nodes.new('ShaderNodeMixShader');nt.links.new(where.outputs['Backfacing'],both.inputs[0])
   nt.links.new(cloth.outputs[0],both.inputs[1]);nt.links.new(bs.outputs[0],both.inputs[2]);nt.links.new(both.outputs[0],end.inputs['Surface'])
   o.data.materials.append(liner)
   for f in faces:f.material_index=len(o.data.materials)-1
   print('CABIN headliner on',len(faces),'faces of the roof skin',flush=True)
  if env('CABIN_LAMP',cab.get('lamp',0))>0:
   # The dome lamp: a warm disc under the roof on the car's centre line, a hand behind the
   # visitor's head. The light itself is a lamp the camera does not see, so a milky lens in a
   # chrome ring sits right above it and glows.
   import bmesh
   mid=eye+right*cab['seat']-ahead*env('CABIN_BACK',.12)
   hit,where,_,_,_,_=s.ray_cast(b.context.evaluated_depsgraph_get(),mid,Vector((0,0,1)))
   roof=where.z if hit and where.z-eye.z<.6 else eye.z+.3;wide=env('CABIN_DISC',.09)
   def puck(name,radius,depth,z,**look):
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=40,radius1=radius,radius2=radius,depth=depth)
    me=b.data.meshes.new(name);bm.to_mesh(me);bm.free();ob=b.data.objects.new(name,me);s.collection.objects.link(ob);ob.location=(mid.x,mid.y,z)
    mat=b.data.materials.new(name);mat.use_nodes=True;mat.cycles.emission_sampling='NONE';put=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs
    for k,v in look.items():put[k.replace('_',' ')].default_value=v
    me.materials.append(mat)
   puck('Dome lamp ring',wide/2+.011,.005,roof-.0025,Base_Color=(.62,.62,.62,1.),Metallic=1.,Roughness=.28)
   puck('Dome lamp lens',wide/2,.007,roof-.0065,Base_Color=(.86,.82,.72,1.),Roughness=.4,Emission_Color=(1.,.84,.66,1.),Emission_Strength=env('CABIN_LENS',6.))
   lamp=b.data.lights.new('Dome lamp','AREA');lamp.shape='DISK';lamp.size=wide;lamp.energy=env('CABIN_LAMP',cab['lamp']);lamp.color=(1.,.84,.66)
   lo=b.data.objects.new('Dome lamp',lamp);s.collection.objects.link(lo);lo.location=(mid.x,mid.y,roof-.012)
   print('CABIN dome lamp',lamp.energy,'W at',[round(v,3) for v in lo.location],'roof',round(roof-eye.z,3),'m above the eye',flush=True)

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

if stop.get('weave'):
 # The floor under the visitor has a weave a few millimetres wide. A step away it is finer than
 # a pixel of the picture and would draw rings across the floor, so between the two distances
 # given (metres from the eye) it fades into its own average colour, as cloth does to the eye.
 import numpy as np
 b.context.view_layer.update()
 hit,_,_,_,under,_=s.ray_cast(b.context.evaluated_depsgraph_get(),pos(*stop['eye']),Vector((0,0,-1)))
 cloth=under.data.materials[0] if hit and under.data.materials else None
 t=next((n for n in cloth.node_tree.nodes if n.type=='TEX_IMAGE'),None) if cloth else None
 if t:
  bs=next(n for n in cloth.node_tree.nodes if n.type=='BSDF_PRINCIPLED');nt=cloth.node_tree
  px=np.empty(t.image.size[0]*t.image.size[1]*4,np.float32);t.image.pixels.foreach_get(px);px=px.reshape(-1,4)[:,:3]
  mean=np.where(px>.04045,((px+.055)/1.055)**2.4,px/12.92).mean(0)
  seen=nt.nodes.new('ShaderNodeCameraData');far=nt.nodes.new('ShaderNodeMapRange');far.interpolation_type='SMOOTHSTEP'
  far.inputs['From Min'].default_value,far.inputs['From Max'].default_value=stop['weave'];nt.links.new(seen.outputs['View Distance'],far.inputs['Value'])
  plain=nt.nodes.new('ShaderNodeMix');plain.data_type='RGBA';nt.links.new(far.outputs[0],plain.inputs[0])
  nt.links.new(bs.inputs['Base Color'].links[0].from_socket,plain.inputs[6]);plain.inputs[7].default_value=(mean[0],mean[1],mean[2],1.)
  nt.links.new(plain.outputs[2],bs.inputs['Base Color'])
  print('WEAVE',cloth.name,'fades to',[round(float(v),3) for v in mean],'between',stop['weave'],'m',flush=True)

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

if stop.get('veneer'):
 # Every piece of walnut in the walk shows one small drawing of wood pulled over its whole face, so
 # a counter six metres long is a smear of brown blots. `veneer` gives the width of a sheet of
 # veneer in metres. Every face of the walnut then carries real walnut at its true size:
 # upright on counters and walls, lengthwise on table tops, rails and edges, laid in sheets that
 # mirror each other two by two (book-matched), with a hairline joint between them.
 import numpy as np
 leafed=[]
 for m in b.data.materials:
  if not m.use_nodes or not m.name.startswith('Surface'):continue
  t=next((n for n in m.node_tree.nodes if n.type=='TEX_IMAGE'),None)
  if t is None or tuple(t.image.size)!=(128,512):continue
  px=np.empty(128*512*4,np.float32);t.image.pixels.foreach_get(px);r,gr,bl=px.reshape(-1,4)[:,:3].mean(0)
  if r>1.4*gr and gr>1.2*bl:leafed.append(m)
 b.context.view_layer.update()
 for m in leafed:
  for o in b.data.objects:
   if o.type!='MESH' or m.name not in [k.name for k in o.data.materials if k]:continue
   me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float64);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
   M=np.array(o.matrix_world);co=co@M[:3,:3].T+M[:3,3]
   uv=me.uv_layers.new(name='Veneer');out=np.zeros((len(me.loops),2),np.float32);sheet=stop['veneer']
   for p in me.polygons:
    v=co[list(p.vertices)];lo,hi=v.min(0),v.max(0);d=hi-lo;nz=(M[:3,:3]@np.array(p.normal))[2]
    if abs(nz)<.5:
     side=0 if d[0]>=d[1] else 1
     a,l=(side,2) if d[2]>=.3 else (2,side)
    else:a,l=(1,0) if d[0]>=d[1] else (0,1)
    w=max(d[a],1e-4);k=max(1,round(w/sheet));mark=int(abs(np.sin(((lo+hi)/2)@np.array([12.9898,78.233,37.719])))*43758)%60
    for i,li in enumerate(p.loop_indices):out[li]=((v[i,a]-lo[a])/w*k*min(1.,w/sheet/k)+2*mark,v[i,l]+mark*3.7)
   uv.data.foreach_set('uv',out.ravel())
  g=surface(m);c=g.calc;at=g.nt.nodes.new('ShaderNodeUVMap');at.uv_map='Veneer'
  split=g.nt.nodes.new('ShaderNodeSeparateXYZ');g.put(split,0,at.outputs[0]);U,V=split.outputs[0],split.outputs[1]
  pair=c('FLOOR',c('DIVIDE',U,2.));f=c('PINGPONG',U,1.);x=c('MULTIPLY',f,sheet);seed=c('MULTIPLY',g.chance(pair,3.),83.)
  close=g.span(g.away,3.,8.,1.,0.,True)
  warp=c('SUBTRACT',g.noise(g.join(c('MULTIPLY',x,2.6),c('MULTIPLY',V,.75),seed),1.,2.,.5),.5)
  rings=c('SUBTRACT',g.noise(g.join(c('ADD',c('MULTIPLY',x,30.),c('MULTIPLY',warp,17.)),c('MULTIPLY',V,.7),c('ADD',seed,5.)),1.,3.,.62),.5)
  lines=c('SUBTRACT',g.noise(g.join(c('ADD',c('MULTIPLY',x,150.),c('MULTIPLY',warp,70.)),c('MULTIPLY',V,2.6),c('ADD',seed,11.)),1.,2.,.55),.5)
  pores=g.times(g.span(g.noise(g.join(c('ADD',c('MULTIPLY',x,430.),c('MULTIPLY',warp,150.)),c('MULTIPLY',V,17.),c('ADD',seed,19.)),1.,1.,.5),.60,.72,0.,1.,True),close)
  h=c('ADD',c('MULTIPLY',rings,1.55),c('MULTIPLY',lines,.75))
  colour=g.mixed(g.span(h,-.36,.36,0.,1.),(.031,.0155,.0085),(.150,.079,.041))
  tone=g.times(g.span(g.noise(g.join(c('MULTIPLY',x,4.),c('MULTIPLY',V,2.2),c('ADD',seed,29.)),1.,3.,.5),.32,.68,.84,1.16),g.span(g.chance(c('FLOOR',U),9.),0.,1.,.94,1.06),c('SUBTRACT',1.,c('MULTIPLY',pores,.42)))
  joint=g.times(g.span(c('MULTIPLY',f,sheet),.0006,.0018,1.,0.,True),g.span(g.away,3.,9.,1.,.3,True))
  other=g.times(g.span(c('MULTIPLY',c('SUBTRACT',1.,f),sheet),.0006,.0018,1.,0.,True),g.span(g.away,3.,9.,1.,.3,True))
  tone=g.times(tone,c('SUBTRACT',1.,c('MULTIPLY',c('MAXIMUM',joint,other),.6)))
  g.put(g.bs,'Base Color',g.scaled(colour,tone));g.put(g.bs,'Metallic',0.);g.put(g.bs,'Roughness',g.span(h,-.36,.36,.56,.44));g.put(g.bs,'Specular IOR Level',.38);g.put(g.bs,'Coat Weight',.05);g.put(g.bs,'Coat Roughness',.25)
  g.bump(g.times(c('ADD',c('MULTIPLY',pores,-1.),c('MULTIPLY',lines,.4)),close),.16,.0012)
  g.plain((.085,.046,.025))
  print('VENEER',m.name,'in sheets of',stop['veneer'],'m',flush=True)

if stop.get('roofing'):
 # The roof of Headquarters is one flat grey sheet for the walk. Seen from a step above it, under
 # traced light, that is the first thing to give the picture away. A stop that stands on it can
 # make it a poured concrete deck: cut joints on the grid of the rail posts (`roofing` gives the
 # two bay sizes in metres), each bay poured a shade apart, trowel clouds, dried puddle marks
 # that are a little smoother, dirt along the joints and a fine grain near the visitor's feet.
 bx,bz=stop['roofing'][:2];floor=stop['eye'][1]-1.64
 for o in b.data.objects:
  if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('Finish 767e80'):continue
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
  col=bs.inputs['Base Color'].default_value;pale=env('ROOFING',stop['roofing'][2] if len(stop['roofing'])>2 else 1.25)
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
  rough=calc('ADD',calc('SUBTRACT',calc('SUBTRACT',span(mid,.3,.7,.42,.56),calc('MULTIPLY',walked,wear)),calc('MULTIPLY',mark,.07)),calc('MULTIPLY',dirt,.18))
  nt.links.new(rough,bs.inputs['Roughness'])
  print('PAVING',m.name,'slabs',shade,'apart, dirt',grime,'along 56 strips and',len(rings),'rings, walked stone smoother by',wear,flush=True)

if stop.get('plaza'):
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
 shade,grime,wear=stop['plaza'];size=1.5;line=6./512.
 court=[o for o in b.data.objects if o.type=='MESH' and o.name.startswith('Surface') and 100.<o.dimensions.x<120. and 100.<o.dimensions.y<120. and o.dimensions.z<.01 and abs(o.bound_box[0][2])<.01]
 for m in {sl.material for o in court for sl in o.material_slots if sl.material}:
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

cam=b.data.cameras.new('Look around');obj=b.data.objects.new('View',cam);s.collection.objects.link(obj);s.camera=obj
cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR';cam.clip_start=.05;cam.clip_end=3000
obj.location=pos(*stop['eye']);obj.rotation_euler=(pos(*stop['ahead'])-obj.location).to_track_quat('-Z','Y').to_euler()
if eye_side in ('left','right'):
 # One eye of a headset pair, merged toward the poles. The stop's main picture is the other eye
 # (the headset shows it to the left eye) and it was taken from the middle of the head. Blender
 # stands each eye half the spacing from the middle, so twice 64 mm puts this eye a full 64 mm
 # from the main picture. EYES sets another spacing in metres.
 s.render.use_multiview=True;s.render.views_format='STEREO_3D'
 s.render.views['left'].use=eye_side=='left';s.render.views['right'].use=eye_side=='right'
 cam.stereo.convergence_mode='PARALLEL';cam.stereo.interocular_distance=env('EYES',.128)
 cam.stereo.use_spherical_stereo=True;cam.stereo.use_pole_merge=True
 cam.stereo.pole_merge_angle_from=math.radians(60);cam.stereo.pole_merge_angle_to=math.radians(80)
 s.render.image_settings.views_format='INDIVIDUAL'

def grade(view,look,exposure):
 s.view_settings.view_transform=view
 try:s.view_settings.look=look
 except TypeError:s.view_settings.look='None'
 s.view_settings.exposure=exposure
out=base+'/render/'+name+'-pano'+('' if eye_side=='mono' else '-'+eye_side)
if piece:
 s.render.use_border=True;s.render.use_crop_to_border=True;out+='-piece'
 s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=piece
started=time.time()
# GRADES lists looks to save, as tag|view|look|stops separated by commas. The first has no tag.
grades=[x.split('|') for x in os.getenv('GRADES','|Khronos PBR Neutral|None|0').split(',')]
quality=int(env('QUALITY',90))
if eye_side=='mono':
 b.ops.render.render(write_still=False)
 img=b.data.images['Render Result']
 s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='16'
 img.save_render(out+'.exr',scene=s)
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=quality
 for tag,view,look,stops in grades:
  grade(view,look,stop['exposure']+float(stops)+env('EXPOSURE',0))
  img.save_render(out+(('-'+tag) if tag else '')+'.jpg',scene=s)
  print('SAVED',out+(('-'+tag) if tag else '')+'.jpg',flush=True)
else:
 # One eye: Blender writes the picture itself and adds _L or _R to the name. Only the first look applies.
 tag,view,look,stops=grades[0]
 grade(view,look,stop['exposure']+float(stops)+env('EXPOSURE',0))
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=quality
 s.render.filepath=out+'.jpg'
 b.ops.render.render(write_still=True)
 for f in os.listdir(base+'/render'):
  if f.startswith(os.path.basename(out)+'_') and f.endswith('.jpg'):os.replace(base+'/render/'+f,out+'.jpg')
 print('SAVED',out+'.jpg',flush=True)
print('RENDERED',name,eye_side,W,spp,round(time.time()-started),'s',flush=True)
