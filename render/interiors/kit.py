"""Modelling kit for the interiors. Blender space: X right, Y away from the Commons, Z up, metres.
A hall's own space in the walk is (X, Z, -Y). Every piece gets UVs in metres, a zone (which room's
reflection it takes) and a kind: 'arch' takes a lightmap, 'prop' takes light in its corners."""
import bpy,bmesh,math,os
from mathutils import Vector,Matrix
HERE=os.path.dirname(os.path.abspath(__file__));TEX=os.path.join(HERE,'../../mats/in')
pi=math.pi
# LOW=1 builds the walk's lighter version: fewer sides on round things, single bevels. Pictures use the full one.
LOW=os.getenv('LOW')=='1'
def sides(n):return max(5,int(round(n*(.8 if n>=30 else .6)))) if LOW and n>6 else n
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)];return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)
# name: colour, roughness, metalness, picture, metres per tile, bump in mm, glow (radiance)
M=dict(
 navy=dict(c=lin('24344f'),r=.5,t='block',s=1.6,b=4.2),
 white=dict(c=lin('f1efe9'),r=.5,t='block',s=1.6,b=4.2),
 grey=dict(c=lin('b9b6ae'),r=.62),
 plaster=dict(c=lin('dcd7cd'),r=.75),
 floor=dict(c=(1.02,1.0,.98),r=1.,t='concrete',s=6.,b=.25),
 boards=dict(c=(.52,.54,.58),r=1.,t='boards',s=2.4,b=3.),
 boardsPale=dict(c=(1.05,1.05,1.05),r=1.,t='boards',s=2.4,b=3.),
 boardsNavy=dict(c=(.15,.215,.34),r=.95,t='boards',s=2.4,b=3.),
 boardsDim=dict(c=(.36,.43,.55),r=.95,t='boards',s=2.4,b=3.),
 walnut=dict(c=(.52,.64,.76),r=1.,t='walnut',s=2.4,b=.25),
 slate=dict(c=(1.9,1.95,2.05),r=1.,t='slate',s=2.4,b=1.6),
 leather=dict(c=lin('24211f'),r=.95,t='leather',s=.45,b=.5),
 cognac=dict(c=lin('8a4a28'),r=.95,t='leather',s=.45,b=.5),
 carpet=dict(c=lin('343a45'),r=1.,t='carpet',s=.7,b=1.2),
 rug=dict(c=lin('5c1a1e'),r=1.,t='carpet',s=.7,b=1.2),
 tile=dict(c=lin('f3f1ec'),r=1.,t='tile',s=1.2,b=1.2),
 tileNavy=dict(c=lin('24406f'),r=1.,t='tile',s=1.2,b=1.2),
 black=dict(c=lin('17191d'),r=.42,m=.35),
 steel=dict(c=lin('2a2f36'),r=.45,m=.55),
 deck=dict(c=lin('4d5258'),r=.5,m=.5),
 red=dict(c=lin('b3101c'),r=.26,m=.12,cc=1),
 redRail=dict(c=lin('a80d18'),r=.38,m=.1),
 runway=dict(c=lin('b8141f'),r=.5,m=.1),
 chrome=dict(c=lin('d5d9dc'),r=.16,m=1.),
 brushed=dict(c=lin('a9adb1'),r=.33,m=1.),
 alloy=dict(c=lin('c4c5c4'),r=.44,m=1.),
 iron=dict(c=lin('7c7d7e'),r=.42,m=1.),
 darkSteel=dict(c=lin('55585c'),r=.34,m=1.),
 carbon=dict(c=lin('101113'),r=.25,m=.2,cc=1),
 brass=dict(c=lin('c4934c'),r=.27,m=1.),
 rubber=dict(c=lin('16171a'),r=.78),
 seat=dict(c=lin('1c1e22'),r=.6),
 white1=dict(c=lin('efeeea'),r=.22),
 porcelain=dict(c=lin('f7f6f2'),r=.09),
 doorWhite=dict(c=lin('e6e5e0'),r=.45),
 quartz=dict(c=lin('d8d6d0'),r=.2),
 paper=dict(c=lin('f1ede2'),r=.8),
 leaf=dict(c=lin('3f6a35'),r=.5),
 soil=dict(c=lin('2b2019'),r=.95),
 green=dict(c=lin('2c5c43'),r=.4),
 orange=dict(c=lin('d06a1a'),r=.4),
 foliage=dict(c=lin('6f9a3c'),r=.55,thin=1),bark=dict(c=lin('4b4038'),r=.9),brassGlow=dict(c=(1.,.62,.30),glow=5.),
 screen=dict(c=(.004,.005,.007),r=.12),
 mirror=dict(c=(.92,.93,.94),r=.02,m=1.),
 letter=dict(c=lin('f6f4ef'),r=.4),
 letterRed=dict(c=lin('c3121f'),r=.4),
 glass=dict(c=(.86,.93,.94),r=.03,glass=1),
 led=dict(c=(1.,.93,.84),glow=34.),
 warm=dict(c=(1.,.68,.38),glow=20.),
 candle=dict(c=(1.,.60,.27),glow=16.),
)
mats={}
def mat(name):
    if name in mats:return mats[name]
    d=M[name];m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links;N.clear()
    out=N.new('ShaderNodeOutputMaterial')
    if 'glow' in d:
        e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*d['c'],1);e.inputs[1].default_value=d['glow'];L.new(e.outputs[0],out.inputs[0])
    elif d.get('glass'):
        # Thin architectural glass: light passes straight through, the surface mirrors at a glancing look.
        t=N.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(*d['c'],1);g=N.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.02
        f=N.new('ShaderNodeFresnel');gm=N.new('ShaderNodeNewGeometry');io=N.new('ShaderNodeMath');io.operation='MULTIPLY_ADD';L.new(gm.outputs['Backfacing'],io.inputs[0]);io.inputs[1].default_value=1/1.5-1.5;io.inputs[2].default_value=1.5;L.new(io.outputs[0],f.inputs[0]);x=N.new('ShaderNodeMixShader');L.new(f.outputs[0],x.inputs[0]);L.new(t.outputs[0],x.inputs[1]);L.new(g.outputs[0],x.inputs[2])
        lp=N.new('ShaderNodeLightPath');y=N.new('ShaderNodeMixShader');mx=N.new('ShaderNodeMath');mx.operation='MAXIMUM';L.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]);L.new(lp.outputs['Is Diffuse Ray'],mx.inputs[1])
        t2=N.new('ShaderNodeBsdfTransparent');t2.inputs[0].default_value=(*d['c'],1);L.new(mx.outputs[0],y.inputs[0]);L.new(x.outputs[0],y.inputs[1]);L.new(t2.outputs[0],y.inputs[2]);L.new(y.outputs[0],out.inputs[0])
    else:
        p=N.new('ShaderNodeBsdfPrincipled');L.new(p.outputs[0],out.inputs[0]);p.inputs['Base Color'].default_value=(*d['c'],1)
        p.inputs['Roughness'].default_value=d['r'];p.inputs['Metallic'].default_value=d.get('m',0)
        if d.get('cc'):p.inputs['Coat Weight'].default_value=.6;p.inputs['Coat Roughness'].default_value=.06
        if d.get('thin'):
            tr=N.new('ShaderNodeBsdfTranslucent');tr.inputs[0].default_value=(*d['c'],1);mx=N.new('ShaderNodeMixShader');mx.inputs[0].default_value=.5;L.new(p.outputs[0],mx.inputs[1]);L.new(tr.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],out.inputs[0])
        if 't' in d:
            uv=N.new('ShaderNodeUVMap');uv.uv_map='UV';mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/d['s'],)*3;L.new(uv.outputs[0],mp.inputs[0])
            a=N.new('ShaderNodeTexImage');a.image=bpy.data.images.load(f"{TEX}/{d['t']}.jpg",check_existing=True);L.new(mp.outputs[0],a.inputs[0])
            q=N.new('ShaderNodeMix');q.data_type='RGBA';q.blend_type='MULTIPLY';q.inputs[0].default_value=1;L.new(a.outputs[0],q.inputs[6]);q.inputs[7].default_value=(*d['c'],1);L.new(q.outputs[2],p.inputs['Base Color'])
            h=N.new('ShaderNodeTexImage');h.image=bpy.data.images.load(f"{TEX}/{d['t']}-hr.jpg",check_existing=True);h.image.colorspace_settings.name='Non-Color';L.new(mp.outputs[0],h.inputs[0])
            sp=N.new('ShaderNodeSeparateColor');L.new(h.outputs[0],sp.inputs[0]);k=N.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=d['r'];L.new(sp.outputs[1],k.inputs[0]);L.new(k.outputs[0],p.inputs['Roughness'])
            bu=N.new('ShaderNodeBump');bu.inputs['Distance'].default_value=d['b']/1000;bu.inputs['Strength'].default_value=1;L.new(sp.outputs[0],bu.inputs['Height']);L.new(bu.outputs[0],p.inputs['Normal'])
    mats[name]=m;return m
