import json,pickle,collections
from shapely.geometry import shape
from shapely.validation import make_valid
d='/tmp/h/gamedata/'
R={}
hh={r[0]:r for r in json.load(open(d+'房子高度.json'))['房子']}
def L(n):
    o=[]
    for f in json.load(open(d+n+'.geojson'))['features']:
        g=shape(f['geometry'])
        if not g.is_valid:g=make_valid(g)
        o.append((g,f['properties']))
    return o
for n in('房子','道路','线状物','桥和隧道','水面','铁路','地块','小物件','海岸线','地名'):R[n]=L(n)
for g,p in R['房子']:
    r=hh.get(p['id']);p['z']=r[1] if r else None;p['fl']=r[2] if r else p.get('floors');p['wall']=r[3] if r else 3;p['H']=r[4] if r else 4
pickle.dump(R,open('g.pkl','wb'),-1)
print(collections.Counter((p.get('fl')) for g,p in R['房子'] if p.get('door')))
