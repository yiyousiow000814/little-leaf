# 照 spec.json 画街：原点 = 相机附近。画面 X=地图x，Y=-地图y
import pickle;sys.path[:0]=['/tmp/w/src'];import ico
from shapely.geometry import Polygon,Point,box as SB
from shapely.ops import triangulate
SP=json.load(open(os.environ.get('SPEC','/tmp/w/spec_r.json')));OX,OY=json.loads(os.environ['ORG']);RAD=float(os.environ.get('RAD','75'));HOUR=float(os.environ.get('HOUR','20'))
SX=lambda p:(p[0]-OX,-(p[1]-OY));g0=.0;CX,CY=CAM[0],CAM[1]
wet=NIGHT
mat('ground','#a9a59b',.85);mat('conc','#bdb9b1',.8);mat('blk','#2f3640',.5);mat('ac','#dfe1df',.5);mat('pipe','#9aa1a3',.5);mat('gl',pick('#5aa3d6','#6f86a0','#1b2c4a'),.1,.1);mat('gl2',pick('#8fcdec','#8f9fb0','#24395c'),.1,.1);mat('shine',pick('#eefaff','#ffd9c0','#3d5a86'),.4);mat('floorin','#b89a74',.6);mat('wallin','#efe6d2',.7);mat('grass','#7f9f5a',.9);mat('soil','#6a5340',.9)
mat('r_asph',tex=TEX+'asph.png',rough=pick(.85,.8,.12),spec=pick(.3,.4,.6));mat('r_pave',tex=TEX+'pave.png',rough=pick(.8,.75,.22));mat('r_red','#a9755f',pick(.8,.8,.25));mat('r_lane','#8f8a82',pick(.8,.8,.18));mat('r_kerb','#c9c6be',pick(.7,.7,.3));mat('r_court','#b9b2a5',pick(.85,.85,.35));mat('cur','#e9e2d2',.9);mat('curl','#ffdca8',.6,em=.5,ec='#ffc27a')
for i,c in enumerate(['#c9523b','#3f7f86','#e2b13c','#6f8f5f','#7a5a88','#e08a5a','#4d6f9a','#efe6d2','#b98f62','#8a6448','#dfe5e4','#3a3d42']):mat('o%d'%i,c,.6)
q=pickle.load(open('/tmp/w/des.pkl','rb'));ox,oy=OX-25410,OY-10350
def flat(m,g,z,s=.25):
    for p in ([g] if g.geom_type=='Polygon' else getattr(g,'geoms',[])):
        if p.geom_type!='Polygon' or p.area<.02:continue
        import mapbox_earcut as me_,numpy as np
        R=[list(p.exterior.coords)[:-1]]+[list(r.coords)[:-1] for r in p.interiors];V=np.array([(x-ox,-(y-oy)) for r in R for x,y in r]);I=me_.triangulate_float64(V,np.cumsum([len(r) for r in R]).astype('uint32')).reshape(-1,3)
        for t in I:
            a=[tuple(V[i]) for i in t];sg=(a[1][0]-a[0][0])*(a[2][1]-a[0][1])-(a[1][1]-a[0][1])*(a[2][0]-a[0][0]);a=a if sg>0 else a[::-1];face(m,[(*v,z) for v in a],[(v[0]*s,v[1]*s) for v in a])
VW=SB(CX+ox-130,-CY+oy-130,CX+ox+130,-CY+oy+130)
face('ground',[(-300,-300,-.02),(300,-300,-.02),(300,300,-.02),(-300,300,-.02)])
RM={'人行道石板':('r_pave',.12),'柏油（大街）':('r_asph',.0),'平石收边':('r_kerb',.05),'步道红砖':('r_red',.11),'巷子':('r_lane',.03),'柏油':('r_asph',.0)}
for g,p in q[2]:
    if g.intersects(VW):m,z=RM[p['material']];flat(m,g.intersection(VW),z)
for g,p in q[3]:
    if g.intersects(VW):
        k=p['kind'];m,z={'court':('r_court',.02),'court_d':('r_court',.02),'park':('grass',.10),'lawn':('grass',.12),'pkwalk':('r_pave',.13),'walk':('r_pave',.06),'plaza':('r_pave',.1),'asphalt':('r_asph',.01),'parking':('r_asph',.01),'scramble':('paint',.006)}.get(k,(None,0))
        if m and k!='scramble':flat(m,g.intersection(VW),z)
class Wl:
    def __init__(s,a,b):s.a=a;s.l=math.dist(a,b);s.u=((b[0]-a[0])/s.l,(b[1]-a[1])/s.l);s.n=(s.u[1],-s.u[0])
    def p(s,t,o):return(s.a[0]+s.u[0]*t+s.n[0]*o,s.a[1]+s.u[1]*t+s.n[1]*o)
    def q(s,m,t0,t1,z0,z1,o=.03,uv=None):
        k=.25;face(m,[(*s.p(t0,o),z0),(*s.p(t1,o),z0),(*s.p(t1,o),z1),(*s.p(t0,o),z1)],uv or [(t0*k,z0*k),(t1*k,z0*k),(t1*k,z1*k),(t0*k,z1*k)])
    def bx(s,m,t0,t1,o0,o1,z0,z1):   # 前、上、下、两侧
        A=[s.p(t0,o1),s.p(t1,o1),s.p(t1,o0),s.p(t0,o0)];face(m,[(*A[0],z0),(*A[1],z0),(*A[1],z1),(*A[0],z1)],[(t0*.25,z0*.25),(t1*.25,z0*.25),(t1*.25,z1*.25),(t0*.25,z1*.25)])
        face(m,[(*A[1],z0),(*A[2],z0),(*A[2],z1),(*A[1],z1)]);face(m,[(*A[3],z0),(*A[0],z0),(*A[0],z1),(*A[3],z1)]);face(m,[(*A[0],z1),(*A[1],z1),(*A[2],z1),(*A[3],z1)]);face(m,[(*A[3],z0),(*A[2],z0),(*A[1],z0),(*A[0],z0)]);face(m,[(*A[2],z0),(*A[3],z0),(*A[3],z1),(*A[2],z1)])
def C_(c,r=.6,**k):return mat('c'+c+str(r)+str(k.get('em','')),c,r,**k)
def on(d,h=HOUR):
    a,b=d['开'],d['关'];b=b+24 if b<=a else b;return a<=h<b
