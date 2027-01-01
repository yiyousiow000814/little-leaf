# 绿洲车站的设计图：CFG=c_绿洲车站 python3 town_s.py 沙漠绿洲 全站 1.5 36
import math,random,sys,json,gx,anime,oas,numpy as np,bpy
from shapely.geometry import Point,box,LineString,Polygon
import tk;tk.DEDUP=True
import importlib
FT=importlib.import_module('c_沙漠绿洲')
TITLE='绿洲车站';OUT='新_绿洲车站'
V_=sys.argv[2] if len(sys.argv)>2 else ''
OX_,OY_=14228,8192;Y0=85.95;SN,CS=-1.,0.;DA,DB=0.,0.
W_=lambda x,y,z:(x*SN-z*CS+DA,x*CS+z*SN+DB,y+Y0)
def K_(a,b):a=a-DA;b=b-DB;return a*SN+b*CS,-a*CS+b*SN
P=dict(FT.P)
for k in('cut','rel','fine','real','sky','sunE','amb','sunC','exp','nexp','vexp','shd','sun'):P.pop(k,None)
P.update(pave=[],org=(OX_,OY_),land='#e6c48c',trees=[],wood=-9,sea=False,noclouds=True,horizon='#e3c79a',lowhor=True,basec='#c99f6c',rc={'石砖':'#dcc198','人行道石板':'#e0c79e','巷子':'#dfc08c','步道红砖':'#dcbd8a','柏油（大街）':'#cfb58c'},pc=dict(park='#d3c186',garden='#dcc38b',oasis='#cfc083',green='#d3c186',date1='#c9b47a',date2='#c9b47a',date3='#c9b47a',court_d='#e2c594',walk='#e0c79e',court='#e2c594',plaza_d='#e0c79e',pkwalk='#e0c79e',parking='#d3bb92'))
STY=FT.STY;NOSHOP=getattr(FT,'NOSHOP',());IDS=(109,110,111,112,113,114,115,116,16610,16611)
exec(open('/tmp/t/lA.py').read())
A.update(sun=(318,44),river=False,fogd=1900,tmb=8,sat=1.04,shc='#b9acd2',bounce='#f0cf9c',lsh=None,size=(2400,1350),fog='#ead2a8',grass=('#cdb878','#b9a866'),ridges=[(.060,.40,18,.02,'#d9bfa0'),(.034,.26,12,.0,'#e3c79a')])
LK={'镜轿厢':dict(aod=1.0,shk=1.10,shc='#d3c6d6',bounce='#f3d9b4'),'镜门开':dict(aod=1.0,shk=1.10,shc='#d3c6d6',bounce='#f3d9b4'),'门关':dict(aod=1.2,shk=1.06),'门开':dict(aod=1.2,shk=1.06),'轿厢':dict(aod=1.0,shk=1.15,shc='#d3c6d6',bounce='#f3d9b4'),'桥上门':dict(aod=1.4,shk=1.10,shc='#cdbdd6',bounce='#f3d2a8'),'桥里':dict(aod=2.0,shk=1.10,shc='#cdbdd6',bounce='#f3d2a8'),'电梯':dict(aod=2.4,shk=1.06),'土桥':dict(spk=-9),'全站':dict(spk=-9),'月台':dict(aod=2.4,shk=1.04),'天桥':dict(aod=2.2,shk=1.04),'正门':dict(aod=2.8),'院子':dict(aod=2.4)};A.update(LK.get(V_,{}))
FAR=1100;NI_=False
def vk(x,z,h,tx,tz,ty,mm,fx,fz,r):a=W_(x,0,z);b=W_(tx,ty,tz);f=W_(fx,0,fz);return((a[0],a[1],h),(b[0],b[1],b[2]),mm,(f[0],f[1]),r)
V_NEW={'镜轿厢':vk(-46.75,-16.564,3.6,-47.3,-14.564,1.25,16,-46,-14,30),'镜门开':vk(-46.0,-19.614,3.5,-47.2,-15.564,1.15,19,-46,-14,30),'扶手脚':vk(-27.9,-11.6,3.5,-32.2,-13.7,1.0,24,-31,-14,30),'楼梯顶':vk(-43.9,-16.4,9.0,-41.2,-13.6,5.7,18,-42,-14,30),'塔顶':vk(-38,-6.5,11.5,-46,-13.5,9.,26,-44,-14,40),'门关':vk(-49.3,-9.95,3.5,-46.9,-13.3,1.25,19,-46,-14,30),'门开':vk(-46.0,-9.95,3.5,-47.2,-14.,1.15,19,-46,-14,30),'轿厢':vk(-46.75,-13.0,3.6,-47.3,-15.,1.25,16,-46,-14,30),'桥上门':vk(-43.0,-12.6,9.05,-45.4,-14.35,6.95,19,-44,-14,30),'土桥':vk(-25,25,15.5,-40.5,-13,2.6,26,-38,-12,70),'电梯':vk(-53.5,-3.9,3.66,-45.6,-13.2,3.3,20,-46,-14,40),'桥里':vk(-44.4,-33.6,9.1,-43.3,-8,6.7,18,-44,-18,40)}
V={**V_NEW,'全站':vk(62,-98,40,0,-2,-2.,24,0,-20,150),'广场上看':vk(-50,52,25,2,-10,0.,23,0,-10,130),'正门':vk(6.8,27.6,1.7,-1.6,0,4.2,19,0,6,75),'院子':vk(3.9,16.7,1.7,-5.2,3,3.0,19,0,8,60),'月台':vk(31.7,-13.0,3.66,-14,-15.2,2.1,20,10,-14,80),'天桥':vk(-16.5,-13.3,3.66,-42,-16.2,2.5,20,-36,-15,60)}
if __import__('os').path.exists('/tmp/t/views.py'):exec(open('/tmp/t/views.py').read())
s_=open('/tmp/t/lmats.py').read().replace("/tmp/t/leaf.npz","/tmp/t/oas_st_mir.npz" if V_[0:1]=="镜" else "/tmp/t/oas_st_open.npz" if V_ in("门开","轿厢") else "/tmp/t/oas_st.npz").replace("co=np.stack([ST[0]-v[:,2],-(v[:,0]+ST[1]),v[:,1]+ST[2]],1);no=np.stack([-n[:,2],-n[:,0],n[:,1]],1)","co=np.stack([v[:,0]*SN-v[:,2]*CS+DA,-(v[:,0]*CS+v[:,2]*SN+DB),v[:,1]+Y0],1);no=np.stack([n[:,0]*SN-n[:,2]*CS,-(n[:,0]*CS+n[:,2]*SN),n[:,1]],1)")
for a_,b_ in(("np.where(kd>.3,'stone',","np.where(np.abs(kd-.25)<.004,'brick',np.where(np.abs(kd-.26)<.004,'ashlar',np.where(kd>.3,'stone',"),("'rough','paint'))))","'rough','paint'))))))"),("    if n in('stone','rough'):","""    if n in('brick','ashlar'):
        u=N.new('ShaderNodeUVMap');q=N.new('ShaderNodeTexBrick');L.new(u.outputs[0],q.inputs['Vector']);q.inputs['Scale'].default_value=1.
        for k_,v_ in(dict(zip(('Color1','Color2','Mortar'),((.93,.93,.93,1),(1.09,1.07,1.05,1),(1.20,1.30,1.30,1)))) if n=='brick' else dict(zip(('Color1','Color2','Mortar'),((.95,.95,.95,1),(1.05,1.05,1.04,1),(.74,.73,.72,1))))).items():q.inputs[k_].default_value=v_
        q.inputs['Mortar Size'].default_value=.007 if n=='brick' else .009;q.inputs['Mortar Smooth'].default_value=.1;q.inputs['Bias'].default_value=0;q.inputs['Brick Width'].default_value=.25 if n=='brick' else .92;q.inputs['Row Height'].default_value=.083 if n=='brick' else .43;mx=N.new('ShaderNodeVectorMath');mx.operation='MULTIPLY';L.new(out,mx.inputs[0]);L.new(q.outputs['Color'],mx.inputs[1]);out=mx.outputs[0]
    if n in('stone','rough'):""")):
    assert a_ in s_,a_;s_=s_.replace(a_,b_,1)
