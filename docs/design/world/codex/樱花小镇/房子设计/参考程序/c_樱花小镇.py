# 樱花小镇：花瓣落得太厚，屋顶做成圆滑的铜皮，花瓣顺着落水口进石盆，捞起来抄成信纸
import math,random,sys,feng,sak,anime,shu,oas,cun
import numpy as np
from shapely.geometry import Point,LineString
import tk;tk.DEDUP=True
TITLE='樱花小镇';OUT='新_樱花小镇'
V_=sys.argv[2] if len(sys.argv)>2 else '';MOAT={}
__import__('streets').PAT['pale']=('#dcd2c6',['#e6ddd2','#d8cdc0','#ece4da','#cfc4b8'],'slab')
P=dict(org=(21380,12800),land='#b0c488',trees=['round','pine','round'],wood=.25,sea=False,noclouds=True,watc='#8cc9c8',horizon='#a8c088',lowhor=True,notree=[(66,-420,34),(66,-395,24)],rc={'石砖':'#ded6ca','平石收边':'#d9cfc3','巷子':'#d6ccc0','人行道石板':'#e2d9ce'},
pave=[(k,'pale',(0,1),None) for k in('花见大道','茶屋街','和果子巷','庭院街','抹茶巷','纸伞巷','灯笼巷','东桥巷')])
STY=dict(kind='pl',walls=['#f7efe2'],paint=['#a87c5c'],two=.0,shopfl=[1,1,1])
A=dict(lsh=('#e3b4d4','#f0cfe6'),aod=4,sun=(215,42),cl=(-.55,.62,.5),sky=['#fff1ee','#e6eef6','#b6def2','#7cc0ea','#4f9ad8'],skyk=[0,.12,.36,.72,1],cirrus='#ffffff',river=True,rip=.018,
 clouds=[(5,[(.15,-.03,.5,.05),(.70,-.03,.50,.045)],.5,.9),(21,[(.10,-.05,.42,.16)],.16,1),(33,[(.92,-.05,.30,.10)],.28,1)],cpal=['#ffffff','#f0f5f8','#c3d6ea','#e4eef2'],fog='#f0e6ec',fogd=950,ridges=[(.085,.36,24,.05,'#b9cde6'),(.055,.24,16,.0,'#a3c2c8')],
 grass=('#bccf8e','#9dbb80'),sunc='#fff4de',sunk=.97,shc='#b6b6e2',shk=.93,bounce='#d8b2cc',term='#ffa07a',aoc='#8f92c8',glass=('#5b6a86','#b4cbd8'),water=['#d2eadc','#a0dcd2','#6cc4c4','#46a2b2','#3588a2'],refl=.72,cshad=.3,bk=.5,bt=.92,sat=1.04,haze=(.05,.0,.75,'#fff6da',.2),fogh=120,spk=-.6,foam='#ffffff')
