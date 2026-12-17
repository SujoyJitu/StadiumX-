import bpy
from mathutils import Vector
from math import degrees
path=r'C:\Users\Lenovo\OneDrive\Desktop\project\stadiumx\assets\stadiumx-full\stadiumx_full.blend'
bpy.ops.wm.open_mainfile(filepath=path)
print('CAMERAS')
for o in bpy.data.objects:
 if o.type=='CAMERA':print(o.name,'loc',tuple(round(v,2) for v in o.location),'rot',tuple(round(degrees(v),1) for v in o.rotation_euler),'lens',o.data.lens)
print('ROOF')
for c in bpy.data.collections:
 if c.name=='Roof' or 'Stand' in c.name:
  print('COLL',c.name)
  for o in c.objects:
   if any(k in o.name.lower() for k in ('roof','canopy','truss','support','tie')):
    corners=[o.matrix_world@Vector(v) for v in o.bound_box]
    lo=[min(p[i] for p in corners) for i in range(3)];hi=[max(p[i] for p in corners) for i in range(3)]
    print(o.name, 'loc',tuple(round(v,1) for v in o.location),'world',tuple(round(v,1) for v in o.matrix_world.translation),'bounds',tuple(round(v,1) for v in lo),tuple(round(v,1) for v in hi))
print('COLLECTION_COUNTS')
for c in bpy.data.collections:print(c.name,len(c.objects))
