# 千层湾：每年收完稻，屋顶上就多铺一层新稻草；后面的梯田像镜子
import math,random,sys,numpy as np,gx,dao,anime
from gx import DAY,DUSK,NITE,BLUE,DAWN,ROUND,PINE
import tk;tk.DEDUP=True
TITLE='千层湾';OUT='新_千层湾'
V_=sys.argv[2] if len(sys.argv)>2 else ''
__import__('streets').PAT['flag']=('#c8c0ae',['#d3cbb9','#bdb5a4','#ddd5c3','#b3ab9c'],'sett')
P=dict(org=(23070,14620),land='#a6c274',trees=['round','pine','round'],wood=-.25,noclouds=True,sea=True,watc='#6fb0ba',horizon='#9fbf7c',chip='#e0d8c6',rc={'石砖':'#c9c1b0','平石收边':'#c4bcab','巷子':'#c8bda6','人行道石板':'#cfc7b6','步道红砖':'#c4a890'},pc=dict(paddy='#9cc46c',paddyw='#8fb878',paddyg='#d6bf62',turfgrass='#a6c274'),
 pave=[('舟屋街','flag',(0,1),None),('梯田路','flag',(0,1),None)])
STY=dict(kind='pl',walls=['#e8dccb'],paint=['#7a5648'],two=.0,shopfl=[1,1,1])
A=dict(DAY,rip=.010,fogd=1500,dpk=2.0)
KIND={'远望':dict(spk=-1.6,sun=(196,34),cl=(-.55,.62,.5)),'梯田':dict(DUSK,sun=(250,13),grass=('#c2b877','#98a468'),rip=.006,spk=-2.5,dpk=.5,refl=.96,water=['#f4cdb2','#dcb0b8','#a998c4','#7078b0','#5060a0']),'舟屋':dict(sun=(200,38)),'舟屋街':dict(sun=(232,42)),'田埂':dict(DAWN,rip=.006,fogd=420,grass=('#bccf86','#96b278')),'舟屋夜':dict(BLUE,rip=.011),'舟屋街夜':dict(NITE,shk=.62),'远望夜':dict(BLUE,fogd=1300)}
A.update(KIND.get(V_,{}))
FAR=900 if V_[:2]=='远望' or V_ in('梯田','田埂') else 460
V={'远望':((-120,392,17),(-215,110,20),27,(-125,340),70),'梯田':((-300,-262,6),(-150,150,3),24,(-265,-190),95),'舟屋':((-176,206,1.7),(-60,160,5.6),23,(-140,180),70),'舟屋街':('舟屋街',.70,40,.6,1.7,4.6,24,70),'田埂':((-214,22,1.8),(-60,-60,21),23,(-180,0),70),'舟屋夜':((40,226,1.8),(110,196,6.0),24,(75,205),70),'舟屋街夜':('舟屋街',.70,-36,.5,1.7,4.6,24,70),'远望夜':((230,330,9),(60,130,12),27,(200,300),70)}
def EDIT(R):pass
def MATS(E):
    m=E['mat'];gx.base(E,dict(wl0='#7c5f50',wl1='#c79a6c',wl2='#5b4a48',dr0='#3f7fae',dr1='#d1583f',dr2='#e8ab3e',dr3='#3f9a8c',dr4='#e9e2d0',nb0='#6f94b8',cla='#efdfc0',clb='#e2c69c',bam='#d9bd72'))
    for n,c in(('sw0','#94867a'),('sw1','#b69a72'),('sw2','#dab466'),('sw3','#f6cf66'),('swd','#75675f')):m(n,c,var=.05)
    m('tar','#5f5358',var=.05);m('grf','#93b85c',var=0);m('grr','#8fc062',var=0);m('gry','#e2be58',var=0)
    g=dict(lga='#a9d470',lgb='#7fb65c',lgs='#f4cf66',lgt='#cfa659')
    if E['NIGHT']:g=dict(lga='#64908a',lgb='#4f7a74',lgs='#a89a86',lgt='#857a80')
    elif V_=='梯田':g=dict(lga='#c2c46c',lgb='#92a65c',lgs='#f6c464',lgt='#cf9c58')
    for n,c in g.items():m(n,c,var=0)
ST={'舟屋街':dict(shop=.3)}
def HOUSE(E,q):
    k=q['kind']
    if k=='footbridge':return
    if k=='funaya':return dao.funaya(E,q)
    if k in('canopy','shed') or q['w']*q['d']<14:
        if E['dc'](q['x'],q['y'])<300:
            f=E['Fr'](q['x'],q['y'],q['a'],q['z']);w,d=q['w'],q['d'];[f.cyl('wl0',(a,b,-.5),(a,b,2.6),.1,6) for a in np.linspace(-w/2+.2,w/2-.2,max(2,int(w/4)+1)) for b in(-d/2+.2,d/2-.2)];dao.stack(E,f,w,d,2.55,2,q['id'],.35,False,True,.25,.7)
        return
    dao.house(E,q,ST.get(q['street'],{}))
def FENCE(E,f,L,z0,z1,ht):
    n=max(1,int(L/1.4))
    for i in range(n+1):u=L*i/n;z=z0+(z1-z0)*i/n;f.cyl('bam',(u,0,z-.1),(u,0,z+.8),.035,4)
    for h in(.35,.7):f.cyl('bam',(0,0,z0+h),(L,0,z1+h),.028,4)
