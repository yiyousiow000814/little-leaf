# 数家具、灯：跑一遍 sea_st.py，记下每个函数做出来的东西有多大、在哪里 -> furn_sea.json
import re,json,sys,io,builtins,numpy as np
NM=dict(floatl='玻璃浮球灯',palm='散尾葵',bench2='弯背候车长椅',wclock='船窗圆钟',seapic='海景画',ledlamp='白色小台灯',cdoor='关着的屋里门',eboard='电子屏时刻表',mural='蓝白花砖画',surf='冲浪板',lock2='寄物柜',sofa_sea='长沙发',sofa_new='单人沙发',rtab='小圆桌',rug='条纹地毯',bookwall='旧书架',ladder='书梯',crack='转的明信片架',bottle='瓶中船',shelf='矮书架',case='手提箱',bench='长椅',planter='半截木桶花盆',table='平台圆桌和伞',bike='单车',signp='搪瓷牌')
_o=open;fi={k:_o('/tmp/t/'+k).read() for k in('sea_st.py','seain.py','seafurn.py')};s=fi['sea_st.py'];s=s[:s.rindex("\nsave('/tmp/t/")]
REC=[];DEP=[0]
deco=lambda t:re.sub(r'^def (%s)\('%'|'.join(NM),lambda m:"@_REC('%s')\ndef %s("%(m[1],m[1]),t,flags=re.M).replace("from soft import puff,pillow,sofa_new","from soft import puff,pillow,sofa_new;sofa_new=_REC('sofa_new')(sofa_new)")
def _REC(n):
    def w(f):
        def g(*a,**k):
            M=G['M'];b={x:len(M[x].v) for x in M};DEP[0]+=1
            try:r=f(*a,**k)
            finally:DEP[0]-=1
            if DEP[0]==0:
                P=[np.asarray(c).reshape(-1,3) for x in M for c in M[x].v[b.get(x,0):]]
                if P:P=np.concatenate(P);t=-np.radians(getattr(a[0],'a',0.) if a else 0.);c=(P.min(0)+P.max(0))/2;Q=P-c;q=np.stack([Q[:,0]*np.cos(t)-Q[:,2]*np.sin(t),Q[:,0]*np.sin(t)+Q[:,2]*np.cos(t)],1);d=min(((q.max(0)-q.min(0)).round(2).tolist(),((Q[:,[0,2]].max(0)-Q[:,[0,2]].min(0)).round(2).tolist())),key=lambda e:e[0]*e[1]);REC.append([n,NM[n],*c.round(2).tolist(),float(P[:,1].min().round(2)),sorted(d,reverse=True),float((P[:,1].max()-P[:,1].min()).round(2)),str(a[0]) if n=='signp' else ''])
            return r
        return g
    return w
builtins._REC=_REC
def op(p,*a,**k):
    b=str(p).split('/')[-1];return io.StringIO(deco(fi[b])) if b in fi else _o(p,*a,**k)
G={'__name__':'sea','open':op};sys.path.insert(0,'/tmp/t');import lkit;lkit.TMODE='far'
src=deco(s)
for n in('bench','planter'):
    if f'def {n}(' not in s:src=src.replace("import lkit\n",f"import lkit\n{n}=_REC('{n}')({n}) if '{n}' in globals() else None\n",1)
exec(compile(src,'sea_st','exec'),G)
json.dump(dict(rec=REC,clocks=[[float(v) for v in c[:4]] for c in G['CLOCKS']]),_o('/tmp/t/furn_sea.json','w'),ensure_ascii=False)
from collections import Counter;print(Counter(r[1] for r in REC))
