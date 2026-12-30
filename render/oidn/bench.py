# Try one surface of a look-around picture in a minute and a half, not six. Developer build only.
#   WITHOUT=concrete python3 render/oidn/bench.py keep garage
#        builds the whole scene of a stop once, without that surface, and keeps it in render/aux (two minutes; not in git)
#   PIECE=.40,.62,.10,.49 python3 render/oidn/bench.py look garage 4096 10 real_concrete
#        opens it, puts the surface on as render/pano.py has it at this moment, and takes that piece of the real picture
# The camera, the lamps, the cleaning and the tone are the tool's own, so what shows here is what the picture gets. The
# finished picture still comes from render/pano.py itself. A new export or another stop needs a new `keep`.
import sys,os,ast,time
what,name=sys.argv[1:3];kept=os.path.abspath('render/aux/'+name+'.blend');text=open('render/pano.py').read();mark='\nreal_materials()\n'
assert text.count(mark)==1,'render/pano.py has changed: find the line that builds the materials again'
head,tail=text.split(mark);W,spp=(int(v) for v in sys.argv[3:5]) if what=='look' else (4096,12);fn=sys.argv[5] if len(sys.argv)>5 else None
g={'__name__':'__main__','__file__':os.path.abspath('render/pano.py')};sys.argv=['pano.py',str(W),str(spp),name];t=time.time()
import bpy
if what=='keep':
 exec(compile(head,'render/pano.py','exec'),g);g['real_materials']();os.makedirs('render/aux',exist_ok=True)
 bpy.ops.wm.save_as_mainfile(filepath=kept,compress=False);print('KEPT',kept,round(os.path.getsize(kept)/1e6),'MB in',round(time.time()-t),'s');sys.exit(0)
bpy.ops.wm.open_mainfile(filepath=kept);g.update(W=W,spp=spp,name=name,side='')
for n in ast.parse(head).body:
 # Only what the script says about itself: its functions and its numbers. The scene is in the file already.
 said=ast.get_source_segment(head,n) or '';define=isinstance(n,(ast.FunctionDef,ast.ClassDef,ast.Import,ast.ImportFrom))
 if not define and not (isinstance(n,ast.Assign) and not any(k in said for k in ('b.data.','b.ops','sys.exit','.new('))):continue
 try:exec(compile(ast.Module([n],[]),'render/pano.py','exec'),g)
 except Exception:
  if define:raise
s=bpy.context.scene;s.cycles.samples=spp;s.render.resolution_x=W;s.render.resolution_y=W//2;g.update(s=s,c=s.cycles,clock=time.time())
if fn:g[fn]()
exec(compile(tail,'render/pano.py (the picture)','exec'),g)
