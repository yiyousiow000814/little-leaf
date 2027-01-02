# 枫林城：深屋子里要看清线的颜色，屋脊上就开了一道纸窗
import math,random,sys,feng,anime,shu,oas,cun
import numpy as np
from shapely.geometry import Point,LineString
import tk;tk.DEDUP=True
TITLE='枫林城';OUT='新_枫林城'
NI_=sys.argv[2].endswith('夜') if len(sys.argv)>2 else False;V_=sys.argv[2] if len(sys.argv)>2 else ''
_S=[(k,'slab',(0,1),None) for k in('织布街','锦街','花见小路','白川弄','二年坡','寺前街','枫川西岸','枫川东岸','河沿','西城根')]
P=dict(org=(24830,6660),land='#b3b566',trees=['round','round','round','pine'],wood=.35,notree=[(-110,-600,34),(-85,-625,18),(-40,-655,20),(-52,-625,16),(-66,-590,22),(-80,-560,26)],sea=False,noclouds=True,pave=_S,watc='#7fc4c8',horizon='#a9b070',lowhor=True)
STY=dict(kind='pl',walls=['#e6dcc4'],paint=['#5b3f30'],two=.0,shopfl=[1,1,1])
A=dict(aod=4,sun=(222,38),cl=(-.55,.62,.5),sky=['#e6f3ec','#b8e2ee','#74bfe8','#3f93d8','#2f74c4'],skyk=[0,.12,.36,.72,1],cirrus='#ffffff',river=True,
 clouds=[(5,[(.15,-.03,.4,.06),(.60,-.03,.40,.05)],.5,.85),(21,[(.86,-.06,.40,.20)],.12,1),(33,[(.08,-.05,.34,.12)],.22,1)],
 cpal=['#ffffff','#eaf1f8','#b3c9e6','#d8e8f2'],fog='#cfe6ea',fogd=1100,ridges=[(.10,.34,14,.05,'#9fc0dc'),(.07,.22,6,.0,'#86adc9'),(.045,.16,11,.0,'#7fa39c')],
 grass=('#b9c56a','#a3a95a'),sunc='#fff0d2',sunk=.97,shc='#8b9bd6',shk=.84,bounce='#c4a6b8',term='#ff9a6a',aoc='#8d84c0',glass=('#5d6f8c','#a9c4d2'),
 water=['#c9dcb8','#92cbb4','#57a99f','#357f88','#2a6a7c'],refl=.6,cshad=.35,bk=.5,bt=.9,sat=1.12,haze=(.05,.0,.75,'#fff1c8',.2),fogh=90,spk=-.5,foam='#ffffff')
DUSK=dict(sun=(258,11),cl=(-.75,.1,.35),sky=['#ffdca0','#ffb27c','#ee8890','#8d6fb8','#434f9c'],cirrus='#ffc9b0',cpal=['#ffdcae','#f6a08e','#8a6cb2','#e8a0a0'],fog='#eeb09a',fogd=900,ridges=[(.10,.34,14,.05,'#b48ab8'),(.07,.22,6,.0,'#8f74b0'),(.045,.16,11,.0,'#6f619a')],
 grass=('#b3a05c','#8a8a56'),sunc='#ffbd7c',sunk=1.02,shc='#7270bd',shk=.76,bounce='#ad769c',term='#ff6a4a',aoc='#6a5aa6',glass=('#6f659c','#e8a48c'),water=['#e3b59a','#a88cb4','#7470ac','#4d5596','#3f4a88'],refl=.72,cshad=0,bk=.8,bt=.8,haze=(.05,.45,.6,'#ff9a50',.35),winl=1.12,lampk=.9,glow=(.05,.4,.5,'#fff0b8',.8))
NITE=dict(sun=(140,40),sky=['#4a6aa6','#34549a','#24408a','#1b2f70','#141f52'],cirrus='#7f9ad0',cpal=['#8fa8dc','#6780bd','#3f558f','#5a74b0'],fog='#3a5492',fogd=700,ridges=[(.10,.34,14,.05,'#34508f'),(.07,.22,6,.0,'#2a427c'),(.045,.16,11,.0,'#223566')],
 grass=('#5d7a78','#4c6a6c'),sunc='#8fb0ee',sunk=.52,shc='#4a5fae',shk=.50,bounce='#5a508e',term='#7080d0',aoc='#4a4a92',glass=('#33477a','#5a78b0'),water=['#4c6fa0','#355a92','#274a84','#1d3a72','#182f62'],refl=.85,spk=-1.2,cshad=0,bk=1.0,bt=.74,haze=(.05,.0,.7,'#5a80d0',.12),winl=1.1,lampk=1.15,lampc='#ffae55')
