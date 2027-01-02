import pickle,sys
sys.path[:0]=['/tmp/h','/tmp/bt']
from shapely.geometry import box,Point
W=pickle.load(open('/tmp/bt/w373.pkl','rb'));b=box(6480,1080,7010,1420)
o={'blds':{i:x for i,x in enumerate(W['blds']) if x['g'].intersects(b)}}
for k,key in(('areas','g'),('lines','l'),('roads','l')):o[k]={i:x for i,x in enumerate(W[k]) if x[key] is not None and x[key].intersects(b)}
o['pts']={i:p for i,p in enumerate(W['pts']) if b.contains(Point(p[1:3]))}
S=W['surf'];o['surf']={}
def geoms(v):
    if hasattr(v,'intersects'):return [v.intersection(b)] if v.intersects(b) else []
    if isinstance(v,dict):return sum((geoms(x) for x in v.values()),[])
    if isinstance(v,(list,tuple)):return sum((geoms(x) for x in v),[])
    return []
print({k:(type(v).__name__,len(v) if hasattr(v,'__len__') else 0) for k,v in S.items()})
for k,v in S.items():o['surf'][k]=geoms(v)
o['bt']=[x for x in (W['bt'] if isinstance(W['bt'],list) else [])][:0]
pickle.dump(o,open('/tmp/xk/v.pkl','wb'));print({k:len(v) for k,v in o.items()},{k:(len(v) if hasattr(v,'__len__') else v) for k,v in o['surf'].items()})
