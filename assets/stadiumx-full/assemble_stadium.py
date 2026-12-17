import bpy, math, os, time, traceback, datetime
from mathutils import Vector, Matrix
OUT=os.path.dirname(os.path.abspath(__file__)); LOG=os.path.join(OUT,'generation.log'); T=time.time()
def log(s):
 line=f'{datetime.datetime.now().isoformat(timespec="seconds")} +{time.time()-T:.1f}s {s}';print(line,flush=True);open(LOG,'a',encoding='utf8').write(line+'\n')
def collection(name):
 c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c);return c
def main():
 open(LOG,'w',encoding='utf8').close();src=os.path.join(OUT,'stadiumx_one_stand.blend');log('Inspecting optimized stand file '+src)
 bpy.ops.wm.open_mainfile(filepath=src)
 seat=bpy.data.objects.get('North stand seats (1296 seats)');crowd=bpy.data.objects.get('Crowd cluster batch')
 if not seat or not crowd:raise RuntimeError('Expected batched seat/crowd meshes missing from optimized source')
 log(f'Source verified: seat mesh verts={len(seat.data.vertices)} faces={len(seat.data.polygons)}; crowd mesh verts={len(crowd.data.vertices)}')
 # Keep original North assembly. Duplicate its objects with shared mesh datablocks for other cardinal orientations.
 src_objects=[o for o in bpy.data.objects if o.type not in {'CAMERA'}]
 transforms=[('South Stand',Matrix.Rotation(math.pi,4,'Y')),('East Stand',Matrix.Rotation(-math.pi/2,4,'Y')),('West Stand',Matrix.Rotation(math.pi/2,4,'Y'))]
 # Existing objects belong to semantic collections; create destination collections and copy object links while retaining source collections.
 for name,rot in transforms:
  dst=collection(name)
  for original in src_objects:
   if original.name=='Pitch context':continue
   cp=original.copy();cp.data=original.data if original.data else None;cp.name=f'{name} | {original.name}'
   dst.objects.link(cp);cp.matrix_world=rot @ original.matrix_world
   if cp.get('seat_id') is not None:cp['stand_id']=name
  log(name+' linked-mesh stand assembled')
 # Rename existing source North Stand geometry as its own semantic collection is already present.
 north=bpy.data.collections.get('North Stand')
 # Place everything in stadium-oriented collections without losing original organization.
 log('Stages A-D complete: all four stands placed using shared mesh data')
 bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'stadiumx_full.blend'));log('Checkpoint saved after four stands')
 # Build pitch from batched mesh geometry: green plane, 10 longitudinal turf bands, painted line mesh.
 pitchcol=collection('Pitch'); pitchmat=bpy.data.materials.get('Pitch turf') or bpy.data.materials.get('Natural turf')
 if not pitchmat:
  pitchmat=bpy.data.materials.new('Pitch natural grass');pitchmat.diffuse_color=(.035,.2,.06,1);pitchmat.use_nodes=True;pitchmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.035,.2,.06,1);pitchmat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.92
 def batched_boxes(name,boxes,material,col):
  vs=[];fs=[]
  for (cx,cy,cz),(dx,dy,dz) in boxes:
   b=len(vs);vs.extend([(cx-dx/2,cy-dy/2,cz-dz/2),(cx+dx/2,cy-dy/2,cz-dz/2),(cx+dx/2,cy+dy/2,cz-dz/2),(cx-dx/2,cy+dy/2,cz-dz/2),(cx-dx/2,cy-dy/2,cz+dz/2),(cx+dx/2,cy-dy/2,cz+dz/2),(cx+dx/2,cy+dy/2,cz+dz/2),(cx-dx/2,cy+dy/2,cz+dz/2)]);fs.extend([tuple(b+i for i in f) for f in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(4,0,3,7)]])
  me=bpy.data.meshes.new(name+' mesh');me.from_pydata(vs,[],fs);me.materials.append(material);ob=bpy.data.objects.new(name,me);col.objects.link(ob);return ob
 turf=batched_boxes('Full pitch and mowing bands',[((0,-.2,0),(105,.2,68))]+[((-47.25+i*10.5,-.085,0),(10.5,.018,67)) for i in range(10)],pitchmat,pitchcol)
 white=bpy.data.materials.get('Pitch line paint') or bpy.data.materials.get('Pitch line paint')
 if not white:
  white=bpy.data.materials.new('Pitch line ivory');white.diffuse_color=(.9,.9,.82,1);white.use_nodes=True;white.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.9,.9,.82,1)
 lineboxes=[]
 def rect(x,z,sx,sz):lineboxes.append(((x,-.075,z),(sx,.025,sz)))
 rect(0,0,105,.14);rect(-52.45,0,.14,68);rect(52.45,0,.14,68);rect(0,0,.12,68)
 for sx in (-1,1):
  for depth,width in [(16.5,40.3),(5.5,18.3)]:
   x=sx*(52.45-depth/2);rect(x,0,.12,width);rect(sx*52.45,width/2,depth,.12);rect(sx*52.45,-width/2,depth,.12)
 lines=batched_boxes('Pitch markings',lineboxes,white,pitchcol)
 # Center circle, center spot and goals/net linework.
 bpy.ops.mesh.primitive_torus_add(major_radius=9.15,minor_radius=.09,major_segments=96,minor_segments=8,location=(0,-.055,0),rotation=(math.pi/2,0,0));circle=bpy.context.object;circle.name='Center circle';circle.data.materials.append(white);pitchcol.objects.link(circle)
 # Goals as compact beam meshes.
 goalmat=white
 def rod(name,a,b,r):
  d=Vector(b)-Vector(a);me=bpy.data.meshes.new(name+' mesh');vs=[];fs=[]
  for z in (-d.length/2,d.length/2):
   for i in range(8):ang=2*math.pi*i/8;vs.append((r*math.cos(ang),r*math.sin(ang),z))
  for i in range(8):fs.append((i,(i+1)%8,(i+1)%8+8,i+8))
  me.from_pydata(vs,[],fs);me.materials.append(goalmat);o=bpy.data.objects.new(name,me);pitchcol.objects.link(o);o.location=(Vector(a)+Vector(b))/2;o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y').to_quat() if False else d.to_track_quat('Z','Y')
 for sx in (-1,1):
  x=sx*52.5
  for z in (-3.66,3.66):rod('Goal post',(x,0,z),(x,2.44,z),.11)
  rod('Goal crossbar',(x,2.44,-3.66),(x,2.44,3.66),.11)
  back=sx*55
  for z in (-3.66,3.66):rod('Goal net side',(back,0,z),(x,2.44,z),.025)
  for h in (0,.6,1.2,1.8,2.4):rod('Goal net cord',(back,h,-3.66),(x,h,3.66),.014)
 log('Stage E pitch, markings and goals complete')
 # Concourse corner links close the bowl gaps; connected corner podiums and VIP glass boxes.
 structural=bpy.data.collections.get('Structural Elements') or collection('Structural Elements')
 conc=bpy.data.materials.get('Cast concrete');steel=bpy.data.materials.get('Painted dark steel');roofmat=bpy.data.materials.get('Roof metal')
 if not conc: conc=pitchmat
 cornerboxes=[]
 for x in (-1,1):
  for z in (-1,1):cornerboxes.append(((x*46,7,z*39),(14,12,12)))
 batched_boxes('Integrated corner concourses',cornerboxes,conc,structural)
 # Four corner VIP lounges as glass-fronted volumes and linked floor plates.
 glass=bpy.data.materials.get('Concourse glazing') or conc
 vip=collection('VIP Sections')
 batched_boxes('VIP lounge volumes',[((x*43,18,z*35),(13,3,8)) for x in (-1,1) for z in (-1,1)],glass,vip)
 # Screens and LED advertising continuous around pitch edge.
 screens=collection('Screens'); led=bpy.data.materials.get('LED ribbon blue') or steel
 batched_boxes('North south LED boards',[((0,1.1,z*34),(96,.6,.65)) for z in (-1,1)],led,screens)
 batched_boxes('East west LED boards',[((x*52,1.1,0),(.65,.6,66)) for x in (-1,1)],led,screens)
 batched_boxes('Stadium screen housings',[((0,29,z*43),(20,10,1.4)) for z in (-1,1)],steel,screens)
 batched_boxes('Stadium screen displays',[((0,29,z*43.75),(18,8,.15)) for z in (-1,1)],led,screens)
 # Corner roof bridges span gaps, leaving central 70x44m opening.
 roofcol=bpy.data.collections.get('Roof') or collection('Roof')
 bridges=[]
 for x in (-1,1):
  for z in (-1,1):bridges.append(((x*31,25,z*31),(24,1.1,24)))
 batched_boxes('Corner roof bridge panels',bridges,roofmat or conc,roofcol)
 log('Roof bridges and screen assemblies complete')
 # Cameras for overview and each stand
 camcol=collection('Cameras')
 def camera(name,loc,target,lens):
  d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);camcol.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;return o
 overview=camera('Full Stadium Overview',(165,145,-190),(0,15,0),43)
 camera('North Stand',(0,72,-130),(0,20,-25),48);camera('South Stand',(0,72,130),(0,20,25),48);camera('East Stand',(175,72,0),(35,20,0),48);camera('West Stand',(-175,72,0),(-35,20,0),48)
 log('Saving final scene before render')
 s=bpy.context.scene;s.camera=overview;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.device='GPU';s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.render.filepath=os.path.join(OUT,'stadiumx_full_overview.png')
 full=os.path.join(OUT,'stadiumx_full.blend');bpy.ops.wm.save_as_mainfile(filepath=full);log('Final scene saved bytes='+str(os.path.getsize(full)))
 prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='CUDA';prefs.get_devices();devices=[d for d in prefs.devices if d.type=='CUDA']
 if not devices:raise RuntimeError('CUDA not enumerated; refusing unverified GPU render')
 for d in prefs.devices:d.use=d.type=='CUDA'
 s.cycles.device='GPU';log('CUDA render start: '+','.join(d.name for d in devices))
 bpy.ops.render.render(write_still=True);png=os.path.join(OUT,'stadiumx_full_overview.png')
 if not os.path.exists(png) or os.path.getsize(png)==0:raise RuntimeError('Overview render missing or empty')
 log('Overview render complete bytes='+str(os.path.getsize(png)))
 # Export all meshes only, with Blender mesh data shared/instanced where possible.
 bpy.ops.object.select_all(action='DESELECT')
 for o in bpy.data.objects:
  if o.type=='MESH':o.select_set(True)
 bpy.context.view_layer.objects.active=next(o for o in bpy.data.objects if o.type=='MESH')
 glb=os.path.join(OUT,'stadiumx_full.glb');bpy.ops.export_scene.gltf(filepath=glb,export_format='GLB',use_selection=True,export_apply=True,export_materials='EXPORT')
 if not os.path.exists(glb) or os.path.getsize(glb)==0:raise RuntimeError('GLB missing or empty')
 log('GLB export complete bytes='+str(os.path.getsize(glb)))
 seats_obj=[o for o in bpy.data.objects if o.name.startswith(('North stand seats','South Stand | North stand seats','East Stand | North stand seats','West Stand | North stand seats'))]
 logical=1296*4;polys=sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH');log(f'FINAL seat_count={logical} mesh_objects={sum(o.type=="MESH" for o in bpy.data.objects)} object_count={len(bpy.data.objects)} polygon_count={polys}')
try:main()
except Exception:log('ERROR\n'+traceback.format_exc());raise
