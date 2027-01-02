# 三家的客厅重新做完以后再跑一次：S1-071 换成现代平板电视，S1-105、T1-061、R1-064 的木收音机换成布面小音箱。位置、方向照原来。
# python3 换电视和音箱.py <三家里面 文件夹> <共用/装修/东西 文件夹>
import sys,os,re,json,struct,numpy as np
from PIL import Image
T=sys.argv[1].rstrip('/')+'/';IT=sys.argv[2].rstrip('/')+'/';R=T+'模型/rooms/';S=R+'shared/'
# 新名字, 用哪一件, 三个颜色, 往前挪, 挡不挡人, 场景, 换掉谁
JOBS=[('现代电视和矮柜','地_现代小电视和矮柜',('#8a6443','#ede2c6','#8a6443'),.212,1,'maiqiu_11051/S1_living/S1_living','木壳电视'),
 ('小音箱_蓝','台_布面音箱',('#5c81a0','#ede2c6','#8a6443'),.090,0,'maiqiu_11051/S1_living/S1_living','收音机'),
 ('小音箱_砖红','台_布面音箱',('#b8694a','#ede2c6','#b98d62'),.090,0,'maiqiu_11084/T1_living_kitchen/T1_living_kitchen','收音机'),
 ('小音箱_绿','台_布面音箱',('#6f9078','#ede2c6','#704d35'),.090,0,'maiqiu_11082/R1_living/R1_living','收音机')]
