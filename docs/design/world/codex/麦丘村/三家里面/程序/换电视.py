# 11051 客厅（S1）重新做完以后再跑一次：把 S1-071 换成现代平板电视。位置、方向和占的地方照原来那台。
# python3 换电视.py <三家里面 文件夹> <共用/装修/东西 文件夹>
import sys,os,re,json,struct,io,numpy as np
from PIL import Image
T=sys.argv[1].rstrip('/')+'/';IT=sys.argv[2].rstrip('/')+'/';R=T+'模型/rooms/';S=R+'shared/';NM='现代电视和矮柜';SRC=IT+'地_现代小电视和矮柜'
WOOD,DOOR,TRIM='#8a6443','#ede2c6','#8a6443'      # 跟这间别的木头同一种棕
hx=lambda s:np.array([int(s[i:i+2],16)/255 for i in(1,3,5)]);l2s=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-9,1)**(1/2.4)-.055)
b=open(SRC+'.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
def acc(i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];d={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);x=np.frombuffer(B,d,a['count']*k,o).reshape(-1,k);return x/(65535 if d=='<u2' and k>1 else 255 if d=='u1' and k>1 else 1)
os.makedirs(S+'tex',exist_ok=True)
part={'木':[],'漆':[]};tone=[]
for nd in j['nodes']:
    if 'mesh' not in nd or nd['name'].startswith('屏幕_') and nd['name']!='屏幕_关': continue
    for p in j['meshes'][nd['mesh']]['primitives']:
        m=j['materials'][p['material']]['name'];a=p['attributes'];P=acc(a['POSITION'])+nd.get('translation',[0,0,0]);N=acc(a['NORMAL']);U=acc(a['TEXCOORD_0']);F=acc(p['indices']).astype(int).reshape(-1,3)
        if m.startswith('换图'): part['木'].append((P,N,U,F));continue
        C=acc(a['COLOR_0'])[:,:3] if 'COLOR_0' in a else np.ones((len(P),3));ids=[]
        for c in np.round(C,4):
            c=tuple(c)
            if c not in tone: tone.append(c)
            ids.append(tone.index(c))
        part['漆'].append((P,N,np.array(ids),F))
k=len(tone);im=np.zeros((32,32*k,3))
for i,c in enumerate(tone): im[:,32*i:32*i+32]=l2s(np.array(c))
Image.fromarray((im*255).round().astype('u1')).save(S+f'tex/{NM}_漆.png')
w=np.asarray(Image.open(SRC+'_t0_权.png').convert('RGB'))/255.;u=np.asarray(Image.open(SRC+'_t0_底.png').convert('RGB'))/255.
A=np.clip(u+(w[...,:1]*hx(WOOD)+w[...,1:2]*hx(DOOR)+w[...,2:3]*hx(TRIM))*1.275,0,1);Image.fromarray((A*255).round().astype('u1')).resize((512,512),3).save(S+f'tex/{NM}_木.png')
lo,hi=np.full(3,9.),np.full(3,-9.);nf=0
for q,L in part.items():
    o=[f'o {NM}_{q}'];f=[];t=0
    for P,N,U,F in L:
        P=P+[0,0,.212];lo=np.minimum(lo,P.min(0));hi=np.maximum(hi,P.max(0));U=np.stack([(U+.5)/k,np.full(len(U),.5)],1) if U.ndim==1 else U
        o+=['v %.5f %.5f %.5f'%tuple(x) for x in P];f.append((t,F));t+=len(P);nf+=len(F)
    o+=['vt %.5f %.5f'%(x[0],1-x[1]) for P,N,U,F in L for x in(np.stack([(U+.5)/k,np.full(len(U),.5)],1) if U.ndim==1 else U)]
    o+=['vn %.4f %.4f %.4f'%tuple(x) for P,N,U,F in L for x in N]+['s off']
    o+=['f '+' '.join(f'{i+t+1}/{i+t+1}/{i+t+1}' for i in x) for t,F in f for x in F]
    open(S+f'mesh/{NM}_{q}.obj','w').write('\n'.join(o)+'\n')
    m=open(S+'mat/oaktop.tres').read();m=re.sub(r'\[ext_resource[^\n]*oaktop_n.png[^\n]*\n','',m);m=re.sub(r'shader_parameter/normal_tex[^\n]*\n','',m)
    m=m.replace('tex/oaktop.png',f'tex/{NM}_{q}.png').replace('resource_name = "oaktop"',f'resource_name = "{NM}_{q}"');m=re.sub(r'normal_depth = [\d.]+','normal_depth = 0.0',m);m=re.sub(r'gloss = [\d.]+','gloss = '+('0.3' if q=='漆' else '0.0'),m);open(S+f'mat/{NM}_{q}.tres','w').write(m)
s=hi-lo;c=(hi+lo)/2;E='[ext_resource type="%s" path="res://rooms/shared/%s" id="%s"]\n'
open(S+f'obj/{NM}.tscn','w').write('[gd_scene format=3]\n\n'+E%('ArrayMesh',f'mesh/{NM}_木.obj','1')+E%('ArrayMesh',f'mesh/{NM}_漆.obj','2')+E%('Material',f'mat/{NM}_木.tres','3')+E%('Material',f'mat/{NM}_漆.tres','4')+f'''
[sub_resource type="BoxShape3D" id="Box_1"]
size = Vector3({s[0]:.4f}, {s[1]:.4f}, {s[2]:.4f})

[node name="{NM}" type="Node3D"]

[node name="木" type="MeshInstance3D" parent="."]
mesh = ExtResource("1")
surface_material_override/0 = ExtResource("3")

[node name="漆" type="MeshInstance3D" parent="."]
mesh = ExtResource("2")
surface_material_override/0 = ExtResource("4")

[node name="碰撞" type="StaticBody3D" parent="."]

[node name="盒" type="CollisionShape3D" parent="碰撞"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, {c[0]:.4f}, {c[1]:.4f}, {c[2]:.4f})
shape = SubResource("Box_1")
''')
f=R+'maiqiu_11051/S1_living/S1_living.tscn';t=open(f).read();old=re.findall(r'木壳电视[^"./]*',t)
if old: t=t.replace(old[0],NM);open(f,'w').write(t)
f=S+'room.gd';t=open(f).read();a='var m: Material = n.mesh.surface_get_material(i)\n';
if a in t: open(f,'w').write(t.replace(a,'var m: Material = n.get_surface_override_material(i) if n.get_surface_override_material(i) else n.mesh.surface_get_material(i)\n',1))
for d in('obj','mesh'):
    for g in os.listdir(S+d):
        if g.startswith('木壳电视'): os.remove(S+d+'/'+g)
print('面',nf,'大小',(s*1000).round().astype(int).tolist(),'中心',c.round(3).tolist(),'色',len(tone))
