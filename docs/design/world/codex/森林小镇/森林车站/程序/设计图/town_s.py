# 一个地方的 3D：python3 town.py 地方 视角 [大小] [采样]。房子、路、高低都来自现在的地图
from kit import *;import kit,rp,streets,importlib,json,os
from streets import nm
from shapely.geometry import Point,box,LineString
from shapely import STRtree
from shapely.ops import unary_union
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image
C=importlib.import_module(os.environ.get('CFG') or 'c_'+REG);R=rp.load(REG);OX,OY=C.P['org'];SL,W=streets.streets(R,OX,OY,getattr(C,'ALIAS',{}),getattr(C,'CUT',{}));R['pc']=C.P.get('pc',{});R['rc']=C.P.get('rc',{});R['shd']=C.P.get('shd',.42)
G0=R['h'];hx,hy=R['h0'];Gs=gaussian_filter(np.maximum(G0,-12),.8)
def H(x,y):return float(map_coordinates(Gs,[[(y+OY)/6-.5-hy],[(x+OX)/6-.5-hx]],order=1,mode='nearest')[0])
FLAT=[]
def _dl(x,y,h):
    # 平整过的地：FLAT=(x,y,平的半径,过渡,加高,坑半径,坑深)
    for a,b,r_,bl,z0,rh,dp in FLAT:
        q=np.hypot(x-a,y-b);k=np.clip((r_+bl-q)/bl,0,1);k=k*k*(3-2*k);h=h*(1-k)+z0*k
    return h
for a in getattr(C,'FLAT',[]):FLAT.append((a[0],a[1],a[2],a[3],H(a[0],a[1])+a[4],a[5],a[6]))
if hasattr(C,'CUTZ'):
    H1=H
    def H(x,y):return float(C.CUTZ(np.array([[x]]),np.array([[y]]),np.array([[H1(x,y)]]))[0,0])
if FLAT:
    H0=H
    def H(x,y):return float(_dl(x,y,H0(x,y)))
if C.P.get('real'):
    import tk;tk.GRAIN=True;tk.VIEW=C.P.get('view','AgX')
if NIGHT:DEF['glass'].update(c='#ffd48a',em=1.6)
if hasattr(C,'EDIT'):C.EDIT(R)
if hasattr(C,'LEVEL'):C.LEVEL(Gs,R,OX,OY,hx,hy)
# —— 房子
STY=C.STY
for k_,c_ in C.P.get('mats',{}).items():DEF[k_]['c']=c_
SHOPN=getattr(C,'SHOPN',{});HS=[];MV=getattr(C,'MOVE',{});GONE=set(getattr(C,'GONE',[]))
def conv(p,extra=False):
    if p['kind']=='footbridge' or not p.get('parts') or (p.get('id') in GONE and not extra):return
    do=p.get('door');P0=[(q['x']-OX,q['y']-OY) for q in p['parts']]
    if do:do=(do[0]-OX,do[1]-OY);m=min(range(len(P0)),key=lambda i:math.hypot(P0[i][0]-do[0],P0[i][1]-do[1])-p['parts'][i]['w']*.1)
    else:m=max(range(len(P0)),key=lambda i:p['parts'][i]['w']*p['parts'][i]['d'])
    z=None;st=p.get('street');role='home'
    if p['kind'] in('shed','canopy','ware'):role=p['kind']
    if p['kind']=='barn':role='ware'
    if st in SL and st in SHOPN:
        L=SL[st];t=L.project(Point(P0[m]),normalized=True)
        if SHOPN[st][0]<=t<=SHOPN[st][1] and role=='home' and L.distance(Point(P0[m]))<W[st]/2+9:role='shop'
    if p.get('name') and p['kind'] not in('school','station','tower') and role=='home':role='shop'
    if p['kind'] in('house','market','adobe','hut','cabin','stone','cloud','chalet') and p.get('use') and p['use'] not in getattr(C,'NOSHOP',()):role='shop'
    if p.get('role'):role=p['role']
    r=random.Random(int(P0[m][0]*31+P0[m][1]*17))
    for i,q in enumerate(p['parts']):
        x,y=P0[i];a=q['angle'];w,d=q['w'],q['d']
        tx,ty=do if (do and i==m) else (P0[m] if i!=m else (x,y+1))
        if i!=m and do:tx,ty=x+(do[0]-P0[m][0]),y+(do[1]-P0[m][1])
        ridge_w=w>=d;best=max(range(4),key=lambda k:-math.sin(a+k*math.pi/2)*(tx-x)+math.cos(a+k*math.pi/2)*(ty-y));na=a+best*math.pi/2
        if best%2:nw,nd,ridge_u=d,w,not ridge_w
        else:nw,nd,ridge_u=w,d,ridge_w
        if z is None:
            zz=H(*(do or P0[m]))
            if zz<.7 and C.P.get('sea',True):zz=1.1
        z=zz;fl=p.get('floors') or 1
        if role=='shop':fl=max(fl,STY.get('shopfl',[1,2,2])[r.randrange(3)])
        elif role=='home' and i==m and r.random()<STY.get('two',0):fl=max(fl,2)
        HS.append(dict(x=x,y=y,a=na,w=nw,d=nd,fl=fl if i==m else max(1,fl-(1 if role=='shop' else 0)),role=role if i==m else ('wing' if role in('home','shop') else role),main=i==m,roof=q['color'],rt=q.get('roof','gable'),ru=ridge_u,z=z,street=st,name=p.get('name'),kind=p['kind'],id=p.get('id'),wall=p.get('wall'),r=r.random(),r2=r.random(),x0=x,y0=y))
BYID={p.get('id'):p for _,p in R['房子']}
for i,j in getattr(C,'SWAP',[]): # 两间对调：各自带走名字和用途
    a,b=BYID[i],BYID[j]
    for k in('name','use','kind'):
        u,v=a.get(k),b.get(k);a[k],b[k]=v,u
