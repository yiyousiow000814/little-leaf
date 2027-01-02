# 小叶车站零件 -> glb：python3 glb_leaf.py 输出文件夹。原点 X 9333，高 65.10，Z 7115；+X 东，+Z 南
import sys,os,io,json,struct,re,math;OUTD=sys.argv[1];os.makedirs(OUTD,exist_ok=True)
sys.path.insert(0,'/tmp/t')
import lkit as _lk
_lk.TMODE=os.environ.get('TM','game')
RLOG=[];_ir0=_lk.irail
def _irl(m,path,h=1.10,*a,**k):RLOG.append(([[float(v) for v in p] for p in path],h));return _ir0(m,path,h,*a,**k)
_lk.irail=_irl
_src=open('/tmp/t/leafst.py').read();_tb=_src[_src.index('# 时刻表和路线图'):_src.index('for L_ in(SIGNS,CLOCKS)')]
exec(compile((_src.split("track(8.0,-1.10")[0]+'\n'+_tb).replace('def gate(x,z0,z1,y,m=None):\n','def gate(x,z0,z1,y,m=None):\n    RLOG.append(([[x,float(y(x,z0)),z0],[x,float(y(x,z1)),z1]],1.1))\n'),'leafst','exec'))
exec(compile(open('/tmp/t/leafwalk.py').read(),'leafwalk','exec'))
_ed=mesh('stones')
for a in((8.0,-1.10,-58,90,1),(-8.55,-.80,-58,90,2),(-19.0,-.80,-58,54,3)):track(*a)
import lkit
g=open('/tmp/t/glb_out.py').read();g=g[g.index('from PIL import Image'):g.index("S_=lambda f")]
g=g.replace("if x.shade=='glass':cls[:]='glass'","if x.shade=='glass':cls[:]='glass'\n        if x.shade=='clear':cls[:]='glass_clear'\n        if x.shade=='leaf':cls[:]='leaf'")
g=g.replace("x.arrays()\n","x.arrays();v=warp(v) if WARP else v;v,n=[np.stack([-q[:,2],q[:,1],q[:,0]],1) if WARP else q for q in(v,n)]\n",1)
g=g.replace("'lamp_paper':.6}","'lamp_paper':.6,'glass_clear':.08,'leaf':.85}").replace("mats.append(dict(name=q,","mats.append(dict(name=q,**(dict(alphaMode='BLEND',doubleSided=True) if q=='glass_clear' else dict(doubleSided=True) if q=='leaf' else {}),").replace("baseColorFactor=[1,1,1,1]","baseColorFactor=[1,1,1,.16 if q=='glass_clear' else 1]")
g=g.replace("def glb(name,ms,org=(0,0,0)):","FINE={}\ndef glb(name,ms,org=(0,0,0)):\n    global CELL;CELL=FINE.get(name,(1.1,.12))")
g=g.replace("        t=v.reshape(-1,3,3);f=np.einsum","        if x.shade in('trim','dots') and CELL and WARP:v,n,c,uv,kd=ao.split2((v,n,c,uv,kd),*CELL)\n        t=v.reshape(-1,3,3);f=np.einsum",1)
g=g.replace("P=v[ix].astype('<f4');N=n[ix].astype('<f4');","P=v[ix].astype('<f4');N=n[ix].astype('<f4');c8[ix,3]=(ao.ao(P,N)*65535).astype('u2') if WARP and q not in('glass','glass_clear','leaf','lamp_paper') and 'tile' not in name and '瓦' not in name else 65535;L2=ao.lamps(P,N,LAMPS) if WARP else np.zeros((len(P),2),'<f4');")
g=g.replace("(U,'VEC2',5126,{})","(U,'VEC2',5126,{}),(L2,'VEC2',5126,{})").replace("COLOR_0=a[2]);","COLOR_0=a[2],TEXCOORD_1=a[4]);")
assert 'TEXCOORD_1' in g and 'L2=' in g and "(L2," in g
import ao
WARP=True;exec(compile(g,'glb','exec'))