DUSK=dict(sun=(262,9),cl=(-.75,.1,.35),sky=['#ffe3b4','#ffc39a','#ef9fa8','#9a86c8','#5667b2'],cirrus='#ffd6c4',cpal=['#ffe6c4','#f8b6a2','#9d86c4','#f0b8b0'],fog='#f0c0ae',fogd=1000,ridges=[(.085,.36,24,.05,'#bb9cc8'),(.055,.24,16,.0,'#9a86bc')],grass=('#b4a878','#8f9470'),sunc='#ffc48c',sunk=1.0,shc='#7f82ca',shk=.80,bounce='#b487a6',term='#ff7a58',aoc='#6f66b0',glass=('#6f6aa4','#eab09c'),water=['#e8c4ac','#b49cc0','#8482ba','#5c66a6','#4a5698'],refl=.8,lsh=('#b27fae','#c493c4'),cshad=0,bk=.8,bt=.82,haze=(.95,.45,.6,'#ffa860',.35),winl=1.12,lampk=.9,glow=(.95,.45,.5,'#fff0c0',.8))
NITE=dict(sun=(140,40),sky=['#5b7ab4','#3f62a4','#2b4a92','#203a7c','#172a5e'],cirrus='#8aa6d8',cpal=['#a8bce6','#7a92ca','#4a639c','#6a84bc'],fog='#44609c',fogd=800,ridges=[(.085,.36,24,.05,'#3d5a98'),(.055,.24,16,.0,'#324c86')],grass=('#5f7f86','#4e7078'),sunc='#a4c0f4',sunk=.60,shc='#5269b8',shk=.52,bounce='#5f5a98',term='#7a8ad8',aoc='#4e5298',glass=('#374c80','#5f80b8'),water=['#567aaa','#3c639a','#2b508a','#21417a','#1c376c'],refl=.85,lsh=('#6a5a9c','#7a6cb4'),cshad=0,bk=1.0,bt=.76,haze=(.05,.0,.7,'#6a90dc',.12),winl=1.1,lampk=1.1,lampc='#ffc47e',spk=-1.2)
KIND={'茶屋夜':NITE,'花汤夜':DUSK,'石阶':dict(sun=(200,36)),'望花':dict(fogd=1700)}
A.update(KIND.get(V_,{}))
FAR=1100 if V_=='望花' else 330
V={'望花':((-474,-14,3),(0,30,46),27,(-440,-10),60),'大道':('花见大道',.58,40,.7,1.7,5.5,24,70),'河边':((-66,-244,5.2),(-180,-233,41.5),24,(-90,-245),70),'和果子':('和果子巷',.44,34,.3,1.65,4.4,24,60),'茶屋夜':('茶屋街',.62,36,.7,1.7,4.6,24,70),'花汤夜':((-171,-159,1.7),(-190,-156,53.8),22,(-175,-158),50),'石阶':((65,-420,1.7),(68,-480,66),24,(66,-430),50),'屋前':((-90.2,49.6,1.6),(-98.5,43.4,41.9),24,(-95,45),45)}
def LEVEL(Gs,R,ox,oy,hx,hy):          # 河床往下挖，水面才平
    from shapely import prepare,contains_xy
    from scipy.ndimage import distance_transform_edt as dt
    h,w=Gs.shape;X,Y=np.meshgrid((np.arange(w)+hx+.5)*6,(np.arange(h)+hy+.5)*6);hw=R['hw'];n=np.isnan(hw);i=dt(n,return_distances=False,return_indices=True);z=hw[tuple(i)]
    for g,p in R['水面']:
        m=contains_xy(g.buffer(1.5),X.ravel(),Y.ravel()).reshape(X.shape);Gs[m]=np.minimum(Gs[m],z[m]-2.2)
def MATS(E):
    m=E['mat'];v=.02
    for n,c in(('pl0','#fbf4e8'),('pl1','#f6ead8'),('pl2','#fffbf4'),('paper','#fffaf0'),('wood','#d8ae82'),('woodd','#a87a58'),('woodl','#ecd0a6'),('dark','#6a5664'),('eav','#d9b894'),('cu0','#a3c9bd'),('cu1','#93bdb2'),('cu2','#b6d3c6'),('cuN','#cfa58c'),('cuD','#7aa59b'),('pk0','#ffd3de'),('pk1','#ffb7ca'),('pk2','#ffe6ec'),('nor3','#5a86b8'),('nor4','#7aa868'),('th3','#f6cc6a'),('th4','#a8c878'),('mat','#8fb45a'),('red','#e0705a'),('brs','#eebb4a'),('tkb','#6a4c52'),('moss','#93a566'),('noW','#fffaf4'),('ink','#5a4a58')):m(n,c,var=v)
    m('st','#d6d0c8','stone','#cbc4bc',bw=.9,rh=.5,mt=.05,mc='#a8a0a0',var=.05)
    for n,c,d in(('lfs','#ffcfdb','#f7b3c6'),('lft','#ffe1e8','#f9c3d2'),('lfu','#ffbccd','#f29db8'),('lfg','#a6cf68','#7fb454'),('lfh','#c4dc7c','#94c060'),('lfp','#5a9a74','#427c60')):m(n,c,var=0);m(n+'d',d,var=0)
    m('gls0','#7f92ac',var=0);m('gls1','#fff7e2',var=0);m('glsN','#ffc27a',em=.95,var=0);m('gloW','#ffe2b8',em=1.0,var=0);m('wtr','#8cc9c8',var=0)
