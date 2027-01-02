# 同名同色的零件合成一个，写 /tmp/g/v/geo_<段>.json（原来的存 /tmp/x/pk/orig）
import json,os,shutil,sys
os.makedirs('/tmp/x/pk/orig',exist_ok=True);tot=0
for w in (sys.argv[1] if len(sys.argv)>1 else 'abcdefghijk'):
  s=f'/tmp/g/v/geo_{w}.json';o=f'/tmp/x/pk/orig/geo_{w}.json'
  g=json.load(open(s))
  if len({(p['name'],p['c'],p['k']) for p in g['parts']})<len(g['parts']):shutil.copy(s,o)
  M={}
  for p in g['parts']:
    k=(p['name'],p['c'],p['k'],'u' in p);q=M.setdefault(k,dict(name=p['name'],c=p['c'],k=p['k'],v=[]));q['v']+=p['v']
    if 'u' in p:q.setdefault('u',[]).extend(p['u'])
  n={}
  for q in M.values():n[q['name']]=n.get(q['name'],0)+1;q['name']+=('' if n[q['name']]==1 else '_%d'%n[q['name']])
  g['parts']=[q for q in M.values() if q['v']];t=sum(len(q['v'])//9 for q in g['parts']);tot+=t;print(w,len(g['parts']),t,end=' | ');json.dump(g,open(s,'w'))
print('共',tot)