KIND={'望瓦夜':dict(DUSK,fogd=2300,plain=1,bandc='#a07fae'),'枫川':dict(rip=.018),'晚钟夜':DUSK,'织布街':dict(sun=(236,30)),'市场夜':NITE,'染秋庭夜':NITE,'花见夜':dict(DUSK,lampk=1.1),'旧宫':{},'二年坡':dict(sun=(250,28)),'二年坡夜':DUSK}
A.update(KIND.get(V_,{}))
NTREE=5200
FAR=1300 if V_[:2]=='望瓦' else 330
V={'望瓦夜':((-78,-640,4),(-420,60,47),35,(-90,-600),70),'望瓦':((-40,-655,3),(-420,60,52),27,(-60,-600),70),
'枫川':((-37,-56,3.4),(-86,-200,25.6),23,(-58,-120),90),
'织布街':('织布街',.655,40,.7,1.7,6.0,24,70),'晚钟夜':((-590,281,1.7),(-563,346,48),21,(-575,300),70),'市场夜':((-214,41.4,1.75),(-140,40.6,32.2),22,(-190,41),44),
'染秋庭夜':((13,204,1.9),(-60,172,28.2),22,(-20,190),70),'花见夜':('花见小路',.575,40,.6,1.7,3.6,24,70),'旧宫':((-325,-279,1.8),(-353,-370,37),22,(-345,-320),80),
'二年坡':('二年坡',.62,34,-.6,1.7,1.6,24,70)}
def MATS(E):
    m=E['mat'];v=.03
    for n,c in(('grey','#a79a90'),('greyd','#7d6f6a'),('moss','#8a9a55'),('brown','#8a6250'),('rake','#dcd3bf'),('pl0','#efdfc2'),('pl1','#eddab8'),('pl2','#fbf4e4'),('w9','#fffaf0'),('woodd','#6b4636'),('wood','#a8714c'),('red','#cf4a3a'),('paper','#fff3d6'),('dark','#4a3540'),('brs','#e2b04c'),('tilee','#4e5d7a'),('ink','#46506a'),('nor0','#e2603f'),('nor1','#c93f45'),('nor2','#f0a23c'),('nor3','#3f6fa8'),('nor4','#5d8f63'),('tkb','#6e4e44'),('th0','#d8432f'),('th1','#ea6a35'),('th2','#f2963a'),('th3','#f6c04a'),('th4','#c9b84c'),('th5','#8d4a3c')):m(n,c,var=v)
    for n,c,d,e in(('tile0','#66789a','#5d6e90','#43526f'),('tile1','#5f7194','#566889','#3e4d6b'),('tile2','#7383a2','#6a7a99','#4c5b79')):m(n,c,'brick',d,bw=.34,rh=.36,mt=.05,mc=e,var=.04)
    m('tileN','#a9a7b0','brick','#9d9ba6',bw=.34,rh=.36,mt=.05,mc='#74748a',var=.04);m('st','#d3ccbd','stone','#c7c0b1',bw=.9,rh=.45,mt=.04,mc='#a49c8e',var=.05)
    for n,c,d in(('lfr','#e8473a','#b8323a'),('lfo','#f58340','#cf5a38'),('lfy','#fbc648','#de9438'),('lfg','#93bb52','#6b9a48'),('lfp','#4f8f63','#3a7350')):m(n,c,var=0);m(n+'d',d,var=0)
    m('gls0','#7f92ac',var=0);m('gls1','#fff7e2',var=0);m('glsN','#ffb65a',em=.95,var=0);m('glsD','#46598c',var=0);m('gloW','#ffd88a',em=1.0,var=0);m('wtr','#7fc4c8',var=0)