def light(p,c,e,kind='POINT',r=.4,size=None,rot=None):
    l=bpy.data.lights.new('l',kind);l.energy=e;cc=lin(c);l.color=cc[:3]
    if kind=='AREA':l.shape='RECTANGLE';l.size,l.size_y=size
    else:l.shadow_soft_size=r
    o=bpy.data.objects.new('l',l);o.location=p
    if rot is not None:o.rotation_euler=rot
    S.collection.objects.link(o)
def MT(k,c):
    if k in('铝板','冲孔铝板'):return mat('al'+c,c,.55,.0)
    if k=='背漆玻璃':return mat('bg'+c,c,.12,.25)
    if k in('混凝土','深缝'):return C_(c,.8)
    k={'竖木板':'木板条','木纹板和灰泥':'灰泥'}.get(k,k);return mat('w'+k[:4]+c,tex=ico.wall2(k,c),rough=.72 if '瓷砖' not in k else .4)
mat('rgl','#bcd6da',.08,.1,alpha=.38);mat('rfr','#dfe8ea',.5,alpha=.85)
def fparts(s,W_,tops,near,rnd):
    E=s['外观'];mk=lambda m:Wl(W_(m[0],m[1]),W_(m[2],m[3]));lv=s['层数']
    for g in E.get('构件',[]):
        w=mk(g['墙'])
        if g['种'] in('底层墙面','顶层墙面'):continue
        if g['种']=='露台上的花草':
            z=tops[g['层'][0]-1];a,b=g['沿'];w.bx('white',a,b,-.8,-.2,z,z+.5);n=int((b-a)*(14 if near else 5))
            for _ in range(n):p=w.p(random.uniform(a,b),random.uniform(-.75,-.2));ball(random.choice(['leafD','leafE','leafC','leafC','g4']),(*p,z+.5+random.random()*.6),random.uniform(.12,.24),1,6,4)
            continue
        if g['种']=='爬墙的绿藤':
            z=0;a,b=g['沿'];h=g['高'][1];w.bx('white',a,b,.03,.36,z,.32);n=int((b-a)*(34 if near else 9))
            for _ in range(n):
                t=random.uniform(a,b);q=random.random();top=h*(.65+.35*math.sin(t*2.1+a)**2);p=w.p(t,random.uniform(.05,.2));ball(random.choice(['leafD','leafE','leafC','leafC']),(*p,z+.35+q**.8*(top-.35)),random.uniform(.10,.19),1,6,4)
            continue
        if not near and g['种'] in('检修走道','竖梃'):continue
        m=MT(g['料'],g['颜色']);a,b=g['沿'];o0,o1=g['伸'];h0,h1=g['高'];f0,f1=g['层']
        if '在' in g:
            for t in g['在']:w.bx(m,t-g['宽']/2,t+g['宽']/2,o0,o1,tops[f0-1]+h0,tops[f1-1]+h1)
            continue
        if g['种']=='立柱':w.bx(m,a,b,o0,o1,tops[f0-1],tops[f1-1]+3.0);continue
        for f in range(f0,f1+1):
            if g['种']=='勒脚':
                D=sorted((d['沿墙']-d['宽']/2-.1,d['沿墙']+d['宽']/2+.1) for d in E['门'] if d.get('墙') and math.dist(d['墙'][:2],g['墙'][:2])<.1);x=a
                for p,q in D+[(b,b)]:
                    if p-x>.05:w.bx(m,x,p,o0,o1,h0,h1)
                    x=max(x,q)
                continue
            w.bx(m,a,b,o0,o1,tops[f-1]+h0,tops[f-1]+h1)
    if dist_ok(s):
        for e in E.get('阳台',[]):balc(s,e,mk(e['墙']),tops[e['层']-1],near)