FINE.update({'站_站房外面':(.42,.10),'站_站房里面的底':(.34,.08,.16),'站_站房家具':None,'站_西边人行道':(.7,.10),'站_西边人行道栏杆':(.9,.12),'站_东口':(.42,.10),'站_天桥厅':(.6,.10,.2),'站_月台_西':(1.1,.12,.55),'站_月台_中间':(1.1,.12,.55),'站_石拱挡土墙':(.7,.1),'站_东边石拱墙':(.7,.1)})
_t=[];_sm=[]
for k_,x_ in M.items():
    if not x_.v or x_.shade in('clear','glass','leaf','paper') or k_ in('stones','track'):continue
    v_=warp(x_.arrays()[0]);_t.append(np.stack([-v_[:,2],v_[:,1],v_[:,0]],1).reshape(-1,3,3));_sm.append(np.full(len(_t[-1]),k_ in('hallf','hallbf','things')))
ao.scene(np.concatenate(_t),np.concatenate(_sm));print('遮挡面',sum(map(len,_t)))
from stpack import blobs as _bl
STL=[(9312.4,65.1,z) for z in(7064,7153,7163)]+[(x,65.25,z) for x,z in((9333.3,7064),(9333.5,7158),(9333.8,7195))]+[(9308.5,70.1,z) for z in(7059,7072)]+[(9370.0,70.57,7094.5),(9372.5,70.17,7123.6)]
LAMPS=[(p[0],p[1]-.12,p[2],*((.95,11.) if p[1]>7.9 and p[2]<0 and p[0]>-20 else (1.0,5.) if p[0]<-37 else (1.25,7.5))) for g_ in('glow','glow2') for p in _bl(M,g_,lambda v:(lambda w:np.stack([-w[:,2],w[:,1],w[:,0]],1))(warp(np.asarray(v,float))))]+[(x-9333,y+3.55-65.10,z-7115,1.35,9.) for x,y,z in STL]
LAMPS=[(p[0],p[1]+.18,p[2],2.3,8.5) if any(abs(p[0]+z)+abs(p[2]-x)<.3 for x,z,y in PIERS) else p for p in LAMPS]
print('灯',len(LAMPS),LAMPS[:3],sum(p[3]==2.3 for p in LAMPS))
S_=lambda *p:[x for k,x in M.items() if any(re.fullmatch(q,k) for q in p)]
if _lk.TMODE=='far':
    glb('站_远看的瓦',S_('.*_tiles','[wi]can[NS].*tile.*'));sys.exit()
print(sorted((k,sum(map(len,x.v))) for k,x in M.items()))
_g0=glb
_ON=os.environ.get('ONLY')
def glb(n,x):
    if _ON and not re.search(_ON,n):return
    ao.ROOM=n=='站_站房里面的底';_g0(n,x)
