# rest areas: open mouths through the verge; a stub bulb, a notch, a pointed bend, a road edge against a house wall
import shapely
from shapely.geometry import box
_iso=STRtree([a['g'] for a in AR if a['k']=='pkisle']);_rd=[r for r in RD if not r.get('gone')];_cl=[]
def _put(key,i,g):
    ps=[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>.3];S['m'][key][i:i+1]=ps
def _find(P,d=.5):
    for k,v in S['m'].items():
        for i,u in enumerate(v):
            if u.distance(P)<d: return k,i
n1=0
for a in [a for a in AR if a['k']=='asphalt' and 1000<a['g'].area<2000 and len(_iso.query(a['g'],predicate='contains'))]:
    g=a['g'];mm=[]
    for r in _rd:
        if r['c']=='lane' and abs(r['w']-7.6)<.05 and r['l'].crosses(g.exterior):
            P=r['l'].intersection(g.exterior);P=P if P.geom_type=='Point' else P.geoms[0];h=_find(P,3)
            if not h: print('none',P);continue
            u=S['m'][h[0]][h[1]];ring=g.buffer(3).difference(g.buffer(-.35));m=u.buffer(1.6).intersection(ring).intersection(P.buffer(6.2));m=max(getattr(m,'geoms',[m]),key=lambda q:q.area)
            _put(*h,unary_union([u,m]).buffer(.02).buffer(-.02));mm.append(m);n1+=1;_cl.append(m)
            S['mo']+=[q for q in getattr(shapely.ops.linemerge(m.boundary.intersection(g.buffer(-.2))) if m.boundary.intersection(g.buffer(-.2)).geom_type=='MultiLineString' else m.boundary.intersection(g.buffer(-.2)),'geoms',[m.boundary.intersection(g.buffer(-.2))]) if q.geom_type=='LineString']
    if mm:
        U_=unary_union(mm)
        for b in AR:
            if b['k']=='grass_p' and b['g'].intersects(U_): b['g']=b['g'].difference(U_)
print('mouths',n1)
def _open(x,y,R,r,pw=None):
    P=Point(x,y);h=_find(P,1.5);D=P.buffer(R);u=S['m'][h[0]][h[1]];q=u.difference(u.buffer(-r).buffer(r+.03)).intersection(D);q=unary_union([z for z in getattr(q,'geoms',[q]) if z.area>.35]);nu=u.difference(q);_put(*h,nu)
    if pw:
        keep=nu.buffer(pw)
        S['w'][:]=[z for w in S['w'] for z in (getattr(w.difference(D.difference(keep)),'geoms',[w.difference(D.difference(keep))]) if w.intersects(D) else [w]) if z.area>.2]
        q=q.intersection(keep)
    S['w']+=[z for z in getattr(q,'geoms',[q]) if z.geom_type=='Polygon'];_cl.append(D);print('open',x,y,round(q.area,1))
def _mv(P,q,D,pw=None):
    h=_find(P,1.5);u=S['m'][h[0]][h[1]];q=q.intersection(u);q=unary_union([z for z in getattr(q,'geoms',[q]) if z.geom_type=='Polygon' and z.area>.3]);nu=u.difference(q);_put(*h,nu)
    if pw:
        X=D.difference(nu.buffer(pw))
        S['w'][:]=[z for w in S['w'] for z in (getattr(w.difference(X),'geoms',[w.difference(X)]) if w.intersects(X) else [w]) if z.area>.2];q=q.intersection(nu.buffer(pw))
    S['w']+=[z for z in getattr(q,'geoms',[q]) if z.geom_type=='Polygon'];_cl.append(D);print('mv',P,round(q.area,1))
r_=[r for r in RD if not r.get('gone') and r['c']=='lane' and r['l'].distance(Point(18450,7387.6))<.2 and r['l'].length<9][0]
m_=[r for r in RD if not r.get('gone') and r['c']=='lane' and r is not r_ and r['l'].distance(Point(18455.6,7386.6))<.2]
c_=unary_union([r['l'] for r in m_]).buffer(12).buffer(-9.65);D=Point(18450,7387).buffer(7.5);r_['l']=LineString([(1,1),(2,1)]);r_['gone']=1;r_['br']=[]
_mv(Point(18450,7387.6),D.difference(c_),D,2.0)
i_=[w for w in S['w'] if w.distance(Point(8342,7250))<.5][0];D=Point(8340,7255).buffer(5);k_=[i for i,w in enumerate(S['w']) if w is i_][0];f_=i_.buffer(3).buffer(-3).difference(i_).intersection(D)
for k,v in S['m'].items():
    for j,u in enumerate(v):
        if u.intersects(f_): v[j]=u.difference(f_)
