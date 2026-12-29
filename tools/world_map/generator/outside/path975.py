exec(open('/tmp/cw/q372.py').read().split("if __name__")[0].replace('w371.pkl','w372.pkl'))
from shapely.geometry import LineString
import json,itertools,math
W_=globals().get('W');r=W['roads'][975];print(r['w'],[tuple(round(v,1) for v in p) for p in r['l'].coords]);print(json.load(open('/tmp/h/gamedata/道路高度.json'))['道路'][975]['线形'])
a,b=B[4851]['g'],B[4850]['g'];print([(round(x,1),round(y,1)) for x,y in a.exterior.coords],[(round(x,1),round(y,1)) for x,y in b.exterior.coords]);print(a.distance(b),r['l'].distance(a),r['l'].distance(b))
for i,o in enumerate(W['roads']):
    if i!=975 and not o.get('gone') and o['l'].distance(r['l'])<6: print('road',i,o.get('n'),o['c'],o['w'],round(o['l'].distance(r['l']),1))
for l in W['lines']:
    if l['l'].distance(Point(14458,3066))<8: print(l['k'],[tuple(round(v,1) for v in p) for p in l['l'].coords][:6])
