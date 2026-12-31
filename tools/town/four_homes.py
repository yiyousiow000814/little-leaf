"""PR 740 exterior reference adapters. Bake only house geometry, never the example scenes."""
import ast
import hashlib
import json
import math
import random
import re
from types import SimpleNamespace

import numpy as np
import mesh
from bake_town import Archive, geo, read, topo

# Pin the exact supplied programs. Their top-level code assumes the designer's
# local machine and camera files. Use just the reviewed modelling definitions.
SOURCES = {
    'dao': ('2d5a1446575a330ba0a4244b8daf9906f008dcca461287c2d69e21abfafd722f', 'stack res boards win boat'),
    'chwan': ('9d6381cd828b5ee2bb5d2edaa7d9660dfa1a0dc43199a5343a9341a6a640de24', 'draw sign DC'),
    'xue_li': ('e7523f2a3450d59d763196158e6e37cadca42f70054f40075629c2afcb1434f7', 'PR prof hat eyelid bank old'),
    'wu': ('cec6df3bdac2cb478de9f0b78cd6bdc83b83e589eb2715a727e6df88f8f3d7ae', 'tower sroof rail'),
    'chwu': ('ad097c7b80b5c4b94753d05abefd8d4f861fd68b6068e7dc88aa0ef349192f32', 'HOUSE CK SHN'),
    'chxin': ('257363326cb31341297d0050d6be08be9bd71c7b1434541bb602c2f02a33cb55', 'dense frame two build'),
    'chao': ('b0fe02e0650f824ee00dfa697561c4ccb1bbf5a5ece62b6ba388086b45ee91b0', 'poly thatch simple_door window btube'),
    'chdi': ('91bd0c5999ba9c051f7f46a0858912b6cc414860afa7ddcb344603739b85dc29', 'door skirt planks railing hdi side rad_ Z0'),
    'jing': ('d03db1d7aa680d8f61791d62c3ce81ae4ae833747a606ea42978166f54dee3eb', 'tube curve petal leafroof fruit pod bark home fern shroom'),
    'chlin': ('939f0d8f8031e3941e1f0d4e1e850e1237ccbb6c89d17a41f4ef2ea6151040c9', 'extra2 ropes2 LQ LEAF'),
}
PROGRAMS = {'千层湾': ('dao','chwan'), '雪笠村': ('xue_li',),
            '雾泉乡': ('wu','chwu'), '精灵森林': ('jing','chlin','chxin','chao','chdi')}
COLORS = dict(
    wl0='7c5f50',wl1='c79a6c',wl2='5b4a48',wl3='92705e',dr0='3f7fae',dr1='d1583f',
    dr2='e8ab3e',dr3='3f9a8c',dr4='e9e2d0',nb0='6f94b8',cla='efdfc0',clb='e2c69c',bam='d9bd72',
    sw0='94867a',sw1='b69a72',sw2='dab466',sw3='f6cf66',swd='75675f',tar='5f5358',grf='93b85c',
    lgb='7fb65c',lgs='f4cf66',lgt='cfa659',bal='c4bcab',dark='393438',paper='ffe0a0',
    pl='eee4cf',gls0='75949d',gloP='ffd58e',gloW='ffe6a2',gloH='ffb660',noW='faf5eb',
    th0='b5814c',th1='a47b54',th2='89614a',th3='d1a36d',thd='544038',snw='f5f6ff',
    sh0='8d7c7a',sh1='7d7078',sh2='97857a',pla='eadcc4',cu0='a87256',cu1='759994',
    tv0='d8ccba',tv1='eee1cf',tur='76baba',nk0='e0773a',nk1='2f7f8a',nk2='b8443c',wtr='628f99',
    bk0='8a7458',bk1='6f5c4a',bk2='9a8464',ms0='8fc25c',ms1='6aa658',lv0='7cb25a',
    lv1='5f9c5c',lv2='a4c766',bkd='66543f',rs0='b4b6a0',rs1='9aa088',rs2='c4bfa6',
    brk0='94805f',brk1='8a7556',dkw2='5d4632',dim2='a89a62',drk='3b2f26',gloG0='ffe9b4',
    mo0='6f9a4a',mo1='86ad55',mo2='557f42',nlc9b45a='c9b45a',
    wv0='c9ac74',wv1='b2935f',dkw='5a4636',hol='4f4a40',vn='6f9a4c',cap='d8f0dc',mst='efe6cc',
    gw0='ffe6a2',lfb='7cbc64',lfe='94cc66',lgf='6fb25c',lgg='92c662',gloL='efffb8',gloT='a4ffe4',
    pot0='b98a68',pot1='9a7a5e',pot2='c9b594',
)
FINISH = {m:key for key,ms in {
    'Thatch':'sw0 sw1 sw2 sw3 swd th0 th1 th2 th3 thd lgs lgt',
    'Stone':'bal rs0 rs1 rs2', 'SnowDrift':'snw', 'Copper':'cu0 cu1',
    'Linen':'nk0 nk1 nk2', 'Walls':'cla clb pla', 'Windows':'gloP gloW gw0 gloG0',
    'PorchLight':'gloL gloT gloH', 'Paint':'gls0 paper pl tur wtr lgb',
}.items() for m in ms.split()}


