# railways: lines that share a track lie exactly on it and part at a real point; station throats are ladders
import sys;sys.path.insert(0,'/tmp/h')
from railgeo import *
import numpy as np,math
from shapely.geometry import Point,LineString
from shapely.ops import unary_union,substring,linemerge
RL=W['rails'];TU=W['turnouts']=[];_old=[r['l'] for r in RL];_on=[r.get('n') or r.get('dep') for r in RL];SH={}
def ln(l): return LineString([c[:2] for c in l.coords])
for r in RL: r['l']=ln(r['l'])
def dist_prof(i,j,step=2.):
    l=RL[i]['l'];s=np.arange(0,l.length+step,step).clip(0,l.length);return s,np.array([RL[j]['l'].distance(l.interpolate(v)) for v in s])
def runs(m):
    o=[];a=None
    for k,v in enumerate(m):
        if v and a is None: a=k
        if not v and a is not None: o.append((a,k-1));a=None
    if a is not None: o.append((a,len(m)-1))
    return o
def join(i,j,a,b,D=5.,TL=34.,keep=None):                        # line i shares the track of j between a and b (metres on i); it leaves j by a point wherever it goes on
    li,lj=RL[i]['l'],RL[j]['l'];n=li.length;pa,pb=li.interpolate(a),li.interpolate(b);ja,jb=lj.project(pa),lj.project(pb);f=1 if jb>=ja else -1;C=[];sh=[None,None]
    if a>1:                                                     # comes from outside: the point lies TL metres inside j
        t=ja+f*TL;p=lj.interpolate(t);u=tang(lj,t);u=(u[0]*f,u[1]*f);H=herm((pa.x,pa.y),tang(li,a),(p.x,p.y),u);C+=list(sub(li,0,a).coords)[:-1]+[tuple(q) for q in H];TU.append(dict(b=i,m=j,p=(p.x,p.y),t=(-u[0],-u[1]),r=round(rmin(H))));sa=t;s0=LineString(C).length
    else: sa=ja;C=[lj.interpolate(ja).coords[0]];s0=0
    if b<n-1: t=jb-f*TL;p=lj.interpolate(t);u=tang(lj,t);u=(u[0]*f,u[1]*f);H=herm((p.x,p.y),u,(pb.x,pb.y),tang(li,b));sb=t;tail=[tuple(q) for q in H]+list(sub(li,b,n).coords)[1:];TU.append(dict(b=i,m=j,p=(p.x,p.y),t=u,r=round(rmin(H))))
    else: sb=jb;tail=[]
    if (sb-sa)*f>1: m=list(sub(lj,sa,sb).coords);C+=m[1:]
    s1=LineString(C).length if len(C)>1 else 0;C+=tail[1:] if tail else [];q=[C[0]]
    for c in C[1:]:
        if math.dist(c,q[-1])>.05: q.append(c)
    RL[i]['l']=LineString(q);SH.setdefault(i,[]).append(LineString(sub(RL[i]['l'],s0,s1).coords) if s1-s0>1 else None)
