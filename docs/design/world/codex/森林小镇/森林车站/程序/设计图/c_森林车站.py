# 森林车站的三张设计图：CFG=c_森林车站 python3 town_s.py 森林小镇 全站 1.5 36
import math,random,sys,json,gx,anime,oas,conif,numpy as np,bpy
from shapely.geometry import Point,box,LineString
import tk;tk.DEDUP=True
import importlib
FT=importlib.import_module('c_森林小镇')
TITLE='森林车站';OUT='新_森林车站'
V_=sys.argv[2] if len(sys.argv)>2 else ''
OX_,OY_=3988,7840;Y0=76.8
W_=lambda x,y,z:(-z,x,y+Y0)
P=dict(pave=[],org=(OX_,OY_),land='#a3bf76',trees=['pine'],wood=.1,sea=False,noclouds=True,horizon='#8fae84',lowhor=True,rc={'石砖':'#c3bfae','人行道石板':'#cfc8b4','巷子':'#bda98a','步道红砖':'#c0a182'},pc=dict(plaza='#cfc8b4',pkwalk='#a3bf76',walk='#cdc6b2'))
STY=FT.STY;IDS=(51,52,53,54,16602,16603,16604)
exec(open('/tmp/t/lA.py').read())
A.update(sun=(292,40),river=True,fogd=1500,tmb=14,sat=1.03,shc='#aebcd8',bounce='#dccaa8',lsh=None,size=(2400,1350),fog='#e4ecea',grass=('#a9c480','#86a96c'),ridges=[(.085,.36,24,.05,'#a9c6d2'),(.055,.24,16,.0,'#8fb6b0')])
LK={'上月台':dict(aod=1.6,shk=1.12),'石阶下':dict(aod=2.4),'月台':dict(aod=2.2,shk=.98),'正门':dict(aod=2.6)};A.update(LK.get(V_,{}))
LOGT=[];FAR=420;NTREE=0;NI_=False
V={'全站':((-13,-92,15.5),(-7,12,77.2),25,(0,-10),110),'月台':((-6.5,-47.5,3.78),(-3.6,0,78.7),24,(-5,-14),70),'上月台':((-3.4,-26.2,3.9),(-16,-29.3,74.9),20,(-12,-28),60),'石阶下':((-27.4,-31.6,3.8),(-12,-27.7,75.7),21,(-14,-28),60),'正门':((-48.5,.5,5.6),(-20,-12.6,75.0),25,(-28,-6),70)}
V['厅里']=((-14.0,-17.6,1.74),(-11.3,-6.5,73.75),16.,(-30,0),40)
V['壁炉']=((-12.75,-9.5,1.74),(-15.2,-19.5,73.75),17.,(-30,0),40)
V['茶屋']=((-18.9,13.6,1.74),(-11.0,5.6,73.75),16.,(-30,0),40)
V['行李房']=((-17.6,26.0,1.74),(-10.4,19.6,73.75),16.,(-30,0),40)
IND=V_ in('厅里','壁炉','茶屋','行李房')
if IND:A.update(aod=1.2,bounce='#f2dcc4',shc='#e8dccb')
if __import__('os').path.exists('/tmp/t/viewf.py'):exec(open('/tmp/t/viewf.py').read())
s_=open('/tmp/t/lmats.py').read().replace("/tmp/t/leaf.npz","/tmp/t/forst.npz");exec(s_[s_.index('def attrmat'):])
ST=(0.,0.,Y0)
def MATS(E):FT.MATS(E);gx.base(E,{});conif.mats(E)
def PRE(E):oas.mats(E);MATS(E)
HOUSE=FT.house;SV=FT.SV;BASE=FT.BASE
def PINE(E,x,y,z,s):pass
ROUND=PINE
def EDIT(R):
    b=box(OX_-45,OY_-62,OX_+40,OY_+92)
    R['房子']=[(g,p) for g,p in R['房子'] if p.get('id') not in IDS]
    R['线状物']=[(g,p) for g,p in R['线状物'] if not g.intersects(b)];R['小物件']=[];R['铁路']=[]
    R['地块']=[(g,p) for g,p in R['地块'] if p['kind'] not in('platform','deck','tact') and not(p['kind']=='pkwalk' and g.intersects(b))]
