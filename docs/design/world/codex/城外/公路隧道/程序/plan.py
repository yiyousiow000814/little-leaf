import sys,os
from lay import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from shapely.geometry import LineString as LS
fig,ax=plt.subplots(1,2,figsize=(14,7))
for p,a in zip(PO,ax):
    for j,r in enumerate(ROADS):
        q=np.array(r['线形'],float)
        if np.hypot(*(q[:,:2]-p.c).T).min()>90 or len(q)<2:continue
        g=LS(q[:,:2]).buffer(r['宽']/2,cap_style=2)
        for h in(g.geoms if hasattr(g,'geoms') else [g]):x,y=h.exterior.xy;a.fill(x,y,color='#bbb' if j!=ROAD else '#e8c27a',alpha=.7)
        i=np.hypot(*(q[:,:2]-p.c).T).argmin();a.annotate(f'{j} {r["种类"]} z{q[i,2]}',q[i,:2],fontsize=7)
    x,y=PATCH.exterior.xy;a.plot(x,y,'g',lw=1)
    for e in(-1,1):
        w=np.array([p.xy(0,0),p.xy(e*PW,0),p.xy(e*(PW+WA*p.WL),p.WL)]);a.plot(w[:,0],w[:,1],'r',lw=2)
    gx,gy=np.meshgrid(np.linspace(-45,45,60)+p.c[0],np.linspace(-45,45,60)+p.c[1]);cc=a.contour(gx,gy,hm(gx.ravel(),gy.ravel()).reshape(gx.shape)-p.z,levels=range(-14,24,2),linewidths=.5);a.clabel(cc,fontsize=6)
    a.set_xlim(p.c[0]-45,p.c[0]+45);a.set_ylim(p.c[1]-45,p.c[1]+45);a.set_aspect('equal');a.set_title(KEY.split('_')[1]+f' s={p.s:.0f} z={p.z:.1f}')
plt.tight_layout();plt.savefig('/tmp/plan_%s.png'%KEY,dpi=70)
