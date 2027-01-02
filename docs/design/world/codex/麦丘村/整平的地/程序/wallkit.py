"""矮墙、挡墙、护栏的接法。先收齐所有墙段，再一起接：
同高的墙连成一条，转角是一整块转角石，两面砖层同一条水平线，压顶在转角不断开，墙伸到门柱里；
护栏每个转角共用一根柱子，横杆两头都进柱子。只用 shapely 和 numpy，导出数据和画图用同一份。"""
import numpy as np, shapely as sh
from scipy.spatial import cKDTree
from shapely.geometry import LineString,Point,Polygon
_cr=lambda a,b:a[0]*b[1]-a[1]*b[0]
_pl=lambda g:sh.MultiPolygon([t for q in sh.get_parts(sh.make_valid(g)) for t in sh.get_parts(q) if t.geom_type=='Polygon'])
def _ia(a,b):
    try:return a.intersection(b).area
    except Exception:return sh.intersection(_pl(a),_pl(b),grid_size=.002).area
def _dif(a,b):
    try:return a.difference(b)
    except Exception:
        g=_pl(a)
        for q in sh.get_parts(b) if b.geom_type!='Polygon' else [b]:g=_pl(sh.difference(g,_pl(q),grid_size=.002))
        return g
CH=.30                               # 一层石头的高度
class Net:
    def __init__(s):s.w=[];s.p=[]    # w: a,b,top,foot,T,rail  p: 门柱 c,half,ang,top,foot
    def wall(s,a,b,top,foot,T=.36,rail=0.,kind=''):s.w.append(dict(a=np.array(a,float),b=np.array(b,float),top=round(float(top),3),foot=float(foot),T=T,rail=rail,kind=kind))
    def post(s,c,half,ang,top,foot):s.p.append(dict(c=np.array(c,float)[:2],half=half,ang=ang,top=top,foot=foot))
    def join(s):
        W=s.w;tr=sh.STRtree([LineString([w['a'],w['b']]) for w in W]);NB=[[int(k) for k in tr.query(g,'dwithin',2.0) if k!=i] for i,g in enumerate(tr.geometries)]
        PN=[[] for _ in W]
        for k,p in enumerate(s.p):
            for i in tr.query(Point(p['c']),'dwithin',2.0):PN[int(i)].append(k)
        for _ in range(3):           # 墙头伸到旁边的墙上或者门柱里
            for i,w in enumerate(W):
                for e,f in(('a','b'),('b','a')):
                    q=w[e];L=np.hypot(*(q-w[f]))
                    if L<1e-6:continue
                    u=(q-w[f])/L;d=[(np.hypot(*(s.p[k]['c']-q)),k) for k in PN[i]]
                    if d and min(d)[0]<.95:w[e]=s.p[min(d)[1]]['c'].copy();w['P'+e]=1;continue
                    near=[t for t in ((np.hypot(*(W[j][g]-q)),j,g) for j in NB[i] for g in('a','b')) if t[0]<.62]
                    if near:
                        pinned=next((W[j][g] for _,j,g in near if W[j].get('P'+g)),None)
                        if pinned is not None:w[e]=pinned.copy();w['P'+e]=1;continue
                        _,j,g=min(near);v=W[j];d2=v[g]-v['b' if g=='a' else 'a'];l2=np.hypot(*d2);m=(v[g]+q)/2
                        if l2>1e-6:
                            d2=d2/l2;cr=_cr(u,d2)
                            if abs(cr)>.25:
                                x=q+u*(_cr(v[g]-q,d2)/cr)
                                if np.hypot(*(x-m))<.7:m=x
                        for _,j,g in near:W[j][g]=m.copy()
                        w[e]=m.copy();continue
                    best=None
                    for j in NB[i]:
                        v=W[j];l=LineString([v['a'],v['b']]);x=sh.intersection(l,LineString([q-u*.3,q+u*.95]))
                        c=np.array(x.coords[0]) if x.geom_type=='Point' and not x.is_empty else (sh.get_coordinates(sh.shortest_line(Point(q),l))[1] if l.distance(Point(q))<.42 else None)
                        if c is not None and (best is None or np.hypot(*(c-q))<best[0]):best=(np.hypot(*(c-q)),c)
                    if best is not None:w[e]=np.array(best[1],float)
        s.even(NB)
        W=[w for w in W if np.hypot(*(w['a']-w['b']))>.12]
        # 孤零零不到 1.5 米的小挡墙不要，那里让地自己顺过去
        if W:
            gs=[LineString([w['a'],w['b']]) for w in W];tr=sh.STRtree(gs);r=list(range(len(W)))
            def f(i):
                while r[i]!=i:r[i]=r[r[i]];i=r[i]
                return i
            for i,j in tr.query(gs,'dwithin',.25).T:r[f(int(i))]=f(int(j))
            L={}
            for i,g in enumerate(gs):L[f(i)]=L.get(f(i),0)+g.length
            W=[w for i,w in enumerate(W) if L[f(i)]>1.5 or w['kind']!='挡墙' or w['top']-w['foot']>.75]
        s.w=W
        return s
    def even(s,NB=None):
        W=s.w
        if not W:return
        if NB is None:tr=sh.STRtree([LineString([w['a'],w['b']]) for w in W]);NB=[[int(k) for k in tr.query(g,'dwithin',.1) if k!=i] for i,g in enumerate(tr.geometries)]
        for _ in range(4):           # 相接的墙只差一点点高，拉成同高
            for i,w in enumerate(W):
                for j in NB[i]:
                    v=W[j]
                    if 0<abs(v['top']-w['top'])<(.17 if v['kind']==w['kind']=='挡墙' else .10) and min(np.hypot(*(w[e]-v[g])) for e in'ab' for g in'ab')<.05:w['top']=v['top']=max(v['top'],w['top'])
    def solids(s):
        """每一组同高的墙：footprint 多边形、顶、脚、中线"""
        key=lambda q:(round(q[0],2),round(q[1],2));G={}
        for w in s.w:G.setdefault((w['top'],w['T']),[]).append(w)
        out=[]
        for p in s.p:
            c,a=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*(p['half']-.10),p['ang'];g=Polygon(c@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+p['c']);out.append(dict(g=g,top=99.,foot=p['foot'],post=True,lines=[]))
        ends={}
        for w in s.w:
            for e in'ab':ends.setdefault(key(w[e]),[]).append(w)
        for (top,T),L in G.items():
            ls=[]
            for w in L:
                a,b=w['a'].copy(),w['b'].copy();u=(b-a)/np.hypot(*(b-a))
                for e,sg in(('a',-1),('b',1)):   # 跟别的高度在转角碰头：高的一边多伸半个墙厚
                    O=[v for v in ends[key(w[e])] if v['top']<top-1e-6 or (v['top']==top and v['T']!=T)];S=[v for v in ends[key(w[e])] if v is not w and v['top']==top and v['T']==T]
                    if O and not S and any(abs(_cr(u,(v['b']-v['a'])/np.hypot(*(v['b']-v['a']))))>.3 for v in O):
                        if sg<0:a=a-u*T/2
                        else:b=b+u*T/2
                ls.append(LineString([np.round(a,4),np.round(b,4)]))
            lt=sh.STRtree(ls);m=sh.line_merge(sh.union_all(ls)) if len(ls)>1 else ls[0]
            g=sh.union_all([sh.buffer(sh.simplify(l,.01),T/2,cap_style='flat',join_style='mitre',mitre_limit=2.5) for l in sh.get_parts(m)]+[l.buffer(T/2,cap_style='flat') for l in ls])
            for q in sh.get_parts(sh.buffer(sh.buffer(g,.004,join_style='mitre'),-.004,join_style='mitre')):
                if q.geom_type!='Polygon':continue
                q_=Polygon(_clean(sh.get_coordinates(q.exterior)[:-1]),[h_ for h_ in (_clean(sh.get_coordinates(r)[:-1]) for r in q.interiors) if len(h_)>2]);q=q_ if q_.is_valid and not q_.is_empty and q_.area>.8*q.area else q
                k_=lt.query(q,'intersects');ins=[L[k] for k in k_];out.append(dict(g=q,top=top,foot=min(w['foot'] for w in ins),T=T,lines=[ls[k] for k in k_],walls=ins))
        R_=[o for o in out if not o.get('post')]
        for _p in range(3):
            rt=sh.STRtree([o['g'] for o in R_])      # 两道墙中间不到半米的缝填实，归矮的那一道
            for i,o in enumerate(R_):
                for j in rt.query(o['g'],'dwithin',.5):
                    q=R_[j]
                    if j>=i or abs(q['top']-o['top'])>=1.5 or not 1e-3<o['g'].distance(q['g'])<.5:continue
                    u_=sh.union(o['g'],q['g']);f=[t for t in sh.get_parts(_dif(u_.buffer(.26,join_style='mitre').buffer(-.26,join_style='mitre'),u_)) if t.area>1e-4 and t.distance(o['g'])<1e-6 and t.distance(q['g'])<1e-6]
                    if f:
                        lo=o if o['top']<=q['top'] else q;g=sh.union_all([lo['g']]+[t.buffer(.003,join_style='mitre') for t in f]).buffer(.002,join_style='mitre').buffer(-.002,join_style='mitre');g=max(sh.get_parts(g),key=lambda t:t.area)
                        if g.is_valid and g.area>=lo['g'].area:lo['g']=sh.Polygon(g.exterior,[r for r in g.interiors if sh.Polygon(r).area>.02]);lo['foot']=min(o['foot'],q['foot'])
        out.sort(key=lambda o:-o['top'])
        ot=sh.STRtree([o['g'] for o in out]);NH=[sorted(int(k) for k in ot.query(o['g'],'intersects') if k<i) for i,o in enumerate(out)]
        for i,o in enumerate(out):
            hi=[out[k] for k in NH[i]]
            for h in hi:
                if not h.get('post') and _ia(h['g'],o['g'])>.01:h['foot']=min(h['foot'],o['foot'])
            o['cut']=sh.union_all([h['g'] for h in hi]) if hi else Polygon();o['net']=_dif(o['g'],o['cut']) if hi else o['g']
        return [o for o in out if not o.get('post')]
    def rails(s,h=1.0,gap=1.35):
        """护栏：柱子一览、横杆一览。柱子在每个转角只有一根"""
        L=[w for w in s.w if w['rail']];P=[];B=[];pin=[p['c'] for p in s.p]
        full=[(LineString([w['a'],w['b']]),w['top'],w['T']) for w in s.w if not w['rail']]
        gd={};ft=sh.STRtree([f[0] for f in full]) if full else None;pt=cKDTree(pin) if pin else None
        def node(q,z):
            k=(int(q[0]//.5),int(q[1]//.5))
            for x in(-1,0,1):
                for y in(-1,0,1):
                    for p in gd.get((k[0]+x,k[1]+y),()):
                        if np.hypot(*(p[0]-q))<.16:p[1]=max(p[1],z);return p[0]
            p=[q.copy(),z];P.append(p);gd.setdefault(k,[]).append(p);return p[0]
        for w in L:
            a,b=w['a'],w['b'];l=np.hypot(*(b-a));u=(b-a)/l;t0,t1=0.,l;en=[None,None]
            for e,sg in((a,1),(b,-1)):
                hide=0;pin_=pt is not None and pt.query(e)[0]<.1;fk=next((int(k) for k in ft.query(Point(e),'dwithin',.12) if full[k][1]>w['top']+.3),None) if ft else None
                if pin_:hide=.23
                elif fk is not None:       # 护栏顶到更高的墙面为止，不留缝
                    g_=sh.get_coordinates(full[fk][0]);v=(g_[1]-g_[0])/max(np.hypot(*(g_[1]-g_[0])),1e-6);hide=full[fk][2]/2+.001 if abs(_cr(u,v))>.3 else .001
                if hide:
                    if sg>0:t0=hide-.02
                    else:t1=l-hide+.02
                else:en[sg<0]=node(e,w['top'])
            n=max(1,int(round(l/gap)))
            for k in range(1,n):node(a+u*l*k/n,w['top'])
            if t1-t0>.1:B.append((a+u*t0 if en[0] is None else en[0],a+u*t1 if en[1] is None else en[1],w['top'],h))
        return P,B
    def check(s,sol):
        """没接上的墙头、断在半空的横杆"""
        bad=[];P,B=s.rails();gs=[o['g'] for o in sol]
        if not gs:return bad
        t=sh.STRtree(gs)
        for i,o in enumerate(sol):
            for j in t.query(o['g'],'dwithin',.5):
                q=sol[j];d=o['g'].distance(q['g'])
                if j<i and 1e-3<d and abs(q['top']-o['top'])<1.5 and (d<.15 or o['g'].buffer(.42).intersection(q['g']).area>.45):bad.append(('窄缝',round(float(d),2),np.round(sh.get_coordinates(sh.shortest_line(o['g'],q['g']))[0],1).tolist()))
        pk=cKDTree([p[0] for p in P]) if P else None;gk=cKDTree([p['c'] for p in s.p]) if s.p else None
        for a,b,z,h in B:
            for e in(a,b):
                if not(pk and pk.query(e)[0]<.05) and not(gk and gk.query(e)[0]<.3) and not any(sol[k]['top']>z+.3 for k in t.query(Point(e),'dwithin',.15)):bad.append(('横杆悬空',np.round(e,1).tolist()))
        return bad
def _clean(c,t=.05):         # 去掉差不多在一条直线上的点，起点也算
    c=list(c);i=0;k=0
    while len(c)>3 and k<len(c):
        a,b,e=c[i-1],c[i],c[(i+1)%len(c)];L=np.hypot(*(e-a));d=abs(_cr(e-a,b-a))/L if L>1e-6 else 0
        if d<t or np.hypot(*(b-a))<.03:c.pop(i);k=0;i%=len(c)
        else:i=(i+1)%len(c);k+=1
    return np.array(c)
def _inset(c,d):
    n=len(c);o=[]
    for i in range(n):
        a,b,e=c[i-1],c[i],c[(i+1)%n];u=(b-a)/np.hypot(*(b-a));v=(e-b)/np.hypot(*(e-b));n1=np.array([-u[1],u[0]]);n2=np.array([-v[1],v[0]]);m=n1+n2;k=m@n1;o.append(b+m/max(k,.35)*d)
    return np.array(o)
def prism(add,g,z0,z1,col,b=.02,kind='stone'):
    """多边形竖着拉起来，上下边倒一圈小角"""
    for q in sh.get_parts(g):
        if q.geom_type!='Polygon' or q.area<.0015:continue
        q=sh.simplify(sh.orient_polygons(q),.004);c=sh.get_coordinates(q.exterior)[:-1]
        k=np.hypot(*(c-np.roll(c,1,0)).T)>.008;c=c[k];n=len(c)
        if n<3:continue
        mn=min(np.hypot(*(c-np.roll(c,1,0)).T));b_=min(b,(z1-z0)*.3,mn*.3);i_=_inset(c,b_);pi_=Polygon(i_)
        if not(pi_.is_valid and pi_.area>.3*q.area and q.contains(pi_.representative_point())):i_=c.copy();b_=.002       # 太尖的小块不倒角，顶面照样封上
        R_=[(c,z0),(c,z1-b_),(i_,z1)];V=np.concatenate([np.c_[r,np.full(n,z)] for r,z in R_]);F=[(r*n+i,r*n+(i+1)%n,(r+1)*n+(i+1)%n,(r+1)*n+i) for r in range(2) for i in range(n)]
        F.append(tuple(2*n+i for i in range(n)))
        s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[c,c[:1]],axis=0).T))][:n];U=np.concatenate([np.c_[s+c[0,0],np.full(n,z)] for r,z in R_]);add(kind,V,F,U,col)
