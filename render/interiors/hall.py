"""The ground floor of a training hall. X -24..24, Y 33.2 (Commons) .. 52.8 (rear), Z 0..7.2.
Left half: a four-bay shop. Right half: reception, waiting, classroom, offices and restrooms.
build('a') puts the classroom against the shop, build('b') puts reception there."""
from kit import *
import props as P,engine
Y0,Y1,TOP=33.2,52.66,7.16
def wallX(x,y0,y1,z0,z1,left,right,holes=(),t=.2,stripe=None):
    """A wall across X, with holes (y0,y1,z0,z1). left and right name the paint on each face."""
    ys=sorted({y0,y1,*[h[0] for h in holes],*[h[1] for h in holes]})
    for a,b in zip(ys,ys[1:]):
        cuts=sorted((h[2],h[3]) for h in holes if h[0]<=a+1e-6 and h[1]>=b-1e-6);z=z0
        for c0,c1 in cuts+[(z1,z1)]:
            if c0>z+1e-4:
                for face,x0,x1 in ((left,x-t/2,x),(right,x,x+t/2)):
                    if stripe and face=='navy':
                        for q0,q1,m in ((z,min(c0,stripe[0]),face),(max(z,stripe[0]),min(c0,stripe[1]),'white'),(max(z,stripe[1]),c0,face)):
                            if q1>q0+1e-4:box(x0,x1,a,b,q0,q1,m)
                    else:box(x0,x1,a,b,z,c0,face)
            z=max(z,c1)
def wallY(y,x0,x1,z0,z1,front,back,holes=(),t=.2,stripe=None):
    xs=sorted({x0,x1,*[h[0] for h in holes],*[h[1] for h in holes]})
    for a,b in zip(xs,xs[1:]):
        cuts=sorted((h[2],h[3]) for h in holes if h[0]<=a+1e-6 and h[1]>=b-1e-6);z=z0
        for c0,c1 in cuts+[(z1,z1)]:
            if c0>z+1e-4:
                for face,q0,q1 in ((front,y-t/2,y),(back,y,y+t/2)):
                    if stripe and face=='navy':
                        for r0,r1,m in ((z,min(c0,stripe[0]),face),(max(z,stripe[0]),min(c0,stripe[1]),'white'),(max(z,stripe[1]),c0,face)):
                            if r1>r0+1e-4:box(a,b,q0,q1,r0,r1,m)
                    else:box(a,b,q0,q1,z,c0,face)
            z=max(z,c1)
def door(axis,at,c,w=1.0,h=2.25,glass=1,side=1,frame='black',swing=1):
    """A black steel door in its frame. axis 'x': the wall runs across X at x=at, c is the middle along Y."""
    f=.07
    def b(u0,u1,v0,v1,z0,z1,m,bev=.004,kind='prop'):
        return box(at+v0,at+v1,c+u0,c+u1,z0,z1,m,kind,bev) if axis=='x' else box(c+u0,c+u1,at+v0,at+v1,z0,z1,m,kind,bev)
    for s in (-1,1):b(s*(w/2)-(f if s>0 else 0),s*(w/2)+(0 if s>0 else f),-.12,.12,0,h,frame)
    b(-w/2,w/2,-.12,.12,h-f,h,frame);W=w-2*f-.008;had=set(bpy.context.scene.collection.objects)
    if glass:
        g=.15;b(-W/2,-W/2+g,-.022,.022,.012,h-f-.004,frame);b(W/2-g,W/2,-.022,.022,.012,h-f-.004,frame);b(-W/2+g,W/2-g,-.022,.022,h-f-.17,h-f-.004,frame);b(-W/2+g,W/2-g,-.022,.022,.012,.95 if glass==1 else .24,frame)
        b(-W/2+g,W/2-g,-.004,.004,.95 if glass==1 else .24,h-f-.17,'glass',0)
    else:b(-W/2,W/2,-.022,.022,.012,h-f-.004,frame)
    for s in (-1,1):b(-W/2+.03,W/2-.03,s*.025-.002,s*.025+.002,.03,.26,'brushed',0) if glass!=2 else None
    for s in (-1,1):
        u=side*(W/2-.075);q=s*.055
        if glass==2:
            p=[(u,.02*s,.8),(u,q,.84),(u,q,1.42),(u,.02*s,1.46)];tube([(at+v,c+uu,z) if axis=='x' else (c+uu,at+v,z) for uu,v,z in p],.012,'brass',10)
        else:
            p=[(u,.02*s,1.03),(u,q,1.03),(u-side*.12,q,1.03)];tube([(at+v,c+uu,z) if axis=='x' else (c+uu,at+v,z) for uu,v,z in p],.011,'chrome',10)
            b(u-.03,u+.03,min(s*.022,s*.032),max(s*.022,s*.032),.92,1.12,'chrome',.003)
    if LOW:
        # In the walk every door stands open, so a visitor can go through.
        hu,hv=c-side*W/2,at+swing*.05;H=Vector((hv,hu,0) if axis=='x' else (hu,hv,0));turn=(1 if axis=='y' else -1)*side*swing*math.radians(86);bpy.context.view_layer.update()
        for o in bpy.context.scene.collection.objects:
            if o not in had:o.matrix_world=Matrix.Translation(H)@Matrix.Rotation(turn,4,'Z')@Matrix.Translation(-H)@o.matrix_world
