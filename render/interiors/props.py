"""Furniture and equipment. Each function builds one piece at the origin, facing -Y (toward the Commons)."""
from kit import *
def chest(w=1.45,h=1.02,d=.52,cols=2,rows=6,wheels=1,m='red'):
    z0=.15 if wheels else .09
    bx(0,0,z0+(h-z0)/2,w,d,h-z0,m,.012);bx(0,0,h+.012,w+.02,d+.02,.03,'rubber',.008)
    cw=(w-.06)/cols
    for c in range(cols):
        x=-w/2+.03+cw*(c+.5);z=z0+.03;H=h-z0-.06
        hs=[1.9 if r==0 else 1.25 if r==1 else .8 for r in range(rows)];k=H/sum(hs)
        for q in hs:
            f=q*k;bx(x,-d/2-.006,z+f/2,cw-.012,.022,f-.010,m,.005);bx(x,-d/2-.024,z+f-.026,cw-.04,.018,.020,'chrome',.006);z+=f
    if wheels:
        for sx in (-1,1):
            for sy in (-1,1):
                cyl(sx*(w/2-.09),sy*(d/2-.08),.07,.068,.045,'rubber',18,(0,pi/2,0),.01);cyl(sx*(w/2-.09),sy*(d/2-.08),.07,.035,.05,'brushed',12,(0,pi/2,0));bx(sx*(w/2-.09),sy*(d/2-.08),.135,.07,.08,.03,'black')
        tube([(w/2,-d/2+.06,h-.10),(w/2+.06,-d/2+.06,h-.10),(w/2+.06,d/2-.06,h-.10),(w/2,d/2-.06,h-.10)],.013,'chrome')
def bench(L=7.2):
    """A run of red drawer benches under a steel top, with wall cabinets, lit from under the cabinets."""
    n=round(L/.9);w=L/n;d=.66
    bx(0,.0,.06,L-.06,d-.10,.12,'black')
    for i in range(n):
        x=-L/2+w*(i+.5);bx(x,0,.50,w-.004,d,.76,'red' if i else 'black',.008)
        hs=[.20,.16,.13,.11,.10] if i%3 else [.36,.17,.17];k=.72/sum(hs);z=.14
        for q in hs:f=q*k;bx(x,-d/2-.008,z+f/2,w-.03,.022,f-.010,'red',.005);bx(x,-d/2-.026,z+f-.028,w-.10,.018,.022,'chrome',.007);z+=f
    bx(0,-.01,.905,L+.04,d+.06,.045,'quartz',.008)
    # Splash, cabinets above and a light line under them.
    bx(0,d/2-.012,1.21,L,.02,.56,'brushed',.002);bx(0,d/2-.17,1.50,L*.96,.03,.012,'led',0)
    for i in range(n):
        x=-L/2+w*(i+.5);dark=i<2 if n>5 else i<1;top=2.32 if dark else 2.12
        bx(x,d/2-.19,(1.52+top)/2,w-.004,.38,top-1.52,'black' if dark else 'red',.006)
        for s in (-1,1):
            bx(x+s*w/4,d/2-.39,(1.52+top)/2,w/2-.012,.018,top-1.55,'black' if dark else 'red',.005)
            if dark:bx(x+s*w/4,d/2-.401,(1.52+top)/2,w/2-.10,.006,top-1.68,'mirror' if 0 else 'screen',.002)
            bx(x+s*.035,d/2-.415,(1.52+top)/2-.1,.014,.022,.20,'chrome',.005)
    # A vise, bottles, a tray and hand tools: things somebody uses.
    vise(-L/2+w*2.6,-.12,.93)
    r=[.13,.31,.52,.60,.67,.83,.9]
    for i,q in enumerate(r):
        x=-L/2+L*q;h=(.21,.17,.24,.19,.22,.16,.2)[i];cyl(x,.12+.05*(i%2),.928+h/2,.036,h,('orange','white1','red','brushed','orange','navyCan','white1')[i] if ('navyCan' in M) else 'white1',16);cyl(x,.12+.05*(i%2),.928+h+.02,.02,.045,'black',12)
    bx(L*.22,-.08,.945,.42,.28,.035,'darkSteel',.008)
    for k in range(6):cyl(L*.22-.14+k*.055,-.08,.972,.007+.0012*k,.20+.01*k,'chrome',8,(pi/2,0,0))
    bx(L*.36,.02,.95,.30,.22,.04,'paper',.004,(0,0,.2));bx(L*.36,.02,1.0,.29,.21,.03,'navyBook' if 'navyBook' in M else 'black',.004,(0,0,.12))
