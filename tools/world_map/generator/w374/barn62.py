import pickle,csv,math,json
from shapely.geometry import *;from shapely.ops import unary_union,nearest_points;from shapely.affinity import translate
from gate374 import gates
d=pickle.load(open('g5.pkl','rb'));W=d['W'];B,LN,PT,AR=W['blds'],W['lines'],W['pts'],W['areas'];FK={'fence':'w','hedge':'g','lowwall':'i','mudwall':'w','whitewall':'w'}
R=[r for r in csv.DictReader(open('/tmp/xm/每家的门和坡.csv',encoding='utf-8-sig'))];T={int(r['家']):r for r in R}
MAN={481,681,509,774,998,1744};DONE={786,936,945,1052}
walk=unary_union(W['surf']['w']) if 0 else None
def cutl(z,ks=FK,keep=.3):
    for l in list(LN):
        if l['k'] in ks and l['l'].intersects(z):
            g=l['l'].difference(z);LN.remove(l);LN.extend(dict(l,l=x) for x in getattr(g,'geoms',[g]) if x.length>keep)
def line(k,*c):LN.append(dict(k=k,l=LineString(c)))
gone=lambda t:PT.__setitem__(slice(None),[p for p in PT if not t(p)])
parts=lambda g:[x for x in getattr(g,'geoms',[g]) if x.geom_type=='Polygon' and x.area>.3]
def carve(z,ks=('garden','jgarden','court','lawn','yard','walk')):
    for a in list(AR):
        if a['k'] in ks and a['g'].intersects(z) and a['g'].area<900:
            p=parts(a['g'].difference(z));AR.remove(a);AR.extend(dict(a,g=x) for x in p)
ids=[int(r['家']) for r in R if r['门X'] and int(r['家']) not in MAN|DONE]
st,out=gates(W,{'小叶镇':[(i,0) for i in dict.fromkeys(ids)]});print(dict(st));B,LN,PT,AR=W['blds'],W['lines'],W['pts'],W['areas']
near=lambda q:min((i for i in B if B[i].get('door') and abs(B[i]['door'][0]-q[0])<40 and abs(B[i]['door'][1]-q[1])<40),key=lambda i:B[i]['g'].distance(Point(q)),default=None)
def man(i):
    r=T[i];m=(float(r['门X']),float(r['门Z']));u=(float(r['朝路X']),float(r['朝路Z']));k=None;an=math.atan2(u[0],-u[1])
    c=[l for l in LN if l['k'] in FK and l['l'].distance(Point(m))<.35]
    if c:
        L=c[0]['l'];k=c[0]['k'];s=L.project(Point(m));a,b=L.interpolate(max(0,s-.8)),L.interpolate(min(L.length,s+.8));t=math.atan2(b.y-a.y,b.x-a.x)
        if abs(math.sin(t-an))<.35:an=t
    k=k or 'fence';e=(math.cos(an),math.sin(an));P=lambda t,y=0:(m[0]+e[0]*t+u[0]*y,m[1]+e[1]*t+u[1]*y)
    cutl(LineString([P(-1.78),P(1.78)]).buffer(.9,cap_style=2))
    if not c:   # 两边的围栏接到门柱
        for sg in(-1,1):
            q=Point(P(sg*1.78));E=[Point(z) for l in LN if l['k'] in FK for z in(l['l'].coords[0],l['l'].coords[-1]) if .15<q.distance(Point(z))<1.6 and ((z[0]-m[0])*e[0]+(z[1]-m[1])*e[1])*sg>1.5]
            if E:z=min(E,key=q.distance);line(k,(q.x,q.y),(z.x,z.y))
    PT.append(('cgate_'+FK[k]+'2',*m,an,1.0));print('手做',i,k,bool(c))
    for p in [p for p in PT if p[0]=='bgate' and near(p[1:3])==i]:
        rel=(p[1]-m[0])*u[0]+(p[2]-m[1])*u[1];al=(p[1]-m[0])*e[0]+(p[2]-m[1])*e[1]
        if abs(rel)<1.5 and abs(al)<16:
            PT.remove(p);w=(math.cos(p[3]),math.sin(p[3]));E=[(((z[0]-p[1])*w[0]+(z[1]-p[2])*w[1]),z[:2],l['k']) for l in LN if l['k'] in FK for z in(l['l'].coords[0],l['l'].coords[-1]) if math.dist(z[:2],p[1:3])<1.6]
            lo=[x for x in E if x[0]<0];hi=[x for x in E if x[0]>0];print('  小门',round(al,1),bool(lo and hi))
            if lo and hi:line(lo[0][2],max(lo)[1],min(hi)[1])
