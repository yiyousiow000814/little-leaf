# 海边车站零件 -> glb：python3 glb_sea.py 输出文件夹（TM=far 只出远看的瓦）。原点 X 6149.55，高 20.40，Z 10849.54；+Z 顺着铁轨往尽头，+X 朝铁轨东边；放进地图时绕 Y 转 6.92 度
import sys,os,io,json,struct,re,math;OUTD=sys.argv[1];os.makedirs(OUTD,exist_ok=True)
sys.path.insert(0,'/tmp/t')
import lkit as _lk
_lk.TMODE=os.environ.get('TM','game');RLOG=[];GLBX=True
s=open('/tmp/t/sea_st.py').read();s=s[:s.rindex("\nsave('/tmp/t/")]
def rp0(a,b):
    global s
    assert a in s,a;s=s.replace(a,b)
rp0("def irail(*a,**k):k['leaf']=False;return _ir(*a,**k)","def irail(m,path,h=1.10,*a,**k):\n    k['leaf']=False;RLOG.append(([[float(v) for v in p] for p in path],h));return _ir(m,path,h,*a,**k)")
rp0('def gate(x,z0,z1):\n','def gate(x,z0,z1):\n    RLOG.append(([[x,0,z0],[x,0,z1]],1.1))\n')
rp0("    for t,l,w in((2.35+PI*4/3,.52,.055),(5.25,.80,.035)):","    for t,l,w in():")          # 针在 Godot 里会走
rp0("    CLOCKS.append([*[round(float(q),3) for q in c],float(r)])","    CLOCKS.append([*[round(float(q),3) for q in c],float(r),*[float(q) for q in n]])")
rp0("track(z,-1.10,-118,54,i+1)","track(z,-1.10,-67.1,54,3)")
exec(compile(s,'sea_st','exec'));WINL_=WINL;exec(open('/tmp/t/seaground.py').read())
def _vn(p,s):          # 平滑的随机深浅，-1 到 1
    q=p+[s*17.3,s*9.1];a=np.floor(q).astype(int);f=q-a;f=f*f*(3-2*f);H=lambda i,j:np.modf(np.abs(np.sin((a[:,0]+i)*127.1+(a[:,1]+j)*311.7+s*74.7)*43758.5453))[0]
    return ((H(0,0)*(1-f[:,0])+H(1,0)*f[:,0])*(1-f[:,1])+(H(0,1)*(1-f[:,0])+H(1,1)*f[:,0])*f[:,1])*2-1
def worn(k,L,a,gr,grey='#aaa78f'):          # 用久了的深浅：大块的慢，小块的轻，暗的地方偏灰。L = 切多细，a = 深浅多少，gr = 灰多少
    import ao as _a
    x=M[k];A=[np.asarray(q) for q in x.arrays()]
    if L:A=_a.split(A,L,.10)
    v,n,c=A[:3];f=np.abs(n);p=np.where((f[:,1]>.5)[:,None],v[:,[0,2]],np.where((f[:,0]>f[:,2])[:,None],v[:,[2,1]],v[:,[0,1]]));s=.55*_vn(p*.38,1)+.30*_vn(p*.95,2)+.25*_vn(p*2.3,3);t=np.clip(-s+.15*_vn(p*.2,4),0,1)[:,None]*gr
    lu=(c*[.3,.6,.1]).sum(1,keepdims=True);gc=col(grey);gc=gc/(gc*[.3,.6,.1]).sum();c=np.clip((c*(1-t)+gc*lu*t)*(1+a*s)[:,None],0,1);x.v,x.n,x.c,x.uv,x.kd=[v],[n],[c],[A[3]],[A[4]]
worn('ground',.55,.10,.45)
for _k in('west','island','head','stair'):worn(_k,.55,.085,.40)
for _k in[q for q in M if q.endswith('_tiles')]:worn(_k,0,.16,.22,'#a08c76')
worn('walls',1.3,.035,.10)
g=open('/tmp/t/glb_out.py').read();g=g[g.index('from PIL import Image'):g.index("S_=lambda f")]
def rp(a,b):
    global g
    assert a in g,a;g=g.replace(a,b)
