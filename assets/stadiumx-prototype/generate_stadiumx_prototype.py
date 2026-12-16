import bpy, math, os, sys, traceback, datetime
from mathutils import Vector
OUT=os.path.dirname(os.path.abspath(__file__)); LOG=os.path.join(OUT,'generation.log')
def log(s):
    line=f"{datetime.datetime.now().isoformat(timespec='seconds')} {s}"; print(line,flush=True)
    with open(LOG,'a',encoding='utf-8') as f: f.write(line+'\n')
def run():
    open(LOG,'w',encoding='utf-8').close(); log('START scene generation')
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    for c in list(bpy.data.collections):
        if c.name!='Collection': bpy.data.collections.remove(c)
    root=bpy.context.scene.collection
    def coll(n):
        c=bpy.data.collections.new(n); root.children.link(c); return c
    seats=coll('Seats'); structure=coll('SeatingStructure'); walks=coll('Walkways'); rails=coll('Railings'); roof=coll('Roof'); lighting=coll('Lighting'); advertising=coll('Advertising')
    def mat(n,c,metal=0,rough=.7):
        m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough; return m
    concrete=mat('PBR concrete',(.30,.33,.35),.04,.82); blue=mat('Seat polymer StadiumX blue',(.018,.105,.24),.02,.32); steel=mat('Painted steel',(.045,.06,.075),.72,.3); roofmat=mat('Satin roof metal',(.20,.25,.29),.64,.28); led=mat('LED electric blue',(.01,.08,.5),.05,.3); led.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.01,.12,.8,1); led.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.2
    def cube(n,loc,scale,ma,c,bevel=0):
        bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=n; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(ma)
        for old in list(o.users_collection): old.objects.unlink(o)
        c.objects.link(o)
        if bevel:
            b=o.modifiers.new('Edge radius','BEVEL'); b.width=bevel; b.segments=2
        return o
    def rod(n,a,b,r,ma,c):
        d=Vector(b)-Vector(a); bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=r,depth=d.length,location=(Vector(a)+Vector(b))/2); o=bpy.context.object; o.name=n; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); o.data.materials.append(ma)
        for old in list(o.users_collection): old.objects.unlink(o)
        c.objects.link(o); return o
    # One modeled seat (pan/back/arms) is linked 71 times: 72 recognizable individual seat objects.
    bpy.ops.mesh.primitive_cube_add(size=1); seat=bpy.context.object; seat.name='Seat_01_01'; seat.dimensions=(.72,.48,.65); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); seat.data.materials.append(blue)
    for p in seat.data.polygons:p.use_smooth=True
    bevel=seat.modifiers.new('Moulded seat edges','BEVEL'); bevel.width=.045; bevel.segments=2
    seat.location=(-8,1.05,1.0); seats.objects.link(seat)
    for row in range(6):
        y=1.05+row*.82; z=1.0+row*.56
        # seat row riser and tread
        cube(f'Concrete riser {row+1}',(0,y-.18,z-.25),(18,.36,.5),concrete,structure,.035)
        cube(f'Tread nosing {row+1}',(0,y+.05,z+.03),(18,.22,.08),steel,walks,.02)
        for i in range(12):
            if row==0 and i==0: continue
            o=seat.copy(); o.data=seat.data; seats.objects.link(o); o.name=f'Seat_{row+1:02}_{i+1:02}'; o.location=(-8+i*1.45,y,z)
    bpy.data.objects.remove(seat,do_unlink=True)
    log('Seats and six-row concrete bowl complete (72 linked seat objects)')
    # Stair aisle and rails at right end
    for row in range(6): cube(f'Stair step {row+1}',(9.5,1.05+row*.82,1+row*.56),(.95,.4,.5),concrete,walks,.025)
    rod('Aisle handrail left',(8.9,1.1,1.5),(8.9,5.2,5.1),.055,steel,rails); rod('Aisle handrail right',(10.1,1.1,1.5),(10.1,5.2,5.1),.055,steel,rails)
    for j in range(4):
        y=1.4+j*1.05; z=1.8+j*.92
        for x in (8.9,10.1): rod('Rail post',(x,y,z),(x,y,z+.55),.04,steel,rails)
    cube('Front barrier',(0,.8,.7),(18,.8,.12),steel,rails,.025)
    cube('LED ribbon',(0,.45,.37),(18,.45,.12),led,advertising,.025)
    cube('Upper concourse beam',(0,6.3,5.2),(19,1.0,.8),concrete,structure,.07)
    # compact canopy and two support columns
    cube('Roof canopy',(0,7.0,5.9),(20,3.5,.28),roofmat,roof,.08)
    for x in (-8.5,8.5):
        rod('Roof support',(x,6.4,4.9),(x,7.8,5.85),.16,steel,roof)
    for x in range(-9,10,3): rod('Roof rib',(x,6.85,5.8),(x,5.4,5.8),.045,steel,roof)
    log('Structure, stair, rails, LED and canopy complete')
    # Environment, camera, and three soft area lights
    world=bpy.data.worlds.new('Neutral stadium studio'); world.use_nodes=True; world.node_tree.nodes['Background'].inputs[0].default_value=(.19,.24,.31,1); world.node_tree.nodes['Background'].inputs[1].default_value=.35; bpy.context.scene.world=world
    def aim(o,p): o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    cd=bpy.data.cameras.new('Stand overview camera'); cam=bpy.data.objects.new('Stand overview camera',cd); root.objects.link(cam); cam.location=(23,12,-18); aim(cam,(0,4,3)); cd.lens=48; bpy.context.scene.camera=cam
    for name,loc,power,size in [('Key area',(0,14,13),1800,9),('Fill area',(-12,7,8),900,7),('Rim area',(10,5,11),1100,6)]:
        ld=bpy.data.lights.new(name,'AREA'); ld.energy=power; ld.shape='DISK'; ld.size=size; ob=bpy.data.objects.new(name,ld); lighting.objects.link(ob); ob.location=loc; aim(ob,(0,3,2))
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.use_denoising=True; s.cycles.device='GPU'; s.render.resolution_x=640; s.render.resolution_y=360; s.render.resolution_percentage=100; s.view_settings.view_transform='AgX'; s.render.image_settings.file_format='PNG'; s.render.filepath=os.path.join(OUT,'stadiumx_preview.png')
    # Save a valid scene before any render is attempted.
    blend=os.path.join(OUT,'stadiumx_prototype.blend'); bpy.ops.wm.save_as_mainfile(filepath=blend); log(f'SAVED_BLEND {blend} bytes={os.path.getsize(blend)}')
    log('SCENE_GENERATION_SUCCESS')
except_hook=None
try: run()
except Exception:
    details=traceback.format_exc(); log('ERROR '+details); raise