for i in MAN:man(i)
# 车往里退的三家和两辆货车
MV={481:(9103.27,6876.75),495:(8873.34,6988.55),467:(8377.25,7076.42),1750:(9357.0,6970.9)}
for i,n in MV.items():
    r=T[i];o=(float(r['车X']),float(r['车Z']));k=min((k for k,p in enumerate(PT) if p[0]==r['车']),key=lambda k:math.dist(PT[k][1:3],o));p=PT[k];assert math.dist(p[1:3],o)<.2;PT[k]=(p[0],*n,*p[3:])
    if i!=1750:
        L=LineString([o,n]);u=((o[0]-n[0])/L.length,(o[1]-n[1])/L.length);z=LineString([(n[0]-u[0]*2.6,n[1]-u[1]*2.6),(float(r['门X']),float(r['门Z']))]).buffer(1.65,cap_style=2)
        bad=[(j,round(b['g'].intersection(z).area,2)) for j,b in B.items() if b['g'].intersects(z)];tr=[(p[0],round(p[1],1),round(p[2],1)) for p in PT if z.contains(Point(p[1:3])) and p[0] not in T[i]['车']]
        fl=[(l['k'],round(l['l'].intersection(z).length,1)) for l in LN if l['k'] in FK and l['l'].intersects(z.buffer(-.1))];print(i,'车道碰到',bad,tr,fl,[a['k'] for a in AR if a['g'].contains(Point(n))])
        hz=z.difference(unary_union([b['g'] for b in B.values() if b['g'].intersects(z)] or [Polygon()]).buffer(.05));carve(hz,('garden','jgarden','lawn','yard','walk','dvf','dvg'));AR.append(dict(k='court',g=max(parts(hz),key=lambda g:g.area)));cutl(z.buffer(-.05));gone(lambda p:z.contains(Point(p[1:3])) and p[0] in('greens','table','stump3','pottedtree','barrel','cloth','bench','bush','hedge','flowerbed','mops','hosec','bins2','cafeset','tableset','bike','barrow','herbs','round','birdt'))
