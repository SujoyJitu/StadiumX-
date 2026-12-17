import bpy, os, traceback, datetime
OUT=os.path.dirname(os.path.abspath(__file__)); LOG=os.path.join(OUT,'generation.log')
def log(x):
 s=f"{datetime.datetime.now().isoformat(timespec='seconds')} {x}"; print(s,flush=True); open(LOG,'a',encoding='utf8').write(s+'\n')
try:
 bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT,'stadiumx_v2.blend')); s=bpy.context.scene
 prefs=bpy.context.preferences.addons['cycles'].preferences; prefs.compute_device_type='CUDA'; prefs.get_devices(); dev=[d for d in prefs.devices if d.type=='CUDA']
 if not dev: raise RuntimeError('No CUDA device enumerated')
 for d in prefs.devices:d.use=d.type=='CUDA'
 s.cycles.device='GPU'; log('CUDA_DEVICE '+','.join(d.name for d in dev))
 for camera,name in [(bpy.data.objects['A Front three-quarter'],'stadiumx_v2_front.png'),(bpy.data.objects['B Wider architectural'],'stadiumx_v2_wide.png')]:
  s.camera=camera; s.render.filepath=os.path.join(OUT,name)
  try: bpy.ops.render.render(write_still=True); log('CUDA_RENDER_OK '+name)
  except Exception as e:
   log('CUDA_RENDER_FAILED '+name+' '+repr(e)+'; retrying CPU'); s.cycles.device='CPU'; bpy.ops.render.render(write_still=True); log('CPU_RENDER_OK '+name); s.cycles.device='GPU'
  p=os.path.join(OUT,name)
  if not os.path.exists(p) or not os.path.getsize(p):raise RuntimeError('Missing/empty render '+name)
 bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'stadiumx_v2.blend')); log('BLEND_SAVED_AFTER_RENDER')
 bpy.ops.object.select_all(action='DESELECT')
 for o in s.objects:
  if o.type in {'MESH','CAMERA','LIGHT'}:o.select_set(True)
 bpy.context.view_layer.objects.active=next(o for o in s.objects if o.type=='MESH')
 glb=os.path.join(OUT,'stadiumx_v2.glb'); bpy.ops.export_scene.gltf(filepath=glb,export_format='GLB',use_selection=True,export_apply=True,export_materials='EXPORT')
 if not os.path.exists(glb) or not os.path.getsize(glb):raise RuntimeError('GLB missing or empty')
 log(f'GLB_EXPORT_OK {os.path.getsize(glb)} bytes')
except Exception:log('ERROR\n'+traceback.format_exc());raise
