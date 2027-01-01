# 每扇门从关到开，每 2 度对一次，看切到哪件东西、切进多深（沿高度和水平粗算）
import json,numpy as np,math,sys
import bpy
from mathutils.bvhtree import BVHTree
I=json.load(open('/室内/量门/i.json'));T=np.fromfile('/室内/量门/t.bin',np.float32).reshape(-1,3)
for e in I:e['v']=T[e['off']//3:(e['off']+e['n'])//3].astype(float)
cache={}
def tree(k,v):
    if k not in cache:cache[k]=BVHTree.FromPolygons(v.tolist(),[(i,i+1,i+2) for i in range(0,len(v),3)],epsilon=0)
    return cache[k]
for d in I:
    if 'door' not in d:continue
    if len(sys.argv)>1 and d['door'] not in sys.argv[1:]:continue
    v=d['v'];c=np.array(d['at']);R=np.hypot(v[:,0]-c[0],v[:,2]-c[2]).max()+.02;y0,y1=v[:,1].min(),v[:,1].max();hit={}
    O=[(i,e) for i,e in enumerate(I) if e['h']==d['h'] and e is not d and e['n'] and e['v'][:,0].min()<c[0]+R and e['v'][:,0].max()>c[0]-R and e['v'][:,2].min()<c[2]+R and e['v'][:,2].max()>c[2]-R and e['v'][:,1].min()<y1 and e['v'][:,1].max()>y0]
    for a in np.linspace(0,(84 if d['turn']==100 else d['turn']),43):
        r=math.radians(a);p=v-c;q=np.stack([p[:,0]*math.cos(r)+p[:,2]*math.sin(r),p[:,1],-p[:,0]*math.sin(r)+p[:,2]*math.cos(r)],1)+c
        t=BVHTree.FromPolygons(q.tolist(),[(i,i+1,i+2) for i in range(0,len(q),3)],epsilon=0)
        for i,e in O:
            ov=t.overlap(tree(i,e['v']))
            if ov:hit.setdefault(e['name'],[]).append((round(float(a)),len(ov)))
    print(d['h'],d['door'],'门底 %.4f 门顶 %.3f'%(y0,y1),'开 %g'%d['turn'])
    for k,L in hit.items():
        e=next(e for e in I if e['name']==k and e['h']==d['h']);print('    切到',k,'角度 %d..%d'%(L[0][0],L[-1][0]),'共',len(L),'次 顶高 %.4f'%e['v'][:,1].max())