ROT=lambda q:np.stack([-q[:,2],q[:,1],q[:,0]],1);warp=lambda v:v
rp("if x.shade=='glass':cls[:]='glass'","if x.shade=='glass':cls[:]='glass'\n        if x.shade=='clear':cls[:]='glass_clear'\n        if x.shade=='leaf':cls[:]='leaf'")
rp("x.arrays()\n","x.arrays();v,n=[ROT(q) if WARP else q for q in(v,n)]\n")
rp("'lamp_paper':.6}","'lamp_paper':.6,'glass_clear':.08,'leaf':.85}");rp("mats.append(dict(name=q,","mats.append(dict(name=q,**(dict(alphaMode='BLEND',doubleSided=True) if q=='glass_clear' else dict(doubleSided=True) if q=='leaf' else {}),");rp("baseColorFactor=[1,1,1,1]","baseColorFactor=[1,1,1,.16 if q=='glass_clear' else 1]")
rp("def glb(name,ms,org=(0,0,0)):","FINE={}\ndef glb(name,ms,org=(0,0,0)):\n    global CELL;CELL=FINE.get(name,(1.1,.12))")
rp("        t=v.reshape(-1,3,3);f=np.einsum","        if x.shade in('trim','dots') and CELL and WARP:v,n,c,uv,kd=refine(ao.split2((v,n,c,uv,kd),*CELL))\n        t=v.reshape(-1,3,3);f=np.einsum")
rp("P=v[ix].astype('<f4');N=n[ix].astype('<f4');","P=v[ix].astype('<f4');N=n[ix].astype('<f4');c8[ix,3]=(ao.ao(P,N)*65535).astype('u2') if WARP and q not in('glass','glass_clear','leaf','lamp_paper') and 'tile' not in name and '瓦' not in name else 65535;L2=ao.lamps(P,N,LAMPS) if WARP else np.zeros((len(P),2),'<f4');L2[:,0]=np.clip(L2[:,0]+(0 if INROOM or not WARP or 'tile' in name or '瓦' in name else .62*ao.windows(P,N,WOUT)),0,1.5);")
JT=lambda k:np.where(np.isclose(k,.4321)|np.isclose(k,.2321),1.,np.where(np.isclose(k,.4331)|np.isclose(k,.2331),.8,0.))          # 缝的记号
rp("np.clip(c[s],0,1),u))","np.clip(c[s],0,1),u,JT(kd[s])))");rp("for i in range(4)]","for i in range(5)]");rp("v,n,c,u=G[q]","v,n,c,u,jt=G[q]");rp("(u*4000).round()]","(u*4000).round(),(jt*10).round()]");rp("np.zeros((len(P),2),'<f4');","np.zeros((len(P),2),'<f4');L2[:,1]=jt[ix]+(0 if not INROOM else np.where(jt[ix]>.5,1.-jt[ix],0)+.5*ao.windows(P,N,WINQ));")
rp("(U,'VEC2',5126,{})","(U,'VEC2',5126,{}),(L2,'VEC2',5126,{})");rp("COLOR_0=a[2]);","COLOR_0=a[2],TEXCOORD_1=a[4]);")
import ao
_ao0=ao.ao
def contact(P,N,R=.60):return ao._ao(ao._S,np.asarray(P,'f8'),np.asarray(N,'f8'),R,32)
FS=None;LDIR=None
def cast_(P,R=2.3):          # 家具在地上的柔影：光从有窗的那一边斜着进来
    P=np.asarray(P,'f8')
    if LDIR is None or not len(P):return np.zeros(len(P))
    n=14;i=np.arange(n)+.5;r=np.sqrt(i/n)*.11;t=i*2.399963;d=np.asarray(LDIR,float);u=np.cross(d,[0,1.,0]);u/=np.linalg.norm(u);w=np.cross(u,d);D=d+np.c_[r*np.cos(t)]*u+np.c_[r*np.sin(t)]*w;D/=np.linalg.norm(D,axis=1)[:,None]
    o=np.repeat((P+[0,.012,0])[:,None],n,1).reshape(-1,3);x=np.asarray(FS.run(o.astype('f4'),np.tile(D,(len(P),1)).astype('f4'),query='DISTANCE',dists=np.full(len(o),R,'f4'))).reshape(-1,n);return np.mean(np.clip(1.25-x/R,0,1)*(x<R-.001),1)
def ao2(P,N,*a):          # 脚下贴着地的暗：原来最暗只到 .42，桌椅像浮着；这里加一层近处的
    o=_ao0(P,N,*a);u=np.asarray(N)[:,1]>.9
    w=~u
    if w.any():q,m=np.asarray(P,'f8')[w],np.asarray(N,'f8')[w];cv=ao._run(ao._S,q+m*.006,m,.11)<.109;b_=(ao._run(ao._B,q+m*.01,-m,.03)<.029)&(not INROOM);o[w]=np.where(cv,np.maximum(o[w],.93),np.where(b_,1-(1-o[w])*.45,o[w]))          # 被线脚盖住的点不算暗，墙上才不会冒出一尖一尖的脏影
    if WALLK:x=o[w];o[w]=np.where(x<.06,.9,np.maximum(x,.70 if not INROOM else .64))          # 墙和天花：埋在别的东西里的点算亮，最暗也只到这里，屋角和线脚边不会有脏块
    if u.any():c=contact(np.asarray(P)[u],np.asarray(N)[u]);o[u]=np.minimum(o[u],(.20+.80*c**1.25) if INROOM else (.34+.66*c))*((1-.62*np.clip(cast_(np.asarray(P)[u]),0,1)) if INROOM else 1.)
    return o
