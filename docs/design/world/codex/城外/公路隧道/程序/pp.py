import subprocess,sys,os,shapely as sh,json,numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
c='''
from lay import *
import json
st=np.arange(0,LEN,2.)
print(json.dumps(dict(w=PATCH.wkt,c=at(st)[0][:,:2].tolist(),po=[[p.xy(0,0).tolist(),p.o.tolist(),p.z,p.deep,p.ext] for p in PO],r=np.array(ROADS[ROAD]['线形'],float)[:,:2].tolist())))'''
fig,ax=plt.subplots(1,3,figsize=(21,8))
for a,(x,y) in zip(ax,(('环林公路_2739','环林公路_2979'),('云端公路_2060','云端公路_2280'),('东望公路_1230','东望公路_1460'))):
    for k,col in((x,'b'),(y,'r')):
        d=json.loads(subprocess.run([sys.executable,'-c',c],env={**os.environ,'TUN':k},capture_output=True,text=True).stdout.strip().split('\n')[-1]);g=sh.from_wkt(d['w']);a.plot(*g.exterior.xy,col);a.plot(*zip(*d['c']),col,lw=5,alpha=.4);a.plot(*zip(*d['r']),'k:',lw=.7)
        for p in d['po']:a.annotate(f"z{p[2]:.0f} deep{p[3]} ext{p[4]:.0f}",p[0],fontsize=7);print(k,p)
        a.set_xlim(*( (min(a.get_xlim()[0],g.bounds[0]),max(a.get_xlim()[1],g.bounds[2])) if k==y else (g.bounds[0],g.bounds[2])));a.set_ylim(*((min(a.get_ylim()[0],g.bounds[1]),max(a.get_ylim()[1],g.bounds[3])) if k==y else (g.bounds[1],g.bounds[3])))
    a.set_aspect('equal');a.grid(alpha=.3);a.set_title(x.split('_')[1])
plt.tight_layout();plt.savefig('/tmp/pp.png',dpi=75)
