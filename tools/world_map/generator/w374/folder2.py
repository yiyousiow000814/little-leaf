# the batch into the folder: python3 folder2.py b4.pkl [dry]
import pickle,json,sys,glob,math,collections,os
from shapely.geometry import shape,mapping,Point
from shapely import wkb;from shapely.strtree import STRtree
C='/home/user/little-leaf/docs/design/world/codex/';dry=len(sys.argv)>2
d=pickle.load(open(sys.argv[1],'rb'));W,b0=d['W'],d['before'];BL=W['blds'];mv={i:(BL[i]['door'][0]-b0['b'][i][1][0],BL[i]['door'][1]-b0['b'][i][1][1]) for i in d['moved']}
place={r[1]:r[0] for r in d['rows']};R=lambda v:round(float(v),2)
def rc(c):return [rc(x) for x in c] if len(c) and isinstance(c[0],(list,tuple)) else [R(c[0]),R(c[1])]
def gj(g):
    m=mapping(g);return {'type':m['type'],'coordinates':rc(m['coordinates'])}
def diff(a,b):
    A=collections.Counter(a);B=collections.Counter(b);return list((A-B).elements()),list((B-A).elements())
key=lambda l,g:[(x['k'],x[g].wkb) for x in l]
ga,na=diff(b0['a'],key(W['areas'],'g'));gl,nl=diff(b0['l'],key(W['lines'],'l'));gp,np_=diff([p[:5] for p in b0['p']],[tuple(p)[:5] for p in W['pts']])
gw,nw=diff(b0['w'],[g.wkb for g in W['surf']['w']])
print('areas -%d +%d lines -%d +%d pts -%d +%d walk -%d +%d'%tuple(map(len,(ga,na,gl,nl,gp,np_,gw,nw))))
G=lambda l:[(k,wkb.loads(w)) for k,w in l]
ga,na,gl,nl=map(G,(ga,na,gl,nl));gw=[wkb.loads(w) for w in gw];nw=[wkb.loads(w) for w in nw]
print('points gone',collections.Counter(p[0] for p in gp).most_common(14));print('points new',collections.Counter(p[0] for p in np_).most_common(14));print('lines new',collections.Counter(k for k,_ in nl).most_common(9))
def wr(fn,v):
    if not dry:open(fn,'w').write(json.dumps(v,ensure_ascii=False,separators=(',',':')))
MISS=[];CLIP=[];LP={};done=collections.Counter();byp=collections.defaultdict(list)
for fn in glob.glob(C+'*/地图/房子.geojson'):
    for f in json.load(open(fn))['features']:
        if f['properties']['id'] in mv:byp[fn.split('/')[-3]].append(f['properties']['id'])