M['navyCan']=dict(c=lin('22407a'),r=.3);M['navyBook']=dict(c=lin('1d2f55'),r=.6)
def vise(x,y,z):
    cyl(x,y,z+.02,.085,.04,'navyCan',20);cyl(x,y,z+.07,.05,.07,'navyCan',18);bx(x,y+.03,z+.15,.13,.17,.10,'navyCan',.015);bx(x,y-.15,z+.15,.12,.07,.10,'navyCan',.012)
    for q in (.055,-.105):bx(x,y+q-.065,z+.205,.14,.018,.03,'brushed',.003)
    cyl(x,y-.22,z+.13,.014,.16,'chrome',12,(pi/2,0,0));cyl(x,y-.29,z+.13,.008,.22,'chrome',10,(0,pi/2,0))
def reel():
    """A hose reel on the wall behind +Y, with the hose hanging."""
    bx(0,.20,0,.16,.04,.52,'red',.01);bx(0,.10,.0,.05,.2,.10,'red',.01)
    for s in (-1,1):
        lathe([(.0,0),(.285,0),(.30,.012),(.285,.024),(.0,.024)],'red',(s*.12-.012,-.08,0),(0,pi/2,0),40)
        for k in range(5):
            a=k*2*pi/5;cyl(s*.133,-.08+.17*math.cos(a),.17*math.sin(a),.05,.008,'black',16,(0,pi/2,0))
    for i in range(5):lathe([(.215,-.021),(.238,-.012),(.245,0),(.238,.012),(.215,.021)],'rubber',(-.085+.0425*i,-.08,0),(0,pi/2,0),36)
    cyl(0,-.08,0,.06,.30,'brushed',20,(0,pi/2,0))
    tube([(.05,-.31,-.05),(.05,-.33,-.45),(.03,-.32,-1.05),(-.03,-.27,-1.45),(-.10,-.18,-1.52),(-.12,-.10,-1.3),(-.09,-.06,-1.05)],.013,'red',8,steps=6);cyl(-.09,-.06,-1.0,.018,.09,'brass',10)
def machine():
    """A red service cart with a control head, hoses and casters."""
    bx(0,0,.62,.60,.58,.98,'red',.03);bx(0,-.30,.60,.42,.02,.60,'black',.01);bx(0,-.02,.10,.62,.60,.07,'black',.015)
    bx(0,-.06,1.20,.62,.50,.20,'black',.03,rot=(.42,0,0));bx(0,-.20,1.265,.50,.30,.012,'screen',.004,rot=(.42,0,0))
    for i in range(3):
        cyl(-.17+.17*i,-.155,1.30,.055,.02,'white1',24,(.42,0,0));bx(-.17+.17*i,-.16,1.313,.004,.05,.004,'letterRed',0,(.42,0,.6-i*.5))
    for s in (-1,1):
        for q in (-1,1):cyl(s*.24,q*.22,.055,.055,.045,'rubber',18,(0,pi/2,0),.01)
    tube([(-.27,-.33,1.12),(-.27,-.40,.9),(-.27,-.38,.45),(-.22,-.36,.33),(-.17,-.38,.45),(-.17,-.40,.85),(-.17,-.33,1.1)],.017,'rubber',8,steps=6)
    for s in (-1,1):tube([(s*.31,.22,1.05),(s*.31,.36,1.10),(s*.31,.36,.98)],.014,'chrome')
    tube([(-.31,.36,1.10),(.31,.36,1.10)],.016,'chrome')