def ignore(*args, **kwargs):
    # The offline renderer's glow sprites and lights are handled in Godot.
    pass


class Frame(mesh.Frame):
    """Reference coordinates are (right, outwards, up), with a clockwise map angle."""
    def __init__(self,x=0,y=0,a=0,z=0):
        super().__init__(x,y,z,a,'Timber')

    __call__ = mesh.Frame.at

    def paint(self,m):
        self.key = self.override or FINISH.get(m,'Timber')
        return self.colors[m] if not m.startswith('#') else m

    def box(self,m,x0,y0,z0,x1,y1,z1):
        c=self.paint(m)
        self.b((x0+x1)/2,(y0+y1)/2,(z0+z1)/2,abs(x1-x0),abs(y1-y0),abs(z1-z0),c)

    def cyl(self,m,p,q,r,n=7,r2=None):
        self.rod(p,q,r,self.paint(m),r2,n)

    def ball(self,m,p,r,k=1,n=7):
        super().ball(*p,r,self.paint(m),rz=k,n=n)

    def quad(self,m,points,*args):
        c=self.paint(m)
        for b,d in zip(points[1:],points[2:]):
            self.tri(points[0],b,d,c)


def panel(f,transform,m,x0,y0,z0,x1,y1,z1):
    f.box(m,*transform(x0,y0),z0,*transform(x1,y1),z1)


def side(f,s,w,d):
    return {'f':lambda t,o:(t,d+o),'b':lambda t,o:(t,-d-o),
            'l':lambda t,o:(-w-o,t),'r':lambda t,o:(w+o,t)}[s]


def foliage(E,kind,x,y,z,r,D=20,seed=1):
    """The reference calls an external leaf renderer. Retain its canopy centres and radii."""
    rng=random.Random(seed)
    for j in range(12):
        a=j*2.4
        h=1-2*j/12
        rad=r*.63*math.sqrt(1-h*h)
        u=x+rad*math.cos(a)
        v=y+rad*math.sin(a)
        w=z+h*r*.56
        E['ball'](kind,(u,v,w),r*rng.uniform(.39,.52),.74,9)
        for t in range(6):
            angle=t*math.tau/6
            E['ball']('lfb' if j%3 else 'lfe',(u+math.cos(angle)*r*.33,v+math.sin(angle)*r*.33,w+r*.09),
                      r*.19,.79,5)


def straw(m,points,h,w,tilt,seed):
    rng=random.Random(seed)
    f=Frame()
    c=f.paint(m)
    for x,y,z in points[::3]:
        f.tri((x-w,y,z),(x+w,y,z),(x+rng.uniform(-w,w),y+w,z-h*rng.uniform(.5,1.2)),c)


