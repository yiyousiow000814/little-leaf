# where streets and houses need ground at a river the bank moves out as one long easy curve, never as a cape, an islet or a bay. exec'd in coastnat.py after headland.py; changes GROW[0]
from shapely.ops import unary_union as _uu
from shapely.strtree import STRtree as _ST
def riverbank(G,RIVS,W):
    P=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>1]
    BT=_ST([b['g'] for b in W['blds']]);RR=[r for r in W['roads'] if r['c'] in('main','street','lane','rural','hw') and not r.get('ov')];RT=_ST([r['l'] for r in RR]);n=0;out=[]
    for g in P(G):
        for R in [u for q in RIVS for u in P(q) if u.intersects(g) and u.intersection(g).area>30]:
            x0,y0,x1,y1=g.bounds;w=box(x0-190,y0-190,x1+190,y1+190);r=R.intersection(w).buffer(0);S=P(w.difference(r));wet=r.intersection(g)
            N=[BT.geometries[i].buffer(9) for i in BT.query(r,predicate='intersects') if BT.geometries[i].distance(wet)<9 and not W['blds'][int(i)].get('sea') and W['blds'][int(i)]['k'] not in('funaya','stilt','lighthouse')]
            for i in RT.query(wet.buffer(9),predicate='intersects'):
                q=RR[int(i)];l=q['l']
                for b in q.get('br') or []: l=l.difference(b.buffer(7))
                l=l.intersection(wet.buffer(12));N.append(l.buffer(q['w']/2+7.5)) if not l.is_empty else None
            new=[]
            if N:
                for s in S:                                  # each bank on its own
                    a=[k for k in N if k.intersects(s) and k.intersection(s).area>=max([k.intersection(t).area for t in S],default=0)-.01]
                    if not a: continue
                    far=_uu([t for t in S if t is not s]) if len(S)>1 else None;z=_uu([s.intersection(_uu(a).buffer(170)),*a]).buffer(85).buffer(-85).buffer(-7).buffer(7).intersection(r)
                    if far is not None: z=z.difference(far.buffer(24))
                    new+=[u for u in P(z) if u.area>25]
            if sum(u.area for u in new)>2.2*wet.area+1500: continue        # a mouth, not a bank: the headland stays as it was
            G=G.difference(r.intersection(g).buffer(.5));out+=new;n+=1
    print('river banks led in one curve',n,[round(u.area) for u in out]);return _uu([G,*out])
