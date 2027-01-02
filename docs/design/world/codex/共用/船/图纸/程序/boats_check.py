# 船核对：python3 boats_check.py 船夹 图纸夹
import sys,os,json,glob,numpy as np
HE=os.path.dirname(os.path.abspath(__file__));A=sys.argv[1:3];exec(open(HE+'/check.py').read().split("if __name")[0].replace("SRC,OUT=sys.argv[1:3]","SRC,OUT='',''").replace("KIND=sys.argv[3] if len(sys.argv)>3 else ''","KIND=''"))
sys.argv=[sys.argv[0],A[0],'-'];_n=__name__;exec(open(HE+'/boats.py').read().split("if __name__=='__main__' and OUT=='-'")[0]);SRC=A[0]
def job(d):
  j=json.load(open(d));n=j['名字'];ps,g=load(f'{SRC}/模型/{n}.glb');w,bad,left,_=verify(ps,j);bo=[p for p in ps if p.node!='过河的绳'];a,b=bb(bo);q=j['数'];e=max(abs(b[0]-a[0]-q['长']),abs(b[1]-a[1]-q['高']),abs(b[2]-a[2]-q['宽']),abs(a[1]-q['最低']),abs(b[1]-q['最高']))*1000;r=[]
  J={k['船']:k for k in json.load(open(SRC+'/模型/船.json'))};k=J.get(n)
  if k:
    for x,y in(('吃水','吃水'),('离水最高','离水最高')):
      if y in q and abs(k[x]-q[y])>.011:r.append((x,k[x],q[y]))
    for x,y in zip(k['长宽高'],(q['长'],q['宽'],q['高'])):
      if abs(x-y)>.011:r.append(('长宽高',x,y))
    for m,(x,z,y) in (k.get('转轴') or {}).items():
      if m in j['会动的'] and np.abs(np.array(j['会动的'][m]['轴'])-[x,y,-z]).max()>.011:r.append((m,[x,y,-z],j['会动的'][m]['轴']))
  t=j.get('船身外形');u=0
  if t:   # 半宽表：再切一次，跟船壳最宽的地方比
    hull=[p for p in bo if p.node=='船身'];V=np.concatenate([p.V for p in hull]);m=max(x for s in t['半宽'] for x in s if x);u=m<=np.abs(V[:,2]).max()+1e-3
  return n,'零件最多差',round(w,2),'毫米',bad[:3],'漏',left,'总尺寸差',round(e,2),'船.json',r,'半宽' if u else ''
if _n=='__main__':
  from multiprocessing import Pool
  with Pool(4) as P:
    for r in P.imap_unordered(job,sorted(glob.glob(A[1]+'/*/数.json'))):print(*r,flush=True)
