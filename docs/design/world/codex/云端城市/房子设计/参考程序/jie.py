# 陡街怎么走：把每条街的走道分成一段平台一段台阶，写成数字。jie.py 地图夹 spec.json 出.json
import json,sys,math,numpy as np
D,SP,OUT=sys.argv[1:4];Q=json.load(open(D+'道路高度.json'))['道路'];S=json.load(open(SP))
R_,T_,TOPO=.17,.30,1.2
def line(r):
    l=np.array(r['线形'],float);c=np.r_[0,np.cumsum(np.hypot(*np.diff(l[:,:2],axis=0).T))];return l,c
def door(s):
    p=s['位置'];x,y=p['门面正中'];rx,ry=p['往右'];d=next((d for d in s['里面'][0]['门'] if d['种']=='大门'),None);u=d['中'][0] if d else 0
    return x+rx*u-p['往屋里'][0]*2.5,y+ry*u-p['往屋里'][1]*2.5
DO={k:door(s) for k,s in S.items()}
def doors(l,c,half,side):
    out=[]
    t=np.arange(0,c[-1],.25);P=np.column_stack([np.interp(t,c,l[:,k]) for k in(0,1)]);d=np.gradient(P,axis=0);d/=np.hypot(*d.T)[:,None]
    for k,(x,y) in DO.items():
        e=np.hypot(P[:,0]-x,P[:,1]-y);i=e.argmin()
        if e[i]>half+9:continue
        sd=d[i,0]*(y-P[i,1])-d[i,1]*(x-P[i,0])       # 图上 y 往下：正的是顺着走时的右边
        if (sd>0)==(side>0):out.append((float(t[i]),k))
    return sorted(out)
def inside(r,t,l,c,z):          # 这条路走到更宽的路里面的那一截，归那条宽的管
    m=np.zeros(len(t),bool);X,Y=[np.interp(t,c,l[:,k]) for k in(0,1)]
    for o in Q:
        if o is r or len(o['线形'])<2 or (o['宽'],o['人行道宽'])<(r['宽'],r['人行道宽']) or (o['宽']==r['宽'] and Q.index(o)>Q.index(r)):continue
        ol,oc=line(o);u=np.arange(0,oc[-1]+.5,.5);P=np.column_stack([np.interp(u,oc,ol[:,k]) for k in range(3)]);W=o['宽']/2+o['人行道宽']+.1
        for i in range(len(t)):
            d=np.hypot(P[:,0]-X[i],P[:,1]-Y[i]);k=int(d.argmin())
            if d[k]<W and abs(P[k,2]-z[i])<4:m[i]=True
    return m
def runs(r):
    l,c=line(r);t=np.arange(0,c[-1]+.01,1.);z=np.interp(t,c,l[:,2]);g=np.zeros(len(t),bool)
    for q in r['分段']:
        if q['位置']=='地面':g|=(t>=q['起'])&(t<=q['止'])
    z=np.convolve(np.r_[np.full(3,z[0]),z,np.full(3,z[-1])],np.ones(7)/7,'valid')if len(z)>8 else z
    s=np.gradient(z) if len(z)>2 else np.zeros(len(z));return l,c,t,z,s,g
def lay(t,z,s,ok,D_,up,pl):
    """从低往高排。返回 [(起,止,起点高,级数)] 台阶段；up=1 表示顺着线形往上"""
    F=[];i=0;n=len(t)
    while i<n:
        if not(ok[i] and s[i]*up>.12):i+=1;continue
        j=i
        while j+1<n and ok[j+1] and (s[min(n-1,j+1)]*up>.10):j+=1
        if t[j]-t[i]>=5:F.append((i,j))
        i=j+1
    out=[]
    for a,b in F:
        A,B=(t[a],t[b]) if up>0 else (t[b],t[a]);h=lambda q:float(np.interp(q,t,z));q=A;Z=h(A);top=None;fl=[]
        L=abs(B-A);p=0.
        H_=lambda p:h(A+up*p)
        dl=[(d-A)*up for d in D_ if min(A,B)-1<d<max(A,B)+1]
        while p<L-1.5:
            Sg=max(.12,(H_(min(L,p+6))-H_(p))/min(6,max(.5,L-p)));k=max(3 if Sg<.15 else 4,math.ceil(1.2/max(.02,.17/Sg-.3)));zig=k>12;k=min(k,12)
            fix=0
            for _ in range(12):
                s0=p
                for _2 in range(3):
                    for d in dl:                       # 台阶不正对着门
                        if s0<d+.89 and s0+k*T_>d-.89:
                            e=d-.9-k*T_;k2=int((d-.9-p)/T_+1e-6)
                            if e>=max(0,p) and _2==0:s0=e
                            elif k2>=2 and _2==0 and k2<k:s0=p;k=k2;fix=1     # 门前放不下整段，先走几级
                            else:s0=d+.9
                if fix or k>=12 or s0+k*T_+1.2>L or Z+k*R_>=H_(s0+k*T_+1.2)-.03:break
                k+=1
            if s0+k*T_>L:break
            fl.append([s0,s0+k*T_,Z,k]);Z=Z+k*R_;p=s0+k*T_+TOPO
            while p<L and H_(p)<Z-.02:p+=.05
        if fl:out.append(dict(从=round(float(A),1),到=round(float(B),1),往=up,段=[[round(float(A+up*x[0]),2),round(float(A+up*x[1]),2),round(x[2],2),x[3]] for x in fl],末高=round(Z,2)))
    return out
