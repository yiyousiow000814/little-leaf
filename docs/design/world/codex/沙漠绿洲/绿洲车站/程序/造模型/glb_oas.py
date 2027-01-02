# 绿洲车站第二步：ONLY='正则' python3 glb_oas.py 输出文件夹。先跑 oasgeo.py。原点 X 14228，高 85.95，Z 8192；+X 东，+Z 南
import sys,os,io,json,struct,re,math,pickle;OUTD=sys.argv[1];os.makedirs(OUTD,exist_ok=True);sys.path.insert(0,'/tmp/t')
import numpy as np;from lkit import *;import lkit as _lk
_q=pickle.load(open('/tmp/t/oasout/M.pkl','rb'));M.clear()
for k,(sh,v,n,c,uv,kd) in _q['M'].items():x=mesh(k,sh);x.v,x.n,x.c,x.uv,x.kd=[v],[n],[c],[uv],[kd]
ONLY=os.environ.get('ONLY','')
exec(open('/tmp/t/glb_kit.py').read())
ROT=lambda q:np.stack([-q[:,0],q[:,1],-q[:,2]],1)
S_=lambda *p:[x for k,x in M.items() if any(re.fullmatch(q,k) for q in p)]
PARTS={'月台_一':['p1'],'月台_二':['p2'],'月台_三':['p3'],'护栏':['rail'],'栏杆影':['railsh'],'布棚':['cloth'],'木柱和木梁':['wood'],'土墙':['walls','tile'],'圆顶':['dome'],'门窗':['doors','wglass','fglass'],'屋里的墙':['inwall'],'屋里的墙_洗手间':['inwc'],'屋里的地':['infl'],'屋里家具':['infurn','inglass','inpl'],'灯罩':['glow'],'宽台阶和坡道':['steps','sstep'],'土桥楼梯和电梯塔':['bridge','lframe'],'楼梯的踏步':['bstep'],'土桥的木格和门':['bwood'],'土桥的玻璃和灯':['bglass','bclear','bglow','lglow'],'院子和广场的地面':['ground'],'花':['plants'],'椰枣树叶':['palm'],'椅子牌子和小东西':['things'],'铁轨':['track']}
for k,a in(('p1',(.55,.09,.40)),('p2',(.55,.09,.40)),('p3',(.55,.09,.40)),('ground',(.55,.085,.40)),('walls',(.45,.030,.05,'#c79b6c')),('bridge',(.5,.030,.05,'#c79b6c')),('steps',(.5,.07,.3))):
    if (not ONLY or any(re.search(ONLY,n) and k in v for n,v in PARTS.items())):worn(k,*a)
_t=[];_sm=[]
for k_,x_ in M.items():
    if not x_.v or x_.shade in('clear','glass','leaf','paper') or k_ in('track','railsh') or k_.startswith('lm_'):continue
    v_=ROT(x_.arrays()[0]);_t.append(v_.reshape(-1,3,3));_sm.append(np.full(len(_t[-1]),k_ in('things','infurn','plants')))
ao.scene(np.concatenate(_t),np.concatenate(_sm));FS=ao._embree(np.concatenate([ROT(M[k].arrays()[0]).reshape(-1,3,3) for k in('infurn','things')]))
WINQ=[([np.array(p) for p in q],np.array(n,float)) for q,n in _q['win']];WOUT=[(q,-n) for q,n in WINQ]
P=json.load(open('/tmp/t/oasout/pack.json'));SIG=json.load(open('/tmp/t/gdc/cfg_oasis_lamps.json')) if os.path.exists('/tmp/t/gdc/cfg_oasis_lamps.json') else []
LAMPS=[(p[0],p[1]-.10,p[2],*((1.05,6.5) if p[2]>0 else (.34,7.) if p[3]<.36 else (1.25,7.5))) for p in P['灯罩']]+[(p[0],p[1]-.10,p[2],1.1,6.) for p in P['桥灯']]+[(x,y+3.3,z,1.35,9.) for x,y,z in SIG]
FINE.update({'站_土墙':(.45,.06),'站_屋里的墙':(.34,.055,.16),'站_屋里的墙_洗手间':(.12,.04,.08),'站_屋里的地':(.40,.06,.24),'站_屋里家具':None,'站_椅子牌子和小东西':None,'站_土桥楼梯和电梯塔':(.6,.08),'站_月台_一':(1.1,.12,.55),'站_月台_二':(1.1,.12,.55),'站_月台_三':(1.1,.12,.55),'站_铁轨':None,'站_布棚':(.5,.1),'站_宽台阶和坡道':(.9,.1),'站_院子和广场的地面':(1.1,.12,.8),'站_护栏':(.9,.12),'站_栏杆影':None,'站_木柱和木梁':(.5,.08)})
def _inb(P):          # 洗手间是直角的屋子：贴着墙角的点往屋里挪两厘米再算明暗，不然墙角一齿一齿
    P=np.array(P,'f8')
    for x0,x1 in((37.06,39.20),(34.80,36.94)):
        lo=np.array([x0,1.45,-21.06]);hi=np.array([x1,3.97,-17.74]);k=((P>lo-.016)&(P<hi+.016)).all(1)
        if k.any():P[k]=np.clip(P[k],lo+.02,hi-.02)
    return P
WCN=False
for _k in('ao','lamps','windows'):
    def _w(f):return lambda P,*a,**q:f(_inb(P) if WCN and len(P) else P,*a,**q)
    setattr(ao,_k,_w(getattr(ao,_k)))
_g0=glb;GLO={};_rf=refine
def refine(A):return _rf(A,GLO.get('lo',.075))
def glb(n,x):
    if ONLY and not re.search(ONLY,n):return
    global INROOM,FLOORK,LDIR,WALLK,WCN;WCN='洗手间' in n;ao.LOFF=.07 if n in('站_土墙','站_土桥楼梯和电梯塔') else .02
    WALLK=n in('站_屋里的墙','站_屋里的墙_洗手间','站_土墙','站_土桥楼梯和电梯塔','站_圆顶');FLOORK=any(k in n for k in('月台_','地面','坡道','屋里的地'));INROOM=n in('站_屋里的墙','站_屋里的墙_洗手间','站_屋里的地','站_屋里家具');ao.ROOM=n in('站_布棚','站_屋里的墙','站_屋里的墙_洗手间','站_屋里的地');LDIR=np.array([-.25,0,-.97])*math.cos(.96)+np.array([0,math.sin(.96),0]) if INROOM else None;GLO.clear();GLO.update(lo=.20 if '院子和' in n else .075);_g0(n,x)
for n_,ks in PARTS.items():
    if ONLY and not re.search(ONLY,'站_'+n_):continue
    x_=S_(*ks);assert x_,n_;glb('站_'+n_,x_)
if not ONLY or '电梯零件' in ONLY:
    ONLY='';LMOVE=_q['lmove'];s_=open('/tmp/t/lm_leaf.py').read();a_='(-LMOVE[k][2],LMOVE[k][1],LMOVE[k][0])';assert a_ in s_;exec(s_.replace(a_,'(LMOVE[k][0],LMOVE[k][1],-LMOVE[k][2])'))
