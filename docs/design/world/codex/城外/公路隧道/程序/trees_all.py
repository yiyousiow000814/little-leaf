"""从 PR 740 各地区 野树.csv 收集每条隧道附近的树 → /home/user/m/trees.json"""
import subprocess,csv,io,json,concurrent.futures as cf,sys
sys.path[:0]=['/home/user/m'];import numpy as np
R=json.load(open('/home/user/m/道路高度.json'))['道路'];Q=[]
for r in R:
    P=np.array(r['线形'],float)
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]
    for g in r['分段']:
        if g['位置'].startswith('隧'):s=np.arange(g['起']-20,g['止']+21,20);Q.append(np.c_[np.interp(s,d,P[:,0]),np.interp(s,d,P[:,1])])
Q=np.concatenate(Q)
from scipy.spatial import cKDTree
K=cKDTree(Q);g=lambda *a:subprocess.run(['git','-C','/home/user/ll',*a],capture_output=True,text=True).stdout
F=[f for f in g('-c','core.quotepath=off','ls-tree','-r','--name-only','p740').split('\n') if f.endswith('野树.csv')];print(len(F),flush=True)
def one(f):
    o=[]
    for r in csv.DictReader(io.StringIO(g('show','p740:'+f).lstrip('\ufeff'))):
        try:x,y=float(r['x']),float(r['y'])
        except Exception:continue
        o.append((x,y,r))
    if not o:return []
    d,_=K.query(np.array([[a,b] for a,b,_ in o]));return [q[2] for q,e in zip(o,d) if e<150]
T={}
with cf.ThreadPoolExecutor(8) as ex:
    for l in ex.map(one,F):
        for r in l:T[(r['x'],r['y'])]={k:r.get(k) for k in('x','y','种类','树冠半径','地面海拔')}
json.dump(list(T.values()),open('/home/user/m/trees_all.json','w'),ensure_ascii=False);print(len(T))
