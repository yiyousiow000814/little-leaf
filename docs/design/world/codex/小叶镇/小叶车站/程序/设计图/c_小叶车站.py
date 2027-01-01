# 小叶车站的两张设计图
import math,random,sys,json,gx,anime,oas,numpy as np,bpy
from gx import TREE
from shapely.geometry import Point,box
import tk;tk.DEDUP=True
TITLE='小叶车站';OUT='新_小叶车站'
V_=sys.argv[2] if len(sys.argv)>2 else ''
ST=(0.,0.,65.1);W_=lambda x,y,z:(ST[0]-z,x+ST[1],y+ST[2])
P=dict(pave=[],org=(9333,7115),land='#a9c97e',trees=['round','pine','round'],wood=.1,sea=False,noclouds=True,horizon='#a8c088',lowhor=True,rc={'石砖':'#dccfb8','平石收边':'#d6cab6','巷子':'#d3c6b0','人行道石板':'#ddd2be','步道红砖':'#d8a88c','柏油（大街）':'#b3b0b4','柏油（公路）':'#aba8ac'},pc=dict(plaza='#ddd0b8'))
STY=dict(kind='pl',walls=['#f8efdc','#f3e2c8','#f6ead2','#ecd3b6'],paint=['#6f9f86','#7fa3b4','#b9806a','#6f9f86'],two=.75,shopfl=[2,2,3],shut=1.,boxes=.7,pitch=.62,eave=.5,win=(1.0,1.35),fence='wood')
IDS=(1925,1926,1927,1928,1929,13308,13309,13310,17351,17352,17353,17354)
exec(open('/tmp/t/lA.py').read())
A.update(sun=(118,40),river=True,fogd=1700,tmb=14,sat=1.03,shc='#bdbbe4',bounce='#e2c4b4',lsh=None,size=(2400,1350))
LK={'月台':dict(glmed=True,aod=2.2,shk=.98,bounce='#ecccb8')};A.update(LK.get(V_,{}))
FAR=420
NTREE=0;NI_=False
V={'全站':((14,-86,17),(-6,10,66.5),24,(0,-10),110),'月台':((-12.0,30.2,3.75),(-14.1,0,67.25),21,(-14,5),70)}
if __import__('os').path.exists('/tmp/t/viewl.py'):exec(open('/tmp/t/viewl.py').read())
exec(open('/tmp/t/lmats.py').read());exec(open('/tmp/t/lgrass.py').read())
def MATS(E):gx.base(E,{})
def PRE(E):MATS(E);oas.mats(E)
ROUND=gx.ROUND;PINE=gx.PINE
def EDIT(R):
    b=box(9333-24,7115-62,9333+40,7115+92)
    R['房子']=[(g,p) for g,p in R['房子'] if p.get('id') not in IDS]
    R['线状物']=[(g,p) for g,p in R['线状物'] if not g.intersects(b)]
    R['小物件']=[(g,p) for g,p in R['小物件'] if not g.intersects(b) or p['kind']=='lamp']
    R['地块']=[(g,p) for g,p in R['地块'] if p['kind']!='platform'];R['铁路']=[]
