# 每扇院门能开几度：用模型里真正的碰撞，不用数字表。车停在格子最里面
import sys,json,math,struct;import numpy as np
src=open('院门_读模型.py').read().split("out={}")[0];exec(src)
from shapely import STRtree,union_all
off=20+n+8;bb=b[off:]
def acc(k):
    a=A[k];v=g['bufferViews'][a['bufferView']];ty={5123:'u2',5125:'u4',5126:'f4',5121:'u1',5122:'i2'}[a['componentType']];c={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
    return np.frombuffer(bb,ty,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c).astype(float if c>1 else int)
T=[]
for x in N:
    if x['name'].endswith('-colonly') and '大门' not in x['name']:
        for p in g['meshes'][x['mesh']]['primitives']:
            T.append((acc(p['attributes']['POSITION'])+np.array(x.get('translation',[0,0,0])))[acc(p['indices'])[:,0]].reshape(-1,3,3))
T=np.concatenate(T);print('三角',len(T))
lo=T[:,:,1].min(1);hi=T[:,:,1].max(1);cen=T[:,:,[0,2]].mean(1)
def clip(t,y0,y1): # 三角形夹在两个高度之间的部分投影
    P=list(t)
    for s,y in((1,y0),(-1,y1)):
        Q=[]
        for i in range(len(P)):
            a_,c_=P[i],P[(i+1)%len(P)];da,dc=s*(a_[1]-y),s*(c_[1]-y)
            if da>=0:Q.append(a_)
            if da*dc<0:Q.append(a_+(c_-a_)*da/(da-dc))
        P=Q
        if not P:return None
    q=[(p[0],p[2]) for p in P];return LineString(q+[q[0]]) if len(q)>1 else None
def near(t,R=3):
    m=(hi>t[1]+.3)&(lo<t[1]+.95)&(np.abs(cen[:,0]-t[0])<R+4)&(np.abs(cen[:,1]-t[2])<R+4)
    return [q for q in(clip(z,t[1]+.3,t[1]+.95) for z in T[m]) if q is not None]
SM=(3.3,1.6)
def sweep(x,carpoly):
    q=G[int(x['name'][2:].split('_')[0])];f=q['朝街'];t=x['translation'];r=x['rotation'];yaw=2*math.atan2(r[1],r[3]);L=A[g['meshes'][x['mesh']]['primitives'][0]['attributes']['POSITION']]['max'][0]+.02
    s=1 if (math.cos(yaw+math.pi/2)*-f[0]-math.sin(yaw+math.pi/2)*-f[1])>0 else -1
    ob=union_all(near(t));best=-1;why=None
    for a in range(0,91,3):
        y=yaw+s*math.radians(a);u=(math.cos(y),-math.sin(y));seg=LineString([(t[0]+u[0]*.2,t[2]+u[1]*.2),(t[0]+u[0]*(L-.03),t[2]+u[1]*(L-.03))]).buffer(.03,cap_style=2)
        if carpoly is not None and seg.intersects(carpoly):why='车';break
        if a and seg.intersects(ob):why='墙';break
        best=a
    return s,best,why,L
if __name__=='__main__':
    R={}
    exec(open('/tmp/x/depth.py').read().split('res=[]')[1].split("    print(*res")[0].replace('for i,q','res=[]\nfor i,q',1).replace("in leaf:continue","in leaf:continue")) if 0 else None
    for x in N:
        if not x['name'].startswith('大门') or '碰撞' in x['name']:continue
        i=int(x['name'][2:].split('_')[0]);q=G[i];p=q['柱子'];m=((p[0][0]+p[1][0])/2,(p[0][1]+p[1][1])/2);f=q['朝街'];car=None;dep=None
        if q['种类']!='bgate':
            bs=[]
            for k,c in enumerate(d['车位']):
                P_=Polygon(c['外圈']).buffer(0);r=P_.distance(Point(m[0]-f[0],m[1]-f[1]))
                if r<1.2 and abs(c['高']-q['地高'])<1:bs.append((r,k))
            # 车往里能放多深：从门线往里一步一步试，车不碰墙
            ob=union_all(near([m[0]-f[0]*3,q['地高'],m[1]-f[1]*3],6))
            lim=None
            pl=union_all([Polygon(z['外圈']).buffer(.05) for z in d['平台']+[dict(外圈=c['外圈']) for c in d['车位']]] )if 0 else None
            mxd=max([max(-((X-m[0])*f[0]+(Y-m[1])*f[1]) for X,Y in d['车位'][k]['外圈']) for r,k in bs],default=0)
            a=math.degrees(math.atan2(-f[1],-f[0]))
            for ln,wd in((4.3,1.85),SM):
                c_=None
                back=mxd-.25
                if back-ln>.3:
                    cc=back-ln/2;c_=translate(rotate(Polygon([(-ln/2,-wd/2),(ln/2,-wd/2),(ln/2,wd/2),(-ln/2,wd/2)]),a,origin=(0,0)),m[0]-f[0]*cc,m[1]-f[1]*cc)
                    R.setdefault(x['name'],[]).append((ln,round(back-ln,2))+sweep(x,c_)[:3])
        R.setdefault(x['name'],[]).append(('空',0)+sweep(x,None)[:3])
    json.dump(R,open('/tmp/x/gates2.json','w'),ensure_ascii=False)
    for k,v in R.items():print(k,v)
