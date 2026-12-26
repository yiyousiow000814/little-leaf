# nicks, slivers and lumps on the edges of roads, pavements and paths
import json,math
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
_pp=lambda g,m=.05:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>m]
_ls=lambda g,m=.3:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>m]
def _wig():
    out=[]
    for k,L in [('w',S['w']),('f',S['f'])]+[(m,v) for m,v in S['m'].items()]:
        for g in L:
            if g.area<20: continue
            o=_pp(g.difference(g.buffer(-.45).buffer(.451)),.12);c=_pp(g.buffer(.45).buffer(-.451).difference(g))
            if not o or not c: continue
            T=STRtree(c)
            for u in o:
                i=T.query(u,predicate='dwithin',distance=1.2)
                if len(i): out.append((k,u.centroid.x,u.centroid.y,u.length))
    return out
HB=STRtree([b['g'] for b in BL]);HG=[b['g'] for b in BL];n=0;sk=0;UND=[]
for rnd_ in range(1):
    P=_wig();print('found',len(P));seen=[]
    for k,x,y,ln in P:
        if k=='f' and ln>12: continue
        if any(math.hypot(x-a,y-b)<3.5 and (k=='f')==t for a,b,t in seen): continue
        seen.append((x,y,k=='f'));D=Point(x,y).buffer(5.5)
        if k=='f':
            idx=[i for i,g in enumerate(S['f']) if g.intersects(D)];u=unary_union([S['f'][i] for i in idx]);
            s=u.buffer(1.3).buffer(-2.35).buffer(1.05);s=s if s.area>.75*u.area else u.buffer(.9).buffer(-1.6).buffer(.7);nw=unary_union([u.difference(D),s.intersection(D)]).buffer(.03).buffer(-.03)
            if nw.area<.8*u.area: sk+=1;continue
            S['f'][:]=[g for i,g in enumerate(S['f']) if i not in set(idx)]+_pp(nw,.5);n+=1;continue
        ms=[m for m,v in S['m'].items() if any(g.intersects(D) for g in v)]
        if len(ms)!=1 or any(g.intersects(D) for t in('bo','mo') for g in S[t]): sk+=1;continue
        m=ms[0];mi=[g for g in S['m'][m] if g.intersects(D)];wi=[g for g in S['w'] if g.intersects(D)];M0=unary_union(mi);W0=unary_union(wi) if wi else Polygon()
        sm=M0.buffer(2 if not wi else .9).buffer(-2.9 if not wi else -1.8).buffer(.9);nm=unary_union([M0.difference(D),sm.intersection(D)]).buffer(.02).buffer(-.02)
        tot=unary_union([M0,W0,nm]).buffer(.75).buffer(-1.5).buffer(.75);hs=[HG[int(i)] for i in HB.query(D,predicate='intersects')]
        nw=unary_union([W0.difference(D),(tot.difference(nm)).intersection(D).intersection(unary_union([W0,M0]).buffer(.9))]).buffer(.02).buffer(-.02)
        if hs: nw=nw.difference(unary_union(hs))
        nw=unary_union([q for q in _pp(nw,.3) if q.buffer(-.12).area>.1]) if wi else Polygon()
        nw=nw.difference(nm) if wi else nw
        if not wi: pass
        if wi:
            E_=D.buffer(1.5);op=nw.buffer(-.85).buffer(.9);scr=[q for q in _pp(nw.intersection(E_).difference(op),.05)];sc=unary_union([q for q in scr if q.distance(nm)<.1 and q.distance(op)<.3 or q.distance(nm)<.1]);nw=nw.difference(unary_union(scr)).buffer(0) if scr else nw
            nm=unary_union([nm,sc.buffer(.06).difference(nw)]).buffer(.05).buffer(-.05);nm=unary_union([nm.difference(E_),nm.buffer(.8).buffer(-.8).intersection(E_).difference(nw)]).buffer(.02).buffer(-.02)
        if wi:                                             # never eat a pavement: undo when it loses ground or falls in two
            D2=D.buffer(2.5);ls_=W0.intersection(D2).difference(nw.buffer(.02));gr_=sum(q.area for q in _pp(ls_.buffer(-.3).buffer(.3),.05));cu=lambda g:len(_pp(g.buffer(.03),.3))
            if ls_.area>1.8 or gr_>1.0 or cu(nw)>cu(W0) or cu(nw.intersection(D2))>cu(W0.intersection(D2)): sk+=1;UND.append((round(x),round(y)));continue
        ids={id(g) for g in mi+wi};S['m'][m][:]=[g for g in S['m'][m] if id(g) not in ids]+_pp(nm,.5);S['w'][:]=[g for g in S['w'] if id(g) not in ids]+_pp(nw,.5)
        ed=[g for g in S['ed'] if g.intersects(D)]
        if ed:
            keep=[u for g in ed for u in _ls(g.difference(D))];b=nm.boundary.intersection(D);b=b.intersection(unary_union([g.intersection(D) for g in ed]).buffer(1.3));b=linemerge(b) if b.geom_type=='MultiLineString' else b
            es={id(g) for g in ed};S['ed'][:]=[g for g in S['ed'] if id(g) not in es]+keep+_ls(b)
        n+=1
print('undone',len(UND));print('smoothed',n,'left',sk,'now',len(_wig()))
_q=json.load(open('/tmp/bt/wigp.json'))[28];q=Point(_q[0]+1.1,_q[1]-1.4).buffer(2.3)
_m=min(((g.distance(q.centroid),m) for m,v in S['m'].items() for g in v))[1];mi=[g for g in S['m'][_m] if g.distance(q)<.5];wi=[g for g in S['w'] if g.intersects(q)]
ins=unary_union([g.intersection(q) for g in wi]);u=unary_union(mi+[ins]);out_=Point(_q[0],_q[1]+20);print('hook',ins.area)
nm=unary_union(mi+[ins.intersection(unary_union(mi).buffer(2).buffer(-1.7))]).buffer(.05).buffer(-.05);ids={id(g) for g in mi+wi};S['m'][_m][:]=[g for g in S['m'][_m] if id(g) not in ids]+_pp(nm,.5);S['w'][:]=[g for g in S['w'] if id(g) not in ids]+_pp(unary_union(wi).difference(nm),.5)
S['ed'][:]=[u for g in S['ed'] for u in (_ls(g.difference(q)) if g.intersects(q) else [g])]+_ls(linemerge(b) if (b:=nm.boundary.intersection(q)).geom_type=='MultiLineString' else b)
