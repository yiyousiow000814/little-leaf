# what the new park nets lost: round places; the ground beside straightened car park walks; ramps off the forecourts
import pickle,math,json
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
def ps(g,t='Polygon'): return [q for q in getattr(g,'geoms',[g]) if q.geom_type==t and not q.is_empty]
_O=pickle.load(open('/tmp/bt/w157.pkl','rb'));_o=[a['g'].buffer(.05) for a in _O['areas'] if a['k']=='pkwalk'];U=unary_union(_o)
FC=[Polygon(a['g'].exterior) for a in AR if a['k'] in('deck','court','court_d','gravelc','sandlot','snowlot','yard') and any(b.get('k')=='station' and b['g'].distance(a['g'])<4 for b in ())]
new=[a for a in AR if a['k']=='pkwalk'];NT=STRtree([a['g'] for a in new]);BT=STRtree([b['g'] for b in BL]);ST=[b['g'] for b in BL if b['k']=='station' and b.get('n')];SG=STRtree(ST);add=[]
for c in ps(U):
    for d in ps(c.buffer(-2.7).buffer(2.75)):
        d=Polygon(d.exterior)
        if d.area<28 or 4*math.pi*d.area/d.length**2<.82: continue
        if len(SG.query(d,predicate='dwithin',distance=30)) or box(8815,7150,8921,7258).intersects(d): continue
        n=[new[int(i)]['g'] for i in NT.query(d,predicate='dwithin',distance=.5)]
        if not n or unary_union(n).intersection(d).area>.8*d.area: continue
        ring=c.intersection(d.buffer(.3)).buffer(.02);add.append((d,ring))
print('round places back',len(add),[(round(d.centroid.x),round(d.centroid.y),round(d.area)) for d,_ in add][:40])
for d,r in add:
    i=[int(i) for i in NT.query(r,predicate='dwithin',distance=.5)];j=max(i,key=lambda i:new[i]['g'].intersection(r.buffer(1)).area);g=unary_union([new[j]['g'],r]).buffer(.8).buffer(-.8);new[j]['g']=max(ps(g),key=lambda q:q.area)
    # the seat that had been put there instead
    PT[:]=[p for p in PT if not(p[0]=='bench' and abs(p[1]-d.centroid.x)<9 and abs(p[2]-d.centroid.y)<9 and r.buffer(-.9).contains(Point(p[1:3])) and len(p)>4 and p[4]==.85 and False)]
# car park walks
_o=[a['g'] for a in pickle.load(open('/tmp/bt/w161.pkl','rb'))['areas'] if a['k']=='pkwalk']
for x,y in((8909,10032),(23130,14435),(18567,7581)):
    q=Point(x,y);o=min((g for g in _o if g.area<120),key=lambda g:g.distance(q));a=min((a for a in AR if a['k']=='pkwalk' and a['g'].area<120),key=lambda a:a['g'].distance(q))
    if x==8909:
        a['g']=LineString([(8916.2,10027.2),(8905.2,10034.8)]).buffer(1.2,cap_style=2);PT[:]=[p for p in PT if not(abs(p[1]-x)<14 and abs(p[2]-y)<14 and p[0] in('round','olive','blooms','grate') and a['g'].buffer(1.1).contains(Point(p[1:3])))]
    AR.append(dict(k='pkisle',g=max(ps(o.difference(a['g'].buffer(.5)).buffer(.3).buffer(-.0)),key=lambda u:u.area),pri=1.84))
    P=[z for z in AR if z['k']=='pkisle' and z['g'].distance(o)<.8 and z['pri']<=1.85];g=unary_union([z['g'].buffer(.4) for z in P]).buffer(.3).buffer(-.7).difference(a['g']);ids={id(z) for z in P};AR[:]=[z for z in AR if id(z) not in ids]+[dict(k='pkisle',g=u,pri=1.84) for u in ps(g) if u.area>3]
# ramps
for r in RD:
    if r.get('gone') or r['c'] not in('path','trail','steps') or not r.get('oa'): continue
    b=[g for g in ST if g.distance(r['l'])<16]
    if not b: continue
    F=[a['g'] for a in AR if a['k'] in('deck','court','court_d','gravelc','sandlot','snowlot','yard') and a['g'].distance(b[0])<5 and 300<a['g'].area<2500];z=unary_union(F+([b[0].buffer(6)] if b[0].distance(Point(6691,7764))<9 else []));o=[]
    for l in r['oa']: o+=[u for u in ps(l.difference(z),'LineString') if u.length>3]
    if len(o)!=len(r['oa']) or sum(u.length for u in o)<sum(u.length for u in r['oa'])-.5: print('ramp cut',r.get('n'),round(sum(u.length for u in r['oa'])),round(sum(u.length for u in o)));r['oa']=o