gone(lambda p:p[0]=='round' and 0)
# 2271：挡在坡上的树移开 4 米
c=[(math.dist(p[1:3],(8689.4,7638.3)),k) for k,p in enumerate(PT) if math.dist(p[1:3],(8689.4,7638.3))<1.5];print('2271 树',[(PT[k][0],a) for a,k in c])
if c:k=min(c)[1];p=PT[k];PT[k]=(p[0],p[1]-.39*4,p[2]-.92*4,*p[3:])
# 786
b=B[786];mc=[(8954.13,6801.94),(8962.06,6810.55),(8966.25,6806.68),(8958.33,6798.08)];wc=[(8952.02,6806.14),(8958.18,6812.83),(8961.49,6809.78),(8955.32,6803.09)]
old=b['g'];M=Polygon(mc);Wg=Polygon(wc);ctr=lambda q:(sum(x for x,_ in q)/4,sum(y for _,y in q)/4);a0=b['parts'][0];dm=(ctr(mc)[0]-a0[0],ctr(mc)[1]-a0[1]);b['parts'][0]=(*ctr(mc),*a0[2:])
wv=Wg.difference(M);a1=b['parts'][1];print('786 主屋移',dm,'矮屋',Wg.area,a1[2]*a1[3]);
e=(math.cos(a1[4]),math.sin(a1[4]));w0=Point(a1[0],a1[1]);dw=None
b['parts'][1]=(*ctr(wc),4.5,*a1[3:])
b['door']=(b['door'][0]+dm[0],b['door'][1]+dm[1],*b['door'][2:]);b['g']=unary_union([M,Wg]).buffer(.05,join_style=2).buffer(-.05,join_style=2);new=b['g']
print('786 部分',[p[:5] for p in b['parts']],new.geom_type,[ (j,round(x['g'].intersection(new).area,2)) for j,x in B.items() if j!=786 and x['g'].distance(new)<.8])
gone(lambda p:p[0] in('bgate','bstep') and old.distance(Point(p[1:3]))<1.6)
hb=[(8962.95,6797.35),(8960.72,6794.92),(8953.95,6801.16)]
cutl(LineString([(8963.34,6796.62),(8959.64,6800.47),(8952,6807.7)]).buffer(.6));cutl(new.buffer(.15))
line('hedge',(8963.15,6797.18),*hb);line('hedge',(8965.2,6812.48),(8966.6,6811.19))
P786=Polygon(hb+[(8952.3,6805.9),(8962.9,6810.1),(8963.5,6797.3)])
gone(lambda p:p[0]=='greens' and P786.buffer(.7).contains(Point(p[1:3])))
drv=Polygon([(8961.75,6801.72),(8969.07,6809.66),(8971.46,6807.46),(8964.14,6799.52)]);pth=Polygon([(8963.53,6809.19),(8964.55,6810.29),(8967.34,6807.72),(8966.33,6806.62)])
back=Polygon([hb[0],hb[1],hb[2],(8956.5,6803.9),(8959.6,6800.9)]).buffer(.01)
gd=unary_union([back,old]);carve(unary_union([gd,new,drv,pth]),('garden','court','pkwalk'))
AR.extend(dict(k='garden',g=x) for x in parts(gd.difference(unary_union([new,drv,pth]))));AR.extend(dict(k='court',g=x) for x in parts(drv.difference(new)));AR.extend(dict(k='walk',g=x) for x in parts(pth.difference(drv).difference(new)))
g=(8969.8,6808.17);an=math.atan2(.678,-.735);e=(math.cos(an),math.sin(an));cutl(LineString([(g[0]-1.78*e[0],g[1]-1.78*e[1]),(g[0]+1.78*e[0],g[1]+1.78*e[1])]).buffer(.9,cap_style=2));PT.append(('cgate_g2',*g,an,1.0))
k=next(k for k,p in enumerate(PT) if p[0]=='car' and math.dist(p[1:3],(8966.7,6805.7))<.3);PT[k]=('car',8965.54,6803.4,*PT[k][3:])
cr=drv.intersection(new).area;print('786 车道压房子',round(cr,2),'车',Polygon([(8965.54+a*.678-c*.735,6803.4+a*.735+c*.678) for a,c in((-2.1,-.88),(2.1,-.88),(2.1,.88),(-2.1,.88))]).distance(new))
# 936
lot=Polygon([(8645.11,6874.78),(8653.33,6875.5),(8652.84,6881.18),(8644.62,6880.47)]);pts2=((8653.34,6875.44),(8653.02,6879.12))
cutl(Polygon([(8653.6,6875.5),(8655.2,6875.6),(8654.6,6881.33),(8652.5,6881.33)]).buffer(.05))
AR0=[a for a in AR if a['k'] in('garden','court') and a['g'].intersects(lot)]
carve(lot,('garden','court'));AR.append(dict(k='court',g=lot));AR.append(dict(k='court',g=Polygon([(8653.33,6875.5),(8654.62,6875.45),(8654.3,6879.25),(8653.0,6879.2)]))) 
carve(Polygon([(8653.34,6875.5),(8654.62,6875.45),(8654.3,6879.25),(8653.01,6879.2)]),('garden',))
q=Polygon([(8652.98,6879.25),(8654.3,6879.25),(8654.0,6881.3),(8652.86,6881.2)]);carve(q,('garden','court'));AR.append(dict(k='flower',g=q))
for k in('lowwall','fence'):line(k,(8653.03,6879.2),(8652.86,6881.19),(8646.41,6880.62));line(k,(8645.22,6880.52),(8644.62,6880.47))
line('fence',(8653.98,6881.33),(8652.86,6881.19))
m=tuple((a+b_)/2 for a,b_ in zip(*pts2));PT.append(('cgate_w2',*m,math.atan2(pts2[1][1]-pts2[0][1],pts2[1][0]-pts2[0][0]),round(3.7/3.5,3)))
gone(lambda p:p[0][:4]=='car_' and min(math.dist(p[1:3],(8650.5,6876.4)),math.dist(p[1:3],(8645.3,6884.8)))<.3)
PT.append(('car_v',8647.91,6876.04,math.atan2(.087,.996),1));PT.append(('car_g',8647.41,6878.91,math.atan2(-.342,.940),1))
dr=B[936]['door'];s0=(8645.6,6882.9)
stw=LineString([(8645.8,6880.65),(8645.6,6882.9)]).buffer(.6,cap_style=2);AR.append(dict(k='walk',g=stw))
for q in range(1,9):
    t=q/9;c0=(s0[0]+(dr[0]+.6-s0[0])*t,s0[1]+(6885.9-s0[1])*math.sin(t*math.pi/2) if t<.7 else 6885.9-(t-.7)*3.5);AR.append(dict(k='walk',g=Point(c0).buffer(.27,quad_segs=2)))
