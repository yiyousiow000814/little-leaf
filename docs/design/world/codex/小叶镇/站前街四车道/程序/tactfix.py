# 盲道陷进石板的那几处，抬高 1.4 厘米（半径 0.9 米里慢慢回到 0）
import json,numpy as np,sys
sys.argv=sys.argv[:1]+sys.argv[1:];exec(open('/tmp/x/pk/tactck.py').read().split("if __name__")[0].replace('bad[::max(1,len(bad)//8)]','bad'))
def fix(w):
  _,_,n,bad=run(w)
  if not n:return w,0
  B=np.array([at(s,v) for s,v,_ in bad]);f=f'/tmp/g/v/geo_{w}.json';g=json.load(open(f))
  for p in g['parts']:
    if p['name'].split('_')[0]=='tact':
      V=np.array(p['v']).reshape(-1,3);d=np.min(np.hypot(V[:,None,0]-B[None,:,0],V[:,None,2]-B[None,:,1]),1);V[:,1]+=.014*np.clip((1.3-d)/.9,0,1);p['v']=V.round(4).ravel().tolist()
  json.dump(g,open(f,'w'))
  return w,n
if __name__=='__main__':print(Pool(4).map(fix,sys.argv[1]))