glb('站_月台_西',S_('west'));glb('站_月台_中间',S_('island'));glb('站_月台_货运',S_('freight'))
glb('站_护栏',S_('rail'));glb('站_石拱挡土墙',S_('wall'));glb('站_花和藤',S_('plants'))
for t,zh in(('wcanN','西月台北段'),('wcanS','西月台南段'),('icanN','中间月台北段'),('icanS','中间月台南段')):glb('站_雨棚_'+zh,S_(t+'.*'))
glb('站_天桥厅',S_('hallb','hallb_clear','glow'));glb('站_楼梯_西',S_('stw.*'));glb('站_楼梯_中间',S_('sti.*'));glb('站_电梯',S_('li[wi].*','lframe','lglow'))
exec(open('/tmp/t/lm_leaf.py').read())
glb('站_站房外面',S_('hall','hall_glass','hall_clear'));glb('站_站房里面的底',S_('hall_in','glow2'));glb('站_站房家具',S_('hallf','hallf_clear','hallpl'));glb('站_天桥厅家具',S_('hallbf'));glb('站_站房瓦',S_('hall_tiles'));glb('站_东口',S_('east','east_clear','east_glass'));glb('站_东口瓦',S_('east_tiles'));glb('站_货棚',S_('shed','shed_[^t].*'));glb('站_货棚瓦',S_('shed_tiles'));glb('站_东边石拱墙',S_('ewall'));glb('站_东边护栏',S_('erail'));glb('站_东口小广场',S_('plaza'))
glb('站_西边人行道',S_('wkp','wkk','wkw','wkt'));glb('站_西边人行道栏杆',S_('wkr'));glb('站_西边人行道花',S_('wkpl'));glb('站_南天桥',S_('fbr'));glb('站_铁轨',S_('track'));glb('站_月台上的东西',S_('things','clockface'))
WARP=False
def one(name,fn):
    ks=set(M);old=dict(M);M.clear();m=Mesh(name);fn(m);r=[m]+list(M.values());glb(name,r);M.clear();M.update(old)
one('件_铁护栏一格',lambda m:irail(m,[(0,0,0),(1.9,0,0)],last=False));one('件_铁护栏末柱',lambda m:irail(m,[(0,0,0),(1.9,0,0)],last=True))
def stones(m):
    Bc=col('#cdc3b6')
    for _ in range(4200):
        x=rng.uniform(.03,6.17);z=rng.uniform(-1.92,1.92);r=rng.uniform(.026,.052);k=(x-.31)/.62
        if abs(k-round(k))*.62<.14 and abs(z)<1.24 or abs(abs(z)-.7525)<.09:continue
        y=-.225+rng.uniform(-.005,.03)-max(0,abs(z)-1.7)*.4;a=rng.uniform(0,6.3);c=np.clip(Bc*rng.uniform(.80,1.10),0,1);T=[np.array([x+r*math.cos(a+t)*rng.uniform(.75,1.2),y+r*rng.uniform(-.1,.3),z+r*math.sin(a+t)*rng.uniform(.75,1.2)]) for t in(0,1.6,3.1,4.7)];p=np.array([x+rng.uniform(-.3,.3)*r,y+r*rng.uniform(.6,.95),z+rng.uniform(-.3,.3)*r])
        for j in range(4):q=np.array([p,T[(j+1)%4],T[j]]);N=np.cross(q[1]-q[0],q[2]-q[0]);m.tri(q,unit(N*(1 if N[1]>0 else -1)),c,np.zeros((3,2)),0.)
one('件_碎石一段_6.2米',stones)
one('件_花桶',lambda m:planter(m,0,0,0));one('件_铁柱_2.9米',lambda m:column(m,(0,0,0),2.9))
print('LINES',{n:[[round(9333-float(f(x)),2),round(x+7115,1)] for x in xs] for n,f,xs in(('西',zW,(Wx0,Wx1)),('中西',zI,(Ix0,Ix1)),('中东',zE,(Ix0,Ix1)),('货',zF,(-33,37)))})
print('SIGN',[[round(9333-q[2],2),round(q[1]+65.1,2),round(7115+q[0],2)] for q in SIGNS]);print('CLOCK',[[round(9333-q[2],2),round(q[1]+65.1,2),round(7115+q[0],2)] for q in CLOCKS])
def lowwall(m):
    masonry(m,(0,0),(2,0),lambda x,z:1.0,lambda x,z:-.8,(0,1),.36,STONE2,(.7,1.25));masonry(m,(0,-.4),(2,-.4),lambda x,z:1.0,lambda x,z:-.8,(0,-1),.36,STONE2,(.7,1.25));m.box((1.99,.14,.56),(1.0,1.06,-.2),STONE,.2,.025)
one('件_矮石墙_2米',lowwall)

exec(open('/tmp/t/pack_leaf.py').read())