def GROUND(im,b,hf):          # 轨道两边一律草地，不留地图上切开的色块
    from PIL import ImageDraw
    d=ImageDraw.Draw(im);k=im.size[0]/(b[2]-b[0]);r=lambda x0,y0,x1,y1,c:d.rectangle(((x0-b[0])*k,(y0-b[1])*k,(x1-b[0])*k,(y1-b[1])*k),fill=c)
    r(-22,-62,38,95,'#a9c97e');r(-13,-230,24,-60,'#a9c97e');r(24,-150,44,-38,'#a9c97e');r(-24,-150,-12,-58,'#a9c97e');r(-13,90,24,250,'#a9c97e');r(33,-60,42,60,'#a9c97e');r(21,-40,33,43,'#cfc3ac');r(25,43,32,110,'#c3b9a8')
    if V_=='正门':          # 站前广场铺石板
        rr=random.Random(5);r(-58,-44,-34,44,'#ddd0b6')
        for i in range(-94,-54):
            x0=i*.62;y=-44+(i%2)*.6
            while y<44:h=rr.choice((.9,1.2,1.5));v=rr.choice(('#e0d4bb','#d8cab0','#dccfb4','#d4c7ad'));r(x0+.02,y+.02,x0+.60,y+h-.02,v);y+=h
    import pickle;from PIL import Image;from shapely.geometry import box as bx
    rg=bx(9333+33,7115-160,9333+80,7115+160);U=lambda P:[((x-9333-b[0])*k,(y-7115-b[1])*k) for x,y,*_ in P]
    for mt,cc in(('人行道石板','#ddd2be'),('柏油（大街）','#a3a5b1')):          # 仓库街照地图画回来
        for g,p in pickle.load(open('/tmp/t/r_小叶镇.pkl','rb'))['路面']:
            if p.get('material')!=mt or not g.intersects(rg):continue
            for q in getattr(g.intersection(rg),'geoms',[g.intersection(rg)]):
                if q.geom_type!='Polygon':continue
                m=Image.new('L',im.size);dm=ImageDraw.Draw(m);dm.polygon(U(q.exterior.coords),fill=255);[dm.polygon(U(i.coords),fill=0) for i in q.interiors];im.paste(Image.new('RGB',im.size,cc),(0,0),m)
    ctr=lambda y:47.6+.222*(y+15) if y<5 else 52.0+.145*(y-5)          # 仓库街中线
    for i in range(-8,8):
        y=-4+i*5.
        if abs(y+4)>4:d.line([((ctr(y)-b[0])*k,(y-b[1])*k),((ctr(y+2.2)-b[0])*k,(y+2.2-b[1])*k)],fill='#efeef0',width=max(1,int(.14*k)))
    for i in range(-5,6):x=ctr(-4)+i*1.0;r(x-.24,-6.0+i*.0,x+.24,-2.0,'#f4f3f2')
    return im
def ss_(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def CUTZ(a,b,z):
    x=b;w=-a;q=-2.05+65.1;z0=z          # x 沿轨道，w 往西为正
    ins=(x>-58)&(x<92)
    top=65.1+np.interp(x,[-60,38,50,62,90],[4.98,4.98,3.55,2.2,1.4])-.03
    k=ss_(-75,-58,x)*(1-ss_(50,95,x))*(1-ss_(34,52,w));west=z*(1-k)+top*k          # 挡土墙后面的地跟墙头一样高
    z=np.where((w>21.9)&ins,west,z)
    z=np.where((w<=22.05)&(w>-20.6)&ins,q,z)
    we=65.1+np.interp(x,[-60,-14,2,25,42],[5.5,4.98,4.98,4.4,3.7])-.08;pr=np.interp(x,[-60,-40,-30,-20,-10,0,10,20,30,40],[70.95,70.9,70.9,70.8,70.6,70.3,69.9,69.6,69.2,68.8])
    kb=np.interp(x,[-60,-40,-20,-6,8,30,60],[31.,35.8,40.7,43.9,46.8,49.9,54.]);wd=-w;ek=np.clip((wd-34)/np.maximum(kb-3.1-34,.5),0,1)
    fl=(1-ss_(40,52,np.abs(x)));zr=np.where(wd<kb+7,np.maximum(z,pr),z);zr=zr*fl+z*(1-fl)
    yd=np.where(wd<34.4,65.38-.06,np.where(wd<kb-3.1,we*(1-ek)+pr*ek,np.where(wd<kb-.9,pr-.35,zr)));yd=np.where((x>-21)&(x<11)&(wd>=34.4)&(wd<kb-.9),np.minimum(yd,69.6-.012*(x+20)*0),yd);t=np.clip((-w-20.6)/9,0,1);dx=np.clip(np.where(x<0,-41-x,x-43)/8,0,1)
    z=np.where((w<=-20.6)&ins,(q*(1-t)+z*t)*dx+yd*(1-dx),z)
    tw=np.clip((w-11)/10,0,1);te=np.clip((-w-13)/9,0,1);cut=np.where((w<=11)&(w>=-13),q,np.where(w>11,q*(1-tw)+np.maximum(z0,q)*tw,q*(1-te)+np.maximum(z0,q)*te))
    return np.where(ins,z,cut)
_LM=[]
def LAMPF(x,y,z,a,a_=0):
    if -23<x<24 and -62<y<92 and not a_:return
    if not _LM:
        old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath='story/路灯/第二版/模型/小叶镇_大街_低.glb');new=[o for o in bpy.data.objects if o not in old];me=[o for o in new if o.type=='MESH'][0].data
        for i,sl in enumerate(list(me.materials)):
            n=sl.name;print('灯',n);glow='芯' in n;c='#fff0c8' if glow else '#d8d0c0' if '石' in n else '#9ccb78' if '叶' in n else '#5f9078'
            m=bpy.data.materials.new('ylp%d'%i);m.use_nodes=True;m.pass_index=4 if glow else 7;b=m.node_tree.nodes['Principled BSDF'];q=(*anime.lin(anime.hx(c)),1);b.inputs['Base Color'].default_value=q;b.inputs['Emission Color'].default_value=q;b.inputs['Emission Strength'].default_value=.95 if glow else 0;me.materials[i]=m
        for o in new:bpy.data.objects.remove(o)
        _LM.append(me)
    o=bpy.data.objects.new('ylp',_LM[0]);o.location=(x,-y,z);o.rotation_euler=(0,0,math.radians(a));bpy.context.scene.collection.objects.link(o)