def load_programs(d,spec):
    Frame.override=None
    Frame.colors=COLORS.copy()
    if d.name=='雾泉乡':Frame.colors.update(wl0='5a4246',wl1='8a6154',wl2='4d3a42',bal='aa9d91')
    if d.name=='雪笠村':Frame.colors.update(wl0='6b5450',wl1='a07a64')
    ns=dict(math=math,random=random,np=np,two=Frame.quad,lam=ignore,glow=ignore,
            anime=SimpleNamespace(blades=straw,puff=ignore),leafs=foliage,B=panel,face_=side,
            P={'org':(0,0)},SP=spec.copy(),CLR=None,DARK=False,SMK=None)
    for module in PROGRAMS[d.name]:
        path=d/'房子设计'/'参考程序'/(module+'.py')
        source=path.read_text('utf8')
        digest,names=SOURCES[module]
        if hashlib.sha256(source.encode()).hexdigest()!=digest:
            raise ValueError('Review changed reference before baking: '+str(path))
        if d.name=='精灵森林':
            from tree_house import adapt
            source=adapt(module,source,ns)
        keep=names.split()
        tree=ast.parse(source)
        tree.body=[node for node in tree.body if (
            isinstance(node,ast.FunctionDef) and node.name in keep or
            isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name) and node.targets[0].id in keep)]
        exec(compile(tree,str(path),'exec'),ns)
        ns[module]=SimpleNamespace(**{n:ns[n] for n in keep})
    if d.name=='精灵森林':
        for s in spec.values():
            for label,prefix in [('墙色','nw'),('叶色','nl')]:
                for c in s['外观'][label]:Frame.colors[prefix+c[1:]]=c
        for i,colors in enumerate(ns['LEAF']):
            for j,c in enumerate(colors):
                Frame.colors[f'lh{i}_{j}']=c
    if d.name=='千层湾':
        def floating(*args,**kwargs):
            Frame.override='BayBoat'
            try:ns['dao'].boat(*args,**kwargs)
            finally:Frame.override=None
        ns['boat']=floating
    world=Frame()
    env=dict(Fr=Frame,face=world.quad,cyl=world.cyl,ball=world.ball,NIGHT=True,
             C=SimpleNamespace(DARK=True,SMK=None),lamp=ignore,H=topo.z,dc=lambda x,y:24,OX=0,OY=0)
    return SimpleNamespace(**{k:v for k,v in ns.items() if not k.startswith('_')}),env

def datum(row):
    p=row['位置']
    return Frame(*p['门面正中'],math.atan2(p['往右'][1],p['往右'][0]),p['一楼地板海拔'])


def specs(d):
    folder=d/'房子设计'
    designs={}
    for file in sorted((folder/'房子').glob('*.json'))+[folder/'公共房子.json']:
        if not file.exists():continue
        raw=json.loads(file.read_bytes())
        for r in raw.values() if isinstance(raw,dict) else raw:
            key=str(r.get('号',r['编号']))
            assert key not in designs,key
            designs[key]=r
    return designs


def bay(E,ref,s):
    ref.draw(E,s)
    X=s['外观']
    channel=X.get('水道')
    if channel:
        f=datum(s)
        x,_,u,_=channel['范围']
        slope=channel['之后']
        a,b=-slope['从'],-slope['到']
        h,k=slope['起高'],slope['底高']
        f.quad('bal',[(x,b,k),(u,b,k),(u,a,h),(x,a,h)])
        edge=x if channel['平台在']=='左' else u
        sign=-1 if channel['平台在']=='左' else 1
        f.box('bal',edge,b,-.02,edge+sign*.25,-channel['范围'][1],.06)
        if s['编号']==383:
            f.cyl('dark',(x,b,k+.02),(u,a,h+.02),.035,5)
            f.cyl('bam',(x,-s['深'],.5),(sum([x,u])/2,-X['船']['中'][1],-.9),.02,4)


def inn(E,ref,s,mist):
    k=s['编号']
    ref.HOUSE(E,dict(id=k,main=True,kind='house'))
    X=s['外观']
    if k==252:return
    f=datum(s)
    tower=X.get('汽楼')
    if tower:
        x,v=tower['中']
        mist.append([k,*f(x,-v,tower['塔顶']+.3)])
    for a,b,c,d in (X.get('后面的澡堂') or {}).get('边',[]):
        mist.append([k,*f((a+c)/2,-(max(b,s['深']-.2)+d)/2,5.4)])
    pool=X.get('门外泡脚池')
    if pool:
        x,v=pool['中']
        mist.append([k,*f(x,-v,pool['高'])])