for p,ids in sorted(byp.items()):
    D=C+p+'/地图/';F={n:json.load(open(D+n+'.geojson')) for n in('房子','地块','线状物','小物件','路面')};st=collections.Counter()
    Z=[BL[i]['g'].buffer(30) for i in ids];zt=STRtree(Z);near=lambda g:len(zt.query(g,predicate='intersects'))>0
    for f in F['房子']['features']:
        q=f['properties'];i=q['id']
        if i in mv and i in ids:
            f['geometry']=gj(BL[i]['g']);q['door']=[R(v) for v in BL[i]['door'][:2]]
            for r in q['parts']:r['x']=round(r['x']+mv[i][0],1);r['y']=round(r['y']+mv[i][1],1)
            st['houses']+=1
    for n,gone,new,kk in(('地块',ga,na,'kind'),('线状物',gl,nl,'kind')):
        fs=F[n]['features'];gs=[shape(f['geometry']) for f in fs];t=STRtree(gs);dead=set()
        for k,g in gone:
            if not near(g):continue
            c=[int(j) for j in t.query(g.centroid.buffer(g.length*.5+.5)) if fs[int(j)]['properties'][kk]==k and int(j) not in dead and abs(gs[int(j)].length-g.length)<.3+.02*g.length and gs[int(j)].hausdorff_distance(g)<.3]
            if not c and n=='地块':
                j=[(gs[int(j)].intersection(g).area,int(j)) for j in t.query(g,predicate='intersects') if fs[int(j)]['properties'][kk]==k and int(j) not in dead]
                if j and max(j)[0]>.5*min(g.area,gs[max(j)[1]].area):
                    c=[max(j)[1]]
                    if g.area>1500:CLIP.append(gs[c[0]])
            if c:dead.add(c[0]);st[n+'-']+=1
            else:st[n+'没找到']+=1;MISS.append((p,n,k,round(g.centroid.x),round(g.centroid.y),round(g.area),round(g.length,1),min([(round(gs[int(j)].hausdorff_distance(g),2),fs[int(j)]['properties'][kk],round(gs[int(j)].area)) for j in t.query(g.centroid.buffer(4))],default=None)))
        o=[f for j,f in enumerate(fs) if j not in dead]
        for f in fs:LP.setdefault(f['properties'][kk],{a:b for a,b in f['properties'].items()})
        for k,g in new:
            if g.area>1500:
                q=[z for z in CLIP if z.intersection(g).area>.5*z.area]
                if q:g=g.intersection(q[0])
            if near(g):o.append(dict(type='Feature',properties=dict(LP.get(k,{'kind':k})) if n=='线状物' else {'kind':k},geometry=gj(g)));st[n+'+']+=1
        F[n]['features']=o
    fs=F['小物件']['features'];t=STRtree([Point(f['geometry']['coordinates'][:2]) for f in fs]);dead=set()
    for q in gp:
        if not near(Point(q[1:3])):continue
        c=[int(j) for j in t.query(Point(q[1:3]),'dwithin',distance=.12) if fs[int(j)]['properties']['kind']==q[0] and int(j) not in dead]
        if c:dead.add(c[0]);st['点-']+=1
        else:st['点没找到 '+q[0]]+=1
    fs=[f for j,f in enumerate(fs) if j not in dead]
    for q in np_:
        if near(Point(q[1:3])):fs.append(dict(type='Feature',properties=dict(kind=q[0],angle=round(float(q[3]),3),scale=q[4]),geometry=dict(type='Point',coordinates=[R(q[1]),R(q[2])])));st['点+']+=1
    F['小物件']['features']=fs
    # pavement: what was added and taken near the homes
    from shapely.ops import unary_union
    z=unary_union(Z);loc=lambda l:unary_union([g.intersection(z) for g in l if g.intersects(z)]);a,b=loc(gw),loc(nw)
    add=[g for g in getattr(b.difference(a),'geoms',[b.difference(a)]) if g.area>.05];rem=a.difference(b)
    if add or rem.area>.05:
        fs=F['路面']['features'];gs=[shape(f['geometry']) for f in fs]
        for g in add:
            c=min((j for j in range(len(gs)) if '人行' in str(fs[j]['properties'])),key=lambda j:gs[j].distance(g),default=None)
            if c is None or gs[c].distance(g)>.6:st['人行道无处接']+=1;continue
            gs[c]=gs[c].union(g.buffer(.02)).buffer(0);fs[c]['geometry']=gj(gs[c]);st['人行道+']+=1
        if rem.area>.05:
            for c in range(len(gs)):
                if '人行' in str(fs[c]['properties']) and gs[c].intersection(rem).area>.05:gs[c]=gs[c].difference(rem.buffer(.01)).buffer(0);fs[c]['geometry']=gj(gs[c]);st['人行道-']+=1
        st['路面种类 '+'/'.join(sorted({str(f['properties'].get('material')) for f in fs}))]=1
    for n,v in F.items():wr(D+n+'.geojson',v)
    # cars
    s=json.load(open(D+'停车和过马路.json'));cars=STRtree([Point(q[1:3]) for q in W['pts'] if q[0][:3]=='car'] or [Point(0,0)]);
    oldc=[q for q in gp if q[0][:3]=='car'];newc=[q for q in np_ if q[0][:3]=='car'];used=set()
    for q in s['停车']:
        P=Point(q['x'],q['y']);h=min(ids,key=lambda i:b0['b'][i][0].distance(P))
        if any(P.distance(Point(c[1:3]))<.3 for c in oldc):
            c=[j for j,c in enumerate(newc) if j not in used and Point(c[1:3]).distance(P)<14]
            if c:j=min(c,key=lambda j:Point(newc[j][1:3]).distance(P));used.add(j);q['x'],q['y']=round(newc[j][1],1),round(newc[j][2],1);st['车']+=1
            else:st['车没地方']+=1
        elif b0['b'][h][0].buffer(.1).contains(P):q['x']=round(q['x']+mv[h][0],1);q['y']=round(q['y']+mv[h][1],1);st['车库里的车']+=1
    wr(D+'停车和过马路.json',s)
    # designs of the houses
    left=set(ids);gap={i:v for q,i,o,v,*_ in d['rows']}
    for fn in glob.glob(C+p+'/房子/*.json')+glob.glob(C+p+'/房子设计/房子/*.json'):
        raw=open(fn).read();N=json.loads(raw);L=N if isinstance(N,list) else N.get('房子',N);L=[v for v in L.values() if isinstance(v,dict)] if isinstance(L,dict) else L;ch=0
        for r in L:
            i=r.get('编号')
            if i in mv and i in left:
                if '位置' in r and '门面正中' in r['位置']:m=r['位置']['门面正中'];r['位置']['门面正中']=[R(m[0]+mv[i][0]),R(m[1]+mv[i][1])]
                else:st['没有位置']+=1
                if '门前空地' in r:r['门前空地']=R(gap[i])
                left.discard(i);ch=1
        if ch and not dry:open(fn,'w').write(json.dumps(N,ensure_ascii=False,separators=None if '": ' in raw[:80] else (',',':')))
    if left:st['没有房子设计']=len(left)
    print(p,dict(st));done.update(st)
print({k:v for k,v in done.items() if '路面' not in k})

print(*MISS,sep='\n')
