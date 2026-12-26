# corner of 葡萄园路: the old pavement ring outside the new bend; windmill place beside its own path; path to 落羽站 goes round the platform's end
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
def _pp(g): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>4]
Z_=box(10116,10553,10178,10592);sp=unary_union([g for g in S['w']+[x for v in S['m'].values() for x in v] if g.intersects(Z_)]).buffer(.05)
o=[]
for a in AR:
    if a['k']=='walk' and a['g'].distance(Point(10160.5,10583))<1:
        for u in _pp(unary_union([a['g'].difference(Z_),a['g'].intersection(Z_).intersection(sp)])): o.append(dict(a,g=u))
        print('ring cut',a['g'].area)
    else: o.append(a)
AR[:]=o
q=Point(7309,8456)
for a in AR:
    if a['k']=='pkwalk' and a['g'].distance(q)<1.5:
        c=a['g'].intersection(q.buffer(5));rest=a['g'].difference(q.buffer(6.2)).buffer(-.8).buffer(.8).buffer(1).buffer(-1);print('mill',a['g'].area,rest.area);g=max(_pp(rest),key=lambda u:u.area)
        a['g']=g if g.area>.8*a['g'].area else a['g']
PT[:]=[p for p in PT if not(p[0]=='bench' and Point(p[1:3]).distance(q)<3.5)]
r=RD[2383];L=list(r['l'].coords);i=next(i for i,c in enumerate(L) if c[0]<6675);tail=L[i+1:]  # from the footbridge on
new=[(6685.5,7741.6),(6681,7736.4),(6674.5,7732.6),(6669,7732.4),(6665.4,7735.2),(6655.4,7742.7),(6654.4,7745),(6656,7748.8),(6663.5,7760.2),(6666.2,7764.6),(6666.7,7767.8)]
n=LineString(new)
for _ in range(2):
    c=list(n.coords);n=LineString([c[0]]+[p for a,b in zip(c,c[1:]) for p in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[c[-1]])
old=LineString(L[:i+2]);z=old.buffer(2.2);S['f'][:]=[u for g in S['f'] for u in (_pp(g.difference(z)) if g.intersects(z) else [g])]
r['l']=LineString(list(n.coords)+[t for t in tail if t[0]<6666.6]);r['oa']=[u for l in r['oa'] for u in [l.difference(box(6667.5,7750,6700,7790))] if u.length>1]
F=unary_union([a['g'] for a in AR if a['k'] in('deck','court','court_d','gravelc','sandlot','yard') and a['g'].distance(Point(6690,7748))<20]);S['f']+=_pp(n.buffer(1.5,cap_style=2).buffer(.01).difference(F))
print('near',[(l['k'],round(l['l'].distance(n),1)) for l in LN if l['l'].distance(n)<2][:9],[(p[0],round(Point(p[1:3]).distance(n),1)) for p in PT if Point(p[1:3]).distance(n)<2.5][:9])
PT[:]=[p for p in PT if not(p[0] in('oak','olive','round','shrub','blooms','tuft','birch','bush') and Point(p[1:3]).distance(n)<2.6)]
PT[:]=[p for p in PT if not(p[0]=='board' and Point(p[1:3]).distance(Point(6669.2,7764.5))<1)]
_c=n.intersection(RL[25]['l'] if 'RL' in globals() else W['rails'][25]['l']);_c=_c if _c.geom_type=='Point' else _c.centroid;print('cross',_c)
PT[:]=[(p[0],_c.x,_c.y)+tuple(p[3:]) if p[0]=='xing' and Point(p[1:3]).distance(Point(6674.5,7763.9))<1 else p for p in PT]
