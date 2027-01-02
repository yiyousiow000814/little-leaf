exec(open('/tmp/cw/q372.py').read().split("if __name__")[0].replace('w371.pkl','w373.pkl'))
b=B[137];print({k:(str(v)[:200]) for k,v in b.items()})
g=b['g'];c=g.centroid
for k in('pts',):
    print([(p[0],round(p[1],1),round(p[2],1)) for p in W['pts'] if g.distance(Point(p[1:3]))<6])
for a in W['areas']:
    if a['g'].distance(g)<4: print(a['k'],a.get('n'),round(a['g'].area),round(a['g'].distance(g),1))
for l in W['lines']:
    if l['l'].distance(g)<4: print(l['k'],[tuple(round(v,1) for v in p) for p in l['l'].coords])
for i,o in enumerate(W['roads']):
    if o['l'].distance(g)<6: print('road',i,o['c'],o['w'],[tuple(round(v,1) for v in p) for p in o['l'].coords][-3:],round(o['l'].distance(g),1))
from shapely.affinity import translate
h=translate(g,2.89,-5.26);print([i for i,q in enumerate(B) if i!=137 and q['g'].distance(h)<3])
