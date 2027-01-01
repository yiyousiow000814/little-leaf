# 路灯核对：python3 lamps_check.py 款式夹 图纸夹 → lamps_check.json
import sys,os,json,glob,numpy as np
A=sys.argv[1:3];exec(open(os.path.dirname(os.path.abspath(__file__))+'/check.py').read().split("if __name__")[0].replace("SRC,OUT=sys.argv[1:3]","SRC,OUT='',''").replace("KIND=sys.argv[3] if len(sys.argv)>3 else ''","KIND=''"))
sys.argv=[sys.argv[0]]+A;import lamps
def job(x):
  f,d=x;j=json.load(open(d));ps=lamps.load(f)[0];w,bad,left,_=verify(ps,j);lo=np.min([p.lo for p in ps],0);hi=np.max([p.hi for p in ps],0);q=j['数'];e=max(abs(hi[1]-q['最高']),abs(hi[0]-lo[0]-q['全宽']),abs(hi[2]-lo[2]-q['前后']))*1000
  wall='墙上' in d;L={}
  for p,g in loose(ps,base=(lambda p:p.lo[2]<.006) if wall else None):L.setdefault(p.name,[]).append(round(float(g)*1000,1))
  return j['名字'],round(w,2),bad,left,round(e,2),{k:(len(v),min(v)) for k,v in L.items()}
if __name__=='__main__':
  from multiprocessing import Pool
  X=[]
  for d in sorted(glob.glob(A[1]+'/*/数_*.json')):X.append((f"{A[0]}/模型/{json.load(open(d))['名字']}.glb",d))
  R={}
  with Pool(4) as P:
    for r in P.imap_unordered(job,X):R[r[0]]=r[1:];print(*r,flush=True)
  json.dump(R,open('lamps_check.json','w'),ensure_ascii=False)