for g,p in R['房子']:conv(p)
for p in getattr(C,'NEW',[]):conv(p,True)
if os.environ.get('DUMPH'):
    import pickle;pickle.dump(HS,open('hs_'+REG+'.pkl','wb'));sys.exit()
# —— 视角
def along(n,t,dt,o,h,tz,ln=20,r=60,rev=False):
    L=SL[n];t=t*L.length if t<=1 else t;dt=-dt if rev else dt;a=nm(L,t);b=nm(L,t+dt);s=-1 if rev else 1;x,y=a[0]-a[3]*o*s,a[1]+a[2]*o*s;return((x,y,h),(b[0],b[1],H(b[0],b[1])+tz),ln,((x+b[0])/2,(y+b[1])/2),r)
def onehouse():   # 挑一间普通的家，从门前斜着看
    best=None
    for q in HS:
        if q['role']!='home' or not q['main'] or not 6<q['w']<17:continue
        fx,fy=-math.sin(q['a']),math.cos(q['a']);r_=max(q['w'],q['d'])
        for sd in(-1,1):
            for D in(15,18):
                gx,gy=math.cos(q['a'])*sd,math.sin(q['a'])*sd;x,y=q['x']+fx*(q['d']/2+D*.86)+gx*D*.62,q['y']+fy*(q['d']/2+D*.86)+gy*D*.62
                bad=0;more=0
                for o in HS:
                    m_=max(o['w'],o['d'])/2
                    if math.hypot(o['x']-x,o['y']-y)<m_+3:bad=1;break
                    if o is q or math.hypot(o['x']-q['x'],o['y']-q['y'])<(o['w']+q['w'])/2+1:continue
                    vx,vy=q['x']-x,q['y']-y;n=math.hypot(vx,vy);t=((o['x']-x)*vx+(o['y']-y)*vy)/n;c=abs((o['x']-x)*vy-(o['y']-y)*vx)/n
                    if 0<t<n and c<m_+4:bad=1;break
                    if n<t<n+45 and c<t*.6:more+=1
                if bad:continue
                dz=abs(H(x,y)-H(q['x'],q['y']));w=1 if H(x,y)<.3 else 0
                s_=-dz*1.2-w*9+min(more,4)*.8-abs(q['w']-10)*.2+(1.2 if q['fl']>1 else 0)
                if best is None or s_>best[0]:best=(s_,q,x,y,fx,fy,gx,gy)
    s_,q,x,y,fx,fy,gx,gy=best;az=math.degrees(math.atan2(fx+gx*1.5,fy+gy*1.5));C.P.setdefault('sun',{})['房子']=(az%360,42);print('房子',q['id'],round(s_,1))
    return((x,y,1.9),(q['x'],q['y'],(0 if C.P.get('rel') else H(q['x'],q['y']))+2.7),23,(q['x'],q['y']),60)