state=dict(zone='shop',col=None)
def zone(z):state['zone']=z
def emit(bm,name,m,kind='prop',at=(0,0,0),rot=(0,0,0),smooth=None,uv=None,grain=None):
    """Turn a bmesh into an object. UVs come from the direction each face looks, in metres."""
    l=bm.loops.layers.uv.get('UV') or bm.loops.layers.uv.new('UV')
    if uv is None:
        o=Vector(at) if kind=='arch' else Vector((abs(at[0]*7.31)%5,abs(at[1]*3.17)%5,abs(at[2]*5.3)%5))
        for f in bm.faces:
            n=f.normal;a=max(range(3),key=lambda i:abs(n[i]))
            for lo in f.loops:
                p=lo.vert.co+o
                u,v=((p.y,p.z),(p.x,p.z),(p.x,p.y))[a]
                if grain=='z' and a<2 or grain=='y' and a!=1:u,v=v,u
                lo[l].uv=(u,v)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    if smooth:
        for p in me.polygons:p.use_smooth=True
        me.set_sharp_from_angle(angle=smooth)
    me.materials.append(mat(m));ob=bpy.data.objects.new(name,me);ob.location=at;ob.rotation_euler=rot
    ob['zone']=state['zone'];ob['kind']=kind;bpy.context.scene.collection.objects.link(ob);return ob
