import json,csv,math,pickle
from shapely.geometry import *
from shapely.ops import unary_union
from collections import Counter
C='/home/user/little-leaf/docs/design/world/codex/';P=C+'小叶镇/';W=pickle.load(open('/tmp/xk/g6.pkl','rb'))['W']
def ld(f):s=open(f).read();return json.loads(s),s
def sv(f,d,s):open(f,'w').write(json.dumps(d,ensure_ascii=False) if json.dumps(json.loads(s),ensure_ascii=False)==s.rstrip() else json.dumps(d,ensure_ascii=False,separators=(',',':')))
# 786
f=P+'房子设计/房子/没有街名.json';D,s=ld(f);h=next(h for h in D if h['编号']==786)
o=h['位置']['门面正中'];n=[round(o[0]-1.0342,2),round(o[1]-2.47,2)];R=h['位置']['往右'];I=h['位置']['往屋里'];uv=lambda q:((q[0]-n[0])*R[0]+(q[1]-n[1])*R[1],(q[0]-n[0])*I[0]+(q[1]-n[1])*I[1])
wc=[(8952.02,6806.14),(8958.18,6812.83),(8961.49,6809.78),(8955.32,6803.09)];q=[uv(c) for c in wc];print('矮屋 u v',[(round(a,2),round(b,2)) for a,b in q])
u0,u1=min(a for a,_ in q),max(a for a,_ in q);v0,v1=min(b for _,b in q),max(b for _,b in q);old=[-7.3,2.45,-2.85,11.55]
du=round(((u0+u1)-(old[0]+old[2]))/2,2);du=round(u1-(-2.85),2) if abs(u1+2.85)<.02 else 0.0;dv=round(((v0+v1)-(old[1]+old[3]))/2,2);print('du dv',du,dv)
sh=lambda r:[round(r[0]+du,2),round(r[1]+dv,2),round(r[2]+du,2),round(r[3]+dv,2)]
h['位置'].update(门面正中=n,一楼地板海拔=85.32,门前台阶=2);h['门前空地']=round(2.5,1)
e=h['外观'];e['窗']=[w for w in e['窗'] if not(w['层']==1 and w['面']=='W' and not w.get('块') and abs(w['中']-1.36)<.02)]
for w in e['窗']:
    if w.get('块')==1:w['中']=round(w['中']+(dv if w['面'] in 'WE' else du),2)
for b in e['块屋顶']+h['旁边的块']:b['范围']=sh(b['范围'])
for l in h['里面']:
    for r in l['房间']:
        if r['范围'][2]<=-2.8:
            r['范围']=sh(r['范围'])
            for k in r.get('家具',[])+(r.get('墙上') or []):k['范围']=sh(k['范围'])
            K=r['家具'];fx={('熨衣台',7.7):(6.85,8.15),('篮子',9.1):(8.17,8.57)}
            for k in K:
                for (nm,v),(a,b) in fx.items():
                    if k['东西']==nm and abs(k['范围'][1]-(v+dv))<.02 and k['范围'][0]>-3.4:k['范围'][1],k['范围'][3]=a,b;print('挪',nm,k['范围'])
            B=[(k['东西'],box(*k['范围'])) for k in K];print('叠',[(a[0],b[0]) for i,a in enumerate(B) for b in B[i+1:] if a[1].intersection(b[1]).area>.005],'挡门',[a for a,b in B if b.intersects(box(-3.75,5.8,-2.85,6.75))]);print('出房间',[a for a,b in B if b.difference(box(*r['范围']).buffer(.01)).area>.001])
sv(f,D,s)
f=P+'地图/房子周围的地.csv';L=list(csv.reader(open(f,encoding='utf-8-sig')));raw=open(f,'rb').read()
for r in L:
    if r[0]=='786':
        r[2]='85.32';r[3]='0.3'
        for k in(5,7,9):r[k]=str(round(float(r[k])+.4,1))
        r[11]='805:-1.1'