if VW=='房子':C.V['房子']=onehouse()
v=C.V[VW.replace('夜','') if VW not in C.V else VW]
if isinstance(v[0],str):cam,tgt,lens,ctr,RAD=along(*v[:-1],**v[-1]) if isinstance(v[-1],dict) else along(*v)
else:cam,tgt,lens,ctr,RAD=v
if C.P.get('rel') and not isinstance(v[0],str):tgt=(tgt[0],tgt[1],tgt[2]+max(0,H(tgt[0],tgt[1])))
NEAR=ctr is not None;dc=lambda x,y:math.hypot(x-cam[0],y-cam[1])
nr=lambda x,y,r=None:(not NEAR) or dc(x,y)<(r or 62)
ok=lambda x,y,r=430:(not NEAR) or dc(x,y)<r
kit.ok=ok;kit.nr=nr
WK=STY['walls'];FCs=STY['paint']
def pick(L,r):return L[int(r*997)%len(L)]
CUS=getattr(C,'CUSTOM',{})
def hs(q):
    if hasattr(C,'HOUSE'):return C.HOUSE(globals(),q)
    if q['name'] in CUS or q['id'] in CUS:
        if q['main'] or q['name'] in getattr(C,'ALLP',()):CUS.get(q['name'],CUS.get(q['id']))(globals(),q)
        return
    w,d,fl,x,y=q['w'],q['d'],q['fl'],q['x'],q['y'];random.seed(int(q['x0']*31+q['y0']*17));full=nr(x,y,60);det=nr(x,y,110);f=Fr(x,y,q['a'],q['z']+.06+STY.get('lift',0)*(q['role']!='shed'))
    kd=STY['kind'] if isinstance(STY['kind'],str) else pick(STY['kind'],q['r2']);role=q['role'];rt=q['rt'];sh=role=='shop'
    if role=='canopy':
        z=3.4
        for e in(-1,1):
            for g in(-1,1):f.cyl('woodd',(e*(w/2-.25),g*(d/2-.25),-.5),(e*(w/2-.25),g*(d/2-.25),z),.09,6)
        f.box(rm(q['roof']) if 0 else 'canv',-w/2,-d/2,z,w/2,d/2,z+.12);return
    wc=q.get('wall') or pick(WK,q['r']);W_=wm(wc,kd) if kd in('pk','bk','pl') else wm2(wc,kd);tm=STY.get('trim','white');h1=3.4 if sh else STY.get('h1',2.9);h2=STY.get('h2',2.75)
    if role=='shed':h1,fl=2.3,1;W_=wm(STY.get('shed','#9a7d5c'),'pk')
    if role=='wing' and fl==1:h1-=.35
    if q['kind']=='tower' and fl<3:h2=3.2
    Hh=h1+(fl-1)*h2;hw,hd=w/2,d/2;sc=wm(pick(FCs,q['r2']*.77+.1),'pl');b_=STY.get('base','wall')
    if STY.get('lift') and role!='shed':
        for a in np.linspace(-hw+.2,hw-.2,max(2,int(w/2.4)+1)):
            for b in(-hd+.2,0,hd-.2):f.cyl('woodd',(a,b,-STY['lift']-3),(a,b,0),.11,6)
        f.box('wood',-hw-.3,-hd-.3,-.18,hw+.3,hd+1.3,0)
        if q['main']:f.box('wood',-.7,hd+1.3,-STY['lift']-.05,.7,hd+2.2,-STY['lift']*.45);f.box('wood',-.7,hd+1.3,-STY['lift']*.45,.7,hd+1.75,-.18)
    else:f.box(b_,-hw-.05,-hd-.05,-5,hw+.05,hd+.05,.35,skip='t')
    f.box(W_,-hw,-hd,0 if STY.get('lift') else .35,hw,hd,Hh,skip='t')
    P=q.get('pitch') or STY.get('pitch',.4);o=STY.get('eave',.35);R_=rm(q['roof']) if rt!='thatch' else 'thatch';th=.12 if rt!='thatch' else .4;ga=not q['ru'];rz=Hh
    if rt in('gable','grassroof','glass'):
        if rt=='grassroof':R_='leaf2'
        A_,B_=(hw,hd) if ga else (hd,hw);ph=A_*2*P;rz=Hh+ph;k=ph/A_;m=(lambda s,l,z:(s,l,z)) if ga else (lambda s,l,z:(l,s,z))
        for e in(-1,1):
            q_=[m(-A_,e*B_,Hh),m(A_,e*B_,Hh),m(0,e*B_,rz)];q_=q_ if (e<0)==ga else q_[::-1];f.quad(W_ if not STY.get('gablewood') else wm(STY['gablewood'],'pk'),q_)
            A=[m(e*(A_+o),-B_-o,Hh-o*k+th),m(e*(A_+o),B_+o,Hh-o*k+th),m(0,B_+o,rz+th),m(0,-B_-o,rz+th)];L_=math.hypot(A_+o,ph);uv=[(0,0),(2*B_,0),(2*B_,L_),(0,L_)];up=(e>0)==ga;f.quad(R_,A if up else A[::-1],uv if up else uv[::-1]);lo=[(a,b,c-th-.02) for a,b,c in A];f.quad(tm,lo[::-1] if up else lo)
            for s in(-1,1):f.quad(tm,[m(e*(A_+o),s*(B_+o),Hh-o*k-.12),m(e*(A_+o),s*(B_+o),Hh-o*k+th+.03),m(0,s*(B_+o),rz+th+.03),m(0,s*(B_+o),rz-.12)])
            f.quad(tm,[A[0],A[1],(A[1][0],A[1][1],A[1][2]-.2),(A[0][0],A[0][1],A[0][2]-.2)])
    elif rt in('hip','thatch'):
        oo=o if rt=='hip' else .75;aw,ad=hw+oo,hd+oo;s=min(hw,hd);ph=s*2*P*(1 if rt=='hip' else 1.35);rz=Hh+ph;zl=Hh-oo*ph/s*.8+th;rx,ry=(hw-s*(1 if rt=='hip' else .8),0) if hw>=hd else (0,hd-s*(1 if rt=='hip' else .8));c=[(-aw,-ad,zl),(aw,-ad,zl),(aw,ad,zl),(-aw,ad,zl)];T1,T2=((-rx,0,rz+th),(rx,0,rz+th)) if hw>=hd else ((0,-ry,rz+th),(0,ry,rz+th))
        if hw>=hd:Q=[[c[0],c[1],T2,T1],[c[1],c[2],T2],[c[2],c[3],T1,T2],[c[3],c[0],T1]]
        else:Q=[[c[0],c[1],T1],[c[1],c[2],T2,T1],[c[2],c[3],T2],[c[3],c[0],T1,T2]]
        for g_ in Q:f.quad(R_,g_)
        f.quad(tm if rt=='hip' else 'thatchd',[(a,b,z-.2) for a,b,z in c][::-1])
        for i in range(4):a,b=c[i],c[(i+1)%4];f.quad(tm if rt=='hip' else 'thatchd',[(a[0],a[1],a[2]-(.18 if rt=='hip' else .35)),(b[0],b[1],b[2]-(.18 if rt=='hip' else .35)),b,a])
        if rt=='thatch' and det:f.cyl('thatchd',T1,(T2[0]+.01,T2[1],T2[2]),.2,8)
    elif rt=='dome':
        r=min(hw,hd)*.94;f.box(W_,-hw-.12,-hd-.12,Hh,hw+.12,hd+.12,Hh+.3);f.cyl(W_,(0,0,Hh+.3),(0,0,Hh+.9),r,28);f.ball(rm(q['roof']) if not STY.get('domec') else wm(STY['domec'],'pl'),(0,0,Hh+.85),r,.95,28);f.cyl('brs',(0,0,Hh+r*.95+.7),(0,0,Hh+r*.95+1.7),.07,8,.02);f.ball('brs',(0,0,Hh+r*.95+1.1),.17,1,10);rz=Hh+r
    elif rt in('cone','round'):
        r=min(hw,hd)*1.5;ph=r*STY.get('cone',1.15);f.cyl(rm(q['roof']),(0,0,Hh-.12),(0,0,Hh+ph),r,24 if rt=='cone' else 24,.03);f.cyl('brs',(0,0,Hh+ph-.1),(0,0,Hh+ph+.9),.06,7,.02);rz=Hh+ph
    else:
        f.box(W_,-hw-.05,-hd-.05,Hh,hw+.05,hd+.05,Hh+.55,skip='t');f.box(rm('#%02x%02x%02x'%tuple(int(int(q['roof'][i:i+2],16)*.97) for i in(1,3,5))),-hw+.28,-hd+.28,Hh,hw-.28,hd-.28,Hh+.2)
        for a0,b0,a1,b1 in((-hw,-hd,hw,-hd+.28),(-hw,hd-.28,hw,hd),(-hw,-hd,-hw+.28,hd),(hw-.28,-hd,hw,hd)):f.box(W_,a0-.05,b0-.05,Hh+.3,a1+.05,b1+.05,Hh+.6)
        if STY.get('beams') and det:
            for u in np.arange(-hw+.5,hw-.3,.9):f.cyl('woodd',(u,hd-.2,Hh-.35),(u,hd+.42,Hh-.35),.08,6)
        if full and STY.get('roofstuff') and q['r']<.6:p=f(random.uniform(-hw+1,hw-1),random.uniform(-hd+1,hd-1),Hh+.2);random.choice([lambda:pot(*p,1.1,'geo'),lambda:cyl('pot',p,(p[0],p[1],p[2]+.8),.3,10,.2),lambda:[ball('org',(p[0]+random.uniform(-.7,.7),p[1]+random.uniform(-.7,.7),p[2]+.1),.12,1,6) for _ in range(9)]])()
        rz=Hh+.6
    if role=='shed':f.box(sc,-.5,hd,0,.5,hd+.06,1.95);return
    if STY.get('timber') and det:
        t=STY['timber'];zs=[h1+i*h2 for i in range(fl)]
        for z in zs:f.box(t,-hw-.04,hd-.02,z-.16,hw+.04,hd+.07,z+.02);[f.box(t,min(e*hw,e*(hw+.07)),-hd,z-.16,max(e*hw,e*(hw+.07)),hd,z+.02) for e in(-1,1)]
        n=max(2,int(w/1.7))
        for i in range(n+1):
            u=-hw+w*i/n;f.box(t,u-.09,hd-.02,.35,u+.09,hd+.06,Hh)
            if fl>1 and i<n and random.random()<.35:
                z0,z1=h1,h1+h2;du=w/n;f.quad(t,[(u,hd+.05,z0),(u+.18,hd+.05,z0),(u+du,hd+.05,z1-.16),(u+du-.18,hd+.05,z1-.16)])
    if STY.get('chim',.6)>q['r'] and rt not in('flat','dome','thatch','cone','round') and q['main']:f.box(b_,hw*.4-.32,-.38,Hh,hw*.4+.32,.38,rz+.75);[f.cyl('pot',(hw*.4+e,0,rz+.75),(hw*.4+e,0,rz+1.1),.11,8,.1) for e in(-.16,.16)]
    if not ok(x,y,260):return
    n=max(1,round(w/2.7));sq=sc if q['r2']<STY.get('shut',.6) else None;WW=STY.get('win',(.95,1.25))
    for i in range(1,fl):
        for j in range(n):win(f,(j-(n-1)/2)*w/n,h1+(i-1)*h2+.75,hd,*WW,sh=sq,box_=det and random.random()<STY.get('boxes',.3))
        if ok(x,y,150):[win(f,(j-(n-1)/2)*w/n,h1+(i-1)*h2+.75,-hd,*WW,s=-1) for j in range(n)]
    for e in(-1,1):
        for i in range(0 if det else 1,fl):
            for v_ in((-d*.22,d*.22) if d>5 else (0,)):
                z0=(.95 if i==0 else h1+(i-1)*h2+.72);f.box(tm,min(e*hw,e*(hw+.06)),v_-.55,z0-.07,max(e*hw,e*(hw+.06)),v_+.55,z0+1.3);f.box('glass',min(e*hw,e*(hw+.09)),v_-.44,z0+.03,max(e*hw,e*(hw+.09)),v_+.44,z0+1.2);f.box(tm,min(e*hw,e*(hw+.11)),v_-.03,z0,max(e*hw,e*(hw+.11)),v_+.03,z0+1.25)
    if rt=='gable' and ga and rz-Hh>2 and q['r']<.8:win(f,0,Hh+.45,hd,.8,.95)
    if sh:
        f.box(sc,-hw+.1,hd,0,hw-.1,hd+.09,h1-.15);uu=[(-hw+.35,-.6),(.6,hw-.35)] if w<8 else [(-hw+.4,-1.6),(-1.2,.1),(1.3,hw-.4)]
        for u0,u1 in uu:
            if u1-u0<.5:continue
            f.box('inn',u0,hd+.02,.75,u1,hd+.1,h1-.75)
            if full:
                gd=random.choice([['boat3','org','canv'],['teal','boat2','white'],['boat4','canv','pot'],['leaf1','hyd','geo'],['wood','brs','canv'],['boat2','boat3','boat4','canv']])
                for zz in(1.2,1.8):
                    f.box('wood',u0,hd+.1,zz-.05,u1,hd+.24,zz)
                    for i in range(int((u1-u0)/.36)):
                        if random.random()<.75:
                            mm=random.choice(gd);c_=u0+.2+i*.36;k=random.random();ht=random.uniform(.14,.36)
                            if k<.45:f.cyl(mm,(c_,hd+.17,zz),(c_,hd+.17,zz+ht),random.uniform(.06,.11),7)
                            elif k<.75:f.ball(mm,(c_,hd+.17,zz+.11),.11,1,7)
                            else:f.box(mm,c_-.11,hd+.12,zz,c_+.11,hd+.22,zz+ht)
            for t in(0,.5,1):f.box(tm,u0+(u1-u0)*t-.04,hd+.08,.7,u0+(u1-u0)*t+.04,hd+.27,h1-.7)
        ud=.0 if w<8 else .7;f.box(tm,ud-.55,hd,0,ud+.55,hd+.12,2.45);f.box(sc,ud-.45,hd+.05,0,ud+.45,hd+.15,2.32);f.box('glass',ud-.3,hd+.1,1.1,ud+.3,hd+.18,2.1);f.ball('brs',(ud+.35,hd+.2,1.05),.05,1,6)
        if q['r']<.75:awning(f,-hw+.2,hw-.2,hd+.1,h1-.05,pick(STY.get('awn',['canvb','canvr','canvy','canvg','canv']),q['r2']),1.25)
        if NIGHT and full:lamp(f(0,hd+1.6,2.3),60)
        if full:
            k=int(q['r2']*50)%5;e=random.choice([-1,1])*hw*.62
            if k<2:p=f(e,hd+.6,0);pot(p[0],p[1],p[2],1.1,random.choice(['geo','hyd','lem']))
            elif k==2:f.box('wood',e-.7,hd+.25,0,e+.7,hd+.75,.55);[crate(f,e-.4+j*.8,hd+.5,.55,.8,random.choice(['org','lem','hyd','boat3'])) for j in range(2)]
            elif k==3:f.box('wood',e-.7,hd+.35,.38,e+.7,hd+.72,.45);[f.box('woodd',u-.05,hd+.4,0,u+.05,hd+.68,.38) for u in(e-.55,e+.55)]
    elif q['main'] and role!='ware':
        ud=(-1 if q['r']<.5 else 1)*w*.18;f.box(tm,ud-.58,hd,0,ud+.58,hd+.08,2.35);f.box(sc,ud-.47,hd+.03,0,ud+.47,hd+.12,2.2);f.box(b_,ud-.75,hd,-1,ud+.75,hd+.6,.02)
        for u in([-w*.3,w*.3] if w<8 else [-w*.36,-w*.12,w*.12,w*.36]):
            if abs(u-ud)>1.15 and abs(u)<hw-.6:win(f,u,.95,hd,*WW,sh=sq if w>6 else None,box_=det and random.random()<.5)
        if q['r']<.45 and det:f.box(tm,ud-.9,hd,2.55,ud+.9,hd+.8,2.67)
        if full:
            for i in range(2):p=f(ud+random.choice([-1.1,1.1]),hd+.4,0);pot(*p,random.uniform(.6,.95),random.choice(['geo','lem','hyd']))
    elif role=='wing' and det and w>2.5:win(f,0,.95,hd,*WW)
    elif q['main'] and role=='ware' and w>4:   # 仓：一扇大木门，高一点的小窗
        dw=min(w*.42,4.2);f.box(tm,-dw/2-.15,hd,0,dw/2+.15,hd+.08,3.05);f.box('wood',-dw/2,hd+.03,0,dw/2,hd+.13,2.9);f.box('woodd',-.04,hd+.1,0,.04,hd+.16,2.9)
        for zz in(.5,1.5,2.5):f.box('woodd',-dw/2,hd+.1,zz-.06,dw/2,hd+.15,zz+.06)
        if w>8:
            for e in(-1,1):win(f,e*(dw/2+(w-dw)/4),1.5,hd,*WW)
