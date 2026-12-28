# moat.py : the moats of 白鹤城 stand in level waters between stone walls (list352.py sets the levels); only the cells inside the moat change
import math
from shapely.geometry import Point
from shapely.prepared import prep
def moat(G,WL,areas,C=6.):
    G=G.copy();n=0;t=0
    for a in areas:
        for z,g in a.get('lvm',[]):
            p=prep(g);x0,y0,x1,y1=g.bounds
            for j in range(int(y0/C),int(y1/C)+1):
                for i in range(int(x0/C),int(x1/C)+1):
                    if p.contains(Point((i+.5)*C,(j+.5)*C)): WL[j,i]=z;t=max(t,abs(G[j,i]-z+2.2));G[j,i]=z-2.2;n+=1
    return G,WL,dict(cells=n,most=round(float(t),1))