def TREE(E,x,y,z,s,k):
    p=k=='lfp';c=k in('lfs','lft','lfu');anime.leaftree(x,y,z,s*(1.35 if c else 1.2),4.4 if p else 2.9 if c else 3.1,1.9 if p else 3.2 if c else 2.7,k,D=E['dc'](x,y),seed=int(abs(x*7+y*3)))
def SAK(E,x,y,z,s):TREE(E,x,y,z,s,['lfs','lft','lfs','lfu'][int(abs(x*3+y*7))%4])
def ROUND(E,x,y,z,s):
    r=random.Random(int(x*7+y*13));SAK(E,x,y,z,s*r.uniform(.8,1.2)) if r.random()<.3 else TREE(E,x,y,z,s*r.uniform(.9,1.3),r.choice(['lfg','lfg','lfh']))
def PINE(E,x,y,z,s):TREE(E,x,y,z,s,'lfp')
FR={'花见大道':dict(shop=.6,low=.2,front=.6),'茶屋街':dict(shop=.7,low=.3,front=.5),'和果子巷':dict(shop=.6,low=.5,front=.6),'庭院路':dict(shop=.03,low=.6,front=.3),'西竹巷':dict(shop=.05,low=.6,front=.3)}
def HOUSE(E,q):
    k=q['kind'];n=q['name'] or '';D=E['dc'](q['x'],q['y'])
    if k in('pdeck','footbridge'):return
    if k=='temple':return sak.temple(E,q)
    if n in('花汤','庭院诊所'):return sak.big(E,q,1,n=='花汤')
    if k in('school','market','station','hospital'):return sak.big(E,q)
    if k in('shed','canopy') or q['w']*q['d']<14:return sak.simple(E,q) if D<260 or q['w']*q['d']>20 else None
    sak.house(E,q,FR.get(q['street'],{}))
def PRE(E):MATS(E);oas.mats(E);E['WZ']=wz(E)
def wz(E):
    from scipy.ndimage import distance_transform_edt as dt,gaussian_filter as gf,map_coordinates as mc
    hw=E['R']['hw'];n=np.isnan(hw);i=dt(n,return_distances=False,return_indices=True);h=gf(hw[tuple(i)],1.0);hx,hy=E['R']['h0'];return lambda x,y:float(mc(h,[[(y+E['OY'])/6-.5-hy],[(x+E['OX'])/6-.5-hx]],order=1,mode='nearest')[0])
def river(E):
    from shapely.geometry import box
    import shapely
    OX,OY=E['OX'],E['OY'];cx,cy=E['cam'][0]+OX,E['cam'][1]+OY;s=6;Z=E['WZ']
    PZ={}
    for i,(g,p) in enumerate(E['R']['地块']):
        if p['kind'] in('water','moat') and g.distance(box(cx-1,cy-1,cx+1,cy+1))<300:PZ[i]=max(E['H'](a-OX,b-OY) for a,b,*_ in list(g.exterior.coords)+[(g.centroid.x,g.centroid.y)])+.06 if p['kind']=='water' else MOAT.get(round(g.area),18)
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
def bridge(E,x,y,a,l,w,rise=.9,m='wood'):
    H=E['H'];z=max(H(x+math.cos(a)*l/2,y+math.sin(a)*l/2),H(x-math.cos(a)*l/2,y-math.sin(a)*l/2))+.25;f=E['Fr'](x,y,a,z);n=14;Z=lambda t:rise*(1-(2*t-1)**2)
    for i in range(n):
        t,t2=i/n,(i+1)/n;u,u2=-l/2+l*t,-l/2+l*t2;Q=[(u,-w/2,Z(t)),(u2,-w/2,Z(t2)),(u2,w/2,Z(t2)),(u,w/2,Z(t))];f.quad('wood',Q);f.quad('wood',Q[::-1])
        for e in(-1,1):
            v=e*w/2;S=[(u,v,Z(t)-.5),(u2,v,Z(t2)-.5),(u2,v,Z(t2)+.08),(u,v,Z(t)+.08)];f.quad('woodd',S);f.quad('woodd',S[::-1]);f.cyl('woodd',(u,v,Z(t)),(u,v,Z(t)+1.05),.09,7);f.cyl(m,(u,v,Z(t)+1.0),(u2,v,Z(t2)+1.0),.09,7);f.cyl('woodd',(u,v,Z(t)+.55),(u2,v,Z(t2)+.55),.05,6)
    for t in(.25,.5,.75):
        for e in(-1,0,1):f.cyl('woodd',(-l/2+l*t,e*w*.4,-6),(-l/2+l*t,e*w*.4,Z(t)-.1),.2,8)