def dist_ok(s):return True
def balc(s,e,w,z,near):
    inn=e['式']=='凹进屋里';D=e['深'];t0,t1=e['沿'];O=0 if inn else D;I=-D if inn else 0;z-=.05;cm=MT(e['天花']['料'],e['天花']['颜色']);lm=C_('#e9e5dc',.7);f=e['层']
    w.bx(lm,t0,t1,I,O+(.04 if inn else 0),z-.17,z);w.bx(cm,t0,t1,I,O-.02,z-.2,z-.17)
    top=2.95+ (0)
    if inn and f==s['层数'] or not inn and f==s['层数']:w.bx(lm,t0,t1,I,O,z+2.9,z+3.05);w.bx(cm,t0,t1,I,O-.02,z+2.87,z+2.9)
    elif inn:w.bx(cm,t0,t1,I,O-.02,z+2.78,z+2.82)
    q=e.get('开口的上角')
    if q:
        R_=q['半径'];mm=MT(s['外观']['墙']['料'],s['外观']['墙']['颜色']);zt=z+2.82
        for sg,x in((1,t0),(-1,t1)):
            for i in range(6):
                a0,a1=math.pi/2*i/6,math.pi/2*(i+1)/6;P0=(x+sg*R_*(1-math.cos(a0)),zt-R_*(1-math.sin(a0)));P1=(x+sg*R_*(1-math.cos(a1)),zt-R_*(1-math.sin(a1)))
                for o_ in(-.0,-.12):
                    tri=[(*w.p(x,o_),zt),(*w.p(P0[0],o_),P0[1]),(*w.p(P1[0],o_),P1[1])];face(mm,tri);face(mm,tri[::-1])
                qd=[(*w.p(P0[0],0),P0[1]),(*w.p(P1[0],0),P1[1]),(*w.p(P1[0],-.12),P1[1]),(*w.p(P0[0],-.12),P0[1])];face(mm,qd);face(mm,qd[::-1])
    r=e['栏杆'];k=r['式'];c=r['颜色'];H=z+r['高']
    S_=[('f',t0,t1)]+([] if inn else [('s',t0,0),('s',t1,0)])
    if '几家' in e['式']:S_=[('f',t0,t1)]
    def seg(kind,a,b):
        if kind=='f':
            o1=O-.02 if not inn else -.01;o0=o1-.05
            if k=='玻璃':w.bx('rgl',a,b,o0+.02,o1-.01,z+.08,H-.04);w.bx('alu',a,b,o0,o1,H-.04,H);w.bx('alu',a,b,o0,o1,z,z+.08)
            elif k=='铝板':w.bx(MT('铝板',c),a,b,o0,o1,z-.12,H-.12);w.bx(C_(r['扶手'],.5),a,b,o0-.01,o1+.01,H-.04,H);[w.bx('blk',x-.015,x+.015,o0+.01,o1-.01,H-.13,H-.03) for x in (a+.1,(a+b)/2,b-.1)]
            elif k=='半墙':w.bx(MT(s['外观']['墙']['料'],c),a,b,o1-.12,o1+.01,z-.17,H-.06);w.bx(C_(r['扶手'],.7),a,b,o1-.15,o1+.04,H-.06,H)
            else:
                m=C_(c,.45);w.bx(m,a,b,o0,o1,H-.04,H);w.bx(m,a,b,o0,o1,z+.08,z+.11);x=a+.06
                while x<b and near:w.bx(m,x-.008,x+.008,o0+.015,o1-.015,z+.1,H-.03);x+=.11
        else:
            q0,q1=a-.025,a+.025;m={'玻璃':'rgl','铝板':MT('铝板',c),'半墙':MT(s['外观']['墙']['料'],c)}.get(k)
            if m:w.bx(m,q0,q1,0,O-.03,z-.0,H-.06);w.bx('alu',q0,q1,0,O-.03,H-.05,H)
            else:
                m=C_(c,.45);w.bx(m,q0,q1,0,O-.03,H-.04,H);y=.08
                while y<O-.05 and near:w.bx(m,a-.008,a+.008,y,y+.016,z,H-.03);y+=.11
    for q in S_:seg(*q)
    if '几家' in e['式']:
        for x in(t0,t1):w.bx('rfr',x-.02,x+.02,.02,O-.1,z,z+2.0);w.bx('alu',x-.025,x+.025,O-.12,O-.08,z,z+2.8)
    if e.get('外面加玻璃'):
        n=4
        for i in range(n):x=t0+(t1-t0)*i/n;w.bx('alu',x,x+.05,-.06,-.02,H,z+2.8)
        w.q('rgl',t0,t1,H,z+2.8,-.04)
    if not near:return
    g=lambda o:(O-o) if not inn else -o
    for it in e['东西']:
        a,b=it['沿'];o0,o1=g(it['从外边'][1]),g(it['从外边'][0]);n=it['东西'];h=it['高'];c=it.get('颜色','#dfe1df')
        if n=='空调外机':w.bx('ac',a,b,o0,o1,z+.05,z+h);p=w.p((a+b)/2-.1,o1+.005);disc('blk',(*p,z+.05+h/2),(*w.n,0),.2,seg=16)
        elif n=='长花盆':
            w.bx(C_(c,.8),a,b,o0,o1,z,z+.32)
            for i in range(int((b-a)*16)):p=w.p(random.uniform(a,b),random.uniform(o0,o1));ball(random.choice(['leafD','leafE','leafC','g4']),(*p,z+.35+random.random()*.6),random.uniform(.07,.13),1,6,4)
        elif n=='小桌和椅子':
            m=C_(c,.6);w.bx(m,a+.35,b-.35,o0+.05,o1-.05,z+.68,z+.72);p=w.p((a+b)/2,(o0+o1)/2);cyl(m,(*p,z),(*p,z+.68),.03,6);w.bx(m,a,a+.36,o0+.1,o1-.1,z+.4,z+.44);w.bx(m,a,a+.03,o0+.1,o1-.1,z,z+.85)
        else:p=w.p((a+b)/2,(o0+o1)/2);cl=C_(c,.5);[cyl('blk',(*w.p(a+.05+.32*math.cos(j*.5)+.2,(o0+o1)/2),z+q+.32*math.sin(j*.5)),(*w.p(a+.05+.32*math.cos(j*.5+.5)+.2,(o0+o1)/2),z+q+.32*math.sin(j*.5+.5)),.02,5) for j in range(13) for q in(.4,1.35)];cyl(cl,(*p,z+.4),(*p,z+1.35),.025,6)
    q=e.get('晾衣')
    if q:
        a,b=q['沿'];o=g(.45);w.bx('alu',a,b,o-.012,o+.012,z+2.05,z+2.075);n=len(q['衣服'])
        for i,k_ in enumerate(q['衣服']):
            wd,h={'衬衫':(.5,.7),'毛巾':(.35,.6),'床单':(1.0,1.1),'裤子':(.35,.95),'小衣服':(.3,.35)}[k_['东西']];c=a+(i+.5)*(b-a)/n;wd=min(wd,(b-a)/n-.05);w.bx(C_(k_['颜色'],.85),c-wd/2,c+wd/2,o-.01,o+.01,z+2.05-h,z+2.05)
    if e.get('竹帘'):q=e['竹帘'];o=g(.12);w.bx(MT('竖木板',q['颜色']),*q['沿'],o-.01,o+.01,z+q['从'],z+q['到'])
    if NIGHT|DUSK and e['灯']['亮']:p=w.p((t0+t1)/2,I+.12);ball(C_('#fff0cf',.4,em=2.2,ec='#ffdca0'),(*p,z+2.4),.09,1,8,6);light((*w.p((t0+t1)/2,I+.35),z+2.3),'#ffd9a0',14,r=.1)
