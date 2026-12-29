"""Straight fences, even pavements and square retaining walls. Metres, east/south/up.
Call order: every height fit -> streets(t) -> pads(t, rows) -> bake -> walls(t) and flush(t) while the yards archive is open."""
import json
from math import ceil, hypot
import numpy as np, shapely as sh
from scipy.ndimage import gaussian_filter
from scipy.optimize import linprog
from mesh import Frame, shade, collision
import streets as st

# ---------- 1. streets: inside carriageway + pavement only the street's own height counts ----------
def streets(t):
    rows=[(np.asarray(p['线形'],float),p['宽']/2+p['人行道宽']) for p in json.loads((t._dir/'道路高度.json').read_bytes())['道路']
          if len(p['线形'])>1 and p['种类'] in ('main','street','lane','rural')]
    want=np.full(t._size,np.nan,np.float32);near=np.full(t._size,1e3,np.float32)
    for r in sorted({r for _,r in rows},reverse=True):              # the wider street wins where two overlap
        got=t._profiles([q for q in rows if q[1]==r])
        if got is None:continue
        z,m=got;take=(m<3.2)&((m<.6)&(near>.6)|(near>=1e3)|(near>.6)&(m<near))
        want[take]=z[take];near[take]=m[take]
    ok=near<3.2;w=ok.astype(np.float32);f=np.where(ok,want,0.)
    even=gaussian_filter(f,1.6)/np.maximum(gaussian_filter(w,1.6),1e-3)       # rounds the change of grade, never mixes in the hillside
    ok&=abs(t._road-even)<3.                                        # leave decks and tunnels alone
    k=np.where(ok,t._fade(near,1.4,3.2),0.)
    t._road+=(even-t._road)*k
    paved=t._mask((g,1) for p,g in t.paves)>0;walk=t._mask((g,1) for p,g in t.paves if p['material']=='人行道石板')>0
    house=t._mask((g,1) for p,g in t._rows('房子'))>0
    on=paved&(k>.5);t._surface[on]=t._road[on]+.12*walk[on]
    # the land beside it: 11 cm below the paving for one metre, then back to what it was
    from scipy.ndimage import distance_transform_edt as edt
    d=edt(~paved);s=t._fade(d,1.,3.1)*(near<3.2)*ok*~house
    t._bed+=(t._road-.11-t._bed)*s
    off=~paved&(s>0);t._surface[off]=t._bed[off]
    return int(on.sum())

