# 周围的地、路、邻居、树，给外面的图用
import json,math,csv,numpy as np
from PIL import Image
from shapely.geometry import shape,box,Point
from shapely.affinity import affine_transform
from geo import houses
OR={'旧城区':(9264,9390),'海边小镇':(5808,10560),'枫林城':(23946,5976),'灯河港':(23274,12660),'南角':(0,0),'城外':(0,0)}
HM={};GJ={}
def gnd(p,x,y):
    if p not in HM:HM[p]=np.array(Image.open(f'/tmp/w/{p}/地图/高度图_16位.png')).astype(float)/50-200
    h=HM[p];ox,oy=OR[p];i=min(max((x-ox)/6-.5,0),h.shape[1]-1.01);j=min(max((y-oy)/6-.5,0),h.shape[0]-1.01);a,c=int(i),int(j);u,v=i-a,j-c
    return (h[c,a]*(1-u)+h[c,a+1]*u)*(1-v)+(h[c+1,a]*(1-u)+h[c+1,a+1]*u)*v
def gj(p,n):
    if (p,n) not in GJ:GJ[p,n]=[(shape(f['geometry']),f['properties']) for f in json.load(open(f'/tmp/w/{p}/地图/{n}.geojson'))['features']]
    return GJ[p,n]
WALL={'城外':['#f1e6cc','#e9dfca','#e6d3b2','#efe7d6'],'南角':['#efe9dc','#e6decd','#ead8bd','#efe9dc','#cdd8d8'],'灯河港':['b:#d08a74','b:#e0a88e','#f3e8d6','b:#bb6e5e','#a9bcc8'],'旧城区':['p0','p1','p3','p5','h1','h0','p2'],'海边小镇':['#f3e8d2','#ecdcbc','#f1d8bc','#e5bb8e','#f6f0e2','#efe0c2'],'枫林城':['#e9e0cc','#d9cfb8','v:#7d5a3e','#efe8d8','v:#6b4a34']}
def ctx(b,R=60,flat=6,paint=(),sea=None,skip=(),grass=None,notree=False,near=True,lv=()):
    p=b.place;fr=b.fr;ca,sa=math.cos(fr.a),math.sin(fr.a);bb=[min(m['r'][0] for m in b.masses),min(m['r'][1] for m in b.masses),max(m['r'][2] for m in b.masses),max(m['r'][3] for m in b.masses)]
    W=lambda u,v:(fr.x+u*ca+v*sa,fr.y+u*sa-v*ca)
    cu,cv=(bb[0]+bb[2])/2,(bb[1]+bb[3])/2;st=2;n=int(2*R/st)+1;u0,v0=cu-R,cv-R
    own=[box(*m['r']) for m in b.masses];from shapely.ops import unary_union
    own=unary_union(own+[box(*q) for q in b.o.get('yard',[])]);Z=[]
    for j in range(n):
        row=[]
        for i in range(n):
            u,v=u0+i*st,v0+j*st;z=gnd(p,*W(u,v))-b.z0;d=own.distance(Point(u,v))
            k=min(1,max(0,(d-1.5)/flat));z=-.1*(1-k)+z*k;z=next((q[4] for q in lv if q[0]<=u<=q[2] and q[1]<=v<=q[3]),z);row.append(round(z-.02,2))
        Z.append(row)
    T=lambda g:affine_transform(g,[ca,sa,sa,-ca,-(fr.x*ca+fr.y*sa),-(fr.x*sa-fr.y*ca)])
    area=box(u0,v0,u0+2*R,v0+2*R);P=[]
    COL={'巷子':'#cbbfa6','柏油':'#a9a69f','人行道':'#d3c8b2'}
    def pol(g):
        o=[]
        for q in getattr(g,'geoms',[g]):
            if q.geom_type=='Polygon' and q.area>.2:o.append([[[round(x,1),round(y,1)] for x,y in r.coords] for r in [q.exterior,*q.interiors]])
        return o
    wb=box(*(lambda c:(min(x[0] for x in c),min(x[1] for x in c),max(x[0] for x in c),max(x[1] for x in c)))([W(u0,v0),W(u0+2*R,v0),W(u0,v0+2*R),W(u0+2*R,v0+2*R)]))
    for g,q in gj(p,'路面'):
        if g.intersects(wb):
            c=T(g.intersection(wb)).intersection(area);c.is_empty or P.append([COL.get(q.get('material'),b.o.get('road','#c9bda6')),pol(c)])
    for c,r in paint:P.append([c,[[[[r[0],r[1]],[r[2],r[1]],[r[2],r[3]],[r[0],r[3]]]]] if len(r)==4 and not isinstance(r[0],(list,tuple)) else [[r]]])
    near_=[];Bq,Hq=houses(p)
    if near:
        for i,q in Bq.items():
            if i in b.ids or i in skip or not q['parts']:continue
            k=q['parts'][0]
            u,v=fr.loc(k['x'],k['y'])
            if max(abs(u-cu),abs(v-cv))>R-4:continue
            h=Hq[i];ms=[];wn=[]
            for k in q['parts']:
                u,v=fr.loc(k['x'],k['y']);ang=(k['angle']-fr.a)
                ms.append((u,v,k['w'],k['d'],ang,k))
            near_.append(dict(id=i,z=round(h[1]-b.z0,2),e=h[3],r=h[4],p=ms,c=WALL[p][i%len(WALL[p])]))
    # 邻居有自己的角度：每栋一个小坐标
    N=[]
    for q in near_:
        for u,v,w,d,a,k in q['p']:
            rk={'hip':'hip','flat':'flat','cone':'cone','dome':'dome','glass':'gable'}.get(k.get('roof'),'gable');ww=[]
            e=q['e'];g1='g%d'%(q['id']%3) if p=='旧城区' else q['c']
            for f in range(max(1,int(round(e/3.05)))):
                for F,L in(('S',w),('N',w),('W',d),('E',d)):
                    m=max(1,int(L/2.8))
                    if rk=='cone':continue
                    for t in range(m):
                        x=-L/2+L*(t+.5)/m;ww.append({'S':[x,0,1+f*3+.0,0],'N':[-x,d,1+f*3,3.14159],'W':[-w/2,d/2-x,1+f*3,-1.5708],'E':[w/2,d/2+x,1+f*3,1.5708]}[F])
            N.append(dict(id=q['id'],o=[round(u-math.sin(-a)*0,2),round(v,2),q['z'],round(-a,4)],d=d,m=[dict(r=[-w/2,0,w/2,d],z0=-5,z1=e,walls=[g1,q['c']],roof=dict(k=rk,h=max(.4,q['r']-e),m='t:'+(k.get('color') or '#8f5a44') if rk!='flat' else 'con',ov=.35),round=24 if rk=='cone' else 0,band=0)],w=[[round(t,2) for t in x] for x in ww]))
    tr=[]
    if not notree:
        for r in csv.reader(open(f'/tmp/w/{p}/地图/野树.csv',encoding='utf-8-sig')):
            if r[0]=='x':continue
            u,v=fr.loc(float(r[0]),float(r[1]))
            if max(abs(u-cu),abs(v-cv))<R-3 and own.distance(Point(u,v))>float(r[3])*.9:tr.append([round(u,1),round(v,1),round(float(r[4])-b.z0-.2,1),round(float(r[3])*1.9,1),{'白桦':'#a9b85a','橙黄秋叶树':'#e0a23c','红枫树':'#cf4f2f'}.get(r[2],'#7fa24e')])
    if sea is None:
        # 有海就放水面
        if any(z[0]+b.z0<-1 for z in Z) or any(z[-1]+b.z0<-1 for z in Z):sea=-b.z0
    return dict(n=n,st=st,u0=u0,v0=v0,z=Z,tex=1024,paint=P,near=N,trees=tr[:160],sea=sea,grass=grass)