def beside(i,j):                                                # line i leaves j before the bridge and has a deck of its own beside it
    li,lj=RL[i]['l'],RL[j]['l'];s,d=dist_prof(i,j);a,b=[r for r in runs(d<7.) if d[r[0]:r[1]+1].min()<.6][0];pe=li.interpolate(s[b]);out=b<len(s)-1;assert out or a>0
    if not out: pe=li.interpolate(s[a])
    je=lj.project(pe);t0=Point((li.coords[0] if out else li.coords[-1]));js=lj.project(t0);f=1 if je>js else -1;t=tang(lj,je);q=lj.interpolate(je);v=(t[0]*(pe.y-q.y)-t[1]*(pe.x-q.x));v=5.8*(1 if v>0 else -1)
    B=[u for u in RL[j]['br'] if min(js,je)-60<lj.project(u.interpolate(.5,normalized=True))<max(js,je)+60];B=max(B,key=lambda u:u.length);bs=sorted((lj.project(Point(B.coords[0])),lj.project(Point(B.coords[-1]))),key=lambda z:z*f);x0=bs[0]-f*(toe(5.8)+EA+4);xe=bs[1]+f*6
    T=track(Sp(lj),x0,f,v,xe,first=True);p=T.coords[-1];k=s[b] if out else s[a];g=(1 if out else -1);far=k+g*24;Q=li.interpolate(far);u=tang(li,far);H=herm(p,tang(T,T.length),(Q.x,Q.y),(u[0]*g,u[1]*g))
    rest=list((sub(li,far,li.length) if out else sub(li,far,0)).coords);C=list(T.coords)+[tuple(z) for z in H[1:]]+rest[1:];RL[i]['l']=LineString(C if out else C[::-1]);p0=lj.interpolate(x0);u=tang(lj,x0);TU.append(dict(b=i,m=j,p=(p0.x,p0.y),t=(u[0]*f,u[1]*f),r=RA));print('beside',i,j,'bend',round(rmin(H)),'start',round(p0.x),round(p0.y))
_mains=[i for i,r in enumerate(RL) if r.get('n') and not r.get('sd')]
_rank={n:k for k,n in enumerate(['横贯线','眠风环线','南环线','海边线','雪山线','旧城线','北岸线','小叶线','半岛线'])}
_mains.sort(key=lambda i:(_rank.get(RL[i]['n'],20),-RL[i]['l'].length))
for a_,i in enumerate(_mains):
    for j in _mains[:a_]:
        if (RL[i]['n'],RL[j]['n'])==('半岛线','南环线') and RL[i]['l'].distance(RL[j]['l'])<3: beside(i,j);continue
        for _ in range(6):                                      # one place after the other, the line changes each time
            s,d=dist_prof(i,j);hit=None
            for a,b in ([(min(r[0] for r in _w),max(r[1] for r in _w))] if RL[i]['n']=='旧城货港支线' and (_w:=[r for r in runs(d<5.) if d[r[0]:r[1]+1].min()<.6]) else runs(d<5.)):
                if d[a:b+1].min()>.6 or (s[b]-s[a])<6: continue
                k=(i,j,round(RL[i]['l'].interpolate((s[a]+s[b])/2).x/60),round(RL[i]['l'].interpolate((s[a]+s[b])/2).y/60))
                if k in SH.get('done',set()): continue
                hit=(a,b,k);break
            if not hit: break
            SH.setdefault('done',set()).add(hit[2]);a,b,k=hit;join(i,j,float(s[a]) if a else 0.,float(s[b]) if b<len(s)-1 else RL[i]['l'].length);q=RL[i]['l'].interpolate((s[a]+s[b])/2);print('shared',i,j,RL[i]['n'],RL[j]['n'],round(s[b]-s[a]),(round(q.x),round(q.y)),'r',[t['r'] for t in TU[-2:]])
SH.pop('done',None)
# ---- station throats
def compose(p0,p1):                                             # one line from p0 to p1 made of whatever main lines lie there
    near=lambda p:sorted((RL[i]['l'].distance(p),i) for i in _mains)[:6]
    A=[i for d,i in near(p0) if d<1.2];B=[i for d,i in near(p1) if d<1.2]
    for i in A:
        if i in B: return RL[i]['l'],[i]
    best=None
    for i in A:
        for j in B:
            li,lj=RL[i]['l'],RL[j]['l']
            for e in(0,-1):
                q=Point(li.coords[e]);d=lj.distance(q)
                if d<1.5 and (best is None or d<best[0]): best=(d,i,j,e)
    if not best: return None,None
    _,i,j,e=best;li,lj=RL[i]['l'],RL[j]['l'];q=Point(li.coords[e]);sj=lj.project(q);s1=lj.project(p1);ring=Point(lj.coords[0]).distance(Point(lj.coords[-1]))<2;sj=(lj.length-sj if ring and abs(sj-s1)>lj.length/2 else sj);a=list((sub(li,max(0,li.length-1500),li.length) if e==-1 else sub(li,min(1500,li.length),0)).coords);b=sub(lj,sj,min(lj.length,sj+1500) if s1>sj else max(0,sj-1500))
    return LineString(a[:-1]+list(b.coords)),[i,j]