def house(s):
    o=s['位置'];F0=SX(o['门面正中']);ux,uy=o['往右'][0],-o['往右'][1];vx,vy=o['往屋里'][0],-o['往屋里'][1];W_=lambda u,v:(F0[0]+ux*u+vx*v,F0[1]+uy*u+vy*v);E=s['外观'];dist=math.dist(W_(0,s['深']/2),(CX,CY));near=dist<RAD
    wm=mat('w'+E['墙']['料'][:4]+E['墙']['颜色'],tex=ico.wall2(E['墙']['料'],E['墙']['颜色']),rough=.75);fr=C_(E['窗框']['颜色'],.5);rnd=random.Random(s['编号']);tops=[0]+[l['地板'] for l in s['每层']][1:]+[s['总高']]
    WM={};AB={}
    if E.get('构件'):
        wm=MT(E['墙']['料'],E['墙']['颜色'])
        for g in E['构件']:
            if g['种'] in('底层墙面','顶层墙面'):
                for f in range(g['层'][0],g['层'][1]+1):WM[f]=MT(g['料'],g['颜色'])
        aw=MT(E['墙']['凹阳台里的墙']['料'],E['墙']['凹阳台里的墙']['颜色'])
        for e in E['阳台']:
            if e['式']=='凹进屋里':AB.setdefault(e['层'],[]).append(Polygon(e['范围']).buffer(.06))
        fparts(s,W_,tops,near,rnd)
    ops={}
    for w in E['窗']:ops.setdefault((w['层'],round(w['墙'][0],1),round(w['墙'][1],1)),[]).append((w,'w'))
    for w in E['橱窗']:ops.setdefault((1,round(w['墙'][0],1),round(w['墙'][1],1)),[]).append((w,'s'))
    for w in E['门']:
        if w.get('墙'):ops.setdefault((1,round(w['墙'][0],1),round(w['墙'][1],1)),[]).append((dict(w,中=w['沿墙'],底=0.0),'d'))
    glass_=E['墙'].get('画法')=='glass'
    for O_ in s['轮廓']:
        for P in O_['轮廓']:
            P=[p for i,p in enumerate(P) if math.dist(p,P[i-1])>.02];P=[p for i,p in enumerate(P) if abs((p[0]-P[i-1][0])*(P[(i+1)%len(P)][1]-p[1])-(p[1]-P[i-1][1])*(P[(i+1)%len(P)][0]-p[0]))>.004]
            if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(P,P[1:]+P[:1]))<0:P=P[::-1]
            z0,z1=tops[O_['从层']-1],tops[O_['到层']] if O_['到层']<=s['层数'] else s['总高'];Q=[W_(*p) for p in P];last=O_['到层']==s['层数']
            n=len(Q)
            import mapbox_earcut as me_,numpy as np
            for t in me_.triangulate_float64(np.array(Q),np.array([n],'uint32')).reshape(-1,3):
                a=[Q[i] for i in t];sg=(a[1][0]-a[0][0])*(a[2][1]-a[0][1])-(a[1][1]-a[0][1])*(a[2][0]-a[0][0]);a=a if sg>0 else a[::-1];face('conc',[(*v,z1-.02) for v in a])
            for i in range(n):
                w=Wl(Q[i],Q[(i+1)%n]);a=P[i]
                if w.l<.03:continue
                facing=(CX-w.a[0])*w.n[0]+(CY-w.a[1])*w.n[1]>-1
                if not facing and not NIGHT or dist>150:w.q(wm,0,w.l,z0,z1,0);continue
                for f in range(O_['从层'],O_['到层']+1):
                    y0,y1=tops[f-1],tops[f];H=[];a2=P[(i+1)%n];wm_=wm;wm=aw if AB.get(f) and any(g.contains(Point(a)) and g.contains(Point(a2)) for g in AB[f]) else WM.get(f,wm)
                    for d,k in ops.get((f,round(a[0],1),round(a[1],1)),[]):
                        t=d['中'];H.append((max(.0,t-d['宽']/2),min(w.l,t+d['宽']/2),y0+d['底'],min(y1-.02,y0+d['底']+d['高']),d,k))
                    H.sort(key=lambda h:h[0]);xs=sorted({0,w.l,*[h[0] for h in H],*[h[1] for h in H]})
                    for x0,x1 in zip(xs,xs[1:]):
                        if x1-x0<.004:continue
                        m=(x0+x1)/2;cut=sorted([(h[2],h[3]) for h in H if h[0]<m<h[1]]);z=y0
                        for c0,c1 in cut:
                            if c0>z+.004:w.q(wm,x0,x1,z,c0,0)
                            z=max(z,c1)
                        if y1>z+.004:w.q(wm,x0,x1,z,y1,0)
                    for x0,x1,b,t,d,k in H:opening(w,x0,x1,b,t,d,k,fr,rnd,near,s,E)
                    wm=wm_;ln=E['墙'].get('层间线')
                    if ln and f>1 and near:w.bx(C_(ln['颜色'],.7),0,w.l,0,max(.012,ln['伸出']),y0-ln['高']/2,y0+ln['高']/2)
                if E.get('竖片') and near:
                    k=E['竖片'];x=.5
                    while x<w.l and w.l>3:w.bx(C_(k['颜色'],.4),x-k['宽']/2,x+k['宽']/2,0,k['伸出'],max(3.4,z0),z1);x+=k['间距']
                if last and E['屋顶'].get('女儿墙'):
                    k=E['屋顶']['女儿墙'];w.bx(wm if not glass_ else 'conc',0,w.l,-k['厚'],0.0,z1-.02,z1+k['高']);w.bx('conc',0,w.l,-k['厚']-.03,.05,z1+k['高'],z1+k['高']+.06)
    fr_=Wl(W_(-60,0),W_(60,0));T=lambda u:u+60   # 正面那条线，招牌用
    for g in E['招牌']:sign(fr_,T,g,s,W_)
    for a in E['雨棚和布帘']:
        x0,x1=T(a['中']-a['宽']/2),T(a['中']+a['宽']/2);v=-a['在']
        if a['种'].startswith('布帘'):
            n=max(3,round(a['宽']/.38))
            for i in range(n):fr_.q(C_(a['颜色'][0],.8),x0+i*(x1-x0)/n+.015,x0+(i+1)*(x1-x0)/n-.015,a['底'],a['底']+a['高'],v+.08)
            fr_.bx('blk',x0-.1,x1+.1,v+.06,v+.09,a['底']+a['高'],a['底']+a['高']+.03)
        elif '条纹' in a['种']:
            n=max(4,round(a['宽']/.3));zt=a['底']+.55
            for i in range(n):
                m=C_(a['颜色'][i%2],.75);p,q_=x0+i*(x1-x0)/n,x0+(i+1)*(x1-x0)/n;A,B,C,D=fr_.p(p,v+a['伸出']),fr_.p(q_,v+a['伸出']),fr_.p(q_,v+.02),fr_.p(p,v+.02);face(m,[(*A,a['底']),(*B,a['底']),(*C,zt),(*D,zt)]);face(m,[(*D,zt-.01),(*C,zt-.01),(*B,a['底']-.01),(*A,a['底']-.01)]);fr_.q(m,p,q_,a['底']-.22,a['底'],v+a['伸出'])
        else:fr_.bx(C_(a['颜色'][0],.5),x0,x1,v,v+a['伸出'],a['底'],a['底']+a['高'])
    if near:
        for a in E['空调外机']:
            m=a['墙'];w=Wl(W_(m[0],m[1]),W_(m[2],m[3]));z=tops[a['层']-1]+a['底'];x0,x1=a['中']-.4,a['中']+.4;w.bx('ac',x0,x1,.04,.04+a['伸出'],z,z+a['高']);c=w.p(a['中']-.1,.05+a['伸出']);disc('blk',(*c,z+a['高']/2),(*w.n,0),.22,seg=20);[w.bx('blk',x,x+.04,0,.4,z-.05,z) for x in(x0+.08,x1-.12)]
        for p in E['管子']:c=W_(p['位置'][0],p['位置'][1]);cyl('pipe',(*c,p['从']),(*c,p['到']),p['粗']/2,8)
    R0=E['屋顶']
    for k in R0.get('每块',[]):
        a,b,c,d=k['范围'];e=k['挑檐'];a,b,c,d=a-e,b-e,c+e,d+e;z=s['总高'];h=k['屋脊比墙顶高'];rm=mat('rf'+k['料']+k['颜色'],tex=ico.roof(k['料'],k['颜色']),rough=.6)
        lr=k['屋脊方向']=='左右';hip=k['形']=='四面坡'
        if '一面坡' in k['形']:R=[(a,b,h),(c,b,h)]
        elif lr:m=(b+d)/2;i=min((d-b)/2,(c-a)/2-.05) if hip else 0;R=[(a+i,m,h),(c-i,m,h)]
        else:m=(a+c)/2;i=min((c-a)/2,(d-b)/2-.05) if hip else 0;R=[(m,b+i,h),(m,d-i,h)]
        A,B,C,D=(a,b,0),(c,b,0),(c,d,0),(a,d,0);p,q_=R
        if '一面坡' in k['形']:FA=[([p,q_,C,D],1)];SD=[[p,D,(a,b,0)],[q_,(c,b,0),C],[(a,b,0),(c,b,0),q_,p]]
        elif lr:FA=[([A,B,q_,p],1),([C,D,p,q_],1)];SD=[[D,A,p],[B,C,q_]]
        else:FA=[([D,A,p,q_],1),([B,C,q_,p],1)];SD=[[A,B,p],[C,D,q_]]
        if hip:FA+=[(x,1) for x in SD];SD=[]
        for P,_ in FA:
            u=Vector(P[1])-Vector(P[0]);L_=u.length;u=u/max(L_,.01);T=[(W_(x[0],x[1])+(z+x[2]+.08,)) for x in P];UV=[]
            for x in P:w_=Vector(x)-Vector(P[0]);t=w_.dot(u);UV.append((t*.5,(w_-u*t).length*.5))
            for X,Y in((T,UV),(T[::-1],UV[::-1])):face(rm,X,Y)
        for P in SD:T=[W_(x[0],x[1])+(z+x[2]+.05,) for x in P];face(wm,T);face(wm,T[::-1])
        P=[W_(a,b),W_(c,b),W_(c,d),W_(a,d)];P=P if sum(p_[0]*t[1]-t[0]*p_[1] for p_,t in zip(P,P[1:]+P[:1]))>0 else P[::-1];prism('conc',P,z-.03,z+.07)
        cyl(rm,W_(p[0],p[1])+(z+h+.1,),W_(q_[0],q_[1])+(z+h+.1,),.1,8)
    for g in R0['东西']:
        a,b,c,d=g['范围'];z=s['总高'];P=[W_(a,b),W_(c,b),W_(c,d),W_(a,d)];P=P if sum(p[0]*q_[1]-q_[0]*p[1] for p,q_ in zip(P,P[1:]+P[:1]))>0 else P[::-1];n=g['东西'];C=W_((a+c)/2,(b+d)/2)
        if n=='水箱':[cyl('blk',(*p,z),(*p,z+.6),.05,5) for p in[(C[0]+e,C[1]+f_) for e in(-.6,.6) for f_ in(-.6,.6)]];cyl('ac',(*C,z+.6),(*C,z+g['高']),(c-a)/2,18)
        elif n=='花盆排':prism(C_('#b0683c',.8),P,z,z+.35);[ball(rnd.choice(['leafD','leafE','g4']),(W_(a+(c-a)*rnd.random(),b+(d-b)*rnd.random())+(z+.35+rnd.random()*.45,)),.14,1,7,5) for _ in range(26)]
        elif n=='太阳能板':prism('gl',P,z+.5,z+.55)
        elif n=='晒衣架':
            for x in(a,c):p=W_(x,(b+d)/2);cyl('alu',(*p,z),(*p,z+1.8),.025,6)
            p,q_=W_(a,(b+d)/2),W_(c,(b+d)/2);cyl('alu',(*p,z+1.8),(*q_,z+1.8),.02,6)
            for i in range(5):t=(i+.5)/5;w=Wl(p,q_);w.bx('o%d'%rnd.randrange(8),t*w.l-.18,t*w.l+.18,-.01,.01,z+1.8-rnd.uniform(.5,1),z+1.8)
        else:prism(wm if n=='电梯机房' else 'ac',P,z,z+g['高'])