def glazing(axis,at,u0,u1,z0,z1,n,mid=(),t=.06):
    """Glass in black frames along Y (axis x) or X (axis y)."""
    def b(a0,a1,v0,v1,q0,q1,m,bev=.003):return box(at+v0,at+v1,a0,a1,q0,q1,m,'prop',bev) if axis=='x' else box(a0,a1,at+v0,at+v1,q0,q1,m,'prop',bev)
    for i in range(n+1):u=u0+(u1-u0)*i/n;e=.05 if i in (0,n) else .025;b(max(u0,u-e),min(u1,u+e),-t,t,z0,z1,'black')
    for z in (z0+.03,z1-.03,*mid):b(u0,u1,-t*.96,t*.96,z-.03,z+.03,'black')
    b(u0,u1,-.005,.005,z0,z1,'glass',0)
def sign(s,at,rot,size=.11,m='letter'):text(s,size,m,at,rot,f=P_SANS,depth=.012,space=1.12)
P_SANS='/usr/share/fonts/opentype/inter/InterDisplay-Light.otf'
def lettering(x,y,z,k=1.,rot=(pi/2,0,-pi/2),red=True):
    """CHAMPION over a red rule over UNIVERSITY. Lettering only."""
    d=Matrix.Rotation(rot[2],3,'Z')@Vector((0,-.02,0))
    text('CHAMPION',1.62*k,'letter',(x+d.x,y+d.y,z),rot,SERIF,.05,1.08)
    c=Matrix.Rotation(rot[2],3,'Z')
    if red:
        o=bx(0,0,0,6.6*k,.05,.055*k,'letterRed',.004);o.location=(x+d.x,y+d.y,z-.80*k);o.rotation_euler=(0,0,rot[2])
    text('UNIVERSITY',.62*k,'letter',(x+d.x,y+d.y,z-1.27*k),rot,P_SANS,.05,1.42)
def lift(x,y=40.5):
    """A flush lift let into the slab: two red runways in a steel frame. The runways themselves move
    in the walk, so they carry the tag 'lift'."""
    for a in (box(x-1.32,x+1.32,y-2.75,y+2.75,-.03,.006,'black','arch'),):pass
    box(x-.40,x+.40,y-2.62,y+2.62,.006,.012,'deck','arch')
    for k in range(-2,3):box(x-.40,x+.40,y+k*1.05-.006,y+k*1.05+.006,.0121,.0135,'black','arch')
    for s in (-1,1):
        for k in (-1,1):cyl(x+s*1.24,y+k*2.66,.009,.03,.012,'brushed',14)
    state['tag']='lift'
    for s in (-1,1):runway(x+s*.80,y)
def runway(x,y):
    o=[bx(x,y,.040,.62,4.7,.055,'runway',.006),bx(x,y-2.52,.024,.62,.36,.030,'runway',.004,(-.075,0,0)),bx(x,y+2.52,.024,.62,.36,.030,'runway',.004,(.075,0,0))]
    for s in (-1,1):o.append(bx(x+s*.30,y,.075,.02,4.68,.028,'runway',.005))
    for k in range(18):o.append(bx(x,y-2.2+k*.26,.0685,.50,.030,.006,'rubber',0))
    for q in o:q['tag']='lift'
def ceiling(x0,x1):
    """Black joists under a ribbed steel deck."""
    bm=bmesh.new();n=int((Y1-Y0)/.15);prof=[]
    for i in range(n):y=Y0+i*.15;prof+=[(y,TOP),(y+.045,TOP),(y+.06,TOP-.045),(y+.135,TOP-.045)]
    prof.append((Y0+n*.15,TOP));a=[bm.verts.new((x0,y,z)) for y,z in prof];b=[bm.verts.new((x1,y,z)) for y,z in prof]
    for i in range(len(prof)-1):bm.faces.new((a[i],a[i+1],b[i+1],b[i]))
    bm.normal_update();emit(bm,'deck','deck','arch');box(x0,x1,Y0,Y1,TOP+.02,TOP+.05,'black')
