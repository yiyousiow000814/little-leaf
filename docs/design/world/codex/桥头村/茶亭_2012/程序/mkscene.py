# 场景文件：把每一件摆好，碰撞写成盒子
import math,sys
OUT=sys.argv[1]
P=['house_body','house_roof','door_M1','shop_cloth','front_steps','front_paving','gravel','counters','stools','pots','table_A','table_B']
import os
NM=os.path.basename(OUT)
if os.path.exists(OUT+'/climber.glb'):P.append('climber')
X=['window_rooms','far','wall_shadow','roof_shadow']
B=[]   # 名, 中心(设计坐标 x,y 往屋里,z), 尺寸(x,y,z), 绕竖轴, 绕 x 的坡, 绕 y 的坡
def b(n,x0,x1,y0,y1,z0,z1):B.append((n,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0)))
b('wall_S_left',-5.4,3.66,0,.2,-1.1,5.7);b('wall_S_right',4.66,5.4,0,.2,-1.1,5.7);b('wall_S_over_door',3.66,4.66,0,.2,2.15,5.7)
b('wall_N',-5.4,5.4,9.4,9.6,-1.1,5.7);b('wall_W',-5.4,-5.2,0,9.6,-1.1,8.);b('wall_E',5.2,5.4,0,9.6,-1.1,8.)
b('floor',-5.2,5.2,.0,9.4,-.3,0.)
b('counter_out_1',-4.95,-1.75,-.42,.2,.72,.84);b('counter_out_2',-1.05,2.15,-.42,.2,.72,.84)
for k,(y1,d) in enumerate(((0.,.40),(-.40,.32))):b(f'step_{k+1}',3.35,4.97,y1-d,y1,-.6,-.181*k)
for i,x in enumerate((-3.90,-2.80,0.0,1.10)):b(f'stool_{i+1}',x-.18,x+.18,-.75,-.39,-.335,.50)
b('pot_1',5.05,5.55,-.65,-.15,-.37,.1);b('pot_2',2.78,3.18,-.6,-.2,-.35,.0);b('chimney',1.46,2.26,5.3,6.1,8.6,11.1)
T=[]
for n,x,y,a,z in(('table_A',10.23,.98,.12,-.385),('table_B',7.62,3.10,.35,-.515)):
    T.append((n,(x,y,z+.37),(2.,.76,.78),a));
    for q in(-1,1):T.append((f'{n}_bench_{"a" if q<0 else "b"}',(x-math.sin(a)*q*.72,y+math.cos(a)*q*.72,z+.23),(1.9,.24,.47),a))
import numpy as np,json
exec(open('/茶亭/level.py').read().replace('FR[','_F[')) if 0 else None
sz=lambda x:float(np.interp(x,[-5.4,-4.,0.,4.1,5.,8.],[-.30,-.31,-.35,-.38,-.39,-.40]));sw=lambda x:float(np.interp(x,[-4.76,2.91,9.78],[-1.63,-2.79,-3.70]))
C=[]   # 凸块：铺地和碎石坡
xs=[-5.35,-4.,-2.,0.,2.,4.1,5.38]
for i in range(6):
    p=[]
    for x in xs[i:i+2]:
        for y in(0.,sw(x)+.01):
            z=sz(x)+.004+(.02 if y==0. else 0.);p+=[(x,y,z),(x,y,z-.35)]
    C.append((f'paving_{i+1}',p))
C.append(('gravel_ramp',[(x,y,z) for y in(-3.05,-.3) for x,z in((5.3,-.372),(5.5,-.375),(7.3,-.57),(7.3,-.9),(5.3,-.9))]))
g=['[gd_scene load_steps=%d format=3]\n'%(2+len(P)+len(X)+len(B)+len(T)+len(C)),'[ext_resource type="Script" path="res://maiqiu_houses/house.gd" id="s"]']
for n in P+X:g.append(f'[ext_resource type="PackedScene" path="res://qiaotou_houses/{NM}/{n}.glb" id="{n}"]')
g.append('')
v=lambda p:f'{p[0]:.4f}, {p[2]:.4f}, {-p[1]:.4f}'
for q in B+T:g.append(f'[sub_resource type="BoxShape3D" id="{q[0]}"]\nsize = Vector3({q[2][0]:.4f}, {q[2][2]:.4f}, {q[2][1]:.4f})\n')
for n,p in C:g.append(f'[sub_resource type="ConvexPolygonShape3D" id="{n}"]\npoints = PackedVector3Array({", ".join(v(q) for q in p)})\n')
g.append('''[node name="House2012" type="Node3D"]
script = ExtResource("s")
world_position = Vector3(7762, 78.72, 5035.3)
world_rotation_y = 144.386
leaves = {"M1": ["door_M1", 86.0, 1.0, 2.15, false]}
spill = PackedVector3Array(-3.35, 1.7, 0.75, 0.55, 1.7, 0.75, 6.15, 1.5, -4.8, 6.15, 1.5, -8, -6.15, 1.5, -4.8)
small_things = PackedStringArray("stools", "pots", "gravel", "table_A", "table_B")

[node name="Outside" type="Node3D" parent="."]
''')
for n in P:
    g.append(f'[node name="{n}" parent="Outside" instance=ExtResource("{n}")]'+('\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 3.66, 0, -0.125)' if n=='door_M1' else '')+'\n')
for n in X:g.append(f'[node name="{n}" parent="." instance=ExtResource("{n}")]\n')
g.append('[node name="collision" type="StaticBody3D" parent="."]\n')
for q in B:g.append(f'[node name="{q[0]}" type="CollisionShape3D" parent="collision"]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, {v(q[1])})\nshape = SubResource("{q[0]}")\n')
for n,c,s,a in T:co,si=math.cos(a),math.sin(a);g.append(f'[node name="{n}" type="CollisionShape3D" parent="collision"]\ntransform = Transform3D({co:.5f}, 0, {si:.5f}, 0, 1, 0, {-si:.5f}, 0, {co:.5f}, {v(c)})\nshape = SubResource("{n}")\n')
for n,_ in C:g.append(f'[node name="{n}" type="CollisionShape3D" parent="collision"]\nshape = SubResource("{n}")\n')
open(OUT+'/house_2012.tscn','w').write('\n'.join(g));print('碰撞',len(B)+len(T)+len(C))
