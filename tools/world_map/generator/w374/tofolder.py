import json,sys,csv,re;sys.path.insert(0,'/tmp/xk')
import move374 as M
from shapely.geometry import shape,mapping,Point
from shapely import set_precision
import pickle,math
C='/home/user/little-leaf/docs/design/world/codex/雪口驿/';D=C+'地图/'
L=lambda n:json.load(open(D+n+'.geojson'))
R=lambda v:round(v,2)
def rc(c):return [rc(x) for x in c] if isinstance(c[0],(list,tuple)) else [R(c[0]),R(c[1])]
def gj(g):m=mapping(g);return {'type':m['type'],'coordinates':rc(m['coordinates'])}
F={n:L(n) for n in('房子','地块','线状物','小物件','地标和店铺','路面')}
blds={}
for f in F['房子']['features']:
    p=f['properties'];blds[p['id']]=dict(g=shape(f['geometry']),parts=[(q['x'],q['y'],q) for q in p['parts']],door=p.get('door') or (0,0),f=f)
areas=[dict(k=f['properties']['kind'],g=shape(f['geometry']),f=f) for f in F['地块']['features']]
lines=[dict(k=f['properties']['kind'],l=shape(f['geometry']),f=f) for f in F['线状物']['features']]
pts=[(f['properties']['kind'],*f['geometry']['coordinates'][:2],f) for f in F['小物件']['features']]
S=pickle.load(open('/tmp/xk/v.pkl','rb'))['surf']
W=dict(blds=blds,areas=areas,lines=lines,pts=pts,surf=S);old=M.apply(W)
for i,(dx,dy) in M.MV.items():
    b=blds[i];p=b['f']['properties'];b['f']['geometry']=gj(b['g']);p['door']=[R(v) for v in b['door']]
    for q in p['parts']:q['x']=round(q['x']+dx,1);q['y']=round(q['y']+dy,1)
F['地块']['features']=[dict(type='Feature',properties=a['f']['properties'] if 'f' in a else {'kind':a['k']},geometry=gj(a['g'])) for a in areas]
F['线状物']['features']=[dict(type='Feature',properties=a['f']['properties'] if 'f' in a else {'kind':'fence','thick':.08,'height':1.1},geometry=gj(a['l'])) for a in lines if a['k']!='gone374']
for q in pts:
    if len(q)>3 and isinstance(q[-1],dict):q[-1]['geometry']['coordinates']=[R(q[1]),R(q[2])]
    else:F['小物件']['features'].append(dict(type='Feature',properties=dict(kind=q[0],angle=round(q[3],3),scale=q[4]),geometry=dict(type='Point',coordinates=[R(q[1]),R(q[2])])))
for f in F['地标和店铺']['features']:
    for i,n in((12020,'雪口杂货铺'),(12030,'路口热食店')):
        if f['properties'].get('name')==n:c=f['geometry']['coordinates'];c[0]=R(c[0]+M.MV[i][0]);c[1]=R(c[1]+M.MV[i][1]);print('shop mark',n)
for n,v in F.items():
    if n!='路面':open(D+n+'.geojson','w').write(json.dumps(v,ensure_ascii=False,separators=(',',':')))
s=json.load(open(D+'停车和过马路.json'))
for q in s['停车']:
    for i in(12030,12022):
        if old[i].buffer(.3).contains(Point(q['x'],q['y'])):q['x']=round(q['x']+M.MV[i][0],1);q['y']=round(q['y']+M.MV[i][1],1);print('car',i)
for q in s['限速牌']:
    if abs(q['x']-6841.1)<.1:q['x'],q['y']=6840.2,1267.9
open(D+'停车和过马路.json','w').write(json.dumps(s,ensure_ascii=False,separators=(',',':')))
N=json.load(open(C+'房子/雪口驿.json'));gap={12031:5.9,12020:4.57,12030:6.05,12022:4.2}
raw=open(C+'房子/雪口驿.json').read()
for r in N:
    i=r['编号']
    if i in M.MV:m=r['位置']['门面正中'];r['位置']['门面正中']=[R(m[0]+M.MV[i][0]),R(m[1]+M.MV[i][1])];r['门前空地']=gap[i]
if raw[:3]=='[{"':sep=(',',':')
else:sep=None
open(C+'房子/雪口驿.json','w').write(json.dumps(N,ensure_ascii=False,separators=sep))
json.dump({'说明':'四间贴着人行道的房子往后退，w374 用','移动':{i:[round(v,3) for v in m] for i,m in M.MV.items()}},open('/tmp/xk/mv.json','w'),ensure_ascii=False)
