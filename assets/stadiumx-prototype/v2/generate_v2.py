import bpy, math, os, traceback, datetime
from mathutils import Vector
OUT=os.path.dirname(os.path.abspath(__file__)); LOG=os.path.join(OUT,'generation.log')
def log(x):
 s=f"{datetime.datetime.now().isoformat(timespec='seconds')} {x}"; print(s,flush=True); open(LOG,'a',encoding='utf8').write(s+'\n')
def generate():
 open(LOG,'w',encoding='utf8').close(); log('V2 start')
 bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
 for c in list(bpy.data.collections):
  if c.name!='Collection': bpy.data.collections.remove(c)
 root=bpy.context.scene.collection
 def collection(n): c=bpy.data.collections.new(n); root.children.link(c); return c
 seats=collection('Seats'); structure=collection('SeatingStructure'); walks=collection('Walkways'); rails=collection('Railings'); roof=collection('Roof'); lighting=collection('Lighting'); ads=collection('Advertising'); pitch=collection('PitchContext')
 def material(n,color,rough=.7,metal=0):
  m=bpy.data.materials.new(n); m.diffuse_color=(*color,1); p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal; return m
 concrete=material('Warm cast concrete',(.34,.35,.34),.86); seatmat=material('Premium StadiumX blue polymer',(.035,.20,.43),.39); metal=material('Dark painted steel',(.055,.07,.085),.42,.55); roofmat=material('Roof standing seam metal',(.28,.32,.34),.5,.48); grass=material('Natural turf',(.035,.20,.065),.9); glow=material('LED blue display',(.01,.09,.5),.36,.08); gp=glow.node_tree.nodes['Principled BSDF']; gp.inputs['Emission Color'].default_value=(.005,.07,.5,1); gp.inputs['Emission Strength'].default_value=.65
 def cube(n,loc,dim,mat,col,bev=0):
  bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=n; o.dimensions=dim; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat)
  for c in list(o.users_collection):c.objects.unlink(o)
  col.objects.link(o)
  if bev: b=o.modifiers.new('Small edge radius','BEVEL'); b.width=bev; b.segments=3
  return o
 def rod(n,a,b,r,mat,col,verts=12):
  d=Vector(b)-Vector(a); bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=d.length,location=(Vector(a)+Vector(b))/2); o=bpy.context.object; o.name=n; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); o.data.materials.append(mat)
  for c in list(o.users_collection):c.objects.unlink(o)
  col.objects.link(o); return o
 # Reusable curved tub-seat: swept front/back profile with rounded silhouette, plus separate seat pan and two mounts.
 verts=[]; faces=[]; rings=[(-.20,0),(-.17,.07),(-.10,.10),(.02,.08),(.12,.01),(.18,-.08),(.20,-.18),(.19,-.29),(.16,-.34)]
 for y,z in rings:
  # curved plan across width, softly rolled edges from varied widths
  w=.32 if abs(z)> .30 else .38
  verts += [(-w,y,z),(w,y,z)]
 for j in range(len(rings)-1):
  a=j*2; faces.append((a,a+1,a+3,a+2))
 mesh=bpy.data.meshes.new('Contoured molded seat shell mesh'); mesh.from_pydata(verts,[],faces); mesh.materials.append(seatmat); shell=bpy.data.objects.new('Seat shell master',mesh); seats.objects.link(shell); shell.location=(-8,1.3,1.15)
 for p in mesh.polygons:p.use_smooth=True
 sol=shell.modifiers.new('Polymer wall thickness','SOLIDIFY'); sol.thickness=.055; bev=shell.modifiers.new('Rounded shell edges','BEVEL'); bev.width=.025; bev.segments=3
 pan=cube('Seat pan master',(0,-.015,-.04),(.72,.40,.12),seatmat,seats,.055); pan.parent=shell; pan.location=(0,-.015,-.04)
 for sx in (-.24,.24):
  mount=cube('Seat bracket master',(sx,.12,-.31),(.055,.16,.28),metal,seats,.018); mount.parent=shell; mount.location=(sx,.12,-.31)
 # one complete seat object composed as linked child meshes, then link duplicates.
 parts=[shell,pan]+[o for o in list(seats.objects) if o.name.startswith('Seat bracket')]
 # ensure master parent relationships use local transform and duplicate hierarchy.
 shell.location=(-8,1.25,1.28)
 for obj in (pan,)+tuple(o for o in parts if o.name.startswith('Seat bracket')): obj.parent=shell
 for row in range(6):
  y=1.25+row*.9; z=1.28+row*.62
  cube(f'Riser {row+1:02}',(0,y-.25,z-.33),(19,.44,.66),concrete,structure,.04)
  cube(f'Tread edge {row+1:02}',(0,y+.03,z+.015),(19,.30,.09),metal,walks,.025)
  for i in range(12):
   if row==0 and i==0: continue
   base=shell.copy(); base.data=shell.data; seats.objects.link(base); base.name=f'Seat_{row+1:02}_{i+1:02}'; base.location=(-8+i*1.42,y,z)
   # linked geometry details as child objects
   for src in (pan,)+tuple(o for o in parts if o.name.startswith('Seat bracket')):
    d=src.copy(); d.data=src.data; seats.objects.link(d); d.name=f'{src.name}_{row+1}_{i+1}'; d.parent=base; d.location=src.location.copy(); d.rotation_euler=src.rotation_euler.copy(); d.scale=src.scale.copy()
 log('72 individual contoured seats created with linked base, pan and mount meshes')
 # Stairway / landings between blocks
 for r in range(6): cube(f'Aisle stair tread {r+1}',(9.2,1.25+r*.9,1.28+r*.62),(.95,.46,.65),concrete,walks,.04)
 cube('Upper landing',(0,7.0,5.9),(20,1.2,.5),concrete,walks,.06)
 for x in (8.5,10.1):
  rod('Continuous aisle handrail',(x,1.1,1.65),(x,6.2,5.65),.055,metal,rails)
  for r in range(5):
   y=1.5+r*.95; z=2.0+r*.75; rod('Handrail upright',(x,y,z),(x,y,z+.55),.038,metal,rails)
 # Roof fascia, underside, cantilever supports, braced trusses
 cube('Roof canopy',(0,7.75,7.25),(20,3.8,.32),roofmat,roof,.11)
 cube('Canopy fascia',(0,5.9,7.10),(20,.20,.75),metal,roof,.045)
 for x in range(-9,10,2):
  rod('Roof transverse rib',(x,8.9,7.1),(x,5.6,6.7),.065,metal,roof)
  rod('Truss diagonal',(x,6.1,5.95),(x,8.8,7.1),.045,roofmat,roof)
 for x in (-8.8,8.8):
  rod('Primary roof column',(x,6.2,5.1),(x,8.6,7.1),.16,metal,roof)
  rod('Cantilever tie',(x,7.3,5.8),(x,9.3,7.0),.09,roofmat,roof)
 # Glass barrier, tunnel opening frame, advertising ribbon, pitch context.
 cube('Front barrier glass',(0,.75,.9),(20,.72,.10),material('Laminated safety glass',(.13,.22,.24),.23,.16),rails,.025)
 cube('LED advertising board',(0,.35,.50),(20,.42,.13),glow,ads,.025)
 cube('Player tunnel opening surround',(0,7.25,1.2),(3.2,.7,1.1),metal,structure,.06)
 cube('Pitch visible foreground',(0,-.35,-5.0),(24,.15,7.0),grass,pitch,.04)
 for x in range(-10,11,2): cube('Pitch mowing stripe',(x,-.265,-5.0),(1.0,.012,6.7),material('Turf stripe '+str(x),(.04+((x//2)%2)*.01,.23,.075),.94),pitch)
 log('Walkway, aisle, handrails, roof trusses, LED and pitch complete')
 world=bpy.data.worlds.new('Soft daylight ambience'); world.use_nodes=True; bg=world.node_tree.nodes['Background']; bg.inputs[0].default_value=(.34,.42,.52,1); bg.inputs[1].default_value=.42; bpy.context.scene.world=world
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 def camera(name,loc,target,lens):
  d=bpy.data.cameras.new(name); o=bpy.data.objects.new(name,d); root.objects.link(o); o.location=loc; aim(o,target); d.lens=lens; return o
 front=camera('A Front three-quarter',(15,10,-21),(0,3.8,3.2),52)
 wide=camera('B Wider architectural',(24,14,-32),(0,3.6,3.4),39)
 for name,loc,power,size in [('Large key',(0,13,11),2400,11),('Front fill',(-12,8,-9),1350,9),('Roof rim',(10,10,8),1850,7)]:
  d=bpy.data.lights.new(name,'AREA'); d.energy=power; d.shape='DISK'; d.size=size; o=bpy.data.objects.new(name,d); lighting.objects.link(o); o.location=loc; aim(o,(0,3,2.5)); d.use_shadow=True
 s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=32; s.cycles.use_denoising=True; s.cycles.device='GPU'; s.render.resolution_x=1280; s.render.resolution_y=720; s.render.resolution_percentage=100; s.view_settings.view_transform='AgX'; s.render.image_settings.file_format='PNG'
 s.camera=front; s.render.filepath=os.path.join(OUT,'stadiumx_v2_front.png')
 blend=os.path.join(OUT,'stadiumx_v2.blend'); bpy.ops.wm.save_as_mainfile(filepath=blend); log(f'SCENE_SAVED {os.path.getsize(blend)} bytes before rendering')
 return blend
try: generate()
except Exception: log('ERROR\n'+traceback.format_exc()); raise