def copy(ob,at,rot=None):
    o=ob.copy();o.location=at
    if rot is not None:o.rotation_euler=rot
    o['zone']=state['zone'];bpy.context.scene.collection.objects.link(o);return o
def box(x0,x1,y0,y1,z0,z1,m,kind='arch',bev=0,name='box',rot=(0,0,0),grain=None):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);c=Vector(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))
    bmesh.ops.scale(bm,vec=(abs(x1-x0),abs(y1-y0),abs(z1-z0)),verts=bm.verts)
    if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,.45*min(abs(x1-x0),abs(y1-y0),abs(z1-z0))),segments=1 if LOW else 2,affect='EDGES',profile=.6)
    bm.normal_update();return emit(bm,name,m,kind,c,rot,smooth=.7 if bev else None,grain=grain)
def bx(cx,cy,cz,w,d,h,m,bev=.004,rot=(0,0,0),grain=None,kind='prop'):
    return box(cx-w/2,cx+w/2,cy-d/2,cy+d/2,cz-h/2,cz+h/2,m,kind,bev,rot=rot,grain=grain)
def lathe(pts,m,at=(0,0,0),rot=(0,0,0),n=32,kind='prop',smooth=.6,a0=0,a1=2*pi):
    """pts: (radius, height) from the bottom up on the outside."""
    n=sides(n)
    bm=bmesh.new();full=abs(a1-a0-2*pi)<1e-6;k=n if full else n+1;R=[]
    for r,z in pts:
        if r<1e-6 and full:R.append([bm.verts.new((0,0,z))]*k)
        else:R.append([bm.verts.new((r*math.cos(a0+(a1-a0)*i/n),r*math.sin(a0+(a1-a0)*i/n),z)) for i in range(k)])
    for a,b in zip(R,R[1:]):
        for i in range(n):
            q=[a[i],a[(i+1)%k],b[(i+1)%k],b[i]];q=[v for j,v in enumerate(q) if v not in q[:j]]
            if len(q)>2:
                try:bm.faces.new(q)
                except ValueError:pass
    bm.normal_update();return emit(bm,'lathe',m,kind,at,rot,smooth)
def cyl(cx,cy,cz,r,h,m,n=20,rot=(0,0,0),bev=.003,r2=None,kind='prop'):
    r2=r if r2 is None else r2;b=min(bev,r*.3,h*.3)
    return lathe([(0,-h/2),(r-b,-h/2),(r,-h/2+b),(r2,h/2-b),(r2-b,h/2),(0,h/2)],m,(cx,cy,cz),rot,n,kind)
def tube(pts,r,m,n=8,kind='prop',closed=False,smooth=True,steps=0):
    """A round bar or hose along points. steps>0 rounds the path as a spline."""
    P=[Vector(p) for p in pts];n=sides(n)
    if LOW and steps:steps=max(2,steps//2)
    if steps:
        Q=[];k=len(P)
        for i in range(k-1):
            a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,k-1)]
            for s in range(steps):
                t=s/steps;Q.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
        P=Q+[P[-1]]
    bm=bmesh.new();k=len(P);R=[];nrm=None
    for i,p in enumerate(P):
        t=((P[(i+1)%k]-P[i-1]) if closed or 0<i<k-1 else (P[1]-P[0] if i==0 else P[-1]-P[-2])).normalized()
        if nrm is None:nrm=t.orthogonal().normalized()
        nrm=(nrm-t*nrm.dot(t)).normalized();b=t.cross(nrm)
        # keep the bar's width through a corner
        w=1.
        if 0<i<k-1 or closed:w=1/max(.6,math.sqrt(max(0,(1+(P[i]-P[i-1]).normalized().dot((P[(i+1)%k]-P[i]).normalized()))/2)))
        R.append([bm.verts.new(p+(nrm*math.cos(2*pi*j/n)+b*math.sin(2*pi*j/n))*r*(w if not steps else 1)) for j in range(n)])
    for i in range(k if closed else k-1):
        a,b=R[i],R[(i+1)%k]
        for j in range(n):bm.faces.new((a[j],a[(j+1)%n],b[(j+1)%n],b[j]))
    if not closed:bm.faces.new(R[0][::-1]);bm.faces.new(R[-1])
    bm.normal_update();return emit(bm,'tube',m,kind,smooth=.9)
