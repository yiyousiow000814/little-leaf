# the batch into the folder: python3 folder2.py b4.pkl [dry]
import pickle,json,sys,glob,math,collections,os
import shapely;from shapely.geometry import shape,mapping,Point,box
from shapely import wkb;from shapely.strtree import STRtree
C='/home/user/little-leaf/docs/design/world/codex/';dry=len(sys.argv)>2
d0=pickle.load(open(sys.argv[2],'rb'));d=pickle.load(open(sys.argv[1],'rb'));W=d['W'];BL=W['blds'];G={i for i,v in d['gates'].items() if v[1] in('cut','mouth','bay')}|set(d.get('leaf',()))
dry=len(sys.argv)>3;W0=d0['W'];b0={'a':[(x['k'],x['g'].wkb) for x in W0['areas']],'l':[(x['k'],x['l'].wkb) for x in W0['lines']]};R=lambda v:round(float(v),2)
def rc(c):return [rc(x) for x in c] if len(c) and isinstance(c[0],(list,tuple)) else [R(c[0]),R(c[1])]
def gj(g):
    m=mapping(g);return {'type':m['type'],'coordinates':rc(m['coordinates'])}
def diff(a,b):
    A=collections.Counter(a);B=collections.Counter(b);return list((A-B).elements()),list((B-A).elements())
key=lambda l,g:[(x['k'],x[g].wkb) for x in l]
ga,na=diff(b0['a'],key(W['areas'],'g'));gl,nl=diff(b0['l'],key(W['lines'],'l'))
P0=collections.Counter(tuple(p)[:5] for p in W0['pts']);P1=collections.Counter(tuple(p)[:5] for p in W['pts']);mvp={tuple(a)[:5]:(tuple(b)[:5] if b else None) for a,b in d['pairs']}
newp={b for b in mvp.values() if b};gp=[p for p in (P0-P1).elements() if p not in mvp];np_=[p for p in (P1-P0).elements() if p not in newp]
print('areas',len(ga),len(na),'lines',len(gl),len(nl),'pts',len(gp),len(np_),'moved',len(mvp))
GG=lambda l:[(k,wkb.loads(w)) for k,w in l]
ga,na,gl,nl=map(GG,(ga,na,gl,nl))
def wr(fn,v):
    if not dry:open(fn,'w').write(json.dumps(v,ensure_ascii=False,separators=(',',':')))