S['w'][k_]=unary_union([i_,f_.buffer(.02)]).buffer(0);_cl.append(D.buffer(1))
h=_find(Point(10143,10566));u=S['m'][h[0]][h[1]];D=Point(10149.5,10565.5).buffer(5);t_=unary_union([z for z in getattr(u.difference(u.buffer(-2.2).buffer(2.22)),'geoms',[]) if z.intersects(Point(10147,10566.3).buffer(1.6))]);n_=u.difference(t_)
E_=Point(10148,10569).buffer(6.5);e_=n_.intersection(E_.buffer(6));e_=e_.buffer(9).buffer(-9).difference(n_).intersection(E_).intersection(box(10142.6,10560,10160,10580));n_=unary_union([n_,e_.buffer(.03)]).buffer(-.6).buffer(.6);_put(*h,n_)
E_=E_.buffer(1.5);o_=n_.buffer(2.1).difference(n_).intersection(E_).intersection(box(10143,10560,10160,10580));S['w'][:]=[z for w in S['w'] for z in (getattr(w.difference(E_.intersection(box(10143,10555,10165,10580)).union(n_)),'geoms',[w.difference(E_.intersection(box(10143,10555,10165,10580)).union(n_))]) if w.intersects(E_) else [w]) if z.geom_type=='Polygon' and z.area>.2]
t2=[i for i,w in enumerate(S['w']) if w.distance(o_)<.05];z_=unary_union([o_.buffer(.03)]+[S['w'][i].buffer(.03) for i in t2]).buffer(-.03);S['w'][:]=[w for i,w in enumerate(S['w']) if i not in t2]+list(getattr(z_,'geoms',[z_]));_cl.append(E_)
for a in AR:
    if a['k']=='walk':
        for X in(Point(18450,7387).buffer(7.5),E_):
            if a['g'].intersects(X): a['g']=a['g'].difference(X)
b=next(b['g'] for b in BL if b['g'].distance(Point(10038,8793))<1.5);h=_find(Point(10031,8792));u=S['m'][h[0]][h[1]];q=u.intersection(LineString([(10036.9,8783.8),(10029.5,8798.9)]).buffer(1.6,cap_style=2));_put(*h,u.difference(q));q=max(getattr(q,'geoms',[q]),key=lambda z:z.area);t2=[i for i,w in enumerate(S['w']) if w.distance(q)<.6 and w.intersects(Point(10032,8791).buffer(9))];q=unary_union([q]+[S['w'][i] for i in t2]).buffer(.6).buffer(-.6).difference(b).difference(unary_union([v for z in S['m'].values() for v in z if v.distance(q)<3]));S['w'][:]=[w for i,w in enumerate(S['w']) if i not in t2]+[z for z in getattr(q,'geoms',[q]) if z.geom_type=='Polygon' and z.area>.3];_cl.append(Point(10032,8791).buffer(9))
D=Point(18452.5,7388).buffer(9);t2=[i for i,w in enumerate(S['w']) if w.intersects(D)];z_=unary_union([S['w'][i] for i in t2]);z_=unary_union([z_,z_.buffer(.45).buffer(-.45).difference(unary_union([v for z in S['m'].values() for v in z if v.intersects(D)])).intersection(D)]).buffer(.03).buffer(-.03);S['w'][:]=[w for i,w in enumerate(S['w']) if i not in t2]+list(getattr(z_,'geoms',[z_]))
U=unary_union(_cl);sh=shapely.prepare(U);M_=[v for z in S['m'].values() for v in z];t_=STRtree(M_);ed=[]
for l in S['ed']+[]:
    if not l.intersects(U): ed.append(l);continue
    near=unary_union([M_[int(j)].boundary for j in t_.query(l,predicate='dwithin',distance=2)]).buffer(.3);z=unary_union([l.difference(U),l.intersection(U).intersection(near)]);ed+=[p for p in getattr(shapely.ops.linemerge(z) if z.geom_type=='MultiLineString' else z,'geoms',[z]) if p.geom_type=='LineString' and p.length>.4]
S['ed'][:]=ed