def noise(x,y):return np.sin(x*.21+1.7*np.sin(y*.13))*np.sin(y*.19+1.3*np.sin(x*.11))+.45*np.sin(x*.63+y*.47)*np.sin(y*.71-x*.2)+.2*np.sin(x*1.9+1)*np.sin(y*2.1)
U_=np.array([-33.,21.])/39.115;                       # 站前路的方向（kit 里的 x、z）
def road(x,z):s=(x-6)*U_[0]+(z-32)*U_[1];q=-(x-6)*U_[1]+(z-32)*U_[0];return s,q
def roadh(s):return np.interp(s,[-9,21,44,62,90],[69.36,69.36,67.0,65.5,63.5])
def GROUND(im,b,hf):
    from PIL import Image,ImageDraw
    k=im.size[0]/(b[2]-b[0]);w,h=im.size;g=4;X=b[0]+(np.arange(0,w,g)+g/2)/k;Y=b[1]+(np.arange(0,h,g)+g/2)/k;xx,yy=np.meshgrid(X,Y);n=noise(xx,yy);t=np.clip(n*.6-.12,0,.6)[...,None];f=lambda c:np.array([int(c[i:i+2],16) for i in(1,3,5)],float)
    col=f('#a9c57a')*(1-t)+f('#b9a67e')*t;lay=Image.fromarray(col.astype('uint8')).resize((w,h),Image.BICUBIC);a=np.asarray(im.convert('RGB')).astype(int);grass=(np.abs(a-np.array([0xa3,0xbf,0x76])).sum(2)<30);z=-xx;y=yy
    keep=np.asarray(Image.fromarray(((((np.abs(y)<240)&(z>-60)&(z<70)&~((z>34)&(np.abs(y)<130)))|(z<-40))).astype('uint8')*255).resize((w,h)))>0
    im=im.convert('RGB');im.paste(lay,(0,0),Image.fromarray(((grass|keep)*255).astype('uint8')));d=ImageDraw.Draw(im)
    def poly(P,c):d.polygon([((-z-b[0])*k,(x-b[1])*k) for x,z in P],fill=c)
    poly([(-235,-20.5),(235,-20.5),(235,3.0),(-235,3.0)],'#bdb49c');poly([(-235,3.0),(235,3.0),(235,8.6),(-235,8.6)],'#a9c57a')
    r=np.random.RandomState(5)
    if k<6:
        a=np.asarray(im).astype(int);m=(a[...,2]-a[...,0]>12);im=Image.fromarray(np.where(m[...,None],np.array([0xa9,0xc5,0x7a]),a).astype('uint8'));d=ImageDraw.Draw(im)
    else:
        for i in range(60000):
            x=r.uniform(-112,112);z=r.uniform(-20.4,3.0);q=r.uniform(.025,.07);v=r.uniform(.80,1.12);c=tuple(int(min(255,u*v)) for u in(0xbd,0xb4,0x9c));d.ellipse(((-z-q-b[0])*k,(x-q-b[1])*k,(-z+q-b[0])*k,(x+q-b[1])*k),fill=c)
        for i in range(5200):
            x=r.uniform(-112,112);z=r.uniform(-20.4,3.0);n=noise(np.array(x),np.array(z)*3)
            if n<.1:continue
            q=r.uniform(.06,.2);d.ellipse(((-z-q-b[0])*k,(x-q-b[1])*k,(-z+q-b[0])*k,(x+q-b[1])*k),fill=('#a9bb7c','#9fb574','#b3c086')[i%3])
    # 路和楼梯脚下的小广场
    pt=lambda s,q:(6+U_[0]*s-U_[1]*q,32+U_[1]*s+U_[0]*q)
    poly([pt(-3,-9),pt(23,-9),pt(23,11.5),pt(-3,11.5)],'#a8a48e');poly([pt(12,-7.3),pt(42,-7.3),pt(42,7.3),pt(12,7.3)],'#cbc6b2');poly([pt(23,-4),pt(42,-4),pt(42,4),pt(23,4)],'#8f8c80')
    r=np.random.RandomState(2)
    if k>6:
        for i in range(-13,22):          # 铺石
            for j in range(-16,60):
                s,q=j*.62+(i%2)*.31,i*.62-1
                if -3<s<22.4 and -9<q<11 or 22.4<=s<42 and 4<abs(q)<7.3:
                    v=r.uniform(.86,1.06);c=tuple(int(min(255,u*v)) for u in(0xcf,0xca,0xb6));poly([pt(s+.02,q+.02),pt(s+.60,q+.02),pt(s+.60,q+.60),pt(s+.02,q+.60)],c)
        for i in range(-7,7):
            for j in range(0,64):
                s,q=23+j*.30+(i%2)*.15,i*.57+.28
                if abs(q)<3.8:v=r.uniform(.82,1.08);c=tuple(int(min(255,u*v)) for u in(0xb8,0xb4,0xa6));poly([pt(s+.015,q-.26),pt(s+.285,q-.26),pt(s+.285,q+.26),pt(s+.015,q+.26)],c)
    poly([(-36,9),(38,9),(38,29.),(-36,29.)],'#a3b878')
    return im