def flat(sp,l):                                                 # signed offset profile of an old track along the spine
    s=np.arange(0,l.length+.1,2.).clip(0,l.length);o=[]
    for v in s: p=l.interpolate(v);x=sp.l.project(p);t=tang(sp.l,x);q=sp.l.interpolate(x);o.append((x,t[0]*(p.y-q.y)-t[1]*(p.x-q.x)))
    return np.array(o)
_grp={}
for i,r in enumerate(RL):
    if r.get('sd') and not r.get('dep') and i!=121 and i<40: q=r['l'].interpolate(.5,normalized=True);_grp.setdefault(next((k for k in _grp if math.dist(k,(q.x,q.y))<260),(q.x,q.y)),[]).append(i)
NT=[]
for k,I in _grp.items():
    l0=RL[I[0]]['l'];c=l0.coords;p0,p1=Point(c[0]),Point(c[-1]);both=all(min(RL[j]['l'].distance(p) for j in _mains)<9 for p in(p0,p1))
    if both:
        _q=[min((RL[j]['l'] for j in _mains),key=lambda l:l.distance(p)) for p in(p0,p1)];p0,p1=[l.interpolate(l.project(p)) for l,p in zip(_q,(p0,p1))]
    if both: spl,ids=compose(p0,p1)
    else: p=p0 if min(RL[j]['l'].distance(p0) for j in _mains)<1.5 else p1;ids=[max((j for j in _mains if RL[j]['l'].distance(p)<1.5),key=lambda j:RL[j]['l'].intersection(l0.buffer(22)).length)];spl=RL[ids[0]]['l']
    if spl is None: print('no spine',k,I);continue
    sp=Sp(spl);T=[]
    for i in I:
        f=flat(sp,RL[i]['l']);v=float(np.median(f[:,1][np.abs(f[:,1])>.6*np.abs(f[:,1]).max()]));g=np.abs(f[:,1]-v)<.35;T.append((abs(v),v,i,f[g][:,0].min(),f[g][:,0].max(),f[:,0].min(),f[:,0].max()))
    T.sort();n=T[-1];lo=min(t[3] for t in T[-1:]);hi=max(t[4] for t in T[-1:]);D=toe(n[0])+EA;xa=lo-D;xb=hi+D
    print('station',I,'spine',ids,'offs',[round(t[1],1) for t in T],'flat',round(lo),round(hi),'points',round(xa),round(xb),'was',round(n[5]),round(n[6]),'both',both)
    # a single-ended station: which end is free
    far=None
    if not both: x=[sp.l.project(p) for p in(p0,p1)];z=x[0] if min(RL[j]['l'].distance(p0) for j in _mains)<1.5 else x[1];far=1 if z<(lo+hi)/2 else -1
    top=len(T)-1
    for a,t in enumerate(T):
        _,v,i=t[:3];out=a==top;mid=(lo+hi)/2;L=[]
        if both or far==1: L.append(track(sp,xa,1,v,mid if both else max(f_ for f_ in(t[4],)),first=out))
        if both or far==-1: L.append(track(sp,xb,-1,v,mid if both else t[3],first=out))
        if both: c=list(L[0].coords)[:-1]+list(L[1].coords)[::-1]
        else: c=list(L[0].coords)
        e=RL[i]['l'];new=LineString(c)
        if Point(new.coords[0]).distance(Point(e.coords[0]))>Point(new.coords[-1]).distance(Point(e.coords[0])): new=LineString(list(new.coords)[::-1])
        RL[i]['l']=new
        for d,x0 in((1,xa),(-1,xb)):
            if not both and d!=far: continue
            x=x0 if out else x0+d*toe(abs(v));w=0 if out else float(lad(toe(abs(v))));p=sp.at([x,x+d*2.],[w*np.sign(v),(w+(0 if out else 2*SL))*np.sign(v)]);u=p[1]-p[0];u=u/np.hypot(*u);TU.append(dict(b=i,m=ids[0] if out and d==1 else ids[-1] if out else T[-1][2],p=tuple(p[0]),t=tuple(u),r=RA))
