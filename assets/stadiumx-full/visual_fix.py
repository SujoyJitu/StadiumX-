import bpy, os, traceback, datetime
from mathutils import Vector
OUT=os.path.dirname(os.path.abspath(__file__)); logp=os.path.join(OUT,'visual_fix.log')
def log(s):
 t=datetime.datetime.now().isoformat(timespec='seconds')+' '+s;print(t,flush=True);open(logp,'a',encoding='utf8').write(t+'\n')
def main():
 open(logp,'w',encoding='utf8').close();src=os.path.join(OUT,'stadiumx_full.blend');tmpblend=os.path.join(OUT,'stadiumx_full_candidate.blend');tmppng=os.path.join(OUT,'stadiumx_full_overview_candidate.png')
 log('Inspect current scene and create isolated candidate')
 bpy.ops.wm.open_mainfile(filepath=src)
 roofs=[]
 for o in bpy.data.objects:
  if any(t in o.name.lower() for t in ('canopy panel','roof wing','roof bridge panel')):
   roofs.append(o)
 log(f'Roof panels found: {len(roofs)}')
 for o in roofs:o.hide_render=True
 # Preserve the original overview camera; add an interior-facing high three-quarter camera with a wider lens.
 old=bpy.data.objects.get('Full Stadium Overview');log('Original overview camera '+str(tuple(round(v,1) for v in old.location)))
 d=bpy.data.cameras.new('Full Stadium Overview Visual Fix');cam=bpy.data.objects.new('Full Stadium Overview Visual Fix',d);bpy.data.collections['Cameras.001'].objects.link(cam)
 cam.location=(205,185,-225);target=Vector((0,13,0));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();d.lens=55;bpy.context.scene.camera=cam
 s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.device='GPU';s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.render.filepath=tmppng
 bpy.ops.wm.save_as_mainfile(filepath=tmpblend);log('Candidate blend saved before render '+str(os.path.getsize(tmpblend)))
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='CUDA';p.get_devices();dev=[x for x in p.devices if x.type=='CUDA']
 if not dev:raise RuntimeError('CUDA GPU unavailable')
 for x in p.devices:x.use=x.type=='CUDA'
 log('Render with CUDA '+','.join(x.name for x in dev));bpy.ops.render.render(write_still=True)
 if not os.path.exists(tmppng) or not os.path.getsize(tmppng):raise RuntimeError('Preview missing')
 log('Candidate render saved '+str(os.path.getsize(tmppng)))
try:main()
except Exception:log('ERROR\n'+traceback.format_exc());raise
