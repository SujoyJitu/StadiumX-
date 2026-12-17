import bpy, os, math, traceback, datetime
from mathutils import Vector
OUT=os.path.dirname(os.path.abspath(__file__)); LOG=os.path.join(OUT,'diagnosis.log')
def log(s):
 print(s,flush=True)
 with open(LOG,'a',encoding='utf8') as f:f.write(s+'\n')
def bounds(objects):
 pts=[]
 for o in objects:
  if o.type=='MESH':
   pts.extend(o.matrix_world@Vector(corner) for corner in o.bound_box)
  elif o.type=='EMPTY':pts.append(o.matrix_world.translation.copy())
 if not pts:return None
 lo=tuple(min(p[i] for p in pts) for i in range(3));hi=tuple(max(p[i] for p in pts) for i in range(3))
 return tuple(round(x,2) for x in lo),tuple(round(x,2) for x in hi),tuple(round(hi[i]-lo[i],2) for i in range(3))
def analyze(path,label):
 bpy.ops.wm.open_mainfile(filepath=path);log(f'\n=== {label}: {path} ===')
 log('Collections:')
 for c in bpy.data.collections:
  objs=list(c.objects); b=bounds(objs)
  log(f'  {c.name}: objects={len(objs)}, bounds={b}')
 log('Major categorized components:')
 allobs=list(bpy.data.objects)
 groups={
  'pitch':[o for o in allobs if any(k in o.name.lower() for k in ('pitch','marking','center circle','goal'))],
  'north':[o for o in allobs if o.name.startswith('North Stand |') or (o.name.startswith('North stand') and 'camera' not in o.name.lower()) or o.name.startswith('N-')],
  'south':[o for o in allobs if o.name.startswith('South Stand |')],
  'east':[o for o in allobs if o.name.startswith('East Stand |')],
  'west':[o for o in allobs if o.name.startswith('West Stand |')],
  'roof':[o for o in allobs if any(k in o.name.lower() for k in ('roof','canopy','support tie'))],
  'seating':[o for o in allobs if 'stand seats' in o.name.lower()],
  'crowd':[o for o in allobs if 'crowd' in o.name.lower()],
 }
 for n,objs in groups.items():log(f'  {n}: objects={len(objs)}, bounds={bounds(objs)}')
 log('Cameras:')
 for o in allobs:
  if o.type=='CAMERA':
   direction=o.matrix_world.to_quaternion() @ Vector((0,0,-1));targetvec=Vector((0,13,0))-o.location
   dot=direction.normalized().dot(targetvec.normalized())
   log(f'  {o.name}: loc={tuple(round(v,2) for v in o.location)} rot_deg={tuple(round(math.degrees(v),1) for v in o.rotation_euler)} lens={o.data.lens} dir={tuple(round(v,3) for v in direction)} dot_to_pitchcenter={round(dot,4)}')
 # Capture material/object diagnostics and selected roof panels.
 log('Roof panel objects:')
 for o in allobs:
  if any(k in o.name.lower() for k in ('canopy panel','roof wing','roof bridge panel')):
   log(f'  {o.name}: loc={tuple(round(v,2) for v in o.location)} rot={tuple(round(math.degrees(v),1) for v in o.rotation_euler)} hidden_view={o.hide_viewport} hidden_render={o.hide_render} bounds={bounds([o])}')
 # Determine rough stand-side geometric extents and seat objects metadata.
 seatobs=[o for o in allobs if o.type=='MESH' and 'stand seats' in o.name.lower()]
 log(f'Seat batch meshes={len(seatobs)}; seat custom props on objects={sum(1 for o in allobs if o.get("seat_id"))}')
 # Use existing candidate camera if present, render an isolated diagnostic top view by editing in-memory only.
 if label=='ORIGINAL':
  d=bpy.data.cameras.new('Diagnostic top-down camera');cam=bpy.data.objects.new('Diagnostic top-down camera',d);bpy.context.scene.collection.objects.link(cam)
  cam.location=(145,205,-145);target=Vector((0,12,0));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();d.lens=44;bpy.context.scene.camera=cam
  for o in allobs:
   if any(k in o.name.lower() for k in ('canopy panel','roof wing','roof bridge panel')):o.hide_render=True
  s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True;s.render.resolution_x=960;s.render.resolution_y=640;s.render.resolution_percentage=100;s.render.filepath=os.path.join(OUT,'diagnostic_top.png')
  try:
   p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='CUDA';p.get_devices();ds=[x for x in p.devices if x.type=='CUDA']
   if ds:
    for x in p.devices:x.use=x.type=='CUDA'
    s.cycles.device='GPU';log('Diagnostic render backend=CUDA '+','.join(x.name for x in ds))
   else:s.cycles.device='CPU';log('Diagnostic render backend=CPU (CUDA not found)')
   bpy.ops.render.render(write_still=True);log(f'Diagnostic render file bytes={os.path.getsize(s.render.filepath)}')
  except Exception:log('Diagnostic render error:\n'+traceback.format_exc())
  # Camera diagnostic scene remains in memory only; do not save.
try:
 open(LOG,'w',encoding='utf8').close()
 analyze(os.path.join(OUT,'stadiumx_full.blend'),'ORIGINAL')
 analyze(os.path.join(OUT,'stadiumx_full_candidate.blend'),'CANDIDATE')
except Exception:log('ERROR\n'+traceback.format_exc());raise