assert 'v[:,0]*SN' in s_;exec(s_[s_.index('def attrmat'):])
ST=(0.,0.,Y0)
def MATS(E):FT.PRE(E);gx.base(E,{})
def PRE(E):
    oas.mats(E);MATS(E);o=E['nr'];E['nr']=lambda x,y,r=None:o(x,y,(r or 62)*5);E['kit'].nr=E['nr']
HOUSE=oas.house;SV=getattr(FT,'SV',{});BASE=getattr(FT,'BASE',{})
def TREE(E,x,y,z,s,k):
    if k=='lfp':anime.leaftree(x,y,z,s,4.6,1.9,'lfp',D=E['dc'](x,y),seed=int(abs(x*7+y*3)))
    else:anime.leaftree(x,y,z,s,3.3,2.7,k,D=E['dc'](x,y),seed=int(abs(x*7+y*3)))
def PINE(E,x,y,z,s):pass
ROUND=PINE
def EDIT(R):
    b=box(OX_-68,OY_-24,OX_+68,OY_+44)
    R['房子']=[(g,p) for g,p in R['房子'] if p.get('id') not in IDS]
    R['线状物']=[(g,p) for g,p in R['线状物'] if not g.intersects(b)];R['小物件']=[];R['铁路']=[]
    R['桥和隧道']=[(g,p) for g,p in R['桥和隧道'] if not g.intersects(box(OX_-70,OY_-2,OX_+70,OY_+45))]
    R['地块']=[(g,p) for g,p in R['地块'] if not(p['kind'] in('platform','deck','tact','pkwalk') and g.intersects(b))]
