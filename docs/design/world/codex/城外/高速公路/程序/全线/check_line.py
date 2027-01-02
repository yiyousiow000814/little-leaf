"""整条高速的检查。只印不合格的。python3 check_line.py 全线/"""
import sys
from core import *
import exit as EX,clash
O=sys.argv[1] if len(sys.argv)>1 else HERE+'全线/';IX=json.load(open(O+'索引.json'));nm=IX['零件'];bad=0
def say(*a):
    global bad;bad+=1;print('不合格',*a)
R=[]
for k,q in enumerate(IX['段']):
    if q:a=np.fromfile(O+f'段_{k:03d}.bin',np.float32).reshape(-1,13).astype(float);a[:,1:4]+=q['原点'];R.append(a)
R=np.concatenate(R);N=np.array(nm)[R[:,0].astype(int)];s,u=su(R[:,1],R[:,3]);br=np.zeros(len(s),bool)
for a,b in BRG:br|=(s>=a)&(s<=b)
if not np.isfinite(R).all():say('零件里有坏数字')
# 匝道：离中线多远、半宽
rd=np.full(len(R),99.);rz=np.zeros(len(R))
for q in EX.RAMPS:
    d,i=cKDTree(q.P).query(R[:,[1,3]]);x=d-q.h[i];k=(x<rd)&(np.abs(R[:,2]-q.z[i])<4);rd[k]=x[k];rz[k]=q.z[i][k]
d1=np.where(u>0,du(s,1),du(s,-1));dz=R[:,2]-cz(s);plant=np.array([any(n.startswith(p) for p in('灌木','花','旱','石头','红石')) for n in N]);on=np.abs(dz)<4
k=plant&on&(np.abs(u)-d1<WLB+.02)&(s>S0)&(s<S1)
if k.any():say('草木长在路面或排水沟范围里',int(k.sum()),[(round(a),round(b,1)) for a,b in zip(s[k][:5],u[k][:5])])
k=plant&(rd<1.5)
if k.any():say('草木长在匝道上',int(k.sum()))
sol=np.isin(N,['隔音墙桥','灯杆','牌杆','悬臂牌架','石墙0','石墙1','石墙2','石墙3','求救电话','挡土墙','隔音墙','护栏头','石墙头'])
k=sol&on&(np.abs(u)-d1<12.75)&(s>S0)&(s<S1)&(rd>1)
if k.any():say('硬东西站在高速车道上',{n:int((N[k]==n).sum()) for n in set(N[k])},[round(v) for v in s[k][:6]])
k=sol&(rd<0)
if k.any():say('硬东西站在匝道上',[(n,round(float(x),1),round(float(y),1),round(float(z),2)) for n,x,y,z in zip(N[k],s[k],u[k],rd[k])],{n:int((N[k]==n).sum()) for n in set(N[k])},[round(v) for v in s[k][:6]])
k=np.isin(N,['桥端石柱','桥排水口','护栏','护栏无反光','桥栏','里程柱','里程柱桥'])&(rd<-.3)
if k.any():say('护栏、石柱在匝道里',{n:int((N[k]==n).sum()) for n in set(N[k])},[round(v) for v in s[k][:8]])
# 灯：一对一对，中间不能空太久；互相别太近
L_=N=='灯杆';t=cKDTree(R[L_][:,[1,3]]);p=t.query_pairs(8.)
if p:say('两盏灯靠得太近',len(p),[round(s[L_][a]) for a,b in list(p)[:6]])
for e in(-1,1):
    v=np.sort(np.r_[s[L_&(u*e>0)&(np.abs(u)<24)&(np.abs(dz)<2)],[q for a,b in TUNS for q in(a-125,a-62,a,(a+b)/2,b,b+62,b+125)],S0,S1]);g_=np.diff(v);w=[(round(a),round(x)) for a,x in zip(v[:-1],g_) if x>60 and not any(p-126<=a<=q+126 for p,q in TUNS) and not any(a+x/2>=p and a+x/2<=q for p,q in TUNS)]
    if w:say('灯隔太远',e,w[:8])
# 护栏：贴地、桥上都要有，开口除外
for e in(-1,1):
    for nm_,G_,w in((('桥栏',),BRG,4.6),(('护栏','护栏无反光'),GND,4.6)):
        v=np.sort(s[np.isin(N,nm_)&(u*e>0)&(np.abs(u)<20)&(np.abs(dz)<2)])
        for a,b in G_:
            z=np.sort(np.r_[a-1,b+1,v[(v>a)&(v<b)]]);op=[(x,y) for x,y,f in EX.OPENS if f==e]
            for p_,x in zip(z[:-1],np.diff(z)):
                if x>w+1.5 and not any(p_+x/2>=c-3 and p_+x/2<=d+3 for c,d in op):say('护栏断了',nm_[0],e,'沿线',round(p_),'到',round(p_+x))
# 梁底到下面旧路、地面
for a,b in BRG:
    v=np.arange(a+1,b,4.);d=depth(v)
    for uu in(-12,-6,0,6,12):
        x=hm(*xy(v,uu).T)-(cz(v)-d);k=(x>-.3)&(np.minimum(v-a,b-v)>24)
        if k.any():say('山顶到桥底',round(a),'沿线',sorted({round(float(q)//20*20) for q in v[k]})[:6],'高出',round(float(x.max()),1));break
# 桥墩和匝道柱子站在旧路、铁路、房子上
P=[('桥墩',np.array(q[:2])) for q in json.load(open(O+'清单.json'))['桥墩']]
def onto(P,t,r):
    for n,p in P:
        q=sh.Point(*p);w=[]
        for i in clash.TR.query(q,'dwithin',9.):
            g_=clash.wd[i]+r-q.distance(clash.ln[i])
            if g_>0 and clash.RD[i]['种类'] in('hw','main','rural','street','lane','ramp'):w.append(('旧路',round(float(g_),1)))
        for i in clash.TL.query(q,'dwithin',2.2+r):w.append(('铁路',))
        for i in clash.TB.query(q.buffer(r),'intersects'):w.append(('房子',int(i)))
        if w:say(t,n,p.round().tolist(),w[:3])
onto(P,'高速桥墩压到',.9)
print('全线检查完，不合格',bad,'零件',len(R))