ao.ao=ao2
def refine(A,lo=.075):          # 脚下的暗变化快的地方，地面自己切细
    if not(INROOM or FLOORK):return A
    cc_=contact;contact_=lambda P,N:cc_(P,N)*(1-.45*cast_(P)) if INROOM else cc_(P,N)
    for _ in range(3):
        v,n=A[0].reshape(-1,3,3),A[1].reshape(-1,3,3);e=np.linalg.norm(v[:,[1,2,0]]-v,axis=2).max(1);k=np.nonzero((n[:,:,1].min(1)>.9)&(e>lo))[0]
        if not len(k):break
        c=contact_(v[k].reshape(-1,3),n[k].reshape(-1,3)).reshape(-1,3);cc=contact_(v[k].mean(1),n[k].mean(1));g=np.maximum(c.max(1),cc)-np.minimum(c.min(1),cc);k=k[g>.07]
        if not len(k):break
        m=np.zeros(len(v),bool);m[k]=True;f=np.repeat(m,3);big=float(np.median(e[k]));p=ao.split([a[f] for a in A],max(lo,big*.5),.0);A=[np.concatenate([a[~f],q]) for a,q in zip(A,p)]
    return A
FLOORK=False
ao.SOFT=.55;WARP=True;exec(compile(g,'glb','exec'))
S_=lambda *p:[x for k,x in M.items() if any(re.fullmatch(q,k) for q in p)]
IN_=(.5,.055,.26)
FINE.update({'站_站房外面':(.45,.05),'站_大厅的底':IN_,'站_寄物走廊的底':IN_,'站_候车室的底':IN_,'站_书店的底':IN_,'站_售票处':(.5,.06,.3),'站_大厅家具':None,'站_寄物走廊家具':None,'站_候车室家具':(.3,.03),'站_书店家具':None,'站_寄物走廊家具':None,'站_月台上的东西':None,'站_月台_西':(1.1,.12,.55),'站_月台_中间':(1.1,.12,.55),'站_看海的平台':(1.1,.12,.55),'站_铁轨':None,'站_车挡':None,'站_大厅楼梯':(.6,.06),'站_站前广场的地面':(1.2,.2,.8)})
_t=[];_sm=[];SMALL=('hallf','passf','waitf','shopf','offf','hrail','things','plants','hin_t','passin_t','waitin_t','shopin_t','offin_t','signm')
for k_,x_ in M.items():
    if not x_.v or x_.shade in('clear','glass','leaf','paper') or k_ in('stones','track'):continue
    v_=ROT(x_.arrays()[0]);_t.append(v_.reshape(-1,3,3));_sm.append(np.full(len(_t[-1]),k_ in SMALL))
ao.scene(np.concatenate(_t),np.concatenate(_sm));FS=ao._embree(np.concatenate([ROT(M[k].arrays()[0]).reshape(-1,3,3) for k in('hallf','passf','waitf','shopf','offf') if M[k].v]));print('遮挡面',sum(map(len,_t)))
_rs=mesh('railsh')          # 栏杆的影子：只投扶手、下横条和柱子，竖条太细会碎成点
for path,h in RLOG:
    for a,b in zip(path,path[1:]):
        a,b=np.array(a),np.array(b);L=np.linalg.norm(b-a)
        if L<.05:continue
        for e,w in((h-.03,.07),(.12,.04)):_rs.beam(a+[0,e,0],b+[0,e,0],w,w,WHITE,0.,0.)
        k=max(1,round(np.linalg.norm((b-a)*[1,0,1])/1.9))
        for i in range(k+1):p=a+(b-a)*i/k;_rs.beam(p,p+[0,h,0],.06,.06,WHITE,0.,0.,up=(1,0,0))
for x in np.linspace(-AX,AX,13):_rs.beam((x,hy(HZ1+.02)+.01,HZ1+.04),(x,hy(HZ1+3.5)+.01,HZ1+3.5),.085,.05,WHITE,0.,0.)          # 正门雨棚的影子：细梁、前沿连花边，墙上才有一条条干净的斜影
_rs.beam((-AX-.03,hy(HZ1+3.5)-.19,HZ1+3.5),(AX+.03,hy(HZ1+3.5)-.19,HZ1+3.5),.05,.50,WHITE,0.,0.)
LAMPS=[];INROOM=False;WALLK=False
def _wq(P_,o_,q):
    h0,h1=(q[2],q[2]+2.6) if q[3]<q[2] or (q[2],q[3])==(0.,1.5) else q[2:4]
    return ([ROT(np.array([P_(a,b,0.)],float))[0] for a,b in((q[0],h0),(q[1],h0),(q[1],h1),(q[0],h1))],ROT(np.array([[o_[0],0,o_[1]]],float))[0])
