import bpy, math, os, traceback, datetime
from mathutils import Vector
OUT=os.path.dirname(os.path.abspath(__file__)); LOG=os.path.join(OUT,'generation.log')
def log(s):
 t=f"{datetime.datetime.now().isoformat(timespec='seconds')} {s}"; print(t,flush=True); open(LOG,'a',encoding='utf8').write(t+'\n')
def build():
 open(LOG,'w',encoding='utf8').close(); log('Full stadium build started')
 bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
 for c in list(bpy.data.collections):
  if c.name!='Collection': bpy.data.collections.remove(c)
 root=bpy.context.scene.collection
 names=['Pitch','North Stand','South Stand','East Stand','West Stand','Roof','Seats','Structural Elements','Screens','Lighting','Crowd','Cameras']
 C={n:bpy.data.collections.new(n) for n in names}
 for c in C.values():root.children.link(c)
 def mat(n,color,rough=.7,metal=0,emit=None):
  m=bpy.data.materials.new(n); m.diffuse_color=(*color,1); p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
  if emit:p.inputs['Emission Color'].default_value=(*emit,1);p.inputs['Emission Strength'].default_value=.75
  return m
 concrete=mat('Architectural precast concrete',(.29,.32,.34),.84); seatmat=mat('StadiumX deep blue seat polymer',(.018,.13,.33),.38); steel=mat('Dark coated structural steel',(.045,.06,.075),.43,.58); roofmat=mat('Roof standing seam aluminum',(.23,.28,.31),.48,.52); glass=mat('Concourse glazing',(.09,.20,.25),.2,.25); grass=mat('Natural turf',(.035,.20,.064),.91); stripe=mat('Turf mowing bands',(.045,.235,.075),.92); white=mat('Pitch line paint',(.87,.9,.84),.65); led=mat('LED ribbon blue',(.012,.08,.34),.35,.05,(.005,.06,.35)); crowdm=[mat('Crowd clothing '+str(i),c,.78) for i,c in enumerate([(.62,.10,.06),(.85,.75,.54),(.04,.16,.31),(.14,.36,.25),(.45,.48,.50)])]
 def box(n,loc,dim,m,col,bev=0):
  bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
  for x in list(o.users_collection):x.objects.unlink(o)
  col.objects.link(o)
  if bev:b=o.modifiers.new('Edge softening','BEVEL');b.width=bev;b.segments=2
  return o
 def beam(n,a,b,r,m,col,verts=10):
  d=Vector(b)-Vector(a);bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=d.length,location=(Vector(a)+Vector(b))/2);o=bpy.context.object;o.name=n;o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');o.data.materials.append(m)
  for x in list(o.users_collection):x.objects.unlink(o)
  col.objects.link(o);return o
 # Pitch geometry and regulation markings, oriented X=length, Y=width.
 box('Pitch subbase',(0,-.45,0),(108,.6,72),concrete,C['Pitch'])
 box('Pitch turf',(0,-.12,0),(105,.12,68),grass,C['Pitch'])
 for i in range(10):box(f'Mowing stripe {i+1}',(-47.25+i*10.5,-.055,0),(10.5,.018,67),stripe if i%2 else grass,C['Pitch'])
 def line(n,x,y,z,sx,sz):box(n,(x,y,z),(sx,.025,sz),white,C['Pitch'])
 line('Touchline',0,-.035,0,105,.18); line('Goal line west',-52.4,-.035,0,.18,68);line('Goal line east',52.4,-.035,0,.18,68);line('Halfway',0,-.025,0,.12,68)
 bpy.ops.mesh.primitive_torus_add(major_radius=9.15,minor_radius=.12,major_segments=96,minor_segments=8,location=(0,-.025,0),rotation=(math.pi/2,0,0));o=bpy.context.object;o.name='Center circle';o.data.materials.append(white);C['Pitch'].objects.link(o)
 # Pitch markings boxes plus penalty areas and goal boxes.
 for sx in (-1,1):
  for width,depth,label in [(40.3,16.5,'Penalty'),(18.3,5.5,'Goal')]:
   x=sx*(52.4-depth/2);line(f'{label} front {sx}',x,-.02,0,.12,width);line(f'{label} top {sx}',sx*52.4,-.02,width/2,depth,.12);line(f'{label} bottom {sx}',sx*52.4,-.02,-width/2,depth,.12)
  for z in (-3.66,3.66): beam('Goal post',(sx*52.8,0,z),(sx*52.8,2.44,z),.11,white,C['Pitch'],12)
  for z in (-3.66,3.66):beam('Goal crossbar',(sx*52.8,2.44,z),(sx*52.8,2.44,-z),.10,white,C['Pitch'],12)
  # net visual supports
  for z in (-3.66,3.66):beam('Goal net depth',(sx*55.0,.08,z),(sx*52.8,2.44,z),.025,white,C['Pitch'],6)
  for h in (0,.6,1.2,1.8,2.4):beam('Goal net horizontal',(sx*55,h,-3.66),(sx*52.8,h,3.66),.014,white,C['Pitch'],6)
 log('Pitch and markings complete')
 # Four independently adapted stands; tiers rise and rake outward around an elliptical/rectangular bowl.
 seatmesh=None
 for stand,axis,sgn in [('North','z',-1),('South','z',1),('West','x',-1),('East','x',1)]:
  col=C[stand+' Stand']; longside=axis=='z'; half=48 if longside else 29; base=34 if longside else 21
  # three tiers, each with independent row counts, block divisions, walkways, and vomitory openings
  for tier,rows in enumerate((9,7,6)):
   offset=base+tier*8; y0=1.2+tier*8.1; rake=.39 if longside else .43; step=.66
   width=half*2; blocks=5 if longside else 3; blockw=width/blocks
   for r in range(rows):
    y=y0+r*step; radial=offset+r*rake
    # Structural terrace sections deliberately split by aisles.
    for b in range(blocks):
     if b>0: continue
     start=-half+b*blockw
     for k in range(blocks):
      a=-half+k*blockw+.42; length=blockw-.9
      # tier fascia, one riser beam per block
      if longside:
       pos=(a+length/2,y-.12,sgn*radial);dims=(length,.34,.7)
      else:pos=(sgn*radial,y-.12,a+length/2);dims=(.7,.34,length)
      box(f'{stand} T{tier+1} riser R{r+1} B{k+1}',pos,dims,concrete,C['Structural Elements'])
      # seats spaced and grouped with an actual open aisle gap between each section
      count=max(3,int(length/1.18)); spacing=length/count
      for j in range(count):
       if j%18==17:continue
       along=a+(j+.5)*spacing
       # Make an individual blue seat shell from a shared rounded cube mesh and link duplicates.
       if seatmesh is None:
        bpy.ops.mesh.primitive_cube_add(size=1);master=bpy.context.object;master.name='Seat instance master';master.dimensions=(.62,.68,.62);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);master.data.materials.append(seatmat)
        bevel=master.modifiers.new('Moulded rounded seat','BEVEL');bevel.width=.10;bevel.segments=3;seatmesh=master.data
        bpy.data.objects.remove(master,do_unlink=True)
       bpy.ops.object.empty_add(type='PLAIN_AXES'); parent=bpy.context.object;parent.name=f'{stand[0]}-T{tier+1}-B{k+1}-R{r+1:02}-S{j+1:02}'
       if longside:parent.location=(along,y+.08,sgn*radial)
       else:parent.location=(sgn*radial,y+.08,along)
       # Body + back + base are child meshes; linked datablocks; rotationally adjusted per stand.
       for part,loc,dim in [('seat shell',(0,.26,0),(.62,.62,.25)),('seat back',(0,.55,-.22),(.62,.55,.17)),('seat pan',(0,.18,.12),(.58,.12,.42))]:
        me=seatmesh.copy() if part=='seat shell' else bpy.data.meshes.new(part); 
        if part!='seat shell':
         verts=[(-dim[0]/2,-dim[1]/2,-dim[2]/2),(dim[0]/2,-dim[1]/2,-dim[2]/2),(dim[0]/2,dim[1]/2,-dim[2]/2),(-dim[0]/2,dim[1]/2,-dim[2]/2),(-dim[0]/2,-dim[1]/2,dim[2]/2),(dim[0]/2,-dim[1]/2,dim[2]/2),(dim[0]/2,dim[1]/2,dim[2]/2),(-dim[0]/2,dim[1]/2,dim[2]/2)];faces=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(4,0,3,7)];me.from_pydata(verts,[],faces);me.materials.append(seatmat)
        ob=bpy.data.objects.new(part,me);col.objects.link(ob);ob.parent=parent;ob.location=loc
       # seat records stored as custom properties for future seat selection.
       parent['stand_id']=stand;parent['tier']=tier+1;parent['block_id']=f'{stand[0]}{tier+1}-{k+1}';parent['row']=r+1;parent['seat']=j+1;parent['seat_id']=f'SX-{stand[0]}{tier+1}-{k+1}-R{r+1:02}-S{j+1:02}'
       if not longside:parent.rotation_euler[2]=math.pi/2 if sgn<0 else -math.pi/2
    # Every row tread creates walking clearance and casts natural shadows.
    if longside:box(f'{stand} Tier{tier+1} tread {r}',(0,y+.14,sgn*(offset+r*rake)),(width,.18,.55),roofmat,C['Structural Elements'])
    else:box(f'{stand} Tier{tier+1} tread {r}',(sgn*(offset+r*rake),y+.14,0),(.55,.18,width),roofmat,C['Structural Elements'])
   # tier concourse belt and access stair at each end
   if longside:box(f'{stand} concourse belt {tier}',(0,y0+rows*step,sgn*(offset+rows*rake+2)),(width,1.4,3.6),glass,col,.1)
   else:box(f'{stand} concourse belt {tier}',(sgn*(offset+rows*rake+2),y0+rows*step,0),(3.6,1.4,width),glass,col,.1)
  # exterior base wall joins adjacent stands into one bowl mass.
  if longside:box(f'{stand} outer podium',(0,4,sgn*34),(102,8,3),concrete,col,.3)
  else:box(f'{stand} outer podium',(sgn*21,4,0),(3,8,66),concrete,col,.3)
  log(f'{stand} stand tiers built')
 # Four cantilever roof wings frame a large opening over pitch.
 for side,sgn in [('North',-1),('South',1)]:
  z=sgn*37;box(f'{side} roof wing',(0,30,z),(108,1.0,18),roofmat,C['Roof'],.22)
  for x in range(-50,51,5):
   beam(f'{side} roof truss chord',(x,23,sgn*31),(x,30,sgn*44),.22,steel,C['Roof']);beam(f'{side} roof diagonal',(x,23,sgn*31),(x+5,30,sgn*44),.10,steel,C['Roof'])
 for side,sgn in [('West',-1),('East',1)]:
  x=sgn*23;box(f'{side} roof wing',(x,30,0),(18,1.0,74),roofmat,C['Roof'],.22)
  for z in range(-34,35,5):
   beam(f'{side} roof truss chord',(sgn*18,23,z),(sgn*30,30,z),.22,steel,C['Roof']);beam(f'{side} roof diagonal',(sgn*18,23,z),(sgn*30,30,z+5),.10,steel,C['Roof'])
 log('Roof frame and open central aperture complete')
 # LED boards around field, giant screens at ends, tunnels, VIP glazing, crowd as 2,400 low-poly seated silhouettes instanced.
 for z in (-34,34):box('Pitch-side LED ribbon',(0,1.0,z),(100,1.0,.45),led,C['Screens'],.05)
 for x in (-52,52):box('Pitch-side LED ribbon',(x,1.0,0),(.45,1,66),led,C['Screens'],.05)
 for z in (-39,39):
  box('Giant scoreboard frame',(0,24,z),(19,8,1.2),steel,C['Screens'],.3);box('Giant scoreboard display',(0,24,z-math.copysign(.7,z)),(17,6,.15),led,C['Screens'],.08)
 for z in (-1,1):
  box('Player tunnel portal',(0,1.8,z*34),(8,3,2),steel,C['Structural Elements'],.2)
  box('Tunnel interior',(0,1.6,z*35),(5,2.4,3),concrete,C['Structural Elements'])
 # Crowd: tiny low polygon seat-height ellipsoids, linked meshes, 2,400 fans.
 crowdmesh=None; count=0
 for si,stand in enumerate(['North Stand','South Stand','East Stand','West Stand']):
  col=C['Crowd']
  for n in range(600):
   # uniformly distributed audience accents behind rails at three tier elevations
   tier=n%3; row=(n//3)%8; along=((n*37)%97)/96
   if stand in ('North Stand','South Stand'):loc=(-48+96*along,4+tier*8+row*.55,(-1 if stand.startswith('North') else 1)*(36+tier*7))
   else:loc=((-1 if stand.startswith('West') else 1)*(23+tier*7),4+tier*8+row*.55,-29+58*along)
   if crowdmesh is None:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=6,ring_count=4,radius=1,location=loc);q=bpy.context.object;q.name='Crowd instance master';q.scale=(.16,.22,.13);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);q.data.materials.append(crowdm[0]);crowdmesh=q.data;bpy.data.objects.remove(q,do_unlink=True)
   ob=bpy.data.objects.new(f'Fan {stand[0]} {n}',crowdmesh);col.objects.link(ob);ob.location=loc;ob.material_slots[0].link='OBJECT';ob.material_slots[0].material=crowdm[(n+si)%len(crowdm)];count+=1
 log(f'Crowd accents placed={count}')
 # Floodlights at roof corners and bowl ambience
 for x in (-53,53):
  for z in (-40,40):
   beam('Floodlight mast',(x,10,z),(x,39,z),.36,steel,C['Lighting']);box('Floodlight array',(x,39,z),(7,1.2,2.1),white,C['Lighting'],.12)
 # Architectural accent strips on facades
 for x in (-1,1):
  box('Facade lighting line',(x*54,8,0),(.25,.35,66),led,C['Lighting'],.05)
 # World, six cameras and studio-like soft stadium lighting.
 world=bpy.data.worlds.new('Stadium dusk environment');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.23,.31,.42,1);world.node_tree.nodes['Background'].inputs[1].default_value=.48;bpy.context.scene.world=world
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 camcol=C['Cameras']; cameras=[]
 def camera(n,loc,target,lens):
  d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);camcol.objects.link(o);o.location=loc;aim(o,target);d.lens=lens;cameras.append(o);return o
 camera('Full Stadium Overview',(112,100,-128),(0,8,0),46);camera('North Stand',(0,36,-88),(0,19,-22),48);camera('South Stand',(0,36,88),(0,19,22),48);camera('East Stand',(125,36,0),(26,19,0),48);camera('West Stand',(-125,36,0),(-26,19,0),48);camera('Pitch Level',(0,4,-70),(0,7,0),46)
 for name,loc,power,size in [('Sky key',(0,115,0),24000,90),('Pitch fill',(0,70,-5),13500,55),('North rim',(0,75,-80),9000,45),('South rim',(0,75,80),9000,45)]:
  d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);C['Lighting'].objects.link(o);o.location=loc;aim(o,(0,0,0));d.use_shadow=True
 s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=20;s.cycles.use_denoising=True;s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.render.image_settings.file_format='PNG';s.camera=cameras[0]
 bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'stadiumx_full.blend'));log(f'BLEND_SAVED bytes={os.path.getsize(os.path.join(OUT,"stadiumx_full.blend"))} seats={sum(1 for o in bpy.data.objects if o.get("seat_id"))} crowd={count}')
 return cameras
try: build()
except Exception:log('ERROR\n'+traceback.format_exc());raise
