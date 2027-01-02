import json,pickle,numpy as np,math
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
from shapely.geometry import Point
from shapely.strtree import STRtree
from shapely.geometry import LineString
P=np.asarray(Image.open('/tmp/h/gamedata/高度图_16位.png')).astype(int);A='/mnt/project-files/story/店铺设计/房子里外设计/城外/给Codex/'
W=pickle.load(open('/tmp/bt/w370.pkl','rb'));B=W['blds']
L=json.load(open(A+'一楼_抬高.json'))['房子'];json.dump([[i,a,b] for i,_,a,b in L],open('/tmp/h/lift371.json','w'))
G=json.load(open('/tmp/h/gamedata/道路高度.json'));
R=G['道路'] if isinstance(G,dict) and '道路' in G else G
R=R if isinstance(R,list) else list(R.values());ln=[LineString([p[:2] for p in r['线形']]) for r in R if len(r['线形'])>1];tr=STRtree(ln)
ot=STRtree([b['g'] for b in B]);out={}
for i,_,a,f in L:
    if i in(13059,1963): continue
    g=B[i]['g'];x0,y0,x1,y1=g.bounds
    for r in range(int(y0//6)-2,int(y1//6)+3):
        for c in range(int(x0//6)-2,int(x1//6)+3):
            p=Point(c*6+3,r*6+3);d=g.distance(p)
            if d>9: continue
            if d>1 and (min((ln[k].distance(p) for k in tr.query(p.buffer(5))),default=9)<4 or any(k!=i for k in ot.query(p,predicate='within'))): continue
            h=P[r,c]/50-200;t=f-.05
            if d>3: t=h+(t-h)*(1-(d-3)/8)*.7
            if d<=3 and abs(h-t)>.1 or d>3 and abs(h-t)>.3:
                n=round((t+200)*50)
                if (r,c) not in out or d<out[r,c][1]: out[r,c]=(n,d)
json.dump([[r,c,int(P[r,c]),n] for (r,c),(n,_) in sorted(out.items())],open('/tmp/h/ground371.json','w'))
print(len(out),max(abs(P[k]-v[0])/50 for k,v in out.items()))
