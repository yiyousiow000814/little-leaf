REG='小叶镇';O=(9333,65.10,7115);RNG=330.;NEAR=(-90,90,-120,120);GRA,GRB='#a9c777','#93b968';ROADC='#a3a5b1';WALKC='#d8c8ae'
HOLE=[];ROADHOLE=[(-53.3,-33.,-90.,70.),(-36,33.3,-64,94)]
HILLS=((620,-30,95,'#c3dccb',4),(560,-30,62,'#a9cfae',8));WALLS=['#f6ead2','#f3dfc4','#f7efe0','#ecd3bd','#e9e2cf'];ROOFS=['#c9705a','#b9604f','#8a9a86','#c98a5c','#9c6a58'];SHUT='#5f9078';GONE=set()
_z=[7052.1,7062.1,7072.1,7082,7092,7102,7112,7122,7132,7141.9,7151.9,7161.8,7171.7,7181.7];_h=[71.6,71.4,71.2,71.0,70.7,70.4,70.1,69.7,69.3,68.9,68.4,68.0,67.4,66.8]
import shapely as _sh
NEWST=_sh.unary_union([_sh.make_valid(_sh.Polygon(b['外圈'],[h for h in b['洞'] if len(h)>3])) for b in json.load(open('/tmp/t/street_/数据/范围.json'))['块']]).buffer(0);NEWST=_sh.transform(NEWST,lambda p:p-[O[0],O[2]]).buffer(.3).buffer(-.3).simplify(.08).intersection(_sh.box(-160,-120,-50,120))          # 新的站前街盖住的地方
RD=lambda Z:np.interp(Z,np.array(_z)-7115,np.array(_h)-65.1)
HG=lambda Z:np.interp(Z,[-60,-40,-30,-20,-10,0,10,20,30,40,60],np.array([70.95,70.9,70.9,70.8,70.6,70.3,69.9,69.6,69.2,68.9,68.3])-65.1)
WT=lambda Z:np.interp(Z,[-60,-14,2,25,42],[5.5,4.98,4.98,4.4,3.7])
WW=lambda Z:np.interp(Z,[-60,38,50,62,90],[4.98,4.98,3.55,2.2,1.4])
def rule(X,Z,h):
    h=h.copy();sm=lambda a,b,t:np.clip((t-a)/(b-a),0,1)
    k=(X>-22.6)&(X<33.2)&(Z>-62)&(Z<93);h[k]=np.minimum(h[k],-2.25)
    c=(X>-12)&(X<17);e=c&~k;h[e]=np.minimum(h[e],-1.75)                                  # 轨道往外
    k=(X<=-22.6)&(X>-37.5)&(Z>-64)&(Z<93);h[k]=np.where(np.abs(Z[k])<42,np.minimum(h[k],4.55),WW(Z[k])-.05)
    k=(X<=-31.)&(X>-64)&(Z>-92)&(Z<72);h[k]=np.minimum(h[k],RD(Z[k])-.22)
    k=(X<=-31.)&(X>-41)&(np.abs(Z)<46);h[k]=np.minimum(h[k],np.minimum(RD(Z[k])-.3,4.2))
    k=(X>=33.2)&(X<64)&(Z>-64)&(Z<64);t=sm(33.5,37.5,X[k]);b=sm(64,56,X[k]);v=(WT(Z[k])-.06)*(1-t)+(HG(Z[k])-.02)*t;h[k]=v*b+h[k]*(1-b)
    k=(X>=33.2)&(X<50)&(Z>-21)&(Z<11);h[k]=np.minimum(h[k],HG(Z[k])-.10)
    k=(X<=-52.)&(X>-64)&(Z>-60)&(Z<60);t=np.clip((-53.-X[k])/7,0,1)*sm(20,11,np.abs(Z[k]+4));h[k]=5.*t+RD(Z[k])*(1-t)-.05          # 新站前街到环镇路中间那一段
    if X.size:
        f=_sh.contains_xy(NEWST.buffer(.6),X,Z);h[f]-=.55
    return h
def PLATES():
    d=json.load(open('仓库/docs/design/world/codex/小叶镇/小叶车站/程序/Godot和图纸/shot_leaf.json'));L=[q for q in d['板'] if q[4] not in('#9fbf6e','#d9ccb2','#a3a2ac')];L=[q for q in L if not(q[4]=='#ecebec' and q[0][0]<-38)]+[q for q in json.load(open('/tmp/t/walk_test.json')) if q[4]=='#ecebec']
    h=lambda x,z:float(HG(z))+.075
    for i in range(9):x=44.6+1.15*i;L.append([[x,h(x,-7.),-7.],[x+.55,h(x,-7.),-7.],[x+.55,h(x,-2.),-2.],[x,h(x,-2.),-2.],'#ecebec'])          # 东口前的斑马线和中线
    for z in list(range(-58,-10,6))+list(range(2,58,6)):L.append([[49.9,h(0,z),z],[50.05,h(0,z),z],[50.05,h(0,z+3),z+3.],[49.9,h(0,z+3),z+3.],'#ecebec'])
    return L
STN=lambda x,z:-40<x<47 and -64<z<92
NS2=NEWST.buffer(2.)
NOTREE=lambda x,z:_sh.contains_xy(NS2,x,z) or (-62<x<40 and -66<z<94) or (-13<x<18) or (33<x<52 and -22<z<12)
TREES=[(-66,-60,1.3),(-68,-44,1.15),(-72.5,-13.1,.8),(-57,-31,.8),(-57,-43,.8),(-56.5,32,.8),(-57,43,.8),(-68,36,1.3),(-66,54,1.2),(36.5,-10.-17,1.1),(37,-36,1.2),(36.6,-48,1.0),(36.5,20,1.1),(37,30,1.2),(36.5,40,1.05),(36.3,-17.6,.9),(38.4,8.2,.9),(25,64,1.3),(30,76,1.4),(24,90,1.2),(26,-58,1.3),(31,-70,1.3),(-20,104,1.3),(-28,112,1.2),(24,108,1.3),(-20,-74,1.2),(-26,-84,1.3),(22,-84,1.2),(28,-98,1.3),(22,-112,1.2),(-20,-104,1.3)]

TREES+=[(x,z,.62,y) for x,z,y in json.load(open('/tmp/t/walk_trees.json'))]          # 正门前的街树
