# 森林车站零件 -> glb：python3 glb_forest.py 输出文件夹（TM=far 只出远看的瓦）。原点 X 3988，高 76.80，Z 7840；+X 东，+Z 南
import sys,os,io,json,struct,re,math;OUTD=sys.argv[1];os.makedirs(OUTD,exist_ok=True)
sys.path.insert(0,'/tmp/t')
import lkit as _lk
_lk.TMODE=os.environ.get('TM','game');RLOG=[]
s=open('/tmp/t/forst.py').read();s=s[:s.rindex("\nsave('/tmp/t/")]
def rp0(a,b):
    global s
    assert a in s,a;s=s.replace(a,b)
rp0("def fwin(m,g,P","_lr0=lrail\ndef lrail(m,path,h=1.12,*a,**k):\n    RLOG.append(([[float(v) for v in p] for p in path],h));return _lr0(m,path,h,*a,**k)\ndef fwin(m,g,P")
rp0('def gate(x,z0,z1):\n','def gate(x,z0,z1):\n    RLOG.append(([[x,0,z0],[x,0,z1]],1.1))\n')
rp0("    for t,l,w in((2.35+PI*4/3,.52,.055),(5.25,.80,.035)):","    for t,l,w in():")          # 针在 Godot 里会走
rp0("    CLOCKS.append([*[round(float(q),3) for q in c],float(r)])","    CLOCKS.append([*[round(float(q),3) for q in c],float(r),*[float(q) for q in n]])")
rp0("track(0.,-1.10,-230,230,1);track(-12.4,-1.10,-230,230,2);track(-17.,-1.10,-230,230,3)","[track(z_,-1.10,-54.56,71.28,3) for z_ in(0.,-12.4,-17.)]")
exec(compile(s,'forst','exec'));WINL_=WINL
g=open('/tmp/t/glb_out.py').read();g=g[g.index('from PIL import Image'):g.index("S_=lambda f")]
def rp(a,b):
    global g
    assert a in g,a;g=g.replace(a,b)
