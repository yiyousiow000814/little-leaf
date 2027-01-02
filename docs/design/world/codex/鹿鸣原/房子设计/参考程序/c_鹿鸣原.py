# 鹿鸣原：草从屋后一路长上屋顶，鹿照旧走它们的老路
import math,random,sys,numpy as np,gx,lu,anime
from gx import DAY,DUSK,NITE,BLUE,DAWN,two,lam,ROUND,PINE
import tk;tk.DEDUP=True
import os
OLD=bool(os.environ.get('OLDT'))
TITLE='鹿鸣原';OUT='新_鹿鸣原'
V_=sys.argv[2] if len(sys.argv)>2 else ''
import rp,ying;_ld=rp.load
def _load(G,*a):
    R=_ld(G,*a);G=='鹿鸣原' and not OLD and ying.fix(R);return R
rp.load=_load
__import__('streets').PAT['sandy']=('#d8cbb0',['#ddd1b8','#d2c4a8','#e3d8c1','#cfc0a2'],'soil')
P=dict(org=(26500,9310),land='#a3c272',trees=['round','round','pine'],wood=-.1,noclouds=True,sea=True,watc='#6fb0ba',horizon='#9fbf7c',lowhor=True,chip='#efe6cf',rc={'石砖':'#d9ceb8','平石收边':'#d9cdb4','巷子':'#d6c8ab','人行道石板':'#d9cdb4','步道红砖':'#d6c0a0'},pc=dict(raked='#e6dcc6',gravelc='#dccfb4',turfgrass='#a3c272',moss='#8fae5a'),
 pave=[(k,'sandy',(0,1),None) for k in('三条街','饼屋弄','笔墨弄','若草路','鹿之道','灯笼步道','林荫步道','站前路')])
STY=dict(kind='pl',walls=['#e8dccb'],paint=['#7a5648'],two=.0,shopfl=[1,1,1])
A=dict(DAY,grass=('#b3d07e','#93bd6c'),haze=(.05,.0,.75,'#fff6da',.15))
KIND={'远望':dict(DAWN,fogd=620,grass=('#c3d490','#9fbd82')),'屋顶':dict(DUSK,sun=(262,14),grass=('#c9bf7c','#9aa86c')),'大殿':dict(sun=(212,40)),'坡上':dict(sun=(250,30)),'塔下':dict(sun=(236,38)),'塔上':dict(DUSK,sun=(262,16),grass=('#c9bf7c','#9aa86c')),'塔影':dict(DUSK,sun=(268,13),grass=('#cdc27a','#9dab6c')),'灯笼步道夜':dict(NITE,shk=.62,grass=('#6f948c','#5a8078')),'饼屋弄夜':dict(BLUE,grass=('#7f9a88','#66847c')),'三条街':dict(sun=(214,40)),'大殿夜':dict(BLUE)}
A.update(KIND.get(V_,{}))
FAR=900 if V_ in('远望',) else 420
V={'远望':((95,88,2.9),(-88,-95,27),30,(40,40),90),'三条街':('三条街',.60,40,-.6,1.7,4.6,24,70),'屋顶':((-187,131,7.6),(-300,137,36.4),26,(-230,134),70),'大殿':((-34,-146,1.7),(-30,-236,47.8),20,(-30,-190),75),'塔影':((-88,-56,1.8),(-176,-74,51.2),18,(-125,-66),70),'坡上':((-188.43,-71.05,13.20),(-186.88,-79.95,47.22),20,(-180,-74),40),'塔下':((-152.5,-46.5,1.7),(-180,-74.5,47.0),18,(-172,-66),60),'塔上':((-176.2,-71.6,28.1),(-190,-79.5,60.5),17,(-180,-74),60),'灯笼步道夜':('灯笼步道',.30,40,.5,1.7,2.6,24,70),'饼屋弄夜':('饼屋弄',.45,34,.4,1.7,4.6,24,60),'大殿夜':((-14,-153,1.7),(-30,-236,45.8),20,(-45,-185),75)}
def MATS(E):
    m=E['mat'];gx.base(E,dict(wl0='#b98d63',wl1='#d3ad80',wl2='#a27a56',pap='#fdf3dc',de0='#cf9468',de1='#fbf1e2',hor='#d9c3a0',fl_a='#fffdf4',fl_b='#f6cf62',fl_c='#ef9fb4',nb0='#6f94b8',nb1='#e9a45c',nb2='#8fae78',bk0='#c79a62',bk1='#ad8252',bun='#dda362',grd='#7f6a4a'))
    m('grf','#93b85c',var=0);m('sa1','#efe6d2',var=.04);m('sa0','#ddd3bf','stone','#d2c7b2',bw=.8,rh=.32,mt=.03,mc='#b9ad9a',var=.05)
    g={'lga':'#b7d47c','lgb':'#8fba62'}
    if E['NIGHT']:g={'lga':'#6d9684','lgb':'#557c70'}
    elif V_ in('屋顶','塔影'):g={'lga':'#d6c878','lgb':'#a5ac64'}
    for n,c in g.items():m(n,c,var=0)
