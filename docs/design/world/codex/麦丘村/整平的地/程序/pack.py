# 把算好的地方装进交付文件夹；每个地方一个可以直接打开的场景
import sys,os,shutil,json
D='/mnt/project-files/story/整平的地/数据';S='/tmp/lv/data'
L=sys.argv[1:] or open('/tmp/lv/places.txt').read().split();done=[]
for p in L:
    l=f'/tmp/lv/rb/{p}.log'
    if not os.path.exists(l) or open(l).read().strip().split('\n')[-1]!='0':continue
    d=f'{D}/{p}';os.makedirs(d,exist_ok=True)
    for f in os.listdir(f'{S}/{p}'):
        if f.endswith('.npz') or '11090' in f:continue
        a,b=f'{S}/{p}/{f}',f'{d}/{f}'
        if not os.path.exists(b) or os.path.getmtime(a)>os.path.getmtime(b) or os.path.getsize(a)!=os.path.getsize(b):shutil.copyfile(a,b)
    R='res://整平/';mo=sorted(f for f in os.listdir(d) if f.startswith('整平_') and f.endswith('.glb'));src=set(os.listdir(f'{S}/{p}'))
    for f in [m for m in mo if m not in src]:os.remove(f'{d}/{f}')
    mo=[m for m in mo if m in src];b=os.path.exists(f'{S}/{p}/重复件.bin')
    open(d+'/整平.tscn','w').write(f'''[gd_scene load_steps={6+len(mo)} format=3]

[ext_resource type="Script" path="{R}共用/整平场景.gd" id="1"]
[ext_resource type="PackedScene" path="{R}{p}/整平.glb" id="2"]
[ext_resource type="PackedScene" path="{R}共用/重复件形状.glb" id="3"]
[ext_resource type="Shader" path="res://maiqiu_houses/materials/yard.gdshader" id="4"]
[ext_resource type="Shader" path="res://maiqiu_houses/materials/leaf.gdshader" id="5"]
'''+''.join(f'[ext_resource type="PackedScene" path="{R}{p}/{m}" id="{6+i}"]\n' for i,m in enumerate(mo))+f'''
[node name="整平_{p}" type="Node3D"]
script = ExtResource("1")
模型 = ExtResource("2")
'''+('更多模型 = Array[PackedScene](['+', '.join(f'ExtResource("{6+i}")' for i in range(len(mo)))+'])\n' if mo else '')+(f'重复件 = "{R}{p}/重复件.bin"\n' if b else '')+'形状 = ExtResource("3")\n明暗 = ExtResource("4")\n叶子 = ExtResource("5")\n');done.append(p)
os.makedirs(D+'/共用',exist_ok=True)
for f in os.listdir('/tmp/lv/shared'):shutil.copyfile('/tmp/lv/shared/'+f,D+'/共用/'+f)
print(len(done),'还没有',[p for p in L if p not in done])
