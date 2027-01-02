# 门核对：python3 doors_check.py 门夹 图纸夹
import sys,os,json,glob,numpy as np
A=sys.argv[1:3];exec(open(os.path.dirname(os.path.abspath(__file__))+'/check.py').read().split("if __name__")[0].replace("SRC,OUT=sys.argv[1:3]","SRC,OUT='',''").replace("KIND=sys.argv[3] if len(sys.argv)>3 else ''","KIND=''"))
sys.argv=[sys.argv[0],A[0],'-'];_n=__name__;exec(open(os.path.dirname(os.path.abspath(__file__))+'/doors.py').read().split("if __name__=='__main__' and OUT=='-'")[0]);SRC=A[0]
def job(d):
  j=json.load(open(d));n=j['名字'];ps,g=load(f'{SRC}/模型/{n}.glb');w,bad,left,_=verify(ps,j);a=np.min([p.lo for p in ps],0);b=np.max([p.hi for p in ps],0);q=j['数'];e=max(abs(b[1]-a[1]-q['总高']),abs(b[0]-a[0]-q['全宽']),abs(b[2]-a[2]-q['前后']))*1000;M=json.load(open(SRC+'/模型.json'));z=M['尺寸'].get(n,{});r=[]
  for k,v in M['模型'].get(n,{}).get('门扇原点',{}).items():
    if k+'原点' in q and max(abs(q[k+'原点'][0]-v[0]),abs(q[k+'原点'][2]+v[1]))>.0006:r.append((k,v,q[k+'原点']))
  for k,m in(('宽','门扇宽'),('高','门扇高')):
    if k in z and abs(z[k]-q[m])>.003:r.append((k,z[k],q[m]))
  return n,round(w,2),bad,left,round(e,2),r
if _n=='__main__':
  from multiprocessing import Pool
  with Pool(4) as P:
    for r in P.imap_unordered(job,sorted(glob.glob(A[1]+'/*/数.json'))):print(*r,flush=True)
