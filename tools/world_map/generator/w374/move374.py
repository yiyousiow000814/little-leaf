# 雪口驿四间贴路的房子往后退。apply(W) works on the map state (dict of blds/areas/lines/pts), used by the Codex folder and by the next map alike.
import math,json
from shapely.geometry import Polygon,LineString,Point
from shapely.affinity import translate
from shapely.ops import unary_union
def U(a,d,s=0): # d back, s to the right hand when looking at the house from the road
    u=(-math.cos(a),-math.sin(a));r=(-u[1],u[0]);return (u[0]*d+r[0]*s,u[1]*d+r[1]*s)
A={12031:0.3477544506973246,12020:0.3481667149505919,12030:0.37292624281840053,12022:0.13172238648564183}
def bk(i): # unit vector away from the road
    s,c=math.sin(A[i]),math.cos(A[i]);return (s,-c) if i in(12031,12030) else (-s,c)
MV={12031:(bk(12031)[0]*5.9,bk(12031)[1]*5.9),12020:(bk(12020)[0]*4.5,bk(12020)[1]*4.5),12030:(bk(12030)[0]*6,bk(12030)[1]*6),
    12022:(bk(12022)[0]*2.3+math.cos(A[12022])*2.0,bk(12022)[1]*2.3+math.sin(A[12022])*2.0)}
def strip(p,q,w):return LineString([p,q]).buffer(w/2,cap_style=2)
def near(L,xy,kind,t=.3,get=None):
    r=[k for k,p in L if p[0]==kind and math.hypot(p[1]-xy[0],p[2]-xy[1])<t];assert len(r)>=1,(kind,xy);return r[0]