# ---------- 2. parking places: exact polygons on top of the one metre ground ----------
SHED=False                                                      # stone shelters in the slope: rejected 29 Dec
class Pads:
    def __init__(s,t,rows,skip):
        s.t=t;s.items=[];s.near={};s.paved=sh.STRtree([g for p,g in t.paves])
        for p in rows:
            g=sh.Polygon(p['平台']).buffer(0)
            if any(g.distance(sh.Point(a))<16 for a in skip):continue
            cx,cy=p['中心'];h,e,d=p['高'],p['斜向东'],p['斜向南']
            pl=lambda x,y,cx=cx,cy=cy,h=h,e=e,d=d:h+(np.asarray(x)-cx)*e+(np.asarray(y)-cy)*d
            r=sh.Polygon(p['斜坡']).buffer(0) if p.get('斜坡') else sh.Polygon()
            s.items.append((g,pl,r.difference(g)))
        s.tree=sh.STRtree([g.union(r) for g,_,r in s.items]);s.z0=t.z;s.rails=[]
        s.few=[p['几辆']<3 for p in rows if not any(sh.Polygon(p['平台']).buffer(0).distance(sh.Point(a))<16 for a in skip)]
        s.house=sh.STRtree([g.buffer(0) for p,g in t._rows('房子')]);s.shed=[];s.slope()
        s.raw=t._bed.copy()
        for i,(g,pl,r) in enumerate(s.items):
            for q,fn in ((g,pl),(r,lambda x,y,i=i:s.ramp(i,x,y))):
                if q.is_empty:continue
                a,b,c,d=q.buffer(1.5).bounds;x0,y0=t.bounds[:2]
                ya,yb=max(int(b-y0),0),int(d-y0)+2;xa,xb=max(int(a-x0),0),int(c-x0)+2
                Y,X=np.mgrid[ya:yb,xa:xb];Y=Y[:t._size[0]-ya,:t._size[1]-xa];X=X[:t._size[0]-ya,:t._size[1]-xa]
                P=sh.points(X+x0,Y+y0);dist=sh.distance(q,P);hz=fn((X+x0).ravel(),(Y+y0).ravel()).reshape(X.shape)-.07
                B=t._bed[Y,X];S=t._surface[Y,X];ground=S==B
                n=np.where(dist<=0,hz,np.where(dist<1.42,np.minimum(B,hz),B))
                t._bed[Y,X]=n;t._surface[Y,X]=np.where(ground,n,S)
        t.z=s.z
    def slope(s):
        '''the hillside is cut back to 1:1.5 behind every place, so that no wall is higher than 1.5 m; deeper ones become a shelter in the slope'''
        t=s.t;x0,y0=t.bounds[:2];keep=t._mask((g,1) for p,g in t.paves)>0
        home=t._mask((g.buffer(-1.5),1) for p,g in t._rows('房子') if not g.buffer(-1.5).is_empty)>0;keep|=home       # one metre inside the wall may go down, the stone base hides it
        keep|=t._mask((g.buffer(1.),1) for p,g in t.plots if p['kind'] in ('walk','pkwalk','plaza','step','platform','court'))>0
        path=[sh.LineString([q[:2] for q in r['线形']]).buffer(r['宽']/2+.6) for r in json.loads((t._dir/'道路高度.json').read_bytes())['道路'] if len(r['线形'])>1]
        keep|=t._mask((g,1) for g in path)>0
        lines=[(r['宽'],np.array(r['线形'])) for r in json.loads((t._dir/'道路高度.json').read_bytes())['道路'] if len(r['线形'])>1 and r['种类'] in ('path','steps','trail')]
        ways=sh.STRtree([sh.LineString(q[:,:2]) for _,q in lines])
        for i,(g,pl,r) in enumerate(s.items):
            u=g.union(r);a,b,c,d=u.buffer(12).bounds
            ya,yb=max(int(b-y0),0),min(int(d-y0)+2,t._size[0]);xa,xb=max(int(a-x0),0),min(int(c-x0)+2,t._size[1])
            if yb-ya<2 or xb-xa<2:s.shed.append(False);continue
            Y,X=np.mgrid[ya:yb,xa:xb];P=sh.points(X+x0,Y+y0);dist=sh.distance(u,P);hz=pl(X+x0,Y+y0);B=t._bed[Y,X]
            m=(dist>0)&(dist<1.6);cut=float((B-hz)[m].max()) if m.any() else 0.
            box=g.minimum_rotated_rectangle;e=[hypot(*(np.subtract(*q))) for q in zip(box.exterior.coords,list(box.exterior.coords)[1:])]
            near=len(s.house.query(g,predicate='dwithin',distance=1.1))
            shed=SHED and s.few[i] and cut>2.2 and not near and 2.3<min(e)<7.5 and max(e)<8 and g.area/box.area>.93
            s.shed.append(bool(shed));top=np.median(hz)+2.72 if shed else hz+1.5
            if cut<1.5:continue
            G=top+np.maximum(dist-.6,0)/1.5+np.maximum(dist-5,0)
            for j in ways.query(u,predicate='dwithin',distance=9):                      # beside a path too: 1:1.5 from its edge
                w_,q=lines[j];l=sh.LineString(q[:,:2]);S=np.r_[0,np.cumsum(np.hypot(*np.diff(q[:,:2],axis=0).T))]
                G=np.minimum(G,np.interp(sh.line_locate_point(l,P),S,q[:,2])+.1+np.maximum(sh.distance(l,P)-w_/2-.4,0)/1.5)
            n=np.where((dist<12)&~keep[Y,X],np.minimum(B,G),B)
            S=t._surface[Y,X];t._bed[Y,X]=n;t._surface[Y,X]=np.where(S==B,n,S)
    def ramp(s,i,x,y):
        g,pl,r=s.items[i];x=np.atleast_1d(np.asarray(x,float));y=np.atleast_1d(np.asarray(y,float));P=sh.points(x,y)
        a=sh.get_coordinates(sh.get_point(sh.shortest_line(P,g),1));da=np.hypot(a[:,0]-x,a[:,1]-y)
        if i not in s.near:
            box=g.union(r).buffer(6);q=[v for v in s.paved.query(box)];s.near[i]=sh.union_all([s.paved.geometries[v] for v in q]).intersection(box) if q else sh.Polygon()
        far=max(sh.distance(g,sh.points(sh.get_coordinates(r))).max(),.3)
        dp=sh.distance(s.near[i],P) if not s.near[i].is_empty else np.maximum(far-da,0)
        k=da/np.maximum(da+dp,.05);top=pl(a[:,0],a[:,1])
        return top*(1-k)+np.clip(s.t.road(x,y)+.04,top-1.5,top+1.5)*k
    def at(s,x,y):
        """height of the level place under the points, nan elsewhere"""
        x=np.atleast_1d(np.asarray(x,float));y=np.atleast_1d(np.asarray(y,float));o=np.full(len(x),np.nan)
        for j,i in zip(*s.tree.query(sh.points(x,y),predicate='intersects')):
            g,pl,r=s.items[i];o[j]=pl(x[j],y[j]) if g.covers(sh.Point(x[j],y[j])) else s.ramp(i,x[j],y[j])[0]
        return o
    def z(s,x,y):
        v=s.z0(x,y)
        if np.isscalar(x) and np.isscalar(y):
            h=s.at(x,y)[0];return v if np.isnan(h) else float(h)
        h=s.at(np.ravel(x),np.ravel(y)).reshape(np.shape(x));return np.where(np.isnan(h),v,h)

def _raw(P,x,y):
    f=P.t;return f._sample(P.raw,np.atleast_1d(np.asarray(x,float)),np.atleast_1d(np.asarray(y,float)))