def petals(E,n,pts,z0,z1,r,s=.05):          # 空中飘的花瓣
    for _ in range(n):
        x,y,z=pts(r);z+=r.uniform(z0,z1);a,b=r.uniform(0,6.3),r.uniform(-.8,.8);k=s*r.uniform(.8,1.3);C=[(x+k*math.cos(a+t)*c,y+k*math.sin(a+t)*c,z+k*b*math.cos(t)) for t,c in((0,1),(1.57,.7),(3.14,1),(4.71,.7))];m=r.choice(['pk1','pk0','pk1']);E['face'](m,C);E['face'](m,C[::-1])
def things(E):
    H,Fr,ok,SL,W,cyl,ball,R=[E[k] for k in('H','Fr','ok','SL','W','cyl','ball','R')];r=random.Random(5);OX,OY=E['OX'],E['OY'];dc=E['dc'];NI=E['NIGHT'];VW=E['VW'];nm=__import__('streets').nm
    river(E)
    import json;new=[(Point(x+OX,y+OY),{'kind':'sakura','scale':.55+(x*7%1)*.35}) for x,y in json.load(open('/tmp/t/新树_樱花小镇.json'))]
    for g,p in list(R['小物件'])+new:
        x,y=g.x-OX,g.y-OY;k=p['kind'];s=max(.7,min(1.3,(p.get('scale') or 1)**.5))
        if k=='sakura' and ok(x,y,520 if FAR<500 else 1000) and dc(x,y)>5:
            SAK(E,x,y,H(x,y),s)
            if dc(x,y)<70:                       # 树下一圈花瓣
                for _ in range(90 if dc(x,y)<35 else 35):a=r.uniform(0,6.3);q=3.4*r.random()**.6*s;u,v=x+math.cos(a)*q,y+math.sin(a)*q;z=H(u,v)+.06;w=r.uniform(.05,.1);E['face'](r.choice(['pk0','pk1','pk2']),[(u-w,v,z),(u,v-w*.7,z),(u+w,v,z),(u,v+w*.7,z)])
                if NI and dc(x,y)<55:E['lamp']((x+.8,y+.8,H(x,y)+1.2),110,'#ffcfae',.4)
        elif k in('redmaple','jpine','ginkgo') and ok(x,y,420 if FAR<500 else 900) and dc(x,y)>6:TREE(E,x,y,H(x,y),s,'lfp' if k=='jpine' else 'lfh' if k=='redmaple' else 'lfg')
        elif k in('lantern','toro') and ok(x,y,90):f=Fr(x,y,0,H(x,y));f.cyl('woodd',(0,0,-.2),(0,0,1.9),.05,6);f.cyl('woodd',(0,0,1.85),(.3,0,1.95),.03,5);bad=int(abs(x*17+y*5))%13==0;sak.lampr(E,f,.3,0,1.6,NI and not bad,dc(x,y)<60,.18)
    for g,p in R['桥和隧道']:
        c=g.centroid;x,y=c.x-OX,c.y-OY
        if p.get('kind')!='bridge' or not ok(x,y,420) or dc(x,y)<8 or abs(y)>400:continue
        b=g.minimum_rotated_rectangle.exterior.coords;e=[(math.hypot(b[i+1][0]-b[i][0],b[i+1][1]-b[i][1]),math.atan2(b[i+1][1]-b[i][1],b[i+1][0]-b[i][0])) for i in(0,1)] if len(b)>3 else [(6,0),(16,1.57)];e.sort();bridge(E,x,y,e[1][1],max(e[1][0],14),max(e[0][0],4),1.0,'woodd')
    folk=E['folk'];n={'大道':'花见大道','和果子':'和果子巷','茶屋夜':'茶屋街'}.get(VW)
    if n:
        folk(n,[(9,1.0,'nor3'),(17,-1.0,'noW'),(28,.9,'th3')] if VW!='屋前' else [(12,-1.2,'nor3')])
        L=SL[n];q=L.project(Point(*E['cam'][:2]));d=1 if L.project(Point(*E['tgt'][:2]))>=q else -1;w=W[n]/2
        for i in range(2600):                   # 路边积起来的花瓣
            t=2+(r.random()**1.7)*46;x,y,tx,ty=nm(L,q+d*t);o=r.choice([-1,1])*w*(1-r.random()**2.2*.95);x,y=x-ty*o,y+tx*o;z=H(x,y)+.055;s=r.uniform(.03,.075)+t*.0012;a=r.uniform(0,3);E['face'](r.choice(['pk0','pk1','pk2']),[(x+s*math.cos(a+u),y+s*math.sin(a+u)*.8,z) for u in(0,1.57,3.14,4.71)])
        def pt(r):t=r.uniform(3,26);x,y,tx,ty=nm(L,q+d*t);o=r.uniform(-6,6);return x-ty*o,y+tx*o,H(x,y)
        petals(E,150,pt,.4,7,r)
    else:
        a=math.atan2(E['tgt'][1]-E['cam'][1],E['tgt'][0]-E['cam'][0])
        def pt(r):t=r.uniform(4,30);o=r.uniform(-.7,.7)*t;return E['cam'][0]+math.cos(a)*t-math.sin(a)*o,E['cam'][1]+math.sin(a)*t+math.cos(a)*o,E['cam'][2] if VW=='望花' else H(E['cam'][0],E['cam'][1])
        petals(E,140,pt,-2 if VW=='望花' else .2,7,r)
    if VW=='河边':          # 水上一片一片的花瓣
        from shapely.geometry import box
        wat=[g for g,_ in R['水面']][0];Z=E['WZ'];import shapely;shapely.prepare(wat)
        for i in range(30000):
            x,y=E['cam'][0]-r.random()**1.3*120,E['cam'][1]+r.uniform(-45,30)
            if math.sin(x*.16+2*math.sin(y*.35))+math.sin(y*.9+x*.05)<r.uniform(-.2,1.1) or not wat.contains(Point(x+OX,y+OY)):continue
            s=r.uniform(.05,.1);z=Z(x,y)+.03;E['face'](r.choice(['pk0','pk1','pk2']),[(x-s,y,z),(x,y-s,z),(x+s,y,z),(x,y+s,z)],None,True)
    if VW=='花汤夜':
        for i in range(3):E['person'](-176-i*2.2,-137-i*1.5,H(-176-i*2.2,-137-i*1.5)+.05,2.4,['nor3','noW','pk1'][i],ear=0,skin='sk1')
