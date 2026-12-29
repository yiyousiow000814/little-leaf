import pickle,math,json,numpy as np
from shapely.geometry import Point,box
from shapely.affinity import rotate,translate
from shapely.ops import unary_union
from shapely.strtree import STRtree
W=pickle.load(open('/tmp/bt/w368.pkl','rb'))
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
H=np.asarray(Image.open('/tmp/h/gamedata/高度图_16位.png')).astype(float)/50-200
hz=lambda x,y:H[int(y//6),int(x//6)]
R=[r for r in W['roads'] if r['c']!='ghost'];BL=W['blds']
print([ (a['k']) for a in W['areas']][:0],sorted({a['k'] for a in W['areas']}))
for n,cx,cy,rad in(('雪山村庄',11450,3300,900),('雪口驿',6600,1200,600),('沙漠绿洲',14150,8800,500),('沙漠绿洲2',14100,8000,900)):
    C=Point(cx,cy)
    ob=[b['g'].buffer(4) for b in BL if b['g'].distance(C)<rad+40]+[r['l'].buffer(r['w']/2+(r.get('sw') or 0)+.8) for r in W['rails']*0+R if r['l'].distance(C)<rad+40]+[r['l'].buffer(6) for r in W['rails'] if r['l'].distance(C)<rad+40]
    ob+=[a['g'] for a in W['areas'] if a['k'] not in('meadow','grass','snow','forest','sand','snowlot','walk','lawn','desert','dune','pasture','heath','rough','region','zone','beach') and a['g'].distance(C)<rad+40 and a['g'].area<60000]
    for k in('rivers',):
        for q in W[k]:
            g=q.get('g') or q.get('l') if isinstance(q,dict) else q
            if g is not None and hasattr(g,'distance') and g.distance(C)<rad: ob.append(g.buffer(6))
    T=STRtree(ob);res=[]
    for r in R:
        if r['c'] not in('main','street','lane','rural','hw') or r['w']<6 and r['c']!='lane' or r['w']<5.5 or r['l'].distance(C)>rad: continue
        l=r['l'];br=unary_union([g for k in('br','tn') for g in(r.get(k) or []) if hasattr(g,'length')] or [Point(0,0)])
        for s in np.arange(15,l.length-15,8):
            p,q=l.interpolate(s-3),l.interpolate(s+3);m=l.interpolate(s)
            if m.distance(C)>rad or br.distance(m)<20: continue
            a=math.atan2(q.y-p.y,q.x-p.x)
            for sd in(1,-1):
                nx,ny=-math.sin(a)*sd,math.cos(a)*sd;o=r['w']/2+(r.get('sw') or 0)+1
                # plot 32 along x 20 deep
                P=[(m.x+math.cos(a)*u+nx*(o+v),m.y+math.sin(a)*u+ny*(o+v)) for u,v in((-17,0),(17,0),(17,20),(-17,20))]
                from shapely.geometry import Polygon
                g=Polygon(P)
                if any(ob[i].intersects(g) for i in T.query(g)): continue
                z=[hz(m.x+math.cos(a)*u+nx*(o+v),m.y+math.sin(a)*u+ny*(o+v)) for u in(-15,-7,0,7,15) for v in(2,10,18)]
                res.append((round(max(z)-min(z),1),r.get('n') or r['c'],r['w'],round(g.centroid.x,1),round(g.centroid.y,1),round(a,3),sd,round(min(b['g'].distance(m) for b in BL if b['g'].distance(m)<400) if 0 else 0)))
    res.sort();print('==',n,len(res));seen=[]
    for q in res:
        if all(math.dist(q[3:5],v)>45 for v in seen):
            seen.append(q[3:5]);nb=sorted(b['g'].distance(Point(q[3:5])) for b in BL if abs(b['g'].centroid.x-q[3])<300 and abs(b['g'].centroid.y-q[4])<300)[:2];print(q[:7],[round(v) for v in nb])
            if len(seen)>13: break
