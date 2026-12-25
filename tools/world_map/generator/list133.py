# two short paths to doors, and a brook bank smoothed over a longer stretch
from shapely.geometry import Point,LineString
from shapely.ops import nearest_points,unary_union
def link(b,l,w,c='path'):
    p,q=nearest_points(b['g'].exterior,l);d=p.distance(q);L=LineString([(p.x-(q.x-p.x)/d*.3,p.y-(q.y-p.y)/d*.3),(q.x,q.y)]);RD.append(dict(c=c,w=w,l=L,n=None,br=[],tn=[],ov=[],oa=[],un=[]));z=L.buffer(w/2+1);n=len(PT);PT[:]=[x for x in PT if not z.contains(Point(x[1:3]))];print('path',round(d,1),'off',n-len(PT))
p=next(x for x in W['pois'] if x.get('n')=='一里茶屋');P=Point(p['x'],p['y']);b=min(BL,key=lambda b:b['g'].distance(P));r=min((r for r in RD if not r.get('gone') and r['c'] in('trail','path','steps')),key=lambda r:r['l'].distance(P));link(b,r['l'],2)
b=next(b for b in BL if b.get('n')=='泵房' and b['g'].distance(Point(8048,6303))<9);g=min((g for g in S['f']+[a['g'] for a in AR if a['k'] in('walk','clar2','pkwalk','path')] if g.distance(b['g'])<60 and g.area>30),key=lambda g:g.distance(b['g']),default=None)
if g is None or g.distance(b['g'])>40: print('no loop near the pump house')
else: link(b,g.boundary if g.geom_type=='Polygon' else g.boundary,2.2)
exec(open('/tmp/h/list129.py').read().split('# banks: where the width jumps, a taper')[1].split('import json\nQ=')[0])
for x,y in((4327,2983),(4329,2989)): print('bank',taper(x,y,14))
P=Point(25461,10029);r=min((r for r in RD if not r.get('gone') and r['c']=='lane'),key=lambda r:r['l'].distance(P));z=r['l'].buffer(r['w']/2+.12,cap_style=2).intersection(P.buffer(8.5));mv=[]
for i,g in enumerate(S['m'][3]):
    if g.intersects(z): x=g.intersection(z);mv.append(x);S['m'][3][i]=g.difference(z)
x=unary_union(mv+[g for g in S['m'][1] if g.distance(z)<.1]).buffer(.03).buffer(-.03);S['m'][1][:]=[g for g in S['m'][1] if g.distance(z)>=.1]+[g for g in getattr(x,'geoms',[x])];S['m'][3][:]=[p for g in S['m'][3] for p in getattr(g,'geoms',[g]) if p.area>.05];print('one paving',[round(v.area,1) for v in mv])
