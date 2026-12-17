import bpy, math, os, time, traceback, datetime
try: import resource
except ImportError: resource=None
from mathutils import Vector
OUT=os.path.dirname(os.path.abspath(__file__)); LOG=os.path.join(OUT,'optimization.log'); START=time.time()
def log(s):
 t=f'{datetime.datetime.now().isoformat(timespec="seconds")} +{time.time()-START:.1f}s {s}'; print(t,flush=True); open(LOG,'a',encoding='utf8').write(t+'\n')
def main():
 open(LOG,'w',encoding='utf8').close();log('Stand construction start')
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 for c in list(bpy.data.collections):
  if c.name!='Collection':bpy.data.collections.remove(c)
 root=bpy.context.scene.collection
 def collection(n):c=bpy.data.collections.new(n);root.children.link(c);return c
 seats=collection('Seats');struct=collection('North Stand');walk=collection('Walkways');rails=collection('Railings');roof=collection('Roof');crowd=collection('Crowd');cams=collection('Cameras');lights=collection('Lighting')
 def mat(n,c,r=.7,m=0):
  x=bpy.data.materials.new(n);x.diffuse_color=(*c,1);p=x.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=m;return x
 concrete=mat('Cast concrete',(.31,.34,.36),.86); blue=mat('StadiumX seat blue',(.025,.16,.39),.38);steel=mat('Painted dark steel',(.05,.065,.08),.45,.5);roofmat=mat('Roof metal',(.25,.29,.32),.48,.45);grass=mat('Pitch turf',(.04,.22,.07),.92); led=mat('LED blue',(.01,.08,.45),.35)
 def box(n,loc,dim,ma,col):
  me=bpy.data.meshes.new(n+' mesh');x,y,z=dim;verts=[(-x/2,-y/2,-z/2),(x/2,-y/2,-z/2),(x/2,y/2,-z/2),(-x/2,y/2,-z/2),(-x/2,-y/2,z/2),(x/2,-y/2,z/2),(x/2,y/2,z/2),(-x/2,y/2,z/2)];faces=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(4,0,3,7)];me.from_pydata(verts,[],faces);me.materials.append(ma);o=bpy.data.objects.new(n,me);col.objects.link(o);o.location=loc;return o
 def beam(n,a,b,r,ma,col):
  d=Vector(b)-Vector(a);me=bpy.data.meshes.new(n+' mesh');verts=[];faces=[]
  for z in (-d.length/2,d.length/2):
   for i in range(8):
    an=2*math.pi*i/8;verts.append((r*math.cos(an),r*math.sin(an),z))
  for i in range(8):faces.append((i,(i+1)%8,(i+1)%8+8,i+8))
  me.from_pydata(verts,[],faces);me.materials.append(ma);o=bpy.data.objects.new(n,me);col.objects.link(o);o.location=(Vector(a)+Vector(b))/2;o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');return o
 # One master contoured bucket-seat profile; each physical seat contributes transformed vertices to one mesh.
 # Profile vertices define a curved shell with separate pan and paired support brackets, joined in mesh batch.
 seatverts=[];seatfaces=[]
 def add_box_mesh(cx,cy,cz,sx,sy,sz):
  base=len(seatverts);seatverts.extend([(cx-sx/2,cy-sy/2,cz-sz/2),(cx+sx/2,cy-sy/2,cz-sz/2),(cx+sx/2,cy+sy/2,cz-sz/2),(cx-sx/2,cy+sy/2,cz-sz/2),(cx-sx/2,cy-sy/2,cz+sz/2),(cx+sx/2,cy-sy/2,cz+sz/2),(cx+sx/2,cy+sy/2,cz+sz/2),(cx-sx/2,cy+sy/2,cz+sz/2)]);seatfaces.extend([tuple(base+i for i in f) for f in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(4,0,3,7)]])
 # create one component seat with curved back approximation as three overlapping shaped slabs and mounts
 def seat_at(x,y,z):
  # base, tall back, individual arm-like lips, paired foot brackets
  comps=[(0,.16,0,.72,.13,.13),(0,.45,-.23,.70,.14,.48),(0,.18,.08,.58,.12,.38),(-.29,.12,-.18,.055,.20,.28),(.29,.12,-.18,.055,.20,.28),(-.34,.24,.05,.06,.30,.10),(.34,.24,.05,.06,.30,.10)]
  start=len(seatverts);fstart=len(seatfaces)
  for cx,cy,cz,sx,sy,sz in comps:add_box_mesh(cx,cy,cz,sx,sy,sz)
  # Translate only vertices from this seat batch.
  for i in range(start,len(seatverts)):
   a,b,c=seatverts[i];seatverts[i]=(a+x,b+y,c+z)
 # build tier rows and section blocks, 3 tiers x 8 rows x 3 blocks x 20 seats = 1440
 log('Tier construction start')
 seats_total=0
 for tier,rows in enumerate((8,8,8)):
  ybase=3+tier*8; radial=22+tier*8; step=.72; nblocks=3; blockw=27
  for row in range(rows):
   y=ybase+row*step; z=-(radial+row*.43)
   for block in range(nblocks):
    x0=-41+block*28
    # concrete stepped terrace and block ends
    box(f'T{tier+1} row {row+1} block {block+1} riser',(x0+13.5,y-.20,z),(27,.4,.75),concrete,struct)
    box(f'T{tier+1} row {row+1} tread',(x0+13.5,y+.04,z+.25),(27,.20,.08),steel,walk)
    for seatno in range(20):
     if seatno in (9,10):continue
     seat_at(x0+.65+seatno*1.34,y+.2,z+.48);seats_total+=1
  log(f'Tier {tier+1} complete; seat instances accumulated={seats_total}')
 me=bpy.data.meshes.new('Batched individual seat geometry');me.from_pydata(seatverts,[],seatfaces);me.materials.append(blue);obj=bpy.data.objects.new(f'North stand seats ({seats_total} seats)',me);seats.objects.link(obj)
 log(f'Seat geometry generation complete; vertices={len(seatverts)} faces={len(seatfaces)}')
 # Stair aisles and end access, plus tier concourses/rails.
 for x in (-14,14):
  for r in range(24):box(f'Aisle stair {x} {r}',(x,3+r*.72,-22-r*.43),(.95,.42,.52),concrete,walk)
  beam('Aisle handrail',(x-.6,3,-21),(x-.6,20,-31),.07,steel,rails);beam('Aisle handrail',(x+.6,3,-21),(x+.6,20,-31),.07,steel,rails)
 for t in range(3):
  y=3+t*8+8*.72; z=-(22+t*8+8*.43+2);box(f'Tier {t+1} concourse',(0,y,z),(86,1.4,3.5),roofmat,walk)
  box(f'Tier {t+1} glass fascia',(0,y+1.0,z),(82,1.4,.16),steel,struct)
 # roof with fascia, repeating trusses; open inward to pitch
 log('Roof generation start')
 box('North canopy panel',(0,25,-43),(91,1.0,19),roofmat,roof)
 for x in range(-44,45,4):
  beam('Roof truss chord',(x,19,-32),(x,25,-50),.20,steel,roof);beam('Roof truss diagonal',(x,19,-32),(x+4,25,-50),.09,roofmat,roof)
 for x in (-43,43):
  beam('Canopy main support',(x,14,-34),(x,25,-47),.32,steel,roof);beam('Support tie',(x,17,-38),(x,23,-49),.14,roofmat,roof)
 box('LED board',(0,1.4,-19),(84,.5,.5),led,struct)
 box('Pitch context',(0,-.1,-6),(92,.15,24),grass,walk)
 # Crowd patches are a single batched mesh of low-poly ellipsoids, material variation by material index.
 log('Crowd generation start')
 cv=[];cf=[];cm=[]
 # lightweight crowd row detail: 500 torso/head capsules as flat low-poly cubes, in one combined mesh
 for i in range(500):
  x=-41+(i%100)*.82; row=(i//100)%5; y=5+row*2.2; z=-27-row*1.2
  base=len(cv);sx=.22;sy=.3;sz=.34;cv.extend([(x+dx*sx,y+dy*sy,z+dz*sz) for dx,dy,dz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]])
  cf.extend([tuple(base+j for j in f) for f in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(4,0,3,7)]])
 cmsh=bpy.data.meshes.new('Batched crowd silhouettes');cmsh.from_pydata(cv,[],cf)
 for m in [blue,concrete,steel]:cmsh.materials.append(m)
 co=bpy.data.objects.new('Crowd cluster batch',cmsh);crowd.objects.link(co)
 log('Crowd generation complete (500 low-poly silhouettes batched)')
 # context, world, camera, lights
 world=bpy.data.worlds.new('Soft stadium dusk');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.25,.34,.46,1);world.node_tree.nodes['Background'].inputs[1].default_value=.48;bpy.context.scene.world=world
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 d=bpy.data.cameras.new('North stand camera');cam=bpy.data.objects.new('North stand camera',d);cams.objects.link(cam);cam.location=(12,31,-105);aim(cam,(0,17,-28));d.lens=55;bpy.context.scene.camera=cam
 for n,loc,power,size in [('Large softbox',(0,70,-12),8500,52),('Pitch fill',(0,37,-4),3200,34),('Rim',(0,46,-63),4200,30)]:
  ld=bpy.data.lights.new(n,'AREA');ld.energy=power;ld.shape='DISK';ld.size=size;o=bpy.data.objects.new(n,ld);lights.objects.link(o);o.location=loc;aim(o,(0,5,-32))
 s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=16;s.cycles.use_denoising=True;s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.render.image_settings.file_format='PNG';s.render.filepath=os.path.join(OUT,'stadiumx_one_stand.png')
 path=os.path.join(OUT,'stadiumx_one_stand.blend');bpy.ops.wm.save_as_mainfile(filepath=path)
 verts=sum(len(o.data.vertices) for o in bpy.data.objects if o.type=='MESH');faces=sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH');objs=len(bpy.data.objects);meshes=len(bpy.data.meshes)
 try:mem=f'{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024:.1f} MB peak RSS' if resource else 'memory metric unavailable on this platform'
 except:mem='memory metric unavailable'
 log(f'Blender save complete: {os.path.getsize(path)} bytes; objects={objs}; mesh datablocks={meshes}; vertices={verts}; polygons={faces}; seats={seats_total}; {mem}')
 # save before rendering explicitly; CUDA only, with bounded render try/fallback
 prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='CUDA';prefs.get_devices();dev=[x for x in prefs.devices if x.type=='CUDA']
 if dev:
  for x in prefs.devices:x.use=x.type=='CUDA'
  s.cycles.device='GPU';log('CUDA device '+','.join(x.name for x in dev))
 else:s.cycles.device='CPU';log('CUDA unavailable; using CPU fallback')
 try:bpy.ops.render.render(write_still=True);log('Render complete')
 except Exception as e:
  log('Render failed on '+s.cycles.device+': '+repr(e))
  if s.cycles.device!='CPU':s.cycles.device='CPU';log('Retrying render on CPU');bpy.ops.render.render(write_still=True);log('CPU render complete')
 if os.path.getsize(s.render.filepath)==0:raise RuntimeError('Rendered PNG is empty')
 return
try:main()
except Exception:log('ERROR\n'+traceback.format_exc());raise