def ss_(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def noise(x,y):return np.sin(x*.21+1.7*np.sin(y*.13))*np.sin(y*.19+1.3*np.sin(x*.11))+.45*np.sin(x*.63+y*.47)*np.sin(y*.71-x*.2)
def GROUND(im,b,hf):
    from PIL import ImageDraw
    k=im.size[0]/(b[2]-b[0]);im=im.convert('RGB');d=ImageDraw.Draw(im);f=lambda c:tuple(int(c[i:i+2],16) for i in(1,3,5))
    def poly(P,c):d.polygon([((W_(x,0,z)[0]-b[0])*k,(W_(x,0,z)[1]-b[1])*k) for x,z in P],fill=c)
    rc=lambda x0,x1,z0,z1,c:poly([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],c)
    r=np.random.RandomState(5);rc(-200,200,-40.4,-3.,'#d6bd92');rc(-30,40,.2,17.2,'#c9ab7c');rc(-10.3,10.3,17,21,'#c9ab7c');rc(-38,38,20.7,29,'#c9ab7c')
    # 站前路：从西边开来，车停在广场西头的矮柱外面；往北一条小路去椰枣园
    ROAD=LineString([(38.2,28.05),(49.3,29.3),(59.2,30.2),(69.1,31.1),(79.,31.9),(88.9,32.5),(98.8,33.),(118.6,34.),(138.5,34.8),(158.3,35.5),(188.,36.9),(240,40)]);TRL=LineString([(0,28.6),(-5.3,31.),(-6.5,32.4),(-13,38.9),(-19.5,46.3),(-26.3,53.4),(-34,59.7),(-41.6,66),(-50.2,70.8)])
    for g,c in((ROAD.buffer(7.5,cap_style=2),'#b99668'),(ROAD.buffer(7.3,cap_style=2),'#e2ca9c'),(ROAD.buffer(4.5,cap_style=2),'#f0dfba'),(ROAD.buffer(4.3,cap_style=2),'#b3a085'),(TRL.buffer(1.6,cap_style=2),'#c9a877'),(TRL.buffer(1.42,cap_style=2),'#ead2a2')):poly(list(g.exterior.coords),c)
    if k>4:
        def slabs(x0,x1,z0,z1,s,c):
            c=f(c)
            for j in range(int((z1-z0)/s+.5)):
                x=x0-(j%2)*s*.5
                while x<x1-.01:
                    a_,b_=max(x,x0),min(x+s,x1);x+=s
                    if b_-a_>.05:v=r.uniform(.94,1.05);rc(a_+.02,b_-.02,z0+j*s+.02,z0+(j+1)*s-.02,tuple(int(min(255,u*v)) for u in c))
        slabs(-30,40,.2,17.2,.8,'#e6d0a4');slabs(-38,38,20.7,29,.8,'#e3cb9e')
        for z0 in(21.0,23.7):rc(-38,38,z0,z0+.34,'#b98f62');rc(-38,38,z0+.05,z0+.29,'#8fb6b2')
        rc(-2.6,2.6,20.7,29,'#b98f62');slabs(-2.5,2.5,20.7,29,.5,'#ecd9b0')
        q=np.linspace(0,2*math.pi,49)
        for r0,c in((3.1,'#b98f62'),(2.98,'#7fb0b2'),(2.62,'#b98f62'),(2.5,'#ecd9b0')):poly([(r0*math.sin(t),12+r0*math.cos(t)) for t in q],c)
        for i in range(24):t=i*math.pi/12;poly([(1.15*math.sin(t-.012),12+1.15*math.cos(t-.012)),(2.5*math.sin(t-.008),12+2.5*math.cos(t-.008)),(2.5*math.sin(t+.008),12+2.5*math.cos(t+.008)),(1.15*math.sin(t+.012),12+1.15*math.cos(t+.012))],'#b99a6c')
    return im
def CUTZ(a,b,z):
    x,w=K_(np.asarray(a,float),np.asarray(b,float));z=np.array(z,float);n=z.copy();q=Y0-2.02
    f=ss_(-200,-150,x)*(1-ss_(150,200,x))
    # 铁轨那一条是平的，南北两边的沙慢慢接回去
    lo=np.where(w<-41,-41-w,np.where(w>-1.,w+1.,0));lim=np.clip(n,q-np.clip(lo,0,99)*.55,q+np.clip(lo,0,99)*.62)
    z=np.where((w<-41)&(w>-90),lim*f+n*(1-f),z);z=np.where((w>=-41)&(w<=-1.),q*f+n*(1-f),z);z=np.where((w>-1.)&(w<24)&(np.abs(x)>40),lim*f+n*(1-f),z)
    z=np.where((w>-1.)&(w<=.4)&(np.abs(x)<=66),np.minimum(z,Y0-.9),z)
    co=(x>-29.8)&(x<40.5)&(w>.4)&(w<=17.15);z=np.where(co,Y0-.03,z)
    z=np.where((x>9.8)&(x<36)&(w>17.15)&(w<19.5),Y0-.12,z);z=np.where((np.abs(x)<=10.4)&(w>17.15)&(w<20.6),Y0-.15,z)
    up=(w>17.3)&(w<=29)&(x>-40.5)&(x<40.5)&~((x>9.8)&(x<35.8)&(w<19.5))&~((np.abs(x)<=10.4)&(w<20.7));S_=Y0+1.42+.35*np.clip((x-26)/12,0,1);z=np.where(up,S_,z)
    ea=(x<=-29.8)&(x>-44)&(w>.4)&(w<=17.3);z=np.where(ea,np.minimum(n,Y0+1.2),z)
    k1=(w>29)&(w<37)&(np.abs(x)<46);z=np.where(k1,S_*(1-ss_(29,37,w))+z*ss_(29,37,w),z)
    k2=(np.abs(x)>=40.5)&(np.abs(x)<50)&(w>17.3)&(w<=33);z=np.where(k2,S_*(1-ss_(40.5,50,np.abs(x)))+z*ss_(40.5,50,np.abs(x)),z)
    k3=(x>=40.5)&(x<52)&(w>.4)&(w<=17.3);z=np.where(k3,(Y0-.03)*(1-ss_(40.5,47,x))+np.minimum(n,Y0+2.6)*ss_(40.5,47,x),z)
    return z
_LM=[]
def lamp(x,y,z,a):
    if not _LM:
        old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath='story/路灯/第二版/模型/沙漠绿洲_大街_低.glb');new=[o for o in bpy.data.objects if o not in old];me=[o for o in new if o.type=='MESH'][0].data
        for i,sl in enumerate(list(me.materials)):
            n=sl.name;glow=('芯' in n or '光' in n or '玻璃' in n) and '井' not in n;hexc=next((v for k,v in {'光_井':'#8a5f38','瓷砖甲':'#2f8f8a','瓷砖乙':'#3aa59a','瓷砖丙':'#287f88','旧木':'#8a5f41','土':'#dda566'}.items() if k in n),None) or ('#ffe9bd') if glow or '井' in n or '瓷砖' in n or '木' in n or '土' in n else '#d8c096' if '石' in n or '岩' in n else '#c98f5a' if '铜' in n or '金' in n else '#46665a';print('灯',n,hexc)
            c=(*anime.lin(anime.hx(hexc)),1);m=bpy.data.materials.new('ylp%d'%i);m.use_nodes=True;m.pass_index=4 if glow else 7;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=c;b.inputs['Emission Color'].default_value=c;b.inputs['Emission Strength'].default_value=.9 if glow else 0;me.materials[i]=m
        for o in new:bpy.data.objects.remove(o)
        _LM.append(me)
    o=bpy.data.objects.new('ylp',_LM[0]);o.location=(x,-y,z);o.rotation_euler=(0,0,math.radians(a));bpy.context.scene.collection.objects.link(o)