def _over(S,s,gr,posts,ring,gap=.5):
    """straight lines between corners that stay above the ground; an extra break only where the gap would pass `gap`"""
    nodes=S.copy()
    for _ in range(60):
        B=_base(s,gr,nodes,ring);q=np.interp(s,nodes,B)-gr;i=int(q.argmax());free=[v for v in posts if abs(nodes-v).min()>1.5]
        if q[i]<gap or not free:return nodes,B
        nodes=np.sort(np.r_[nodes,min(free,key=lambda v:abs(v-s[i]))])
    return nodes,_base(s,gr,nodes,ring)

def _offset(c,o):
    """closed ring moved outwards with square corners (c counter-clockwise, last = first)"""
    d=np.diff(c,axis=0);d/=np.hypot(*d.T)[:,None];n=np.column_stack([d[:,1],-d[:,0]]);m=np.roll(n,1,0);k=1+(n*m).sum(1)
    v=(n+m)/np.maximum(k,.35)[:,None];p=c[:-1]+v*o;return np.vstack([p,p[:1]])

def walls(t,P,D):
    """retaining walls round every level place: one straight coping per side, ground filled up behind, rail over one metre"""
    paved=sh.union_all([g for p,g in t.paves]);sh.prepare(paved)
    house=sh.union_all([g for p,g in t._rows('房子')]);sh.prepare(house);hb=house.buffer(.35);sh.prepare(hb)
    drives=sh.union_all([g for p,g in t.plots if p['kind'].startswith('dv')]) if len(t.plots) else sh.Polygon()
    hard=sh.union_all([g.buffer(0) for p,g in t.plots if p['kind'].startswith('dv') or p['kind'] in ('plaza','walk','pkwalk','parking','court','step','deck','platform','water')])
    snow=D.name in SNOW;earth='eef2f7' if snow else '9aa56b';stone=('a9a59e','b2ada5','a19d96')
    f=Frame(key='Stone');n=dict(walls=0);TH=.28
    # places that touch share one wall round the outside
    groups=[]
    sheds=sh.union_all([g.buffer(.34,join_style=2) for (g,_,r),k in zip(P.items,P.shed) if k]);sh.prepare(sheds)
    if P.home:sheds=sheds.union(P.home[0]);sh.prepare(sheds)
    U=sh.union_all([(sh.Polygon() if P.home and P.home[0].intersects(g) else r if k else g.union(r)).buffer(.45,join_style=2) for (g,_,r),k in zip(P.items,P.shed)]).buffer(-.45,join_style=2)
    if not sheds.is_empty:U=U.difference(sheds)
    for i,(g,pl,r) in enumerate(P.items):
        for q,fn in ((g,pl),(r,lambda x,y,i=i:P.ramp(i,x,y))):
            if q is g and any(a.contains(g.centroid) for a in P.share):continue
            q=q.difference(paved).difference(hard.intersection(q.buffer(1)))
            tri=st._triangles(q,1.4) if not q.is_empty else ()
            if len(tri):
                v=st._xyz(tri,fn);v[:,:,2]+=.012;st._geometry('SandRoad' if snow else 'Paving',v,earth if snow else 'c8b393',True)
    for poly in sh.get_parts(sh.orient_polygons(U.simplify(.15))):
        if poly.geom_type!='Polygon' or poly.area<2:continue
        c=np.array(poly.exterior.coords);d=np.hypot(*np.diff(c,axis=0).T);keep=np.r_[True,d[:-1]>.3,True];c=c[keep]
        if len(c)<4:continue
        seg=np.hypot(*np.diff(c,axis=0).T);S=np.r_[0,np.cumsum(seg)];posts=np.unique(np.r_[S,np.concatenate([S[i]+L*np.arange(1,max(1,round(L/2.))+1)/max(1,round(L/2.)) for i,L in enumerate(seg)])])
        s=np.unique(np.r_[np.arange(0,S[-1],.25),posts]);k=np.clip(np.searchsorted(S,s,'right')-1,0,len(seg)-1);d=np.diff(c,axis=0)/seg[:,None];nr=np.column_stack([d[:,1],-d[:,0]])
        XY=lambda v:np.column_stack([np.interp(v,S,c[:,0]),np.interp(v,S,c[:,1])])
        q=XY(s);pad=P.at(*(q-nr[k]*.12).T);ok=~np.isnan(pad)
        if ok.sum()<3:continue
        pad=np.interp(s,s[ok],pad[ok]);raw=_raw(P,*(q+nr[k]*.6).T)
        out=sh.points(q+nr[k]*.4);open_=sh.contains(paved,out)|sh.contains(drives,out)|(sh.distance(sheds,out)<.05 if not sheds.is_empty else False);inh=sh.contains(hb,out)
        want=np.where(open_|inh,pad,np.minimum(np.maximum(raw,pad),pad+1.6))
        # every side is divided into two to three level panels, the top steps down with the hillside like brickwork
        H=np.zeros(len(s));cuts=[]
        for i,L in enumerate(seg):
            kk=max(1,min(4,round(L/2.)));e=S[i]+L*np.arange(kk+1)/kk;tops=[]
            for a,b in zip(e,e[1:]):tops.append(float(want[(s>=a-1e-6)&(s<=b+1e-6)&~open_].max(initial=-1e9)))
            for j in range(1,kk):
                if abs(tops[j]-tops[j-1])<.28:tops[j]=max(tops[j],tops[j-1])
            for j in range(kk-2,-1,-1):
                if abs(tops[j]-tops[j+1])<.28:tops[j]=max(tops[j],tops[j+1])
            cuts+=[(a,b,z) for a,b,z in zip(e,e[1:],tops)]
        for a,b,z in cuts:H[(s>=a-1e-6)&(s<=b+1e-6)]=z
        H=np.where(H<-1e8,pad,H);posts=np.r_[[a for a,*_ in cuts],cuts[-1][1]];level=[z for *_,z in cuts]
        O=_offset(c,TH);I=_offset(c,-.0);far=_offset(c,TH+.04);W=lambda R,v:np.array([np.interp(v,S,R[:,0]),np.interp(v,S,R[:,1])]).T
        run=[]
        def done():
            if len(run)>1:P.rails.append((np.array([a for a,_ in run]),np.array([z for _,z in run])))
            run.clear()
        for (a,b),top in zip(zip(posts,posts[1:]),level):
            m=(s>=a-1e-6)&(s<=b+1e-6)
            if open_[m].mean()>.4 or inh[m].mean()>.6 or b-a<.05:done();continue
            free=s[m&~open_]
            if len(free)<2:done();continue
            a,b=max(a,free[0]),min(b,free[-1])
            if b-a<.2:done();continue
            up=float((top-pad)[m].max());down=float((pad-raw)[m].max())
            if top<-1e8 or up<.22 and down<.4:done();continue
            za=zb=top;base=float(min(raw[m].min(),pad[m].min()))-.35
            i0,i1=W(I,[a,b]);o0,o1=W(O,[a,b]);col=stone[n['walls']%3]
            lo=[(*v,base) for v in (i0,i1,o1,o0)];hi=[(*i0,za),(*i1,zb),(*o1,zb),(*o0,za)]
            for j in range(4):f.q(lo[j-1],lo[j],hi[j],hi[j-1],col,True)
            e=_offset(c,-.05);g_=_offset(c,TH+.05);e0,e1=W(e,[a,b]);g0,g1=W(g_,[a,b]);A=[(*e0,za),(*e1,zb),(*g1,zb),(*g0,za)];T=[(x,y,z+.1) for x,y,z in A]
            f.q(*T,'f3f6fa' if snow else 'd6d2ca',True)
            for j in range(4):f.q(A[j-1],A[j],T[j],T[j-1],'ccd6df' if snow else 'cbc6bc')
            n['walls']+=1
            if max(up,down)>1.:
                mid=_offset(c,TH/2);
                if run and abs(run[-1][1]-za-.1)>.02:done()
                if not run:run.append((W(mid,[a])[0],za+.1))
                run.append((W(mid,[b])[0],zb+.1))
            else:done()
        done()
        # ground behind: from the coping back to the hillside over two metres, in one piece round the corners
        ring=poly.buffer(3.2,join_style=2).difference(poly.buffer(TH-.02,join_style=2)).difference(paved.intersection(poly.buffer(4))).difference(U).difference(sheds).difference(P.stairs if P.stairs is not None else sh.Polygon()).difference(house.intersection(poly.buffer(4))).difference(hard.intersection(poly.buffer(4)))
        tri=st._triangles(ring,.4) if not ring.is_empty else ()
        if len(tri):
            axis=sh.LineString(c)
            def fill(x,y):
                p=sh.points(x,y);v=sh.line_locate_point(axis,p);w=np.clip((sh.distance(axis,p)-TH)/2.2,0,1);w=w*w*(3-2*w);r=_raw(P,x,y)
                wall=np.where(np.interp(v,s,raw)>np.interp(v,s,pad)+.1,np.minimum(np.interp(v,s,H),r+1.),r)
                return np.maximum(wall*(1-w)+r*w,t.ground(x,y))+.05
            v=st._xyz(tri,fill);mid=v.mean(1);keep=np.interp(sh.line_locate_point(axis,sh.points(mid[:,:2])),s,raw-pad)>-.12
            st._geometry('SandRoad' if snow else 'Paving',v[keep],earth,True)
    n['sheds']=shelters(t,P,D,paved,house,hard);n['rails']=len(P.rails);return n

