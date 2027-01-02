import json,math,os,shutil,glob,sys
HID=sys.argv[1];X=f'/tmp/w/x{HID}/';D=f'/tmp/gt/maiqiu_houses/house_{HID}/';shutil.rmtree(D,ignore_errors=True);os.makedirs(D)
for f in glob.glob(X+'*.glb'):shutil.copy(f,D)
P=json.load(open(X+'放哪里.json'));S=json.load(open(X+'尺寸.json'));q=S['位置'];x,z=q['门面正中'];rx,rz=q['往右']
ry=math.degrees(math.atan2(-rz,rx))%360
R=f'res://maiqiu_houses/house_{HID}/';sh=('collision','far','roof_shadow','wall_shadow')+(('rail_shadow',) if os.path.exists(X+'rail_shadow.glb') else ())
o=[f'[gd_scene load_steps={len(P)+6} format=3]\n','[ext_resource type="Script" path="res://maiqiu_houses/house.gd" id="s"]']+[f'[ext_resource type="PackedScene" path="{R}{k}.glb" id="{k}"]' for k in dict.fromkeys([*P,*sh])]
L={}
for d in S['门']:
    if d['两截']:L[d['号']+'_下']=['door_'+d['号']+'_down',90.,d['洞宽'],1.05,False];L[d['号']+'_上']=['door_'+d['号']+'_up',90.,d['洞宽'],round(d['扇高']-1.055,3),True]
    else:L[d['号']]=['door_'+d['号'],90.,d['洞宽'],d['扇高'],False]
BH=[q_ for q_ in json.load(open('/tmp/mq/麦丘村.json')) if str(q_['编号'])==HID][0];BX=[(-BH['宽']/2,0,BH['宽']/2,BH['深'])]+[tuple(b['范围']) for b in BH['旁边的块']];SP=[]
for w in S['窗']: # 窗里的光落到窗外 1.2 米，高 1.6 米（跟 11090 第 2 版一样，亮在地上，不亮在墙上）
    b=BX[w.get('块') or 0];c=w['中'];f=w['面'];u,v={'S':(c,b[1]-1.2),'N':(c,b[3]+1.2),'W':(b[0]-1.2,c),'E':(b[2]+1.2,c)}[f];SP.append(f'{u:.2f}, 1.6, {-v:.2f}')
ALIVE={k:P.pop(k) for k in list(P) if k.startswith('flyer_') or k=='vane_swallow'}
LV_=('peck_','nod_','wag_','hang_','wave_','signal_arm');LIVE={k:P.pop(k) for k in list(P) if k.startswith(LV_)}
g=lambda v:'true' if v is True else 'false' if v is False else json.dumps(v,ensure_ascii=False)
o+=['',f'[node name="House{HID}" type="Node3D"]','script = ExtResource("s")',f'world_position = Vector3({x}, {q["一楼地板海拔"]}, {z})',f'world_rotation_y = {ry:.3f}','leaves = {'+', '.join(f'"{k}": [{", ".join(g(e) for e in v)}]' for k,v in L.items())+'}','spill = PackedVector3Array('+', '.join(SP)+')','small_things = PackedStringArray('+', '.join(f'"{k}"' for k in S['东西'])+')','','[node name="Outside" type="Node3D" parent="."]','']
for k,(n,p,r) in P.items():
    a=math.radians(r);c,s=math.cos(a),math.sin(a);o+=[f'[node name="{k}" parent="{"." if k=="window_rooms" else "Outside"}" instance=ExtResource("{k}")]',f'transform = Transform3D({c:.6f}, 0, {s:.6f}, 0, 1, 0, {-s:.6f}, 0, {c:.6f}, {p[0]}, {p[1]}, {p[2]})\n']
for k in sh:o.append(f'[node name="{k}" parent="." instance=ExtResource("{k}")]\n')
SWAY={'wall_vine':(.030,2.6),'flower_box':(.05,.5),'flower_box_1':(.05,.5),'flower_box_2':(.05,.5)};SW={k:SWAY[k] for k in P if k in SWAY}
if SW:
    i=next(k for k,l in enumerate(o) if l.startswith('leaves = '));o[i]+='\nswaying = {'+', '.join(f'"{k}": Vector2({a}, {b})' for k,(a,b) in SW.items())+'}'
if ALIVE: # 会飞的燕子和会转的风向标
    o[0]=o[0].replace(f'load_steps={len(P)+6}',f'load_steps={len(P)+11}');i=next(k for k,l in enumerate(o) if l.startswith('[ext_resource'));o[i+1:i+1]=['[ext_resource type="Script" path="res://maiqiu_houses/swallows.gd" id="alive"]']+[f'[ext_resource type="PackedScene" path="{R}{k}.glb" id="{k}"]' for k in ALIVE]
    v=ALIVE['vane_swallow'][1];o.append('[node name="alive" type="Node3D" parent="Outside"]\nscript = ExtResource("alive")\n');o.append(f'[node name="vane" parent="Outside/alive" instance=ExtResource("vane_swallow")]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, {v[0]}, {v[1]}, {v[2]})\n')
    for n in(1,2,3):
        o.append(f'[node name="bird_{n}" type="Node3D" parent="Outside/alive"]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, {n*2-4}, 5, 5)\n\n[node name="body" parent="Outside/alive/bird_{n}" instance=ExtResource("flyer_body")]\n')
        for s_,x in(('l',-.030),('r',.030)):o.append(f'[node name="wing_{s_}" parent="Outside/alive/bird_{n}" instance=ExtResource("flyer_wing_{s_}")]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, {x}, 0.014, 0.02)\n')
STEAM={'11063':(-3.85,7.02,-6.18),'11064':(-5.0,6.45,-1.35)}   # 一直冒热气的烟囱：烟囱口（X 右、Y 上、Z 往街）
if HID in STEAM:
    o[0]=o[0].replace(f'load_steps={len(P)+6}',f'load_steps={len(P)+7}');i=next(k for k,l in enumerate(o) if l.startswith('[ext_resource'));o.insert(i+1,'[ext_resource type="PackedScene" path="res://maiqiu_houses/chimney_steam.tscn" id="steam"]')
    o.append('[node name="chimney_steam" parent="." instance=ExtResource("steam")]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)\n'%STEAM[HID])
if LIVE: # 会自己动的件：鸡头、狗头、尾巴、毛线、旗、臂板
    import re;o[0]=re.sub(r'load_steps=(\d+)',lambda m:f'load_steps={int(m[1])+len(LIVE)+1}',o[0]);i=next(k for k,l in enumerate(o) if l.startswith('[ext_resource'));o[i+1:i+1]=['[ext_resource type="Script" path="res://maiqiu_houses/living.gd" id="living"]']+[f'[ext_resource type="PackedScene" path="{R}{k}.glb" id="{k}"]' for k in LIVE];o.append('[node name="living" type="Node3D" parent="Outside"]\nscript = ExtResource("living")\n')
    for k,(n,p,r) in LIVE.items():
        a=math.radians(r);c,s=math.cos(a),math.sin(a);o.append(f'[node name="{k}" parent="Outside/living" instance=ExtResource("{k}")]\ntransform = Transform3D({c:.6f}, 0, {s:.6f}, 0, 1, 0, {-s:.6f}, 0, {c:.6f}, {p[0]}, {p[1]}, {p[2]})\n')
seen=set();o=[l for l in o if not(l.startswith('[ext_resource') and (l in seen or seen.add(l)))]   # 同一份资源只列一次
open(D+f'house_{HID}.tscn','w').write('\n'.join(o));print(HID,ry,list(L))