# ---- yards: one spine that comes off the main line, ladders on it, tracks side by side
YD=W['yards']={}
def fit(l):                                                     # the straight end of an old track
    n=l.length;a,b=l.interpolate(n*.55),l.interpolate(n*.97);return a,b
def lead(p,u,main,hard=None,rm=75):                               # smooth way from the main line to p, where the spine runs in direction u
    ml=main;c=ml.project(Point(p));best=None
    for s in np.arange(max(1,c-420),min(ml.length-1,c+420),4):
        q=ml.interpolate(s);t=tang(ml,s);w=(p[0]-q.x,p[1]-q.y);D=math.hypot(*w)
        if D<30: continue
        for f in(1,-1):
            T=(t[0]*f,t[1]*f)
            if (T[0]*w[0]+T[1]*w[1])/D<.85 or (u[0]*w[0]+u[1]*w[1])/D<.85: continue
            for k in(.9,1.,1.15):
                H=herm((q.x,q.y),T,p,u,k=k);r=rmin(H)
                if r<rm: continue
                g=LineString(H);sep=[ml.distance(g.interpolate(v)) for v in(30,45)]
                if sep[1]<2.6: continue
                c_=g.length-min(sep[0],3)*6+(90 if hard is not None and hard.distance(Point(H[0]))<10 else 0)
                if best is None or c_<best[0]: best=(c_,H,s,f,r)
    return best
def yard(name,far=False):
    I=[i for i,r in enumerate(RL) if r.get('dep')==name];G=[]
    ms=min(_mains,key=lambda j:min(RL[j]['l'].distance(Point(RL[i]['l'].coords[k])) for i in I for k in(0,-1)));ml=RL[ms]['l']
    for i in I: l=RL[i]['l'];G.append((min(ml.distance(Point(l.coords[k])) for k in(0,-1)),i))
    G.sort();T=[i for d,i in G[1:] if name!='绿洲停车场' or i<73]
    # frame: x runs from the throat to the buffers
    ld=RL[G[0][1]]['l'];pe=min((Point(ld.coords[k]) for k in(0,-1)),key=lambda p:ml.distance(p));fr=[]
    for i in T:
        l=RL[i]['l']
        if Point(l.coords[0]).distance(pe)>Point(l.coords[-1]).distance(pe): l=LineString(list(l.coords)[::-1])
        fr.append((i,l)+fit(l))
    u=np.array([(b.x-a.x,b.y-a.y) for _,_,a,b in fr]).sum(0);u/=np.hypot(*u);n=np.array((-u[1],u[0]));o=np.array((fr[0][3].x,fr[0][3].y));X=lambda p:float((np.array(p)-o)@u);V=lambda p:float((np.array(p)-o)@n)
    q=[]
    for i,l,a,b in fr:
        P=np.array([l.interpolate(s).coords[0] for s in np.arange(0,l.length,2)]+[l.coords[-1]]);v=V(l.coords[-1]);w=np.abs((P-o)@n-v)<.4;j=len(w)-1
        while j>0 and w[j-1]: j-=1
        q.append([v,i,float((P[j]-o)@u),X(l.coords[-1])])
    mv=V(ml.interpolate(ml.project(Point(fr[0][2]))).coords[0]);q.sort(key=lambda z:abs(z[0]-mv));return dict(n=name,main=ms,u=u,nn=n,o=o,mv=mv,T=q,all=I)
for nm in dict.fromkeys(r['dep'] for r in RL if r.get('dep') and r['dep']!='救援'):
    y=yard(nm);YD[nm]=y;k_=0 if len(y['T'])<9 else (6 if nm=='小叶车辆段' else 0);y['sp']=k_
