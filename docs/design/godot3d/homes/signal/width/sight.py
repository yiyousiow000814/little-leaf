"""Cast light-disc sightlines through the running scene's detailed near geometry."""
from pathlib import Path
from collections import defaultdict
import csv,sys,json,math
import numpy as np
from scipy.spatial import cKDTree
cfg=json.loads(Path("game/terrain/places/signal_moves.json").read_bytes())["sites"]
folder=Path(sys.argv[1])
source='sight'
# The high day image on the steep Cloud hills used a 1.67 m eye on
# ground measured from world.height_at rather than from the pole.
captured={56:(486.9455,486.5353),42:(18.64104,18.61132)}
poses=np.array([p[:3] for p in cfg])
index=cKDTree(poses)
obstacles=defaultdict(list)
buf=np.memmap(folder/(source+'.bin'),'<f4','r')
with (folder/(source+'.csv')).open() as fp:
    for zone,tag,b,n,has_card in csv.reader(fp):
        m=int(n);off=int(b)//4
        v=buf[off:off+3*m].reshape(-1,3,3)
        radius=None
        if int(has_card):
            c=buf[off+3*m:off+7*m].reshape(-1,3,4)
            radius=np.linalg.norm(c[:,0,:2],axis=1)
        lo=v.min((0,1));hi=v.max((0,1))
        for j in index.query_ball_point((lo+hi)*.5,17+np.linalg.norm(hi-lo)*.5):
            loc=poses[j]
            if np.any(lo>loc+[16,10,16]) or np.any(hi<loc-[16,6,16]):continue
            keep=np.all(v.max(1)>=loc-[16,6,16],axis=1)&np.all(v.min(1)<=loc+[16,10,16],axis=1)
            if keep.any():obstacles[j+1].append((tag,v[keep].astype(float),None if radius is None else radius[keep]))

def shoot(parts,eye,spot):
    vec=spot-eye
    length=np.linalg.norm(vec)
    vec/=length
    lo=np.minimum(spot,eye)-.01;hi=np.maximum(spot,eye)+.01
    out=set()
    for tag,v,rad,bmin,bmax in parts:
        if rad is not None:
            rel=v[:,0,:]-eye
            d=rel@vec
            if np.any((d>0)&(d<length)&(np.linalg.norm(rel-d[:,None]*vec,axis=1)<rad)):out.add(tag+'*')
            continue
        ok=np.all(bmin<=hi,axis=1)&np.all(bmax>=lo,axis=1)
        if not ok.any():continue
        tv=v[ok]
        e0=tv[:,1]-tv[:,0]
        e1=tv[:,2]-tv[:,0]
        h=np.cross(vec,e1)
        dot=lambda a,b:np.einsum('ij,ij->i',a,b)
        det=dot(e0,h)
        inv=np.divide(1.,det,out=np.zeros_like(det),where=np.abs(det)>1.e-9)
        dist=eye-tv[:,0]
        u=inv*dot(dist,h)
        q=np.cross(dist,e0)
        w=inv*(q@vec)
        t=inv*dot(e1,q)
        if np.any((u>=0)&(w>=0)&(u+w<=1)&(t>.01)&(t<length-.01)):out.add(tag)
    return out

def onroad(parts,eye,offset):
    levels=[]
    for tag,v,rad,a,b in parts:
        if not '/streets' in tag:continue
        keep=(a[:,0]<=eye[0])&(a[:,2]<=eye[2])&(b[:,0]>=eye[0])&(b[:,2]>=eye[2])
        if not keep.any():continue
        p,q,r=v[keep,0],v[keep,1],v[keep,2]
        e=q-p;g=r-p;d=eye-p
        cross=lambda u,v:u[:,0]*v[:,2]-u[:,2]*v[:,0]
        det=cross(e,g)
        inv=np.divide(1.,det,out=np.zeros_like(det),where=np.abs(det)>1e-8)
        u=cross(d,g)*inv;w=cross(e,d)*inv
        inside=(u>=0)&(w>=0)&(u+w<=1)&(inv!=0)
        levels.extend((p[:,1]+u*e[:,1]+w*g[:,1])[inside].tolist())
    if levels:eye[1]=min(levels,key=lambda y:abs(y+offset-eye[1]))+offset
    return eye

def probes(i,p,parts):
    x,y,z,yaw,style=p
    c,s=math.cos(yaw),math.sin(yaw)
    basis=np.array([[c,0,-s],[0,1,0],[s,0,c]])
    loc=np.array([x,y,z])
    to=lambda a,h,b:np.array([a,h,b])@basis+loc
    cross={'星川':(2.48,2.24),'剧场街':(2.48,2.24),'云端城市':(2.42,2.18),'沙漠绿洲':(2.34,2.10),'白鹤城':(2.40,2.16)}[style.split('_')[0]]
    yield 'walk',onroad(parts,to(4.,1.67,0.),1.67),[to(.09,h,0.)for h in cross]
    if '行人'in style:return
    lighting={'星川':(3.89,3.49,3.08),'剧场街':(3.89,3.40,2.92),'云端城市':(3.94,3.46,2.98),'沙漠绿洲':(3.92,3.46,3.),'白鹤城':(3.87,3.41,2.95)}[style.split('_')[0]]
    for arm in ([False,True]if '横臂'in style else [False]):
        overhead='横臂'in style
        offset=2.05 if overhead else 0.
        target=[to(3.98 if arm else 0,h+(2.48 if arm else 0.),.30 if style=="云端城市" else .1 if arm else .14) for h in lighting]
        tag='arm_' if arm else ''
        for idx,(name,d) in enumerate((('day',9. if overhead else 6.2),('face',4.3 if overhead else 3.25),('lane',12.),('inner',12.))):
            eye=to((offset+d*.29) if idx<2 else (4.3 if overhead else 2.1)+(1.4 if idx==3 else 0.),1.67 if idx<2 else 1.35,d)
            onroad(parts,eye,1.67 if idx<2 else 1.35)
            if i in captured and idx<2:eye[1]=captured[i][idx]
            yield tag+name,eye,target
        if i==56:
            yield "middle",onroad(parts,to(4.27,1.35,12.),1.35),target
data=[]
for i,p in enumerate(cfg,1):
    parts=[(k,v,rad,v.min(1),v.max(1))for k,v,rad in obstacles[i]]
    for label,eye,points in probes(i,p,parts):
        hits=[shoot(parts,eye,target) for target in points]
        row=[i,label,*np.round(eye,4),len(points),sum(bool(e)for e in hits),'|'.join(sorted(set.union(*hits)))]
        if row[-2]:print(i,label,row[-2:])
        data.append(row)
with (folder/(source+'_cast.csv')).open('w',newline='',encoding='utf-8-sig')as fp:
    wr=csv.writer(fp,lineterminator='\n')
    wr.writerow(['id','view','camera_x','camera_y','camera_z','centres','blocked','intersect'])
    wr.writerows(data)
print('Checked',len(data),'views',sum(q[5]for q in data),'rays')