def shelters(t,P,D,paved,house,hard):
    '''a roofed parking place set into the slope: stone sides and back, timber front, the roof is level and carries on the hillside'''
    snow=D.name in SNOW;stone='aaa69f';f=Frame(key='Stone');w=Frame(key='Timber');cap=Frame(key='Kerb' if snow else 'Stone');k=0
    for (g,pl,r),yes in zip(P.items,P.shed):
        if not yes or P.home and P.home[0].intersects(g):continue
        k+=1;c=np.array(sh.orient_polygons(g.minimum_rotated_rectangle).exterior.coords)[:-1];m=(c+np.roll(c,-1,0))/2
        i=int(np.argmin(sh.distance(paved if r.is_empty else r,sh.points(m))));c=np.roll(c,-i,0);a,b,b2,a2=c     # a-b = open front
        u=(b-a)/hypot(*(b-a));v=(a2-a)/hypot(*(a2-a));L=hypot(*(b-a));E=hypot(*(a2-a));z=float(pl(*g.centroid.coords[0]));top=z+2.72;T=.3
        Q=lambda p,q:tuple(a+u*p+v*q)
        def box(fr,p0,p1,q0,q1,lo,hi,col,solid=True):
            A=[(*Q(p,q),lo) for p,q in ((p0,q0),(p1,q0),(p1,q1),(p0,q1))];B=[(x,y,hi) for x,y,_ in A];fr.q(*B,col,solid);fr.q(*A[::-1],col)
            for j in range(4):fr.q(A[j-1],A[j],B[j],B[j-1],col,solid)
        for p0,p1,q0,q1 in ((-T,0,0,E+T),(L,L+T,0,E+T),(0,L,E,E+T)):box(f,p0,p1,q0,q1,z-.6,top-.24,stone)
        box(w,-T,L+T,-.32,E+T,top-.24,top-.04,'6d5140')                                   # roof slab of timber boards
        for p in (-.02,L-.18):box(w,p,p+.2,-.04,.16,z-.2,top-.44,'5d4437')               # front posts
        box(w,-T,L+T,-.08,.14,top-.5,top-.24,'5d4437')                                    # beam over the opening
        for p in np.arange(.3,L,.62):box(w,p-.05,p+.05,-.42,-.3,top-.22,top-.08,'5d4437') # beam ends
        o=.05;A=[(*Q(p,q),top-.04) for p,q in ((-T-o,-.38),(L+T+o,-.38),(L+T+o,E+T),(-T-o,E+T))]
        C=[(*Q(p,q),top+.2) for p,q in ((-T+.08,-.24),(L+T-.08,-.24),(L+T-.08,E+T),(-T+.08,E+T))]
        cc='eef3f8' if snow else '9db06a'
        cap.q(*C,cc,True)
        for j in range(4):cap.q(A[j-1],A[j],C[j],C[j-1],'dfe8f0' if snow else '8a9c5c')
        # level rail along the front edge and one metre back on both sides
        rr=np.array([Q(-T+.12,1.3),Q(-T+.12,.02),Q(L/2,.02),Q(L+T-.12,.02),Q(L+T-.12,1.3)]);P.rails.append((rr,np.full(5,top+.1)))
        # ground next to the building, from its walls to the hillside
        body=sh.Polygon([Q(-T,0),Q(L+T,0),Q(L+T,E+T),Q(-T,E+T)])
        ring=body.buffer(2.3,join_style=2).difference(body).difference(sh.Polygon([Q(-4,0),Q(L+4,0),Q(L+4,-4),Q(-4,-4)])).difference(paved.intersection(body.buffer(4)))
        for h in (house,hard):ring=ring.difference(h.intersection(body.buffer(4)))
        for h,_,q in P.items:ring=ring.difference(h.union(q))
        if P.stairs is not None:ring=ring.difference(P.stairs)
        tri=st._triangles(ring,.4) if not ring.is_empty else ()
        if len(tri):
            tv=st._xyz(tri,lambda x,y:np.maximum(_raw(P,x,y),t.ground(x,y))+.05);st._geometry('SandRoad' if snow else 'Paving',tv,'eef2f7' if snow else '9aa56b',True)
    return k