def chair(m='seat'):
    bm=bmesh.new()
    def pad(cx,cy,cz,w,d,h,rx,curve,nm):
        b=bmesh.new();N=8;R=[]
        P=rrect(-w/2,w/2,-d/2,d/2,.05,4);top=[];bot=[]
        for x,y in P:c=curve*(x/(w/2))**2;top.append(b.verts.new((x,y,h/2+c)));bot.append(b.verts.new((x,y,-h/2+c)))
        b.faces.new(top);b.faces.new(bot[::-1])
        for i in range(len(P)):b.faces.new((top[i-1],bot[i-1],bot[i],top[i]))
        bmesh.ops.recalc_face_normals(b,faces=b.faces);b.normal_update();emit(b,'pad',nm,at=(cx,cy,cz),rot=(rx,0,0),smooth=.5)
    pad(0,0,.455,.45,.43,.028,.03,.012,m);pad(0,.215,.76,.44,.30,.022,1.42,-.02,m);bm.free()
    for s in (-1,1):
        tube([(s*.215,-.19,.012),(s*.205,-.17,.43),(s*.205,.17,.43),(s*.215,.27,.90)],.0105,'black',8);tube([(s*.205,.12,.43),(s*.215,.25,.012)],.0105,'black',8)
    tube([(-.205,-.10,.43),(.205,-.10,.43)],.009,'black',6);tube([(-.205,.14,.43),(.205,.14,.43)],.009,'black',6)
def table(w=1.6,d=.6,top='quartz'):
    bx(0,0,.735,w,d,.028,top,.006);bx(0,0,.71,w-.10,d-.10,.03,'black',.003)
    for s in (-1,1):
        bx(s*(w/2-.10),0,.36,.045,.045,.68,'black',.006);bx(s*(w/2-.10),0,.025,.05,d-.04,.03,'black',.006)
def tv(w=1.9,h=1.08,at=(0,0,0)):
    x,y,z=at;bx(x,y,z,w,.05,h,'black',.008);bx(x,y-.0265,z+.006,w-.03,.004,h-.045,'screen',0)
def lounge(m='leather',w=.86,legs='brass'):
    """A deep armchair, or a sofa when w is larger."""
    d=.84;n=max(1,round((w-.22)/.72));sw=(w-.24)/n
    bx(0,.0,.225,w-.04,d-.06,.14,m,.03)
    for s in (-1,1):bx(s*(w/2-.065),-.01,.40,.13,d-.04,.40,m,.045)
    bx(0,d/2-.09,.52,w-.02,.17,.52,m,.05)
    for i in range(n):
        x=-w/2+.12+sw*(i+.5);bx(x,-.075,.385,sw-.012,d-.22,.17,m,.05);bx(x,d/2-.235,.62,sw-.02,.15,.38,m,.06,rot=(-.17,0,0))
    for sx in (-1,1):
        for sy in (-1,1):cyl(sx*(w/2-.09),sy*(d/2-.10),.078,.014,.155,legs,12,r2=.02)
def round_table(r=.42,h=.42,top='walnut',leg='brass'):
    cyl(0,0,h-.015,r,.03,top,48,bev=.008);cyl(0,0,h/2,.022,h-.03,leg,18);cyl(0,0,.008,r*.62,.016,leg,40,bev=.006)
def plant(h=1.7,seed=1):
    import random
    q=random.Random(seed);lathe([(0,0),(.17,0),(.20,.02),(.235,.42),(.22,.42),(.205,.39),(0,.39)],'black',n=36);lathe([(0,.392),(.206,.392)],'soil',n=24)
    bm=bmesh.new()
    for i in range(46):
        a=i*2.4+q.random()*.5;f=(i+1)/46;L=h*(.42+.62*q.random())*(1-.25*f);lean=.25+.75*f+.2*q.random();w=.05+.03*q.random();P=[]
        for k in range(7):
            t=k/6;r=.03+L*lean*.62*t**1.35;z=.39+L*(t-.36*lean*t*t);P.append((Vector((r*math.cos(a),r*math.sin(a),z)),w*math.sin(pi*min(1,.12+.88*t))**.8+.002))
        side=Vector((-math.sin(a),math.cos(a),0));row=[(bm.verts.new(p-side*ww),bm.verts.new(p-Vector((0,0,ww*.25))),bm.verts.new(p+side*ww)) for p,ww in P]
        for A,B in zip(row,row[1:]):
            bm.faces.new((A[0],A[1],B[1],B[0]));bm.faces.new((A[1],A[2],B[2],B[1]))
    bm.normal_update();emit(bm,'leaves','leaf',smooth=1.5)
def pendant(drop=1.6,r=.17):
    tube([(0,0,0),(0,0,-drop)],.004,'black',6);cyl(0,0,-.012,.05,.024,'brass',20);lathe([(.03,.0),(.035,-.05),(r*.6,-.10),(r,-.22),(r-.006,-.222),(r*.58,-.106),(.03,-.056)],'black',(0,0,-drop),n=36);lathe([(0,-.17),(.045,-.155),(.055,-.12),(.03,-.07),(0,-.06)],'warm',(0,0,-drop),n=20);cyl(0,0,-drop+.01,.036,.03,'brass',20)
