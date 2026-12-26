# ponds lie wholly in their yard; no garden wall runs into a river
import shapely,json
from shapely.geometry import Polygon,shape,Point
from shapely.ops import unary_union
from collections import Counter
if "_live" not in globals(): _live=__import__("pickle").load(open("/tmp/bt/w262.pkl","rb"))
WK_={'hedge','fence','lowwall','whitewall','picket','bamboo','adobewall','mudwall','wall2'};pc=Counter();_pp=lambda g,a=0:[q for q in getattr(g,"geoms",[g]) if q.geom_type=="Polygon" and q.area>a]
_ys=[a['g'] for a in AR if a['k'] in('garden','court','jgarden','court_d','lawn') and a['g'].area>8 and a['g'].area<3000];_yT=shapely.STRtree(_ys)
for a in AR:
    if a['k'] in('pond','water') and .5<a['g'].area<120:
        g=shapely.make_valid(a['g']);js=[_ys[int(j)] for j in _yT.query(g,'intersects')]
        if not js: continue
        y=max(js,key=lambda q:q.intersection(g).area)
        if y.intersection(g).area<.45*g.area or y.buffer(-.55).contains(g): continue
        p=_pp(g.intersection(y.buffer(-.8)),.2);p=max(p,key=lambda q:q.area).buffer(-.6).buffer(.6) if p else None
        if p is not None and p.geom_type=='Polygon' and p.area>4: a['g']=p.simplify(.05);pc['pond in its yard']+=1
        else: a['g']=Polygon([(0,0),(.01,0),(0,.01)]);pc['pond gone']+=1
_wat=[shapely.make_valid(shape(f['geometry'])) for f in json.load(open('/tmp/h/gamedata/水面.geojson'))['features'] if 'Polygon' in f['geometry']['type']];_wat=[w for w in _wat if w.area>400];_wT=shapely.STRtree(_wat);out=[];at=[]
for l in LN:
    if l['k'] in WK_:
        js=[_wat[int(j)] for j in _wT.query(l['l'],'dwithin',distance=.3)]
        if js:
            try: r=l['l'].difference(unary_union([shapely.make_valid(w.intersection(shapely.box(*l['l'].buffer(5).bounds))).buffer(.6) for w in js]))
            except Exception: out.append(l);continue
            if r.length<l['l'].length-.3:
                pc['wall out of the river']+=1;at.append(tuple(round(v) for v in l['l'].centroid.coords[0]))
                for q in getattr(r,'geoms',[r]):
                    if q.geom_type=='LineString' and q.length>2.5: out.append(dict(l,l=q))
                continue
    out.append(l)
LN[:]=out;print('ponds',dict(pc),at[:12],len(BL))
