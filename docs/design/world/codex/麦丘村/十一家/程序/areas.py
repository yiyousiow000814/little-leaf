# areas.py HID…：院子模型盖住了哪些地方。ground=全部地面（旧地形照这条边切掉），inner=院子里面（旧石板、旧篱笆、旧杂物拿掉）
import json,struct,sys,numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
for H in map(int,sys.argv[1:]):
    d=open(f'/tmp/gt/mqyard/院子_{H}.glb','rb').read();n=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+n]);B=d[28+n:]
    def acc(k):
        a=j['accessors'][k];b=j['bufferViews'][a['bufferView']];c={'VEC3':3,'SCALAR':1}[a['type']];t={5126:'f4',5125:'u4',5123:'u2'}[a['componentType']]
        return np.frombuffer(B,t,a['count']*c,b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
    R={'ground':[],'inner':[]}
    for nd in j['nodes']:
        if 'mesh' not in nd or 'colonly' in nd['name'] or '大门' in nd['name']:continue
        T=np.array(nd.get('translation',[0,0,0]))
        for p in j['meshes'][nd['mesh']]['primitives']:
            m=j['materials'][p['material']]['name'] if 'material' in p else ''
            if not m or not any(k in m for k in('草','石板','墙','补边','台阶')):continue
            A=(acc(p['attributes']['POSITION'])+T)[acc(p['indices']).reshape(-1,3)];N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);A=A[abs(N[:,1])>.3*np.linalg.norm(N,axis=1)+1e-9]
            P=[Polygon(a).buffer(.004) for a in A[:,:,[0,2]]];R['ground']+=P
            if '外面' not in m:R['inner']+=P
    bh=[b for b in json.load(open('/tmp/mq/麦丘村.json')) if b['编号']==H][0];q=bh['位置'];o,r,i=map(np.array,(q['门面正中'],q['往右'],q['往屋里']))
    for a,c,e,f in [(-bh['宽']/2,0,bh['宽']/2,bh['深'])]+[tuple(k['范围']) for k in bh['旁边的块']]:
        for k in R:R[k].append(Polygon([o+r*x+i*y for x,y in((a,c),(e,c),(e,f),(a,f))]).buffer(.05))
    O={}
    def nohole(g): # 中间有洞的，从洞心切开，变成几块没有洞的
        I=[i for i in g.interiors if Polygon(i).area>.05]
        if not I:return [Polygon(g.exterior)]
        c=Polygon(I[0]).centroid;x0,y0,x1,y1=g.bounds;out=[]
        for b in(Polygon([(x0-1,y0-1),(c.x,y0-1),(c.x,y1+1),(x0-1,y1+1)]),Polygon([(c.x,y0-1),(x1+1,y0-1),(x1+1,y1+1),(c.x,y1+1)])):
            k=g.intersection(b)
            for q in ([k] if k.geom_type=='Polygon' else list(getattr(k,'geoms',[]))):
                if q.geom_type=='Polygon' and q.area>.02:out+=nohole(q)
        return out
    for k,P in R.items():
        U=unary_union(P).buffer(.15).buffer(-.17 if k=='ground' else -.15);G=[U] if U.geom_type=='Polygon' else list(U.geoms)
        O[k]=[np.array(Polygon(g.exterior).simplify(.01).exterior.coords)[:-1].round(3).tolist() for g0 in G if g0.area>.5 for g in nohole(g0)]
    b=json.load(open(f'/tmp/gt/mqyard/platform_{H}.json'));print(H,{k:(len(v),round(sum(Polygon(q).area for q in v),1),sum(map(len,v))) for k,v in O.items()})
    json.dump(O,open(f'/tmp/n/g9/mqyard/areas_{H}.json','w'))