def joist(y0,y1,x,z=TOP-.06,h=.52,m='steel'):
    for q in (z-.035,z-h+.035):bx(x,(y0+y1)/2,q,.13,y1-y0,.07,m,0)
    n=round((y1-y0)/.62)
    for i in range(n):
        a,b=y0+(y1-y0)*i/n,y0+(y1-y0)*(i+1)/n;p=(x,a,z-.06 if i%2 else z-h+.06);q=(x,b,z-h+.06 if i%2 else z-.06);tube([p,q],.016,m,5)
def highbay():
    bx(0,0,0,1.28,.40,.07,'white1',.006);bx(0,0,-.038,1.20,.33,.008,'led',0)
    for s in (-1,1):tube([(s*.5,0,.03),(s*.5,0,.62)],.004,'black',4)
def sectional(x,w=4.9,h=4.75):
    """Shut overhead door on the Commons side, seen from inside: white panels, one row of windows."""
    y=Y0+.44;n=7;p=h/n
    for k in range(n):
        z=p*k
        if k in (2,3):
            for q in range(5):u=x-w/2+w*(q)/5;box(u,u+.06,y-.03,y+.03,z,z+p-.008,'doorWhite','prop',.004);box(u+w/5-.06,u+w/5,y-.03,y+.03,z,z+p-.008,'doorWhite','prop',.004)
            for a,b in ((0,.10),(p-.108,p-.008)):box(x-w/2,x+w/2,y-.03,y+.03,z+a,z+b,'doorWhite','prop',.004)
            box(x-w/2,x+w/2,y-.004,y+.004,z+.1,z+p-.1,'glass','prop')
        else:
            box(x-w/2,x+w/2,y-.03,y+.03,z,z+p-.008,'doorWhite','prop',.006)
            for q in range(1,4):box(x-w/2+.02,x+w/2-.02,y+.028,y+.036,z+p*q/4-.004,z+p*q/4+.004,'doorWhite','prop',.002)
        for q in (-w/2+.15,-w/6,w/6,w/2-.15):bx(x+q,y+.04,z+p-.004,.09,.016,.13,'brushed',.003)
    bx(x,y+.05,p*.5+.2,.30,.03,.05,'black',.006)
def track(x,w=4.9,h=4.75):
    y=Y0+.44
    for s in (-1,1):
        bx(x+s*(w/2+.06),y+.06,h/2+.1,.07,.09,h+.2,'brushed',.004);tube([(x+s*(w/2+.06),y+.06,h+.2),(x+s*(w/2+.06),y+.14,h+.5),(x+s*(w/2+.06),y+.42,h+.66),(x+s*(w/2+.06),y+4.6,h+.68)],.032,'brushed',6)
    cyl(x,y+.22,h+.42,.028,w+.2,'brushed',12,(0,pi/2,0))
    for s in (-1,1):cyl(x+s*.5,y+.22,h+.42,.075,.9,'darkSteel',22,(0,pi/2,0));cyl(x+s*(w/2-.02),y+.22,h+.42,.13,.05,'brushed',22,(0,pi/2,0))
def windows(x0,x1,n,z0=3.98,z1=6.62):
    glazing('y',Y1+.06,x0,x1,z0,z1,n,mid=(z0+(z1-z0)*.5,),t=.05)
