# 小叶车站第二步：ONLY='正则' python3 glb_leaf.py 输出文件夹。先跑 leafgeo.py。原点 X 9333，高 65.10，Z 7115；+X 东，+Z 南
import sys,os,io,json,struct,re,math,pickle;OUTD=sys.argv[1];os.makedirs(OUTD,exist_ok=True);sys.path.insert(0,'/tmp/t')
import numpy as np;from lkit import *;import lkit as _lk
FAR=os.environ.get('TM')=='far';_q=pickle.load(open('/tmp/t/leafout/M'+('_far' if FAR else '')+'.pkl','rb'));M.clear()
if FAR:M.update(_q)
else:
    for k,(sh,v,n,c,uv,kd) in _q['M'].items():x=mesh(k,sh);x.v,x.n,x.c,x.uv,x.kd=[v],[n],[c],[uv],[kd]
ONLY=os.environ.get('ONLY','')
exec(open('/tmp/t/glb_kit.py').read())
S_=lambda *p:[x for k,x in M.items() if any(re.fullmatch(q,k) for q in p)]
if FAR:
    for x in M.values():x.v=[ROT(v) for v in x.v];x.n=[ROT(v) for v in x.n]
    WARP=False
if FAR:glb('站_远看的瓦',S_('.*_tiles','[wi]can[NS].*tile.*'));sys.exit()
for k,a in(('plaza',(.55,.09,.40)),('walk',(.55,.09,.40)),('wkp',(.55,.09,.40)),('west',(.55,.085,.40)),('island',(.55,.085,.40)),('freight',(.55,.085,.40)),('wall',(0,.06,.25)),('ewall',(0,.06,.25)),('wkw',(0,.06,.25))):
    if k in M:worn(k,*a)
for k in[q for q in M if q.endswith('_tiles')]:worn(k,0,.14,.18,'#a08c76')
worn('hall',1.3,.03,.08)
SMALL=('hallf','hallbf','things','plants','hallpl')
_t=[];_sm=[]
for k_,x_ in M.items():
    if not x_.v or x_.shade in('clear','glass','leaf','paper') or k_ in('stones','track','railsh') or k_.startswith('lm_'):continue
    v_=ROT(x_.arrays()[0]);_t.append(v_.reshape(-1,3,3));_sm.append(np.full(len(_t[-1]),k_ in SMALL))
ao.scene(np.concatenate(_t),np.concatenate(_sm));FS=ao._embree(np.concatenate([ROT(M[k].arrays()[0]).reshape(-1,3,3) for k in('hallf','hallbf','things')]))
WINQ=[([np.array(p) for p in q],np.array(n,float)) for q,n in _q['win']];WOUT=[(q,-n) for q,n in WINQ]
from stpack import blobs as _bl
STL=[(9312.4,65.1,z) for z in(7064,7153,7163)]+[(x,65.25,z) for x,z in((9333.3,7064),(9333.5,7158),(9333.8,7195))]+[(9308.5,70.1,z) for z in(7059,7072)]+[(9370.0,70.57,7094.5),(9372.5,70.17,7123.6)]
LAMPS=[(p[0],p[1]-.12,p[2],*((.95,11.) if p[1]>7.9 and p[2]<0 and p[0]>-20 else (1.0,5.) if p[0]<-37 else (1.25,7.5))) for g_ in('glow','glow2') for p in _bl(M,g_,lambda v:ROT(np.asarray(v,float)))]+[(x-9333,y+3.55-65.10,z-7115,1.35,9.) for x,y,z in STL]
LAMPS=[(p[0],p[1]+.18,p[2],2.3,8.5) if any(abs(p[0]+z)+abs(p[2]-x)<.3 for x,z,y in _q['PIERS']) else p for p in LAMPS]
FINE.update({'站_站房外面':(.42,.06),'站_站房里面的底':(.34,.055,.16),'站_站房家具':None,'站_东口里面':(.34,.055,.16),'站_天桥厅家具':None,'站_月台上的东西':None,'站_西边人行道':(.7,.08),'站_西边人行道栏杆':(.9,.12),'站_东口':(.42,.06,.3),'站_天桥厅':(.6,.10,.2),'站_月台_西':(1.1,.12,.55),'站_月台_中间':(1.1,.12,.55),'站_石拱挡土墙':(.7,.1),'站_东边石拱墙':(.7,.1),'站_铁轨':None})
_g0=glb
def glb(n,x):
    if ONLY and not re.search(ONLY,n):return
    global INROOM,FLOORK,LDIR,WALLK
    WALLK=any(k in n for k in('的底','站房外面','雨棚','东口','货棚')) and '小广场' not in n;FLOORK=any(k in n for k in('月台_','小广场','西边人行道','天桥厅','南天桥')) and '栏杆' not in n and '花' not in n
    INROOM=n in('站_站房里面的底','站_站房家具','站_东口里面');ao.ROOM=n in('站_站房里面的底','站_东口里面');LDIR=np.array([-.93,0,.36])*math.cos(.96)+np.array([0,math.sin(.96),0]) if INROOM else None;_g0(n,x)
for n_,ks in {'月台_西':['west'],'月台_中间':['island'],'月台_货运':['freight'],'护栏':['rail'],'栏杆影':['railsh'],'石拱挡土墙':['wall'],'花和藤':['plants'],'雨棚_西月台北段':['wcanN.*'],'雨棚_西月台南段':['wcanS.*'],'雨棚_中间月台北段':['icanN.*'],'雨棚_中间月台南段':['icanS.*'],'天桥厅':['hallb','hallb_clear','glow'],'楼梯_西':['stw.*'],'楼梯_中间':['sti.*'],'电梯':['li[wi].*','lframe','lglow'],'站房外面':['hall','hall_glass','hall_clear'],'站房里面的底':['hall_in','glow2'],'站房家具':['hallf','hallf_clear','hallpl'],'天桥厅家具':['hallbf'],'站房瓦':['hall_tiles'],'东口':['east','east_clear','east_glass'],'东口里面':['east_in'],'东口瓦':['east_tiles'],'货棚':['shed','shed_[^t].*'],'货棚瓦':['shed_tiles'],'东边石拱墙':['ewall'],'东边护栏':['erail'],'东口小广场':['plaza'],
    '西边人行道':['wkp','wkk','wkw','wkt'],'西边人行道栏杆':['wkr'],'西边人行道花':['wkpl'],'南天桥':['fbr'],'铁轨':['track'],'月台上的东西':['things','clockface']}.items():
    x_=S_(*ks);assert x_,n_;glb('站_'+n_,x_)
if not ONLY or '电梯零件' in ONLY:
    ONLY='';LMOVE=_q['lmove'];exec(open('/tmp/t/lm_leaf.py').read())
