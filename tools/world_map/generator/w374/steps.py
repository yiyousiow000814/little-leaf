import json,glob,collections,csv
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
W={};pl={};O=collections.defaultdict(collections.Counter);door={}
K={'pottedtree','planter','flowerbed','barrel','bench','psign','round','herbs','blooms','potted','pots','pot','crate','table','stall','sandwich','aboard','parasol','umbtable','bikes','bike','biker','vending','mapboard','board','greens','tyres','stone','bush','flowerpot','washing','urn','woodpile','logs','icecrate','rack'}
kinds=collections.Counter()
for g in sorted(glob.glob('*/地图/房子.geojson')):
    p=g.split('/')[0];P=[]
    for f in json.load(open(g.replace('房子.','路面.')))['features']:
        if '人行道' in str(f['properties'].get('material')):P.append(shape(f['geometry']).buffer(0))
    if not P:continue
    W[p]=(STRtree(P),P)
    for f in json.load(open(g))['features']:
        if 'Polygon' in f['geometry']['type']:pl[f['properties']['id']]=p;door[f['properties']['id']]=f['properties'].get('door')
    for f in json.load(open(g.replace('房子.','小物件.')))['features']:
        c=Point(f['geometry']['coordinates'][:2]);t,Q=W[p]
        if len(t.query(c,predicate='within')):kinds[f['properties']['kind']]+=1;O[p][f['properties']['kind']]+=1
print(kinds.most_common(70))
S=collections.defaultdict(lambda:[0,0,0]);rows=[];seen=set()
def rec(x,f):
    if isinstance(x,dict):
        q=x.get('位置')
        if isinstance(q,dict) and '门前台阶' in q and '门面正中' in q:
            i=x.get('地图编号',x.get('编号'))
            if isinstance(i,list):i=i[0]
            m=q['门面正中'];p=pl.get(i) or f.split('/')[0]
            if i in seen or p not in W:return
            seen.add(i);t,Q=W[p];d=Q[t.query_nearest(Point(m))[0]].distance(Point(m));n=q['门前台阶'] or 0;S[p][0]+=1
            inner=any('门里台阶' in str(a.get('名')) for a in (x.get('外观') or {}).get('加的东西',[]) if isinstance(a,dict)) if isinstance(x.get('外观'),dict) else False
            if n>0 and not inner:
                S[p][1]+=1
                if n*.28>d+.05:S[p][2]+=1;rows.append((p,i,x.get('名字') or '',x.get('街') or '',x.get('门牌') or '',n,round(d,2)))
            return
        for v in x.values():rec(v,f)
    elif isinstance(x,list):
        for v in x:rec(v,f)
for f in glob.glob('*/房子*/**/*.json',recursive=True):
    try:rec(json.load(open(f)),f)
    except Exception as e:print(f,e)
print('place houses withsteps intrude');T=[0,0,0]
for p,v in sorted(S.items(),key=lambda a:-a[1][2]):print(p,*v,end=' | ');T=[a+b for a,b in zip(T,v)]
print('\n',T);json.dump([rows,{k:dict(v) for k,v in O.items()}],open('/tmp/x/steps.json','w'),ensure_ascii=False)
print([r for r in rows if '灯笼' in r[2]],collections.Counter(r[5] for r in rows).most_common(8))
