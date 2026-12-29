# two small car workshops (user 2026-12-29 09:10, okok可以, on five places that make cars): plots in a road frame, u along the road, v away from it
import math,json
from shapely.geometry import Polygon,LineString,mapping
def site(P,U,road,z):
    n=math.hypot(*U);U=(U[0]/n,U[1]/n);V=(-U[1],U[0]);O=(P[0]+V[0]*road,P[1]+V[1]*road)
    f=lambda u,v:(round(O[0]+U[0]*u+V[0]*v,2),round(O[1]+U[1]*u+V[1]*v,2));return U,V,f,z
S={'炉边车坊':site((11458.9,3684.0),(-.01,1),6,211.3),'坡羊车坊':site((6967.4,1242.1),(9.7,-2.3),6,30.2)}
yard=lambda f:Polygon([f(-17.5,.6),f(-3,.6),f(-3,-.3),f(3.5,-.3),f(3.5,.6),f(16,.6),f(16,20.5),f(-17.5,20.5)])
if __name__=='__main__':
    json.dump({k:dict(yard=mapping(yard(s[2])),z=s[3]) for k,s in S.items()},open('/tmp/h/yard369.json','w'),ensure_ascii=False)