def GROUND(im,b,H):          # 远处的山坡：一团一团的秋天树冠
    if im.size[0]/(b[2]-b[0])>2.5:return im
    from PIL import ImageDraw
    d=ImageDraw.Draw(im);r=np.random.RandomState(2);k=im.size[0]/(b[2]-b[0]);n=42000;X=r.uniform(b[0],b[2],n);Y=np.sort(r.uniform(b[1],b[3],n));Z=H(X,Y);w=np.sin(X*.013+1)*np.cos(Y*.011)+.6*np.sin(X*.031+Y*.027)
    C=['#c8503a','#dc7a3c','#e5ac48','#8fa04c','#6f8f50','#b8443c','#a3aa52'];cl=(np.sin(X*.02+Y*.013)*1.6+r.normal(0,1.2,n)+3).clip(0,6).astype(int)
    for x,y,z,q,c in zip(X,Y,Z,w,cl):
        if z<38+6*q or q<-.75:continue
        u,v=(x-b[0])*k,(y-b[1])*k;s=k*(3+2.2*((x*7.3+y)%1));d.ellipse((u-s,v-s*.9+1.6,u+s,v+s+1.6),fill='#7c6a4c');d.ellipse((u-s,v-s,u+s,v+s*.85),fill=C[c])
    return im
def newtrees(E):            # 枫川两岸空着的地方，补几棵歪向水面的枫树
    H,HS,SL,W=E['H'],E['HS'],E['SL'],E['W'];nm=__import__('streets').nm;o=[];r=random.Random(8);wa=E.get('_wa')
    from shapely.ops import unary_union
    from shapely.geometry import box
    wat=unary_union([g for g,_ in E['R']['水面']]).buffer(0);b=[(g,p) for g,p in E['R']['房子']]+[(g,p) for g,p in E['R']['路面']];from shapely import STRtree;T=STRtree([g for g,_ in b]);OX,OY=E['OX'],E['OY']
    for g in getattr(wat,'geoms',[wat]):
        L=g.exterior;t=0
        while t<L.length:
            p=L.interpolate(t);t+=r.uniform(9,17)
            if not(E['x0']<p.x-OX<E['x1'] and E['y0']<p.y-OY<E['y1']):continue
            for off in(2.2,3.4):
                q=min((Point(p.x+off*math.cos(a*.524),p.y+off*math.sin(a*.524)) for a in range(12)),key=lambda q:-wat.distance(q))
                if len(T.query(q.buffer(2.0),predicate='intersects')) or wat.distance(q)<1:continue
                if any(math.hypot(q.x-OX-a,q.y-OY-b_)<7 for a,b_ in o):continue
                o.append((q.x-OX,q.y-OY));break
    P_=min((g for g,p in E['R']['地块'] if p['kind']=='water' and g.area>2000),key=lambda g:g.distance(Point(-23+OX,190+OY))).exterior;t=0      # 染秋庭水池边一圈
    while t<P_.length:
        p=P_.interpolate(t);t+=r.uniform(7,11);c=Point(-23+OX,190+OY);l=math.hypot(p.x-c.x,p.y-c.y);q=Point(p.x+(p.x-c.x)/l*2.6,p.y+(p.y-c.y)/l*2.6)
        if not len(T.query(q.buffer(2.2),predicate='intersects')) and not any(math.hypot(q.x-OX-a,q.y-OY-b_)<6 for a,b_ in o):o.append((q.x-OX,q.y-OY))
    return o
__import__('rp').PC.update(raked='#f1ebdc')
def PRE(E):MATS(E);oas.mats(E);E['WZ']=wz(E)
def TREE(E,x,y,z,s,k):anime.leaftree(x,y,z,s*1.2,3.1 if k!='lfp' else 4.4,2.7 if k!='lfp' else 1.9,k,D=E['dc'](x,y),seed=int(abs(x*7+y*3)))
def ROUND(E,x,y,z,s):
    r=random.Random(int(x*7+y*13));TREE(E,x,y,z,s*r.uniform(.95,1.5),r.choice(['lfr','lfo','lfr','lfy','lfo','lfg']))
