# rink.py : the two frozen ponds of 雪山村庄 lie level (user, 2026-12-28, design of 雪山村庄); the ground round them runs into the old slope within 30 m, houses and roads keep their height
import numpy as np
from shapely.geometry import Point
from shapely.prepared import prep
def rinks(G,areas,blds,roads,C=6.):
    G=G.copy();out=[]
    for a in areas:
        if a['k']!='ice' or not(11400<a['g'].centroid.x<11600 and 3000<a['g'].centroid.y<3250): continue
        g=a['g'];z=306.5 if g.area>1000 else 307.0;R=30 if g.area>1000 else 14;x0,y0,x1,y1=g.buffer(R+12).bounds;j0,j1,i0,i1=int(y0/C),int(y1/C)+1,int(x0/C),int(x1/C)+1
        ice=prep(g.buffer(2.2));ring=prep(g.buffer(R));hs=prep_union([b['g'].buffer(.8) for b in blds if b['g'].distance(g)<R+12]);rd=prep_union([r['l'].buffer(r['w']/2) for r in roads if not r.get('gone') and r['c'] in('main','street','lane','alley') and r['l'].distance(g)<R+12])
        sub=G[j0:j1,i0:i1].astype(float).copy();old=sub.copy();fix=np.ones(sub.shape,bool);isI=np.zeros(sub.shape,bool)
        for j in range(j0,j1):
            for i in range(i0,i1):
                p=Point((i+.5)*C,(j+.5)*C)
                if ice.contains(p): sub[j-j0,i-i0]=z;isI[j-j0,i-i0]=1
                elif ring.contains(p) and not hs.contains(p) and not rd.contains(p): fix[j-j0,i-i0]=0
        for _ in range(4000):
            q=np.pad(sub,1,mode='edge');m=(q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:])/4;sub=np.where(fix,sub,m)
        G[j0:j1,i0:i1]=sub;st=max(np.abs(np.diff(sub,axis=0)).max(),np.abs(np.diff(sub,axis=1)).max());out.append((a.get('n'),z,'ice cells',int(isI.sum()),'moved most',round(float(np.abs(sub-old).max()),1),'cells',int((np.abs(sub-old)>.02).sum()),'steepest step',round(float(st),1),'before',round(float(max(np.abs(np.diff(old,axis=0)).max(),np.abs(np.diff(old,axis=1)).max())),1)));out.append((sub.round(1),fix,isI))
    return G,out
def prep_union(L):
    from shapely.ops import unary_union
    from shapely.geometry import Polygon
    return prep(unary_union(L) if L else Polygon())