HEDGE=FENCE
def PRE(E):MATS(E);__import__('oas').mats(E)
def street(E):          # 街边平常的东西：晒稻架、靠着的桨、一筐一筐的秧
    L=E['SL']['舟屋街'];W=E['W']['舟屋街'];nm=E['nm'];r=random.Random(8);t=6
    while t<L.length-6:
        x,y,tx,ty=nm(L,t);e=r.choice([-1,1]);o=W/2+r.uniform(.5,.9);px,py=x-ty*o*e,y+tx*o*e;D=E['dc'](px,py);t+=r.uniform(8,15)
        if D>150:continue
        f=E['Fr'](px,py,math.atan2(ty,tx),E['H'](px,py));k=r.random();n=D<60
        if k<.5:          # 矮矮的晒稻架
            w=r.uniform(2.2,3.6)
            for u in(-w/2,w/2):f.cyl('bam',(u-.25,-.3,0),(u+.05,0,1.35),.035,5);f.cyl('bam',(u+.25,.3,0),(u-.05,0,1.35),.035,5)
            f.cyl('bam',(-w/2-.3,0,1.25),(w/2+.3,0,1.25),.04,5)
            for i in range(int(w/.26)):u=-w/2+.13+i*.26;[f.cyl('sw3' if (i+s)%3 else 'sw2',(u,.03*s,1.32),(u+r.uniform(-.03,.03),.24*s,.45),.05,6,.13) for s in(-1,1)]
        elif k<.72:[f.cyl('bam',(i*.3,-.1,0),(i*.3-.5,.25,1.0),.22,9,.27) if 0 else f.cyl(['wl1','bam'][i%2],(i*.62,0,0),(i*.62,0,.36),.22,10,.29) for i in range(r.randint(2,4))];[f.ball('grr' if r.random()<.5 else 'sw3',(i*.62,0,.36),.25,.5,8) for i in range(2)]
        else:f.box('wl1',-.9,-.22,.42,.9,.22,.5);[f.box('wl0',u,-.2,0,u+.1,.2,.42) for u in(-.75,.65)]
def things(E):
    H=E['H'];street(E);gx.river(E);gx.maptrees(E,FAR,{'jpine':'lfp','redmaple':'lfh','sakura':'lfg','ginkgo':'lfh'});r=random.Random(4)
    LV=dao.fields(E,760 if FAR==900 else 420);E['LV']=LV
    from shapely.geometry import Point
    rd=[L for L in E['SL'].values()];n=0;PT=[]
    for x,y,z,k in sorted(LV,key=lambda v:(v[0]*7.31+v[1]*3.7)%97):          # 草垛立在田角上，两三块田才有一个
        if k!='paddyg' or any(math.hypot(x-a,y-b)<24 for a,b in PT) or len(PT)>=46:continue
        PT.append((x,y));dao.rick(E,x,y,z,r.uniform(3.6,5.4),r.random()*6,E['dc'](x,y)<50)
    for g,p in E['R']['小物件']:
        x,y=g.x-E['OX'],g.y-E['OY'];k=p['kind'];D=E['dc'](x,y)
        if k in('rowboat','boat') and D<400:dao.boat(E,E['Fr'](x,y,p.get('angle') or 0,0),0,0,.08 if H(x,y)<.2 else H(x,y)+.2,5.2,dao.DOOR[int(x)%5],0,D)
    per=lambda x,y,z,a,c,e=0:E['person'](x,y,z,a,c,ear=e,skin='sk1')
    if V_=='舟屋':
        w=E['Fr'](0,0,0,0);[dao.boat(E,w,x,y,.05,5.4,c,a,20) for x,y,c,a in((-158,192,'dr1',.3),(-150,214,'dr3',-.25),(-104,196,'dr2',.1))];per(-158.6,192,.25,1.2,'th3',2)
    if V_=='舟屋夜':w=E['Fr'](0,0,0,0);[dao.boat(E,w,x,y,.05,5.4,c,a,20) for x,y,c,a in((58,228,'dr2',.5),(83,232,'dr0',-.2))]
    if V_[:2]=='远望':w=E['Fr'](0,0,0,0);[dao.boat(E,w,x,y,.05,5.4,c,a,40) for x,y,c,a in((-150,338,'dr1',.3),(-118,300,'dr2',2.6),(-190,262,'dr0',.2),(208,288,'dr1',.6),(176,262,'dr3',2.4))]
    if V_ in('舟屋街','舟屋街夜'):E['folk']('舟屋街',[(9,-1.2,'nor3'),(17,1.6,'th3'),(30,-.6,'red')])
    if V_ in('田埂','梯田'):
        Q=(-203,16) if V_=='田埂' else (-288,-238);z=max([v[2] for v in LV if math.hypot(v[0]-Q[0],v[1]-Q[1])<14] or [H(*Q)]);per(*Q,max(z,H(*Q))+.02,2.2,'nor3',1)
DOTS=[]
CHG=[('舟屋','底下停船，上面住人；看屋顶有几层，就知道住了多久','p',(-120,160)),('舟屋街','门和自家的船同一个颜色','s',('舟屋街',.72)),('千层田','有的刚放水，有的正绿，有的已经黄了','p',(-250,-110)),('田角的草垛','补大约四十堆，圆圆的，立在收过的田边','p',(-330,-220)),('田边的墙','矮石墙和草坡，水从上一块流到下一块','p',(-180,-40)),('千层湾小学','一样的稻草顶，窗外是海','p',(-324,4)),('水门屋','稻草顶，谁先放水由这里说了算','p',(157,-208)),('打盹稻草人坊','你同意过的样板，不动','p',(-139,113))]
MD=open('/tmp/t/千层湾_新设计.md').read()
def draw2(d,l,px):
    import pickle
    try:PT=pickle.load(open('/tmp/t/rick.pkl','rb'))
    except Exception:return
    for x,y in PT:u,v=l([(x,y)])[0];r=1.7*px;d.ellipse((u-r,v-r,u+r,v+r),fill='#e8bd4c',outline='#8a6a35',width=max(1,int(.3*px)))