# ---------- stairs between the pavement and a door ----------
def under(t,rows):
    '''the ground goes below the stairs, never through them'''
    x0,y0=t.bounds[:2]
    for r in rows:
        a,b=np.array(r['从']),np.array(r['到']);l=sh.LineString([a[:2],b[:2]]);x1,y1,x2,y2=l.buffer(8).bounds
        Y,X=np.mgrid[int(y1-y0):int(y2-y0)+1,int(x1-x0):int(x2-x0)+1];P=sh.points(X+x0,Y+y0);k=sh.line_locate_point(l,P)/l.length
        h=a[2]+(b[2]-a[2])*k-.75;m=(sh.distance(l,P)<r['宽']/2+1.1)&(k>0);B=t._bed[Y,X];S=t._surface[Y,X];n=np.where(m,np.minimum(B,h),B)
        dd=sh.distance(l,P);side=h+.75+np.maximum(dd-r['宽']/2-.9,0)/1.3                 # the bank beside the stairs leans back 1:1.3
        free=(dd<8)&~(t._mask((g,1) for p,g in t.paves)[Y,X]>0)&~(t._mask((g.buffer(-1.2),1) for p,g in t._rows('房子') if not g.buffer(-1.2).is_empty)[Y,X]>0)&~(t._mask((g.buffer(1.5),1) for p,g in t._rows('房子') if g.distance(l)>3)[Y,X]>0)
        n=np.where(free&~m,np.minimum(n,side),n)
        t._bed[Y,X]=n;t._surface[Y,X]=np.where(S==B,n,S)

