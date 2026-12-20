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
right,left,body=[control(n) for n in ('Grip.R','Cast.L','LeanTurnNod')]
for side,target in [('R',right),('L',left)]:
    c=rig.pose.bones['Fore.'+side].constraints.new('IK')
    c.target=target
    c.chain_count=2
    c.use_stretch=False
def key(obj,f,xyz):
    obj.location=xyz
    obj.keyframe_insert(data_path='location',frame=f)
def pose(f,r,l,angles):
    key(right,f,(r[0],-r[2],r[1]))
    key(left,f,(l[0],-l[2],l[1]))
    key(body,f,angles)
    for name,rot in [('Body',(angles[0],0,angles[1])),('Head',(angles[2],0,0))]:
        b=rig.pose.bones[name]
        b.rotation_mode='XYZ'
        b.rotation_euler=rot
        b.keyframe_insert('rotation_euler',frame=f)
rest=(-18,27,3)
loose=(18,27,4)
hold=(-21.8,34.5,19.5)
watch=(.066,.28,.20)
def plant(f):pose(f,hold,loose,watch)
pose(1,rest,loose,(0,0,0))
pose(12,(-18,28,5),loose,(.02,.05,.08))
pose(22,(-20,31,10),loose,(.05,.15,.17))
pose(31,(-22,36,16),loose,(.07,.25,.22))
# Keep the wrist clear of the apron. Follow the simmer with the gaze.
for k in range(6):
    t=37+187.2*k
    plant(t)
    start=t+[20,52,31,16,50,22][k]
    for i,v in enumerate([0,-1.8,2.6,-1.3,1.4,0] if k%2==0 else [0,-1.45,2.3,0]):
        pose(start+i*(6+k%3),hold,(18,27+.25*v,4-.35*v),(.066+.005*v,.28,.20+.018*v))
    # The final cycle hands off to the release at 1074. Replanting
    # at 1086 would pull the paw back onto the handle mid-release.
    if k==5:break
    plant(t+113)
    pose(t+129,hold,loose,(.073,.28,.25))
    pose(t+143,hold,(18,28,6),(.045,.26,.085))
    pose(t+161,hold,loose,(.058,.27,.16))
plant(1074)
# Start drawing the hand back before lifting it off the grip. At full
# reach, lifting first would push the solved wrist toward the stove.
# Hold the same downward gaze as the chest untwists. The runtime
# levels the head during the backward step, after the cloche lands.
pose(1078,(-21.9,35,18.9),loose,(.064,.27,.202))
pose(1084,(-22,37,17),loose,(.06,.24,.206))
pose(1093,(-21,32,10),loose,(.035,.13,.231))
pose(1101,rest,loose,(0,0,.266))
pose(1117,rest,loose,(0,0,.266))
for ob in [right,left,body,rig]:
    for fc in ob.animation_data.action.fcurves:
        for pt in fc.keyframe_points:pt.handle_left_type=pt.handle_right_type='AUTO_CLAMPED'
rows=[]
for f in range(1,1118):
    scene.frame_set(f)
    row=[]
    for obj in [right,left]:
        x,y,z=obj.location
        row.extend([x,z,-y])
    rows.append([round(v,4) for v in [*row,*body.location]])
(crew/'cook.json').write_text(json.dumps(rows,separators=(',',':')))
scene.frame_set(37)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).with_name('Chef-Service.blend')))