def forest(E,ref,s):
    ref.hdi(E,s,{})
    # Flat riverstone where the real path-to-sill drop exceeds one step.
    f=datum(s)
    door=next(d for d in s['里面'][0]['门'] if d['种']=='大门')
    x,v=door['中']
    gap=f.h-float(topo.ground(*f(x,.53-v)[:2]))
    if gap>.24:
        f.cyl('rs1',(x,.53-v,-gap-.21),(x,.53-v,-gap/2),.79,14,.73)


def sample_house(E,ref,p,ropes,deck_heights):
    # The agreed repair shop keeps its original silhouette and deck.
    part=p['parts'][0]
    k=p['id']
    q=dict(part,id=k,a=part['angle'])
    deck=[]
    def record(m,points,*args):
        if m=='wv0' and len(points)==3 and not deck:
            deck.append(points[0])
        E['face'](m,points,*args)
    ref.home(dict(E,face=record),q)
    x,y,z=deck[0]
    for line,_ in ropes:
        for u,v in (line.coords[0],line.coords[-1]):
            if math.hypot(u-x,v-y)>12:continue
            deck_heights[u,v]=z
            g=Frame(x,y,math.atan2(v-y,u-x),z)
            length=math.hypot(u-x,v-y)
            for t in np.arange(5.65,length,.31):
                g.box('wv1',t,-.8,-.12,t+.30,.8,0)
            for s in (-.8,.8):
                for h in (.5,1.):g.cyl('vn',(5.65,s,h),(length,s,h),.04,5)
                for t in (5.65,length):g.cyl('bk1',(t,s,0),(t,s,1),.055,6)


def bake(d,out):
    houses=list(geo('房子'))
    levels={k:v for k,*v in read('房子高度.json')['房子']}
    data=specs(d)
    for key,s in data.items():
        s['位置']['一楼地板海拔']=levels[int(key.rstrip('b'))][0]
    ref,E=load_programs(d,data)
    if d.name=='千层湾':
        import reg_homes,reg_trades
        objects=list(geo('小物件'))
        reg_homes.configure(d,topo,houses,objects)
        reg_trades.configure(d,topo,houses,objects)
    archive=Archive(out,'houses')
    anchors={}
    used=set()
    mist=[]
    roofs={}
    ropes=[(g,p) for p,g in geo('线状物') if p['kind']=='rope'] if d.name=='精灵森林' else []
    deck_heights={}
    for p,g in sorted(houses,key=lambda row:row[0]['id']):
        k=p['id']
        key=str(k)
        row=data.get(key)
        if k==127 and d.name=='精灵森林':
            from tree_house import abandoned
            abandoned(E,ref,p,ropes,levels[k][0],Frame)
        elif k==150 and d.name=='精灵森林':
            sample_house(E,ref,p,ropes,deck_heights)
        elif d.name=='千层湾':
            if k==7989:
                reg_homes.build(p,g,levels,topo.z)
                reg_trades.build(p,g,levels,topo.z)
            else:bay(E,ref,row)
            roofs[key]=[len(row['外观']['屋顶'].get('每层',[])),row['外观'].get('门颜色','').lstrip('#')]
        elif d.name=='雾泉乡':inn(E,ref,row,mist)
        elif d.name=='精灵森林':forest(E,ref,row)
        else:
            snow(E,ref,row,mist)
            if key+'b' in data:
                snow(E,ref,data[key+'b'],mist)
                used.add(key+'b')
        if row:used.add(key)
        assert any(mesh.groups.values()),k
        anchors[key]=[g.centroid.x,levels[k][0],g.centroid.y,0,0,p['parts'][0]['angle'],p['kind'],p.get('door')]
        archive.drain(k)
    assert used==data.keys(),data.keys()-used
    if d.name=='精灵森林':
        E['R']={'线状物':ropes}
        # The reference falls back to terrain + 6.4 where no new spec exists.
        # Match the actual retained platform vertices instead.
        E['H']=lambda x,y: deck_heights[x,y]-6.4 if (x,y) in deck_heights else topo.z(x,y)
        ref.ropes2(E)
        archive.drain()
    archive.close(dict(anchors=anchors,count=len(anchors),designs=len(data),chimneys=mist,thatch=roofs,ropes=len(ropes)))