FR={'三条街':dict(shop=.6,deer=.5 if V_=='屋顶' else .2),'饼屋弄':dict(shop=.7),'站前路':dict(shop=.5),'灯笼步道':dict(shop=.35)}
def FENCE(E,f,L,z0,z1,ht):       # 没有墙，只有矮矮的一道编枝，鹿一步就跨过去
    n=max(1,int(L/.8))
    for i in range(n+1):u=L*i/n;z=z0+(z1-z0)*i/n;f.cyl('wl2',(u,0,z-.1),(u,0,z+.42),.03,4)
    for h in(.18,.34):f.cyl('wl1',(0,0,z0+h),(L,0,z1+h),.03,4)
HEDGE=FENCE
def HOUSE(E,q):
    k=q['kind'];i=q['id'];D=E['dc'](q['x'],q['y'])
    if k=='footbridge':return
    if 329<=i<=333:return lu.cloister(E,q)
    if i==334:return lu.gate(E,q)
    if i==335:return lu.hall(E,q)
    if i==336:return (lu.tower if OLD else lu.tower2)(E,q)
    if k in('shed','canopy','ware','silo','greenhouse','barn','tower') or q['w']*q['d']<16:return lu.shed(E,q) if D<260 and k!='tower' else None
    lu.house(E,q,FR.get(q['street'],{}))
def PRE(E):MATS(E);__import__('oas').mats(E)
def meadow(E,cx,cy,r,n,h=.42,fl=.012,seed=2):       # 草地
    from shapely.geometry import Point
    from shapely import STRtree,points
    R=np.random.RandomState(seed);OX,OY=E['OX'],E['OY'];d=r*R.uniform(0,1,n)**1.15;a=R.uniform(0,math.tau,n);x,y=cx+d*np.cos(a),cy+d*np.sin(a);bl=[g for k in('房子','路面') for g,_ in E['R'][k]]+[g for g,p in E['R']['地块'] if p['kind'] not in('turfgrass','lawn','green','flower')]+[L.buffer(E['W'][k]/2+.3) for k,L in[(k,__import__('shapely').affinity.translate(L,OX,OY)) for k,L in E['SL'].items()]]
    T=STRtree(bl);bad=np.unique(T.query(points(x+OX,y+OY),predicate='intersects')[0]);k=np.ones(n,bool);k[bad]=False;x,y,d=x[k],y[k],d[k];from scipy.ndimage import map_coordinates as mc
    z=mc(E['Gs'],[(y+OY)/6-.5-E['hy'],(x+OX)/6-.5-E['hx']],order=1,mode='nearest');Q=np.stack([x,y,z-.03],-1)
    for lo,hi,w,hh in((0,14,.022,h),(14,40,.045,h*1.1),(40,999,.10,h*1.25)):s=(d>=lo)&(d<hi);anime.blades('lga',Q[s][::2],hh,w,.45,seed);anime.blades('lgb',Q[s][1::2],hh*.9,w,.45,seed+1)
    for i in range(0,len(Q),max(1,int(1/fl))):
        if d[i]>3.5:E['ball'](['fl_a','fl_b','fl_a','fl_c'][i%4],(Q[i][0],Q[i][1],Q[i][2]+h*.95),.05+d[i]*.0016,.7,6)