def stairs(t,P,D,rows):
    '''rows: from [x,y,z] to [x,y,z], width; flights of at most 15 risers with a 1.2 m landing between, low stone cheeks, rail on both sides'''
    snow=D.name in SNOW;f=Frame(key='Paving');s_=Frame(key='Stone')
    for r in rows:
        a,b=np.array(r['从']),np.array(r['到']);L=hypot(*(b-a)[:2]);u=(b-a)[:2]/L;v=np.array([-u[1],u[0]]);W=r['宽']/2;n=ceil((b-a)[2]/.17);rise=(b-a)[2]/n
        fl=ceil(n/15);tread=(L-1.2*(fl-1))/(n-1);d=0.;z=a[2];per=ceil(n/fl);A2=a[:2];pts=[(0.,z)];print('楼梯',n,'级 踏面',round(tread,3))
        def box(fr,d0,d1,p0,p1,lo,hi,c,solid=True):
            Z=[(*(A2+u*x+v*y),lo) for x,y in ((d0,p0),(d1,p0),(d1,p1),(d0,p1))];B=[(x,y,hi) for x,y,_ in Z];fr.q(*B,c,solid)
            for j in range(4):fr.q(Z[j-1],Z[j],B[j],B[j-1],c,solid)
        for i in range(1,n+1):
            z+=rise;land=i%per==0 and i<n;e=d+(1.2 if land else tread if i<n else r.get('平台',1.2))
            box(f,d,e+.03,-W,W,z-.6,z,('c6cacc','d2d7d8','d9dbdc')[i%3] if snow else ('c8bdab','d7cdb8')[i%2])
            if land or i==n:pts+=[(d,z),(e,z)]
            d=e
        # cheeks follow the flights, level beside landings
        end=pts[-2][0];q=np.array(r['门'])-A2 if r.get('门') else None;door=0 if q is None else (1 if q@v>0 else -1)      # the side towards the door stays open on the top landing
        for side in (-1,1):
            pts_=pts[:-1] if side==door else pts
            o0,o1=side*W,side*(W+.22)
            for (d0,z0),(d1,z1) in zip(pts_,pts_[1:]):
                if d1-d0<.05:continue
                Z=lambda x,y,h:(*(A2+u*x+v*y),h);h=.2;lo=min(float(np.min(t.ground(*(A2[:,None]+u[:,None]*np.linspace(d0,d1,7)+v[:,None]*(side*(W+.3)))))),z0)-.7
                B=[Z(d0,o0,lo),Z(d1,o0,lo),Z(d1,o1,lo),Z(d0,o1,lo)];C=[Z(d0,o0,z0+h),Z(d1,o0,z1+h),Z(d1,o1,z1+h),Z(d0,o1,z0+h)]
                s_.q(*C,'dfe4e8' if snow else 'cbc6bc',True)
                for j in range(4):s_.q(B[j-1],B[j],C[j],C[j-1],'aaa69f',True)
            q=np.array([A2+u*x+v*side*(W+.11) for x,_ in pts_]);hh=[h+.2 for _,h in pts_]
            if side==-door:q=np.vstack([q,A2+u*(pts[-1][0]-.06)+v*side*(W+.11),A2+u*(pts[-1][0]-.06)-v*side*W]);hh+=[hh[-1]]*2
            P.rails.append((q,np.array(hh)))

# ---------- 3. fences: one straight top between two corners, posts upright ----------
RUNS=[]
SNOW=('雪山村庄','雪笠村','雪口驿')
def boundary(coords,p,z,rng):
    if p['kind']=='fence':RUNS.append((list(coords),p,rng))
    else:_old(coords,p,z,rng)

def _corners(c,tol=.35,turn=.2):
    """drop survey jogs shorter than a panel, keep real corners"""
    c=np.array(sh.LineString(c).simplify(.06).coords)[:,:2]
    ring=len(c)>3 and hypot(*(c[0]-c[-1]))<.02
    while len(c)>2:
        d=np.hypot(*np.diff(c,axis=0).T);k=int(d.argmin())
        if d[k]>=.7:break
        if k==0:c=np.delete(c,1,0)
        elif k==len(d)-1:c=np.delete(c,-2,0)
        else:c=np.vstack([c[:k],(c[k]+c[k+1])/2,c[k+2:]])
    keep=[0]
    for i in range(1,len(c)-1):
        a,b=c[i]-c[keep[-1]],c[i+1]-c[i];ang=abs(np.arctan2(a[0]*b[1]-a[1]*b[0],a@b))
        if ang>turn or len(c)<4 and ang>.08:keep.append(i)
    return c[keep+[len(c)-1]],ring

def _base(s,g,nodes,ring):
    """lowest line, straight between the nodes, that never dips under the ground"""
    N=len(nodes);A=np.zeros((len(s),N));k=np.clip(np.searchsorted(nodes,s,'right')-1,0,N-2);w=(s-nodes[k])/np.maximum(nodes[k+1]-nodes[k],1e-6)
    A[np.arange(len(s)),k]=1-w;A[np.arange(len(s)),k+1]+=w
    E=None if not ring else np.r_[1,np.zeros(N-2),-1][None];r=linprog(A.sum(0),A_ub=-A,b_ub=-(g-.04),A_eq=E,b_eq=None if E is None else [0.],bounds=[(None,None)]*N,method='highs')
    return r.x if r.success else np.interp(nodes,s,g)

