# 长桥镇：桥换下来的旧铁架撑着房子，屋顶一根信号臂告诉大家，这家人都到家了没有
import math,random,sys,gx,qiao,anime
from gx import DAY,DUSK,NITE,BLUE,two,lam,truss,ROUND,PINE
import tk;tk.DEDUP=True
TITLE='长桥镇';OUT='新_长桥镇'
V_=sys.argv[2] if len(sys.argv)>2 else ''
__import__('streets').PAT['plat']=('#c9c2b8',['#d2cbc0','#c2bab0','#d8d2c6','#bcb5ac'],'slab')
P=dict(org=(21250,7660),land='#a8bd86',trees=['round','round','pine'],wood=.1,noclouds=True,sea=True,watc='#6fb0ba',horizon='#9fb58c',lowhor=True,rc={'柏油（大街）':'#b3aeb0','柏油（公路）':'#aba7ab','石砖':'#c6bfb6','平石收边':'#d6cfc2','巷子':'#c9c1b6','人行道石板':'#d8d1c4','步道红砖':'#c98f78'},pc=dict(plaza='#cfc8bc',platform='#d3ccbf'),
 pave=[(k,'plat',(0,1),None) for k in('慢车巷','快车巷','行李街','行李街一巷','慢车巷一巷','邮包巷','晚点弄')])
STY=dict(kind='pl',walls=['#e8dccb'],paint=['#7a5648'],two=.0,shopfl=[1,1,1])
A=dict(DAY)
KIND={'远望夜':dict(BLUE,fogd=1700,sun=(248,22),spk=-3),'站台':dict(DUSK,sun=(262,14)),'慢车巷夜':dict(BLUE,fogd=420),'车站夜':dict(BLUE),'行李街':dict(sun=(205,40)),'接站大街':dict(sun=(196,36)),'信号臂':dict(DUSK,sun=(262,16)),'桥架':dict(sun=(150,38))}
A.update(KIND.get(V_,{}))
FAR=1100 if V_=='远望夜' else 420
V={'远望夜':((190,-255,40),(25,-70,6),30,(150,-200),90),'站台':((-49.5,-103.6,2.7),(30,-109,6.2),24,(-20,-105),70),'慢车巷夜':('慢车巷',.55,40,.8,1.7,5.4,25,70),'车站夜':((60,-41,1.6),(24,-76,12.3),21,(45,-58),70),'行李街':('行李街',.16,40,-.8,1.7,5.2,24,70),'接站大街':('接站大街',.80,-42,1.4,1.7,6.0,24,75),'信号臂':('接站大街',.93,-45,-1.0,8.5,11.5,34,75),'桥架':((128,-107.5,8.5),(20,-111,10.5),25,(70,-110),80)}
def MATS(E):
    m=E['mat'];gx.base(E,dict(cr='#f6ead2',gr='#3f8a78',grl='#6fae9b',arm='#dd4a3a',wfr='#fbf3e2',slp='#7b5a4c',wd1='#c4966c',cl0='#5f93b4',cl1='#f2c25e',cl2='#e88f78',tr0='#a9643f',tr1='#6f7f58',tr2='#5b7596',dr0='#3f7f8c',dr1='#c8553f',dr2='#d9a441',gy='#b9b8bc',tn0='#2f7f78',tn1='#eec25c',rail='#8d8790',grv='#b6aca6',rf0d='#a44a3c',rf1d='#b05a48',rf2d='#8c4640'))
    for n,c,d,e in(('rf0','#cf6a54','#c8644f','#b4553f'),('rf1','#da806a','#d37963','#bf6650'),('rf2','#b45c4c','#ad5747','#964639')):m(n,c,'brick',d,bw=30,rh=.55,mt=.035,mc=e,var=.05)
    m('wa0','#f6e8cf',var=.04);m('wa1','#e9dccb',var=.04);m('wa2','#cfdad0',var=.04);m('slp','#80604f','brick','#765746',bw=9,rh=.24,mt=.02,mc='#5f463c',var=.08);m('sto','#c3bcb8','stone','#b6afad',bw=.9,rh=.45,mt=.04,mc='#9b959a',var=.06)
    m('sgA','#ff9f5a' if E['NIGHT'] else '#e9973f',em=1.0 if E['NIGHT'] else 0,var=0);m('sgG','#7fe0a8' if E['NIGHT'] else '#58b98a',em=1.0 if E['NIGHT'] else 0,var=0);m('glb','#a9cdd4',var=0)
FR={'接站大街':dict(shop=.6,bag=.35),'行李街':dict(shop=.7,bag=.8),'快车巷':dict(shop=.5),'慢车巷':dict(shop=.3,bag=.15),'换乘路':dict(shop=.45)}
SKIP=()
def HOUSE(E,q):
    k=q['kind'];D=E['dc'](q['x'],q['y'])
    if k=='pdeck' or k=='footbridge' or q['id'] in(409,):return
    if q['id']==410:return qiao.station(E,dict(q,x=40,y=-112,z=E['H'](40,-60))) if q['main'] else None
    if 403<=q['id']<=408:return qiao.deckcan(E,dict(q,w=max(q['w'],q['d']),d=min(q['w'],q['d']),z=E['H'](q['x'],q['y'])))
    if k in('ware','public','shop','shop_b','school') and q['w']*q['d']>60:return qiao.hall(E,q)
    if k in('shed','canopy','public','temple','ware') or q['w']*q['d']<16:return qiao.shed(E,q) if D<300 else None
    E['HOME']=V_ in('慢车巷夜','车站夜');qiao.house(E,q,FR.get(q['street'],{}))