def build(add,tone,R,net,cols,core,cope,lay=(.50,.95),gap=.016):
    sol=net.solids()
    for o in sol:
        T=o['T'];top,foot=o['top'],o['foot'];g=sh.orient_polygons(o['g']);cut=o['cut'];cb=cut.buffer(.012) if not cut.is_empty else None
        prism(add,o['net'].buffer(-.045,join_style='mitre'),foot,top-.01,core,.0)
        zs=[top]
        while zs[-1]-foot>CH*1.45:zs.append(zs[-1]-CH)
        zs.append(foot)
        for ring in [g.exterior,*g.interiors]:
            c=_clean(sh.get_coordinates(ring)[:-1]);n=len(c)
            if n<3:continue
            d=np.roll(c,-1,0)-c;l=np.hypot(*d.T);u=d/l[:,None];nn=np.c_[u[:,1],-u[:,0]];cv=np.array([_cr(u[i-1],u[i]) for i in range(n)])
            for k in range(len(zs)-1):
                z1,z0=zs[k],zs[k+1];res=np.zeros((n,2))
                for i in range(n):           # 转角石：一整块包住两面，一层长、一层短
                    if cv[i]<.2 or (cb is not None and cb.contains(Point(c[i]))):continue
                    la,lb=((.46,.26) if (k+i)%2 else (.26,.46));la=min(la,l[i-1]/2-.004) if l[i-1]<la*2.3 else la;lb=min(lb,l[i]/2-.004) if l[i]<lb*2.3 else lb
                    A=-u[i-1];B=u[i];e=.11;ia,ib=-nn[i-1],-nn[i];m=ia+ib;X=c[i]+m/max(m@ia,.35)*e
                    if min(la,lb)>.13:
                        q=Polygon([c[i],c[i]+B*(lb-gap/2),c[i]+B*(lb-gap/2)+ib*e,X,c[i]+A*(la-gap/2)+ia*e,c[i]+A*(la-gap/2)])
                        q=q if q.is_valid else Polygon([c[i],c[i]+B*(lb-gap/2),c[i]+A*(la-gap/2)])
                        q=q.difference(cb) if cb is not None else q
                        prism(add,q,z0+gap/2,z1-gap/2,tone(cols[int(R.integers(len(cols)))],.03),.022);res[i,0]=lb;res[i-1,1]=la
                for i in range(n):
                    s0,s1=res[i,0],l[i]-res[i,1]
                    if s1-s0<.02:continue
                    L=LineString([c[i]+u[i]*s0,c[i]+u[i]*s1]);L=L.difference(cb) if cb is not None else L
                    for p in sh.get_parts(L):
                        if p.is_empty or p.length<.03:continue
                        x0,x1=sorted((np.array(t)-c[i])@u[i] for t in(p.coords[0],p.coords[-1]));m=max(1,int(round((x1-x0)/.72)));w_=R.uniform(.78,1.22,m);w_=np.r_[0,np.cumsum(w_/w_.sum())]*(x1-x0)+x0
                        if k%2 and m>1:w_[1:-1]+=(x1-x0)/m*.38*(1 if m<3 else 1);w_=np.sort(np.clip(w_,x0,x1))
                        for a,b in zip(w_,w_[1:]):
                            if b-a<.04:continue
                            a_,b_=a+gap/2,b-gap/2;j=R.uniform(-.004,.004);q=np.array([c[i]+u[i]*a_+nn[i]*j,c[i]+u[i]*b_+nn[i]*j,c[i]+u[i]*b_-nn[i]*.11,c[i]+u[i]*a_-nn[i]*.11]);prism(add,Polygon(q),z0+gap/2,z1-gap/2,tone(cols[int(R.integers(len(cols)))],.03),.022)
        # 压顶：转角一整块，其余一块一块
        if cope is None:continue
        C=sh.buffer(o['g'],.05,join_style='mitre',mitre_limit=2.5);C=C.difference(cut.buffer(.002)) if not cut.is_empty else C
        nd={}
        for l_ in o['lines']:
            a,b=sh.get_coordinates(l_)
            for p,q in((a,b),(b,a)):nd.setdefault((round(p[0],2),round(p[1],2)),[]).append((p,(q-p)/np.hypot(*(q-p)),np.hypot(*(q-p))))
        cor=[]
        for v in nd.values():
            if len(v)>=2 and any(abs(_cr(v[0][1],t[1]))>.12 for t in v[1:]):
                q=sh.union_all([LineString([p,p+d_*min(.44,L_/2)]) for p,d_,L_ in v]);q=sh.line_merge(q) if q.geom_type!='LineString' else q;cor.append(sh.buffer(q,T/2+.05,cap_style='flat',join_style='mitre',mitre_limit=2.5))
        used=sh.union_all(cor) if cor else Polygon()
        for q in cor:prism(add,q.intersection(C).buffer(-.004,join_style='mitre'),top,top+.11,tone(cope,.025),.02)
        for l_ in o['lines']:
            a,b=sh.get_coordinates(l_);L_=np.hypot(*(b-a));u_=(b-a)/L_;n_=np.array([-u_[1],u_[0]]);h=T/2+.05;s0=-.05;s1=L_+.05
            bd=Polygon([a+u_*s0-n_*h,a+u_*s1-n_*h,a+u_*s1+n_*h,a+u_*s0+n_*h]).intersection(C).difference(used)
            for q in sh.get_parts(bd):
                if q.geom_type!='Polygon' or q.area<.004:continue
                t=(sh.get_coordinates(q)-a)@u_;x0,x1=t.min(),t.max();m=max(1,int(round((x1-x0)/.78)));e=np.linspace(x0,x1,m+1);e[1:-1]+=R.uniform(-.07,.07,m-1)
                for x,y in zip(e,e[1:]):
                    r=Polygon([a+u_*x-n_*.6,a+u_*y-n_*.6,a+u_*y+n_*.6,a+u_*x+n_*.6]).intersection(q);prism(add,r.buffer(-.004,join_style='mitre'),top,top+.11,tone(cope,.025),.02)
            used=used.union(bd)
    return sol
