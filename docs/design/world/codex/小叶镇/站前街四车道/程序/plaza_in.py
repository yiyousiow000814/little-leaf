# 打包前：把 plaza.py 分好的 sq + plaza 放进 /tmp/g/v/geo_b.json（再跑一次也没事）
import json,shutil,subprocess,numpy as np
f='/tmp/g/v/geo_b.json';g=json.load(open(f))
if any(p['name']=='plaza' for p in g['parts']):print('已经分过');raise SystemExit
shutil.copy(f,'/tmp/x/pk/geo_b_before_plaza.json');subprocess.run(['python3','-W','ignore','/tmp/x/pk/plaza.py'],check=True)
q=json.load(open('/tmp/x/pk/geo_b_plaza.json'))
if any(p['name']=='plaza' for p in g['parts']):print('已经分过');raise SystemExit
def ar(p):v=np.array(p['v']).reshape(-1,3,3)[:,:,[0,2]];a=v[:,1]-v[:,0];b=v[:,2]-v[:,0];return abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum()/2
new=[p for p in q['parts'] if p['name'] in('sq','plaza')];old=next(p for p in g['parts'] if p['name']=='sq')
print('面积 原来',round(ar(old),1),'分开后',[(p['name'],len(p['v'])//9,round(ar(p),1)) for p in new]);assert len(new)==2 and abs(sum(map(ar,new))-ar(old))<1
out=[]
for p in g['parts']:out+=new if p['name']=='sq' else [p]
g['parts']=out;json.dump(g,open(f,'w'));print('三角形',sum(len(p['v'])//9 for p in out))