def fences(t,P,D):
    from yards import OAK
    snow=D.name in SNOW
    def height(q,nrm):
        x,y=q.T;v=np.asarray(t.z(x,y),float)
        for k in (.55,-.55):                                       # on a retaining wall the fence stands on its top
            e=q+nrm*k;h=P.at(*e.T);on=~np.isnan(h)
            if on.any():v[on]=np.maximum(v[on],np.maximum(h[on]+.1,_raw(P,*q[on].T)))
        return v
    bykey={}
    for c,p,rng in RUNS:bykey.setdefault((p['height'],p['thick']),[]).append((c,rng))
    n=dict(fences=0,posts=0,steps=0);f=Frame(key='Timber');stone=Frame(key='Stone');cap=Frame(key='Stone')
    rows=[]
    for (h,th),items in bykey.items():
        m=sh.line_merge(sh.MultiLineString([[tuple(np.round(q[:2],2)) for q in c] for c,_ in items if len(c)>1]))
        for g in sh.get_parts(m):rows.append((np.array(g.coords),h,th,None))
    maps=sh.STRtree([sh.LineString(r[0]) for r in rows])
    for q,z in P.rails:
        near=np.array([len(maps.query(sh.Point((a+b)/2),predicate='dwithin',distance=.9))>0 for a,b in zip(q,q[1:])])
        cut=np.flatnonzero(np.diff(np.r_[True,near,True].astype(int)));cut=cut.reshape(-1,2)
        for a,b in cut:rows.append((q[a:b+1],1.1,.08,z[a:b+1]))
    n['heights']=[]
    for c,h,th,fixed in rows:
        if sh.LineString(c).length<.7:continue
        if fixed is not None:
            k_=np.r_[True,np.hypot(*np.diff(c,axis=0).T)>.05];c=c[k_];fixed=np.asarray(fixed)[k_]
            if len(c)<2:continue
        c,ring=(c,False) if fixed is not None else _corners(c)
        seg=np.hypot(*np.diff(c,axis=0).T);S=np.r_[0,np.cumsum(seg)];posts=[0.]
        for i,L in enumerate(seg):m=max(1,round(L/2.4));posts+=list(S[i]+L*np.arange(1,m+1)/m)
        posts=(np.unique(np.concatenate([S[i]+L*np.arange(0,max(1,ceil(L/2.2))+1)/max(1,ceil(L/2.2)) for i,L in enumerate(seg)])) if fixed is not None else np.array(posts));posts=posts[np.r_[True,np.diff(posts)>1e-3]];s=np.unique(np.r_[np.arange(0,S[-1],.3),posts])
        XY=lambda v:np.column_stack([np.interp(v,S,c[:,0]),np.interp(v,S,c[:,1])])
        kk=np.clip(np.searchsorted(S,s,'right')-1,0,len(seg)-1);d=np.diff(c,axis=0)/seg[:,None];nr=np.column_stack([-d[:,1],d[:,0]])
        if fixed is not None:gr=np.interp(s,S,fixed);nodes=S;B=np.array(fixed)
        else:
            gr=height(XY(s),nr[kk]);nodes=S.copy()
            for _ in range(60):                                    # break the slope at a post only where the gap would pass 0.55 m
                B=_base(s,gr,nodes,ring);gap=np.interp(s,nodes,B)-gr;q=int(gap.argmax())
                free=[v for v in posts if abs(nodes-v).min()>(1.5 if gap[q]>1.4 else 4.6)]
                if gap[q]<.75 or not free:break
                nodes=np.sort(np.r_[nodes,min(free,key=lambda v:abs(v-s[q]))]);n['steps']+=1
        if len(B)!=len(nodes):B=_base(s,gr,nodes,ring)
        tone=OAK[int(abs(c[0]).sum())%len(OAK)];Z=np.interp(posts,nodes,B);G=np.interp(posts,s,gr);pxy=XY(posts)
        for (x,y),z,g in zip(pxy[:-1] if ring else pxy,Z,G):
            f.b(x,y,(z+h+.03+g-.3)/2,.1,.1,z+h+.03-(g-.3),shade(tone,.83));n['posts']+=1
        for i in range(len(posts)-1):
            a,b=pxy[i],pxy[i+1];za,zb=Z[i],Z[i+1];L=hypot(*(b-a));o=np.array([-(b-a)[1],(b-a)[0]])/L
            for lo,hi,w,cc in ((.3,.42,.022,.9),(.62,.74,.022,.95),(h-.13,h,.04,1.08)):
                A=[(*(a+o*w),za+lo),(*(b+o*w),zb+lo),(*(b-o*w),zb+lo),(*(a-o*w),za+lo)];T=[(x,y,z+hi-lo) for x,y,z in A]
                f.q(*T,shade(tone,cc*1.05))
                for j in range(4):f.q(A[j-1],A[j],T[j],T[j-1],shade(tone,cc))
            if snow:
                e=.05;A=[(*(a+o*e),za+h+.002),(*(b+o*e),zb+h+.002),(*(b-o*e),zb+h+.002),(*(a-o*e),za+h+.002)];T=[(x+(-1 if j in(0,1) else 1)*o[0]*.015,y+(-1 if j in(0,1) else 1)*o[1]*.015,z+.045) for j,(x,y,z) in enumerate(A)]
                cap.q(*T,'f3f6fa')
                for j in range(4):cap.q(A[j-1],A[j],T[j],T[j-1],'d5e0ea')
            k=(s>=posts[i]-1e-6)&(s<=posts[i+1]+1e-6);gg=np.interp(s[k],nodes,B)-gr[k]
            if gg.max()>.2 and fixed is None:                          # low wall under the fence takes up the difference
                w=.11;zl=float(gr[k].min())-.25
                A=[(*(a+o*w),zl),(*(b+o*w),zl),(*(b-o*w),zl),(*(a-o*w),zl)];T=[(*q[:2],z+.02) for q,z in zip(A,(za,zb,zb,za))]
                stone.q(*T,'dfe4e8' if snow else 'c9c3b7',True)
                for j in range(4):stone.q(A[j-1],A[j],T[j],T[j-1],'aaa69f',True)
            collision.append(((*a,za-.1),(*b,zb-.1),(*b,zb+h)));collision.append(((*a,za-.1),(*b,zb+h),(*a,za+h)))
        n['fences']+=1;n['heights'].append([[round(float(v),2) for v in (*XY(np.array([k]))[0],b)] for k,b in zip(nodes,B)])
    RUNS.clear();return n