def apply(W):
    blds,areas,lines,pts=(W[k] for k in('blds','areas','lines','pts'))
    it=lambda c:list(c.items()) if isinstance(c,dict) else list(enumerate(c))
    old={i:blds[i]['g'] for i in MV};door={}
    for i,(dx,dy) in MV.items():
        b=blds[i];b['g']=translate(b['g'],dx,dy);b['parts']=[(q[0]+dx,q[1]+dy)+tuple(q[2:]) for q in b['parts']];b['door']=(b['door'][0]+dx,b['door'][1]+dy);door[i]=b['door']
    walk=unary_union([g for g in (W['surf']['w'])if g.distance(Point(6790,1230))<140])
    def area(k,xy,mx=2000):
        c=[(a['g'].area,n) for n,a in it(areas) if a['k']==k and a['g'].buffer(.2).contains(Point(xy)) and a['g'].area<mx];assert c,(k,xy);return min(c)[1]
    def line(xy):
        c=min((l['l'].distance(Point(xy)),n) for n,l in it(lines) if l['k']=='fence');assert c[0]<.4,(xy,c);return c[1]
    new=[];addl=[];gone=[]
    # 12031
    n=area('yard',(6803,1206));areas[n]['g']=max(getattr(unary_union([areas[n]['g'],old[12031].buffer(.15)]).buffer(.1,join_style=2).buffer(-.1,join_style=2),'geoms',[unary_union([areas[n]['g'],old[12031].buffer(.15)]).buffer(.1,join_style=2).buffer(-.1,join_style=2)]),key=lambda g:g.area)
    lines[line((6802.5,1225.8))]['l']=LineString([(6799.75,1224.85),(6804.6,1226.6),(6804.9,1225.9),(6805.5,1225.6),(6806.1,1224.8),(6806.8,1222.8),(6807.6,1220.6)])
    lines[line((6812.2,1215.4))]['l']=LineString([(6807.6,1220.6),(6808.5,1220.5),(6810.4,1221.2),(6813.9,1210.0),(6813.1,1209.7),(6814.0,1207.3),(6801.15,1203.05),(6794.3,1222.35),(6794.6,1222.95),(6798.6,1224.42)])
    gone.append(line((6808.2,1223.1)))
    # 11 号有自己的车位：一扇车和人共用的大门，院子在门的右边，人从院子走到门口
    d=door[12031];b=bk(12031);r=(math.cos(A[12031]),math.sin(A[12031]));P=lambda s,u:(d[0]+r[0]*s-b[0]*u,d[1]+r[1]*s-b[1]*u)
    drv=strip(P(2.75,-2.0),P(2.75,6.3),3.4).difference(walk);drv=max(getattr(drv,'geoms',[drv]),key=lambda q:q.area)
    new.append(('dvc',drv));new.append(('walk',strip(P(-.65,.65),P(1.1,.65),1.3).difference(drv)))
    lines[line((6802.5,1225.8))]['l']=LineString([P(4.55,5.75),(6804.6,1226.6),(6804.9,1225.9),(6805.5,1225.6),(6806.1,1224.8),(6806.8,1222.8),(6807.6,1220.6)])
    n=line((6797,1223.8));c=list(lines[n]['l'].coords);lines[n]['l']=LineString(c[:-1]+[P(.95,5.75)])
    k=near(it(pts),(6799.23,1224.55),'bgate');g=P(2.75,5.75);tail=tuple(pts[k][3:])
    if tail and isinstance(tail[-1],dict):tail[-1]['properties'].update(kind='cgate_w2',angle=round(A[12031]+math.pi,3),scale=1.0);pts[k]=('cgate_w2',*g)+tail
    else:pts[k]=('cgate_w2',*g,A[12031]+math.pi,1.0)
    newp=[('dropk',*P(2.75,7.0),-1.223,1),('car_g',*P(2.75,2.4),A[12031]+math.pi/2,.95)]
    # 小路 9 号：车道口也装大门，外边补一段围栏
    newp.append(('cgate_w1',6776.75,1330.25,2.8751+math.pi,.9));addl.append([(6775.1,1330.65),(6777.35,1338.45),(6779.3,1338.35)])
    # 12020 (the forecourt is the yard that is already there)
    k=near(it(pts),(6776.49,1248.52),'round');pts[k]=('round',6771.4,1249.3)+tuple(pts[k][3:])
    # 12030
    k=near(it(pts),(6686.58,1183.88),'gdoor');g=(pts[k][1]+MV[12030][0],pts[k][2]+MV[12030][1]);pts[k]=('gdoor',*g)+tuple(pts[k][3:]);m=MV[12030];new.append(('dvc',strip(g,(g[0]-m[0]*1.05,g[1]-m[1]*1.05),3.3).difference(walk)));new.append(('walk',strip(door[12030],(door[12030][0]-m[0],door[12030][1]-m[1]),1.6).difference(walk)))
    # 12022
    k=near(it(pts),(6850.29,1257.24),'gdoor');g=(pts[k][1]+MV[12022][0],pts[k][2]+MV[12022][1]);pts[k]=('gdoor',*g)+tuple(pts[k][3:]);b=bk(12022);e=(g[0]-b[0]*5.9,g[1]-b[1]*5.9)
    dr=strip(g,e,3.3).difference(walk);n=area('dvc',(6850,1256.3));areas[n]['g']=max(getattr(dr,'geoms',[dr]),key=lambda q:q.area);drv=areas[n]['g']
    n=area('garden',(6841,1262));gd=Polygon([(6840.4,1254.3),(6842.4,1254.6),(6843.2,1254.1),(6848.1,1254.8),(6852.1,1255.4),(6852.7,1256.0),(6857.4,1256.6),(6856.05,1270.6),(6856.05,1274.6),(6842.45,1275.85),(6841.3,1271.4),(6839.3,1262.3)]).difference(walk.buffer(.02)).difference(drv);areas[n]['g']=max(getattr(gd,'geoms',[gd]),key=lambda q:q.area)
    c=(g[0]-b[0]*3.6,g[1]-b[1]*3.6);k=near(it(pts),(6850.22,1255.31),'cgate_w1');pts[k]=('cgate_w1',c[0],c[1])+tuple(pts[k][3:]);k=near(it(pts),(6850.67,1254.26),'dropk');pts[k]=('dropk',c[0]+.15,c[1]-1.15)+tuple(pts[k][3:])
    k=near(it(pts),(6841.148,1267.788),'sp_25');pts[k]=('sp_25',6840.2,1267.9)+tuple(pts[k][3:])
    d=door[12022];q=d[0]-b[0]*1.2,d[1]-b[1]*1.2;new.append(('walk',strip(q,(q[0]+3.4*math.cos(A[12022]),q[1]+3.4*math.sin(A[12022])),1.2).difference(drv)))
    lines[line((6839.9,1259.7))]['l']=LineString([(6850.6,1255.4),(6848.1,1255.0),(6843.2,1254.4),(6842.5,1254.8),(6840.6,1254.6),(6839.5,1262.3),(6840.8,1268.0)])
    lines[line((6847,1271.9))]['l']=LineString([(6840.8,1268.0),(6841.55,1271.4),(6842.65,1275.65),(6856.2,1274.4)])
    addl.append([(6854.2,1256.5),(6857.5,1256.9)])
    mk=lambda c,x:c.append(x) if isinstance(c,list) else c.__setitem__(max(c)+1000000,x)
    for k,g in new:mk(areas,dict(k=k,g=max(getattr(g,'geoms',[g]),key=lambda q:q.area)))
    for l in addl:mk(lines,dict(k='fence',l=LineString(l)))
    for q in newp:
        if isinstance(pts,dict):pts[max(pts)+1000000]=q
        else:pts.append(q)
    for n in gone:
        if isinstance(lines,dict):del lines[n]
        else:lines[n]=dict(k='gone374',l=lines[n]['l'])
    return old
