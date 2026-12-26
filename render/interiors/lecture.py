"""The lecture hall: a round concrete room, rows of walnut desks around a stage with a car on it,
under a round opening with trees and sun above. The stage is the origin. The audience sits toward -Y."""
from kit import *
import props as P,random
R=12.6;STAGE=5.0;ROW0=6.7;DEEP=1.45;RISE=.45;ROWS=4;HALF=108*pi/180;AISLE=.80;CEIL=7.6;OCU=(0,1.3,4.5);DOOR=pi/2-.72
def sector(r0,r1,a0,a1,z0,z1,m,kind='arch',n=None,bev=0):
    """A curved block. Angles run anticlockwise from +X."""
    n=n or max(3,int((a1-a0)*r1/.42));bm=bmesh.new();V=[]
    for i in range(n+1):
        a=a0+(a1-a0)*i/n;c,s=math.cos(a),math.sin(a);V.append([bm.verts.new((r*c,r*s,z)) for r,z in ((r0,z0),(r1,z0),(r1,z1),(r0,z1))])
    for A,B in zip(V,V[1:]):
        for j in range(4):bm.faces.new((A[j],A[(j+1)%4],B[(j+1)%4],B[j]))
    bm.faces.new(V[0][::-1]);bm.faces.new(V[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.normal_update()
    # Unroll: along the arc, up, and outward, in metres.
    l=bm.loops.layers.uv.new('UV');rm=(r0+r1)/2
    for f in bm.faces:
        nn=f.normal;ctr=f.calc_center_median();ca=math.atan2(ctr.y,ctr.x)
        for lo in f.loops:
            p=lo.vert.co;a=ca+((math.atan2(p.y,p.x)-ca+pi)%(2*pi)-pi);r=math.hypot(p.x,p.y)
            lo[l].uv=(p.x,p.y) if abs(nn.z)>.7 and M[m].get('t')!='walnut' else (a*rm,r) if abs(nn.z)>.7 else (a*rm,p.z) if abs(nn.x*math.cos(ca)+nn.y*math.sin(ca))>.6 else (r,p.z)
    return emit(bm,'arc',m,kind,smooth=.35,uv=1)
def disc(cx,cy,r0,r1,z,m,up=1,n=72):
    bm=bmesh.new();A=[bm.verts.new((cx+r1*math.cos(2*pi*i/n),cy+r1*math.sin(2*pi*i/n),z)) for i in range(n)]
    if r0:
        B=[bm.verts.new((cx+r0*math.cos(2*pi*i/n),cy+r0*math.sin(2*pi*i/n),z)) for i in range(n)]
        for i in range(n):bm.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i]))
    else:bm.faces.new(A)
    bm.normal_update()
    if bm.faces[:][0].normal.z*up<0:bmesh.ops.reverse_faces(bm,faces=bm.faces);bm.normal_update()
    return emit(bm,'disc',m,'arch')
def arcbar(r,a0,a1,z,rad,m='brass',n=10):
    k=max(4,int((a1-a0)*r/.22));return tube([(r*math.cos(a0+(a1-a0)*i/k),r*math.sin(a0+(a1-a0)*i/k),z) for i in range(k+1)],rad,m,n)
def tree(seed,x,y,z,h):
    q=random.Random(seed);tips=[]
    def limb(p,d,L,r,k):
        pts=[p];dd=d.copy()
        for i in range(4):dd=(dd+Vector((q.gauss(0,.16),q.gauss(0,.16),q.gauss(.03,.10)))).normalized();pts.append(pts[-1]+dd*L/4)
        tube([tuple(v) for v in pts],r,'bark',5 if k<2 else 4)
        if k>=3:tips.extend(pts[1:]);return
        for i in range(3 if k<2 or LOW else 4):
            a=pts[2+i%3];n=(dd+Vector((q.gauss(0,.75),q.gauss(0,.75),q.gauss(.05,.4)))).normalized();limb(a,n,L*.66,r*.55,k+1)
    limb(Vector((x,y,z)),Vector((-x*.06,-y*.06,1)).normalized(),h,.16,0)
    bm=bmesh.new()
    for t in tips:
        for i in range(5 if LOW else 13):
            c=t+Vector((q.gauss(0,.30),q.gauss(0,.30),q.gauss(0,.24)));u=Vector((q.gauss(0,1),q.gauss(0,1),q.gauss(0,.5))).normalized();w=u.orthogonal().normalized();w=(w*math.cos(i)+u.cross(w)*math.sin(i));L=(.085+.05*q.random())*(1.6 if LOW else 1)
            bm.faces.new([bm.verts.new(c+u*L*a+w*L*b) for a,b in ((-1,0),(-.35,-.42),(.4,-.36),(1,0),(.4,.36),(-.35,.42))])
    bm.normal_update();emit(bm,'leaves','foliage')