def opening(w,x0,x1,b,t,d,k,fr,rnd,near,s,E):
    r=d.get('往里',.12) if near else .02
    if near:   # 窗洞的四边
        for a in((x0,x0),(x1,x1)):
            A,B=w.p(a[0],0),w.p(a[0],-r);P=[(*A,b),(*B,b),(*B,t),(*A,t)];face('conc',P if a[0]==x1 else P[::-1])
        A,B,C,D=w.p(x0,0),w.p(x1,0),w.p(x1,-r),w.p(x0,-r);face('conc',[(*A,b),(*B,b),(*C,b),(*D,b)]);face('conc',[(*D,t),(*C,t),(*B,t),(*A,t)])
    L=x1-x0;fw=.06
    if k=='d' and not any(q in d['种'] for q in('店门','大堂')):
        w.q(C_(d['颜色'],.5),x0,x1,b,t,-r);w.q('gl',x0+L*.35,x1-L*.35,b+1.4,t-.25,-r+.01);w.bx('alu',x1-.18,x1-.1,-r,-r+.05,1.0,1.12);return
    shop=k=='s' or k=='d';lit=False
    if k=='w' and NIGHT|DUSK:lit='夜里' in d and on(d['夜里'])
    op=s.get('开店时间',{});isopen=shop and (not op or any((a<=HOUR<b_) for a,b_ in op.values()))
    if shop and near:interior(w,x0,x1,b,t,s,isopen,rnd,r)
    elif k=='w':
        c=d.get('夜里',{}).get('颜色','#ffd6a0');m=C_(c,.5,em=pick(0,1.1,.6),ec=c) if lit else rnd.choice(['gl','gl','gl2']);w.q(m,x0,x1,b,t,-r-.03)
        if near and not lit and L>1.1 and (d['中']*7+d['层']*3)%5<2.2:      # 玻璃上斜的反光
            h=t-b;x=x0+L*.18
            for a_,wd in((0,.30),(.42,.10)):
                X=x+a_*min(L,2);e=min(wd,L*.2);sl=min(h*.35,x1-X-e-.05)
                if sl>.1:face('shine',[(*w.p(X,-r-.024),b+.1),(*w.p(X+e,-r-.024),b+.1),(*w.p(X+e+sl,-r-.024),t-.1),(*w.p(X+sl,-r-.024),t-.1)])
        if near and s['样子']!='办公楼' and rnd.random()<.6 and d['高']>.9:
            cw=min(.5,L*.22);cm='cur' if not lit else 'curl';w.q(cm,x0,x0+cw,b,t,-r-.02);w.q(cm,x1-cw,x1,b,t,-r-.02)
    else:w.q('gl' if not isopen or DAY else C_('#ffdfb0',.5,em=.8,ec='#ffdfb0'),x0,x1,b,t,-r-.03)
    if near:
        o=-r+.03;[w.bx(fr,a,c,-r-.02,o,p,q_) for a,c,p,q_ in((x0,x0+fw,b,t),(x1-fw,x1,b,t),(x0,x1,b,b+fw),(x0,x1,t-fw,t))]
        g=d.get('竖梃间距') or (1.5 if L>2.6 else .75 if L>1 else 9);n=max(1,round(L/g));n=2 if k=='d' else n
        for i in range(1,n):x=x0+i*L/n;w.bx(fr,x-.02,x+.02,-r-.02,o,b,t)
        if shop:w.q('pane',x0,x1,b,t,-r)
        q=d.get('框')
        if q:
            c=C_(q['颜色'],.5);o1=q['伸出'];h=q['厚'];st=q['式']
            if '凸窗' in st:
                w.bx(c,x0-h,x1+h,0,o1,t,t+h);w.bx(c,x0-h,x1+h,0,o1,b-h,b);w.bx(c,x0-h,x0,0,o1,b,t);w.bx(c,x1,x1+h,0,o1,b,t);w.q(m if lit else 'gl2',x0,x1,b,t,o1-.04);w.bx(fr,(x0+x1)/2-.02,(x0+x1)/2+.02,o1-.05,o1-.02,b,t)
            elif '一圈' in st:
                for a,c_,p,q_ in((x0-h,x0,b-h,t+h),(x1,x1+h,b-h,t+h),(x0,x1,b-h,b),(x0,x1,t,t+h)):w.bx(c,a,c_,0,o1,p,q_)
            else:
                w.bx(c,x0-.08,x1+.08,0,o1,b-h,b)
                if '过梁' in st:w.bx(c,x0-.12,x1+.12,0,.03,t,t+.22)
        if E['窗框']['窗台伸出'] and k=='w' and b>.3+0:w.bx('conc',x0-.06,x1+.06,0,E['窗框']['窗台伸出'],b-.07,b)
        q_=d.get('浅阳台')
        if q_:
            m=(x0+x1)/2;h=q_['宽']/2;z=b-.05;w.bx('conc',m-h,m+h,0,q_['伸出'],z-.12,z);e=q_['伸出'];y=m-h+.02
            while y<m+h:w.bx('blk',y,y+.018,e-.03,e-.012,z,z+q_['栏杆高']);y+=.115
            w.bx('blk',m-h,m+h,e-.045,e,z+q_['栏杆高']-.04,z+q_['栏杆高']);[w.bx('blk',x-.015,x+.015,0,e,z+q_['栏杆高']-.04,z+q_['栏杆高']) for x in(m-h,m+h)]
            for i in range(9):[w.bx('blk',x-.01,x+.01,i*e/9,i*e/9+.018,z,z+q_['栏杆高']) for x in(m-h,m+h)]
