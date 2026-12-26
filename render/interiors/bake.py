"""Bakes one room model into the files the walk loads.
  LOW=1 python3 bake.py prep   hall:a a      build it, join it, lay out the light picture
  python3 bake.py arch   a [samples] [passes] light on walls, floors and ceilings, as a picture
  python3 bake.py arch   a 16 24 small       the same for the small rooms alone, on top of an earlier run
  python3 bake.py prop   a [samples]         light on furniture, kept in its corners
  python3 bake.py probe  a [samples]         what each room looks like in a shiny surface
  python3 bake.py pack   a                   write rooms/a.bin, a-light.jpg, a-<room>.jpg
  python3 bake.py light  a                   write a-light.jpg alone, after a longer `arch` of the same model
  python3 bake.py plan   a b                 write rooms-plan.js, the solid parts
  python3 bake.py mark                       stamp the finished files (pack and plan do this too)
Work files stay in /tmp/bake."""
import sys,os,time,json,struct,gzip,importlib
import numpy as np
from look import *
import hall,props,lecture
OUT=os.path.join(HERE,'../../rooms');W='/tmp/bake';os.makedirs(W,exist_ok=True);os.makedirs(OUT,exist_ok=True)
ATLAS=2048;RANGE=8.;PROBE=12.
FINE=dict(floor=1.3,navy=1.1,white=1.1,black=.3,deck=.4,steel=.3,grey=.45,tileNavy=.8,plaster=.8,boards=.6,boardsDim=1.,slate=1.2,boardsPale=1.)
# Where each room's reflection is taken, and the box it is projected onto: centre, low corner, high corner.
def probes(name):
    if name=='lecture':return dict(lecture=((0,-.5,2.6),(-12.6,-12.6,0),(12.6,12.6,7.6)))
    a=name=='a';X=[.1,4.9,9.1,12.9,16.7,19.3,23.72]
    P=dict(shop=((-12,42.5,2.4),(-23.7,33.6,0),(0,52.6,7.1)),corridor=((11.9,46,1.6),(.1,44.9,0),(23.7,47.2,3.05)))
    P['class']=((4.5 if a else 19.3,38.6,1.9),(.1 if a else 14.9,33.4,0),(8.9 if a else 23.7,44.7,3.05))
    P['lobby']=((14.8 if a else 7.2,39.4,2.2),(9.1 if a else .1,33.4,0),(23.7 if a else 14.7,47.2,7.1))
    for i in range(6):P['r%d'%i]=(((X[i]+X[i+1])/2,49.4,1.7),(X[i],47.3,0),(X[i+1],52.6,3.05))
    return P
def sun(name):
    world(3.);d=bpy.data.lights.new('sun','SUN');d.energy=15;d.color=(1,.83,.62);d.angle=.012;o=bpy.data.objects.new('sun',d)
    o.rotation_euler=(math.radians(63),0,math.radians(-28)) if name!='lecture' else (math.radians(53),0,math.radians(-14));bpy.context.scene.collection.objects.link(o)
def visible(name,p,n):
    q=p+n*.03
    if name=='lecture':return q[2]>.0 and (q[0]**2+q[1]**2)**.5<12.75
    return -23.79<q[0]<23.72 and 33.0<q[1]<52.90 and 0<q[2]<7.17