def build(*_):
    zone('lecture');A=-pi/2;gap=lambda r:math.asin(AISLE/r)
    disc(0,0,STAGE+.02,R,0,'slate');sector(STAGE-.02,STAGE,0,2*pi,0,.12,'black');disc(0,0,0,STAGE,.12,'slate')
    for r,z in ((STAGE-.16,.1215),(STAGE+.42,.0015)):sector(r,r+.022,0,2*pi,z-.002,z+.0015,'brass','prop')
    sector(STAGE,STAGE+.012,0,2*pi,.02,.035,'brassGlow','prop')
    # Rows, two halves with the aisle between them.
    for side in (-1,1):
        for i in range(ROWS):
            r=ROW0+DEEP*i;z=RISE*(i+1)-.45 if 0 else RISE*i+.12;H=HALF-.10*i*0
            a0,a1=(A+gap(r),A+H) if side>0 else (A-H,A-gap(r))
            sector(r,R if i==ROWS-1 else r+DEEP,a0,a1,0,z,'slate')
            d0,d1=(a0,a1)
            sector(r,r+.05,d0,d1,z-.0,z+.80,'walnut','prop');sector(r-.05,r+.40,d0,d1,z+.80,z+.84,'walnut','prop')
            for e in ((d0,d0+.045/r),(d1-.045/r,d1)):sector(r+.05,r+.62,*e,z,z+.80,'walnut','prop')
            arcbar(r-.052,d0,d1,z+.815,.011);sector(r-.012,r-.002,d0+.01,d1-.01,z+.045,z+.058,'brassGlow','prop')
            for t in range(int((d1-d0)*r/1.6)):
                q=d0+.06+(t+.5)*1.6/r;
                if q<d1:cyl((r+.02)*math.cos(q),(r+.02)*math.sin(q),z+.853,.022,.026,'candle',12)
        # The aisle's brass rails.
        s=side
        tube([(s*(AISLE-.05),-(R-.9),RISE*3+.12+.98),(s*(AISLE-.05),-(ROW0+DEEP*3+.05),RISE*3+.12+.98),(s*(AISLE-.05),-(ROW0+.15),.12+.98),(s*(AISLE-.05),-(ROW0-.25),.98),(s*(AISLE-.05),-(ROW0-.25),.02)],.022,'brass',12)
        for i in range(ROWS):y=ROW0+DEEP*i+.32;z=RISE*i+.12;tube([(s*(AISLE-.05),-y,z),(s*(AISLE-.05),-y,z+1.02)],.014,'brass',10)
    ch=Group(lambda:P.lounge('leather',.60,'brass'));tk=Group(lambda:P.chair('leather'))
    for i in range(ROWS):
        r=ROW0+DEEP*i+.80;z=RISE*i+.12;n=int((HALF-gap(r)-.16)*r/.92)
        for side in (-1,1):
            for k in range(n):a=A+side*(gap(r)+(.55+.92*k)/r);tk.put(r*math.cos(a),r*math.sin(a),z,a-pi/2,1.06)
    # Aisle steps: three to a row.
    n=ROWS*3;y0=ROW0-DEEP/3
    for k in range(n-2):
        z=.12+(RISE/3)*(k-0);
        if k==0:z=.12
        box(-AISLE,AISLE,-(y0+DEEP/3*(k+1)+ (DEEP/3 if k<n-3 else 4)),-(y0+DEEP/3*(k+1)),0,.12+RISE/3*k,'slate');bx(0,-(y0+DEEP/3*(k+1)+.012),.12+RISE/3*k+.001,1.56,.022,.006,'brass',0);bx(0,-(y0+DEEP/3*(k+1)-.003),.12+RISE/3*k-.05,1.3,.006,.010,'brassGlow',0)
    # The wall, with uprights that carry lamps, and the door.
    w=.62/R
    for a0,a1,z0,z1 in ((DOOR+w*1.25,DOOR+2*pi-w*1.25,0,CEIL),(DOOR-w*1.25,DOOR+w*1.25,2.7,CEIL)):sector(R,R+.35,a0,a1,z0,z1,'boardsDim')
    for s in (-1,1):a=DOOR+s*w*1.25;sector(R-.06,R+.10,a-.03/R,a+.03/R,0,2.7,'black','prop')
    sector(R-.06,R+.10,DOOR-w*1.25,DOOR+w*1.25,2.64,2.72,'black','prop')
    for k in range(12):
        a=A+pi/12+k*pi/6
        if abs((a-DOOR+pi)%(2*pi)-pi)<.2 or abs(a-pi/2)<.4:continue
        sector(R-.28,R,a-.32/R,a+.32/R,0,CEIL,'boards');c,s=math.cos(a),math.sin(a);rr=R-.33;bx(rr*c,rr*s,3.9,.05,.10,.42,'brass',.006,(0,0,a))
        for z in (3.55,4.25):bx((rr-.03)*c,(rr-.03)*s,z,.05,.07,.012,'warm',0,(0,0,a))
        for z,to in ((4.35,7),(3.45,0)):lamp('SPOT',((rr-.10)*c,(rr-.10)*s,z),(R*c,R*s,to),170,.03,(1,.66,.36),80,.9)
    # A brass and glass rail runs round the wall above the last row.
    arcbar(R-.75,A-HALF,A+HALF,RISE*3+.12+2.3,.018);arcbar(R-.75,A-HALF,A+HALF,RISE*3+.12+1.35,.012) if 0 else None
    # Roof slab with the opening, and the pale concrete drum above it.
    cx,cy,ro=OCU;bm=bmesh.new();N=96
    X=[bm.verts.new((cx+ro*math.cos(2*pi*i/N),cy+ro*math.sin(2*pi*i/N),CEIL)) for i in range(N)];Y=[bm.verts.new(((R+.3)*math.cos(2*pi*i/N),(R+.3)*math.sin(2*pi*i/N),CEIL)) for i in range(N)]
    for i in range(N):bm.faces.new((X[i],X[(i+1)%N],Y[(i+1)%N],Y[i]))
    bm.normal_update()
    if bm.faces[:][0].normal.z>0:bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.normal_update();emit(bm,'roof','boardsDim','arch')
    o=sector(ro,ro+.35,0,2*pi,CEIL-.0,CEIL+2.3,'boardsPale',n=96);o.location=(cx,cy,0)
    disc(0,0,0,R+.4,CEIL+.6,'black') if 0 else None
    bm=bmesh.new();X=[bm.verts.new((cx+(ro+.3)*math.cos(2*pi*i/N),cy+(ro+.3)*math.sin(2*pi*i/N),CEIL+.5)) for i in range(N)];Y=[bm.verts.new(((R+.5)*math.cos(2*pi*i/N),(R+.5)*math.sin(2*pi*i/N),CEIL+.5)) for i in range(N)]
    for i in range(N):bm.faces.new((X[i],X[(i+1)%N],Y[(i+1)%N],Y[i]))
    bm.normal_update();emit(bm,'cap','black','arch')
    # Lettering on the wall behind the stage.
    for s,z,f,sz,sp in (('CHAMPION UNIVERSITY',5.55,'/usr/share/fonts/opentype/inter/InterDisplay-Light.otf',.60,1.32),('Raise the Standard',4.76,'/usr/share/fonts/opentype/inter/InterDisplay-Regular.otf',.42,1.14)):
        o=text(s,sz,'letter',(0,0,0),(0,0,0),f,.03,sp);me=o.data;o.rotation_euler=(0,0,0)
        for v in me.vertices:
            a=pi/2+.02-v.co.x/(R-.05);rr=R-.05-v.co.z;v.co=(rr*math.cos(a),rr*math.sin(a),z+v.co.y)
    zone('sky')
    for k,(x,y,h) in enumerate(((-7.5,5.5,4.2),(8.0,3.0,4.4),(2.5,9.5,4.2),(-6.5,-5.5,4.0),(6.5,-6.0,4.1))):tree(k+3,x,y,CEIL+.6,h)
    zone('lecture');lamp('SPOT',(-5,-3.5,7.3),(0,0,.6),260,.35,(1,.9,.8),50,.8,True);lamp('SPOT',(5,-3.5,7.3),(0,0,.6),200,.35,(1,.86,.72),50,.8,True)
    lamp('AREA',(0,1.3,CEIL+2.2),(0,0,0),1500,(8,8),(.93,.96,1))
    lamp('AREA',(0,-7.6,7.3),(0,-8,0),900,(18,7),(1,.80,.60))
    for x in (-1,1):lamp('AREA',(x*7.5,-1,7.2),(x*9.5,-1,0),420,(5,10),(1,.80,.60))
    lamp('AREA',(0,4.5,6.9),(0,R,3.8),420,(14,1.2),(1,.82,.64))
def car(path='/home/user/champion-campus/render/exported/campus.glb'):
    """The red fastback from the campus itself, set on the stage. Pictures only: the walk places its own."""
    have=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=path,merge_vertices=False);new=[o for o in bpy.data.objects if o not in have];keep=[o for o in new if o.name.startswith('Hero')]
    for o in new:
        if o not in keep:bpy.data.objects.remove(o)
    return keep