WINQ=[_wq(*w_[:3]) for w_ in WINL_ if w_[4]]          # 只有透亮的窗才照进屋里
WOUT=[(q,-np.asarray(n)) for q,n in WINQ];print('窗',len(WINQ))
if _lk.TMODE=='far':glb('站_远看的瓦',S_('.*_tiles','c[iw]_roof'));sys.exit()
from stpack import *
from stpack import blobs as _bl
TR=lambda v:ROT(np.asarray(v,float).reshape(-1,3))
GY=lambda z:-7.55-.85*min(1,max(0,(z-22)/16))
STL=[(x,0,7.95) for x in(-46,-34.5,33.,46.5)]+[(62.5,0,-10.5),(62.5,0,1.5)]+[(x,GY(z),z) for x,z in((-21,24.5),(-7.5,24.5),(7.5,24.5),(29,24.5),(43.2,20.5),(-26,36.2),(-7.5,36.4),(7.5,36.4),(33.2,35.8),(15.6,46.5))]
GLW=_bl(M,'glow',TR);LI=[TR([q[:3]])[0].tolist()+[q[3]] for q in LAMPIN]
LAMPS=[(p[0],p[1]-.12,p[2],1.2,7.) if p[1]>0 else (p[0],p[1]-.05,p[2],.8,6.) for p in GLW]+[(p[0],p[1]-.1,p[2],(.34 if abs(p[2]-.3)<5.6 and abs(p[0]+16.2)<.6 and p[1]<0 else .62)*p[3],6.5) for p in LI]+[(*TR([(x,y+3.1,z)])[0],1.35,9.) for x,y,z in STL]
print('灯',len(GLW),len(LI),len(LAMPS));print(sorted((k,sum(map(len,x.v))//3) for k,x in M.items() if not k.startswith('lm_')))
_g0=glb;ONLY=os.environ.get('ONLY','')
def glb(n,x):
    if ONLY and not re.search(ONLY,n):return
    global INROOM,FLOORK,LDIR,WALLK;WALLK=n.endswith('的底') or any(k in n for k in('站房外面','雨棚','大厅楼梯','站_售票处'));FLOORK=any(k in n for k in('月台_','广场的地面','看海的平台'));ao.ROOM=n.endswith('的底');INROOM=any(k in n for k in('的底','家具','大厅楼梯','售票处'));_lk_=next((d for q,d in(('候车',(.30,.0,.95)),('书店',(-.93,.0,.36)),('大厅',(-.93,.0,.36)),('售票',(-.93,.0,.36)),('寄物',(-.93,.0,.36))) if q in n),None);LDIR=None if _lk_ is None or not INROOM else (np.array(_lk_)*math.cos(.96)+np.array([0,math.sin(.96),0]));_g0(n,x)
for n_,ks in {'月台_西':['west'],'月台_中间':['island'],'看海的平台':['head'],'护栏':['rail'],'栏杆影':['railsh'],'雨棚_西':['cw'],'雨棚_西瓦':['cw_roof'],'雨棚_中间':['ci'],'雨棚_中间瓦':['ci_roof'],'石拱挡土墙':['wall','swall'],'室外楼梯':['stair'],'电梯':['l[12]','l[12]_clear','lframe','lglow'],'车挡':['buf'],'站房外面':['walls','fglass','win_clear'],'屋顶瓦':['.*_tiles'],'正门雨棚':['porch','porch_clear'],'正门雨棚的细梁':['porchr'],'停车场的棚':['solar'],'站前广场的地面':['ground'],'东边矮石墙':['ewall'],'月台上的东西':['things'],'花和叶子':['plants'],'铁轨':['track'],'灯罩':['glow'],
    '大厅的底':['hin','hin_t'],'大厅楼梯':['hstair','hrail'],'大厅家具':['hallf','hallf_clear','signm'],'售票处':['offin','offin_t','offf'],'寄物走廊的底':['passin','passin_t'],'寄物走廊家具':['passf'],'候车室的底':['waitin','waitin_t'],'候车室家具':['waitf','waitf_clear'],'书店的底':['shopin','shopin_t'],'书店家具':['shopf','shopf_clear'],'屋里的灯':['glow2','glow3']}.items():
    x_=S_(*ks);assert x_,n_;glb('站_'+n_,x_)
exec(open('/tmp/t/lm_leaf.py').read())
_used=1
exec(open('/tmp/t/pack_sea.py').read())
