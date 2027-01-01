# 数家具、灯、门窗：跑一遍 forst.py，记下每个函数做出来的东西有多大、在哪里 -> furn_forest.json
import re,json,sys,io,contextlib
NM=dict(settle='圆木候车椅',shelf='架子',lockers='寄物柜',wscale='行李秤',case='皮箱',crate='木箱',stump='树墩凳',rtable='年轮圆桌',stove='小铁炉',counter='柜台',basket='篮子',lanternx='小提灯',pict='风景画',flapboard='翻牌时刻表',curtain='布帘',trough='种蕨的圆木槽',winseat='窗边坐凳',rug='编织地毯',desk='书桌',chair='木椅',stall='厕所隔间',hood='藤篷对坐椅',kiln='泥炉',moss='苔藓景台',rack='行李架',cart='手推车',bench_work='修提灯的工作台',scope='望远镜',teapot='茶壶',bench='长椅',tub='半截木桶花盆',lant='户外提灯',hang='室内吊灯',idoor2='屋里的木门')
IDLE={'teapot'}
s=open('/tmp/t/forst.py').read();s=s[:s.rindex("\nsave('/tmp/t/")];fi=open('/tmp/t/forin.py').read()
def deco(t):
    return re.sub(r'^def (%s)\('%'|'.join(NM),lambda m:"@_REC('%s')\ndef %s("%(m[1],m[1]),t,flags=re.M)
REC=[];DEP=[0]
import builtins,numpy as np
def _REC(n):
    def w(f):
        def g(*a,**k):
            M=G['M'];b={x:len(M[x].v) for x in M};DEP[0]+=1
            try:r=f(*a,**k)
            finally:DEP[0]-=1
            if DEP[0]==0:
                P=[np.asarray(c).reshape(-1,3) for x in M for c in M[x].v[b.get(x,0):]]
                if P:P=np.concatenate(P);ang=getattr(a[0],'a',0.) if a else 0.;t=-np.radians(ang);c=(P.min(0)+P.max(0))/2;Q=P-c;q=np.stack([Q[:,0]*np.cos(t)-Q[:,2]*np.sin(t),Q[:,0]*np.sin(t)+Q[:,2]*np.cos(t)],1);d=min(((q.max(0)-q.min(0)).round(2).tolist(),((Q[:,[0,2]].max(0)-Q[:,[0,2]].min(0)).round(2).tolist())),key=lambda e:e[0]*e[1]);REC.append([n,NM[n],*c.round(2).tolist(),float(P[:,1].min().round(2)),sorted(d,reverse=True),float((P[:,1].max()-P[:,1].min()).round(2))])
            return r
        return g
    return w
builtins._REC=_REC
# forin.py 是 forst.py 里 exec(open().read()) 进来的
_o=open
def op(p,*a,**k):
    return io.StringIO(deco(fi)) if str(p).endswith('forin.py') else _o(p,*a,**k)
G={'__name__':'forst','open':op};sys.path.insert(0,'/tmp/t');import lkit;lkit.TMODE='far'
src=deco(s)
# bench 是 lkit 来的
exec(compile(src.replace("SR=[]\n","SR=[]\nbench=_REC('bench')(bench)\n",1),'forst','exec'),G)
json.dump(dict(rec=REC,win=[[[float(v) for v in P((q[0]+q[1])/2,q[2],0.)],[float(v) for v in o],float(q[1]-q[0]),float(q[3]-q[2]),t,bool(u)] for P,o,q,t,u in G['WINL']],door=G['DOORL'],lampin=[[float(v) for v in l] for l in G['LAMPIN']],signs=[[str(v) for v in x] for x in G['SIGNS']],clocks=[[float(v) for v in c[:4]] for c in G['CLOCKS']]),_o('/tmp/t/furn_forest.json','w'),ensure_ascii=False)
from collections import Counter;print(Counter(r[1] for r in REC),len(G['WINL']),len(G['DOORL']))
