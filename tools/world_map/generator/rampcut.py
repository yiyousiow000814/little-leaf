# a ramp as the page draws it: the last metres are the fan, so the ramp itself stops there
from shapely.geometry import LineString
import math
def cutramp(r):
    if not r.get('cut') or not r.get('h'): return r
    c=[q[:2] for q in r['l'].coords];h=list(r['h']);s=0;P=[c[0]];H=[h[0]]
    for i in range(1,len(c)):
        d=math.dist(c[i-1],c[i])
        if s+d>=r['cut']: t=(r['cut']-s)/d if d else 0;P.append((c[i-1][0]+(c[i][0]-c[i-1][0])*t,c[i-1][1]+(c[i][1]-c[i-1][1])*t));H.append(h[i-1]+(h[i]-h[i-1])*t);break
        P.append(c[i]);H.append(h[i]);s+=d
    return dict(r,l=LineString(P),h=H)