def LAMPF(x,y,z,a,*k):lamp(x,y,z,a)
def things(E):
    H=E['H']
    for z in(-1.2,-14.2,-33.8):
        for x in((-55,-31,31,43,55) if z>-3 else (-60,-54,50,60)):lamp(*(W_(-30.2,0,-.28) if z>-3 and x==-31 else W_(x,0,z)),0)          # 楼梯脚旁边那盏靠墙站，不挡楼梯
    for x,z in((-10.8,15.6),(10.8,15.6),(-26.5,14.5),(26.5,14.5)):lamp(*W_(x,-.03,z),0)
    for x,z in((-27,22.6),(-13.5,22.6),(13.5,22.6),(28,22.6)):lamp(*W_(x,1.42,z),0)
    r=random.Random(3);import csv;k=0
    PM=[(-8.6,26.9,1.),(8.6,26.9,1.05),(-32,26.9,.95),(33,26.9,1.),(44,8,1.1),(48,14,.9),(-38,8,1.),(-46,5,1.1),(-46,24,.95),(46,24,1.)]+[(-30,-47,1.),(-12,-50,1.1),(10,-46,.95),(26,-49,1.05),(48,-47,1.),(-52,-46,1.05),(-20,-60,1.),(34,-62,1.1),(0,-70,1.)]
    for x,z,s in PM:p=W_(x,0,z);PALM_(p[0],p[1],H(p[0],p[1])-.05,s*1.05,int(abs(x*3+z*7)))
    for q in json.load(open('/tmp/x3/docs/design/world/codex/沙漠绿洲/地图/小物件.geojson'))['features']:
        p=q['properties']
        if p['kind'] not in('palm','date'):continue
        a,b=q['geometry']['coordinates'][:2];a-=OX_;b-=OY_;x,z=K_(a,b)
        if (abs(x)<66 and -45<z<34) or E['dc'](a,b)>620 or not E['ok'](a,b,900):continue
        PALM_(a,b,H(a,b),max(.75,min(1.2,p.get('scale',1.))),k%4);k+=1
    print('椰枣',k);station(E);palms();signs(E)