def PINE(E,x,y,z,s):TREE(E,x,y,z,s,'lfp')
FR={'织布街':dict(front=.85,light=.75,loft=.65,lantern=.4),'寺前街':dict(front=.7,light=.6,loft=.3),'河沿':dict(front=.5,light=.6,loft=.35),'锦街':dict(front=.15,light=.4,loft=.05,lantern=.8),'花见小路':dict(front=0,light=.12,loft=0,lantern=1),'白川弄':dict(front=0,light=.12,loft=0,lantern=1),'二年坡':dict(front=.3,light=.3,loft=.05,lantern=.6),'枫川西岸':dict(front=.6,light=.5,loft=.45,river=1),'枫川东岸':dict(front=.6,light=.5,loft=.45,river=1)}
def HOUSE(E,q):
    k=q['kind'];n=q['name'] or ''
    if q['id'] in feng.DRY and q['main']:feng.drying(E,q)
    if n=='枫林旧宫' or 152<=q['id']<=156 or q['id'] in(158,159):return feng.palace(E,q)
    if q['id']==157:return feng.bell(E,q)
    if k=='temple':return feng.hall(E,q,red=n=='白川小祠')
    if k=='tower':return feng.tower(E,q)
    if k=='arcade':return feng.arcade(E,q)
    if k=='shop':q=dict(q);return feng.hall(E,q)
    if k in('school','hospital','market','station') :return feng.bigb(E,q)
    if k in('ware','barn'):return feng.kura(E,q) if max(q['w'],q['d'])<30 else feng.bigb(E,q)
    if k=='pdeck':return
    if k in('shed','canopy','public'):
        f=E['Fr'](q['x'],q['y'],q['a'],q['z']);
        if E['dc'](q['x'],q['y'])>260 and q['w']*q['d']<8:return
        w,d=q['w'],q['d'];f._wm='wood';f.box('wood',-w/2,-d/2,-1.5,w/2,d/2,2);feng.roof(f,'tile2',w,d,2,q['ru'],.3,.25,.2,False);return
    feng.machiya(E,q,FR.get(q['street'],{}))
def bridge(E,x,y,a,l,w,rise=.9,m='wood'):
    H=E['H'];z=max(H(x+math.cos(a)*l/2,y+math.sin(a)*l/2),H(x-math.cos(a)*l/2,y-math.sin(a)*l/2))+.25;f=E['Fr'](x,y,a,z);n=14;Z=lambda t:rise*(1-(2*t-1)**2)
    for i in range(n):
        t,t2=i/n,(i+1)/n;u,u2=-l/2+l*t,-l/2+l*t2;Q=[(u,-w/2,Z(t)),(u2,-w/2,Z(t2)),(u2,w/2,Z(t2)),(u,w/2,Z(t))];f.quad('wood',Q);f.quad('wood',Q[::-1])
        for e in(-1,1):
            v=e*w/2;S=[(u,v,Z(t)-.5),(u2,v,Z(t2)-.5),(u2,v,Z(t2)+.08),(u,v,Z(t)+.08)];f.quad('woodd',S);f.quad('woodd',S[::-1]);f.cyl('woodd',(u,v,Z(t)),(u,v,Z(t)+1.05),.09,7);f.cyl(m,(u,v,Z(t)+1.0),(u2,v,Z(t2)+1.0),.09,7);f.cyl('woodd',(u,v,Z(t)+.55),(u2,v,Z(t2)+.55),.05,6)
    for t in(.25,.5,.75):
        for e in(-1,0,1):f.cyl('woodd',(-l/2+l*t,e*w*.4,-6),(-l/2+l*t,e*w*.4,Z(t)-.1),.2,8)