def things(E):
    gx.river(E);gx.maptrees(E,FAR,{'jpine':'lfp','redmaple':'lfh','sakura':'lfg','ginkgo':'lfh'});H=E['H'];r=random.Random(3)
    c=E['cam'];meadow(E,c[0],c[1],150 if V_=='远望' else 90,170000 if V_ in('远望','塔影','屋顶') else 80000)
    for g,p in E['R']['小物件']:
        x,y=g.x-E['OX'],g.y-E['OY']
        if p['kind']=='deer' and E['ok'](x,y,330):lu.deer(E,x,y,H(x,y),r.uniform(0,6.3),1,r.random()<.55,r.random()<.5)
        if p['kind'] in('lantern','toro') and E['ok'](x,y,170) and E['dc'](x,y)>5:lu.low(E,E['Fr'](x,y,0,H(x,y)),0,0,True)
    if V_=='远望':
        for x,y,a,gz in((80,70,3.5,0),(85,64.5,.6,1),(69,72,2.8,1),(62,52,4.0,0),(40,46,1.0,1),(28,30,3.9,0)):lu.deer(E,x,y,H(x,y),a,1,gz==0,bool(gz))
        E['person'](77.5,75.5,H(77,72),2.4,'nor3',ear=0,skin='sk1')
    if V_=='塔影':[lu.deer(E,x,y,H(x,y),a,1,g==0,bool(g)) for x,y,a,g in((-98,-61.5,3.0,0),(-104,-54,.4,1),(-117,-66,3.3,0),(-124,-58,2.8,1),(-133,-74,.5,1),(-146,-62,3.6,0))];E['person'](-97,-57.2,H(-97,-57),1.7,'th3',ear=2,skin='sk1')
    if V_ in('大殿','大殿夜'):[lu.deer(E,x,y,H(x,y),a,1,g==0,bool(g)) for x,y,a,g in((-39,-162,.6,1),(-24,-168,3.6,0),(-34,-176,4.6,0),(-14,-185,.4,1))];E['person'](-31,-157,H(-31,-157),0,'nor3',ear=0,skin='sk1')
    if V_=='树下':[lu.deer(E,x,y,H(x,y)+.9,a,1,g==0,bool(g)) for x,y,a,g in((-34,-222,.6,1),(-25,-226,3.6,0))]
    n={'三条街':'三条街','灯笼步道夜':'灯笼步道','饼屋弄夜':'饼屋弄'}.get(V_)
    if V_=='灯笼步道夜':
        L=E['SL']['灯笼步道']
        for i in range(int(L.length/6)):x,y,tx,ty=__import__('streets').nm(L,i*6+3);e=1 if i%2 else -1;w=E['W']['灯笼步道']/2+.35;lu.low(E,E['Fr'](x-ty*w*e,y+tx*w*e,0,H(x,y)),0,0,True)
    if n:
        E['folk'](n,[(9,1.0,'nor3'),(20,-1.3,'th3'),(30,1.1,'noW')]);L=E['SL'][n];nm=__import__('streets').nm;q=E['along'](*C_V[V_]) if 0 else None;from shapely.geometry import Point;t0=L.project(Point(c[0],c[1]));sg=1 if C_V[V_][2]>0 else -1
        for dt,o,a,gz in((13,-1.9,1.5,0),(16,-.6,1.9,0),(27,2.2,.3,1)):x,y,tx,ty=nm(L,t0+sg*dt);lu.deer(E,x-ty*o,y+tx*o,H(x,y)+.03,math.atan2(ty,tx)+a,1,gz==0,bool(gz))
C_V=V
DOTS=[]
CHG=[('鹿鸣大殿','原地重画：三层草屋顶围成一圈，中间没有屋顶，站着一棵老树','b',335),('鹿影塔','原地重画：草坡绕六圈到顶，坡度 9%，底宽 23.4 米','b',336),('南门和四边长廊','草屋顶，不设门槛','b',334),('三条街','屋顶后面贴着地，草和鹿都上得去','s',('三条街',.55)),('饼屋弄','店的窗台有高有低，低的给鹿','s',('饼屋弄',.45)),('灯笼步道','路边补一排朝下照的矮灯','s',('灯笼步道',.4)),('鹿之道','踩出来的土路，不铺石板','s',('鹿之道',.5)),('屋后','菜地边只有矮编枝，鹿一步就跨过去','p',(-300,112)),('栗团鹿饼铺','你同意过的样板，不动','b',4541)]
MD=open('/tmp/t/鹿鸣原_新设计.md').read()
def draw2(d,l,px):pass