ROT=lambda q:np.stack([-q[:,2],q[:,1],q[:,0]],1);warp=lambda v:v
rp("if x.shade=='glass':cls[:]='glass'","if x.shade=='glass':cls[:]='glass'\n        if x.shade=='clear':cls[:]='glass_clear'\n        if x.shade=='leaf':cls[:]='leaf'")
rp("x.arrays()\n","x.arrays();v,n=[ROT(q) if WARP else q for q in(v,n)]\n")
rp("'lamp_paper':.6}","'lamp_paper':.6,'glass_clear':.08,'leaf':.85}");rp("mats.append(dict(name=q,","mats.append(dict(name=q,**(dict(alphaMode='BLEND',doubleSided=True) if q=='glass_clear' else dict(doubleSided=True) if q=='leaf' else {}),");rp("baseColorFactor=[1,1,1,1]","baseColorFactor=[1,1,1,.16 if q=='glass_clear' else 1]")
rp("def glb(name,ms,org=(0,0,0)):","FINE={}\ndef glb(name,ms,org=(0,0,0)):\n    global CELL;CELL=FINE.get(name,(1.1,.12))")
rp("        t=v.reshape(-1,3,3);f=np.einsum","        if x.shade in('trim','dots') and CELL and WARP:v,n,c,uv,kd=ao.split2((v,n,c,uv,kd),*CELL)\n        t=v.reshape(-1,3,3);f=np.einsum")
rp("P=v[ix].astype('<f4');N=n[ix].astype('<f4');","P=v[ix].astype('<f4');N=n[ix].astype('<f4');c8[ix,3]=(ao.ao(P,N)*65535).astype('u2') if WARP and q not in('glass','glass_clear','leaf','lamp_paper') and 'tile' not in name and '瓦' not in name else 65535;c8[ix[(P[:,0]>-9.95)&(P[:,0]<-9.5)&(P[:,1]>-2.95)&(P[:,1]<-1.55)&(P[:,2]>-13.2)&(P[:,2]<-10.8)],3]=65535;L2=ao.lamps(P,N,LAMPS) if WARP else np.zeros((len(P),2),'<f4');L2[:,0]=np.clip(L2[:,0]+(0 if INROOM or not WARP or 'tile' in name or '瓦' in name else .62*ao.windows(P,N,WOUT)),0,1.5);")
JT=lambda k:np.where(np.isclose(k,.4321)|np.isclose(k,.2321),1.,np.where(np.isclose(k,.4331)|np.isclose(k,.2331),.8,0.))          # 缝的记号
rp("np.clip(c[s],0,1),u))","np.clip(c[s],0,1),u,JT(kd[s])))");rp("for i in range(4)]","for i in range(5)]");rp("v,n,c,u=G[q]","v,n,c,u,jt=G[q]");rp("(u*4000).round()]","(u*4000).round(),(jt*10).round()]");rp("np.zeros((len(P),2),'<f4');","np.zeros((len(P),2),'<f4');L2[:,1]=jt[ix]+(0 if not INROOM else np.where(jt[ix]>.5,1.-jt[ix],0)+.5*ao.windows(P,N,WINQ));")
rp("(U,'VEC2',5126,{})","(U,'VEC2',5126,{}),(L2,'VEC2',5126,{})");rp("COLOR_0=a[2]);","COLOR_0=a[2],TEXCOORD_1=a[4]);")
import ao
WARP=True;exec(compile(g,'glb','exec'))
S_=lambda *p:[x for k,x in M.items() if any(re.fullmatch(q,k) for q in p)]
IN_=(.5,.055,.26)
FINE.update({'站_小广场的地砖':None,'站_站房外面':(.9,.08),'站_大厅的底':IN_,'站_茶屋的底':IN_,'站_行李房的底':IN_,'站_小圆厅':(.5,.08,.2),'站_大厅家具':None,'站_茶屋家具':None,'站_行李房家具':None,'站_月台上的东西':None,'站_门廊':(.7,.08),'站_月台_西':(1.1,.12,.55),'站_月台_中间':(1.1,.12,.55),'站_木平台':(1.1,.10,.6),'站_铁轨':None})
_t=[];_sm=[];SMALL=('hallf','teaf','lugf','sigf','things','front','plants')
for k_,x_ in M.items():
    if not x_.v or x_.shade in('clear','glass','leaf','paper') or k_ in('stones','track'):continue
    v_=ROT(x_.arrays()[0]);_t.append(v_.reshape(-1,3,3));_sm.append(np.full(len(_t[-1]),k_ in SMALL))
