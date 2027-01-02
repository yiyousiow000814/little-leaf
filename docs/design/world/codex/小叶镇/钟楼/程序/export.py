# 把 out/tower.bin 拆成一件一件的 glb、碰撞和 Godot 场景。python3 export.py <出的文件夹>
import sys,os,struct,json,math
sys.path.insert(0,'/tmp/k');OUT=sys.argv[1]+'/leaf_clock';sys.argv=['x']
import numpy as np
exec(open('/tmp/k/tower.py').read());exec(open('/tmp/k/square.py').read())
MAT={'灰泥':'plaster','灰泥里':'plaster_inside','石':'stone','木':'wood','漆':'paint','瓦':'tile','铜':'bronze','铁':'iron','金属':'lead','石板':'paving','地砖':'brick','玻璃':'glass','钟面':'dial','暗':'dark','花':'flower'}
NAME={'塔身':'tower','里面':'stairs_floors','机芯':'clockwork','摆':'pendulum','大钟':'bell','风向标':'vane','门_左':'door_left','门_右':'door_right','时针':'hand_hour','分针':'hand_minute','广场':'paving','圆椅':'ring_bench','长椅1':'bench',**{f'花坛{i}':f'flowerbed_{i}' for i in(1,2,3)},**{f'树{i}':f'tree_{i}' for i in(1,2,3,4)}}
d=open('/tmp/k/out/tower.bin','rb').read();n=struct.unpack('<i',d[:4])[0];H=json.loads(d[4:4+n]);o=4+n;N={}
for p in H:
    nv=p['nv'];a=[]
    for k in(3,3,4,2,2,2):a.append(np.frombuffer(d,'<f4',nv*k,o).reshape(nv,k));o+=nv*k*4
    I=np.frombuffer(d,'<i4',p['ni'],o);o+=p['ni']*4;N.setdefault(p['node'],dict(pos=p['pos'],rot=p['rot'],inst=p.get('inst',[]),s=[]))['s'].append((MAT[p['mat']],a,I))
r_=[s for s in N['塔身']['s'] if s[0]=='tile'];N['塔身']['s']=[s for s in N['塔身']['s'] if s[0]!='tile'];N['瓦面']=dict(pos=(0,0,0),rot=0.,inst=[],s=r_);NAME['瓦面']='roof_tiles'   # 瓦另外一件，只有它可以用远处的简化
def glb(path,name,S):
    blob=b'';bv=[];ac=[];pr=[];mt=[]
    def put(x,t,ct,tg,mm=False):
        nonlocal blob
        b=x.tobytes();b+=b'\0'*(-len(b)%4);bv.append(dict(buffer=0,byteOffset=len(blob),byteLength=len(b),target=tg));blob+=b
        q=dict(bufferView=len(bv)-1,componentType=ct,count=len(x),type=t)
        if mm:q['min']=x.min(0).tolist();q['max']=x.max(0).tolist()
        ac.append(q);return len(ac)-1
    for m,a,I in S:
        if len(a[0])==0:continue
        A=dict(POSITION=put(a[0],'VEC3',5126,34962,True),NORMAL=put(a[1],'VEC3',5126,34962),COLOR_0=put(a[2],'VEC4',5126,34962),TEXCOORD_0=put(a[3],'VEC2',5126,34962),TEXCOORD_1=put(a[4],'VEC2',5126,34962))
        if m in('paving','glass'):A['TEXCOORD_2']=put(a[5],'VEC2',5126,34962)
        c=a[2][:,:3].mean(0);mt.append(dict(name=m,pbrMetallicRoughness=dict(baseColorFactor=[1,1,1,1],metallicFactor=0,roughnessFactor=1)))
        pr.append(dict(attributes=A,indices=put(I.astype('<u4'),'SCALAR',5125,34963),material=len(mt)-1))
    j=json.dumps(dict(asset=dict(version='2.0',generator='little-leaf clock export.py'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name=name,mesh=0)],meshes=[dict(name=name,primitives=pr)],materials=mt,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(blob))]),ensure_ascii=False).encode();j+=b' '*(-len(j)%4)
    open(path,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(blob))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