def things(E):
    H,Fr,ok,SL,W,cyl,ball,R=[E[k] for k in('H','Fr','ok','SL','W','cyl','ball','R')];r=random.Random(5);OX,OY=E['OX'],E['OY'];nm=__import__('streets').nm;dc=E['dc'];NI=E['NIGHT'];VW=E['VW']
    river(E)
    for g,p in R['小物件']:
        x,y=g.x-OX,g.y-OY;k=p['kind'];s=(p.get('scale') or 1)
        if k in('redmaple','jpine','ginkgo','sakura') and ok(x,y,520 if VW[:2]!='望瓦' else 1100) and dc(x,y)>7:TREE(E,x,y,H(x,y),max(.7,min(1.25,s**.5)),{'redmaple':r.choice(['lfr','lfr','lfo']),'jpine':'lfp','ginkgo':'lfy','sakura':'lfg'}[k])
        elif k in('lantern','toro') and ok(x,y,90):
            f=Fr(x,y,0,H(x,y));bad=int(abs(x*17+y*5))%11==0
            f.box('st',-.2,-.2,-.2,.2,.2,.15);f.cyl('st',(0,0,.1),(0,0,1.0),.1,8);f.box('dark' if bad else 'gloW' if NI else 'paper',-.2,-.2,1.0,.2,.2,1.4);curve_(f,E)
            if NI and not bad and dc(x,y)<60:E['lamp']((x,y,H(x,y)+1.9),60,'#ffb35c',.3)
    for g,p in R['桥和隧道']:
        c=g.centroid;x,y=c.x-OX,c.y-OY
        if p.get('kind')!='bridge' or not ok(x,y,420) or dc(x,y)<14 or g.length>170 or not any(g.distance(w)<1 for w,_ in R['水面']):continue
        b=g.minimum_rotated_rectangle.exterior.coords if g.geom_type!='LineString' else None
        if b:
            e=[(math.hypot(b[i+1][0]-b[i][0],b[i+1][1]-b[i][1]),math.atan2(b[i+1][1]-b[i][1],b[i+1][0]-b[i][0])) for i in(0,1)];e.sort();l,a=e[1];w=e[0][0]
        else:c0=g.coords;l=g.length;a=math.atan2(c0[-1][1]-c0[0][1],c0[-1][0]-c0[0][0]);w=8
        bridge(E,x,y,a,max(l,18),max(w,6),1.0,'red' if abs(x+74)<8 else 'woodd')
    if VW=='染秋庭夜':
        for g,p in R['小物件']:
            x,y=g.x-OX,g.y-OY
            if p['kind'] in('redmaple','round','jpine') and dc(x,y)<95:E['lamp']((x+.9,y+.9,H(x,y)+1.0),900,'#ffb45c',.3)
    if V_[:2]!='望瓦' or 1:
        for x,y in newtrees(E):
            if ok(x,y,430 if V_[:2]!='望瓦' else 900) and dc(x,y)>9:TREE(E,x,y,H(x,y),.85+(x*7%1)*.4,['lfr','lfo','lfr','lfy'][int(abs(x*3))%4]);VW=='染秋庭夜' and dc(x,y)<95 and E['lamp']((x+.9,y+.9,H(x,y)+1.0),900,'#ffb45c',.3)
    if VW=='旧宫':           # 每天清晨耙平的白砂
        g=max((g for g,p in R['地块'] if p['kind']=='raked'),key=lambda g:g.area);a0,b0,a1,b1=[v-o for v,o in zip(g.bounds,(OX,OY,OX,OY))];st=[(-372,-318,2.2),(-366,-314,1.1),(-326,-326,1.7),(-352,-333,1.2),(-347.5,-300,1.9)]
        for i in range(int((b1-b0-2)/.55)):
            y=b0+1+i*.55;Q=[]
            for k in range(int((a1-a0-2)/1.0)+1):
                x=a0+1+k*1.0;yy=y
                for u,v,q in st:e=math.hypot(x-u,y-v);yy+=(1 if y>v else -1)*q*1.5*math.exp(-(e/(q*2.4))**2)
                Q.append((x,yy,H(x,yy)+.022))
            for p,q in zip(Q,Q[1:]):E['face']('rake',[(p[0],p[1]+.1,p[2]),(q[0],q[1]+.1,q[2]),(q[0],q[1]-.1,q[2]),(p[0],p[1]-.1,p[2])])
        for u,v,q in st:ball('st',(u,v,H(u,v)+.1*q),q*.9,.8,10,.25);ball('moss',(u,v,H(u,v)),q*1.25,.16,14)
        TREE(E,-347.5,-300,H(-347.5,-300),1.25,'lfr')
    if VW=='市场夜':
        for i in range(9):x,y=-206+i*4.6+r.uniform(-1,1),41+r.uniform(-1.1,1.1);E['person'](x,y,H(x,y)+.13,r.choice([0,math.pi]),r.choice(['nor3','nor0','pl2','nor2','nor4']),ear=r.randint(1,3),skin=r.choice(['sk1','sk2','sk3']))
    import json;json.dump([[round(x,1),round(y,1)] for x,y in newtrees(E)],open('/tmp/t/新树_枫林城.json','w'))
    # 枫川：刚染好的长布放在水里漂，把多余的颜色洗掉
    if ok(-84,-196,300):(lambda m,L:piles(E,*mid(E,L.project(Point(-93,-213))),.3))(0,SL['枫川西岸'])
    if VW=='枫川':
        L=SL['枫川西岸'];L2=SL['枫川东岸']
        for i,(t,o,c,ln) in enumerate(((120,-3.6,'nor0',26),(128,-1.7,'nor2',30),(121,.4,'th3',24),(150,2.6,'nor3',28),(160,-4.6,'nor1',26),(166,4.2,'nor0',22),(185,-1,'nor2',26))):
            cloth(E,t,o,c,ln,r)
    folk=E.get('folk')
    if VW in SL or VW.replace('夜','') in('花见',):
        n={'花见夜':'花见小路'}.get(VW,VW)
        if folk:folk(n,[(9,1.0,'nor3'),(10.2,.3,'nor0'),(19,-1.0,'pl2'),(27,.9,'nor2'),(38,-.8,'nor1')])
    if VW in('望瓦夜','望瓦'):girl(E,-79,-620,H(-79,-620)+.05)
