# 门：开一次看会不会碰到框；再看每个节点里有没有没接住的零件。python3 doorgap.py 门夹 [名字…]
import sys,os,glob,json,numpy as np
A=sys.argv[1:];sys.argv=['x',A[0],'-'];_n=__name__;exec(open('doors.py').read().split("if __name__=='__main__' and OUT=='-'")[0]);SRC=A[0]
from scipy.spatial import cKDTree
exec(open('gaps.py').read().split("def one(f)")[0].split("from multiprocessing import Pool")[1])
exec('def wind'+open('check.py').read().split('def wind')[1].split('\ndef ')[0])
def one_(f):
  n=os.path.basename(f)[:-4];ps,g=load(f);org={q['name']:np.array(q.get('translation',[0,0,0]),float) for q in g.j['nodes']};S=[smp(p,.004) for p in ps];out=[]
  fr=[i for i,p in enumerate(ps) if p.node=='框'];K={}
  lf=sorted({p.node for p in ps if p.node.startswith('门扇')})
  kn=[p for p in ps if p.name in('合页节','合页座')];side=1
  if lf:
    b=[p for p in ps if p.node==lf[0] and p.mc>.5] or [p for p in ps if p.node==lf[0]];lo,hi=np.min([p.lo for p in b],0),np.max([p.hi for p in b],0);side=1 if kn and np.mean([p.c[2] for p in kn])>(lo[2]+hi[2])/2 else -1
  hits={}
  for l in lf:
    me=[i for i,p in enumerate(ps) if p.node==l];h=org[l];lo=np.min([ps[i].lo for i in me],0);hi=np.max([ps[i].hi for i in me],0);w=hi[0]-lo[0]
    if '自动门' in n or '推拉' in n:k=1 if '推拉' in n else (-1 if '左' in l else 1);w=min(w,.838 if '枫林' in n else .818) if '推拉' in n else w;steps=[('s',k*w*t) for t in np.linspace(0,1,21)]
    else:
      k=1 if (lo[0]+hi[0])/2>h[0] else -1;steps=[('r',a) for a in ([0,1,2,3,5,8,12,18,25,35,45,60,75,90]+([110,130,150,170,180] if n=='沙漠店门' else []))]
    for t,a in steps:
      for i in me:
        q=S[i]
        if t=='s':q=q+[a,0,0]
        else:
          r=np.radians(a)*k*side*-1;v=q-h;c,s=np.cos(r),np.sin(r);q=np.c_[v[:,0]*c+v[:,2]*s,v[:,1],-v[:,0]*s+v[:,2]*c]+h
        l0,h0=q.min(0),q.max(0)
        for j in fr:
          z=ps[j]
          if (l0>z.hi-.0015).any() or (h0<z.lo+.0015).any():continue
          m=((q>z.lo+.001)&(q<z.hi-.001)).all(1)
          if not m.any():continue
          if j not in K:K[j]=cKDTree(smp(z,.003))
          x=q[m];d,_=K[j].query(x);o=np.argsort(-d)[:40];x,d=x[o],d[o];u=wind(x,z)>.5
          if u.any() and d[u].max()>.0015:
            key=(l,ps[i].name,z.name);v=(round(d[u].max()*1000,1),round(float(a),2))
            first=hits.get(key,(0,0,a))[2];hits[key]=(*max(v,hits.get(key,(0,0))[:2]),round(float(first),2))
  for k,v in sorted(hits.items(),key=lambda x:-x[1][0])[:12]:out.append(('碰',*k,f'{v[0]} 在 {v[1]}，从 {v[2]} 开始'))
  for nd in sorted({(p.node,p.part=='固定扇') for p in ps}):   # 没接住
    me=[i for i,p in enumerate(ps) if (p.node,p.part=='固定扇')==nd]
    if len(me)<2:continue
    T={i:cKDTree(S[i]) for i in me};E={}
    def dist(i,j):
      e=(min(i,j),max(i,j))
      if e not in E:
        a,b=ps[e[0]],ps[e[1]]
        if (a.lo-b.hi>.05).any() or (b.lo-a.hi>.05).any():E[e]=9.;return 9.
        d,_=T[e[1]].query(S[e[0]]);o=np.argsort(d)[:6];r=d[o[0]]
        if .0008<r<.03:r=min(x[0] for x in pt(S[e[0]][o],b.pr['P'][b.I]));d2,_=T[e[0]].query(S[e[1]]);o=np.argsort(d2)[:6];r=min(r,min(x[0] for x in pt(S[e[1]][o],a.pr['P'][a.I])))
        if r>.0012 and ((a.lo>b.lo).all() and (a.hi<b.hi).all() or (b.lo>a.lo).all() and (b.hi<a.hi).all()):
          s,z=(a,b) if (a.lo>b.lo).all() else (b,a)
          if wind(s.c[None],z)[0]>.5:r=0
        E[e]=r
      return E[e]
    R={max(me,key=lambda i:ps[i].size.prod())} if nd[0]!='框' else {max(me,key=lambda i:ps[i].size.max())};rest=set(me)-R
    while rest:
      d,i,j=min((dist(i,j),i,j) for i in R for j in rest)
      if d>.0012:out.append(('空',nd[0],ps[j].name,'←',ps[i].name,round(d*1000,1) if d<5 else '>50',ps[j].c.round(3).tolist()))
      R.add(j);rest.discard(j)
  return n,out
if _n=='__main__':
  from multiprocessing import Pool
  fs=[f for f in sorted(glob.glob(SRC+'/模型/*.glb')) if (not A[1:] and '深色' not in f) or os.path.basename(f)[:-4] in A[1:]]
  with Pool(4) as P:
    for n,o in P.imap_unordered(one_,fs):print('##',n,*[' '.join(map(str,x)) for x in o],sep='\n  ',flush=True)