ao.scene(np.concatenate(_t),np.concatenate(_sm));print('遮挡面',sum(map(len,_t)))
LAMPS=[];INROOM=False
WINQ=[([ROT(np.array([P_(a,b,0.)],float))[0] for a,b in((q[0],q[2]),(q[1],q[2]),(q[1],q[3]),(q[0],q[3]))],ROT(np.array([[o_[0],0,o_[1]]],float))[0]) for P_,o_,q,*_r in WINL_]          # 窗光：第二套 UV 的 y 小数部分（半倍），缝是整数部分
WOUT=[(q,-np.asarray(n)) for q,n in WINQ];print('窗',len(WINQ))
if _lk.TMODE=='far':glb('站_远看的瓦',S_('.*_tiles'));sys.exit()
from stpack import *
from stpack import blobs as _bl
TR=lambda v:ROT(np.asarray(v,float).reshape(-1,3))
STL=[(x,0,8.05) for x in(-50,-36,8.5,22,35,60)]+[(x,0,-6.2) for x in(-50,38.6,61)]+[(x,-3.88,27.5) for x in(-25,-3.,6.,20,31)]+[(-17.6,-7.40,37.4),(-1.5,-7.40,33.2)]
GLW=_bl(M,'glow',TR);LI=[TR([q[:3]])[0].tolist()+[q[3]] for q in LAMPIN]
LAMPS=[(p[0],p[1]-.12,p[2],1.2,7.) if not(p[0]<-28.3 and p[1]<-2.7) else (p[0],p[1]-.05,p[2],.6,5.5) for p in GLW]+[(p[0],p[1]-.1,p[2],.85*p[3],6.5) for p in LI]+[(*TR([(x,y+3.1,z)])[0],1.35,9.) for x,y,z in STL]
fr_=TR([(fxx+.28,YF+.45,(hv0+hv1)/2)])[0];LAMPS.append((*fr_,1.1,5.5))
print('灯',len(GLW),len(LI),len(LAMPS));print(sorted((k,sum(map(len,x.v))//3) for k,x in M.items() if not k.startswith('lm_')))
# 圆木墙朝屋里的那一面单独一件，按屋里的光画
v,n,c,uv,kd=M['logs'].arrays();t=v.reshape(-1,3,3).mean(1);ins=np.zeros(len(t),bool)
for cx_,zf,w,d in((hc,HZ1,12.,10.),(9.1,22.2,7.2,13.2),(25.15,18.5,8.25,9.)):ins|=(abs(t[:,0]-cx_)<w-.005)&(t[:,2]<zf-.005)&(t[:,2]>zf-d+.005)&(t[:,1]<(EVH if cx_==hc else FG+3.25))
ins|=(np.hypot(t[:,0]-36.1,t[:,2]-15.2)<2.17)&(t[:,1]<FG+3.33)&(t[:,1]>FG+.3);f=np.repeat(ins,3);M['logs_in']=Mesh('logs_in')
for k,q in(('logs_in',f),('logs',~f)):M[k].v,M[k].n,M[k].c,M[k].uv,M[k].kd=[[a[q]] for a in(v,n,c,uv,kd)]
print('屋里的木墙',ins.sum(),'外面',(~ins).sum());FINE['站_屋里的木墙']=(.6,.06)
_g0=glb
def glb(n,x):
    global INROOM;INROOM=n[2:] in('大厅的底','屋里的木墙','大厅家具','茶屋的底','茶屋家具','行李房的底','行李房家具','小圆厅');ao.ROOM=n in('站_大厅的底','站_茶屋的底','站_行李房的底');ao.POST=(lambda P,o:np.where((P[:,2]>1.5)&(P[:,2]<16.7)&(P[:,0]<-8.7),o,1-(1-o)*.58)) if n=='站_屋里的木墙' else None;_g0(n,x)
for n_,ks in {'月台_西':['west'],'月台_中间':['island'],'护栏':['rail'],'雨棚_西':['cw'],'雨棚_西瓦':['cw_tiles'],'雨棚_中间北':['cin'],'雨棚_中间北瓦':['cin_tiles'],'雨棚_中间南':['cis'],'雨棚_中间南瓦':['cis_tiles'],'石阶':['well','sr[12]'],'石阶瓦':['sr[12]_tiles'],'电梯':['l[123]','l[123]_clear','lframe','lglow'],'天桥':['bridge','st[12]'],'天桥瓦':['bridge_tiles'],'站房外面':['logs','hbase','hroof','lugr','tear','win_clear'],'站房瓦':['hroof_tiles','lugr_tiles','tear_tiles','coner_tiles'],'门廊':['porch','front'],'门廊瓦':['porch_tiles'],'木平台':['deck'],'小广场的地砖':['plaza'],'东边矮石墙':['ewall'],'花和蕨':['plants'],'大树':['oak'],'大树叶':['oak_leaf'],'大树影':['oak_shade'],'等车的东西':['life','life_leaf'],'月台上的东西':['things'],'铁轨':['track'],'灯罩':['glow'],'大厅的底':['hin'],'屋里的木墙':['logs_in'],'大厅家具':['hallf','hallf_clear','hallf_mirror','hallpl'],'茶屋的底':['tin'],'茶屋家具':['teaf','teapl'],'行李房的底':['lin_'],'行李房家具':['lugf'],'小圆厅':['sin_','sigf'],'屋里的灯和火':['glow2','glow3']}.items():
    if os.environ.get('ONLY') and n_ not in os.environ['ONLY'].split(','):continue
    x_=S_(*ks);assert x_,n_;glb('站_'+n_,x_)
exec(open('/tmp/t/lm_leaf.py').read())
if os.environ.get('ONLY'):sys.exit()
WARP=False
def one(name,fn):
    ks=set(M);old=dict(M);M.clear();m=Mesh(name);fn(m);r=[m]+list(M.values());glb(name,r);M.clear();M.update(old)
one('件_圆木护栏一格_1.9米',lambda m:_lr0(m,[(0,0,0),(1.9,0,0)],last=False))
exec(open('/tmp/t/pack_forest.py').read())