def wz(E):
    from scipy.ndimage import distance_transform_edt as dt,gaussian_filter as gf,map_coordinates as mc
    hw=E['R']['hw'];n=np.isnan(hw);i=dt(n,return_distances=False,return_indices=True);h=gf(hw[tuple(i)],1.0);hx,hy=E['R']['h0'];return lambda x,y:float(mc(h,[[(y+E['OY'])/6-.5-hy],[(x+E['OX'])/6-.5-hx]],order=1,mode='nearest')[0])
def river(E):
    from shapely.geometry import box
    import shapely
    OX,OY=E['OX'],E['OY'];cx,cy=E['cam'][0]+OX,E['cam'][1]+OY;s=6;Z=E['WZ']
    PZ={}
    for i,(g,p) in enumerate(E['R']['地块']):
        if p['kind']=='water' and g.distance(box(cx-1,cy-1,cx+1,cy+1))<300:PZ[i]=max(E['H'](a-OX,b-OY) for a,b,*_ in list(g.exterior.coords)+[(g.centroid.x,g.centroid.y)])+.06
    for g,p,z_ in [(g,p,None) for g,p in E['R']['水面']]+[(E['R']['地块'][i][0],0,z) for i,z in PZ.items()]:
        Zf=Z if z_ is None else (lambda a,b,z_=z_:z_)
        g=g.buffer(1.0 if z_ is None else 0).intersection(box(cx-420,cy-420,cx+420,cy+420))
        for q in getattr(g,'geoms',[g]):
            if q.is_empty or q.geom_type!='Polygon':continue
            x0,y0,x1,y1=q.bounds;shapely.prepare(q);x0,y0=x0//s*s,y0//s*s
            for i in range(int((x1-x0)/s)+1):
                for j in range(int((y1-y0)/s)+1):
                    b=box(x0+i*s,y0+j*s,x0+i*s+s,y0+j*s+s)
                    if not q.intersects(b):continue
                    b=b if q.contains(b) else b.intersection(q)
                    for k in getattr(b,'geoms',[b]):
                        if k.geom_type=='Polygon' and k.area>.05:
                            C=list(k.exterior.coords)[:-1];C=C if k.exterior.is_ccw else C[::-1];E['face']('wtr',[(a-OX,d-OY,Zf(a-OX,d-OY)) for a,d in C],None,True)
def piles(E,x,y,a,n=5):      # 大水带走的旧桥，只剩桩
    r=random.Random(4);f=E['Fr'](x,y,a,E['WZ'](x,y))
    for i in range(n):
        for e in(-1,1):
            if r.random()<.2:continue
            u=-n*2+i*4.2;h=r.uniform(.5,1.9);f.cyl('greyd',(u,e*2,-3),(u+r.uniform(-.25,.25),e*2+r.uniform(-.25,.25),h),.2,8);f.ball('moss',(u,e*2,.1),.27,.5,8)
        if r.random()<.35:f.cyl('greyd',(-n*2+i*4.2,-2.2,.9),(-n*2+i*4.2,2.2,.6),.12,6)
