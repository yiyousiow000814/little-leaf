exec(open('/tmp/cw/q372.py').read().split("if __name__")[0].replace('w371.pkl','w372.pkl'))
for i,o in enumerate(W['roads']):
    if o['l'].distance(Point(14464.3,3067.1))<12: print(i,o['c'],o['w'],o.get('gone'),[tuple(round(v,1) for v in p) for p in o['l'].coords],[k for k in o])
import json
L=json.load(open('/tmp/h/gamedata/道路高度.json'))['道路']
for i,r in enumerate(L):
    if any(abs(p[0]-14455)<8 and abs(p[1]-3067)<8 for p in r['线形']): print('h',i,r['线形'])
print([a for a in json.load(open('/tmp/h/add363.json')) if a[0]==975])
