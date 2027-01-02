import json,glob,os,collections,math,pickle
C='/home/user/little-leaf/docs/design/world/codex/'
R=lambda c:json.dumps(c)
def key(f):
    q=f['properties'];g=f['geometry'];k=q.get('kind')
    return (k,round(q.get('angle') or 0,2) if g['type']=='Point' else 0,R(g['coordinates'][:2] if g['type']=='Point' else g['coordinates']))
T=collections.defaultdict(collections.Counter);D=collections.defaultdict(lambda:[set(),set()])
for n in('小物件','线状物','地块','房子','铁路','路面','水面','道路'):
    for f in sorted(glob.glob('/tmp/f0/*/地图/'+n+'.geojson')+glob.glob('/tmp/f0/城外/格子/*/'+n+'.geojson')):
        p=f[len('/tmp/f0/'):].rsplit('/',1)[0];h=C+p+'/'+n+'.geojson'
        if not os.path.exists(h):print('no',h);continue
        a=json.load(open(f))['features'];b=json.load(open(h))['features']
        if n=='房子':
            A={x['properties']['id']:x for x in a};B={x['properties']['id']:x for x in b}
            for i in B:
                if i not in A or A[i]['geometry']!=B[i]['geometry']:D[n][1].add(i);T[n][p]+=1
            continue
        A=collections.Counter(map(key,a));B=collections.Counter(map(key,b))
        for x in A-B:D[n][0].add(x)
        for x in B-A:D[n][1].add(x)
for n in D:
    o,w=D[n];both=o&w;o-=both;w-=both
    if n=='房子':print(n,len(w),dict(T[n]));continue
    print(n,'去',len(o),collections.Counter(x[0] for x in o).most_common(25),'\n   加',len(w),collections.Counter(x[0] for x in w).most_common(40))
pickle.dump({k:v for k,v in D.items()},open('/tmp/xk/resid.pkl','wb'))
