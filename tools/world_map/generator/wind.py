# the wind farm at sea: four rows; the cable of each row goes from tower to tower to a platform, one thick cable goes ashore
import math
from shapely.geometry import LineString,Point
def farm(W):
    T=[(p[1],p[2]) for p in W['pts'] if p[0] in('turbine','seaturbine')]
    if not T: return [],None,None,[]
    R={}
    for x,y in T: R.setdefault(round((y-(x-27280)*.4133-12700)/330),[]).append((x,y))
    shore=min((l['l'].coords[0] for l in W['lines'] if l['k']=='seacable'),key=lambda c:math.dist(c,(27119,12528)),default=(27119,12528))
    P=(27040.,13130.);L=[]
    for k in sorted(R): r=sorted(R[k]);L.append([P,r[0]]+r[1:])
    return L,P,[P,(27010,12900),(27050,12700),tuple(shore)],T
ISLAND=[(19290,5600),(19700,6250),(20150,6900),(20500,7330),(20720,7500),(20963,7597)]      # the cable that joins the two islands