def prep(scene,name):
    bpy.ops.wm.read_factory_settings(use_empty=True);t=time.time();mod,*arg=scene.split(':');importlib.import_module(mod).build(*arg);sun(name)
    sets={}
    for o in [o for o in bpy.data.objects if o.get('proto')]:bpy.data.objects.remove(o)
    for o in [o for o in bpy.context.scene.collection.objects if o.type=='MESH']:
        z=o['zone'];tag=o.get('tag') or ''
        if z in('door','out'):o['kind']='keep';continue
        elif o.data.materials[0].name.split('.')[0]=='glass':key=('glass',z,'')
        elif tag=='lift':key=('prop','lift%d'%round((o.matrix_world.translation.x+21)/6),'')
        elif o['kind']=='arch':key=('arch','shop' if z=='lift' else z,'')
        else:key=('prop','shop' if z=='lift' else z,'')
        sets.setdefault(key,[]).append(o)
    for (kind,z,_),obs in sets.items():
        for o in obs:
            if o.data.users>1:o.data=o.data.copy()
        # Bake in one frame: move every piece's own turn and place into its points.
        bpy.context.view_layer.update();bm=bmesh.new();uvl=bm.loops.layers.uv.new('UV');mats_=[];
        for o in obs:
            me=o.data;me.transform(o.matrix_world);o.matrix_world=Matrix();m=me.materials[0]
            if m.name not in mats_:mats_.append(m.name)
            k=mats_.index(m.name)
            for p in me.polygons:p.material_index=k
            n0=len(bm.faces);bm.from_mesh(me)
        if kind in('arch','glass'):
            dead=[f for f in bm.faces if not visible(name,f.calc_center_median(),f.normal)] if kind=='arch' else []
            bmesh.ops.delete(bm,geom=dead,context='FACES')
        if kind=='prop':
            for _i in range(5):
                E=[]
                for e in bm.edges:
                    L=e.calc_length()
                    if L>.5 and L>(.5 if e.link_faces and max(f.calc_area() for f in e.link_faces)>.10 else 1.6):E.append(e)
                if not E:break
                bmesh.ops.subdivide_edges(bm,edges=E,cuts=1,use_grid_fill=True)
        me=bpy.data.meshes.new(f'{kind}-{z}');bm.to_mesh(me);bm.free()
        for m in mats_:me.materials.append(bpy.data.materials[m])
        o=bpy.data.objects.new(me.name,me);o['zone']=z;o['kind']=kind;bpy.context.scene.collection.objects.link(o)
        for q in obs:bpy.data.objects.remove(q)
    arch=[o for o in bpy.data.objects if o.get('kind')=='arch'];layout(arch)
    for o in bpy.data.objects:
        if o.get('kind')=='prop':o.data.color_attributes.new('L','FLOAT_COLOR','CORNER')
    # Paint texture relief would only add noise to the light. Bare metal gets a trace of matte so light can be read off it.
    for m in bpy.data.materials:
        if not m.node_tree:continue
        for n in m.node_tree.nodes:
            if n.type=='BUMP':n.inputs['Strength'].default_value=0
            if n.type=='BSDF_PRINCIPLED':n.inputs['Metallic'].default_value=min(.75,n.inputs['Metallic'].default_value)
    bpy.ops.wm.save_as_mainfile(filepath=f'{W}/{name}.blend');print('prep',name,round(time.time()-t,1),'s',{o.name:len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'})
def layout(obs):
    """Every connected flat piece keeps its size in metres and gets its own place in one square picture."""
    isl=[]
    for oi,o in enumerate(obs):
        bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();l=bm.loops.layers.uv['UV'];par=list(range(len(bm.faces)))
        def find(i):
            while par[i]!=i:par[i]=par[par[i]];i=par[i]
            return i
        for e in bm.edges:
            if len(e.link_loops)!=2:continue
            a,b=e.link_loops
            if a.face.material_index!=b.face.material_index:continue
            if (a[l].uv-b.link_loop_next[l].uv).length<1e-4 and (a.link_loop_next[l].uv-b[l].uv).length<1e-4 and a.face.normal.dot(b.face.normal)>.5:par[find(a.face.index)]=find(b.face.index)
        G={}
        for f in bm.faces:G.setdefault(find(f.index),[]).append(f.index)
        for fs in G.values():
            uv=np.array([bm.faces[i].loops[k][l].uv[:] for i in fs for k in range(len(bm.faces[i].loops))]);lo,hi=uv.min(0),uv.max(0)
            k=FINE.get(o.data.materials[bm.faces[fs[0]].material_index].name.split('.')[0],1.);isl.append([oi,fs,lo,hi-lo,k])
        bm.free()
    pad=3
    def place(s):
        R=[]
        for i,(oi,fs,lo,sz,k) in enumerate(isl):
            w,h=int(np.ceil(sz[0]*s*k))+2*pad+1,int(np.ceil(sz[1]*s*k))+2*pad+1;t=h>w;R.append((min(w,h),max(w,h),t,i))
        R.sort(key=lambda r:(-r[0],-r[1]));out={};sky=[(0,0,ATLAS)]
        # Skyline, lowest place first.
        for h,w,t,i in R:
            best=None
            for a in range(len(sky)):
                x=sky[a][0]
                if x+w>ATLAS:break
                y=0;q=a
                while q<len(sky) and sky[q][0]<x+w:y=max(y,sky[q][1]);q+=1
                if best is None or y<best[0]:best=(y,x)
            if best is None or best[0]+h>ATLAS:return None
            y,x=best;out[i]=(x,y,t);new=[]
            for sx,sy,sw in sky:
                if sx+sw<=x or sx>=x+w:new.append((sx,sy,sw));continue
                if sx<x:new.append((sx,sy,x-sx))
                if sx+sw>x+w:new.append((x+w,sy,sx+sw-x-w))
            new.append((x,y+h,w));new.sort();sky=[]
            for g in new:
                if sky and sky[-1][1]==g[1]:sky[-1]=(sky[-1][0],g[1],sky[-1][2]+g[2])
                else:sky.append(g)
        return out
    lo,hi=4.,90.
    for _ in range(9):
        mid=(lo+hi)/2
        if place(mid):lo=mid
        else:hi=mid
    P=place(lo);print('light picture',round(lo,1),'dots a metre,',len(isl),'pieces')
    for oi,o in enumerate(obs):o.data.uv_layers.new(name='LM')
    for i,(oi,fs,l0,sz,k) in enumerate(isl):
        x,y,t=P[i];me=obs[oi].data;A=me.uv_layers['UV'].data;B=me.uv_layers['LM'].data
        for f in fs:
            for li in me.polygons[f].loop_indices:
                u,v=(np.array(A[li].uv[:])-l0)*lo*k
                if t:u,v=v,u
                B[li].uv=((x+pad+.5+u)/ATLAS,(y+pad+.5+v)/ATLAS)
SMALL=('class','corridor','r0','r1','r2','r3','r4','r5')
def bake(name,what,spp,passes=1,small=False):
    t=time.time();bpy.ops.wm.open_mainfile(filepath=f'{W}/{name}.blend');s=setup(spp,64,64);s.cycles.use_adaptive_sampling=False;b=s.render.bake;b.use_pass_direct=b.use_pass_indirect=True;b.use_pass_color=False;b.margin=3;b.use_clear=what=='arch'
    s.cycles.diffuse_bounces=5;obs=[o for o in bpy.data.objects if o.get('kind')==what and (not small or o['zone'] in SMALL)];bpy.ops.object.select_all(action='DESELECT')
    if what=='arch':
        im=bpy.data.images.new('LM',ATLAS,ATLAS,float_buffer=True)
        for o in obs:
            o.data.uv_layers.active=o.data.uv_layers['LM'];o.select_set(True)
            for m in o.data.materials:
                n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;uv=m.node_tree.nodes.new('ShaderNodeUVMap');uv.uv_map='LM';m.node_tree.links.new(uv.outputs[0],n.inputs[0]);m.node_tree.nodes.active=n
        # Every pass has its own seed. The mean so far is kept, so a long run can be stopped at any time.
        # The small rooms are lit by lamps flush with their ceilings, so their light is the grainiest and the cheapest to repeat.
        bpy.context.view_layer.objects.active=obs[0];total=0.;held=np.load(f'{W}/{name}-arch.npy') if small else None
        for i in range(passes):
            s.cycles.seed=i;bpy.ops.object.bake(type='DIFFUSE',use_clear=True,margin=3,uv_layer='LM');a=np.empty(ATLAS*ATLAS*4,np.float32);im.pixels.foreach_get(a);total=total+a
            mean=(total/(i+1)).astype(np.float32).reshape(ATLAS,ATLAS,4)
            if small:mean=np.where(mean[...,:3].sum(-1,keepdims=True)>1e-6,mean,held)
            np.save(f'{W}/{name}-arch.npy',mean);print('pass',i+1,round(time.time()-t,1),'s',flush=True)
    else:
        b.target='VERTEX_COLORS'
        for o in obs:o.data.color_attributes.active_color=o.data.color_attributes['L'];o.select_set(True)
        bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.bake(type='DIFFUSE',target='VERTEX_COLORS')
        D={}
        for o in obs:a=np.empty(len(o.data.loops)*4,np.float32);o.data.color_attributes['L'].data.foreach_get('color',a);D[o.name]=a.reshape(-1,4)[:,:3]
        np.savez(f'{W}/{name}-prop.npz',**D)
    print(what,name,round(time.time()-t,1),'s')
def probe(name,spp):
    t=time.time();bpy.ops.wm.open_mainfile(filepath=f'{W}/{name}.blend');s=setup(spp,512,256)
    if name=='lecture':pass
    for z,(c,_,_) in probes(name).items():
        d=bpy.data.cameras.new('p');d.type='PANO';d.panorama_type='EQUIRECTANGULAR';o=bpy.data.objects.new('p',d);o.location=c;o.rotation_euler=(pi/2,0,0);s.collection.objects.link(o);s.camera=o;s.render.filepath=f'{W}/{name}-{z}.exr';bpy.ops.render.render(write_still=True)
    print('probe',name,round(time.time()-t,1),'s')
def plan(names):
    """Where a visitor can not stand, read off the models: everything between knee and head height, as boxes."""
    out={};S=.1
    for name in names:
        bpy.ops.wm.open_mainfile(filepath=f'{W}/{name}.blend');G=np.zeros((480,206),bool)
        for o in bpy.data.objects:
            if o.get('kind') not in('arch','prop','glass') or o['zone'].startswith('lift'):continue
            me=o.data;me.calc_loop_triangles();co=np.array([v.co[:] for v in me.vertices]);t=np.array([t.vertices[:] for t in me.loop_triangles])
            for A,B,C in co[t]:
                if min(A[2],B[2],C[2])>1.75 or max(A[2],B[2],C[2])<.16:continue
                n=int(max(np.abs(B-A).max(),np.abs(C-A).max(),np.abs(C-B).max())/.07)+1;i,j=np.mgrid[0:n+1,0:n+1];k=i+j<=n;u,v=(i[k]/n)[:,None],(j[k]/n)[:,None];p=A+(B-A)*u+(C-A)*v;p=p[(p[:,2]>.16)&(p[:,2]<1.75)]
                x=np.floor((p[:,0]+24)/S).astype(int);y=np.floor((p[:,1]-32.6)/S).astype(int);ok=(x>=0)&(x<480)&(y>=0)&(y<206);G[x[ok],y[ok]]=1
        R=[];F=G.copy()
        while F.any():
            x,y=np.argwhere(F)[0];h=1
            while y+h<206 and F[x,y+h]:h+=1
            w=1
            while x+w<480 and F[x+w,y:y+h].all():w+=1
            F[x:x+w,y:y+h]=0
            if w*h>1:R.append([round(-24+x*S,1),round(-(32.6+(y+h)*S),1),round(w*S,1),round(h*S,1)])
        out[name]=R;print(name,len(R),'boxes');np.save(f'{W}/{name}-plan.npy',G)
    path=os.path.join(HERE,'../../rooms-plan.js');open(path,'w').write('// Written by render/interiors/bake.py: left, far edge, width, depth of everything a visitor walks around.\nexport const plan='+json.dumps(out,separators=(',',':'))+';\n// The address stamp of the files in rooms/ and mats/in/, so a browser never mixes old and new ones.\nexport const stamp=\'0\';\n');mark()
def mark():
    import hashlib,re
    h=hashlib.sha1()
    for d in (OUT,TEX):
        for f in sorted(os.listdir(d)):h.update(f.encode()+open(os.path.join(d,f),'rb').read())
    path=os.path.join(HERE,'../../rooms-plan.js');s=open(path).read();open(path,'w').write(re.sub(r"stamp='\w*'","stamp='"+h.hexdigest()[:8]+"'",s));print('stamp',h.hexdigest()[:8])
def srgb(a):return np.where(a<.0031308,a*12.92,1.055*np.maximum(a,1e-7)**(1/2.4)-.055)
def light(name,opened=False):
    from PIL import Image
    if not opened:bpy.ops.wm.open_mainfile(filepath=f'{W}/{name}.blend')
    a=np.load(f'{W}/{name}-arch.npy');L=strips(denoise(spread(a[...,:3],a[...,:3].sum(-1)>1e-6)),a[...,:3])
    Image.fromarray((srgb(np.clip(L[::-1]/RANGE,0,1))*255+.5).astype(np.uint8)).save(f'{OUT}/{name}-light.jpg',quality=90,subsampling=0)
def pack(name):
    from PIL import Image
    t=time.time();bpy.ops.wm.open_mainfile(filepath=f'{W}/{name}.blend');P=probes(name)
    light(name,True)
    for z in P:
        v=read(f'{W}/{name}-{z}.exr');Image.fromarray((srgb(np.clip(v/PROBE,0,1))*255+.5).astype(np.uint8)).save(f'{OUT}/{name}-{z}.jpg',quality=88,subsampling=0)
    D=np.load(f'{W}/{name}-prop.npz');names=list(M);groups=[];blob=[];size=0
    def add(x):
        nonlocal size
        b=x.tobytes();b+=b'\0'*(-len(b)%4);at=size;blob.append(b);size+=len(b);return at
    for o in sorted((o for o in bpy.data.objects if o.get('kind') in('arch','prop','glass')),key=lambda o:o.name):
        me=o.data;kind=o['kind'];me.calc_loop_triangles();n=len(me.loops);co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
        vi=np.empty(n,np.int32);me.loops.foreach_get('vertex_index',vi);nr=np.empty(n*3,np.float32);me.corner_normals.foreach_get('vector',nr);nr=nr.reshape(-1,3);uv=np.empty(n*2,np.float32);me.uv_layers['UV'].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
        T=len(me.loop_triangles);tl=np.empty(T*3,np.int32);me.loop_triangles.foreach_get('loops',tl);tl=tl.reshape(-1,3);tm=np.empty(T,np.int32);me.loop_triangles.foreach_get('material_index',tm)
        mn=[m.name.split('.')[0] for m in me.materials];pal=np.array([names.index(m) for m in mn]);tex=np.array([M[m].get('t','') for m in mn])
        if kind=='arch':lm=np.empty(n*2,np.float32);me.uv_layers['LM'].data.foreach_get('uv',lm);lm=lm.reshape(-1,2)
        elif kind=='prop':
            c=D[o.name].copy()
            # A corner pressed against its neighbour reads black. Give it a little of what its face sees.
            fs=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_start',fs);top=np.maximum.reduceat(c,fs);cnt=np.diff(np.append(fs,n));c=np.maximum(c,np.repeat(top,cnt,0)*.22)
        for key in sorted(set(tex)):
            sel=tl[tex[tm]==key]
            if not len(sel):continue
            ms=np.repeat(tm[tex[tm]==key],3);l=sel.ravel();p=co[vi[l]];q=np.stack([p[:,0],p[:,2],-p[:,1]],1);N=nr[l];N=np.stack([N[:,0],N[:,2],-N[:,1]],1)
            sc=np.array([M[m].get('s',1.) for m in mn])[ms];U=uv[l]/sc[:,None] if key else np.zeros((len(l),2),np.float32)
            U=U-np.floor(U.min(0)) if key else U
            rec=np.zeros(len(l),np.dtype([('p','<i2',4),('n','i1',4),('u','<i2',2),('l','u1' if kind!='arch' else '<u2',4 if kind!='arch' else 2)]))
            rec['p'][:,:3]=np.round(q*500);rec['n'][:,:3]=np.round(N*127);rec['n'][:,3]=pal[ms];rec['u']=np.clip(np.round(U*700),-32767,32767)
            if kind=='arch':g=lm[l];rec['l'][:,0]=np.round(np.clip(g[:,0],0,1)*65535);rec['l'][:,1]=np.round(np.clip(g[:,1],0,1)*65535)
            elif kind=='prop':
                v=np.clip(c[l],0,16);m=np.maximum(v.max(1),1e-4);k=np.ceil(np.sqrt(m/16)*255)/255;rec['l'][:,3]=np.round(k*255);rec['l'][:,:3]=np.round(np.clip(v/(16*k*k)[:,None],0,1)*255)
            u_,ix=np.unique(rec,return_inverse=True);
            # Order points by first use: it packs smaller and draws faster.
            first=np.full(len(u_),len(ix));np.minimum.at(first,ix,np.arange(len(ix)));order=np.argsort(first);inv=np.empty_like(order);inv[order]=np.arange(len(order));u_=u_[order];ix=inv[ix]
            g=dict(zone=o['zone'],kind=kind,tex=key,points=len(u_),index=len(ix),at=[add(u_['p']),add(u_['n']),add(u_['u']),add(u_['l']),add(ix.astype('<u2' if len(u_)<65536 else '<u4'))]);groups.append(g)
    head=dict(range=RANGE,probe=PROBE,palette=[[*(round(float(v),4) for v in M[m]['c']),M[m].get('r',1),M[m].get('m',0),M[m].get('glow',0),M[m].get('b',0),1 if M[m].get('cc') else 0] for m in names],
      probes={z:[[round(p[0],2),round(p[2],2),round(-p[1],2)] for p in (c,(lo[0],hi[1],lo[2]),(hi[0],lo[1],hi[2]))] for z,(c,lo,hi) in P.items()},groups=groups)
    h=json.dumps(head,separators=(',',':')).encode();h+=b' '*(-len(h)%4);raw=struct.pack('<I',len(h))+h+b''.join(blob);open(f'{OUT}/{name}.bin','wb').write(gzip.compress(raw,9,mtime=0))
    print('pack',name,round(time.time()-t,1),'s',sum(g['index'] for g in groups)//3,'triangles',len(groups),'groups',os.path.getsize(f'{OUT}/{name}.bin')>>10,'KB,',os.path.getsize(f'{OUT}/{name}-light.jpg')>>10,'KB light')
def spread(a,m,n=10):
    """Grow every piece past its own edge, so the denoiser and the graphics card never mix in the empty gaps."""
    a=a.copy();m=m.copy()
    for _ in range(n):
        s=np.zeros_like(a);w=np.zeros(m.shape,np.float32)
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
            k=np.roll(m,(dy,dx),(0,1));s+=np.roll(a,(dy,dx),(0,1))*k[...,None];w+=k
        f=~m&(w>0);a[f]=s[f]/w[f][:,None];m|=f
    return a
def strips(L,raw,thin=26):
    """A painted stripe or a rib is only a few dots wide in the light picture, so the denoiser mixes its
    neighbours in. Those pieces are smoothed on their own instead, mostly along their length."""
    def blur(x,s,axis):
        r=int(3*s)+1;k=np.exp(-.5*(np.arange(-r,r+1)/s)**2);k/=k.sum();x=np.moveaxis(x,axis,0);p=np.concatenate([np.repeat(x[:1],r,0),x,np.repeat(x[-1:],r,0)]);return np.moveaxis(sum(w*p[i:i+len(x)] for i,w in enumerate(k)),0,axis)
    L=L.copy()
    for o in bpy.data.objects:
        if o.get('kind')!='arch':continue
        uv=np.empty(len(o.data.loops)*2,np.float32);o.data.uv_layers['LM'].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)*ATLAS
        for p in o.data.polygons:
            if len(p.vertices)!=4:continue
            q=uv[p.loop_start:p.loop_start+4];x0,y0=np.floor(q.min(0)).astype(int);x1,y1=np.ceil(q.max(0)).astype(int);w,h=x1-x0,y1-y0
            if min(w,h)<1 or min(w,h)>=thin or max(w,h)<24:continue
            c=raw[y0:y1,x0:x1];ok=c.sum(-1)>1e-6
            if ok.mean()<.6:continue
            c=np.where(ok[...,None],c,c[ok].mean(0));s=(7,2) if h>w else (2,7);c=blur(blur(c,s[0],0),s[1],1)
            a,b,d,e=max(0,y0-2),min(ATLAS,y1+2),max(0,x0-2),min(ATLAS,x1+2);L[a:b,d:e]=np.pad(c,((y0-a,b-y1),(x0-d,e-x1),(0,0)),mode='edge')
    return L
def denoise(a):
    """OpenImageDenoise through Blender's compositor would need a scene of its own. The stand-alone tool is simpler."""
    import subprocess
    tool=os.getenv('OIDN_BIN','/tmp/champion-denoise/oidn-2.5.1.x86_64.linux/bin/oidnDenoise')
    if not os.path.exists(tool):print('No denoiser: run render/oidn/install.sh');return a
    f=f'{W}/dn{os.getpid()}'
    def wr(p,x):open(p,'wb').write(b'PF\n%d %d\n-1.0\n'%(x.shape[1],x.shape[0])+x[::1].astype('<f4').tobytes())
    wr(f+'.pfm',a);subprocess.run([tool,'-d','cpu','-f','RTLightmap','--dir',f+'.pfm','-o',f+'-o.pfm'][:0] or [tool,'-d','cpu','-f','RTLightmap','--hdr',f+'.pfm','-o',f+'-o.pfm'],check=True,stdout=subprocess.DEVNULL)
    r=open(f+'-o.pfm','rb').read();i=r.index(b'\n',r.index(b'\n',r.index(b'\n')+1)+1)+1;o=np.frombuffer(r[i:],'<f4').reshape(a.shape).copy();os.remove(f+'.pfm');os.remove(f+'-o.pfm');return o
if __name__=='__main__':
    what,*a=sys.argv[1:]
    if what=='prep':prep(*a)
    elif what in('arch','prop'):bake(a[0],what,int(a[1]) if len(a)>1 else 64,int(a[2]) if len(a)>2 else 1,'small' in a)
    elif what=='light':light(a[0]);mark()
    elif what=='plan':plan(a)
    elif what=='mark':mark()
    elif what=='probe':probe(a[0],int(a[1]) if len(a)>1 else 48)
    else:pack(a[0]);mark()
