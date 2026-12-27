# can every car reach a road and every door a pavement? fences and houses are obstacles, gates are openings (after the checker's io_.py)
import math,numpy as np
from collections import defaultdict
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from multiprocessing import Pool
R=.25;T=400;MG=60;CARS={'car','car2','car_g','car_r','car_v','car_w','car_y','car_b'}
def tile(a):
    (i,j),g=a;x0,y0=i*T-MG,j*T-MG;n=int((T+2*MG)/R);f=lambda q:[((x-x0)/R,(y-y0)/R) for x,y in q]
    def im(k,poly=1):
        m=Image.new('L',(n,n));d=ImageDraw.Draw(m)
        for q in g.get(k,[]): d.polygon(f(q),fill=1)
        return np.asarray(m)>0
    m_=Image.new('L',(n,n));d=ImageDraw.Draw(m_)
    for q in g.get('W',[]): d.line(f(q),fill=1,width=2)
    for q in g.get('G',[]): d.line(f(q),fill=0,width=5)
    for q in g.get('B',[]): d.polygon(f(q),fill=1)
    ob=np.asarray(m_)>0;m=im('M');fw=im('F');dt=nd.distance_transform_edt(~ob)*R;o=[]
    for k,r,dest in(('D',.3,m|fw),('C',.75,m)):
        if not g.get(k): continue
        fr=dt>r;l,_=nd.label(fr,np.ones((3,3)));ok=set(np.unique(l[dest&fr]).tolist())-{0}
        for x,y,ix in g[k]:
            if not(i*T<=x<i*T+T and j*T<=y<j*T+T): continue
            a,b=int((x-x0)/R),int((y-y0)/R);rr=int((1.6 if k=='D' else 1.4)/R);s=set(np.unique(l[b-rr:b+rr+1,a-rr:a+rr+1]).tolist())-{0}
            if not s&ok: o.append((k,ix,round(x,1),round(y,1)))
    return o
def reach(W):
    G=defaultdict(lambda:defaultdict(list))
    def put(k,pts,v):
        xs=[p[0] for p in pts];ys=[p[1] for p in pts]
        for i in range(int((min(xs)-MG)//T),int((max(xs)+MG)//T)+1):
            for j in range(int((min(ys)-MG)//T),int((max(ys)+MG)//T)+1): G[i,j][k].append(v)
    xy=lambda c:[(p[0],p[1]) for p in c]
    for b in W['blds']:
        for g in getattr(b['g'],'geoms',[b['g']]): q=xy(g.exterior.coords);put('B',q,q)
    for l in W['lines']:
        if l['k'] in('fence','lowwall','hedge','mudwall','whitewall','wall2'): q=xy(l['l'].coords);put('W',q,q)
    for v in W['surf']['m'].values():
        for g in v: q=xy(g.exterior.coords);put('M',q,q)
    for g in W['surf']['w']: q=xy(g.exterior.coords);put('F',q,q)
    for ix,p in enumerate(W['pts']):
        k,x,y,a,f=str(p[0]),p[1],p[2],p[3],(p[4] if len(p)>4 else 1) or 1
        if k.startswith('cgate') or k in('bgate','fgate','gates'): h=(1.9 if k!='bgate' else .7)*f;c,s=math.cos(a),math.sin(a);put('G',[(x,y)],[(x-c*h,y-s*h),(x+c*h,y+s*h)])
        if k in CARS: put('C',[(x,y)],(x,y,ix))
    for i,b in enumerate(W['blds']):
        if b.get('door'): put('D',[b['door'][:2]],(float(b['door'][0]),float(b['door'][1]),i))
    J=[(k,dict(v)) for k,v in G.items() if v.get('C') or v.get('D')]
    with Pool(4) as p: return [x for v in p.imap_unordered(tile,J,4) for x in v]