DONE=set()
def interior(w,x0,x1,b,t,s,op,rnd,r):
    # 橱窗后面：真的房间，照家具的位置放方块
    i=s['编号']
    if i in DONE:return
    DONE.add(i);o=s['位置'];F0=SX(o['门面正中']);ux,uy=o['往右'][0],-o['往右'][1];vx,vy=o['往屋里'][0],-o['往屋里'][1];W_=lambda u,v:(F0[0]+ux*u+vx*v,F0[1]+uy*u+vy*v)
    for m in s['里面'][0]['房间']:
        if m['类'] not in('shop','work','lobby','hall','ldk','cafe'):continue
        a,b_,c,d=m['范围'];
        def bxx(mm,u0,v0,u1,v1,z0,z1):P=[W_(u0,v0),W_(u1,v0),W_(u1,v1),W_(u0,v1)];P=P if sum(p[0]*q_[1]-q_[0]*p[1] for p,q_ in zip(P,P[1:]+P[:1]))>0 else P[::-1];prism(mm,P,z0,z1)
        bxx(C_(m['地面']['颜色'],.6),a,b_,c,d,.0,.06);wm=C_(m['墙色'],.8);bxx(wm,a,d,c,d+.05,0,2.9);bxx(wm,a-.05,b_,a,d,0,2.9);bxx(wm,c,b_,c+.05,d,0,2.9);bxx('white',a,b_,c,d,2.88,2.9)
        for g in m['家具']:
            x=g['范围'];n=g['东西'];mm='o%d'%{'收银台':8,'高书架':9,'靠墙货架':10,'书架':8,'四人桌':8,'方桌':8}.get(n,rnd.randrange(12));h=g['高']
            if h>1.25 and '架' in n or n in('冰柜墙','酒柜','药柜墙'):
                bxx(mm if rnd.random()<.4 else 'o7',*x,.06,.14)
                L=[x[0],x[2]] if x[2]-x[0]>x[3]-x[1] else [x[1],x[3]];al=x[2]-x[0]>x[3]-x[1]
                for k in range(5):
                    z=.15+k*(h-.2)/5;y=L[0]+.03
                    while y<L[1]-.08:
                        e=rnd.uniform(.05,.16);q_=[y,x[1]+.04,min(L[1],y+e),x[3]-.04] if al else [x[0]+.04,y,x[2]-.04,min(L[1],y+e)];bxx('o%d'%rnd.randrange(11),*q_,z,z+(h/5)*rnd.uniform(.45,.8));y+=e+.015
                    bxx('o7',*x,z-.03,z)
            elif '桌' in n and h<1 and '电脑' not in n:
                bxx(mm,x[0],(x[1]+x[3])/2-.37,x[2],(x[1]+x[3])/2+.37,.7,.76)
                for y in(x[1]+.1,x[3]-.5):bxx('o9',(x[0]+x[2])/2-.2,y,(x[0]+x[2])/2+.2,y+.4,.42,.48);bxx('o9',(x[0]+x[2])/2-.2,y if y<(x[1]+x[3])/2 else y+.36,(x[0]+x[2])/2+.2,y+.04 if y<(x[1]+x[3])/2 else y+.4,.06,.88)
            else:
                bxx(mm,*x,.06,h)
                if h<1.2:
                    for k in range(int((x[2]-x[0])*(x[3]-x[1])*5)):u,v=rnd.uniform(x[0]+.1,x[2]-.1),rnd.uniform(x[1]+.1,x[3]-.1);bxx('o%d'%rnd.randrange(8),u-.07,v-.07,u+.07,v+.07,h,h+rnd.uniform(.05,.2))
        if op or DAY:
            for p in m['灯'][0]['位置'][:4]:
                q_=W_(p[0],p[1]);light((*q_,2.6),'#ffdcae',pick(18,30,22),r=.25);ball(C_('#fff2d6',.5,em=3,ec='#ffe6b8'),(*q_,2.5),.12,1,10,7)