hx=lambda s:np.array([int(s[i:i+2],16)/255 for i in(1,3,5)]);l2s=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-9,1)**(1/2.4)-.055)
for d in('tex','mat','mesh','obj'): os.makedirs(S+d,exist_ok=True)
def make(NM,item,cs,fwd,solid):
    SRC=IT+item;cs=[hx(c) for c in cs];b=open(SRC+'.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];d={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];x=np.frombuffer(B,d,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k);return x/(65535 if d=='<u2' and k>1 else 255 if d=='u1' and k>1 else 1)
    A_='木' if '电视' in NM else '布';part={A_:[],'漆':[]};tone=[]
    for nd in j['nodes']:
        if 'mesh' not in nd or nd['name'].startswith('屏幕_') and nd['name']!='屏幕_关': continue
        assert not {'rotation','scale','matrix'}&set(nd)
        for p in j['meshes'][nd['mesh']]['primitives']:
            m=j['materials'][p['material']]['name'];a=p['attributes'];P=acc(a['POSITION'])+nd.get('translation',[0,0,0]);N=acc(a['NORMAL']);U=acc(a['TEXCOORD_0']);F=acc(p['indices']).astype(int).reshape(-1,3)
            if m.startswith('换图'): part[A_].append((P,N,U,F));continue
            C=l2s(acc(a['COLOR_0'])[:,:3]) if 'COLOR_0' in a else np.ones((len(P),3));k=np.round(U[:,0]).astype(int);C=C.copy();ids=[]
            for q in(1,2,3): C[k==q]=np.clip(cs[q-1]*U[k==q,1:2],0,1)
            for c in (C*255).round().astype(int).tolist():
                if c not in tone: tone.append(c)
                ids.append(tone.index(c))
            part['漆'].append((P,N,np.array(ids),F))
    k=len(tone);im=np.zeros((16,16*k,3),'u1')
    for i,c in enumerate(tone): im[:,16*i:16*i+16]=c
    Image.fromarray(im).save(S+f'tex/{NM}_漆.png')
    w=np.asarray(Image.open(SRC+'_t0_权.png').convert('RGB'))/255.;u=np.asarray(Image.open(SRC+'_t0_底.png').convert('RGB'))/255.
    A=np.clip(u+(w[...,:1]*cs[0]+w[...,1:2]*cs[1]+w[...,2:3]*cs[2])*1.275,0,1);im=Image.fromarray((A*255).round().astype('u1'));im.thumbnail((512,512),3);im.save(S+f'tex/{NM}_{A_}.png')
    lo,hi=np.full(3,9.),np.full(3,-9.);nf=0;E='[ext_resource type="%s" path="res://rooms/shared/%s" id="%s"]\n'
    for q,L in part.items():
        o=[f'o {NM}_{q}'];f=[];t=0;uv=[]
        for P,N,U,F in L:
            P=P+[0,0,fwd];lo=np.minimum(lo,P.min(0));hi=np.maximum(hi,P.max(0));uv.append(np.stack([(U+.5)/k,np.full(len(U),.5)],1) if U.ndim==1 else U)
            o+=['v %.5f %.5f %.5f'%tuple(x) for x in P];f.append((t,F));t+=len(P);nf+=len(F)
        o+=['vt %.5f %.5f'%(x[0],1-x[1]) for U in uv for x in U]+['vn %.4f %.4f %.4f'%tuple(x) for P,N,U,F in L for x in N]+['s off']
        o+=['f '+' '.join(f'{i+t+1}/{i+t+1}/{i+t+1}' for i in x) for t,F in f for x in F]
        open(S+f'mesh/{NM}_{q}.obj','w').write('\n'.join(o)+'\n')
        m=open(S+'mat/oaktop.tres').read();m=re.sub(r'\[ext_resource[^\n]*oaktop_n.png[^\n]*\n','',m);m=re.sub(r'shader_parameter/normal_tex[^\n]*\n','',m)
        m=m.replace('tex/oaktop.png',f'tex/{NM}_{q}.png').replace('resource_name = "oaktop"',f'resource_name = "{NM}_{q}"');m=re.sub(r'normal_depth = [\d.]+','normal_depth = 0.0',m);m=re.sub(r'gloss = [\d.]+','gloss = '+('0.3' if q=='漆' else '0.0'),m);open(S+f'mat/{NM}_{q}.tres','w').write(m)
    s=hi-lo;c=(hi+lo)/2;t='[gd_scene format=3]\n\n'
    for i,q in enumerate(part): t+=E%('ArrayMesh',f'mesh/{NM}_{q}.obj',i+1)+E%('Material',f'mat/{NM}_{q}.tres',i+3)
    if solid: t+=f'\n[sub_resource type="BoxShape3D" id="Box_1"]\nsize = Vector3({s[0]:.4f}, {s[1]:.4f}, {s[2]:.4f})\n'
    t+=f'\n[node name="{NM}" type="Node3D"]\n'
    for i,q in enumerate(part): t+=f'\n[node name="{q}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{i+1}")\nsurface_material_override/0 = ExtResource("{i+3}")\n'
    if solid: t+=f'\n[node name="碰撞" type="StaticBody3D" parent="."]\n\n[node name="盒" type="CollisionShape3D" parent="碰撞"]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, {c[0]:.4f}, {c[1]:.4f}, {c[2]:.4f})\nshape = SubResource("Box_1")\n'
    open(S+f'obj/{NM}.tscn','w').write(t);print(NM,'面',nf,'大小',(s*1000).round().astype(int).tolist(),'中心',c.round(3).tolist(),'色',['#%02x%02x%02x'%tuple(x) for x in tone][:8])
for NM,item,cs,fwd,solid,sc,old in JOBS:
    make(NM,item,cs,fwd,solid);f=R+sc+'.tscn';t=open(f).read();t2=re.sub(r'(?<=obj/)'+old+r'[^"./]*(?=\.tscn)|(?<=\d\d\d )'+old+r'[^"./]*(?=" type)',NM,t)
    if t2!=t: open(f,'w').write(t2)
f=S+'room.gd';t=open(f).read();a='var m: Material = n.mesh.surface_get_material(i)\n'
if a in t: open(f,'w').write(t.replace(a,'var m: Material = n.get_surface_override_material(i) if n.get_surface_override_material(i) else n.mesh.surface_get_material(i)\n',1))
for d in('obj','mesh'):
    for g in os.listdir(S+d):
        if g.startswith(('木壳电视','收音机')): os.remove(S+d+'/'+g)
