# 大门：铁件离门板多远（毫米）。python3 comp.py 模型夹
import sys,os,glob,numpy as np
exec(open('check.py').read().split("if __name__")[0].replace("SRC,OUT=sys.argv[1:3]","SRC,OUT=sys.argv[1],''").replace("KIND=sys.argv[3] if len(sys.argv)>3 else ''","KIND=''"))
import gates
def one(f):
  ps=gates.load(f);L=[p for p in ps if p.part!='post'];P=[p for p in ps if p.part=='post' and p.name not in gates.MANY or p.name=='石块'];o={};S={}
  def s(p):
    if id(p) not in S:S[id(p)]=cKDTree(samples(p,.006))
    return S[id(p)]
  def gap(p,Q,far=.1):
    b=9.
    for q in Q:
      g=np.maximum(np.maximum(p.lo-q.hi,q.lo-p.hi),0).max()
      if g<min(far,b):
        d=s(q).query(s(p).data)[0].min()
        if d<.008:
          if g<=1e-4:d=0. if d<.0045 else d
          else:d=g if d<g+.004 else d
        b=min(b,d)
    return b*1000
  iron=[p for p in L if p.k=='iron'];wood=[p for p in L if p.k!='iron'];other=[p for p in iron if p.name in('竖铁框','直铁条','横铁条','铁件','铁管边框','轮架')]
  for n in('铰链铁带','铰链轴','门环座','门环','把手底片','把手','门闩','落地插销','轮子'):
    g=[p for p in iron if p.name==n]
    if g:
      a=[0 if n=='铰链轴' and any(x.name=='铰链铁带' for x in iron) else gap(p,(wood+other)) for p in g];o[n]=(len(g),float(round(min(a),1)),float(round(max(a),1)))
      if n=='铰链轴':S2=[q for q in iron if q.name=='铰链铁带'];t=[gap(p,S2) for p in g] if S2 else [0];o['轴到铁带']=(float(round(min(t),1)),float(round(max(t),1)));a=[gap(p,P) for p in g];o['轴到柱']=(float(round(min(a),1)),float(round(max(a),1)))
  return os.path.basename(f)[:-4],o
if __name__=='__main__':
  from multiprocessing import Pool
  with Pool(4) as P:
    import json;R={}
    for n,o in P.imap_unordered(one,sorted(glob.glob(SRC+'/*.glb'))):print(n,' '.join(f'{a}{b}' for a,b in o.items()).replace(', ',','),flush=True);R[n]=o
    json.dump(R,open('comp.json','w'),ensure_ascii=False)
