"""Compare every dynamic transform in the saved review timeline to the current native output."""
import bpy,csv,math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
scene=bpy.context.scene
assert bpy.data.objects['page'].rotation_mode=='YXZ'
curves={}
def read(key,prop,t):
    obj=bpy.data.objects[key]
    if key not in curves:
        action=obj.animation_data.action
        curves[key]={(c.data_path,c.array_index):c for c in action.fcurves}
    cs=curves[key]
    return tuple(cs[prop,i].evaluate(t) if (prop,i) in cs else getattr(obj,prop)[i] for i in range(3))
n=0
with (root/'Saved/Review/Motion.csv').open() as f:
    for frame,stage,key,*r in csv.reader(f):
        x,y,z,yaw,pitch,size,show,length=map(float,r)
        t=int(frame)+1
        for prop,expected in [('location',(x,-y,z)),('rotation_euler',(-math.radians(10.758) if key=='page' else 0,-math.radians(pitch),-math.radians(yaw))),('scale',(size*show,size*show,size*show*length))]:
            actual=read(key,prop,t)
            assert max(abs(a-b) for a,b in zip(actual,expected))<1.e-4, (t,key,prop,actual,expected)
        n+=1
assert n==scene.frame_end*108
print('PASS',n,'transforms')
