# railways, third part: lines on one track share its tunnels and bridges; 枫林城 east end crosses the river on a bridge, its points stand on the bank
import sys,math,numpy as np;sys.path.insert(0,'/tmp/h')
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,substring
from shapely.strtree import STRtree
from railgeo import herm,rmin,tang
RL=W['rails'];TU=W['turnouts'];C9_=pickle.load(open('/tmp/h/coast9.pkl','rb'))
_mrg=lambda l,U:[substring(l,a,b) for a,b in U]
def iv(l,P):                                                    # pieces -> merged stretches along l
    I=sorted(tuple(sorted((l.project(Point(u.coords[0])),l.project(Point(u.coords[-1]))))) for u in P);O=[]
    for a,b in I:
        if O and a<=O[-1][1]+1.5: O[-1][1]=max(O[-1][1],b)
        else: O.append([a,b])
    return O
# ---- 枫林城: 10 (under the platform hall), 11 and 12 become one track before the river
g=lambda a,b,u,v:herm(a,(math.cos(u),math.sin(u)),b,(math.cos(v),math.sin(v)),60)
r10,r11,r12=RL[10],RL[11],RL[12];an=-math.atan(.2);an2=-math.atan(.126)
def west(l,x): return [c[:2] for c in l.coords if c[0]<x-1]
A12=west(r12['l'],24893);E12=[c[:2] for c in r12['l'].coords if c[0]>25080]
P=[tuple(q) for q in g((24893,7235.4),(24925,7233.0),0,an)];D0=(24965.,7225.0)
P+=[D0];P+=[tuple(q) for q in g((24972.,7223.6),(25004.,7218.0),an,an2)]
y1=E12[0];P+=[tuple(q) for q in g(P[-1],y1,an2,math.atan2(E12[1][1]-y1[1],E12[1][0]-y1[0]))][1:]
_c=A12+P+E12[1:];r12['l']=LineString([_c[k] for k in range(len(_c)) if k==0 or math.dist(_c[k],_c[k-1])>.05])
l12=r12['l'];s=l12.project(Point(24988,7220.5));t=l12.interpolate(s);u=tang(l12,s)
H=herm((24946,7223.),(1,0),(t.x,t.y),u,40);r11['l']=LineString(west(r11['l'],24946)+[tuple(q) for q in H]);print('11 joins 12 at',round(t.x,1),round(t.y,1),'r',round(rmin(H)))
l11=r11['l'];H0=herm((24897,7218.4),(1,0),(24942,7223.),(1,0),40);r10['l']=LineString(west(r10['l'],24897)+[tuple(q) for q in H0]);print('10 joins 11, r',round(rmin(H0)),'r12',round(rmin(np.array(l12.coords))))
for T in TU:
    if T['b']==10 and T['p'][0]>24900: T.update(m=11,p=(24942.,7223.),t=(-1.,0.),r=round(rmin(H0)),on='')
    if T['b']==11 and T['p'][0]>24900: T.update(m=12,p=(t.x,t.y),t=(-u[0],-u[1]),r=round(rmin(H)),on='')
r10['tn']=[substring(r10['l'],r10['l'].project(Point(24684,7218.4)),r10['l'].project(Point(24892,7218.4)))]
riv=unary_union([v for v in C9_['RIVS'] if v.distance(Point(25017,7219))<5]);w=l12.intersection(riv);w=max(getattr(w,'geoms',[w]),key=lambda v:v.length);a,b=sorted(l12.project(Point(w.coords[k])) for k in(0,-1));r12['br']=[substring(l12,a-4,b+4)];print('bridge',round(b-a+8),'m from',round(l12.interpolate(a-4).x),'to',round(l12.interpolate(b+4).x),'point to bridge',round(a-4-s))
_hf=np.load('/tmp/h/hf.npy');hz_=lambda x,y:float(_hf[int(y//6),int(x//6)])
for r in(r10,r11,r12):
    l=r['l'];S_=np.linspace(0,l.length,max(2,int(l.length/8)));Z=[]
    for v in S_:
        x=l.interpolate(v).x;o=float(np.interp(v,r['vs'],r['vz']));Z.append(o if x<24870 else float(np.interp(x,[24870,24900,25036,25100],[14.5,14.5,13.7,13.1])))
    K=[]
    for v in S_:
        p=l.interpolate(v);q=lambda k:any(z.distance(p)<1 for z in r.get(k) or []);K.append(6 if q('tn') else 4 if q('br') else 2)
    r.update(vs=S_,vz=np.array(Z),vg=np.array([hz_(*l.interpolate(v).coords[0]) for v in S_]),vk=np.array(K))
near=unary_union([LineString([c for c in r['l'].coords if c[0]>24885]).buffer(3.2) for r in(r10,r11,r12)]);n=len(PT)
PT[:]=[p for p in PT if not(24880<p[1]<25110 and 7190<p[2]<7245 and p[0] not in('signal',) and near.contains(Point(p[1:3])))];print('things off the new tracks',n-len(PT),'houses in the way',[b.get('k') for b in BL if b['g'].intersects(near) and b['g'].centroid.x>24890],'roads',[(r['c'],round(r['l'].intersection(near).length)) for r in RD if not r.get('gone') and r['c']!='ghost' and r['l'].intersects(near)])
# ---- one track, one tunnel, one bridge
n=0
for key in('tn','br'):
    Q=[(j,u) for j,r in enumerate(RL) if not r.get('gone') for u in (r.get(key) or [])];QT=STRtree([u for _,u in Q]);add={}
    for i,r in enumerate(RL):
        if r.get('gone'): continue
        l=r['l'];E=[]
        for k in QT.query(l,predicate='dwithin',distance=.45):
            j,u=Q[int(k)]
            if j==i: continue
            z=l.intersection(u.buffer(.45))
            E+=[v for v in getattr(z,'geoms',[z]) if v.geom_type=='LineString' and v.length>4]
        if E: add[i]=E
    for i,E in add.items():
        r=RL[i];l=r['l'];old=iv(l,r.get(key) or []);new=iv(l,(r.get(key) or [])+E);d=sum(b-a for a,b in new)-sum(b-a for a,b in old)
        if d>2:
            if key=='br' and r.get('bt'): 
                bt=[min(((abs(o[0]-a),q) for o,q in zip(old,r['bt'])),default=(0,0))[1] for a,b in new];r['bt']=bt
            r[key]=_mrg(l,new);n+=1;print(key,'line',i,r.get('n') or r.get('dep') or r.get('hub'),'+',round(d),'m at',[(round(l.interpolate((a+b)/2).x),round(l.interpolate((a+b)/2).y),round(b-a)) for a,b in new if not any(abs(a-c)<1.5 and abs(b-e)<1.5 for c,e in old)][:5])
            if 'vk' in r: r['vk']=np.array([(6 if key=='tn' else 4) if any(a-1<v<b+1 for a,b in new) and not any(a-1<v<b+1 for a,b in old) else k for v,k in zip(r['vs'],r['vk'])])
print('lines that got what they share',n)