def desk():
    bx(0,0,.735,1.7,.78,.035,'walnut',.006);bx(.62,.02,.36,.42,.66,.70,'black',.008);bx(-.80,0,.36,.05,.70,.70,'black',.006)
    for k in range(3):bx(.62,.355 if 0 else -.32,.15+.225*k,.38,.02,.21,'black',.004);bx(.62,-.335,.23+.225*k,.14,.012,.012,'brass',.003)
    bx(-.05,.16,.77,.22,.18,.012,'brushed',.004);bx(-.05,.20,.88,.04,.02,.22,'brushed',.004);bx(-.05,.17,1.10,.62,.028,.37,'black',.006);bx(-.05,.1555,1.10,.60,.003,.35,'screen',0)
    bx(-.05,-.16,.762,.42,.13,.014,'black',.004);bx(.24,-.15,.764,.06,.10,.02,'black',.008);bx(.45,.05,.768,.22,.30,.028,'paper',.002,(0,0,.1));cyl(-.55,-.05,.80,.04,.09,'white1',20)
def task(m='seat'):
    for k in range(5):
        a=k*2*pi/5;tube([(0,0,.09),(.27*math.cos(a),.27*math.sin(a),.065)],.014,'black',6);cyl(.27*math.cos(a),.27*math.sin(a),.03,.03,.04,'rubber',14,(0,pi/2,a))
    cyl(0,0,.26,.022,.34,'chrome',14);bx(0,0,.46,.50,.48,.08,m,.035);bx(0,.255,.82,.46,.06,.58,m,.028,(-.12,0,0));bx(0,.27,.55,.06,.03,.22,'black',.006)
    for s in (-1,1):tube([(s*.25,.06,.47),(s*.29,.04,.50),(s*.29,.02,.66)],.012,'black',6);bx(s*.29,-.03,.675,.055,.24,.025,'black',.01)
def shelf(w=1.8,h=2.1):
    import random
    q=random.Random(3)
    for s in (-1,1):bx(s*w/2,0,h/2,.03,.32,h,'black',.004)
    for k in range(5):
        z=.08+k*(h-.1)/4;bx(0,0,z,w,.32,.03,'walnut',.004)
        if k==4:break
        x=-w/2+.10
        while x<w/2-.16:
            t=q.random()
            if t<.72:
                b=.022+.03*q.random();H=.20+.10*q.random();bx(x,.02,z+.015+H/2,b,.21,H,q.choice(['navyBook','red','paper','black','walnut','green']),.002);x+=b+.002
            else:x+=.10+.2*q.random()
def toilet():
    lathe([(0,0),(.13,0),(.12,.10),(.14,.22),(.20,.36),(.205,.40),(.16,.40),(.13,.33),(0,.24)],'porcelain',(0,-.05,0),n=36).scale=(.92,1.28,1);lathe([(.12,.405),(.20,.405),(.205,.42),(.2,.435),(0,.44)],'porcelain',(0,-.05,0),n=36).scale=(.92,1.28,1)
    bx(0,.27,.60,.42,.18,.42,'porcelain',.025);bx(0,.27,.825,.44,.20,.03,'porcelain',.012);bx(0,.155,.74,.05,.02,.014,'chrome',.004)
def basin(w=2.2,n=2):
    """A stone counter with round basins, taps, a mirror with a light line behind it."""
    bx(0,0,.83,w,.54,.10,'slate',.004);bx(0,.262,1.0,w,.015,.24,'slate',.002)
    for i in range(n):
        x=-w/2+w*(i+.5)/n;lathe([(.0,.02),(.12,.02),(.175,.06),(.205,.145),(.195,.147),(.165,.07),(.11,.032),(0,.03)],'porcelain',(x,-.03,.875),n=40)
        tube([(x,.19,.88),(x,.19,1.13),(x,.16,1.17),(x,.06,1.17),(x,.045,1.14)],.012,'brass',10);cyl(x+.09,.19,.92,.014,.08,'brass',12)
        cyl(x+.30,.12,.95,.032,.14,'black',16);cyl(x+.30,.12,1.04,.008,.05,'brass',8)
    bx(0,.255,1.62,w-.02,.012,1.0,'warm',0);bx(0,.235,1.62,w-.10,.02,.92,'mirror',.002)
