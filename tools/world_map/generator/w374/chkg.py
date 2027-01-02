import pickle,sys,collections,math
from shapely.geometry import *;from shapely.strtree import STRtree
d=pickle.load(open(sys.argv[1],'rb'));W=d['W'];B=W['blds'];G={i:v for i,v in d['gates'].items() if v[1] in('cut','mouth','bay')}
print(collections.Counter(v[1] for v in d['gates'].values()));print({k:type(v) for k,v in W.items()})
pt=W['pts'];bi=list(B);bt=STRtree([B[i]['g'] for i in bi]);rd=[g for v in W['surf']['m'].values() for g in v];rt=STRtree(rd);wt=STRtree(W['surf']['w'])
gt=[p for p in pt if p[0][:6]=='cgate_'];gT=STRtree([Point(p[1:3]) for p in gt]);cars=[p for p in pt if p[0] in('car','cars','van','truck','minitruck','kei')]
ct=STRtree([Point(p[1:3]) for p in cars]);c=collections.Counter();bad=[]
for i,v in G.items():
    m=v[-1];k=[int(j) for j in gT.query(Point(m),'dwithin',distance=.6)]
    if not k:c['no gate point']+=1;bad.append((i,v[0],'none'));continue
    p=gt[k[0]];w=3.5*(p[4] or 1);a=p[3];L=LineString([(p[1]-math.cos(a)*w/2,p[2]-math.sin(a)*w/2),(p[1]+math.cos(a)*w/2,p[2]+math.sin(a)*w/2)])
    if any(B[bi[int(j)]]['g'].buffer(-.1).intersects(L) for j in bt.query(L)):c['house']+=1;bad.append((i,v[0],'house'))
    if any(rd[int(j)].buffer(-.1).intersects(L) for j in rt.query(L)):c['road']+=1;bad.append((i,v[0],'road'))
    if any(LineString([(cars[int(j)][1]-math.cos(cars[int(j)][3])*2,cars[int(j)][2]-math.sin(cars[int(j)][3])*2),(cars[int(j)][1]+math.cos(cars[int(j)][3])*2,cars[int(j)][2]+math.sin(cars[int(j)][3])*2)]).buffer(.8).intersects(L) for j in ct.query(L.buffer(4))):c['car']+=1;bad.append((i,v[0],'car'))
    if len(gT.query(Point(m),'dwithin',distance=6))>1:c['double']+=1;bad.append((i,v[0],'double',[(gt[int(j)][0],round(math.dist(gt[int(j)][1:3],m),1)) for j in gT.query(Point(m),'dwithin',distance=6)]))
    if any(W['surf']['w'][int(j)].buffer(-.3).intersects(L) for j in wt.query(L)):c['pave']+=1
print(len(G),c);print(bad[:40]);print(set(p[0] for p in pt if 'car' in p[0]))
