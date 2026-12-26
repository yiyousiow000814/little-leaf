# paving that the filling of the half-round bites laid into car parks, yards and beds comes out again
import shapely
from shapely.geometry import Point,box
from shapely.ops import unary_union as _uu
def unary_union(q):
    q=list(q) if not hasattr(q,'geom_type') else [q]
    try: return _uu(q)
    except shapely.errors.GEOSException: return shapely.union_all([v.buffer(0) for v in q],grid_size=1e-4)
from shapely.strtree import STRtree
_V=pickle.load(open('/tmp/bt/w129.pkl','rb'))['surf'];_o=[g for m in _V['m'] for g in _V['m'][m]]+_V['w']+_V['f'];_OT=STRtree(_o)
_K={'asphalt','grass_p','gravelc','farm','court_d','schoolyard','snowlot','sandlot','jgarden','pkisle','busyard'}
_ar=[a['g'] for a in AR if a['k'] in _K and a['g'].area<6e4];_nw=[g for m in S['m'] for g in S['m'][m]]+S['w'];_NT=STRtree(_nw);bad=[];kp=unary_union([r['l'].buffer(1) for r in RD if 0]) if 0 else None
_skip=[(9956,752),(3340,10365),(13854,10712),(8505,15608),(2048,8481),(21768,14600),(15603,13086)]
_sh=min((a['g'] for a in AR if a['k']=='gravelc'),key=lambda g:g.distance(Point(25128,6463)))   # court of 白川小祠
_P=[Point(q) for q in _skip]
for g in _ar:
    b=g.bounds;k=_NT.query(g,predicate='intersects')
    if not len(k) or any(g.distance(p)<9 for p in _P): continue
    n=unary_union([shapely.clip_by_rect(_nw[int(i)],*b) for i in k]).intersection(g)
    if n.area<.6: continue
    q=_OT.query(g,predicate='intersects');d=n.difference(unary_union([shapely.clip_by_rect(_o[int(i)],*b) for i in q])) if len(q) else n
    d=d.buffer(-.1).buffer(.1)
    bad+=[p for p in getattr(d,'geoms',[d]) if p.geom_type=='Polygon' and p.area>.6 and p.area<(400 if g.equals(_sh) else 130)]
print('paving in yards and beds',len(bad),round(sum(p.area for p in bad)),[(round(p.centroid.x),round(p.centroid.y),round(p.area)) for p in bad if p.area>45])
z=[p.buffer(.13,join_style=2) for p in bad]+[box(25120,6440,25137,6476)];ZT=STRtree(z)
def _cut(g,mn):
    k=ZT.query(g,predicate='intersects')
    if not len(k): return [g]
    d=g.difference(unary_union([z[int(i)] for i in k]));return [p for p in getattr(d,'geoms',[d]) if p.geom_type==g.geom_type and (p.area if p.area else p.length)>mn]
for m in S['m']: S['m'][m][:]=[p for g in S['m'][m] for p in _cut(g,.4)]
S['w'][:]=[p for g in S['w'] for p in _cut(g,.4)]
for k in('ed','bo','mo'):
    S[k][:]=[p for g in S[k] for p in _cut(g,.3)]
    for g in _V[k]:
        i=ZT.query(g,predicate='intersects')
        if len(i): x=g.intersection(unary_union([z[int(j)] for j in i]));S[k]+=[p for p in getattr(x,'geoms',[x]) if p.geom_type==g.geom_type and (p.area if p.area else p.length)>.3]
# the way from the east side of the great station of 星川 reaches the door
r=RD[3066];c=list(r['l'].coords);print('was',c[0])
st=min((b for b in BL if b.get('n')=='星川中央站'),key=lambda b:b['g'].area*-1)
from shapely.geometry import LineString
l=LineString([(st['g'].bounds[2]-.2,10378.0),(c[0][0],c[0][1])]);b=l.buffer(1.6,cap_style=2).union(Point(c[0]).buffer(1.6));b=b.difference(unary_union([x['g'] for x in BL if x['g'].distance(l)<5]+[g for g in S['f'] if 0]))
n=[g for g in S['f'] if g.intersects(b)];S['f'][:]=[g for g in S['f'] if not g.intersects(b)];u=unary_union(n+[b]).buffer(.02).buffer(-.02);S['f']+=[p for p in getattr(u,'geoms',[u]) if p.area>.3];r['l']=LineString(list(l.coords)[:1]+c);print('door way',round(b.area,1))
PT[:]=[x for x in PT if not(b.buffer(.6).contains(Point(x[1:3])) and x[0] not in('lamp','gaslamp'))]
# a loose kerb line on the grass in 东望港
P=Point(16489,5541);RDS_=unary_union([shapely.clip_by_rect(g,16470,5520,16510,5562) for m in S['m'] for g in S['m'][m] if g.distance(P)<30]+[shapely.clip_by_rect(g,16470,5520,16510,5562) for g in S['w'] if g.distance(P)<30]);n=0
for k in('ed','bo','mo'):
    o=[]
    for g in S[k]:
        if g.distance(P)<6:
            w=P.buffer(6);x=g.intersection(w).difference(RDS_.buffer(.25))
            if x.length>.8 or x.area>.2: g=g.difference(x.buffer(.02));n+=1
        o+=[p for p in getattr(g,'geoms',[g]) if p.length>.3]
    S[k][:]=o
print('loose lines',n)