def shop(v):
    zone('shop');S=(3.30,3.86)
    box(-23.8,.0,Y0,Y1,-.10,0,'floor')
    for x in (-18,-12,-6):box(x-.004,x+.004,Y0,Y1,0,.0008,'black','arch')
    for y in (38,43,48):box(-23.8,-.1,y-.004,y+.004,0,.0008,'black','arch')
    holes=[(-24+6*j+.55,-18+6*j-.55,3.98,6.62) for j in range(4)]
    wallY(Y1+.1,-23.8,0,0,TOP,'navy','grey',holes,stripe=S)
    for a,b,*_ in holes:windows(a,b,3)
    wallX(-23.72,Y0,Y1,0,TOP,'grey','navy',stripe=S)
    # The Commons side: piers, a lintel and four overhead doors. The first stands open.
    for j in range(5):
        x=-24+6*j;x0,x1=max(-23.8,x-.5),min(0,x+.5);box(x0,x1,Y0,Y0+.40,0,TOP,'navy');box(x0,x1,Y0+.399,Y0+.405,*S,'white')
    for j in range(4):x=-21+6*j;box(x-2.5,x+2.5,Y0,Y0+.40,4.80,TOP,'navy');track(x)
    # Pilasters on the long walls carry the joists.
    for x in (-18,-12,-6):
        box(x-.22,x+.22,Y1-.24,Y1,0,TOP-.6,'navy');box(x-.221,x+.221,Y1-.246,Y1-.238,*S,'white');box(x-.225,x-.215,Y1-.245,Y1,*S,'white');box(x+.215,x+.225,Y1-.245,Y1,*S,'white')
    ceiling(-23.8,0)
    for x in (-21,-18,-15,-12,-9,-6,-3):joist(Y0+.2,Y1-.1,x,h=.55)
    for y in (39.6,46.2):bx(-11.9,y,TOP-.80,23.7,.18,.30,'steel',.004)
    H=Group(highbay)
    for x in (-19.5,-13.5,-7.5,-2.3):
        for y in (36.4,41.0,45.6,50.0):H.put(x,y,6.0)
    for z,r,m in ((5.62,.035,'brushed'),(5.44,.022,'red')):tube([(-23.6,Y1-.16,z),(-.15,Y1-.16,z)],r,m,8)
    # Benches along the rear wall, a reel, a service cart and a chest by the end wall.
    B=Group(lambda:P.bench(7.2));B.put(-19.2,Y1-.36);B.put(-8.6,Y1-.36)
    R=Group(P.reel);R.put(-13.9,Y1-.26,2.35);R.put(-3.9,Y1-.26,2.35)
    C=Group(P.machine);C.put(-13.0,Y1-.75,a=.15);C.put(-14.4,Y1-.7,a=-.1)
    T=Group(P.chest);T.put(-.55,35.15,a=-pi/2);T.put(-.52,51.6,a=-pi/2);T.put(-23.15,36.6,a=pi/2);T.put(-23.15,48.4,a=pi/2)
    for y in (39.0,50.6):bx(-.13,y,1.25,.05,.10,.16,'brushed',.006);bx(-23.6,y,1.25,.05,.10,.16,'brushed',.006)
    lettering(-.13,42.2,5.75)
    zone('lift')
    for j in range(4):lift(-21+6*j)
    zone('shop')
def cross(v):
    """The wall between the shop and the rooms: two doors and a wide band of glass."""
    zone('shop');S=(3.30,3.86);g=(36.1,43.9) if v=='a' else (36.9,43.9)
    rim='plaster' if v=='a' else 'navy'
    wallX(.0,Y0,Y1,0,TOP,'navy',rim,[(45.45,46.55,0,2.75),(49.1,50.2,0,2.75),(g[0],g[1],0,2.95)],stripe=S)
    glazing('x',0,g[0],g[1],0,2.95,5 if v=='a' else 4)
    for y in (46.0,49.65):door('x',0,y,1.1,2.75,1,-1)
