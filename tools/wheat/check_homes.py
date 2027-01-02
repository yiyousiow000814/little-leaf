"""Audit the shipped exterior pivots and room packets. Write reproducible street and room views."""
import json
import math
from pathlib import Path
import sys
import zlib
sys.path.append(str(Path(__file__).resolve().parents[1]/'town'))
from interior_check import cameras,verify

def audit(base,out):
    game=Path(__file__).resolve().parents[2]/'game'
    bank=game/'town/furnish'
    catalog=json.loads((bank/'catalog.json').read_bytes())
    shots={}
    for slug in ('wheat','luoyu','qiaotou','dongcha','huwei','dukou','nanmai'):
        info=json.loads((game/'wheat'/('' if slug=='wheat' else slug)/'village.json').read_bytes())
        index,plans=verify(base,slug)
        furniture=json.loads((bank/(slug+'.json')).read_bytes())
        data=(bank/(slug+'.bin')).read_bytes()
        assert info['entries'].keys()==index.keys()==furniture.keys()
        total=0
        for key,(start,size,_) in furniture.items():
            packets=json.loads(zlib.decompress(data[start:start+size]))
            assert all(p[0] in catalog for p in packets[0])
            total+=len(packets[0])
        homes=[k for k in index if '住家' in plans[k]['用途']]
        selections=['11059','11052','2243','1999'] if slug=='wheat' else [next(iter(plans)),homes[len(homes)//2],homes[-1]]
        shots[slug]={}
        for key in selections:
            x,z,y,a,w,h,*_=info['entries'][key][0]
            def point(u,v,dz):return [x+math.cos(a)*u-math.sin(a)*v,z+dz,y+math.cos(a)*v+math.sin(a)*u]
            shots[slug][key+'-front']=[point(3.,10.,2.15),point(0,0,2.41),65]
            for i,view in enumerate(cameras(plans[key],index[key])):
                shots[slug][key+'-in'+str(i)]=view
        print(slug,len(index),*[sum(p[j] for p in index.values()) for j in range(11,15)],total,flush=True)
    out.mkdir(parents=True,exist_ok=True)
    (out/'views.json').write_text(json.dumps(shots),encoding='utf8')

if __name__=='__main__':
    audit(Path(sys.argv[1]),Path(sys.argv[2]))
