"""A four-cylinder engine taken apart and hung in the air, part above part, on steel wires.
Original geometry. The engine is about 2.4 m long here. Its crankshaft runs along X."""
from kit import *
XS=(-.75,-.25,.25,.75)
def bolt(x,y,z,r=.022,m='brushed',up=1):
    lathe([(0,0),(r*1.5,0),(r*1.5,.008),(r,.009),(r,.03),(r*.8,.034),(0,.034)],m,(x,y,z),(0 if up>0 else pi,0,0),6 if r>.012 else 8,smooth=.4)
def shell(outer,inner,x0,x1,m,bev=.012):
    return poly([(y,z) for y,z in outer],x1-x0,m,((x0+x1)/2,0,0),(pi/2,0,pi/2),bev,[[(y,z) for y,z in inner]] if inner else ())
def intake(z):
    c=[]
    prof=[(-.36,-.04),(-.40,.04),(-.36,.16),(-.22,.27),(.02,.30),(.16,.24),(.22,.10),(.20,-.04)]
    bm=bmesh.new();n=14;R=[]
    P=[]
    for i in range(len(prof)):
        a,b,c0,d=[Vector(prof[(i+k)%len(prof)]) for k in (-1,0,1,2)]
        for s in range(4):
            t=s/4;P.append(.5*((2*b)+(c0-a)*t+(2*a-5*b+4*c0-d)*t*t+(3*b-a-3*c0+d)*t**3))
    for i in range(n+1):
        t=i/n;x=-1.16+2.32*t;k=1-max(0,(abs(t-.5)-.36)/.14)**2.4*.42
        R.append([bm.verts.new((x,p.x*k-.04*(1-k),.12+(p.y-.12)*k+z)) for p in P])
    for a,b in zip(R,R[1:]):
        for j in range(len(P)):bm.faces.new((a[j],b[j],b[(j+1)%len(P)],a[(j+1)%len(P)]))
    bm.faces.new(R[0]);bm.faces.new(R[-1][::-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.normal_update();emit(bm,'plenum','carbon',smooth=.9)
    for x in XS:
        prof=[(.150,0),(.152,.06),(.165,.16),(.197,.235),(.222,.252),(.236,.246),(.238,.238),(.222,.236),(.203,.222),(.178,.15),(.166,.05),(.164,0)]
        lathe(prof,'darkSteel',(x,-.27,z+.07),(pi/2,0,0),40);lathe([(0,0),(.151,0)],'rubber',(x,-.30,z+.07),(pi/2,0,0),40)
        lathe([(.17,0),(.176,.0),(.176,.022),(.17,.022)],'brass',(x,-.34,z+.07),(pi/2,0,0),40)
    poly(rrect(-1.05,1.05,-.2,.22,.06),.05,'alloy',(0,.0,z-.07),bev=.008)
    for x in XS:cyl(x,.02,z-.13,.13,.10,'alloy',28)
    for x in (-1.0,-.5,0,.5,1.0):
        for y in (-.17,.19):bolt(x,y,z-.045,.014,'brass')
    cyl(1.2,.0,z+.12,.10,.12,'alloy',28,(0,pi/2,0));cyl(1.27,.0,z+.12,.115,.02,'brushed',28,(0,pi/2,0))
def head(z):
    poly(rrect(-1.12,1.12,-.36,.36,.05),.05,'alloy',(0,0,z),bev=.008,holes=[circle(x,0,.17,28) for x in XS])
    for x in XS:
        lathe([(.17,.02),(.14,.07),(.07,.10),(0,.105)],'iron',(x,0,z-.02),n=28)
        for y in (-.075,.075):cyl(x,y,z+.03,.055,.02,'chrome',20)
    out=[(-.34,.02),(-.33,.20),(-.27,.30),(.27,.30),(.33,.20),(.34,.02)];inn=[(-.29,.06),(-.28,.19),(-.235,.285),(.235,.285),(.28,.19),(.29,.06)]
    shell([(y,q+z) for y,q in out],[(y,q+z) for y,q in inn],-1.1,1.1,'alloy',.01)
    for s in (-1,1):
        for x in XS:
            # Oval ports with a machined face and a dark throat.
            o=[(px*1.45,py*.95) for px,py in circle(0,0,.085,24)];i=[(px*1.45,py*.95) for px,py in circle(0,0,.062,24)]
            poly(rrect(-.19,.19,-.105,.115,.05),.05,'alloy',(x,s*.345,z+.125),(pi/2,0,0),.008,[i]);poly(o,.018,'brushed',(x,s*.374,z+.125),(pi/2,0,0),.003,[i])
            poly(i,.004,'rubber',(x,s*.325,z+.125),(pi/2,0,0))
            for dx in (-.155,.155):bolt(x+dx,s*.37,z+.125,.012) if 0 else cyl(x+dx,s*.376,z+.125,.014,.03,'brushed',6,(pi/2,0,0))
        for x in (-1,-.5,0,.5,1):bx(x,s*.335,z+.12,.035,.05,.22,'alloy',.01)
        # One camshaft each side: shaft, egg lobes, caps with bolts, and springs over the valves.
        y=s*.145;cyl(0,y,z+.45,.028,2.3,'chrome',16,(0,pi/2,0))
        for k,x in enumerate(XS):
            for j,dx in enumerate((-.09,.09)):
                a=k*1.7+j*.5+(s>0)*2.2
                lobe=[]
                for q in range(24):
                    t=2*pi*q/24;r=.052+.034*max(0,math.cos(t))**3;lobe.append((r*math.cos(t+a),r*math.sin(t+a)))
                poly(lobe,.05,'chrome',(x+dx,y,z+.45),(0,pi/2,0),.004)
                spring(x+dx,y,z+.225,.043,.135);cyl(x+dx,y,z+.375,.05,.03,'brushed',20);cyl(x+dx,y,z+.21,.055,.02,'brushed',20)
        for x in (-1.0,-.5,0,.5,1.0):
            bx(x,y,z+.45,.06,.15,.075,'alloy',.02);bx(x,y,z+.36,.06,.17,.14,'alloy',.01)
            for d in (-.055,.055):bolt(x,y+d,z+.487,.013,'brass')
        gear(-1.2,y,z+.45,.135,.045,30,'brushed')
    bx(-1.115,0,z+.2,.035,.72,.40,'alloy',.02)
    for y,q in ((-.3,.06),(.3,.06),(-.3,.36),(.3,.36),(0,.05)):cyl(-1.14,y,z+q,.022,.03,'brass',6,(0,pi/2,0))
def spring(x,y,z,r,h,turns=6):
    tube([(x+r*math.cos(t),y+r*math.sin(t),z+h*t/(2*pi*turns)) for t in [2*pi*i/9 for i in range(9*turns+1)]],.0075,'brass',5)
def gear(x,y,z,r,w,n,m):
    P=[]
    for i in range(n):
        for f,q in ((-.27,.93),(-.15,1.),(.15,1.),(.27,.93)):a=2*pi*(i+f)/n;P.append((r*q*math.cos(a),r*q*math.sin(a)))
    holes=[circle(.56*r*math.cos(a),.56*r*math.sin(a),.17*r,14) for a in [k*pi*2/5 for k in range(5)]] if r>.1 else []
    poly(P,w,m,(x,y,z),(0,pi/2,0),.003,holes);cyl(x,y,z,r*.3,w*1.5,m,20,(0,pi/2,0));cyl(x-w*.9,y,z,r*.13,w*.8,'brass',6,(0,pi/2,0))
def piston(x,z):
    r=.195;p=[(0,.075),(r-.035,.06),(r-.03,-.0)]
    prof=[(r-.03,-.13),(r-.006,-.13),(r-.003,-.05)]
    y=-.02
    for k in range(3):prof+=[(r-.002,y),(r-.018,y+.001),(r-.018,y+.013),(r-.002,y+.014)];y+=.034
    prof+=[(r-.001,.118),(r-.007,.125),(r-.05,.125),(r-.07,.112),(0,.112)]
    lathe(prof,'brushed',(x,0,z),n=48,smooth=.5);lathe([(r-.03,-.13),(r-.034,.05),(0,.06)],'iron',(x,0,z),n=32)
    for k in range(3):lathe([(r-.012,0),(r+.0005,0),(r+.0005,.009),(r-.012,.009)],'chrome',(x,0,z-.0165+.034*k),n=48)
    cyl(x,0,z-.055,.045,.34,'chrome',20,(pi/2,0,0))
    # Rod: a forged I-section with a small end and a split big end.
    out=[];N=20
    out+=[(.072*math.cos(a),.072*math.sin(a)) for a in [(-60+300*i/N)*pi/180 for i in range(N+1)]]
    out+=[(-.05,-.12),(-.062,-.36)]
    out+=[(.118*math.cos(a),-.50+.118*math.sin(a)) for a in [(135+270*i/N)*pi/180 for i in range(N+1)]]
    out+=[(.062,-.36),(.05,-.12)]
    poly(out,.07,'alloy',(x,0,z-.055),(pi/2,0,0),.008,[circle(0,0,.046,24),circle(0,-.50,.082,28)])
    for s in (-1,1):
        poly([(-.030,-.125),(.030,-.125),(.040,-.33),(-.040,-.33)],.004,'iron',(x,s*.0365,z-.055),(pi/2,0,0))
        bx(x+s*.125,0,z-.555,.05,.075,.12,'alloy',.012);cyl(x+s*.125,0,z-.625,.017,.05,'brass',6);cyl(x+s*.125,0,z-.485,.015,.03,'brushed',6)
    lathe([(.074,-.04),(.082,-.04),(.082,.04),(.074,.04),(.074,-.04)],'brass',(x,0,z-.555),(pi/2,0,0),28)
    bx(x,0,z-.555,.262,.072,.004,'rubber',0)
def blockpart(z):
    holes=[circle(x,0,.2,40) for x in XS]+[circle(x,y,.02,10) for x in (-1,-.5,0,.5,1) for y in (-.29,.29)]+[circle(x,s*.265,.024,10) for x in XS for s in (-1,1)]
    poly(rrect(-1.13,1.13,-.37,.37,.06),.06,'brushed',(0,0,z+.36),bev=.006,holes=holes)
    for x in XS:lathe([(.2,-.62),(.2,0),(.205,.004),(.232,-.004),(.232,-.62)],'chrome',(x,0,z+.392),n=44)
    out=[(-.35,.34),(-.33,.12),(-.31,-.05),(-.42,-.16),(-.44,-.40),(.44,-.40),(.42,-.16),(.31,-.05),(.33,.12),(.35,.34)]
    inn=[(-.30,.33),(-.285,.12),(-.27,-.06),(-.375,-.18),(-.39,-.405),(.39,-.405),(.375,-.18),(.27,-.06),(.285,.12),(.30,.33)]
    shell([(y,q+z) for y,q in out],[(y,q+z) for y,q in inn[:4]+[(-.39,-.36),(.39,-.36)]+inn[6:]],-1.1,1.1,'alloy',.014)
    poly(rrect(-1.15,1.15,-.48,.48,.05),.045,'alloy',(0,0,z-.40),bev=.008,holes=[rrect(-1.0,1.0,-.37,.37,.05)])
    for s in (-1,1):
        for i in range(9):
            x=-1.04+.26*i;bx(x,s*.345,z+.16,.03,.06,.36,'alloy',.01);bx(x,s*.425,z-.27,.03,.075,.24,'alloy',.01,rot=(s*.1,0,0));cyl(x,s*.455,z-.365,.024,.05,'brass',6)
        bx(0,s*.345,z+.055,2.2,.045,.03,'alloy',.01);bx(0,s*.355,z+.245,2.2,.045,.026,'alloy',.01)
        for x in (-.5,0,.5):cyl(x+.13,s*.352,z+.15,.062,.03,'brass',26,(pi/2,0,0));cyl(x+.13,s*.362,z+.15,.045,.03,'iron',26,(pi/2,0,0))
        for x in (-.62,.62):
            bx(x,s*.43,z-.10,.26,.13,.05,'alloy',.015)
            for d in (-.09,.09):cyl(x+d,s*.47,z-.10,.032,.085,'alloy',16);cyl(x+d,s*.47,z-.05,.018,.03,'brass',6)
            poly([(-.1,0),(.1,0),(0,.17)],.022,'alloy',(x,s*.39,z-.09),(pi/2,0,0),.006)
        cyl(.98,s*.37,z+.19,.075,.10,'alloy',24,(pi/2,0,0));cyl(.98,s*.425,z+.19,.05,.02,'rubber',24,(pi/2,0,0))
    face=[(-.42,-.39),(-.47,-.2),(-.40,.05),(-.36,.33),(.36,.33),(.40,.05),(.47,-.2),(.42,-.39)]
    for x,m in ((-1.13,'alloy'),(1.13,'alloy')):
        poly(face,.05,m,(x,0,z),(pi/2,0,pi/2),.012,[circle(0,-.36+.13,.125,28),circle(0,.17,.05,18),circle(-.21,.03,.035,14),circle(.21,.03,.035,14)])
        lathe([(.105,-.03),(.125,-.03),(.125,.03),(.105,.03),(.105,-.03)],'brass',(x,0,z-.23),(0,pi/2,0),28)
        for a,b in ((-.39,-.33),(.39,-.33),(-.42,-.17),(.42,-.17),(-.33,.28),(.33,.28),(-.35,.08),(.35,.08)):cyl(x+math.copysign(.03,x),a,z+b,.021,.03,'brass',6,(0,pi/2,0))
    for x in (-1,-.5,0,.5,1):poly([(-.37,-.38),(-.33,-.12),(-.17,-.04),(.17,-.04),(.33,-.12),(.37,-.38)],.05,'iron',(x,0,z),(pi/2,0,pi/2),.008,[circle(0,-.28,.085,24)])
def crank(z):
    for x in (-1.0,-.5,0,.5,1.0):cyl(x,0,z,.085,.13,'chrome',36,(0,pi/2,0),.006);lathe([(.08,-.004),(.092,-.004),(.092,.004),(.08,.004)],'brushed',(x-.066,0,z),(0,pi/2,0),36)
    for i,x in enumerate(XS):
        s=1 if i in (0,3) else -1;cyl(x,0,z+s*.15,.075,.17,'chrome',36,(0,pi/2,0),.006)
        for dx in (-.125,.125):
            w=[(.095*math.cos(a),.15+.095*math.sin(a)) for a in [pi*k/12 for k in range(13)]]
            w+=[(-.13,-.03)]+[(.27*math.cos(a),-.045+.27*math.sin(a)) for a in [(188+164*k/16)*pi/180 for k in range(17)]]+[(.13,-.03)]
            poly([(py,pz*s) if s>0 else (-py,pz*s) for py,pz in w],.07,'iron',(x+dx,0,z),(pi/2,0,pi/2),.012,smooth=.7)
            poly([(py*.93,(pz+.045)*.9-.045 if pz<0 else pz*.94) if s>0 else (-py*.93,s*((pz+.045)*.9-.045 if pz<0 else pz*.94)) for py,pz in w],.074,'brushed',(x+dx,0,z),(pi/2,0,pi/2),.004,smooth=.7)
    cyl(-1.13,0,z,.062,.24,'chrome',30,(0,pi/2,0),.008);gear(-1.18,0,z,.115,.05,24,'brushed');cyl(-1.28,0,z,.045,.14,'chrome',24,(0,pi/2,0),.008)
    cyl(1.10,0,z,.125,.05,'brushed',36,(0,pi/2,0));gear(1.19,0,z,.235,.055,54,'brass')
    for k in range(6):cyl(1.225,.075*math.cos(k*pi/3),z+.075*math.sin(k*pi/3),.014,.04,'chrome',6,(0,pi/2,0))
def pan(z):
    poly(rrect(-1.16,1.16,-.47,.47,.06),.04,'alloy',(0,0,z),bev=.008,holes=[rrect(-1.02,1.02,-.35,.35,.08)])
    bm=bmesh.new();R=[]
    for k,(q,sx,sy) in enumerate(((-.01,1.05,.38),(-.12,1.03,.365),(-.26,.98,.32),(-.335,.93,.27),(-.355,.86,.20))):
        ring=rrect(-sx,sx,-sy,sy,min(.12,sy*.8),6);R.append([bm.verts.new((x,y,z+q-(.09*max(0,min(1,(x+.1)/.5)) if k>1 else .03*max(0,min(1,(x+.1)/.5))*k))) for x,y in ring])
    for a,b in zip(R,R[1:]):
        for j in range(len(a)):bm.faces.new((a[j],b[j],b[(j+1)%len(a)],a[(j+1)%len(a)]))
    bm.faces.new(R[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if sum(f.normal.z for f in bm.faces)>0:bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.normal_update();emit(bm,'tub','alloy',smooth=.6)
    for s in (-1,1):
        for i in range(8):x=-.9+.257*i;bx(x,s*.36,z-.16,.026,.07,.27,'alloy',.01,rot=(-s*.2,0,0))
        for i in range(9):bolt(-1.08+.27*i,s*.42,z+.018,.014,'brass')
    cyl(.55,-.33,z-.35,.04,.06,'brass',6,(pi/2,0,0))
# Heights of the parts inside the hanging: the whole thing is about 4.4 m tall.
PARTS=(('pan',-2.02),('crank',-1.38),('block',-.42),('pistons',.93),('head',1.40),('intake',2.18))
def exploded(top=2.9,x=0,y=0,z=0,spread=1.,wires=True,k=1.):
    """Builds at the origin of the caller. top: how high the wires run above the middle."""
    before=set(bpy.data.objects);H=dict((n,h*spread) for n,h in PARTS)
    pan(H['pan']);crank(H['crank']);blockpart(H['block']);head(H['head']);intake(H['intake'])
    for i,px in enumerate(XS):piston(px,H['pistons']+(0,.05,.05,0)[i])
    if wires:
        def wire(px,py,h):
            tube([(px,py,h+.05),(px,py,top)],.0045,'brushed',5);cyl(px,py,h+.03,.013,.075,'brass',8);cyl(px,py,h+.0,.02,.02,'brass',6)
        for n,h,hx,hy in (('pan',.03,1.12,.44),('crank',.09,1.0,0),('block',.40,1.09,.33),('head',.33,1.08,.30),('intake',.12,1.02,.12)):
            for sx in (-1,1):
                for sy in ((-1,1) if hy else (1,)):
                    if n=='pan':wire(sx*1.12,sy*.44,H[n]+h)
                    elif n=='crank':wire(sx*1.0,0,H[n]+h) if spread<0 else tube([(sx*1.0,0,H[n]+.08),(sx*1.0,0,H['block']-.3)],.0045,'brushed',5)
                    else:wire(sx*hx,sy*hy,H[n]+h)
        for i,px in enumerate(XS):
            tube([(px,0,H['pistons']+.12),(px,0,H['head']-.02)],.0045,'brushed',5);cyl(px,0,H['pistons']+.13+(0,.05,.05,0)[i],.013,.05,'brass',8)
    obs=[o for o in bpy.data.objects if o not in before];T=Matrix.Translation((x,y,z))@Matrix.Scale(k,4)
    for o in obs:o.matrix_world=T@o.matrix_basis
    return obs