def rear(v):
    """Rooms along the rear wall under a mezzanine, and the corridor in front of them."""
    H=3.05;X=[.1,4.9,9.1,12.9,16.7,19.3,23.72]
    zone('corridor');box(0,23.8,44.9,47.1,-.10,0,'floor')
    names=[None,'OFFICE','RESTROOM','RESTROOM','RESTROOM','OFFICE'];D=[(a+b)/2 for a,b in zip(X,X[1:])]
    wallY(47.2,.1,23.8,0,H,'walnutV','plaster',[(d-.52,d+.52,0,2.4) for d in D[1:]])
    for i,d in enumerate(D):
        if not i:continue
        door('y',47.2,d,1.04,2.4,1 if names[i]=='OFFICE' else 0,1 if i%2 else -1)
        sign(names[i],(d+.86,47.085,1.62),(pi/2,0,0),.075);bx(d+.86,47.094,1.62,.56,.012,.20,'black',.003)
    sign('SHOP',(.112,46.9,1.75),(pi/2,0,pi/2),.10)
    for y,x0,x1 in ((46.05,.6,23.2),):bx((x0+x1)/2,y,3.02,x1-x0,.06,.02,'warm',0)
    box(.1,23.72,44.9,47.1,3.05,3.12,'plaster')
    # Floors, walls, ceiling and lights of each room.
    kinds=['parts','office','rest','rest','rest','office']
    for i,(a,b) in enumerate(zip(X,X[1:])):
        zone('r%d'%i);rest=kinds[i]=='rest'
        box(a-.1,b+.1,47.3,Y1,-.10,0,'slate' if rest else 'floor' if i==0 else 'carpet');box(a,b,47.3,Y1,H,H+.07,'plaster')
        wallY(Y1+.1,a,b,0,H,'tileNavy' if rest else 'navy','grey')
        if i:wallX(a,47.3,Y1,0,H,'tile' if kinds[i-1]=='rest' else 'plaster','tile' if rest else 'plaster')
        if i==5:wallX(23.72,47.3,Y1,0,H,'plaster','grey')
        if i==0:wallX(.12,47.3,Y1,0,H,'plaster','plaster',[(49.1,50.2,0,2.75)],t=.02)
        c=(a+b)/2
        if rest:
            bx(c,49.3,H-.01,b-a-.6,.16,.02,'led',0);bx(c,51.4,H-.01,b-a-.6,.05,.02,'warm',0)
        else:
            for y in (49.0,51.0):bx(c,y,H-.012,1.8,.30,.025,'led',.002)
    # Rooms
    zone('r1');c=D[1];Group(P.desk).put(c,50.1,a=pi);t=Group(P.task);t.put(c,51.2,a=0);ch=Group(lambda:P.lounge('cognac',.72));ch.put(c-.65,48.45,a=pi+.25);ch.put(c+.75,48.5,a=pi-.25)
    sh=Group(P.shelf);sh.put(c,Y1-.18);pl=Group(lambda:P.plant(1.3,4));pl.put(X[2]-.5,51.9)
    zone('r5');c=D[5];Group(P.desk).put(c,50.1,a=pi);t.put(c,51.2);ch.put(c-.65,48.45,a=pi+.25);ch.put(c+.75,48.5,a=pi-.25);sh.put(c,Y1-.18);pl.put(19.75,51.9)
    zone('r0');sh.put(1.35,Y1-.18);sh.put(3.4,Y1-.18);Group(P.desk).put(3.0,50.2,a=pi/2);t.put(4.05,50.2,a=-pi/2);P_=Group(lambda:P.chest(1.0,.95,.5,1,6));P_.put(1.0,47.65,a=pi)
    wc=Group(P.toilet)
    for i in (2,3):
        zone('r%d'%i);a,b=X[i],X[i+1];s=1 if i==2 else -1;Group(lambda:P.basin(2.0,2)).put(a+.38 if s>0 else b-.38,48.75,a=pi/2 if s>0 else -pi/2)
        for k in range(3):
            x=(b-.72-k*1.12) if s>0 else (a+.72+k*1.12);wc.put(x,Y1-.42);cyl(x+.42,Y1-.34,.72,.06,.11,'paper',18,(pi/2,0,0))
        for k in range(4):
            x=(b-.16-k*1.12) if s>0 else (a+.16+k*1.12);bx(x,51.85,1.17,.03,1.55,1.94,'walnut',.004,grain='z')
            if k<3:x-=s*.56;bx(x+s*.0,51.07,1.17,.80,.03,1.94,'walnut',.004,grain='z');bx(x-s*.32,51.045,1.05,.05,.03,.12,'brass',.004)
        for k in range(4):
            x=(b-.16-k*1.12) if s>0 else (a+.16+k*1.12);bx(x,51.08,.10,.05,.05,.2,'brass',.004)
        bx((b-1.84) if s>0 else (a+1.84),51.07,2.16,3.5,.035,.05,'black',.004)
        bx(b-.06 if s>0 else a+.06,48.6,1.15,.10,.28,.36,'brushed',.012);cyl(b-.3 if s>0 else a+.3,48.1,.33,.15,.66,'brushed',24)
    zone('r4');Group(lambda:P.basin(1.1,1)).put(X[4]+.38,48.9,a=pi/2);wc.put(18.35,Y1-.42)
    tube([(19.2,51.9,.85),(19.12,51.9,.85),(19.12,50.7,.85),(19.2,50.7,.85)],.017,'chrome',10);tube([(17.9,52.6,.85),(17.9,52.5,.85),(18.9,52.5,.85),(18.9,52.6,.85)],.017,'chrome',10)
    # The mezzanine edge: a red band and a red mesh rail, over the corridor.
    zone('lobby');box(.1,23.72,44.72,Y1,3.13,3.42,'boards');bx(11.9,44.70,3.29,23.6,.05,.42,'redRail',.004);bx(11.9,44.70,4.50,23.6,.07,.06,'redRail',.01);bx(11.9,44.70,3.58,23.6,.04,.04,'redRail',.004)
    for i in range(14):bx(.2+23.4*i/13,44.70,4.0,.05,.05,1.0,'redRail',.004)
    mesh_panel(.2,23.6,44.70,3.62,4.46)
    holes=[(6*j+.55,6*j+5.45,3.98,6.62) for j in range(4)];wallY(Y1+.1,.1,23.8,3.42,TOP,'navy','grey',holes)
    for a,b,*_ in holes:windows(a,b,3)