def shed(f,w,d,roof,wall):
    o=roof['出檐']
    a,b=roof['前檐'],roof['后檐']
    x=w/2+o
    points=[(-x,o,a),(x,o,a),(x,-d-o,b),(-x,-d-o,b)]
    for m,height in [('th1',roof['草厚']),('snw',.4 if o>.5 else .3)]:
        raised=[(u,v,h+height) for u,v,h in points]
        f.quad(m,points)
        for j,p in enumerate(points):
            f.quad(m,[points[j-1],p,raised[j],raised[j-1]])
        points=raised
    f.quad('snw',points)
    if not wall:
        for u in np.linspace(-w/2+.12,w/2-.12,max(2,round(w/3.2)+1)):
            for v,h in [(-.12,a),(.12-d,b)]:
                f.cyl('wl0',(u,v,-.5),(u,v,h),.12 if o>.5 else .07,6)


def hearth(f,X):
    d=X['地台']
    f.cyl('bal',(0,0,-1.5),(0,0,d['高']),d['半径'],36)
    f.cyl('wl1',(0,0,d['高']),(0,0,d['木地板高']),d['上面木地板半径'],36)
    for i in range(4):
        frame=Frame(f.x,f.y,f.a+i*math.pi/2,f.h)
        for j in range(2):
            frame.box('bal',-1.2,7.2+.32*j,-1.,1.2,7.52+.32*j,.34-.17*j)
    for i,col in enumerate(X['柱']):
        x,y=col['中']
        f.cyl('wl1' if i==0 else 'wl0',(x,6-y,.3),(x,6-y,col['高']),col['直径']/2,8)
        t=math.tau*(i+.5)/9
        u,v=5.3*math.cos(t),4.9*math.sin(t)
        f.cyl('wl0',(u,v,3.6),(u,v,3.2),.018,4)
        f.cyl('gloH',(u,v,2.85),(u,v,3.2),.12,8,.14)
    f.cyl('bal',(0,0,.5),(0,0,1.15),1.55,18,1.7)
    f.cyl('dark',(0,0,1.15),(0,0,1.18),1.4,18)
    for j in range(16):
        a=j*2.4
        x,y=math.cos(a),math.sin(a)
        f.cyl('gloH' if j%3 else 'gloP',(.72*x,.72*y,1.15),(.18*x,.18*y,2.2+.6*math.sin(a)),.19,7,.01)


def hat_vent(vertices,x,y,z):
    """Anchor to the rim of the skewed roof, not the nominal hat centre."""
    rim=[(u,v) for u,v,h in vertices if abs(z-h)<.015 and abs(u-x)<1.2 and abs(v-y)<1.2]
    if not rim:
        raise ValueError(f"No smoke outlet near {x}, {y}, {z}")
    return [*(round((min(axis)+max(axis))/2,3) for axis in zip(*rim)),round(z,3)]


