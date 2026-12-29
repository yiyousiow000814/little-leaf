# 给每一间加上：在哪里（位置）和外面长什么样（外观）。单位米；u 往右、v 往屋里、z 从一楼地板往上
import json,math,random,sys,os
import numpy as np
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union,linemerge
exec(open('/tmp/r/di/out.py').read().split('def rails(h,zt)')[0].split("OLD=")[0]);_s=open('/tmp/r/di/out.py').read();r2=lambda x:round(float(x),2)
pts=lambda P,e=.02:[[r2(x),r2(y)] for x,y in P.simplify(e).exterior.coords[:-1]]
exec(_s[_s.index('WC=[['):_s.index('def rails(h,zt)')])
J=json.load(open('位置.json'));SG=json.load(open('sg.json'));S=json.load(open('spec.json'));BB={b['编号']:b for b in J['屋']}
FW=json.load(open('墙的位置.json')) if os.path.exists('墙的位置.json') else {}
WC+=[['#a8875a','#c2a36c'],['#9b7a58','#7c5f42'],['#bfa983','#a48c65'],['#8a8a62','#a3a077'],['#b58f5e','#94714a']]
LC_+=[['#5f9c5c','#4f8a58','#86b56a'],['#b8bf62','#8fae5c','#d3b257'],['#7fae7a','#9cc48f','#5f9466'],['#6f9f4e','#93bb58','#b3a24e']]
NM={'住家':['一条藤上晾着的布','长蘑菇的旧木头','装雨水的石盆','捆好的枯枝','一排小花盆','树墩凳子','矮鞋架','晒蘑菇的平筐','空果篮叠着','靠墙的短梯','小孩的树皮小船','倒放着晾干的木桶','种香草的长木槽','编到一半的藤椅','一双沾泥的靴子','喂鸟的小木盘']}
SZ={'一条藤上晾着的布':(2.0,.3,1.9),'长蘑菇的旧木头':(1.1,.4,.4),'装雨水的石盆':(.6,.6,.5),'捆好的枯枝':(.9,.45,.6),'一排小花盆':(1.2,.28,.35),'树墩凳子':(.42,.42,.42),'矮鞋架':(.8,.32,.45),'晒蘑菇的平筐':(.8,.8,.35),'空果篮叠着':(.5,.5,.75),'靠墙的短梯':(.5,.35,1.9),'小孩的树皮小船':(.6,.3,.25),'倒放着晾干的木桶':(.5,.5,.5),'种香草的长木槽':(1.3,.35,.45),'编到一半的藤椅':(.65,.65,.8),'一双沾泥的靴子':(.35,.35,.35),'喂鸟的小木盘':(.4,.4,1.2)}
SHOP={'弯枝家具铺':['还没上油的椅子','两根弯枝靠着墙'],'鞋铺':['一排试穿的木鞋','坐着试鞋的树墩'],'果汁铺':['装满果子的藤筐','喝完放杯子的木架'],'小苗铺':['三层小苗木架','装土的木槽'],'菜铺':['斜着摆的菜筐','称东西的木秤'],'旧物铺':['一箱旧东西，随便翻','少一条腿的凳子'],'糖铺':['小孩踮脚用的木墩','装糖的叶袋挂架'],'橡果面包铺':['晾面包的木架','装橡果的藤筐'],'鸟食铺':['喂鸟的小木盘','装种子的布袋'],'斗篷铺':['挂斗篷的木架','晾着的一卷布'],'热汤小馆':['两张树墩小桌','叠着的木碗架'],'颜料铺':['磨颜料的石盘','试颜色的木板'],'绳篮铺':['一摞大小不一的篮子','没编完的绳子绕在桩上'],'果干坚果铺':['晒果干的平筐','装坚果的藤筐'],'香皂铺':['切好晾着的香皂架','洗手的石盆'],'剪发铺':['等的人坐的长凳','照头发的水盆']}
PUB=['给大家坐的长凳','装雨水的石盆','一排小花盆','树墩凳子','放鞋的长木架','喂鸟的小木盘']
BRK=['一扇木窗板掉了一边，用藤绑着','门边的灯果不亮了，还没换','门檐有两片叶子枯黄了','前墙有一小块换过，颜色比旁边新','窗上一小格用树皮补着','栏杆的一段藤换过，颜色浅一点','一根柱子裂了，外面绕了一圈藤']
WD=[];
for w in J['木头']:
    q=np.array(w['点']);u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:3],axis=0),axis=1))];t=np.arange(0,u[-1],1.);WD.append(np.column_stack([np.interp(t,u,q[:,i]) for i in range(4)]))