def PRE(E):MATS(E);__import__('oas').mats(E)
def things(E):
    gx.river(E);gx.maptrees(E,800 if V_=='远望夜' else 300);qiao.rails(E);H,Fr,ok=E['H'],E['Fr'],E['ok'];f0=Fr(0,0,0,0)
    for g,p in E['R']['地块']:              # 站台
        if p['kind']=='platform' and g.area>1000:
            c=[(a-E['OX'],b-E['OY']) for a,b in g.exterior.coords[:-1]];x0,x1=min(p[0] for p in c),max(p[0] for p in c);y0,y1=min(p[1] for p in c),max(p[1] for p in c);z=H((x0+x1)/2,(y0+y1)/2);f0.box('sto',x0,y0,z-1,x1,y1,z+.85);[f0.box('cr',x0,y-.18,z+.85,x1,y+.18,z+.88) for y in(y0+.5,y1-.5)];E['PZ']=z+.9
    z=H(-20,-112)+.2;qiao.train(E,-62,20,-112,z);qiao.train(E,62,140,-117,z,'arm');V_ in('远望夜','桥架') and qiao.train(E,-64,30,-129,z)
    for x in range(-150,240,43):            # 铁轨上的信号桥
        if not ok(x,-112,700) or 0<x<80:continue
        zz=H(x,-112);[f0.cyl('gr',(x,y,zz-1),(x,y,zz+8.2),.22,6) for y in(-135,-91)];truss(f0,'gr',(x,-135,zz+7.2),(x,-91,zz+7.2),1.1,16,.09)
        for y in(-129,-117,-112,-100):f=Fr(x,y,math.pi/2,zz+8.2);qiao.arm(E,f,0,0,0,(x+y)%2==0,2.6,1,1.3,False)
    if V_=='车站夜' or V_=='接站大街':
        for x,c in((-8,'tn1'),(14,'tn0'),(31,'cr')):      # 等客的巴士
            f=Fr(x,-50,math.pi/2,H(x,-50));f.box(c,-4.9,-1.3,.5,4.9,1.3,1.5);f.box('cr',-4.9,-1.3,1.5,4.9,1.3,2.8);[f.box('glsN' if E['NIGHT'] else 'gls0',-4.5+i*1.55,s*1.3-.03,1.55,-3.2+i*1.55,s*1.3+.03,2.5) for i in range(6) for s in(-1,1)];[f.cyl('dark',(u,s*1.1,.45),(u,s*1.34,.45),.45,12) for u in(-3.2,3.2) for s in(-1,1)]
    n={'慢车巷夜':'慢车巷','行李街':'行李街','接站大街':'接站大街'}.get(V_)
    if n:E['folk'](n,[(8,1.2,'nor3'),(17,-1.4,'th3'),(26,.9,'noW'),(37,-1.0,'arm')])
    if V_=='站台':
        z=E['PZ'];[E['person'](x,y,z,a,c,ear=e,skin=s) for x,y,a,c,e,s in((-41,-104.6,2.2,'nor3',2,'sk1'),(-37,-108.2,-1.6,'th3',1,'sk2'),(-29,-104,0,'noW',3,'sk3'),(-22,-107.6,1.4,'arm',1,'sk1'))];f=Fr(-40,-103.9,0,z);f.box('tr0',-.35,-.15,0,.35,.15,.5)
    if V_=='车站夜':[E['person'](x,y,H(x,y),a,c,ear=e,skin=s) for x,y,a,c,e,s in((50.5,-52,2.5,'nor3',2,'sk1'),(48,-53,2.5,'th3',1,'sk2'),(40,-60,0,'noW',3,'sk3'),(30,-62,1.4,'arm',1,'sk1'))];f=Fr(51.6,-52,.5,H(50,-52));f.box('tr0',-.35,-.16,0,.35,.16,.55)
    if V_=='行李街':          # 一辆推行李的车
        L=E['SL']['行李街'];x,y,tx,ty=__import__('streets').nm(L,.16*L.length+13);f=Fr(x+ty*2.2,y-tx*2.2,math.atan2(ty,tx),H(x,y));f.box('wd1',-1.1,-.55,.55,1.1,.55,.65);[f.cyl('dark',(u,s*.55,.3),(u,s*.65,.3),.3,12) for u in(-.7,.7) for s in(-1,1)];[f.box(c,a-.35,-.4,.65,a+.35,.4,.65+h) for a,c,h in((-.7,'tr0',.6),(.05,'tr2',.95),(.75,'tr1',.5))];f.box('cl1',-.55,-.35,1.25,.2,.35,1.6)
        f.cyl('gr',(1.1,.4,.6),(1.6,.4,1.2),.04,4);f.cyl('gr',(1.1,-.4,.6),(1.6,-.4,1.2),.04,4);f.cyl('gr',(1.6,.4,1.2),(1.6,-.4,1.2),.04,4)
DOTS=[]
CHG=[('长桥站','原地重画：第一座跨海桥换下来的主跨，横在铁轨上面，中间装玻璃','b',409),('站台','红铁皮雨棚，绿铁架','p',(-20,-106)),('接站大街','两边的雨棚连起来，下雨也走得到车站','s',('接站大街',.75)),('行李街','每家门口都放得下行李','s',('行李街',.2)),('慢车巷','信号臂多半放下来的住家','s',('慢车巷',.55)),('快车巷','店多，走得快','s',('快车巷',.5)),('长桥消防站','一格一格斜的屋顶，玻璃朝北','b',2407),('坡羊越野车行','一样的斜屋顶','b',13332),('换车食堂','你同意过的样板，不动','b',2371)]
MD=open('/tmp/t/长桥镇_新设计.md').read() if __import__('os').path.exists('/tmp/t/长桥镇_新设计.md') else ''
def draw2(d,l,px):pass