_PM={}
def PALM_(a,b,z,s,seed):          # 用车站模型里那种椰枣树，几棵轮着用
    i=seed%4
    if i not in _PM:_PM[i]=None
    PALMS.append((a,b,z,s,seed))
PALMS=[]
def palms():
    for i in range(4):
        Z=np.load(f'/tmp/t/palm_{i}.npz');OB=[]
        for nm in sorted({k.rsplit('|',1)[0] for k in Z.files}):
            v,n,c,u,k=[Z[f'{nm}|{q}'] for q in'vncuk'];leaf=nm.endswith('leaf');co=np.stack([-v[:,0],-(-v[:,2]),v[:,1]],1);no=np.stack([-n[:,0],n[:,2],n[:,1]],1);co[:,0]*=1
            me=bpy.data.meshes.new('pm');m=len(co);me.vertices.add(m);me.vertices.foreach_set('co',co.astype('f').ravel());me.loops.add(m);me.loops.foreach_set('vertex_index',np.arange(m));me.polygons.add(m//3);me.polygons.foreach_set('loop_start',np.arange(0,m,3));me.polygons.foreach_set('use_smooth',np.ones(m//3,bool))
            a=me.attributes.new('col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[anime.lin(c),np.ones(m)].astype('f').ravel());uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',u.astype('f').ravel());me.update();me.normals_split_custom_set_from_vertices(no.tolist())
            mt=bpy.data.materials.get('leafy' if leaf else 'wood') or attrmat('leafy' if leaf else 'wood',None,1 if leaf else 7);me.materials.append(mt);OB.append(me)
        for a,b,z,s,sd in PALMS:
            if sd%4!=i:continue
            for me in OB:o=bpy.data.objects.new('pm',me);o.location=(a,-b,z);o.scale=(s,s,s);o.rotation_euler=(0,0,sd*1.3+a);bpy.context.scene.collection.objects.link(o)
def signs(E):
    M=lambda n,c:(lambda m:(setattr(m,'use_nodes',True),setattr(m,'pass_index',7),setattr(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'],'default_value',c),m)[-1])(bpy.data.materials.new(n))
    ink=M('ink2',(.045,.10,.08,1));J=json.load(open('/tmp/t/oas_st.json'))
    def text(s,size,p,rz,mt,n=110,sp=1.12):
        from PIL import Image,ImageDraw,ImageFont
        ft=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',n);xs=[];w=0
        for q in s:xs.append(w);w+=ft.getlength(q)*sp
        im=Image.new('L',(int(w)+20,int(n*1.5)));d=ImageDraw.Draw(im);[d.text((q+10,n*.2),a,font=ft,fill=255,stroke_width=2,stroke_fill=255) for a,q in zip(s,xs)]
        a=np.pad(np.asarray(im)>127,((0,0),(1,1)));ys=np.nonzero(a.any(1))[0];my=(ys[0]+ys[-1]+1)/2;mx=a.shape[1]/2;k=size/n;V=[]
        for y in ys:
            e=np.flatnonzero(np.diff(a[y].astype(int)));V+=[((u-mx)*k,-(v-my)*k,0) for l,r in zip(e[::2],e[1::2]) for u,v in((l,y+1),(r,y+1),(r,y),(l,y))]
        me=bpy.data.meshes.new('t');me.from_pydata(V,[],[tuple(range(q,q+4)) for q in range(0,len(V),4)]);me.materials.append(mt);o=bpy.data.objects.new('t',me);o.location=(p[0],-p[1],p[2]);o.rotation_euler=(math.pi/2,0,rz);bpy.context.scene.collection.objects.link(o)
    RA=math.atan2(SN,CS)
    for x,y,z,f in J['signs']:
        for tx,sz,dy in(('绿洲车站',.22,.055),('Oasis Station',.08,-.088)):text(tx,sz,W_(x,y+dy,z+f*.004),-math.pi/2+RA if f>0 else math.pi/2+RA,ink)
    x,y,z=J['board'];text('绿洲车站',.50,W_(x,y+.07,z+.012),-math.pi/2+RA,ink,110,1.35);text('Oasis Station',.15,W_(x,y-.30,z+.012),-math.pi/2+RA,ink)
    x,y,z=J['wc'];text('洗手间',.2,W_(x,y,z+.02),-math.pi/2+RA,ink,110,1.3)