def sign(w,T,g,s,W_):
    n=g['夜里'];v=-g['在'];k=n['级'];lit=NIGHT|DUSK and n['亮度']>0 and on(n);dim=NIGHT|DUSK and not lit
    if g['种']=='门牌':
        z=g['底'];w.bx(C_(g['底色'],.6),T(g['中']-.09),T(g['中']+.09),v,v+.02,z,z+.18);return
    if g['种']=='转筒':
        c=w.p(T(g['中']),v+.14);[cyl(C_(['#c9302c','#f4f1ea','#2f5f9a','#f4f1ea'][i%4],.4,em=.4 if lit else 0),(*c,g['底']+i*g['高']/8),(*c,g['底']+(i+1)*g['高']/8),.09,14) for i in range(8)];cyl('alu',(*c,g['底']-.08),(*c,g['底']),.11,14);cyl('alu',(*c,g['底']+g['高']),(*c,g['底']+g['高']+.08),.11,14);return
    main=k=='主要的光' and lit;bg,fg=g['底色'],g['图色']
    if main:bg,fg=n['颜色'],'#2a2230'
    em=1.05*n['亮度']/2.2 if main else 0
    if g['种']=='门上横招牌':
        x0,x1=T(g['中']-g['宽']/2),T(g['中']+g['宽']/2);z0,z1=g['底'],g['底']+g['高'];p=ico.tex(g['图'],fg,bg,g['宽'],g['高'],0);m=mat('sg'+p[-14:]+str(em),tex=p,emtex=p if main else None,rough=.5,em=em)
        w.bx(C_(bg,.5,em=em,ec=bg) if main else C_(bg,.5),x0,x1,v,v+g['伸出'],z0,z1);w.q(m,x0,x1,z0,z1,v+g['伸出']+.004,[(0,0),(1,0),(1,1),(0,1)])
        if lit and not main:w.bx(C_(n['颜色'],.4,em=2.2,ec=n['颜色']),x0+.2,x1-.2,v+.3,v+.34,z1+.1,z1+.13);light((*w.p((x0+x1)/2,v+.45),z1+.05),n['颜色'],9,r=.3)
        if main:light((*w.p((x0+x1)/2,v+1.0),(z0+z1)/2),n['颜色'],150,'AREA',size=(g['宽'],g['高']),rot=Vector((*w.n,-.15)).to_track_quat('-Z','Y').to_euler())
    else:
        x=T(g['中']);z0,h,e=g['底'],g['高'],g['伸出'];a,b=v+.1,v+.1+e;w.bx('blk',x-.03,x+.03,v,v+.12,z0+.15,z0+.2);w.bx('blk',x-.03,x+.03,v,v+.12,z0+h-.2,z0+h-.15);p=ico.tex(g['图'],fg,bg,e,h,h>1.4);m=mat('sg'+p[-14:]+str(em),tex=p,emtex=p if main else None,rough=.5,em=em)
        w.bx(C_(bg,.5,em=em,ec=bg) if main else C_(bg,.5),x-.08,x+.08,a,b,z0,z0+h)
        A,B=w.p(x+.085,a),w.p(x+.085,b);face(m,[(*B,z0),(*A,z0),(*A,z0+h),(*B,z0+h)],[(0,0),(1,0),(1,1),(0,1)]);A,B=w.p(x-.085,a),w.p(x-.085,b);face(m,[(*A,z0),(*B,z0),(*B,z0+h),(*A,z0+h)],[(0,0),(1,0),(1,1),(0,1)])
        if lit and not main:light((*w.p(x,b+.2),z0+h+.2),n['颜色'],7,r=.2)
        if main:
            for sg in(-1,1):light((*w.p(x+sg*.5,v+.5),z0+h/2),n['颜色'],70,'AREA',size=(e,h),rot=Vector((w.u[0]*sg,w.u[1]*sg,-.1)).to_track_quat('-Z','Y').to_euler())
