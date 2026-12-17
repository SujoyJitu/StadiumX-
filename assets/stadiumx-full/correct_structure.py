import bpy, os, math, time, traceback, datetime
from mathutils import Vector
OUT=os.path.dirname(os.path.abspath(__file__)); LOG=os.path.join(OUT,'structural_correction.log'); T=time.time()
def log(s):
 t=f'{datetime.datetime.now().isoformat(timespec="seconds")} +{time.time()-T:.1f}s {s}';print(t,flush=True);open(LOG,'a',encoding='utf8').write(t+'\n')
def bounds(objects):
 p=[]
 for o in objects:
  if o.type=='MESH':p.extend(o.matrix_world@Vector(v) for v in o.bound_box)
 if not p:return None
 lo=[min(v[i] for v in p) for i in range(3)];hi=[max(v[i] for v in p) for i in range(3)]
 return tuple(round(x,2) for x in lo),tuple(round(x,2) for x in hi)
def main():
 open(LOG,'w',encoding='utf8').close();path=os.path.join(OUT,'stadiumx_full.blend');bpy.ops.wm.open_mainfile(filepath=path);log('Opened existing full stadium')
 pitchobjs=[o for o in bpy.data.objects if o.name in {'Full pitch and mowing bands','Pitch markings','Center circle'} or o.name.startswith(('Goal post','Goal crossbar','Goal net'))]
 pb=bounds(pitchobjs);log(f'Pitch bounding box world={pb}; center X/Z should be approximately 0')
 # Find each stand's batched seats by object identity, and translate assemblies using observed seat inner edges.
 batch_names={'North':('North stand seats (1296 seats)',),'South':('South Stand | North stand seats (1296 seats)',),'East':('East Stand | North stand seats (1296 seats)',),'West':('West Stand | North stand seats (1296 seats)',)}
 collections={'North':None,'South':bpy.data.collections.get('South Stand'),'East':bpy.data.collections.get('East Stand'),'West':bpy.data.collections.get('West Stand')}
 # North stand pieces are distributed across source semantic collections; use a narrow name/collection filter.
 north_cols=[bpy.data.collections.get(n) for n in ('North Stand','Seats','Crowd','Walkways','Railings','Roof','Lighting')]
 north_objects=set(o for c in north_cols if c for o in c.objects if o.name!='Pitch context')
 # Exclude shared/global screens, cameras, and global additions that do not belong to original stand prototype.
 north_objects={o for o in north_objects if o.name not in {'Pitch context','Pitch visible foreground'} and not o.name.startswith(('Pitch','Full Stadium','North Stand camera'))}
 groups={'North':list(north_objects)}
 for side in ('South','East','West'):
  c=collections[side];groups[side]=list(c.objects) if c else []
 # Translate each group based on seat mesh inner edge and required pitch margin=5m.
 target=5.0
 for side,axis,sign in [('North',2,-1),('South',2,1),('East',0,1),('West',0,-1)]:
  so=[o for o in groups[side] if o.type=='MESH' and 'stand seats' in o.name.lower()]
  if not so:raise RuntimeError('Seat batch missing for '+side)
  bb=bounds(so);lo,hi=bb
  inner=hi[axis] if sign<0 else lo[axis]
  pitch_edge=34.0 if axis==2 else 52.5
  desired=sign*(pitch_edge+target)
  delta=desired-inner
  for o in groups[side]:
   m=o.matrix_world.copy();m.translation[axis]+=delta;o.matrix_world=m
  log(f'{side}: pre-seat-bounds={bb}; inner={inner:.2f}; target={desired:.2f}; translation axis={axis} delta={delta:.2f}m; new seat bounds={bounds(so)}; object count={len(groups[side])}')
 # Add corner connector girders in the gaps between stand ends (keep below roof and outside seating footprint).
 structural=bpy.data.collections.get('Structural Elements') or bpy.data.collections.new('Structural Elements')
 if structural.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(structural)
 steel=bpy.data.materials.get('Painted dark steel') or bpy.data.materials.get('Roof metal')
 if steel is None:
  steel=bpy.data.materials.new('Corner connector steel');steel.diffuse_color=(.07,.09,.11,1)
 def beam(n,a,b,r):
  d=Vector(b)-Vector(a);verts=[];faces=[]
  for z in (-d.length/2,d.length/2):
   for i in range(10):q=2*math.pi*i/10;verts.append((r*math.cos(q),r*math.sin(q),z))
  for i in range(10):faces.append((i,(i+1)%10,(i+1)%10+10,i+10))
  me=bpy.data.meshes.new(n+' mesh');me.from_pydata(verts,[],faces);me.materials.append(steel);o=bpy.data.objects.new(n,me);structural.objects.link(o);o.location=(Vector(a)+Vector(b))/2;o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y')
 # Roof-corner struts bridge the residual gaps between panel ends without entering the pitch opening.
 for sx in (-1,1):
  for sz in (-1,1):
   beam('Corner roof connector X',(sx*49,24,sz*48),(sx*63,24,sz*48),.22)
   beam('Corner roof connector Z',(sx*63,24,sz*48),(sx*63,24,sz*62),.22)
   beam('Corner roof diagonal',(sx*49,21,sz*48),(sx*63,24,sz*62),.16)
 log('Added 12 lightweight roof corner connectors')
 roofpanels=[]
 for o in bpy.data.objects:
  if any(k in o.name.lower() for k in ('canopy panel','roof wing','roof bridge panel')):
   o.hide_render=True;roofpanels.append(o)
 log(f'Overview-only roof panel visibility disabled for {len(roofpanels)} opaque panels; trusses/supports remain visible')
 # Validate pitches and seats relation, and report coarse intersection checks.
 for side in ('North','South','East','West'):
  so=[o for o in groups[side] if o.type=='MESH' and 'stand seats' in o.name.lower()];log(f'POST {side} seat bounds={bounds(so)}')
 # Use camera located over a diagonal but lower than old one, looking into center through aperture.
 cams=bpy.data.collections.get('Cameras.001');d=bpy.data.cameras.new('Corrected Stadium Overview');cam=bpy.data.objects.new('Corrected Stadium Overview',d);(cams or bpy.context.scene.collection).objects.link(cam);cam.location=(145,205,-145);target=Vector((0,12,0));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();d.lens=44
 s=bpy.context.scene;s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.device='GPU';s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.render.filepath=os.path.join(OUT,'stadiumx_full_corrected.png')
 out=os.path.join(OUT,'stadiumx_full_corrected.blend');bpy.ops.wm.save_as_mainfile(filepath=out);log(f'Corrected project saved bytes={os.path.getsize(out)}')
 prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='CUDA';prefs.get_devices();dev=[x for x in prefs.devices if x.type=='CUDA']
 if not dev:raise RuntimeError('CUDA unavailable')
 for x in prefs.devices:x.use=x.type=='CUDA'
 log('CUDA render start '+','.join(x.name for x in dev));bpy.ops.render.render(write_still=True)
 png=s.render.filepath
 if not os.path.exists(png) or not os.path.getsize(png):raise RuntimeError('Preview missing/empty')
 log('CUDA render complete bytes='+str(os.path.getsize(png)))
try:main()
except Exception:log('ERROR\n'+traceback.format_exc());raise
