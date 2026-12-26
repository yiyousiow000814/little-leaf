# a pavement never stops in front of a house: the bit of garden between the kerb and the house becomes pavement
import shapely
_M=[g for v in S['m'].values() for g in v];MT=STRtree(_M);WT=STRtree(S['w']);GK={'garden','jgarden','court','lawn','green','sandlot','terrace','court_d'};BT_=STRtree([b['g'] for b in BL]);n=0;pl=[];add=[]
WC=RD
RL=[r for r in RD if not r.get('gone') and r['c'] in('street','avenue','lane','main','boulevard')];RT=STRtree([r['l'] for r in RL])
for a in AR:
    if a['k'] not in GK or a['g'].area>2500: continue
    g=a['g'];J=[_M[int(j)] for j in MT.query(g.buffer(.5),predicate='intersects')]
    if not J: continue
    M1=unary_union([shapely.clip_by_rect(q,*g.buffer(6).bounds) for q in J]);e=g.intersection(M1.buffer(.5))
    if e.area<.8: continue
    e=e.buffer(1.1).buffer(-1.05)                                             # the two halves beside a door step count as one
    for q in getattr(e,'geoms',[e]):
        if q.geom_type!='Polygon' or q.length<4.6: continue                      # at least about 2.5 m of front right at the kerb
        z=q.buffer(1.6,cap_style=2);W1=[S['w'][int(j)] for j in WT.query(q.buffer(2.5),predicate='intersects')]
        if not W1: continue
        # pavement on both ends of the gap
        E=unary_union([shapely.clip_by_rect(w,*q.buffer(3).bounds) for w in W1]).intersection(q.buffer(1.2));ends=[v for v in getattr(E,'geoms',[E]) if v.area>.15]
        if len(ends)<(1 if g.area<26 and 2*g.area/g.length<1.7 else 2): continue
        s=M1.buffer(1.75,join_style=1).intersection(q.buffer(2.2)).intersection(g.buffer(.05))
        s=s.difference(unary_union([BL[int(j)]['g'].buffer(.02) for j in BT_.query(s,predicate='intersects')])) if s.area else s
        s=unary_union([v for v in getattr(s,'geoms',[s]) if v.geom_type=='Polygon' and v.area>.3])
        if s.is_empty: continue
        add+=[v for v in getattr(s,'geoms',[s])];n+=1;c=q.centroid;pl.append([round(c.x,1),round(c.y,1),13])
S['w']+=add
print('gaps before houses closed',n,round(sum(v.area for v in add)));json.dump(pl,open('/tmp/bt/z239.json','w'))