def wm2(c,k):
    n='x'+k+c
    if n in DEF:return n
    if k=='stone':mat(n,c,'stone',shade(c,.88),bw=.75,rh=.32,mt=.022,mc=shade(c,.8))
    elif k=='log':mat(n,c,'brick',shade(c,.88),bw=9,rh=.32,mt=.05,mc=shade(c,.5))
    elif k=='rust':mat(n,c,'stone',shade(c,.92),bw=1.3,rh=.6,mt=.012,mc=shade(c,.86))
    elif k=='brick':mat(n,c,'brick',shade(c,.88),bw=.26,rh=.09,mt=.01,mc=shade(c,1.12))
    else:mat(n,c,var=.09,rough=.95)
    return n
mat('thatch','#c4a566','brick','#b39556',bw=.12,rh=.5,mt=.014,mc='#9c7f47');mat('thatchd','#a98a50',var=.12)
# —— 地
x0,y0,x1,y1=[v-o for v,o in zip(R['box'],(OX,OY,OX,OY))];over=streets.paver(C.P,SL,W);land=C.P.get('land','#a9bf74');tag=f'/tmp/t/_{REG}{VW}'
M_=250 if NEAR else 330;fx0,fy0,fx1,fy1=x0-M_,y0-M_,x1+M_,y1+M_
fp_=f'/tmp/t/_g_{REG}_{int(NEAR)}.png'
GR_=lambda im,b:C.GROUND(im,b,lambda a,c:map_coordinates(Gs,[(c+OY)/6-.5-hy,(a+OX)/6-.5-hx],order=1,mode='nearest')) if hasattr(C,'GROUND') else im
rp.WATC=C.P.get('watc',rp.WATC)
if not os.path.exists(fp_) or os.environ.get('NEWG'):GR_(rp.draw(R,1.4 if NEAR else 2,(fx0+OX,fy0+OY,fx1+OX,fy1+OY),land,over,houses=False,objs=False,lines=False)[0],(fx0,fy0,fx1,fy1)).save(fp_,compress_level=1)
X=np.arange(fx0,fx1+1,6.);Y=np.arange(fy0,fy1+1,6.);A_,B_=np.meshgrid(X,Y);Z=map_coordinates(Gs,[(B_+OY)/6-.5-hy,(A_+OX)/6-.5-hx],order=1,mode='nearest')
if hasattr(C,'CUTZ'):Z=C.CUTZ(A_,B_,Z)
if NEAR:
    l=[int(v) for v in(ctr[0]-RAD,ctr[1]-RAD,ctr[0]+RAD,ctr[1]+RAD)];GR_(rp.draw(R,min(34,5200//(2*RAD)),(l[0]+OX,l[1]+OY,l[2]+OX,l[3]+OY),land,over,houses=False,objs=False,lines=False)[0],l).save(tag+'l.png',compress_level=1);Xl=np.arange(l[0],l[2]+.1,1.);Yl=np.arange(l[1],l[3]+.1,1.);a_,b_=np.meshgrid(Xl,Yl);Zl=map_coordinates(Gs,[(b_+OY)/6-.5-hy,(a_+OX)/6-.5-hx],order=1,mode='nearest');Zl=_dl(a_,b_,Zl)
    if hasattr(C,'CUTZ'):Zl=C.CUTZ(a_,b_,Zl)
    for f_ in FLAT:Zl=np.where(np.hypot(a_-f_[0],b_-f_[1])<f_[5],Zl-f_[6],Zl)
    grid('loc',Xl,Yl,Zl,tag+'l.png',tuple(l))
    Z=np.where((A_>l[0]+7)&(A_<l[2]-7)&(B_>l[1]+7)&(B_<l[3]-7),Z-1.5,Z)
    for f_ in FLAT:Z=np.where(np.hypot(A_-f_[0],B_-f_[1])<f_[2]+9,Z-6,Z)
grid('far',X,Y,Z,fp_,(fx0,fy0,X[-1] if 0 else fx1,fy1))
if (Gs<-.5).any() and C.P.get('sea',True):
    t=np.clip(-Z/9,0,1)[...,None];a,b,c=[np.array(streets_hx) for streets_hx in((169,220,210),(79,176,189),(47,127,159))];col=np.where(t<.45,a+(b-a)*t/.45,b+(c-b)*(t-.45)/.55)*(.35 if NIGHT else 1);Image.fromarray(col.astype('uint8')).resize((len(X)*3,len(Y)*3),Image.BICUBIC).save(tag+'s.png');water('sea',fx0,fy0,fx1,fy1,tag+'s.png',(fx0,fy0,fx1,fy1))
    mat('deep','#2f7f9f' if not NIGHT else '#123244',rough=.2,var=0);dz_=C.P.get('deepz',-.06);face('deep',[(-9000,9000,dz_),(9000,9000,dz_),(9000,-9000,dz_),(-9000,-9000,dz_)])
elif C.P.get('horizon'):mat('hor',C.P['horizon'],var=0);zz=float(np.percentile(Z,5))-3 if not C.P.get('lowhor') else float(Z.min())-2;face('hor',[(-9000,9000,zz),(9000,9000,zz),(9000,-9000,zz),(-9000,-9000,zz)])
rd=600 if not NEAR else getattr(C,'FAR',300)
mat('snowc','#f4f8fb',var=.02);DEF.setdefault('basec',None) if 0 else mat('basec',C.P.get('basec','#c08a62'),var=.1)
if hasattr(C,'PRE'):C.PRE(globals())
for q in HS:
    if ok(q['x'],q['y'],rd):hs(q)
# —— 水上的栈道
for g,p in R['地块']:
    if p['kind'] in('pier','deck','boardwalk') :
        c=g.representative_point();cx,cy=c.x-OX,c.y-OY
        if not ok(cx,cy,320) or H(cx,cy)>.7:continue
        q=[(a-OX,b-OY) for a,b in list(g.exterior.coords)[:-1]]
        if not g.exterior.is_ccw:q=q[::-1]
        face('deck',[(a,b,1.12+(g.area*7.3%1)*.03) for a,b in q][::-1],[(a*.7+b*.7,a*.7-b*.7) for a,b in q][::-1])
        for a,b in zip(q,q[1:]+q[:1]):face('wood',[(*a,.9),(*b,.9),(*b,1.12),(*a,1.12)]);face('wood',[(*b,.9),(*a,.9),(*a,1.12),(*b,1.12)])
        L_=g.exterior.length;[cyl('woodd',(u.x-OX,u.y-OY,-3),(u.x-OX,u.y-OY,1.2),.13,6) for u in[g.exterior.interpolate(j*3.2) for j in range(int(L_/3.2))]]
# —— 地图上原有的小东西
def tr_round(x,y,z,s):tree(x,y,z,s)
def tr_pine(x,y,z,s):
    cyl('trunk',(x,y,z-.3),(x,y,z+1.2*s),.15*s,6)
    for i in range(3):
        cyl('leaf3',(x,y,z+(1+i*1.25)*s),(x,y,z+(3+i*1.3)*s),(1.7-i*.4)*s,9,.05)
        if C.P.get('snow'):cyl('snowc',(x,y,z+(1.75+i*1.27)*s),(x,y,z+(3.06+i*1.3)*s),(1.7-i*.4)*.68*s,9,.04)
def tr_palm(x,y,z,s):
    b=random.uniform(0,6);P=[(x+math.cos(b)*.12*i*i*s*.5,y+math.sin(b)*.12*i*i*s*.5,z+i*1.25*s) for i in range(5)];[cyl('trunk',P[i],P[i+1],(.2-.02*i)*s,7,(.18-.02*i)*s) for i in range(4)];t=P[-1]
    for i in range(9):a=i*.7+b;u=[(t[0]+math.cos(a)*r*s,t[1]+math.sin(a)*r*s,t[2]+h*s) for r,h in((0,0),(1,.35),(2,.05),(2.8,-.75))];w=[.12,.38,.34,.04];[face(['leaf1','leaf3'][i%2],[(u[j][0]-math.sin(a)*w[j]*s,u[j][1]+math.cos(a)*w[j]*s,u[j][2]),(u[j][0]+math.sin(a)*w[j]*s,u[j][1]-math.cos(a)*w[j]*s,u[j][2]),(u[j+1][0]+math.sin(a)*w[j+1]*s,u[j+1][1]-math.cos(a)*w[j+1]*s,u[j+1][2]),(u[j+1][0]-math.sin(a)*w[j+1]*s,u[j+1][1]+math.cos(a)*w[j+1]*s,u[j+1][2])]) for j in range(3)]
def tr_cactus(x,y,z,s):cyl('leaf3',(x,y,z-.2),(x,y,z+2.2*s),.24*s,9,.2*s);ball('leaf3',(x,y,z+2.2*s),.2*s,1,9);[(cyl('leaf3',(x,y,z+h*s),(x+e*.6*s,y,z+(h+.1)*s),.13*s,7),cyl('leaf3',(x+e*.6*s,y,z+h*s),(x+e*.6*s,y,z+(h+.8)*s),.14*s,8,.1*s)) for e,h in((-1,.9),(1,1.2))]
if hasattr(C,'PALM'):tr_palm=lambda x,y,z,s:C.PALM(globals(),x,y,z,s)
if hasattr(C,'ROUND'):tr_round=lambda x,y,z,s:C.ROUND(globals(),x,y,z,s)
if hasattr(C,'PINE'):tr_pine=lambda x,y,z,s:C.PINE(globals(),x,y,z,s)
TRK=dict(round=tr_round,pine=tr_pine,palm=tr_palm,cactus=tr_cactus);WT=C.P.get('trees',['round','round','pine']);OBT=[]
for g,p in R['小物件']:
    x,y=g.x-OX,g.y-OY;k=p['kind'];s=(p.get('scale') or 1)
    if not ok(x,y,190 if NEAR else 900) or (NEAR and dc(x,y)<9) or any(math.hypot(x-a_,y-b_)<r_ for a_,b_,r_ in getattr(C,'SKIP',())):continue
    random.seed(int(x*13+y*7))
    if k in TRK:TRK[k](x,y,H(x,y),{'round':1.0,'pine':1.1,'palm':1.25,'cactus':.9}[k]*max(.6,min(1.3,s**.5)))
    elif not ok(x,y,75) or not NEAR:continue
    else:
        if C.P.get('real') and k in('pottedtree','orange_t','bamboo_t'):continue
        z=H(x,y);f=Fr(x,y,p.get('angle') or 0,z)
        if k in('pottedtree','orange_t','bamboo_t'):cyl('pot',(x,y,z),(x,y,z+.4),.25,9,.33);cyl('trunk',(x,y,z+.3),(x,y,z+1.2),.05,5);ball('leaf1',(x,y,z+1.55),.5,1,9,.05)
        elif k in('flowerbed','blooms'):bush(x,y,z-.1,.4,'leaf1',random.choice(['geo','hyd','lem']))
        elif k=='greens':bush(x,y,z-.15,.35,'leaf2')
        elif k=='bench':f.box('wood',-.8,-.2,.4,.8,.22,.47);f.box('wood',-.8,-.26,.55,.8,-.2,.9);[f.box('iron',u-.04,-.2,0,u+.04,.2,.4) for u in(-.6,.6)]
        elif k=='lamp' and hasattr(C,'LAMPF'):C.LAMPF(x,y,z,p.get('angle') or 0)
        elif k=='lamp':f.cyl('iron',(0,0,0),(0,0,3.3),.06,7);f.cyl('brs',(0,0,3.3),(0,0,3.4),.2,10);f.ball('lit',(0,0,3.6),.19,1.2,10);f.cyl('iron',(0,0,3.8),(0,0,4),.23,10,.04)
        elif k=='barrel':f.cyl('wood',(0,0,0),(0,0,.8),.3,10,.27)
        elif k=='crate':crate(f,0,0,0,1.1,'org')
        elif k=='table':table(x,y,z)
        elif k in('stone','rock'):ball('wall',(x,y,z),.35,.6,7,.1)
        elif k=='cloth':f.cyl('woodd',(-1.4,0,0),(-1.4,0,1.9),.04,5);f.cyl('woodd',(1.4,0,0),(1.4,0,1.9),.04,5);rope('rope',f(-1.4,0,1.85),f(1.4,0,1.85),.08,.012,5);[f.box(random.choice(['canv','canvb','canvr','canvy']),u,-.015,.95,u+.5,.015,1.75) for u in(-1.1,-.45,.2,.8)]
if NEAR:
    for g,p in R['线状物']:
        c=[(a-OX,b-OY) for a,b,*_ in g.coords]
        if not ok(*c[0],90) or p['kind'] not in(('hedge','fence','lowwall','stonewall')+(('mudwall',) if hasattr(C,'FENCE') else ())):continue
        for a,b in zip(c,c[1:]):
            L_=math.hypot(b[0]-a[0],b[1]-a[1])
            if L_<.2:continue
            f=Fr(*a,math.atan2(b[1]-a[1],b[0]-a[0]),0);z0,z1=H(*a),H(*b);ht=min(1.2,p.get('height') or .9);t=.25 if p['kind']=='hedge' else (.15 if 'wall' in p['kind'] else .03);m=STY.get('hedge','leaf3') if p['kind']=='hedge' else (STY.get('base','wall') if 'wall' in p['kind'] else None)
            if p['kind']!='hedge' and hasattr(C,'FENCE'):C.FENCE(globals(),f,L_,z0,z1,ht);continue
            if p['kind']=='hedge' and hasattr(C,'HEDGE'):C.HEDGE(globals(),f,L_,z0,z1,ht);continue
            if m:[f.quad(m,q_) for q_ in([(-t,t,z0-.2),(-t,-t,z0-.2),(-t,-t,z0+ht),(-t,t,z0+ht)],[(L_+t,-t,z1-.2),(L_+t,t,z1-.2),(L_+t,t,z1+ht),(L_+t,-t,z1+ht)],[(-t,-t,z0-.2),(0,-t,z0-.2),(0,-t,z0+ht),(-t,-t,z0+ht)],[(0,t,z0-.2),(-t,t,z0-.2),(-t,t,z0+ht),(0,t,z0+ht)],[(L_,-t,z1-.2),(L_+t,-t,z1-.2),(L_+t,-t,z1+ht),(L_,-t,z1+ht)],[(L_+t,t,z1-.2),(L_,t,z1-.2),(L_,t,z1+ht),(L_+t,t,z1+ht)],[(-t,-t,z0+ht),(0,-t,z0+ht),(0,t,z0+ht),(-t,t,z0+ht)],[(L_,-t,z1+ht),(L_+t,-t,z1+ht),(L_+t,t,z1+ht),(L_,t,z1+ht)],[(0,-t,z0-.2),(L_,-t,z1-.2),(L_,-t,z1+ht),(0,-t,z0+ht)],[(L_,t,z1-.2),(0,t,z0-.2),(0,t,z0+ht),(L_,t,z1+ht)],[(0,-t,z0+ht),(L_,-t,z1+ht),(L_,t,z1+ht),(0,t,z0+ht)])]
            else:
                fm=STY.get('fence','white');n=max(1,int(L_/.42))
                for i in range(n):u=L_*(i+.5)/n;zz=z0+(z1-z0)*(i+.5)/n;f.box(fm,u-.055,-.02,zz-.1,u+.055,.02,zz+.85)
                for h_ in(.25,.62):f.quad(fm,[(0,.03,z0+h_),(L_,.03,z1+h_),(L_,.03,z1+h_+.08),(0,.03,z0+h_+.08)][::-1]);f.quad(fm,[(0,-.03,z0+h_),(L_,-.03,z1+h_),(L_,-.03,z1+h_+.08),(0,-.03,z0+h_+.08)])
# 野地的树
blk=[g for k in('房子','地块','路面','水面') for g,_ in R[k]];ST_=STRtree(blk);random.seed(5);nT=getattr(C,'NTREE',2600);lu=R['landu'];import shapely;shapely.prepare(lu)
wx0,wy0,wx1,wy1=(max(fx0,cam[0]-420),max(fy0,cam[1]-420),min(fx1,cam[0]+420),min(fy1,cam[1]+420)) if NEAR else (fx0,fy0,fx1,fy1)
for i in range(nT if not NEAR else nT//2):
    x,y=random.uniform(wx0,wx1),random.uniform(wy0,wy1);q=Point(x+OX,y+OY)
    if math.sin(x*.021+1)*math.cos(y*.017)+.35*math.sin(x*.06+y*.05)<random.uniform(-.5,.9)-C.P.get('wood',0) or not lu.contains(q) or len(ST_.query(q.buffer(4),predicate='intersects')) or H(x,y)<.8 or any(math.hypot(x-a_,y-b_)<r_ for a_,b_,r_ in C.P.get('notree',())):continue
    TRK[random.choice(WT)](x,y,H(x,y)-.1,random.uniform(.9,1.6)*C.P.get('ts',1))
def steps(n,m='step',pots=True,w=None):
    L=SL[n];w=(w or W[n])/2;t=0
    while t<L.length-.5:
        x,y,tx,ty=nm(L,t)
        if ok(x,y,150):
            zz=max(H(x,y),H(x+tx*.7,y+ty*.7))+.05;f=Fr(x,y,math.atan2(ty,tx),zz);f.box(m,-.02,-w,-1.4,.74,w,.06)
            if pots and int(t/.7)%6==2 and nr(x,y,60):random.seed(int(t));e=random.choice([-1,1]);pot(*f(.3,e*(w+.25),.02),random.uniform(.7,1.1),random.choice(['geo','hyd','lem']))
        t+=.7
def folk(n,items):
    L=SL[n];q=L.project(Point(cam[0],cam[1]));s=1 if L.project(Point(tgt[0],tgt[1]))>=q else -1
    for dt,o,c in items:x,y,tx,ty=nm(L,q+s*dt);px,py=x-ty*o,y+tx*o;person(px,py,H(px,py),0,c,ear=random.randint(1,3),skin=random.choice(['sk1','sk2','sk3','sk4']),h=random.uniform(.92,1.08))
def across(n,t,z=4.6,ex=.4):
    x,y,tx,ty=nm(SL[n],t);w=W[n]/2+ex;zz=H(x,y);return (x-ty*w,y+tx*w,zz+z),(x+ty*w,y-tx*w,zz+z)
def alongst(n,step,start=2,rng=(0,1),r=95):
    L=SL[n];t=start+rng[0]*L.length;i=0
    while t<L.length*rng[1]-1:
        x,y,tx,ty=nm(L,t)
        if ok(x,y,r) and not any(k!=n and L2.distance(Point(x,y))<W[k]/2+W[n]/2+1.6 for k,L2 in SL.items()):yield i,t,x,y,tx,ty
        t+=step;i+=1
if hasattr(C,'things'):C.things(globals())
if not NIGHT and not C.P.get('noclouds'):
    random.seed(4);a0=math.atan2(tgt[1]-cam[1],tgt[0]-cam[0])
    for i in range(9 if NEAR else 5):a=a0+(-.95+i*.24+random.uniform(-.08,.08));r=random.uniform(700,1500);cloud(cam[0]+r*math.cos(a),cam[1]+r*math.sin(a),cam[2]+(H(cam[0],cam[1]))+random.uniform(130,380) if NEAR else 9000,random.uniform(26,48))
if NIGHT:sky('#0c1f38','#274a5e',(-40,40),.12,.5,'#9db7dd');lamp((cam[0],cam[1],H(cam[0],cam[1])+4),60)
else:sky(*C.P.get('sky',('#1c6fcb','#b9e2f7')),C.P.get('sun',{}).get(VW,(215,45)),C.P.get('sunE',3.9),C.P.get('amb',1.2),C.P.get('sunC','#fff1d6'))
if hasattr(C,'A'):import anime;anime._flush()
DEF['cloud'].update(em=.42 if not NIGHT else 0,var=0)
build();cz=cam[2]+(max(H(cam[0],cam[1]),0) if NEAR else (H(tgt[0],tgt[1]) if C.P.get('rel') else 0))
if getattr(C,'CAMABS',False):cz=cam[2]
sc_=float(sys.argv[3]) if len(sys.argv)>3 else 1;sp=int(sys.argv[4]) if len(sys.argv)>4 else 20
if hasattr(C,'A'):
    anime.render(f'/tmp/t/{C.OUT}_{VW}.jpg',(cam[0],cam[1],cz),tgt,lens,int(1600*sc_),int(900*sc_),sp,0,globals());sys.exit()
render(f'/tmp/t/v_{REG}_{VW}.jpg',(cam[0],cam[1],cz),tgt,lens,int(1600*sc_),int(900*sc_),sp,exp=C.P.get('vexp',{}).get(VW,C.P.get('exp',-.12)) if not NIGHT else C.P.get('nexp',.75))