TRI={}
for k,v in N.items():glb(f'{OUT}/model/{NAME[k]}.glb',NAME[k],v['s']);TRI[NAME[k]]=int(sum(len(s[2])//3 for s in v['s']))
# 叶片：每张一个点，四个角在着色器里张开
L=np.fromfile('/tmp/k/out/leaf.bin','f4').reshape(-1,12);PLC=json.load(open('/tmp/k/out/place.json'));LV={}
for k,(a,b) in PLC['leaf'].items():
    if b>a:
        q=L[a:b].copy();ps,r=PLC['obj'][k][:3],PLC['obj'][k][3];assert r==0;q[:,:3]-=ps;q.astype('<f4').tofile(f'/tmp/k/out/leaf_{NAME[k]}.bin');LV[NAME[k]]=b-a
json.dump(list(LV),open('/tmp/k/out/leaflist.json','w'))
# ---------- 碰撞 ----------
def ext(P,T,z0,z1):   # 一面墙：里外两层加洞的四边
    t=grid2(P,None);o=[np.c_[t,np.full(len(t),z)] for z in(z0,z1)]
    for R in [P.exterior,*P.interiors]:
        p=np.array(R.coords)
        for a,b in zip(p[:-1],p[1:]):A_,B_,C_,D_=(*a,z0),(*b,z0),(*b,z1),(*a,z1);o.append(np.array([A_,B_,C_,A_,C_,D_]))
    o=np.concatenate(o);return o@T[:3,:3].T+T[:3,3]
W=[];F=[]
for k in range(4):
    for hw,v0,v1,ops in((S1,-.3,H2,[x.simplify(.03) for x in OPN[k] if x is DOOR]),(S2,H2,H3,[]),(S3,H3,HE,[BA.simplify(.03)])):
        P=sbox(-hw,v0,hw,v1).difference(unary_union(ops)) if ops else sbox(-hw,v0,hw,v1);W.append(ext(P,TF[k],hw-WT,hw+(.16 if v0<0 else .0) if False else hw))
    for a,b in cut([(-S1-.13,S1+.13)],OPN[k],0.,1.04,.0):W.append(ext(sbox(a,-.3,b,1.04),TF[k],S1,S1+.15))
    W.append(ext(sbox(-1.25,13.55,1.25,14.63),TF[k],S3-.40,S3-.32))     # 钟室木栏杆
def quadv(a,b,c,e):F.append(np.array([a,b,c,a,c,e],float))
RUN=.28;X0,X1=-ST1,-ST0;XM=(X0+X1)/2;Z0=-1.55;ZE=Z0+.28*12+1.12
for i,(y,hw) in enumerate(((0.012,S1-WT),(H1,S1-WT),(H2,S2-WT),(H3,S3-WT))):
    P=sbox(-hw,-hw,hw,hw)
    if i==0:P=P.union(sbox(-.98,-S1-.02,.98,-hw+.01))       # 门槛
    if i:P=P.difference(sbox(X0,Z0,X1,ZE))
    t=grid2(P,None);F.append(np.c_[t[:,0],np.full(len(t),y),t[:,1]])
    if i:
        t=grid2(P,None);F.append(np.c_[t[:,0],np.full(len(t),y-.22),t[:,1]])
RAIL=[]
def railq(a,b):F.append(np.array([a,b,(b[0],b[1]+1.,b[2]),a,(b[0],b[1]+1.,b[2]),(a[0],a[1]+1.,a[2])],float))
for y0,r,n in((0.,H1,24),(H1,H2-H1,24),(H2,H3-H2,25)):
    h=r/n;m=n//2;k=n-m;yl=y0+h*m;zl=Z0+RUN*m;ze=zl-RUN*(k-1)
    quadv((XM,y0,Z0-RUN),(X1,y0,Z0-RUN),(X1,yl,zl-RUN),(XM,yl,zl-RUN))
    quadv((XM,yl,zl-RUN),(X1,yl,zl-RUN),(X1,yl,zl+1.10),(XM,yl,zl+1.10));quadv((X0,yl,zl),(XM,yl,zl),(XM,yl,zl+1.10),(X0,yl,zl+1.10))
    quadv((X0,yl,zl+.01),(XM,yl,zl+.01),(XM,y0+r,ze),(X0,y0+r,ze));quadv((X0,y0+r,ze),(XM,y0+r,ze),(XM,y0+r,Z0-.02),(X0,y0+r,Z0-.02))
    railq((X1+.02,y0,Z0),(X1+.02,yl,zl-RUN));railq((X1+.02,yl,zl-RUN),(X1+.02,yl,zl+1.07));railq((X1+.02,yl,zl+1.07),(X0+.02,yl,zl+1.07));railq((X0+.02,yl,zl+1.07),(X0+.02,y0+r,ze));railq((XM,y0,Z0),(XM,yl,zl-RUN));railq((XM,yl,zl),(XM,y0+r,ze))
for y in(H1,H2,H3):
    a=Z0+(.05 if y==H3 else 1.25);b=Z0+.28*12+1.14;railq((X1+.09,y,a),(X1+.09,y,b));railq((X1+.09,y,b),(X0-.06,y,b));railq((X0-.06,y,b),(X0-.06,y,Z0+.05))
for p,q in(((-1.,-.55),(1.,-.55)),((1.,-.55),(1.,.75)),((1.,.75),(-1.,.75)),((-1.,.75),(-1.,-.55))):railq((p[0],H1,p[1]),(q[0],H1,q[1]))
GR=GV(grid2(SQF.difference(HOLE).difference(TWR.buffer(-.1)),1.2),.004)
TOWER=np.concatenate(W+F);print('碰撞三角 塔',len(TOWER)//3,'地面',len(GR)//3)
BOX=[('Clockwork',(0,H2+.75,0),(2.1,1.5,1.2),0.),('BellFrameN',(0,H3+.10,-1.45),(3.1,.2,.28),0.),('BellFrameS',(0,H3+.10,1.45),(3.1,.2,.28),0.)]
for i,b in enumerate(BEDS):c=b.centroid;x0,z0,x1,z1=b.bounds;y=gy(c.x,c.y);BOX.append((f'Flowerbed{i+1}',(c.x,y+.02,c.y),(x1-x0,.72,z1-z0),0.))
for s in(-1,1):
    for z in(-1.45,1.45):BOX.append((f'BellPost{"W" if s<0 else "E"}{"N" if z<0 else "S"}',(s*1.22,H3+1.1,z),(.36,2.2,.24),0.))
CYL=[(f'Tree{i+1}',(t['p'][0],gy(*t['p'])+1.5,t['p'][1]),.20*t['r']/3+.03,3.) for i,t in enumerate(TREES)]
# ---------- 场景 ----------
ex=[];sub=[];nd=[];fm=lambda v:', '.join(f'{x:.5g}' if abs(x)<1000 else f'{x:.4f}' for x in v)
def xf(p,r=0.):c,s=math.cos(r),math.sin(r);return f'Transform3D({fm((c,0,s,0,1,0,-s,0,c))}, {fm(p)})'
RES={}
def res(path,t):
    if path not in RES:RES[path]=f'{len(RES)+1}_r';ex.append(f'[ext_resource type="{t}" path="res://leaf_clock/{path}" id="{RES[path]}"]')
    return RES[path]
def inst(name,par,f,p=(0,0,0),r=0.,extra=''):nd.append(f'[node name="{name}" parent="{par}" instance=ExtResource("{res(f"model/{f}.glb","PackedScene")}")]\ntransform = {xf(p,r)}\n{extra}')
def node(name,t,par,body=''):nd.append(f'[node name="{name}" type="{t}"'+(f' parent="{par}"' if par else '')+f']\n{body}')
sc=res('clock_square.gd','Script')
node('ClockSquare','Node3D','',f'script = ExtResource("{sc}")\n')
node('Tower','Node3D','.');node('Hands','Node3D','Tower');node('Square','Node3D','.');node('Lamps','Node3D','.')
for k in('塔身','瓦面','里面','机芯','摆','大钟','风向标','门_左','门_右'):v=N[k];inst(NAME[k],'Tower',NAME[k],v['pos'],v['rot'] if k!='风向标' else -.7)
for i,(f,a) in enumerate(zip(('north','east','south','west'),(math.pi,math.pi/2,0.,-math.pi/2))):
    R=ry(a)[:3,:3]
    for h,z in(('hour',5.105),('minute',5.145)):inst(f'{h}_{f}','Tower/Hands',f'hand_{h}',R@np.array((0,CY,z)),a)
inst('paving','Square','paving')
for i,t in enumerate(N['长椅1']['inst']):inst(f'bench_{i+1}','Square','bench',t[:3],t[3])
for k in('圆椅','花坛1','花坛2','花坛3','树1','树2','树3','树4'):
    v=N[k];inst(NAME[k],'Square',NAME[k],v['pos'],v['rot'])
    if NAME[k] in LV:m_=res(f'model/leaves_{NAME[k]}.res','ArrayMesh');nd.append(f'[node name="leaves" type="MeshInstance3D" parent="Square/{NAME[k]}"]\nmesh = ExtResource("{m_}")\nextra_cull_margin = 1.0\n')
for i,l in enumerate(PLC['lamps']):node(f'street_lamp_{i+1}','Marker3D','Lamps',f'transform = {xf(l[:3],l[3])}\nmetadata/lamp = "小叶镇_大街_低"\n')
for i,s in enumerate((-1,1)):node(f'wall_lamp_{i+1}','Marker3D','Lamps',f'transform = {xf((s*2.06,2.55,-5.30),math.pi)}\nmetadata/lamp = "小叶镇_墙上"\n')
def shape(name,par,t,body,tr,):
    i=f'{t}_{len(sub)+1}';sub.append(f'[sub_resource type="{t}" id="{i}"]\n{body}\n');nd.append(f'[node name="{name}" type="CollisionShape3D" parent="{par}"]\n'+(f'transform = {tr}\n' if tr else '')+f'shape = SubResource("{i}")\n')
tri=lambda A:'backface_collision = true\ndata = PackedVector3Array('+', '.join(f'{x:.4g}' if abs(x)<10 else f'{x:.5g}' for x in np.round(A,4).ravel())+')'
node('Collision','StaticBody3D','.')
shape('TowerWallsFloorsStairs','Collision','ConcavePolygonShape3D',tri(TOWER),'');shape('SquareGround','Collision','ConcavePolygonShape3D',tri(GR),'')
for n_,p,s,r in BOX:shape(n_,'Collision','BoxShape3D',f'size = Vector3({fm(s)})',xf(p,r))
for i,t in enumerate(N['长椅1']['inst']):
    R=ry(t[3])[:3,:3];shape(f'Bench{i+1}','Collision','BoxShape3D','size = Vector3(1.85, 0.9, 0.66)',xf(np.array(t[:3])+R@np.array((0,.45,-.05)),t[3]))
for n_,p,r,h in CYL:shape(n_,'Collision','CylinderShape3D',f'height = {h}\nradius = {r:.4g}',xf(p))
p=TREES[0]['p'];y=gy(*p);hx=[(1.66/math.cos(math.pi/6)*math.cos(a),yy,1.66/math.cos(math.pi/6)*math.sin(a)) for a in np.arange(6)*np.pi/3 for yy in(-.1,.45)]
shape('RingBench','Collision','ConvexPolygonShape3D','points = PackedVector3Array('+fm(np.array(hx).ravel())+')',xf((p[0],y,p[1])))
for k in('门_左','门_右'):
    s=-1 if k=='门_左' else 1;node('body','AnimatableBody3D',f'Tower/{NAME[k]}','sync_to_physics = false\n');shape('shape',f'Tower/{NAME[k]}/body','BoxShape3D','size = Vector3(0.865, 2.3, 0.1)',xf((-s*.4325,1.15,0)))
open(f'{OUT}/clock_square.tscn','w').write(f'[gd_scene load_steps={len(ex)+len(sub)+1} format=3]\n\n'+'\n'.join(ex)+'\n\n'+'\n'.join(sub)+'\n'+'\n'.join(nd))
json.dump(dict(tri=TRI,leaf=LV),open('/tmp/k/out/count.json','w'));print('件',len(TRI),TRI,'三角',sum(TRI.values()),'叶片',sum(LV.values()))