def rebuild(y,ends=None):
    u,nn,o=y['u'],y['nn'],y['o'];ml=RL[y['main']]['l'];P=lambda x,v:tuple(o+u*x+nn*v);T=y['T'];s=T[y['sp']];off=[t[0]-s[0] for t in T];out={}
    x0={}
    for g in(1,-1):
        k=[a for a,v in enumerate(off) if v*g>0]
        if k: m=max(k,key=lambda a:abs(off[a]));x0[g]=(T[m][3]-90 if len(T)>8 else min(T[m][2],T[m][3]-68))-toe(abs(off[m]))-EA
    if len(x0)==2: b=min(x0.values());x0={1:b,-1:b+30}
    xs=min(list(x0.values())+[T[y['sp']][2] if not x0 else 9e9])-4;L=None
    _h=[z for k in('br','tn') for z in RL[y['main']].get(k) or []];HB=unary_union(_h) if _h else None
    xm=min(s[3]-60,max(out_ for out_ in([v+toe(18) for v in x0.values()] or [xs+40])));x9=xs
    for rm_,lm_,rng in((70,170,[x9-12*a for a in range(4)]),(70,170,[x9+8*a for a in range(1,40) if x9+8*a<s[3]-45]),(58,170,[x9-10*a for a in range(8)]),(58,170,[x9+8*a for a in range(1,40) if x9+8*a<s[3]-45]),(58,400,[x9-10*a for a in range(8)])):
        for xs in rng:
            L=lead(P(xs,s[0]),u,ml,hard=HB,rm=rm_)
            if L and HB is not None and rm_>58 and HB.distance(Point(L[1][0]))<10: L=None
            if L and x0 and LineString(L[1]).length+(min(x0.values())-xs)<38: L=None
            if L and LineString(L[1]).length>lm_: L=None
            if L: break
        if L: break
    if not L: print('NO LEAD',y['n']);return
    H=[tuple(q) for q in L[1]];spine=LineString(H+[P(x,s[0]) for x in np.arange(xs+3,s[3],3)]+[P(s[3],s[0])]);sp=Sp(spine,1.);n0=spine.length-(s[3]);X2=lambda x:x+n0
    RL[s[1]]['l']=spine;q=ml.interpolate(L[2]);t=tang(ml,L[2]);TU.append(dict(b=s[1],m=y['main'],p=(q.x,q.y),t=(t[0]*L[3],t[1]*L[3]),r=round(L[4])));out[s[1]]=xs
    for g,x_ in x0.items():
        k=[a for a,v in enumerate(off) if v*g>0];m=max(k,key=lambda a:abs(off[a]))
        for a in k:
            i=T[a][1];f=a==m;RL[i]['l']=track(sp,X2(x_),1,off[a],X2(T[a][3]),first=f);x=X2(x_) if f else X2(x_)+toe(abs(off[a]));w=0 if f else float(lad(toe(abs(off[a]))));p=sp.at([x,x+2],[w*g,(w+(0 if f else 2*SL))*g]);d=p[1]-p[0];d/=np.hypot(*d);TU.append(dict(b=i,m=s[1] if f else T[m][1],p=tuple(p[0]),t=tuple(d),r=RA));out[i]=x_+toe(abs(off[a]))+EA
    y['flat']=out;y['spine']=spine;y['drop']=[i for i in y['all'] if i not in out];print('yard',y['n'],'lead',round(LineString(H).length),'r',round(L[4]),'drop',y['drop'],'flat',[round(t[3]-out[t[1]]) for t in T])
for nm in YD:
    if nm not in('旧城货港','灯河货港','绿洲停车场'): rebuild(YD[nm])