def mesh_panel(x0,x1,y,z0,z1,s=.075):
    bm=bmesh.new()
    def bar(a,b,w=.0035):
        for p,q in (((0,-w),(0,w)),((-w,0),(w,0))) if 0 else (((-w,0),(w,0)),):pass
    n=int((x1-x0)/s);k=int((z1-z0)/s);w=.0032
    def q(a0,a1,c0,c1):
        v=[bm.verts.new((a,y,c)) for a,c in ((a0,c0),(a1,c0),(a1,c1),(a0,c1))];bm.faces.new(v)
    for i in range(n+1):x=x0+(x1-x0)*i/n;q(x-w,x+w,z0,z1)
    for i in range(k+1):z=z0+(z1-z0)*i/k;q(x0,x1,z-w,z+w)
    bm.normal_update();emit(bm,'mesh','redRail')
M['walnutV']=dict(M['walnut'])
def front(v):
    """Storefront on the Commons side, the classroom and the tall lobby with the engine."""
    cx=(.1,8.9) if v=='a' else (14.9,23.72);lx=(9.1,23.72) if v=='a' else (.1,14.7);z=3.05
    zone('class');a,b=cx
    box(a-.1,b+.1,Y0,44.9,-.10,0,'floor');box(a,b,Y0,44.7,z,z+.07,'plaster');box(a,b,Y0+.2,44.72,z+.08,z+.37,'boards')
    wallY(44.8,a,b,0,z,'plaster','plaster')
    if v=='a':wallX(9.0,Y0,44.9,0,z+.37,'plaster','navy',[(35.2,36.3,0,2.4)]);door('x',9.0,35.75,1.1,2.4,2,1)
    else:wallX(14.8,Y0,44.9,0,z+.37,'navy','plaster',[(35.2,36.3,0,2.4)]);door('x',14.8,35.75,1.1,2.4,2,1);wallX(23.72,Y0,44.9,0,TOP,'plaster','grey')
    tv(b-a,a,b,v)
    tb=Group(P.table);c=Group(P.chair)
    for r in range(4):
        for k in range(2):
            y=35.6+r*2.25;x=a+2.35+k*3.0+(0 if v=='a' else .9)
            tb.put(x,y+.0,a=pi/2)
            for d in (-.42,.42):c.put(x-.55,y+d,a=pi/2+.05*(r-k));c.put(x+.55 if 0 else x-.55,y+d,a=pi/2) if 0 else None
            for d in (-.42,.42):c.put(x+.58,y+d,a=-pi/2+.06*(k-r))
    for x in (a+2.2,a+4.4,a+6.6):bx(x,39.4,z-.012,.16,8.6,.025,'led',.002)
    bx((a+b)/2,44.62,1.02,1.8,.02,.9,'white1',.004)
    # Storefront: black frames. In front of the classroom it stops at the ceiling.
    zone('lobby');E=Y0+.12
    for x in (0,6,12,18,24):box(max(0,x-.3),min(23.8,x+.3),Y0-.1,Y0+.40,0,TOP,'navy')
    for j in range(4):
        x0,x1=6*j+.3,6*j+5.7;mid=(x0+x1)/2;ent=(j==2 if v=='a' else j==1)
        if ent:
            glazing('y',E,x0,x1,2.62,5.0,3,(3.42,))
            glazing('y',E,x0,mid-1.05,0,2.62,1);glazing('y',E,mid+1.05,x1,0,2.62,1)
            for s in (-1,1):door('y',E,mid+s*.525,1.05,2.6,2,-s)
        else:glazing('y',E,x0,x1,0,5.0,4,(1.0,2.62,3.42) if 0 else (3.24,))
        box(x0,x1,Y0-.1,Y0+.40,5.0,TOP,'navy')
    a,b=lx;box(a-.1,b+.1,Y0,44.9,-.099,0.0,'floor');ceiling(0,23.8)
    if v=='a':wallX(23.72,Y0,47.1,0,TOP,'navy','grey')
    else:
        zone('corridor');wallX(23.72,44.9,47.1,0,3.05,'navy','grey');zone('lobby')
    for x in (3,6,9,12,15,18,21):joist(Y0+.2,Y1-.1,x,h=.5)
    c0=(a+b)/2
    # Hanging lamps over the seats, long warm lines, and spots on the engine.
    pd=Group(lambda:P.pendant(3.7,.2))
    # Reception: walnut, brass foot rail, a light line under it.
    if v=='a':desk_(12.2,41.7,0);ex,ey=18.6,39.0;seats=((21.6,37.0,-pi/2),)
    else:desk_(5.6,41.2,0);ex,ey=9.6,38.6;seats=()
    eng=engine.exploded(top=3.35,x=ex,y=ey,z=4.36,spread=.98,k=.82)
    for o in eng:o['zone']='lobby'
    cyl(ex,ey,.02,1.75,.04,'slate',64,bev=.01);lathe([(1.76,0),(1.79,0),(1.79,.03),(1.76,.03)],'brass',(ex,ey,.0),n=64);lathe([(1.79,.004),(1.80,.004),(1.80,.012),(1.79,.012)],'warm',(ex,ey,.0),n=64)
    for q in range(6):t=q*pi/3+.3;cyl(ex+1.35*math.cos(t),ey+1.35*math.sin(t),.045,.05,.02,'led',18)
    so=Group(lambda:P.lounge('leather',2.15));ar=Group(lambda:P.lounge('leather',.86));rt=Group(lambda:P.round_table(.45,.40));st=Group(lambda:P.round_table(.24,.52,'slate'));p1=Group(lambda:P.plant(1.9,1));p2=Group(lambda:P.plant(1.6,2))
    if v=='a':wx,wy=21.4,36.3;W=[(so,22.95,36.4,-pi/2),(ar,21.2,34.6,pi+.2),(ar,21.2,38.3,-.2),(rt,21.3,36.4,0),(st,23.0,34.6,0),(so,22.95,41.4,-pi/2),(st,23.0,39.6,0),(p1,23.2,43.9,0),(p2,9.65,44.0,0),(p2,9.6,33.95,0)]
    else:wx,wy=12.9,42.2;W=[(so,14.05,42.1,-pi/2),(ar,12.2,43.8,-.15),(ar,12.2,40.5,pi+.2),(rt,12.45,42.15,0),(st,14.2,43.9,0),(so,14.05,38.2,-pi/2),(st,14.15,40.2,0),(p1,14.2,34.0,0),(p2,.65,34.1,0),(p2,.6,44.3,0)]
    for g,x,y,r in W:g.put(x,y,0,r)
    if v=='a':
        box(20.0,23.4,34.9,43.0,.0,.012,'rug','arch')
        for y in (35.4,37.4,40.4,42.4):pd.put(22.4,y,TOP-.6)
        coffee(17.2,46.62)if 0 else None
    else:
        box(11.4,14.5,37.0,44.2,.0,.012,'rug','arch')
        for y in (37.4,39.2,41.4,43.2):pd.put(13.3,y,TOP-.6)
    for s in (-1.1,0,1.1):pd.put((12.2 if v=='a' else 5.6)+s,41.5,TOP-.9)
    # Brand lettering over the mezzanine rail and a wall light line on the end wall.
    if v=='a':lettering(23.6,40.0,5.75,.62)
    else:lettering(.115,39.5,5.6,.62,(pi/2,0,pi/2))