WD=np.concatenate(WD)
def limb(x,y,z,up):            # 屋子上面（或下面）最近的那根枝：轴心和半径
    d=np.hypot(WD[:,0]-x,WD[:,1]-y);e=(WD[:,2]-np.sqrt(np.maximum(WD[:,3]**2-d**2,0))-z) if up else (z-WD[:,2]);m=(d<WD[:,3]*1.15+(9 if up else 2))&((e>-3)&(e<45) if up else (abs(z-WD[:,2]-WD[:,3])<9))
    if not m.any():return None
    k=np.flatnonzero(m);return WD[k[np.argmin(abs(e[k])+d[k]*.5 if up else d[k])]]
PT=[(np.array(w['中线'],float)[:,1:],w['宽'],w['类'],w['名']) for w in J['走法']]
ISS=[]
def one(s):
    i=s['古树上'];b=BB[i];R=random.Random(i*131+7);f=b['门朝'];o=b['地板中心'];z0=o[2];cc=(-math.sin(f),math.cos(f));out=(math.cos(f),math.sin(f));front=bool(s['木洞']);dw=(b['门前的点'][0]-o[0])*out[0]+(b['门前的点'][1]-o[1])*out[1]
    if front:
        q=FW.get(str(i))
        if q:fw,fr=q['fw'],q['fr']
        else:fr=max(b['墙离洞口'],.6);fw=dw-.8-fr
        off=fw
    else:off=s['深']/2+s.get('挪',[0,0])[1];fr=None
    su=s.get('挪',[0,0])[0];og=(o[0]+out[0]*off+cc[0]*su,o[1]+out[1]*off+cc[1]*su);s['位置']=dict(门面正中=[r2(og[0]),r2(og[1])],往右=[round(cc[0],4),round(cc[1],4)],往屋里=[round(-out[0],4),round(-out[1],4)],一楼地板海拔=r2(z0));loc=lambda p:((p[0]-og[0])*cc[0]+(p[1]-og[1])*cc[1],-((p[0]-og[0])*out[0]+(p[1]-og[1])*out[1]))
    dm=next(d for d in s['里面'][0]['门'] if d['种']=='大门')['中'];gp=loc(b['门前的点']);n=len(s['里面']);k=i*7+i//5;W=dict(墙色=WC[(i*7+i//11)%len(WC)],叶色=LC_[(i*4+i//9)%len(LC_)]);home=s['用途']=='住家'
    # 到门前来的路（同一个高度的那一段）
    near=[]
    for P,w,c,nm in PT:
        m=(np.hypot(P[:,0]-o[0],P[:,1]-o[1])<14)&(abs(P[:,2]-z0)<.35)
        for j in np.flatnonzero(m[:-1]&m[1:]):near.append((LineString([loc(P[j]),loc(P[j+1])]),w,c))
    H=b['高'];fh=s['里面'][1]['底'] if n>1 else 0;zc=r2(fh+2.6)
    ends=[]
    for B_ in J['木桥']:
        for e in(B_[0],B_[-1]):
            if math.dist(e[:2],o[:2])<11 and abs(e[2]-z0)<1.:ends.append(loc(e))
    if b.get('桥接到'):ends.append(loc(b['桥接到']))
    if front:
        q=SG[str(i)];L=Polygon([[q*x,y] for x,y in b['轮廓']]).buffer(0);L=max(getattr(L,'geoms',[L]),key=lambda g:g.area);x0,_,x1,_=L.intersection(box(-99,0,99,.6)).bounds;full=H<zc+4.6 and R.random()<.5 or H<=zc+1.7;leafy=(not full) or b['凹处']=='整片凹陷'
        top=r2(zc+.15) if leafy else r2(H);w_=L.intersection(box(-99,0,99,top));w_=max(getattr(w_,'geoms',[w_]),key=lambda g:g.area);W['洞口']=dict(轮廓=pts(L,.05),往里=r2(fr),说明='洞口的边就是树皮，慢慢往里弯进去，没有凸出来的边。墙站在洞口后面')
        F=dict(轮廓=pts(w_,.04),墙顶=top,柱子=[],横梁=[],板=[])
        for l,Q in enumerate(s['里面']):
            za=Q['底'];zb=r2(s['里面'][l+1]['底']) if l<n-1 else top;op=sorted([(v['中'][0]-v['宽']/2,v['中'][0]+v['宽']/2) for v in Q['窗'] if abs(v['中'][1])<.3]+([(dm[0]-.62,dm[0]+.62)] if l==0 else []));a,_,c,_=w_.intersection(box(-99,za+.3,99,min(za+2.2,zb))).bounds;X=[a]
            for (p,q_) in zip([(a,a)]+op,op+[(c,c)]):
                g=q_[0]-p[1]
                if g>1.9:X+=[p[1]+.2+R.uniform(0,.1),q_[0]-.2-R.uniform(0,.1)]
                elif g>.34:X.append((p[1]+q_[0])/2)
            X=[x for j,x in enumerate(X) if a+.35<x<c-.35];X=[x for j,x in enumerate(X) if j==0 or x-X[j-1]>.3]
            for x in X:F['柱子'].append(dict(u=r2(x),从=r2(za),到=r2(zb),上头歪=r2(R.uniform(-.12,.12)),粗=r2(R.uniform(.10,.15))))
            Y=[a]+X+[c];pr=None
            for a_,c_ in zip(Y,Y[1:]):
                if c_-a_<.15:continue
                m=R.choice([x for x in('编枝','编枝','竖木片','竖木片','横木片','树皮片') if x!=pr]);pr=m;F['板'].append(dict(层=l+1,从=r2(a_),到=r2(c_),做法=m))
            if l:F['横梁'].append(dict(z=r2(za),从=r2(a),到=r2(c),粗=r2(R.uniform(.13,.17))))
        F['横梁'].append(dict(z=r2(min(top,zc)),从=r2(w_.bounds[0]),到=r2(w_.bounds[2]),粗=.13)) if leafy else 0
        W['前墙']=F
        if leafy:a,_,c,_=w_.intersection(box(-99,top-.7,99,top)).bounds;W['叶顶']=dict(从=r2(a-.5),到=r2(c+.5),后面高=r2(top+R.uniform(1.1,1.7)),前面高=r2(top-R.uniform(.1,.35)),伸出=r2(min(fr+.4,R.uniform(1.4,2.1))),斜=r2(R.choice([-1,1])*R.uniform(.03,.17)),做法=R.choice(['叶瓦','叶瓦','树皮瓦','厚苔','垂叶']),说明='盖住屋子，两头塞进树皮里。以上的洞口只往里凹 1 米，看不到屋里')
        if leafy and W['叶顶']['做法']=='垂叶':W['叶顶'].update(后面高=r2(top+.25),前面高=r2(top+.05),伸出=r2(R.uniform(.55,.8)),垂=r2(R.uniform(.7,1.3)))
        if full and H>zc+1.7:
            F['横梁'].append(dict(z=zc,从=r2(w_.intersection(box(-99,zc-.1,99,zc+.1)).bounds[0]),到=r2(w_.intersection(box(-99,zc-.1,99,zc+.1)).bounds[2]),粗=.14));F['气窗']=[]
            for _ in range(40):
                u,z_,w1,h1=R.uniform(*w_.bounds[::2]),R.uniform(zc+.45,top-.5),R.uniform(.4,.8),R.uniform(.4,.7);g=box(u-w1/2,z_-h1/2,u+w1/2,z_+h1/2)
                if len(F['气窗'])<R.choice([1,2,2]) and w_.buffer(-.3).contains(g) and all(g.distance(box(q['u']-q['宽']/2,q['z']-q['高']/2,q['u']+q['宽']/2,q['z']+q['高']/2))>.5 for q in F['气窗']):F['气窗'].append(dict(u=r2(u),z=r2(z_),宽=r2(w1),高=r2(h1)))
        elif n>1 and R.random()<.4:a,_,c,_=w_.intersection(box(-99,fh-.1,99,fh+.1)).bounds;W['腰檐']=dict(从=r2(a+(c-a)*R.uniform(0,.35)),到=r2(c-(c-a)*R.uniform(0,.35)),后面高=r2(fh+.35),前面高=r2(fh-.15),伸出=r2(R.uniform(.7,1.05)))
        yd=box(x0+.1,-fr,x1-.1,0);add=[l.buffer(w/2+.05,cap_style=2) for l,w,c in near];arr=LineString([(dm[0],-.1),gp]).buffer(.95,cap_style=2);Y=unary_union([yd,arr]).buffer(.02).buffer(-.02)
        gaps=unary_union(add+[Point(gp).buffer(1.05)])
        edge=[LineString([(x0+.1,-fr),(x1-.1,-fr)])] ;body=box(-99,0,99,99)
    else:
        O=[Polygon(Q['里面的边']).buffer(.22) for Q in s['里面']];B=[]
        for l,P in enumerate(O):
            tp=l==n-1;d=dict(层=l+1,底=s['里面'][l]['底'],边=pts(P),墙高=2.45 if tp else s['里面'][1]['底'],墙=R.choice(['编枝','编枝','竖木片','横木片']))
            if tp:d['屋脊']=roof(P,d['底'],2.45,max(H*1.12,d['底']+3.5),R,None);d['檐']=r2(R.uniform(.5,.95));d['屋顶做法']=R.choice(['叶瓦','叶瓦','叶瓦','树皮瓦','厚苔']);d['叶子几排']=R.choice([4,5,6]);d['墙顶斜']=[r2(R.uniform(-.07,.07)),r2(R.uniform(-.05,.05)),r2(P.centroid.x),r2(P.centroid.y)]
            else:
                e=P.difference(O[1]).buffer(-.12).buffer(.12);d['露出来的顶']=[pts(g) for g in getattr(e,'geoms',[e]) if g.geom_type=='Polygon' and g.area>.4]
                if R.random()<.6:d['腰檐']=dict(从=r2(R.random()),长=r2(R.uniform(.35,.9)),宽=r2(R.uniform(.5,.85)),说明='两排往外垂的大叶子，围着墙的这一段')
            B.append(d)
        W['屋身']=B;U=unary_union(O);body=O[0];wo=lambda u,v:(og[0]+cc[0]*u-out[0]*v,og[1]+cc[1]*u-out[1]*v)
        if b['凹处']=='枝下面':          # 屋顶不碰到上面的枝
            for p in B[-1]['屋脊']:
                x,y=wo(p[0],p[1]);d=np.hypot(WD[:,0]-x,WD[:,1]-y);k_=d<WD[:,3]
                if k_.any():
                    lo=WD[k_,2]-np.sqrt(WD[k_,3]**2-d[k_]**2)-z0;lo=lo[lo>0]
                    if len(lo):p[2]=r2(max(B[-1]['底']+2.75,min(p[2],float(lo.min())-.6)))
        if b['凹处']=='枝下面':
            D=O[0].buffer(1.4)
            for e in ends:
                q=D.exterior.interpolate(D.exterior.project(Point(e)))
                if not D.buffer(-.7).contains(Point(e)):D=D.union(LineString([D.centroid,e]).buffer(.85,cap_style=2).difference(O[0]))
            D=max(getattr(D,'geoms',[D]),key=lambda g:g.area);D=Polygon(D.exterior);D0=D;gz=[Point(e).buffer(1.0) for e in ends]
            if R.random()<.55:          # 不是每一间都有一整圈台子：只留从桥到门的那一边
                q=unary_union([LineString([(dm[0],dm[1]-.8),e]) for e in [gp]+ends]+[Point(dm[0]+R.choice((-1.6,1.6)),dm[1]-.4)]).convex_hull.buffer(R.uniform(1.25,1.7));d_=D.difference(O[0]).intersection(q);d_=max(getattr(d_,'geoms',[d_]),key=lambda g:g.area)
                if len(d_.interiors)==0 and all(d_.distance(Point(e))<.3 for e in ends+[gp]) and all(LineString([(dm[0],dm[1]-.8),e]).difference(O[0]).length>0 for e in ends):
                    t_=d_.buffer(-.31);t_=[g for g in getattr(t_,'geoms',[t_]) if g.distance(Point(dm[0],dm[1]-.45))<.15]
                    if t_ and all(t_[0].distance(Point(e))<.9 for e in ends+[gp]):D=d_
            W['托']=dict(种='活藤吊在上面的粗枝',底下=R.choice(['编成网的藤，像篮子','两根弯枝兜住','一层厚苔，挂着长藤和蕨','密密编起来的底，下面收成尖']),藤=[]);lm=limb(*o[:2],z0+zc+.5,True)
            if lm is None:ISS.append((i,'上面没有枝'))
            else:
                m=R.choice([4,5,6,7]);C=O[0].union(D).buffer(.05).exterior
                for j in range(m):
                    p=C.interpolate((j+R.uniform(-.2,.2))/m,normalized=True)
                    if any(g.buffer(.2).contains(p) for g in gz):p=C.interpolate((j+.5)/m,normalized=True)
                    x,y=wo(p.x,p.y);d=math.dist((x,y),lm[:2]);k_=min(1,lm[3]*max(.6,min(.93,math.dist(o[:2],lm[:2])/lm[3]))/max(d,.01));q=(lm[0]+(x-lm[0])*k_,lm[1]+(y-lm[1])*k_);h=lm[2]-math.sqrt(max(lm[3]**2-math.dist(q,lm[:2])**2,0));W['托']['藤'].append(dict(下=[r2(p.x),r2(p.y),-.1],上=[r2(v) for v in loc(q)]+[r2(h-z0)],粗=r2(R.uniform(.06,.1))))
        else:
            D=unary_union([O[0].buffer(R.uniform(.7,1.2)),LineString([dm,gp]).buffer(1.05,cap_style=2),Point(gp).buffer(1.05)]);D=Polygon(max(getattr(D,'geoms',[D]),key=lambda g:g.area).exterior);gz=[Point(gp).buffer(1.15)]+[l.buffer(w/2+.1) for l,w,c in near if c!='门前'];W['托']=dict(种='斜枝撑在粗枝背上',腿=[])
            C=D.buffer(-.5).exterior
            for j in range(7):
                p=C.interpolate(j/7+.03,normalized=True);x,y=wo(p.x,p.y);lm=limb(x,y,z0,False)
                if lm is None:continue
                d=math.dist((x,y),lm[:2]);h=lm[2]+math.sqrt(max(lm[3]**2-d*d,0))-z0;W['托']['腿'].append(dict(上=[r2(p.x),r2(p.y),-.15],下=[r2(p.x+R.uniform(-.3,.3)),r2(p.y+R.uniform(-.3,.3)),r2(min(-.4,max(h,-9)))],粗=r2(R.uniform(.13,.2))))
        Y=D;gaps=unary_union(gz);edge=[D.exterior.difference(O[0].buffer(.12))]
    rl=[]
    for e in edge:
        g=e.difference(gaps);g=linemerge(g) if g.geom_type=='MultiLineString' else g
        rl+=[[[r2(x),r2(y)] for x,y in q.simplify(.05).coords] for q in getattr(g,'geoms',[g]) if q.length>.5]
    way=unary_union([LineString([(dm[0],dm[1]-.1),(dm[0],dm[1]-.8),e]).buffer(.62) for e in ([gp]+([] if front else ends))]+[Point(dm).buffer(1.0)])
    if not front:way=way.union(D.difference(body.buffer(.55))).union(D.exterior.difference(O[0].buffer(.15)).buffer(.72)) if b['凹处']=='枝下面' else way
    sw=[v for v in s['里面'][0]['窗'] if v['样']=='店窗'];way=unary_union([way]+[Point(v['中'][0],v['中'][1]-.9).buffer(.95) for v in sw])
    W['门前']=dict(边=pts(Y.difference(body) if front else Y,.04),地='短木片，长短不齐',栏杆=rl,栏杆高=1.1,门前的点=[r2(v) for v in gp],**({'桥头':[[r2(v) for v in e] for e in ends]} if ends and not front else {}))
    # 摆出来的东西：靠着墙，不挡路、不挡店窗
    pool=list(NM['住家']) if home else SHOP.get(s['名字'],[])+R.sample(PUB,2);R.shuffle(pool) if home else 0;put=[];room=Y.difference(body.buffer(.05)).difference(way);want=R.choice([1,2,2,3,3,4]) if home else 4
    for t_ in pool:
        if len(put)>=want:break
        w,d,h=SZ.get(t_,(1.0,.45,.8));best=None
        for _ in range(60):
            if front:u=R.uniform(x0+.2,x1-.2);v=-.08-d/2;a=-90.
            else:
                c_=body.exterior;t=R.random()*c_.length;p,q=c_.interpolate(t),c_.interpolate((t+.1)%c_.length);nx,ny=(q.y-p.y)/.1,-(q.x-p.x)/.1
                if body.contains(Point(p.x+nx*.2,p.y+ny*.2)):nx,ny=-nx,-ny
                u,v=p.x+nx*(d/2+.1),p.y+ny*(d/2+.1);a=math.degrees(math.atan2(ny,nx))
            e=rad(a)+PI/2;g=Polygon([(u+math.cos(e)*w/2*i_-math.sin(e)*d/2*j_,v+math.sin(e)*w/2*i_+math.cos(e)*d/2*j_) for i_,j_ in((1,1),(-1,1),(-1,-1),(1,-1))])
            if room.buffer(.02).contains(g) and not any(g.distance(q)<.12 for _,q in put) and not (h>.9 and front and any(abs(q_['中'][0]-u)<(q_['宽']+w)/2 for q_ in s['里面'][0]['窗'])):best=g;break
        if best is not None:put.append((dict(东西=t_,心=[r2(u),r2(v)],朝=r2(a),宽=w,深=d,高=h),best))
    W['门前']['摆']=[p for p,_ in put];e=R.choice((1,-1));W['门灯']=[dict(偏=r2(e*R.uniform(.9,1.15)),高=r2(R.uniform(1.95,2.25)),亮=1)]+([dict(偏=r2(-e*1.0),高=2.1,亮=int(R.random()<.8))] if not home or R.random()<.3 else [])
    if home and R.random()<.62 or not home:W['门檐']=dict(宽=r2(R.uniform(1.7,2.3)),高=r2(2.45+R.uniform(0,.12)),后面高=r2(2.95+R.uniform(0,.1)),伸出=r2(R.uniform(.75,1.1)))
    for v in s['里面'][0]['窗']:
        if v['样']=='店窗':W['店檐']=dict(中=v['中'],宽=2.3,后面高=2.95,前面高=2.4,伸出=1.25)
    for Q in s['里面']:
        for v in Q['窗']:
            if v['样']!='店窗':
                if R.random()<.5 and v['宽']>.6:v['窗台']='一排小盆蕨'
                if R.random()<.45:v['木窗板']=R.choice(['左','右'])
    if R.random()<.18 and i%1==0:
        q=R.choice([x for x in BRK if not('门檐' in x and '门檐' not in W) and not('栏杆' in x and not rl) and not('窗板' in x and not any('木窗板' in v for Q in s['里面'] for v in Q['窗']))]);W['坏掉的']=q
    if not front:W['总高']=max(p[2] for p in W['屋身'][-1]['屋脊'])
    else:W['总高']=r2(W['叶顶']['后面高'] if 'leafy' in locals() and leafy else H)
    s['外观']=W
    # 走一遍：0.58 米宽的身体从路口走到门
    A=Y.buffer(.05).difference(body.buffer(.0)) if front else Y.difference(body);A=unary_union([A]+[LineString([dm,(dm[0],dm[1]-.4)]).buffer(.5)]).difference(unary_union([q for _,q in put]) if put else Polygon()).buffer(-.29)
    for e in [gp]+([] if front else ends):
        g=[q for q in getattr(A,'geoms',[A]) if q.distance(Point(dm[0],dm[1]-.45))<.12 and q.distance(Point(e))<(.35 if front else .95)]
        if not g:ISS.append((i,'走不到门',s['凹处'],[r2(v) for v in e],dm))
    if home and not b.get('桥接到') and not near:ISS.append((i,'门前没有路'))
if __name__=='__main__':
    import ren3;ren3.go(S)
    for s in S.values():one(s)
    json.dump(S,open('spec.json','w'),ensure_ascii=False);print(len(S),'问题',ISS);import collections
    print(collections.Counter(len(s['外观']['门前']['摆']) for s in S.values()),'叶顶',sum('叶顶' in s['外观'] for s in S.values()),'坏',sum('坏掉的' in s['外观'] for s in S.values()),'藤顶',sorted(max(q['上'][2] for q in s['外观']['托']['藤']) for s in S.values() if s['外观'].get('托',{}).get('藤'))[::4],'腿',[len(s['外观']['托']['腿']) for s in S.values() if '腿' in s['外观'].get('托',{})])