def things(E):
    for x,z,h in((-51,20.6,0),(38,20.6,0),(48,20.6,0),(-51,-.28,.15),(43,-.28,.15),(80,-.28,.15)):LAMPF(*W_(x,h,z),90,1)
    for x,z in((-56,24.5),(-43,24.5)):LAMPF(*W_(x,5.,z),90,1)
    r=random.Random(3)
    import pickle;from shapely.geometry import Point;from shapely.ops import unary_union
    _Q=pickle.load(open('/tmp/t/r_小叶镇.pkl','rb'));_rd=unary_union([g for g,p in _Q['路面'] if p.get('material') in('柏油（大街）','人行道石板') and g.distance(Point(9383,7110))<120]).buffer(.5);onroad=lambda a,b:_rd.contains(Point(a+9333,b+7115))
    for x,w,s in((-63,27,1.1),(-72,31,1.25),(-50,29,.95),(-84,26,1.0),(-96,33,1.2),(44,31,1.05),(57,29,1.2),(72,27,1.0),(88,31,1.2),(-46,-33,1.1),(-58,-36,1.25),(-70,-30,1.0),(-84,-34,1.2),(48,-30,1.1),(60,-34,1.25),(75,-29,1.0),(90,-35,1.2),(104,-28,1.1),(-100,-29,1.1),(5,-47,1.0),(22,-49,1.15),(-22,-48,1.05),(-34,-46,1.2),(-10,-52,1.1),(38,-46,1.2),(52,-42,1.05),(118,-32,1.2),(132,-26,1.1),(148,-34,1.25),(112,30,1.15),(128,26,1.05),(146,34,1.2),(165,-28,1.2),(170,28,1.1),(190,-34,1.2),(196,32,1.2),(-112,17,1.0),(-126,22,1.2),(-141,16,1.1),(-158,23,1.2),(-176,18,1.1),(-108,-20,1.1),(-122,-26,1.2),(-136,-19,1.05),(-152,-25,1.2),(-170,-20,1.1),(-190,-26,1.2),(-196,22,1.2),(-20,-54,1.3),(-29,-57,1.25),(-8,-60,1.35),(4,-63,1.3),(16,-61,1.35),(30,-66,1.3),(-38,-54,1.2),(-48,-52,1.3),(44,-70,1.35),(60,-60,1.3),(80,-66,1.3),(-128,14,1.0),(-150,13.5,1.1),(-172,14,1.1),(-130,-14.5,1.0),(-156,-14.5,1.1),(-182,-14.5,1.1)):
        a,b,_=W_(x,0,w)
        if w<-34 and (onroad(a,b) or (-24<x<16 and w>-47)):continue
        if E['dc'](a,b)>14:TREE(E,a,b,E['H'](a,b)-.1,s,r.choice(['lfg','lfg','lfh']))
    import csv
    WK={'樱花树':'lfg','阔叶树':'lfg','竹丛':'lfh','橙黄秋叶树':'lfh','针叶树':'lfp','疏林的树（黄绿）':'lfh'};k=0
    for q in csv.DictReader(open('game/docs/design/world/codex/小叶镇/地图/野树.csv',encoding='utf-8-sig')):
        a,b=float(q['x'])-9333,float(q['y'])-7115
        if E['ok'](a,b,420) and E['dc'](a,b)>12 and not(-26<a<42 and -64<b<96):TREE(E,a,b,E['H'](a,b),max(.7,min(1.5,float(q['树冠半径'])/3.9)),WK.get(q['种类'],'lfg'));k+=1
    print('野树',k)
    J=json.load(open('/tmp/t/leaf.json'))
    for x,y,z in J['trees']:p=W_(x,y,z);anime.leaftree(p[0],p[1],p[2],1.0,3.0,2.3,'lfg',D=E['dc'](*p[:2]),seed=int(abs(x)))
    for x,z in((-20.5,-36.9),(8.6,-39.5)):LAMPF(*W_(x,5.12+(.35 if x<0 else -.05),z),180,1)
    station(E);grassy(E);signs(E)