if __name__=='__main__':
    res=[];
    for i,r in enumerate(Q):
        if r['种类'] in('hw',) or len(r['线形'])<2 or r['名字']in('雪山公路',):continue
        l,c,t,z,s,g=runs(r)
        if len(t)<6 or not g.any():continue
        mx=float(np.abs(s[g]).max());half=r['宽']/2;fw=r['人行道宽']
        big=r['宽']>=6 and fw>=2;mid=not big and half+fw>=2.4
        if mx<=.12:continue
        tot=0;row=dict(路=i,名字=r['名字'] or None,种类=r['种类'],宽=r['宽'],人行道宽=fw,长=round(float(c[-1])),最陡=round(mx,2),平均=round(float(np.abs(s[g]).mean()),2),起点=[round(v,1) for v in r['线形'][0]],终点=[round(v,1) for v in r['线形'][-1]])
        g=g&~inside(r,t,l,c,z)
        ln=[p for p in np.where(g&(np.abs(s)>.42))[0]];row['之字']=[];
        if len(ln):
            a=p0=ln[0]
            for q in list(ln[1:])+[10**9]:
                if q-p0>4:
                    if p0-a>=3:row['之字'].append([int(t[a]),int(t[p0])])
                    a=q
                p0=q
        ok=g.copy();P=np.column_stack([np.interp(t,c,l[:,k]) for k in(0,1)]);row['路口']=[]
        for j,o in enumerate(Q):                         # 路口：台阶停下来，走道跟着路斜
            if j==i or o['宽']<2.5 or len(o['线形'])<2 or not set(q['位置'] for q in o['分段'])&{'地面'}:continue
            for e in(o['线形'][0],o['线形'][-1]):
                d=np.hypot(P[:,0]-e[0],P[:,1]-e[1]);k=int(d.argmin())
                if d[k]<half+fw+1.5 and abs(e[2]-z[k])<4:
                    w=o['宽']/2+.6;ok&=~(np.abs(t-t[k])<=w);row['路口'].append([round(float(t[k]-w),1),round(float(t[k]+w),1)])
        for a,b in row['之字']:ok&=~((t>=a)&(t<=b))
        row['走法']=('车道两边：靠房子 1.8 米台阶走道，靠车道 1.2 米斜走道' if big else '两边台阶，中间 1.2 米斜道' if mid else '全宽台阶')
        row['中间斜道']=int(mid)
        for nm,sd in((('左',-1),('右',1)) if big or mid else (('全宽',0),)):
            dd=[a for S_ in((-1,1) if sd==0 else (sd,)) for a,_ in doors(l,c,half+fw,S_)]
            row[nm]=lay(t,z,s,ok,dd,1,0)+lay(t,z,s,ok,dd,-1,0)
        res.append(row)
    json.dump(res,open(OUT,'w'),ensure_ascii=False,separators=(',',':'))
    for r in res:
        A=[f for k in('左','右','全宽') for w in r.get(k,[]) for f in w['段']]
        def gap(w):
            u=w['往'];return [abs(b[0]-a[1]) for a,b in zip(w['段'],w['段'][1:])]
        G=[v for k in('左','右','全宽') for w in r.get(k,[]) for v in gap(w)]
        print(r['路'],r['名字'],r['种类'],r['长'],'陡',r['最陡'],'均',r['平均'],'段',len(A),'最多级',max([f[3] for f in A] or [0]),'最短平台',round(min(G or [0]),2),'之字',r['之字'])