LV=[]
def _walk(self,x,y):
    '''lowered kerb at drives and crossings: 1 m deep, the rest of the pavement and the yellow strip stay even'''
    LV[:]=[self]
    ids=self.tree.query(np.column_stack([x,y]),k=4,distance_upper_bound=5.)[1];i,j=np.nonzero(ids<len(self.ramps))
    u,v,c,s,w=self.ramps[ids[i,j]].T;side=np.abs(c*(x[i]-u)+s*(y[i]-v))-w
    d=self.edge.query(np.column_stack([x,y]))[0][i];dz=np.full(len(x),.12)
    np.minimum.at(dz,i,.012+.108*np.clip(np.maximum(side/.9,(d-.1)/.9),0,1));return self.topo.road(x,y)+dz

def install(t,D,rows,skip=(),steps=(),home=None,snow=None,share=()):
    global _old
    import reg_yards,yards
    __import__('coast_roads')._Levels.walk=_walk
    _old=yards._boundary;reg_yards._boundary=boundary;reg_yards._snow_cap=lambda *a:None
    print('街面格',streets(t));np.save('/tmp/tidy/road_%s.npy'%D.name,t._road);
    if home:import garage as G;G.ground(t,home)
    P=Pads(t,rows,skip);under(t,steps);P.home=None;P.roads=json.loads((t._dir/'道路高度.json').read_bytes())['道路']
    if home:l=G.L(home);P.home=(G.rect(l,*home['宽从到'],*home['深从到']),);P.both=sh.union_all([P.home[0]]+[G.rect(G.L(q),-len(q['地面'])*q['一格宽']/2-.1,len(q['地面'])*q['一格宽']/2+.1,-1.4,6.2) for q in home.get('车棚',[])]);P.home=(P.both,G.rect(l,*home['宽从到'],*home['深从到']))
    P.share=[]
    if share:
        import pavilion as V;P.share=[V.area(g) for g in share]
        for g in share:
            if g['样式']=='泉':continue
            l=V.L(g);k=len(g['地面'])*g['一格宽']/2;x0,y0=t.bounds[:2];R=V.rect(l,-k-.1,k+.1,-g['前面']+.25,5.8);a_,b_,c_,d_=R.bounds   # soil well under the boards
            Y,X=np.mgrid[int(b_-y0):int(d_-y0)+2,int(a_-x0):int(c_-x0)+2];m=sh.contains(R.buffer(.35),sh.points(X+x0,Y+y0));B=t._bed[Y,X];S_=t._surface[Y,X];n=np.where(m,B-.4,B);t._bed[Y,X]=n;t._surface[Y,X]=np.where(S_==B,n,S_)
        if not home:P.home=(sh.union_all(P.share),sh.union_all(P.share))
    P.stairs=sh.union_all([sh.LineString([r['从'][:2],r['到'][:2]]).buffer(r['宽']/2+.22,cap_style=2) for r in steps]) if steps else None;b=reg_yards.build
    def build(D_,topo):
        r=b(D_,topo);print('墙',walls(t,P,D));stairs(t,P,D,steps);[V.pavilion(t,P,g) for g in share]
        if home:
            G.garage(t,P,home);[G.shelter(t,P,q) for q in home.get('车棚',[])]
        if snow:
            lv=lambda x,y:LV[0].walk(np.atleast_1d(x),np.atleast_1d(y));op=sh.union_all([P.stairs.buffer(.3)]+[g.union(q_).buffer(.7) for g,_,q_ in P.items])
            print('扫雪',G.cleared(t,P,D,lv,snow,op));pv=sh.union_all([g.buffer(0) for p,g in t.paves if g.distance(P.home[1])<9]);sh.prepare(pv)
            print('脚印',G.prints(t,P,lv,t.z,snow))
            0 and G.tracks(t,P,home,lambda x,y:np.where(sh.contains(pv,sh.points(x,y)),lv(x,y),t.z(x,y)))
        q=fences(t,P,D);json.dump(q.pop('heights'),open('/tmp/tidy/fence_%s.json'%D.name,'w'));print('围栏',q);return r
    reg_yards.build=build
    return P