def signs(E):
    F=bpy.data.fonts.load('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc');ink=bpy.data.materials.new('ink2');ink.use_nodes=True;ink.pass_index=7;ink.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.045,.085,.06,1)
    wht=bpy.data.materials.new('wht2');wht.use_nodes=True;wht.pass_index=7;wht.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.95,.90,.78,1)
    J=json.load(open('/tmp/t/leaf.json'))
    def text(s,size,p,rz,mt,n=110,sp=1.12):       # 把字画成一行一行的小片，不靠字体的轮廓
        from PIL import Image,ImageDraw,ImageFont
        ft=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',n);xs=[];w=0
        for q in s:xs.append(w);w+=ft.getlength(q)*sp
        im=Image.new('L',(int(w)+20,int(n*1.5)));d=ImageDraw.Draw(im);[d.text((q+10,n*.2),a,font=ft,fill=255,stroke_width=2,stroke_fill=255) for a,q in zip(s,xs)]
        a=np.pad(np.asarray(im)>127,((0,0),(1,1)));ys=np.nonzero(a.any(1))[0];my=(ys[0]+ys[-1]+1)/2;mx=a.shape[1]/2;k=size/n;V=[]
        for y in ys:
            e=np.flatnonzero(np.diff(a[y].astype(int)));V+=[((u-mx)*k,-(v-my)*k,0) for l,r in zip(e[::2],e[1::2]) for u,v in((l,y+1),(r,y+1),(r,y),(l,y))]
        me=bpy.data.meshes.new('t');me.from_pydata(V,[],[tuple(range(q,q+4)) for q in range(0,len(V),4)]);me.materials.append(mt);o=bpy.data.objects.new('t',me);o.location=(p[0],-p[1],p[2]);o.rotation_euler=(math.pi/2,0,rz);bpy.context.scene.collection.objects.link(o)
    for x,y,z,f in J['signs']:
        for tx,sz,dy in(('小叶车站',.22,.055),('Little Leaf Station',.08,-.088)):text(tx,sz,W_(x,y+dy,z+f*.004),-math.pi/2 if f>0 else math.pi/2,ink)
    EX_=(-14.,2.);x,y,z=J['east'];text('小叶车站  东口',.62,W_(x,y,z),math.pi/2,ink,110,1.12)
    for x_,rz_ in((EX_[0]-.13,math.pi),(EX_[1]+.13,0)):text('小叶车站  东口',.46,W_(x_,5.+3.66,-28.1),rz_,ink,110,1.12)
    for e in(-1,1):text('小叶车站',.9,W_(e*37.05,9.80,28.4),math.pi if e<0 else 0,wht,110,1.3)
    text('小叶车站',.44,W_(0,9.13,40.03),-math.pi/2,ink,110,1.12)
    for tx,u in(('售票 1',-17.2),('售票 2',-14.6)):text(tx,.17,W_(u,7.45,30.60),math.pi/2,ink)
    text('时 刻 表   Departures',.17,W_(-4.7,8.445,34.38),math.pi/2,wht)
    for x,y,z in J['clocks']:
        for s in(-1,1):
            for a,l,w in((2.35,.13,.012),(5.25,.19,.008)):E['cyl']('ink',W_(x+s*.085,y,z),W_(x+s*.085,y+math.cos(a)*l,z+math.sin(a)*l*s),w,5)
V['东口']=((59,8.8,2.4),(36,-6.9,73.35),31,(40,-4),60)
if V_=='东口':A.update(aod=2.6)
V['站名']=((-14.7+6,17.4+1.,3.6),(-14.7,17.4,67.5),30,(-14,15),30)
V['正门']=((-52.5,10.5,1.75),(-38,-1.4,73.6),20.76,(-38,0),60)
V['厅里']=((-23.1,5.6,1.65),(-32.8,-6.8,72.35),15.,(-30,0),40)
if V_=='厅里':A.update(aod=1.2,bounce='#f2dcc4',shc='#e8dccb')
if V_ in('正门','厅里'):A.update(sun=(312,44))
