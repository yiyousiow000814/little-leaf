# footpaths from the car parks: one paving from the car park to the station, with rounded inner corners; nothing stands on it
import pickle,math,collections
from shapely.geometry import *
from shapely.ops import unary_union
from shapely import affinity
from shapely.strtree import STRtree
W=pickle.load(open('/tmp/h/world.pkl','rb'));RD,AR,PT,BL=W['roads'],W['areas'],W['pts'],W['blds'];N=collections.Counter()
poly=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>.02]
PV=[a for a in AR if a['k'] in('walk','pkwalk','plaza','platform') and not a['g'].is_empty];PT_=STRtree([a['g'] for a in PV]);BT=STRtree([b['g'] for b in BL]);CR=[r['l'].buffer(r['w']/2) for r in RD if r['c'] in('main','street','lane','rural','hw') and not r.get('tn')];CT=STRtree(CR)
sheds=[i for i,p in enumerate(PT) if p[0]=='bikeshed'];new=[];where=[]
for r in RD:
    if not r.get('sp'): continue
    l=r['l'];c=list(l.coords);a,b=c[0],c[-1];L=l.length;ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L
    e=LineString([(a[0]-ux*3,a[1]-uy*3),(b[0]+ux*2.2,b[1]+uy*2.2)]);strip=e.buffer(1.6,cap_style=2);Z=strip.buffer(7)
    U=unary_union([PV[i]['g'] for i in PT_.query(Z,predicate='intersects')]).intersection(Z) if len(PT_.query(Z,predicate='intersects')) else Polygon()
    al=unary_union([U.buffer(.05),strip]);f=al.buffer(2.6,quad_segs=10).buffer(-2.6,quad_segs=10)            # inner corners become curves
    road=unary_union([CR[i] for i in CT.query(Z,predicate='intersects')]) if len(CT.query(Z,predicate='intersects')) else Polygon();hs=unary_union([BL[i]['g'] for i in BT.query(Z,predicate='intersects') if BL[i]['k'] not in('canopy','footbridge','arcade')]) if len(BT.query(Z,predicate='intersects')) else Polygon()
    k=f.difference(U.buffer(.02)).difference(road).difference(hs).buffer(-.05).buffer(.05)
    for u in poly(k):
        if u.distance(strip)<.3: new.append(dict(k='pkwalk',g=u.buffer(.04),pri=3.35))
    r['c']='ghost';r['sp']=2;N['paths']+=1;where.append((round(a[0]),round(a[1])))
    if not road.is_empty and road.intersects(strip): N['cross a road']+=1
W2=unary_union([a['g'] for a in new]) if new else Polygon();RD[:]=[r for r in RD if r.get('sp')!=2];AR+=new
def rect(x,y,h): return affinity.translate(affinity.rotate(box(-3.3,-1.5,3.3,1.5),h,origin=(0,0),use_radians=True),x,y)
gone=set()
for i in sheds:
    p=PT[i];q=rect(p[1],p[2],p[3])
    paths=unary_union([W2.intersection(q.buffer(9))]+[a['g'].intersection(q.buffer(9)) for a in (PV[j] for j in PT_.query(q.buffer(9),predicate='intersects')) if a['k']!='plaza'])
    if not paths.intersects(q): continue
    bad=unary_union([paths]+[CR[j] for j in CT.query(q.buffer(9),predicate='intersects')]+[BL[j]['g'] for j in BT.query(q.buffer(9),predicate='intersects')]);lots=[a['g'] for a in AR if a['k'] in('parking','asphalt','gravelc','grass_p') and a['g'].intersects(q.buffer(9))];bad=unary_union([bad]+lots) if lots else bad;best=None
    for m in range(1,18):
        for t in range(16):
            x,y=p[1]+m*.5*math.cos(t*math.pi/8),p[2]+m*.5*math.sin(t*math.pi/8)
            for dh in(0,math.pi/2):
                if not rect(x,y,p[3]+dh).buffer(.25).intersects(bad): best=(x,y,p[3]+dh);break
            if best: break
        if best: break
    if best: PT[i]=(p[0],*best,*p[4:]);N['shed moved']+=1
    else: gone.add(i);N['shed gone']+=1
Z=W2.buffer(.2);kp={'tactile','lamp','grate','bayg','bayh'}
PT[:]=[p for i,p in enumerate(PT) if i not in gone and not(p[0] not in kp and p[0]!='bikeshed' and Z.intersects(Point(p[1],p[2])))]
print(dict(N),where[:40]);pickle.dump(W,open('/tmp/h/world.pkl','wb'))
