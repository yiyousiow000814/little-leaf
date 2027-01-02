# places for cars that stand alone far from any house go; those in a row become one paved strip with lines
import math,json,shapely
from shapely.geometry import Point,Polygon
from shapely.ops import unary_union,nearest_points
from shapely.strtree import STRtree
_lone,_cut=json.load(open('/tmp/x/lone.json'));KD=('dvg','dvb','dvf','dvc','dvd','dvs','dvp','dve','dvl')
def nn(L):
    try: return unary_union(L)
    except Exception: return shapely.union_all([g.buffer(0) for g in L],grid_size=.01)
Di=[i for i,a in enumerate(AR) if a['k'] in KD];Dg=[AR[i]['g'] for i in Di];DT=STRtree(Dg);HG=[b['g'] for b in BL if b['g'].area>30];HT=STRtree(HG);PTT=STRtree([Point(p[1:3]) for p in PT])
RG=[g for m in S['m'] for g in S['m'][m]]+[r['l'].buffer(r['w']/2) for r in RD if not r.get('gone') and r['l'].length>2];RT_=STRtree(RG)
import os
_keep=json.load(open('/tmp/bt/keeplone.json')) if os.path.exists('/tmp/bt/keeplone.json') else []
goA=set();goP=set();nA=[];nP=[];gone=[];rows=[]
cutp=STRtree([Point(c[0],c[1]) for c in _cut])
def off(g,ids,why):
    goA.update(ids);c=g.centroid;gone.append((round(c.x,1),round(c.y,1),why))
    for j in PTT.query(g.buffer(2.6),predicate='intersects'):
        p=PT[int(j)];q=Point(p[1:3])
        if p[0]=='dropk' or p[0] in('car','car2','kei','van','cport_w','cport_g','cport_v') and g.buffer(.3).contains(q): goP.add(int(j))
u=nn([g.buffer(.7) for g in Dg])
for g in u.geoms:
    ids=[Di[int(i)] for i in DT.query(g,predicate='intersects')];m=nn([AR[i]['g'] for i in ids]);n=m.area/30;h=[HG[int(j)].distance(g) for j in HT.query(g,predicate='dwithin',distance=14)];d=min(h,default=99)
    if any(cutp.geometries[int(j)].distance(m.centroid)<2 for j in cutp.query(g,predicate='dwithin',distance=2)) and len(ids)<3: off(m,ids,'no way in');continue
    if d<=12: continue
    c_=m.centroid
    if n<1.75 and any(math.dist((c_.x,c_.y),k[:2])<1.5 for k in _keep): continue
    if n<1.75: off(m,ids,'alone');continue
    K=[i for i in ids if AR[i]['g'].area>=9 and not any(j!=i and AR[j]['g'].area>AR[i]['g'].area and AR[j]['g'].intersection(AR[i]['g']).area>.5*AR[i]['g'].area for j in ids)]
    goA.update(ids);st=m.buffer(.9,join_style=2).buffer(-.9,join_style=2);k0=AR[ids[0]]['k'];nA.append(dict(k='dvs' if k0 in('dvl','dvg','dve') else k0,g=st,a=AR[ids[0]].get('a',0),pri=3.3));rows.append((round(st.centroid.x),round(st.centroid.y),11))
    for i in K:
        c=AR[i]['g'].centroid;w=[RG[int(j)] for j in RT_.query(c,predicate='dwithin',distance=20)]
        if not w: continue
        q=nearest_points(c,min(w,key=c.distance))[1];r=AR[i]['g'].minimum_rotated_rectangle;e=list(r.exterior.coords);A=max(((math.dist(a,b),math.atan2(b[1]-a[1],b[0]-a[0])) for a,b in zip(e,e[1:])))[1]
        t=math.atan2(c.y-q.y,c.x-q.x)
        if math.cos(A-t)<0: A+=math.pi
        nP.append(('bay',round(c.x+math.cos(A)*.35,2),round(c.y+math.sin(A)*.35,2),round(A-math.pi/2,3),1))
        for j in PTT.query(AR[i]['g'],predicate='contains'):
            p=PT[int(j)]
            if p[0] in('car','car2','kei','van'): PT[int(j)]=(p[0],round(c.x+math.cos(A)*.3,2),round(c.y+math.sin(A)*.3,2),*p[3:])
AR[:]=[a for i,a in enumerate(AR) if i not in goA]+nA;PT[:]=nP+[p for i,p in enumerate(PT) if i not in goP]
json.dump(gone+[k for k in _keep],open('/tmp/bt/gonelone.json','w'));json.dump(rows,open('/tmp/x/z159.json','w'))
print('lonely places taken out',len(gone),'rows made one strip',len(rows),'bays',len(nP))