if os.path.exists('/tmp/w/tx/scr0.png'):
    s=SP.get('4213')
    if s:
        o=s['位置'];F0=SX(o['门面正中']);W_=lambda u,v:(F0[0]+o['往右'][0]*u+o['往屋里'][0]*v,F0[1]-o['往右'][1]*u-o['往屋里'][1]*v);c=W_(12.85+.5,-.5);A=W_(12.85-9,-.5);B=W_(12.85+.5,9)
        for i,(p,q_) in enumerate(((A,c),(c,B))):
            w=Wl(p,q_);m=mat('scr%d'%i,'#0a0d18',tex='/tmp/w/tx/scr%d.png'%i,emtex='/tmp/w/tx/scr%d.png'%i,rough=.4,em=pick(.6,.9,.9));w.bx('blk',0,w.l,-.45,-.01,5.45,14.75);w.q(m,.08,w.l-(0 if i==0 else .08),5.6,14.6,0,[(0,0),(1,0),(1,1),(0,1)])
AH=(math.sin(math.radians(CAM[3])),math.cos(math.radians(CAM[3])));k_=0
for s in SP.values():
    c=SX(s['位置']['门面正中']);d=(c[0]-CX,c[1]-CY);al=d[0]*AH[0]+d[1]*AH[1]
    if al<-35 or math.hypot(*d)>240 or (abs(d[0]*AH[1]-d[1]*AH[0])>al*1.6+45):continue
    house(s);k_+=1
print('houses',k_,flush=True)
# 名单外的楼（四周）：简单的体块
idx={round(x,1) for x in()}
known=[Polygon([ (s['位置']['门面正中'][0]-25410+s['位置']['往右'][0]*u+s['位置']['往屋里'][0]*v,s['位置']['门面正中'][1]-10350+s['位置']['往右'][1]*u+s['位置']['往屋里'][1]*v) for u,v in s['轮廓'][0]['轮廓'][0]]).buffer(-.5) for s in SP.values()]
from shapely.strtree import STRtree
KT=STRtree(known)
for g,p in q[1]:
    if g.geom_type not in('Polygon','MultiPolygon') or any(known[i].intersection(g).area>4 for i in KT.query(g)):continue
    for gg in getattr(g,'geoms',[g]):
        P=[(x-ox,-(y-oy)) for x,y in list(gg.exterior.coords)[:-1]];cx=sum(a[0] for a in P)/len(P);cy=sum(a[1] for a in P)/len(P)
        if math.dist((cx,cy),(CX,CY))>300:continue
        h=p.get('height') or p.get('h') or (p.get('floors') or 3)*3+.2
        P=P if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(P,P[1:]+P[:1]))>0 else P[::-1];col=p.get('wall') or p.get('color') or '#cfc8ba';col=col if str(col).startswith('#') else '#cfc8ba';mm=C_(col,.8);prism(mm,P,0,h,top='conc')
        for a,b in zip(P,P[1:]+P[:1]):
            if math.dist(a,b)<2:continue
            w=Wl(a,b);n=max(1,int(w.l/2.8))
            for f in range(int(h/3)):
                for i in range(n):t=(i+.5)*w.l/n;w.q(C_('#ffd6a0',.5,em=pick(0,1,.7),ec='#ffd6a0') if not DAY and random.random()<.14 else 'gl',t-.7,t+.7,f*3+1,f*3+2.4,.03)
# 路边的东西
random.seed(7);cn=0
for g,p in q[4]:
    if g.geom_type!='Point':continue
    x,y=g.x-ox,-(g.y-oy);d=math.dist((x,y),(CX,CY));k=p['kind'];al=(x-CX)*AH[0]+(y-CY)*AH[1]
    if d>120 or al<-3:continue
    if k in('round','orange_t','ginkgo','sakura') and d>4:tree(x,y,rr(4.6,6.2),rr(1.3,1.8),ms=('leafC','leafD','leafE') if k!='ginkgo' else ('leafA','leafB','leafC'),n=1500 if d<50 else 500,z=.05)
    elif k=='lamp':
        cyl('blk',(x,y,0),(x,y,4.4),.06,8,.045);ball(C_('#ffe9c4',.4,em=pick(0,2.5,3),ec='#ffdba0'),(x,y,4.5),.17)
        if not DAY and d<80:light((x,y,4.2),'#ffd9a0',pick(0,60,70),r=.2)
    elif k in('planter','pottedtree','potrow','pot','greens','flowerbox','herbs') and d<60:
        for i in range(3 if k=='potrow' else 1):
            X=x+i*.4;cyl(random.choice(['conc','o9','o1']),(X,y,.05),(X,y,.4),.17,10,.2);[ball(random.choice(['leafD','leafE','leafC','g4']),(X+rr(-.2,.2),y+rr(-.2,.2),.45+rr(0,.4)),rr(.06,.11),1,7,5) for _ in range(24)]
    elif k in('bike','lean','bik2','bik3') and d<60:
        a=-(p.get('angle') or 0);c_,s_=math.cos(a),math.sin(a);Tn=lambda u,z:(x+u*c_,y+u*s_,z+.06);cl='o%d'%random.randrange(7)
        for u in(-.52,.52):
            for j in range(16):cyl('blk',Tn(u+.32*math.cos(j*.3927),.33+.32*math.sin(j*.3927)),Tn(u+.32*math.cos((j+1)*.3927),.33+.32*math.sin((j+1)*.3927)),.018,5)
        for A,B in(((-.52,.33),(-.1,.33)),((-.1,.33),(-.2,.82)),((-.1,.33),(.36,.76)),((-.18,.74),(.36,.8)),((.52,.33),(.36,.98)),((-.52,.33),(-.18,.72))):cyl(cl,Tn(*A),Tn(*B),.02,6)
        ball('blk',Tn(-.22,.87),.09,.5)
    elif k=='vending' and d<70:
        a=-(p.get('angle') or 0);box(random.choice(['o0','o1','o7']),x-.5,y-.35,.05,x+.5,y+.35,1.9,a);[box(C_('#eaf4ff',.4,em=pick(0,.8,.9),ec='#eaf4ff'),x-.42,y-.37,.95,x+.42,y+.37,1.75,a) ];
        if not DAY:light((x,y-.8,1.4),'#dff0ff',6)
    elif k in('car','car2','car_w','car_v','car_g','car_r','car_y') and d<90 and 6<d:car(x,y,-(p.get('angle') or 0),random.choice(['white','teal','cream','o6','o3']))
for ln in json.loads(os.environ.get('PPL','[]')):person(ln[0],ln[1],ln[2],ln[3],ln[4] if len(ln)>4 else None,NIGHT and not (len(ln)>5 and ln[5]),.6)

if NIGHT:NW=[(0,'#6d7f9c'),(.4,'#51658a'),(1,'#36486c')]