MISS=[];CLIP=[];LP={};MISS=[];tot=collections.Counter();ZG={i:BL[i]['g'].buffer(24) for i in G}
for fn in sorted(glob.glob(C+'*/地图/房子.geojson')):
    p=fn.split('/')[-3];D=C+p+'/地图/'
    if p=='贝壳岛':continue
    ids=[f['properties']['id'] for f in json.load(open(fn))['features'] if f['properties']['id'] in G];st=collections.Counter(homes=len(ids))
    if ids:
        zt=STRtree([ZG[i] for i in ids]);near=lambda g:len(zt.query(g,predicate='intersects'))>0
        for n,gone,new in(('地块',ga,na),('线状物',gl,nl)):
            F=json.load(open(D+n+'.geojson'));fs=F['features'];gs=[shape(f['geometry']) for f in fs];t=STRtree(gs);dead=set()
            for k,g in gone:
                if not near(g):continue
                c=[int(j) for j in t.query(g.centroid.buffer(g.length*.5+.5)) if fs[int(j)]['properties']['kind']==k and int(j) not in dead and abs(gs[int(j)].length-g.length)<.3+.02*g.length and gs[int(j)].hausdorff_distance(g)<.3]
                if not c:
                    j=[((gs[int(j)].intersection(g).area if n=='地块' else gs[int(j)].intersection(g.buffer(.15)).length),int(j)) for j in t.query(g.buffer(.2),predicate='intersects') if fs[int(j)]['properties']['kind']==k and int(j) not in dead]
                    if j and max(j)[0]>.6*(gs[max(j)[1]].area if n=='地块' else gs[max(j)[1]].length):c=[max(j)[1]]
                if c:dead.add(c[0]);st[n+'-']+=1
                else:st[n+'没找到']+=1;MISS.append((p,n,k,round(g.centroid.x),round(g.centroid.y),round(g.length,1)))
            for f in fs:LP.setdefault(f['properties']['kind'],dict(f['properties']))
            o=[f for j,f in enumerate(fs) if j not in dead]
            for k,g in new:
                if near(g):o.append(dict(type='Feature',properties=dict(LP.get(k,{'kind':k})) if n=='线状物' else {'kind':k},geometry=gj(g)));st[n+'+']+=1
            F['features']=o;wr(D+n+'.geojson',F)
    F=json.load(open(D+'小物件.geojson'));fs=F['features'];t=STRtree([Point(f['geometry']['coordinates'][:2]) for f in fs]);dead=set()
    def find(q,r=.12):
        c=[int(j) for j in t.query(Point(q[1:3]),'dwithin',distance=r) if fs[int(j)]['properties']['kind']==q[0] and int(j) not in dead];return c[0] if c else None
    X0=t.geometries;ext=box(*shapely.total_bounds(X0)).buffer(1) if len(fs) else None
    done=set()
    for a,b in mvp.items():
        if ext is None or not ext.contains(Point(a[1:3])):continue
        j=find(a)
        if j is None or j in done:continue
        if b is None:dead.add(j);st['收进店里']+=1
        else:fs[j]['geometry']['coordinates'][:2]=[R(b[1]),R(b[2])];done.add(j);st['挪位']+=1
    if ids:
        for q in gp:
            if near(Point(q[1:3])):
                j=find(q)
                if j is None:st['点没找到']+=1
                else:dead.add(j);st['点-']+=1
    fs=[f for j,f in enumerate(fs) if j not in dead]
    if ids:
        for q in np_:
            if near(Point(q[1:3])):fs.append(dict(type='Feature',properties=dict(kind=q[0],angle=round(float(q[3]),3),scale=q[4]),geometry=dict(type='Point',coordinates=[R(q[1]),R(q[2])])));st['点+']+=1
    F['features']=fs
    if len(dead) or len(done) or ids:wr(D+'小物件.geojson',F)
    if p=='小叶镇' and d.get('leaf'):
        mv={i:(BL[i]['door'][0]-W0['blds'][i]['door'][0],BL[i]['door'][1]-W0['blds'][i]['door'][1]) for i in(1048,1050,1051)}
        F=json.load(open(fn))
        for f in F['features']:
            q=f['properties'];i=q['id']
            if i in mv:
                f['geometry']=gj(BL[i]['g']);q['door']=[R(v) for v in BL[i]['door'][:2]]
                for r,n in zip(q['parts'],BL[i]['parts']):r['x'],r['y'],r['w'],r['d']=[round(float(v),1) for v in n[:4]]
        wr(fn,F);h=D.replace('/地图/','/房子设计/房子/')+'没有街名.json';raw=open(h).read();N=json.loads(raw)
        for r in N:
            i=r['编号']
            if i in mv:
                m=r['位置']['门面正中'];r['位置']['门面正中']=[R(m[0]+mv[i][0]),R(m[1]+mv[i][1])]
                if i==1048:r['先不要做']='前面窄的那段缩短 3.6 米，后面不动。房间和窗跟着重排，新的平面和窗会另外交过来，在那以前这一家只看 地图/房子.geojson 的外形。这里没有车库。'
                if i!=1048:r['门前空地']={1050:3.0,1051:2.6}[i]
        if not dry:open(h,'w').write(json.dumps(N,ensure_ascii=False,separators=None if '": ' in raw[:80] else (',',':')))
    if p=='小叶镇' and d.get('leaf'):
        s=json.load(open(D+'停车和过马路.json'));q=next(z for z in s['停车'] if abs(z['x']-8919.4)<.2 and abs(z['y']-7223.2)<.2);k=min(s['停车场和停车楼'],key=lambda z:math.dist((z['x'],z['y']),(q['x'],q['y'])));print('1048 parks at',k);q.update(x=round(k['x'],1),y=round(k['y'],1),停在=k['名'],走=round(1.25*math.dist((k['x'],k['y']),BL[1048]['door'][:2])));wr(D+'停车和过马路.json',s)
    print(p,dict(st));tot.update(st)
print(dict(tot));print(collections.Counter(m[:3] for m in MISS).most_common(12))