def oasis():                                                    # 绿洲停车场 anew: four tracks open at both ends beside the main line, a fifth into the shed
    y=YD['绿洲停车场'];ml=RL[y['main']]['l'];sp=Sp(ml);s=ml.project(Point(13322,7409));q=ml.interpolate(s);t=tang(ml,s);p=Point(13378,7402);g=1 if t[0]*(p.y-q.y)-t[1]*(p.x-q.x)>0 else -1;f=1 if t[1]>0 else -1
    at=lambda w:s+f*(w-4800);xa,xb=at(4645),at(5018);I=sorted(y['all']);V=[9.6,14.8,20.,25.2];y.update(spine=ml,flat={},ids=[],off=V+[31.6],g=g,at=at,sp_=sp)
    n5=I[4];RL[n5]['l']=track(sp,xa,f,31.6*g,at(4874),first=True);TU.append(dict(b=n5,m=y['main'],p=tuple(sp.at([xa],[0])[0]),t=tuple(np.array(tang(ml,xa))*f),r=RA))
    for k,v in enumerate(V):
        i=I[k];m=at(4830);A=track(sp,xa,f,v*g,m);B=track(sp,xb,-f,v*g,m,first=k==3);RL[i]['l']=LineString(list(A.coords)[:-1]+list(B.coords)[::-1][1:])
        for x0,d,o,to in((xa,f,0,n5),(xb,-f,k==3,y['main'] if k==3 else I[3])):
            x=x0 if o else x0+d*toe(v);w=0 if o else float(lad(toe(v)));p=sp.at([x,x+2*d],[w*g,(w+(0 if o else 2*SL))*g]);u=p[1]-p[0];u/=np.hypot(*u);TU.append(dict(b=i,m=to,p=tuple(p[0]),t=tuple(u),r=RA))
    y.pop('at');y.pop('sp_');y['drop']=I[5:];y['ids']=I[:5];print('oasis',[round(RL[i]['l'].length) for i in I[:5]])
oasis()
def port(nm,br):                                                 # goods tracks on both sides of the branch line that runs through the port
    y=YD[nm];b=next(i for i in _mains if RL[i]['n']==br);sp=Sp(RL[b]['l'],1.);T=[]
    for i in y['all']: f=flat(sp,RL[i]['l']);T.append((float(np.median(f[-40:-6,1] if abs(f[-10,1])>1 else f[6:40,1])),i,f[:,0].max(),f[:,0].min()))
    xa=min(t[3] for t in T)
    for g in(1,-1):
        G=sorted((t for t in T if t[0]*g>0),key=lambda t:abs(t[0]));x0=xa+(0 if g>0 else 24)
        for a,(v,i,xe,_) in enumerate(G):
            o=a==len(G)-1;xe=min(xe,RL[b]['l'].length-1);RL[i]['l']=track(sp,x0,1,v,xe,first=o);x=x0 if o else x0+toe(abs(v));w=0 if o else float(lad(toe(abs(v))));p=sp.at([x,x+2],[w*g,(w+(0 if o else 2*SL))*g]);u=p[1]-p[0];u/=np.hypot(*u);TU.append(dict(b=i,m=b if o else G[-1][1],p=tuple(p[0]),t=tuple(u),r=RA))
    y['ids']=y['all'];y['drop']=[];print('port',nm,[(round(t[0],1),round(t[2]-t[3])) for t in T])
port('旧城货港','旧城货港支线')
for y in YD.values():
    for i in y.get('drop',[]): RL[i]['l']=LineString([(1,1),(2,1)]);RL[i]['gone']=1

for i,r in enumerate(RL):                                       # single sidings that end on another track
    if r.get('gone') or any(t['b']==i for t in TU): continue
    l=r['l']
    for e in(0,-1):
        p=Point(l.coords[e])
        for j,q in enumerate(RL):
            if j==i or q.get('gone') or q['l'].distance(p)>.35 or not 6<q['l'].project(p)<q['l'].length-6: continue
            u=tang(l,1.5 if e==0 else l.length-1.5);u=u if e==0 else(-u[0],-u[1]);TU.append(dict(b=i,m=j,p=(p.x,p.y),t=u,r=0));print('siding joins',i,j,round(p.x),round(p.y));break
