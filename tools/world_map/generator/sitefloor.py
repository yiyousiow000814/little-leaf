# sitefloor.py : the floors the map shows are those of 房子高度.json (floors from the 3D world and walk357.py included)
import json,pickle
H=[q[1] for q in json.load(open('/tmp/h/gamedata/房子高度.json'))['房子']];p='/tmp/h/site/heights.json';j=json.load(open(p));L=pickle.load(open('/tmp/h/world.pkl','rb'))['blds'];O=sorted(range(len(L)),key=lambda i:L[i]['g'].centroid.y)
a=[];s=0
for v in j['base']: s+=v;a.append(s/10)
assert len(a)==len(H)==len(O);n=sum(abs(a[k]-H[i])>.06 for k,i in enumerate(O));z=[int(round(H[i]*10)) for i in O];j['base']=[z[0]]+[b-c for c,b in zip(z,z[1:])]
json.dump(j,open(p,'w'),ensure_ascii=False,separators=(',',':'));print('floors put right on the map',n)