def ss_(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def CUTZ(a,b,z):
    x=b;w=-a;q=Y0-2.02;z=np.array(z,float);n=z.copy()
    # 站房、平台底下的平地
    kx=ss_(-50,-35.5,x)*(1-ss_(38.5,52,x));base=np.where(w<27.4,Y0-3.96,np.minimum(n,Y0-4.2));und=np.where((w>19.9)&(x>-34.5)&(x<33.4),np.minimum(n,72.35)-np.clip((w-19.9)/8,0,1)*1.6,base)
    kz=1-ss_(27.4,34,w);p=np.where(w>8.2,kx*kz,0);z=n*(1-p)+und*p
    z=np.where((w>8.2)&(w<27.4)&(p<.98),np.minimum(z,Y0-.35-np.clip(w-8.4,0,20)*.03),z)
    # 路
    s,r=road(x,w);kr=(1-ss_(11.5,17,np.abs(r-1.2)))*ss_(-11,-3,s)*(1-ss_(70,95,s));kr=np.where(w<34,np.where((x>-19)&(x<18)&(w>29.5),kr*ss_(29.5,34,w),0),kr);h=roadh(s);z=z*(1-kr)+(h-.0)*kr
    # 轨道
    cut=(w<=8.45)&(w>-20.7);far=np.clip((np.abs(x)-60)/12,0,1)
    z=np.where((w<=8.45)&(w>=-20.7),q,z)
    ea=np.where(w<-20.7,np.maximum(Y0+.28+np.clip(-20.9-w,0,40)*.16,np.minimum(n,Y0+.28+np.clip(-20.9-w,0,99)*.62)),z);z=np.where((w<-20.7),ea,z)
    we=(w>8.45)&(w<22)&(np.abs(x)>54);t=np.clip((w-3.2)/9,0,1);out=(np.abs(x)>54)&(w>3.2)&(w<=14);z=np.where(out,q*(1-ss_(3.2,13,w))+np.minimum(n,Y0+2)*ss_(3.2,13,w),z)
    return z
_LM=[]
def lamp(x,y,z,a):           # 森林小镇已经定下来的路灯
    if not _LM:
        old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath='/tmp/t/lampm/森林小镇_街上_低.glb');new=[o for o in bpy.data.objects if o not in old];me=[o for o in new if o.type=='MESH'][0].data
        for i,sl in enumerate(list(me.materials)):
            n=sl.name;b=sl.node_tree.nodes.get('Principled BSDF');c0=tuple(b.inputs['Base Color'].default_value) if b else (.5,.5,.5,1);print('灯',n,[round(v,2) for v in c0]);glow='芯' in n or '光' in n;c=(*anime.lin(anime.hx('#ffe9b4' if glow else '#cfcfbb' if '石' in n else '#7a5a46' if '木' in n else '#c98f5a')),1)
            m=bpy.data.materials.new('ylp%d'%i);m.use_nodes=True;m.pass_index=4 if glow else 7;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=c;b.inputs['Emission Color'].default_value=c;b.inputs['Emission Strength'].default_value=.95 if glow else 0;me.materials[i]=m
        for o in new:bpy.data.objects.remove(o)
        _LM.append(me)
    o=bpy.data.objects.new('ylp',_LM[0]);o.location=(x,-y,z);o.rotation_euler=(0,0,math.radians(a));bpy.context.scene.collection.objects.link(o)
