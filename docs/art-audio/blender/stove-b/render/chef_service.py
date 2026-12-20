import bpy,json,math
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
root=Path.cwd()
crew=root/'game/assets/furniture/kitchen/crew'
bpy.ops.import_scene.gltf(filepath=str(crew/'rabbit.glb.bin'),bone_heuristic='BLENDER')
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
scene=bpy.context.scene
# Animate in game units, forward along -Y. The exported targets drive all species.
rig.scale*=1.203475
scene.render.fps=24
scene.frame_start=1
scene.frame_end=36+1080
def control(name):
    ob=bpy.data.objects.new(name,None)
    scene.collection.objects.link(ob)
    ob.empty_display_type='SPHERE'
    ob.empty_display_size=1.6
    return ob
right,left,body,grip=[control(n) for n in ('Grip.R','Cast.L','LeanTurnNod','Pan travel')]
for side,target in [('R',right),('L',left)]:
    c=rig.pose.bones['Fore.'+side].constraints.new('IK')
    c.target=target
    c.chain_count=2
    c.use_stretch=False
def key(obj,f,xyz):
    obj.location=xyz
    obj.keyframe_insert(data_path='location',frame=f)
def pose(f,r,l,angles,travel=0):
    key(right,f,(r[0],-r[2],r[1]))
    key(left,f,(l[0],-l[2],l[1]))
    key(body,f,angles)
    key(grip,f,(travel,0,0))
    for name,rot in [('Body',(angles[0],0,angles[1])),('Head',(angles[2],0,0))]:
        b=rig.pose.bones[name]
        b.rotation_mode='XYZ'
        b.rotation_euler=rot
        b.keyframe_insert('rotation_euler',frame=f)
rest=(-20,30,2)
openhand=(20,30,2)
hold=(-21.6,36.5,23.1)
loose=(18,31,6)
watch=(.32,.24,.11)
def plant(f):pose(f,hold,loose,watch)
pose(1,rest,openhand,(0,0,0))
pose(7,(-16,33,9),(16,34,9),(.10,.02,.08))
pose(14,(-10,43,20),(10,44,20),(.23,.02,.16))
pose(19,(-14,40,20),(15,41,18),(.14,0,.11))
pose(26,(-12,28,10),(18,32,8),(.29,.29,.13))
pose(30,(-12,27,10),loose,(.27,.38,.15))
plant(37)
# Each pressure cycle has its own timing and weight. No lid lifting.
for k in range(6):
    t=37+187.2*k
    plant(t)
    start=t+[20,52,31,16,50,22][k]
    for i,v in enumerate([0,-1.8,2.6,-1.3,1.4,0] if k%2==0 else [0,-1.45,2.3,0]):
        pose(start+i*(6+k%3),(hold[0],hold[1],hold[2]+v),(17,32+v,7-v),(.32+.035*v,.25-.022*v,.12+.02*v),v)
    if k in (1,3):
        pose(t+90,(-11,28,10),loose,(.31,.34,.13))
        pose(t+102,(-11,28,10),loose,(.28,.29,.14))
    plant(t+113)
    if k==5:break
    pose(t+129,hold,(15,34,9),(.31,.23,.17))
    pose(t+143,hold,(18,40,11),(.28,.26,-.05))
    pose(t+161,hold,(17,35,9),(.30,.23,.06))
plant(1074)
pose(1085,(-5,27,10),loose,(.29,.27,.15))
pose(1092,(-6,27,10),(16,34,10),(.28,.29,.11))
pose(1105,(-11,42,19),(11,42,19),(.19,.02,.09))
pose(1111,(-16,41,18),(16,41,18),(.12,0,.05))
pose(1117,(-18,39,15),(18,39,15),(.10,0,.06))
for ob in [right,left,body,grip,rig]:
    for fc in ob.animation_data.action.fcurves:
        for pt in fc.keyframe_points:pt.handle_left_type=pt.handle_right_type='AUTO_CLAMPED'
rows=[]
for f in range(1,1118):
    scene.frame_set(f)
    row=[]
    for obj in [right,left]:
        x,y,z=obj.location
        row.extend([x,z,-y])
    rows.append([round(v,4) for v in [*row,*body.location,grip.location.x]])
(crew/'cook.json').write_text(json.dumps(rows,separators=(',',':')))
scene.frame_set(37)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).with_name('Chef-Service.blend')))