def tv(w,a,b,v):
    x=(b-.03) if v=='a' else (b-.13)
    for o in (bx(x,41.0 if v=='a' else 39.4,1.72,.05,2.5,1.42,'black',.008),bx(x-.0275,41.0 if v=='a' else 39.4,1.725,.003,2.46,1.37,'screen',0)):pass
def desk_(x,y,a):
    """Reception counter, 4 m long, facing the entrance."""
    L=4.2;box(x-L/2,x+L/2,y-.42,y-.36,.16,1.08,'walnut','prop',.004);bx(x,y-.18,1.105,L+.06,.56,.05,'walnut',.006)
    for k in (-1,0,1):bx(x+k*L/3 if k else x-L/6,y-.4215,.62,.006,.004,.92,'black',0) if k!=1 else bx(x+L/6,y-.4215,.62,.006,.004,.92,'black',0)
    for s in (-1,1):box(x+s*L/2-(.06 if s>0 else 0),x+s*L/2+(0 if s>0 else .06),y-.36,y+.55,.16,1.08,'walnut','prop',.004)
    bx(x,y+.12,.74,L-.12,.72,.03,'walnut',.004);bx(x,y-.33,.08,L-.16,.10,.15,'black',.002);bx(x,y-.385,.150,L-.10,.03,.012,'warm',0)
    tube([(x-L/2+.12,y-.38,.20),(x-L/2+.12,y-.56,.20),(x+L/2-.12,y-.56,.20),(x+L/2-.12,y-.38,.20)],.020,'brass',14)
    for k in (-.7,.7):tube([(x+k,y-.38,.20),(x+k,y-.56,.20)],.012,'brass',10)
    for k in (-1.0,1.0):
        bx(x+k,y-.10,1.138,.20,.16,.012,'white1',.004);bx(x+k,y-.07,1.23,.10,.03,.18,'white1',.008,(.2,0,0));bx(x+k,y-.10,1.37,.30,.016,.22,'white1',.006,(-.45,0,0));bx(x+k,y-.1095,1.366,.275,.002,.195,'screen',0,(-.45,0,0))
        bx(x+k*.95,y+.20,1.02,.56,.028,.34,'black',.006);cyl(x+k*.95,y+.24,.86,.02,.22,'black',12);cyl(x+k*.95,y+.24,.76,.11,.012,'black',24)
    lathe([(0,0),(.045,0),(.05,.01),(.045,.03),(.01,.045),(.008,.06),(0,.062)],'brass',(x+.35,y-.12,1.13),n=28);bx(x-.45,y-.12,1.142,.30,.21,.018,'red',.004,(0,0,.12))
    t=Group(P.task)
    for k in (-1.0,1.0):t.put(x+k,y+.75,a=0)