def LAMPF(x,y,z,a):lamp(x,y,z,a)
def things(E):
    H=E['H'];dc=E['dc'];cx,cy=E['cam'][:2];tx,ty=E['tgt'][:2]
    for x in(-50,-36,8.5,22,35,60):lamp(*W_(x,0,8.05),0)
    for x in(-50,38.6,61):lamp(*W_(x,0,-6.2),0)
    for x in(-25,-3.,6.,20,31):lamp(*W_(x,-3.88,27.5),180)
    if IND:station(E);signs(E);return
    for x,z in((-17.6,37.4),(-1.5,33.2)):p=W_(x,0,z);lamp(p[0],p[1],H(p[0],p[1]),90)
    r=random.Random(4);pts=[];R=E['R'];from shapely import STRtree
    blk=[g for k in('房子','路面') for g,_ in R[k]]+[g for g,p in R['地块'] if p['kind'] in('parking','walk','pkisle')];T=STRtree(blk);n=0;lk=LineString([(cx,cy),(tx,ty)])
    def free(x,z,m):          # kit 坐标：能不能站一棵树
        if -22.4<z<9.8+m and abs(x)<250:return False
        if -38-m<x<38.8+m and 0<z<30+m:return False
        s,q=road(x,z)
        if -6<s<45 and abs(q-1.2)<11+m*.7:return False
        if V_=='全站' and z>9 and x<-20 and z<11+(x+92)*.62:return False
        return True
    def near_ray(X,Y,w):
        vx,vy=tx-cx,ty-cy;L=math.hypot(vx,vy);t=((X-cx)*vx+(Y-cy)*vy)/L;d=abs((X-cx)*vy-(Y-cy)*vx)/L;return 0<t<L and d<w(t)
    wid={'全站':lambda t:5+t*.16 if t<60 else 0,'月台':lambda t:0,'正门':lambda t:3+t*.75 if t<30 else 0}.get(V_,lambda t:0)
    for i in range(62000):
        X,Y=cx+r.uniform(-415,415),cy+r.uniform(-415,415);D=math.hypot(X-cx,Y-cy)
        if D>415 or D<7 or(V_=='全站' and -X>9 and D<44):continue
        a=abs((math.atan2(Y-cy,X-cx)-math.atan2(ty-cy,tx-cx)+math.pi)%(2*math.pi)-math.pi)
        if a>.95 and D>30:continue
        x,z=Y,-X
        if not free(x,z,2.2):continue
        sp=3.3 if D<130 else 4.6
        if r.random()>(.9 if noise(X,Y)>-.35 else .35):continue
        if any(abs(X-u)<sp and abs(Y-v)<sp and math.hypot(X-u,Y-v)<sp for u,v in pts) or len(T.query(Point(X+OX_,Y+OY_).buffer(2.),predicate='intersects')) or near_ray(X,Y,wid):continue
        pts.append((X,Y));broad=r.random()<.13
        LOGT.append([X,Y,H(X,Y),broad,i,0])
        if broad:anime.leaftree(X,Y,H(X,Y)-.1,r.uniform(1.0,1.5),4.2,2.5,r.choice(['lfg','lfh']),D=D,seed=i)
        else:LOGT[-1][5]=r.uniform(.78,1.12);conif.tree(E,X,Y,H(X,Y),LOGT[-1][5])
        n+=1
    print('树',n);m=0
    if __import__('os').environ.get('DUMP'):dump(E,pts);sys.exit()
    if __import__('os').environ.get('DUMP2'):exec(compile(open('/tmp/t/fordump.py').read(),'fordump','exec'),dict(globals(),**locals()));sys.exit()
    for i in range(60000):
        X,Y=cx+r.uniform(-75,75),cy+r.uniform(-75,75);D=math.hypot(X-cx,Y-cy);x,z=Y,-X
        if D>75 or D<2.5 or (-20.95<z<8.9 and abs(x)<250) or (-35<x<33 and z<28.6) or not(free(x,z,-1.2) or z<-20.9 or z>8.9):continue
        s,q=road(x,z)
        if -5<s<45 and abs(q-1.2)<10.6 or (abs(x+12)<4.7 and 27<z<37):continue
        near=z<-20.9 and z>-24 or 8.9<z<12 and abs(x+0)>30
        if r.random()>(.55 if near else .02+(.16 if V_!='全站' else .5)*max(0,noise(X*1.7,Y*1.7)-.1)):continue
        conif.fern(E,X,Y,H(X,Y),r.uniform(.8,1.5));m+=1
        if m>6500:break
    print('蕨',m);grassy(E,free);station(E);signs(E)
def dump(E,pts):          # 拍 Godot 测试照片用的地和树，不进成品
    from scipy.ndimage import map_coordinates as mc
    def hz(X,Y):return CUTZ(X,Y,mc(E['Gs'],[(Y+OY_)/6-.5-E['hy'],(X+OX_)/6-.5-E['hx']],order=1,mode='nearest'))
    gx_=np.arange(-85,75.01,.8);gy_=np.arange(-120,120.01,.8);XX,YY=np.meshgrid(gx_,gy_);ZZ=hz(XX.ravel(),YY.ravel()).reshape(XX.shape);T={}
    P_=np.array([(x,y) for x,y in pts if -95<x<110 and abs(y)<135]);hh=hz(P_[:,0],P_[:,1])
    for sd in range(3):
        for l in(1,2):
            me=conif.conifer(sd,l);n=len(me.vertices);v=np.empty(n*3,'f');me.vertices.foreach_get('co',v);no=np.empty(len(me.loops)*3,'f');me.corner_normals.foreach_get('vector',no);mi=np.empty(len(me.polygons),int);me.polygons.foreach_get('material_index',mi);li=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',li);T[f'v{sd}{l}']=v.reshape(-1,3)[li].reshape(-1,4,3);T[f'n{sd}{l}']=no.reshape(-1,4,3);T[f'm{sd}{l}']=mi
    np.savez('/tmp/t/fo_scene.npz',X=gx_,Y=gy_,Z=ZZ,P=P_,H=hh,**T);print('存了',P_.shape,ZZ.shape)
