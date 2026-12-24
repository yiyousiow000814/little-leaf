"""A lawn or a square that sticks out on the far side of a street: the far piece goes. Reads and writes world.pkl, runs between joints.py and export.py."""
import pickle,sys,collections,shapely
from shapely.geometry import *
from shapely.strtree import STRtree
from shapely.ops import unary_union
F=sys.argv[1] if len(sys.argv)>1 else '/tmp/h/world.pkl';W=pickle.load(open(F,'rb'))
K={'green','lawn','park','plaza','grass_p','turf','meadow','flower','flowers','playground','court','yard','schoolyard','longgrass','sandlot'};RD=[r for r in W['roads'] if r['c'] in('hw','main','street','lane','rural') and not r.get('tn') and not r.get('ov')];T=STRtree([r['l'] for r in RD]);n=collections.Counter();S=[]
for a in W['areas']:
    g=a['g']
    if a['k'] not in K or g.geom_type!='Polygon' or not 60<g.area<60000: continue
    c=[RD[i] for i in T.query(g,predicate='intersects')]
    if not c: continue
    d=g.difference(unary_union([r['l'].buffer(r['w']/2+(2.4 if r.get('sw') else .3)) for r in c]));p=sorted((u for u in getattr(d,'geoms',[d]) if u.geom_type=='Polygon' and u.area>4),key=lambda u:-u.area)
    if not p or p[0].area<.6*g.area: continue
    lost=sum(u.area for u in p[1:])
    if lost<12 or lost>.4*g.area: continue
    a['g']=p[0].buffer(.0);n[a['k']]+=1;S.append((round(g.centroid.x),round(g.centroid.y),round(lost)))
# the same thing cut in two earlier: the small part beyond the street, with nothing standing on it, goes too
A=[a for a in W['areas'] if a['k'] in K and a['g'].geom_type=='Polygon' and 12<a['g'].area<60000];AT=STRtree([a['g'] for a in A]);BT=STRtree([b['g'] for b in W['blds']]);PT=STRtree([Point(p['x'],p['y']) for p in W['pois']]);gone=set()
for i,a in enumerate(A):
    g=a['g']
    if len(BT.query(g,predicate='intersects')) or len(PT.query(g,predicate='intersects')): continue
    for j in AT.query(g,predicate='dwithin',distance=16):
        b=A[j]
        if j==i or b['k']!=a['k'] or g.area>.4*b['g'].area or g.distance(b['g'])<2.5: continue
        l=shapely.shortest_line(g,b['g']);h=[RD[q] for q in T.query(l,predicate='intersects')]
        if not h: continue
        # both faces run along the street: the hull of the two is hardly more than the two and the street between them
        u=unary_union([g,b['g']]);u2=unary_union([u]+[r['l'].buffer(r['w']/2+3) for r in h]);v=u.convex_hull
        if v.difference(u2).area<.10*v.area: gone.add(id(a));n['small part '+a['k']]+=1;S.append((round(g.centroid.x),round(g.centroid.y),round(g.area)));break
W['areas']=[a for a in W['areas'] if id(a) not in gone]
# a town wall does not walk out into the sea; the stones of a breakwater end where the quay begins
_L=pickle.load(open('/tmp/h/coastN.pkl','rb'));_nw=[]
for l in W['lines']:
    if l['k']=='wall':
        x=l['l'].intersection(_L.buffer(1))
        if x.length<l['l'].length-6:
            n['wall in the sea']+=1
            for u in getattr(x,'geoms',[x]):
                if u.geom_type=='LineString' and u.length>60: _nw.append({**l,'l':u})
                else: n['rest of a wall gone']+=1
            continue
        _o=[m['l'] for m in W['lines'] if m is not l and m['k']=='wall']+[b['g'] for b in W['blds'] if b['g'].distance(l['l'])<6]
        if l['l'].length<70 and not any(any(g.distance(Point(l['l'].coords[e]))<4 for g in _o) for e in(0,-1)): n['wall joined to nothing gone']+=1;S.append(('wall',*[round(v) for v in l['l'].centroid.coords[0]]) if 0 else (round(l['l'].centroid.x),round(l['l'].centroid.y),round(l['l'].length)));continue
    _nw.append(l)
W['lines']=_nw;_qs=[a['g'] for a in W['areas'] if a['k'] in('quay','court')]
for a in W['areas']:
    if a['k']=='riprap':
        q=[g for g in _qs if g.intersects(a['g'])]
        if q: a['g']=a['g'].difference(unary_union(q));n['riprap cut at the quay']+=1
pickle.dump(W,open(F,'wb'));print('far pieces cut',dict(n),sorted(S,key=lambda q:-q[2])[:12])
