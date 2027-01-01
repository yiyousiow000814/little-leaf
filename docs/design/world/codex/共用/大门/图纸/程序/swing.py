# 大门从关到开走一次，看有没有碰到柱子：python3 swing.py 模型夹 [名字…]
import sys,os,glob,numpy as np
A0=sys.argv[1:];sys.argv=[sys.argv[0]]
exec(open(os.path.dirname(os.path.abspath(__file__))+'/check.py').read().split("if __name__")[0].replace("SRC,OUT=sys.argv[1:3]","SRC,OUT='',''").replace("KIND=sys.argv[3] if len(sys.argv)>3 else ''","KIND=''"))
import gates
SKIP=()
class Solid:
  def __init__(s,p):s.p=p;s.t=cKDTree(samples(p,.006));s.T=p.pr['P'][p.I]
  def depth(s,Q):   # 点钻进去多深
    k=((Q>s.p.lo+.001)&(Q<s.p.hi-.001)).all(1)
    if not k.any():return 0.,None
    Q=Q[k];d,_=s.t.query(Q);o=np.argsort(-d)[:60];Q,d=Q[o],d[o];w=wind(Q,s.p)>.5
    return (float(d[w].max()),Q[w][d[w].argmax()]) if w.any() else (0.,None)
def run(f,step=10,leafs=None):
  n=os.path.basename(f)[:-4];g=eng.Glb(f);ps=gates.load(f);R={};h={q['name'].split('_')[0]:q.get('translation',[0,0,0]) for q in g.j['nodes'] if q.get('name','').split('_')[0] in('left','right')}
  P=[p for p in ps if p.part=='post' and p.name!='地上的轨' and max(p.size)>.03]
  for s in('left','right','slide'):
    L=[p for p in ps if p.part==s and p.name not in SKIP]
    if not L:continue
    Z=[Solid(p) for p in P if s=='slide' or (p.c[0]<0)==(s=='left')];pts=[(p.name,samples(p,.008)) for p in L]
    for t in(range(0,91,step) if s!='slide' else np.arange(0,3.31,.06)):
      for a,q in pts:
        if s=='slide':q=q+[t,0,0]
        else:
          c=np.array(h[s]);r=np.radians(t if s=='left' else -t);v=q-c;q=np.c_[v[:,0]*np.cos(r)+v[:,2]*np.sin(r),v[:,1],-v[:,0]*np.sin(r)+v[:,2]*np.cos(r)]+c
        lo,hi=q.min(0),q.max(0)
        for z in Z:
          if (lo>z.p.hi).any() or (hi<z.p.lo).any():continue
          d,w=z.depth(q)
          if d>.0015:
            k=(s,'关着' if t==0 else '开');v=(round(d*1000,1),round(float(t),2),a,z.p.name,w.round(2).tolist())
            if k not in R or R[k][0]<v[0]:R[k]=v
  return n,R
if __name__=='__main__':
  from multiprocessing import Pool
  fs=[f for f in sorted(glob.glob(A0[0]+'/*.glb')) if not A0[1:] or os.path.basename(f)[:-4] in A0[1:]]
  with Pool(4) as q:
    for n,R in q.imap_unordered(run,fs):print(n,R or '没有碰到',flush=True)
