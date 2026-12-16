import bpy, os, traceback, datetime
OUT=os.path.dirname(os.path.abspath(__file__)); LOG=os.path.join(OUT,'generation.log')
def log(x):
 s=f"{datetime.datetime.now().isoformat(timespec='seconds')} {x}"; print(s,flush=True); open(LOG,'a',encoding='utf8').write(s+'\n')
blend=os.path.join(OUT,'stadiumx_prototype.blend')
try:
 bpy.ops.wm.open_mainfile(filepath=blend); s=bpy.context.scene; s.render.filepath=os.path.join(OUT,'stadiumx_preview.png')
 prefs=bpy.context.preferences.addons['cycles'].preferences; prefs.compute_device_type='CUDA'; prefs.get_devices(); dev=[d for d in prefs.devices if d.type=='CUDA']
 log('CUDA devices: '+', '.join(d.name for d in dev))
 for d in prefs.devices:d.use=(d.type=='CUDA')
 if not dev: raise RuntimeError('No CUDA device enumerated')
 s.cycles.device='GPU'
 try:
  bpy.ops.render.render(write_still=True); log('CUDA_RENDER_SUCCESS')
 except Exception as e:
  log('CUDA_RENDER_FAILED '+repr(e)+'; retry CPU'); s.cycles.device='CPU'; bpy.ops.render.render(write_still=True); log('CPU_RENDER_SUCCESS')
 p=os.path.join(OUT,'stadiumx_preview.png');
 if not os.path.exists(p) or os.path.getsize(p)==0: raise RuntimeError('PNG missing or empty after render')
 # Save rendered settings/state into project, then export mesh + camera + lights.
 bpy.ops.wm.save_as_mainfile(filepath=blend)
 bpy.ops.object.select_all(action='DESELECT')
 for o in s.objects:
  if o.type in {'MESH','CAMERA','LIGHT'}: o.select_set(True)
 bpy.context.view_layer.objects.active=next(o for o in s.objects if o.type=='MESH')
 bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'stadiumx_prototype.glb'),export_format='GLB',use_selection=True,export_apply=True,export_materials='EXPORT')
 glb=os.path.join(OUT,'stadiumx_prototype.glb')
 if not os.path.exists(glb) or os.path.getsize(glb)==0: raise RuntimeError('GLB missing or empty')
 log(f'GLB_EXPORT_SUCCESS bytes={os.path.getsize(glb)}')
except Exception:
 log('ERROR '+traceback.format_exc()); raise