gone(lambda p:p[0]=='dropk' and math.dist(p[1:3],(8644.91,6889.34))<.3)
gone(lambda p:p[0] in('stump3','mops','table') and lot.buffer(.2).contains(Point(p[1:3])))
gone(lambda p:p[0] in('stump3','mops') and stw.buffer(.3).contains(Point(p[1:3])))
# 收尾：936 正面两个小门、495 前门的小门、998 多出来的大门
def shut(p,k):
    PT.remove(p);h=.75*p[4] if p[0]=='bgate' else 1.78*p[4];w=(math.cos(p[3]),math.sin(p[3]));E=[]
    for l in LN:
        if l['k'] in FK:
            for z in(l['l'].coords[0],l['l'].coords[-1]):
                if math.dist(z[:2],p[1:3])<h+1:E.append((((z[0]-p[1])*w[0]+(z[1]-p[2])*w[1]),z[:2],l['k']))
    lo=[x for x in E if x[0]<0];hi=[x for x in E if x[0]>0];print('关上',p[0],round(p[1],1),round(p[2],1),bool(lo and hi))
    if lo and hi:line(lo[0][2],min(lo,key=lambda x:abs(x[0]))[1],min(hi,key=lambda x:abs(x[0]))[1])
for p in [p for p in PT if p[0]=='bgate' and near(p[1:3]) in(936,495) and B[near(p[1:3])]['g'].distance(Point(p[1:3]))<9]:shut(p,0)
for p in [p for p in PT if p[0][:5]=='cgate' and near(p[1:3])==998 and math.dist(p[1:3],(float(T[998]['门X']),float(T[998]['门Z'])))>4 and B[998]['g'].distance(Point(p[1:3]))<6]:shut(p,0)
for i in(498,531,804,1809):
    m=(float(T[i]['门X']),float(T[i]['门Z']))
    for p in [p for p in PT if p[0][:5]=='cgate' and math.dist(p[1:3],m)<3]:shut(p,0)
    man(i)
for r in R:   # 从车到大门的路上不放小东西
    if not r['门X']:continue
    c=(float(r['车X']),float(r['车Z']));u=(float(r['朝路X']),float(r['朝路Z']));m=(float(r['门X']),float(r['门Z']));z=LineString([c,(m[0]+u[0]*1.5,m[1]+u[1]*1.5)]).buffer(1.3,cap_style=2)
    for k,p in enumerate(PT):
        if p[0] in('pottedtree','washtub','barrel','hosec','herbs') and z.contains(Point(p[1:3])):
            v=(-u[1],u[0]);s=(p[1]-c[0])*v[0]+(p[2]-c[1])*v[1]
            for sg in(1 if s>=0 else -1,-1 if s>=0 else 1):
                q=(p[1]+v[0]*(sg*1.75-s),p[2]+v[1]*(sg*1.75-s))
                if all(B[j]['g'].distance(Point(q))>.25 for j in B if B[j].get('door') and abs(B[j]['door'][0]-q[0])<25 and abs(B[j]['door'][1]-q[1])<25) and all(l['l'].distance(Point(q))>.3 for l in LN if l['k'] in FK):PT[k]=(p[0],*q,*p[3:]);print('挪开',p[0]);break
            else:PT[k]=('gone62',*p[1:]);print('拿掉',p[0])
gone(lambda p:p[0]=='gone62')
c=(float(T[998]['车X']),float(T[998]['车Z']));cutl(LineString([(c[0]-1.6,c[1]+1.5),(c[0]+3,c[1]+1.7)]).buffer(.5),('lowwall',))
d['leaf']=[int(r['家']) for r in R if int(r['家'])!=1052]+[805];d['gates']={};d['pairs']=[];pickle.dump(d,open('g6.pkl','wb'))
# 检查
G=[p for p in PT if p[0].startswith('cgate')];CK={'car','car2','car_r','car_g','car_w','car_b','car_y','car_v'}
for i in d['leaf']:
    c=B[i]['g'];z=c.buffer(14)
    for p in G:
        if not z.contains(Point(p[1:3])):continue
        e=(math.cos(p[3]),math.sin(p[3]));h=1.75*p[4];L=LineString([(p[1]-e[0]*h,p[2]-e[1]*h),(p[1]+e[0]*h,p[2]+e[1]*h)])
        for j,x in B.items():
            if x.get('door') and abs(x['door'][0]-p[1])<30 and x['g'].intersects(L.buffer(-.0)) :print('门碰房子',i,j)
        for l in LN:
            if l['k'] in FK and l['l'].intersection(L.buffer(.2,cap_style=2)).length>.35:print('门里有围栏',i,l['k'],round(p[1],1),round(p[2],1),round(l['l'].intersection(L.buffer(.2)).length,2))