with open(f,'w',encoding='utf-8-sig' if raw[:3]==b'\xef\xbb\xbf' else 'utf-8',newline='') as fo:csv.writer(fo,lineterminator='\r\n' if b'\r\n' in raw else '\n').writerows(L)
# 车位平台
f=C+'共用/停车的地方/停车平台/小叶镇.json';D,s=ld(f);PL=D['平台'];st=Counter();walk=[g for g in W['surf']['w'] if g.distance(Point(8900,7000))<900]
road=unary_union([g for v in W['surf']['m'].values() for g in v if g.distance(Point(8900,7000))<900])
NEW={481:((9103.27,6876.75),79.85,79.06,6.4),495:((8873.34,6988.55),69.90,70.75,7.1),467:((8377.25,7076.42),64.0,63.05,8.1)}
R2=lambda g:[[round(x,2),round(y,2)] for x,y in g.exterior.coords[:-1]]
for r in csv.DictReader(open('/tmp/xm/每家的门和坡.csv',encoding='utf-8-sig')):
    i=int(r['家']);c=(float(r['车X']),float(r['车Z']));p=min((p for p in PL),key=lambda p:Polygon(p['平台']).distance(Point(c)));assert Polygon(p['平台']).distance(Point(c))<.6,i
    if i in(1052,):continue
    old=p['高']
    def seth(z):
        p['高']=z;p['斜向东']=p['斜向南']=0.0
        for t in p.get('四边旁边的地高多少',[]):t[2]=round(t[2]+old-z,1)
    if i in(786,936,945,1750,1873,1510,2271):continue
    u=(float(r['朝路X']),float(r['朝路Z']));g=(float(r['门X']),float(r['门Z']));v=(-u[1],u[0]);foot,top,Ln=float(r['坡脚高']),float(r['坡顶高']),float(r['坡长'])
    if i in NEW:
        n,top,foot,Ln=NEW[i];d=(n[0]-c[0],n[1]-c[1]);p['平台']=[[round(a+d[0],2),round(b+d[1],2)] for a,b in p['平台']];p['中心']=[round(p['中心'][0]+d[0],1),round(p['中心'][1]+d[1],1)];c=n
        for t in p['四边旁边的地高多少']:t[0]=round(t[0]+d[0],1);t[1]=round(t[1]+d[1],1)
        for t in p['车种类和位置']:t[1]=round(n[0],1);t[2]=round(n[1],1)
        st['挪']+=1
    seth(top)
    ray=LineString([g,(g[0]+u[0]*9,g[1]+u[1]*9)]);pv=min((ray.intersection(w).distance(Point(g)) for w in walk if w.intersects(ray)),default=None)
    if pv is None or pv>3:pv=.3;st['没有人行道']+=1
    e=(g[0]+u[0]*pv,g[1]+u[1]*pv);t=(e[0]-u[0]*Ln,e[1]-u[1]*Ln);h=1.75;p['斜坡']=R2(Polygon([(t[0]-v[0]*h,t[1]-v[1]*h),(t[0]+v[0]*h,t[1]+v[1]*h),(e[0]+v[0]*h,e[1]+v[1]*h),(e[0]-v[0]*h,e[1]-v[1]*h)]))
    p['斜坡坡度']=round(abs(top-foot)/Ln,3);p['坡脚高']=foot;p['坡顶高']=top;p['坡长']=Ln;p['大门']=[g[0],g[1]];p['朝路']=[u[0],u[1]];p['家']=i;p['没有路到']=False
    if '30 到 80' in r['做法'] or i in NEW:p['四周']='矮石墙，会掉下去超过 0.4 米的地方加栏杆'
    elif '30 厘米以内' in r['做法']:p['四周']='草坡'
    st['坡']+=1
at=lambda c:min(PL,key=lambda p:Polygon(p['平台']).distance(Point(c)))
def put(p,poly,z,cars,**k):
    q=Polygon(poly).centroid;old=p['高'];p.update(平台=[list(x) for x in poly],中心=[round(q.x,1),round(q.y,1)],高=z,斜向东=0.0,斜向南=0.0,几辆=len(cars),车种类和位置=cars,没有路到=False);p.pop('四边旁边的地高多少',None);p.update(k)
p=at((8966.7,6805.7));put(p,[(8961.75,6801.72),(8967.54,6808.0),(8969.93,6805.8),(8964.14,6799.52)],85.0,[['car',8965.5,6803.4]],斜坡=[[8967.54,6808.0],[8969.07,6809.66],[8971.46,6807.46],[8969.93,6805.8]],斜坡坡度=.11,坡脚高=84.77,坡顶高=85.0,坡长=2.1,大门=[8969.8,6808.17],朝路=[.678,.735],家=786)
a=at((8650.5,6876.4));b=at((8645.3,6884.8));assert a is not b
put(a,[(8645.11,6874.78),(8653.33,6875.5),(8652.84,6881.18),(8644.62,6880.47)],83.0,[['car_v',8647.9,6876.0],['car_g',8647.4,6878.9]],斜坡=[[8653.33,6875.5],[8654.62,6875.45],[8654.3,6879.25],[8653.01,6879.2]],四周='南边和东南角是矮石墙，墙顶 83.00，加压顶 0.11 和 0.8 米高的栏杆；六级台阶下到花园',大门=[8653.18,6877.28],朝路=[.996,.087],家=936);a.pop('斜坡坡度',None);a['斜坡说明']='路面比平地低 0.35 到高 0.33，是一小段扭着的坡，每条边直着接到路面';PL.remove(b);h_=a
def simple(c,**k):
    p=at(c);old=p['高'];
    if '高' in k:
        for t in p.get('四边旁边的地高多少',[]):t[2]=round(t[2]+old-k['高'],1)
        p['斜向东']=p['斜向南']=0.0
    p.update(k);p['没有路到']=False
def strip(a,b,w):return R2(LineString([a,b]).buffer(w/2,cap_style=2))
p=at((9358.9,6978.7));d=(9357.0-9358.9,6970.9-6978.7);k=[t for t in p['车种类和位置'] if t[0]=='van'];print('1750',p['车种类和位置'],p['平台'])
print('1873',at((9421.9,7311.8)));print('1510',at((8613.3,7677.0)));print('2271',at((8691.8,7653.7)))
json.dump(D,open('/tmp/xk/plat.json','w'),ensure_ascii=False);sv(f,D,s);print(st,D.get('地方'),len(PL))
# 停车和过马路
f=P+'地图/停车和过马路.json';D,s=ld(f);mv={(8966.7,6805.7):(8965.5,6803.4),(9106.2,6880.8):(9103.3,6876.8),(8875.3,6984.5):(8873.3,6988.6),(8377.7,7082.4):(8377.2,7076.4),(8650.5,6876.4):(8647.9,6876.0),(8645.3,6884.8):(8647.4,6878.9),(9358.9,6978.7):(9357.0,6970.9)}
for a,b in mv.items():
    z=[z for z in D['停车'] if math.dist((z['x'],z['y']),a)<.3];print(a,len(z))
    for q in z:q['x'],q['y']=b
sv(f,D,s)
