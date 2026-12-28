# four339.py : shared tools for the plans of 旧城区, 森林小镇, 云端城市 and 雪山村庄 (list339 to list342)
import sys;sys.path.insert(0,'/tmp/h')
from three336 import *
from shapely.geometry import MultiPolygon
IDS4=json.load(open('/tmp/h/places339.json'))
def streets(W,D,rules,wipe=(),n=None):
    """lays the paving of its own on every road the plan names; wipe = names whose painted lines go"""
    S=W['surf']
    for r in D['改路']:
        if r['名字'] not in rules: continue
        L=[q for q in W['roads'] if q.get('n')==r['名字'] and not q.get('gone') and q['c'] not in('steps','ped','path')]
        if not L: print('  no road',r['名字']);continue
        for q in L: q['pave']=r['路面']
        a,g=own(W,r['名字'],L,rules[r['名字']]);n['m2 '+r['路面']]+=a
        if r['名字'] in wipe:
            o=[]
            for m in S['mk']:
                if m[0] in('m','h','e') and m[1].intersects(g):
                    for u in getattr(m[1].difference(g),'geoms',[m[1].difference(g)]):
                        if u.geom_type=='LineString' and u.length>2: o.append((m[0],u,*m[2:]))
                    n['lines wiped']+=1
                else: o.append(m)
            S['mk'][:]=o
def roofs(BL,ids,pal,skip=(),kinds=('gable','hip'),to=None,n=None,sheds=False):
    for i in ids:
        b=BL[i]
        if i in skip or(b['k']=='shed' and not sheds): continue
        b['parts']=[(*q[:5],(to or {}).get(q[5],q[5]),tone(i*3+j,pal),*q[7:]) if q[5] in kinds else q for j,q in enumerate(b['parts'])];n['roofs']+=1
def put(BL,P,t,c,bt): BL[int(bt.nearest(P.centroid))].setdefault('deco',[]).append(['p',ring(list(P.exterior.coords)),t['名字'],t['顶'],c])
