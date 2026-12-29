# drive in and out of a shared parking place with the real street edges of the map: n along the street, v into the bay
import json,numpy as np,shapely as sh
from shapely.geometry import shape
S=json.load(open('/tmp/car/site.json'));C='/tmp/r/mp/docs/design/world/codex/';LEN,W,WB,RO=5.1,2.28,3.0,1.05
def body(x,y,h):
    p=np.array([[-RO,-W/2],[LEN-RO,-W/2],[LEN-RO,W/2],[-RO,W/2]]);c,s=np.cos(h),np.sin(h);return sh.Polygon(np.column_stack([x+c*p[:,0]-s*p[:,1],y+s*p[:,0]+c*p[:,1]]))
for name in ('雾泉乡','森林小镇'):
  for g in S[name]['合用']:
    O,N,V=(np.array(g[k]) for k in('原点','沿街','往里'));k=len(g['地面']);B=g['一格宽'];loc=lambda q:sh.transform(q,lambda p:np.column_stack([(p-O)@N,(p-O)@V]))
    on=sh.union_all([loc(shape(f['geometry']).buffer(0)) for f in json.load(open(C+name+'/地图/路面.geojson'))['features'] if shape(f['geometry']).distance(sh.Point(O))<30]);area=sh.union_all([on,sh.box(-k*B/2-.1,-g['前面']-.4,k*B/2+.1,5.8)]).buffer(.05)
    posts=[sh.Point(-k*B/2+i*B,v).buffer(.13) for i in (range(k+1) if g['样式']!='泉' else (0,2,4)) for v in(.45,5.4)];cars=[body(-k*B/2+(i+.5)*B,2.75+LEN/2-RO,-np.pi/2) for i in range(k)]
    for i in range(k):
        for turn in(-1,1):
            best=None;ob=sh.union_all(posts+[c for j,c in enumerate(cars) if j!=i])
            for s0 in np.arange(1.5,8,.25):
              for R in (6.,7.):
                x,y,h=-k*B/2+(i+.5)*B,2.75+LEN/2-RO,-np.pi/2;P=[];d=0
                while abs(h+np.pi/2)<np.pi/2-.05 and d<30:
                    c_=0 if d<s0 else turn/R;x+=.1*np.cos(h);y+=.1*np.sin(h);h+=.1*c_;d+=.1;P.append(body(x,y,h))
                U=sh.union_all(P);m=U.distance(ob);out=U.difference(area).area
                if m>0 and out<.3 and(best is None or m>best[0]):best=(round(m,2),R,s0)
            print(name,i+1,'左' if turn<0 else '右',best or '不行')