def grassy(E,free):
    r=np.random.RandomState(7);cx,cy=E['cam'][:2];tx,ty=E['tgt'][:2];a0=math.atan2(ty-cy,tx-cx);n=260000;d=(r.rand(n)**.62)*85+1.5;a=a0+r.uniform(-.8,.8,n);X=cx+np.cos(a)*d;Y=cy+np.sin(a)*d;x,z=Y,-X;s,q=road(x,z)
    ok=(((z<-20.9)|(z>8.9))&~((x>-35)&(x<34)&(z<28.6))&~((s>-5)&(s<45)&(np.abs(q-1.2)<10.4))&~((np.abs(x+12)<4.7)&(z>27)&(z<37)))&(-noise(X,Y)*.9+.25>r.uniform(-.5,.9,n));X,Y=X[ok],Y[ok]
    from scipy.ndimage import map_coordinates as mc
    Z=mc(E['Gs'],[(Y+OY_)/6-.5-E['hy'],(X+OX_)/6-.5-E['hx']],order=1,mode='nearest');Z=CUTZ(X,Y,Z);Q=np.stack([X,Y,Z-.02],1);m=E['mat'];m('lga','#a4c56c',var=0);m('lgb','#bdd680',var=0);m('lgc','#87b05e',var=0);c=r.rand(len(Q))
    for k,(u,v) in {'lga':(0,.45),'lgb':(.45,.7),'lgc':(.7,1)}.items():t=(c>=u)&(c<v);anime.blades(k,Q[t],.27,.022,.45,3)
def signs(E):
    M=lambda n,c:(lambda m:(setattr(m,'use_nodes',True),setattr(m,'pass_index',7),setattr(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'],'default_value',c),m)[-1])(bpy.data.materials.new(n))
    ink=M('ink2',(.10,.055,.03,1));J=json.load(open('/tmp/t/forst.json'))
    def text(s,size,p,rz,mt,n=110,sp=1.12):
        from PIL import Image,ImageDraw,ImageFont
        ft=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',n);xs=[];w=0
        for q in s:xs.append(w);w+=ft.getlength(q)*sp
        im=Image.new('L',(int(w)+20,int(n*1.5)));d=ImageDraw.Draw(im);[d.text((q+10,n*.2),a,font=ft,fill=255,stroke_width=2,stroke_fill=255) for a,q in zip(s,xs)]
        a=np.pad(np.asarray(im)>127,((0,0),(1,1)));ys=np.nonzero(a.any(1))[0];my=(ys[0]+ys[-1]+1)/2;mx=a.shape[1]/2;k=size/n;V=[]
        for y in ys:
            e=np.flatnonzero(np.diff(a[y].astype(int)));V+=[((u-mx)*k,-(v-my)*k,0) for l,r in zip(e[::2],e[1::2]) for u,v in((l,y+1),(r,y+1),(r,y),(l,y))]
        me=bpy.data.meshes.new('t');me.from_pydata(V,[],[tuple(range(q,q+4)) for q in range(0,len(V),4)]);me.materials.append(mt);o=bpy.data.objects.new('t',me);o.location=(p[0],-p[1],p[2]);o.rotation_euler=(math.pi/2,0,rz);bpy.context.scene.collection.objects.link(o)
    for x,y,z,f in J['signs']:
        for tx,sz,dy in(('森林车站',.22,.055),('Forest Station',.08,-.088)):text(tx,sz,W_(x,y+dy,z+f*.004),-math.pi/2 if f>0 else math.pi/2,ink)
    q=J['exit'];text('出口',.27,W_(q[0],q[1],q[2]-.034),math.pi/2,ink,110,1.3)
    for t_,x,y,z,ax,sz in J['sign3']:
        r_={'x':0,'z':-math.pi/2}[ax];text(t_,sz,W_(x+(.004 if ax=='x' else 0),y-sz*.0,z+(.004 if ax=='z' else 0)),r_,M('wh3',(.9,.85,.72,1)) if '时刻表' in t_ else ink,110,1.15)
    x,y,z=J['board'];text('森林车站',.60,W_(x,y,z+.056),-math.pi/2,ink,110,1.3)
