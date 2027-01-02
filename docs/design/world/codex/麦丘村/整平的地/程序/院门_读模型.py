# 每扇院门：往院子里转的方向、最多开几度（不碰车、墙、栏杆）
import json,struct,math,sys
from shapely.geometry import Polygon,LineString,Point
from shapely.affinity import rotate,translate
P='整平的地/Godot/整平/麦丘村/'
b=open(P+'整平.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n]);N=g['nodes'];A=g['accessors']
d=json.load(open(P+'整平.json'));G=d['大门']
CAR=(4.3,1.85)
cars=[]
for c in d['车位']:
    q=Polygon(c['外圈']).minimum_rotated_rectangle;p=list(q.exterior.coords);e=sorted([(math.dist(p[i],p[i+1]),math.atan2(p[i+1][1]-p[i][1],p[i+1][0]-p[i][0])) for i in(0,1)])
    L,a=e[1];ctr=c['中心'];cars.append((rotate(Polygon([(-CAR[0]/2,-CAR[1]/2),(CAR[0]/2,-CAR[1]/2),(CAR[0]/2,CAR[1]/2),(-CAR[0]/2,CAR[1]/2)]),math.degrees(a),origin=(0,0)),ctr,c['高']))
cars=[(translate(c,*ctr),h) for c,ctr,h in cars]
W=[(Polygon(o['外圈']).buffer(0),w['脚'],w['顶']) for w in d['墙'] for o in w['轮廓']]
W+=[(LineString(r['两头']).buffer(.05),r['脚'],r['脚']+r['高']) for r in d['护栏横杆']]
W+=[(LineString(r['两头']).buffer(.3),r['脚'],r['脚']+1.05) for r in d['树篱']]
out={}
for x in N:
    nm=x['name']
    if not nm.startswith('大门') or '碰撞' in nm:continue
    i=int(nm[2:].split('_')[0]);q=G[i];f=q['朝街'];t=x['translation'];r=x['rotation'];yaw=2*math.atan2(r[1],r[3])
    L=A[g['meshes'][x['mesh']]['primitives'][0]['attributes']['POSITION']]['max'][0]+.02
    dx,dz=math.cos(yaw),-math.sin(yaw);ix,iz=-f[0],-f[1]
    # Godot 绕 Y 转 +a：方向角 yaw+a
    s=1 if (math.cos(yaw+math.pi/2)*ix-math.sin(yaw+math.pi/2)*iz)>0 else -1
    mid=None;best=0;hit=None
    for a in range(0,91,2):
        y=yaw+s*math.radians(a);u=(math.cos(y),-math.sin(y));seg=LineString([(t[0]+u[0]*.25,t[2]+u[1]*.25),(t[0]+u[0]*L,t[2]+u[1]*L)]).buffer(.05,cap_style=2)
        h=[('车',k) for k,(c,hh) in enumerate(cars) if abs(hh-t[1])<1 and seg.intersects(c)]+[('墙',k) for k,(c,lo,hi) in enumerate(W) if hi>t[1]+.1 and lo<t[1]+.9 and seg.intersection(c).area>.003]
        if h:hit=h[0];break
        best=a
    out[nm]=dict(号=i,往里=s,最多=best,长=round(L,2),位=[round(v,2) for v in t],碰=hit and hit[0])
json.dump(out,open('/tmp/x/gates.json','w'),ensure_ascii=False,indent=0)
import collections;print(len(out),collections.Counter((v['最多'],v['碰']) for v in out.values()))
for k,v in out.items():
    if v['最多']<84:print(k,v)
print('----墙')
for nm in ['大门0_左','大门1_左','大门6_左','大门7_左','大门42_左','大门45_左','大门49_左','大门56_左','大门60_左','大门61_左','大门52_左','大门12_左']:
    x=next(z for z in N if z['name']==nm);v=out[nm];t=x['translation'];r=x['rotation'];yaw=2*math.atan2(r[1],r[3]);L=v['长'];s=v['往里'];R=[]
    for sg in(s,-s):
      for a in(0,20,45,70,90):
        y=yaw+sg*math.radians(a);u=(math.cos(y),-math.sin(y));seg=LineString([(t[0]+u[0]*.0,t[2]+u[1]*.0),(t[0]+u[0]*L,t[2]+u[1]*L)]).buffer(.05,cap_style=2)
        for k,(c,lo,hi) in enumerate(W):
            if hi>t[1]+.1 and lo<t[1]+.9:
                z=seg.intersection(c)
                if z.area>.002:
                    ds=[(px-t[0])*u[0]+(py-t[2])*u[1] for px,py in z.convex_hull.exterior.coords];R.append((('里','外')[sg!=s],a,k,round(min(ds),2),round(max(ds),2),round(lo-t[1],2),round(hi-t[1],2)))
    print(nm,L,G[v['号']]['柱子'],R[:9])