def poly(pts,depth,m,at=(0,0,0),rot=(0,0,0),bev=0,holes=(),kind='prop',seg=2,smooth=.6):
    """A plate cut from an outline in its own XY plane, thick along Z, with holes."""
    cu=bpy.data.curves.new('c','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=max(depth/2-bev,1e-4);cu.bevel_depth=bev;cu.bevel_resolution=0 if LOW else seg-1;cu.offset=-bev
    for ring in (pts,*holes):
        s=cu.splines.new('POLY');s.points.add(len(ring)-1);s.use_cyclic_u=True
        for i,p in enumerate(ring):s.points[i].co=(*p,0,1)
    o=bpy.data.objects.new('c',cu)
    me=bpy.data.meshes.new_from_object(o);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
    bpy.data.objects.remove(o);bpy.data.curves.remove(cu);bpy.data.meshes.remove(me);bm.normal_update();return emit(bm,'plate',m,kind,at,rot,smooth)
def circle(x,y,r,n=20,a=0):return [(x+r*math.cos(a+2*pi*i/n),y+r*math.sin(a+2*pi*i/n)) for i in range(n)]
def rrect(x0,x1,y0,y1,r,n=5):
    P=[]
    for cx,cy,a in ((x1-r,y1-r,0),(x0+r,y1-r,pi/2),(x0+r,y0+r,pi),(x1-r,y0+r,1.5*pi)):P+=[(cx+r*math.cos(a+pi/2*i/n),cy+r*math.sin(a+pi/2*i/n)) for i in range(n+1)]
    return P
FONTS={}
def font(p):
    if p not in FONTS:FONTS[p]=bpy.data.fonts.load(p)
    return FONTS[p]
SERIF='/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf';SANS='/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf'
def text(s,size,m,at,rot,f=SANS,depth=.012,space=1.,align='CENTER',kind='prop',bev=.0015):
    cu=bpy.data.curves.new('t','FONT');cu.body=s;cu.size=size;cu.font=font(f);cu.extrude=depth/2;cu.bevel_depth=0 if LOW else bev;cu.space_character=space;cu.align_x=align;cu.align_y='CENTER';cu.resolution_u=(4 if size>.3 else 2) if LOW else 5
    o=bpy.data.objects.new('t',cu);me=bpy.data.meshes.new_from_object(o)
    bpy.data.objects.remove(o);bm=bmesh.new();bm.from_mesh(me);bm.normal_update();return emit(bm,'text',m,kind,at,rot,.6)
def join(obs):
    obs=[o for o in obs if o];bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();return bpy.context.view_layer.objects.active
class Group:
    """Pieces built around the origin, set down as often as wanted."""
    def __init__(s,build):
        before=set(bpy.data.objects);build();s.obs=[o for o in bpy.data.objects if o not in before]
        for o in s.obs:o['proto']=1;bpy.context.scene.collection.objects.unlink(o)
    def put(s,x,y,z=0,a=0,k=1.):
        T=Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z')@Matrix.Scale(k,4)
        for o in s.obs:
            c=o.copy();del c['proto'];c.matrix_world=T@o.matrix_basis;c['zone']=state['zone'];bpy.context.scene.collection.objects.link(c)

def lamp(kind,at,to,power,size=.3,color=(1,.84,.66),spot=60,blend=.6,gloss=False):
    """A light with no body: washes, spots and fills."""
    l=bpy.data.lights.new('l',kind);l.energy=power;l.color=color
    if kind=='AREA':l.shape='RECTANGLE';l.size,l.size_y=size if isinstance(size,tuple) else (size,size)
    else:l.shadow_soft_size=size if not isinstance(size,tuple) else size[0]
    if kind=='SPOT':l.spot_size=math.radians(spot);l.spot_blend=blend
    o=bpy.data.objects.new('l',l);o.location=at;o.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;o.visible_glossy=gloss
    bpy.context.scene.collection.objects.link(o);return o