def curve_(f,E):feng.curve.cyl=E['cyl'];feng.curve(f,'st',.4,.4,1.4,.35,.16,.08,3,'st')
def mid(E,s):         # 河中线：两岸路的中间
    a=E['SL']['枫川西岸'];b=E['SL']['枫川东岸'];p=a.interpolate(s);q=b.interpolate(b.project(p));return (p.x+q.x)/2,(p.y+q.y)/2
def cloth(E,d,o,c,ln,r):       # d 从镜头往上游的距离
    a=E['SL']['枫川西岸'];s0=a.project(Point(E['cam'][0],E['cam'][1]))-d+90;n=int(ln/.8);P=[]
    for i in range(n+1):
        s=s0+i*.8;x,y=mid(E,s);x2,y2=mid(E,s+1);l=math.hypot(x2-x,y2-y);tx,ty=(x2-x)/l,(y2-y)/l;w=o+.45*math.sin(i*.33+o)*i/n;P.append((x-ty*w,y+tx*w,-ty,tx))
    zz=E['WZ'];hw=.42
    for (x,y,a1,b1),(x2,y2,a2,b2) in zip(P,P[1:]):
        z=zz(x,y)+.14;z2=zz(x2,y2)+.14;Q=[(x-a1*hw,y-b1*hw,z),(x+a1*hw,y+b1*hw,z),(x2+a2*hw,y2+b2*hw,z2),(x2-a2*hw,y2-b2*hw,z2)];E['face'](c,Q,None,True);E['face'](c,Q[::-1],None,True)
    x,y,a1,b1=P[0];E['cyl']('woodd',(x-a1*.9,y-b1*.9,zz(x,y)-.5),(x-a1*.9,y-b1*.9,zz(x,y)+1.0),.06,6);E['cyl']('woodd',(x+a1*.9,y+b1*.9,zz(x,y)-.5),(x+a1*.9,y+b1*.9,zz(x,y)+1.0),.06,6);E['cyl']('woodd',(x-a1*.9,y-b1*.9,zz(x,y)+.3),(x+a1*.9,y+b1*.9,zz(x,y)+.3),.04,6)
def girl(E,x,y,z):
    import c_试画港口 as T;m=E['mat']
    for n,c in(('chhr','#5a4a6e'),('chsk','#ffdfcb'),('chdr','#f6efe0'),('chbl','#c93f45'),('chht','#f3cf83'),('chrd','#7a4a3a')):m(n,c,var=0)
    T.girl(E,x,y,z)

PILE=(-93,-213)
MD=open('/mnt/project-files/story/店铺设计/重新设计/枫林城/枫林城_新设计.md').read()
DOTS=[]
C_='#d8432f'
CHG=[('织布街','山墙朝街，一间一间像锯齿；楼上晾着染好的线','s',('织布街',.3)),('枫川两岸','背后朝水的木廊，长布放在水里漂，岸边补枫树','s',('枫川东岸',.36)),('枫林旧宫','原地重画：两层翘檐，白砂每天清晨耙平','b',151),('晚钟寺五层塔','原地重画：全城最高的影子','b',157),('染秋庭','水池边补一圈枫树，晚上从树下点灯','p',(-23,190)),('锦街市场','原地重画：木拱和玻璃顶，两边是摊子','p',(-110,41)),('花见小路','安静，横着的长屋檐，每家一盏纸灯','s',('花见小路',.55)),('枫林望火楼','木架楼，挂铜钟','p',(69,-3)),('枫溪公园','你同意过的样子，不动','p',(90,-330)),('慢梭织布坊','你同意过的样板，不动','p',(-215,-125)),('旧桥桩','大水带走的旧桥，只剩几根桩','p',PILE)]
def draw2(d,l,px):
    import json
    for x,y in json.load(open('/tmp/t/新树_枫林城.json')):
        u,v=l([(x,y)])[0];r=2.6*px;d.ellipse((u-r,v-r,u+r,v+r),fill='#e2472f',outline='#7a1f18',width=2)