def build(v='a'):
    shop(v);cross(v);rear(v);front(v)
    if __import__('os').getenv('DOORS','1')=='1':
        zone('door')
        for x in (-15,-9,-3):sectional(x)
    lights(v)
    # Preview light only: a sky, and paving outside.
    zone('out');box(-40,40,5,Y0-.1,-.12,-.02,'grey')

def lights(v):
    """Washes that have no visible lamp body. Warm on the walls, neutral on the work."""
    W=(1,.80,.58);N=(1,.93,.84)
    lamp('AREA',(-1.7,42.2,6.5),(-.1,42.2,4.6),150,(8.5,.25),N)
    for y in (37.5,43,48.5):lamp('AREA',(-12,y,5.7),(-12,y,0),330,(20,3),N)
    for x in (-21,-15,-9,-3):lamp('AREA',(x,Y1-1.6,3.7),(x,Y1-.3,1.6),45,(5.2,.2),N)
    lamp('AREA',(-12,43,2.2),(-12,43,7),1000,(20,15),(1,.95,.9))
    b0=(18.6,39.0) if v=='a' else (9.6,38.6)
    for dx,dy,e in ((-3.2,-3.0,420),(3.0,-2.6,300),(.4,3.6,240)):lamp('SPOT',(b0[0]+dx,b0[1]+dy,6.5),(b0[0],b0[1],4.2),e*(2.6 if LOW else 1.1),.25,N if e>300 else W,62,.7,True)
    for a in (-1.9,1.9):lamp('AREA',(b0[0]+a,b0[1]-1.6,.3),(b0[0],b0[1],4.4),110,(.8,.8),W,gloss=True)
    if v=='a':
        lamp('AREA',(22.1,40.0,6.7),(23.7,40,4.6),90,(7,.2),W);lamp('AREA',(16.5,38,2.4),(16.5,38,7),520,(12,8),W);lamp('AREA',(12.2,39.7,3.6),(12.2,41.3,.7),110,(4,.2),W)
        for y in (35.4,37.4,40.4,42.4):lamp('POINT',(22.4,y,2.95),(0,0,0),70,.12,W)
        for x in (10,12.5,15,17.5,20,22.5):lamp('SPOT',(x,46.6,3.0),(x,47.1,.6),80,.05,W,90,.8)
    else:
        lamp('AREA',(1.7,39.5,6.7),(.1,39.5,4.5),100,(7,.2),W);lamp('AREA',(7.4,38,2.4),(7.4,38,7),520,(12,8),W);lamp('AREA',(5.6,39.2,3.6),(5.6,40.8,.7),110,(4,.2),W)
        for y in (37.4,39.2,41.4,43.2):lamp('POINT',(13.3,y,2.95),(0,0,0),70,.12,W)
        for x in (1.5,4,6.5,9,11.5,14):lamp('SPOT',(x,46.6,3.0),(x,47.1,.6),80,.05,W,90,.8)
    for k in (-1.1,0,1.1):lamp('POINT',((12.2 if v=='a' else 5.6)+k,41.5,2.62),(0,0,0),16,.1,W)
    for x in range(1,24,3):lamp('AREA',(x,49.5,4.0),(x,49.5,7),16,(2,4),W)
    lamp('AREA',(6.6,51.6,2.9),(6.9,52.6,1.3),14,(2.6,.15),W);lamp('AREA',(21.5,51.6,2.9),(21.5,52.6,1.3),14,(2.6,.15),W);lamp('AREA',(2.4,51.6,2.9),(2.4,52.6,1.3),14,(3,.15),W)