def snow(E,ref,s,mist):
    k=s['编号']
    f=datum(s)
    X=s['外观']
    w,d=s['宽'],s['深']
    roof=X['屋顶']
    wall=X.get('墙')
    if k==269:
        x,y,z=f(0,-d/2)
        ref.old(E,dict(x=x,y=y,z=z,w=w,d=d,a=f.a))
        ref.bank(E,Frame(x,y,f.a,z),w,d,k,True)
        return
    if '前檐' in roof:
        shed(f,w,d,roof,wall)
    else:
        for i,r in enumerate(roof.get('两顶',[roof])):
            x,v=r.get('中',[0,d/2])
            g=Frame(*f(x,-v)[:2],f.a,f.h)
            store=r['形']=='小雪笠' if '形' in r else False
            seed=r.get('种子',k+i)
            W,D=r['底宽'],r['底深']
            lift=.15 if k==2409 else r.get('门上掀起',1.35)/1.35
            P=ref.hat(E,g,W,D,r['檐口'],r['高'],seed,True,True,lift,
                      1.35 if store else .9 if k==2409 else 1.,not store)
            if not store:
                x1,y1,z=P(0,1)
                rim=(p for face in mesh.groups["Thatch"] for p in face[:3])
                mist.append([k,*hat_vent(rim,*g(x1*.2,y1*.2,z))])
            if k==2409:hearth(g,X)
            for j,q in enumerate(r.get('掀窗',[])):
                t=math.radians(q['角'])
                ref.eyelid(E,g,P,t,q['s'],q['宽'],q['高'],(j+k)%5!=0)
                if k==265 and j==0:
                    x1,y1,z=P(t,q['s'],.34)
                    g.cyl('cu1',(x1-.79,y1+.16,z),(x1-.74,y1+.56,z+.61),.026,6)
            if k==302:
                g.quad('sw3',[P(t,u,.055) for t,u in [(2.8,.68),(3.45,.68),(3.45,.75),(2.8,.75)]])
            if X.get('雪堆'):ref.bank(E,g,W,D,seed,True,.7,.62,.5)
    if wall:
        circle=s['外边']
        h=wall['高']
        for j,(x,y) in enumerate(circle):
            u,v=circle[j-1]
            col='wl0' if s['用途']=='小仓' else 'wl1' if j%3 else 'wl3'
            f.quad(col,[(x,-y,-1.6),(u,-v,-1.6),(u,-v,h),(x,-y,h)])
        if len(circle)>4:
            for j in range(16):
                x,y=circle[j*len(circle)//16]
                f.cyl('wl0',(x,-y,-.4),(x,-y,h),.13,7)
        for j,q in enumerate(s['里面'][0]['窗']):
            x,v=q['中']
            g=Frame(*f(x,-v)[:2],f.a-math.radians(q['朝'])-math.pi/2,f.h+q['底'])
            a,b=q['宽']/2,q['高']
            g.box('wl0',-a-.08,0,-.08,a+.08,.43,b+.08)
            g.box('gloP' if (j+k)%5 else 'gls0',-a,.08,0,a,.45,b)
            g.box('wl0',-.035,.21,0,.035,.49,b)
        door=X.get('门')
        if door:
            a=door['宽']/2
            h=door['高']
            y=-min(v for u,v in circle)
            for x in (-4.8,4.8) if k==2360 else (0,):
                f.box('wl0',x-a-.13,y-.32,-.1,x+a+.13,y+.13,h+.15)
                if k==2382:
                    for u in (x-a,x):f.box('wl1',u,y+.13,.0,u+a-.02,y+.25,h)
                    continue
                c=('#c8503f' if x<0 else '#3f6f98') if k==2360 else re.search(r'#[0-9a-f]{6}',door['说明'])[0]
                if s['用途']=='小仓':
                    f.box(c,x-a,y+.13,.0,x+a,y+.21,h)
                else:
                    f.box('dark',x-a,y+.12,0,x+a,y+.17,h)
                    f.box('wl1',x-a,y+.17,0,x,y+.19,h)
                    for j in range(5):
                        u=x-a+2*a*j/5
                        f.box(c,u,y+.21,1.2 if j==4 else .35,u+2*a/5-.012,y+.28,h)
                    if k==316:
                        for j in range(9):
                            u=x-a+.085*(j%3)
                            z=.39+.085*(j//3)
                            f.box('wl1' if j%2 else 'pl',u,y+.28,z,u+.085,y+.29,z+.085)
    for pile in X.get('柴堆',[]):
        angle=math.radians(pile['角'])
        ca,sa=math.cos(angle),math.sin(angle)
        x=math.copysign(abs(ca)**.7*w*.52,ca)
        y=math.copysign(abs(sa)**.7*d*.52,sa)-d/2
        g=Frame(*f(x,y)[:2],f.a+angle-math.pi/2,f.h)
        for j in range(round(pile['长']/.27)):
            u=-pile['长']/2+.14+j*.27
            for i in range(round(pile['高']/.25)):
                z=.14+i*.25
                g.cyl('wl1' if (j+i)%3 else 'wl3',(u,0,z),(u,pile['深'],z),.13,7)
    if X.get('门灯'):
        lamp=X['门灯']
        x,y,z=lamp['偏'],lamp['离门面'],lamp['高']
        f.cyl('wl0',(x,y,z+.45),(x,y,2.98),.018,5)
        f.cyl('gloP',(x,y,z),(x,y,z+.45),.17,10,.2)
    front=X['门前']
    for j in range(front['台阶']):
        for x in (-4.8,4.8) if k==2360 else (0,):
            f.box('wl1',x-1.2,-1.05 if j==0 else j*.32,-1.6,x+1.2,(j+1)*.32,-j*front['每级高'])