DOTS=[]
C_='#d8547a'
CHG=[('花见大道','店门整排推开，路边补樱花，花瓣积在路边','s',('花见大道',.45)),('茶屋街','晚上点圆纸灯，灯在花下面','s',('茶屋街',.4)),('和果子巷','窄巷，小店多，屋子矮一点','s',('和果子巷',.42)),('河畔小路','补樱花，花瓣顺着水漂走','s',('河畔小路',.42)),('花汤','原地重画：大圆铜顶，屋脊上开气窗出热气','b',2264),('落花寺','原地重画：圆屋顶，石台；石阶两边补樱花','b',37),('庭院街','多数人家门边有落水口和石盆','s',('庭院街',.55)),('樱花小学','原地重画：同一种圆屋顶，大一点','b',2225),('花瓣信纸坊','你同意过的样板，不动','b',4870)]
import os as _os;MD=open('/tmp/t/樱花小镇_新设计.md').read() if _os.path.exists('/tmp/t/樱花小镇_新设计.md') else ''
def draw2(d,l,px):
    import json
    for x,y in json.load(open('/tmp/t/新树_樱花小镇.json')):
        u,v=l([(x,y)])[0];r=2.4*px;d.ellipse((u-r,v-r,u+r,v+r),fill='#f7a8c0',outline='#b8567a',width=2)
