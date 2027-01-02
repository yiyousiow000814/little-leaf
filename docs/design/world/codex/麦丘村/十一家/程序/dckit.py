# 东岔口：房子数字换成 town.py 的格式、摊子、木栅栏、踩出来的路
import json,math,os,sys
sys.path.insert(0,'/tmp/w');sys.path.insert(0,'/tmp/n/D')
import numpy as np
import base
CEN=(10694.,6822.)
def DCLOAD():
    L,G=base.load('dc');a=math.atan2(DIR[1],DIR[0]);c,s=math.cos(a),math.sin(a);out=[]
    for n,A in L:
        B=A.copy();x=A[:,0]-(EYE[0]-CEN[0]);y=-(A[:,2]-(EYE[1]-CEN[1]));B[:,0]=x*c+y*s;B[:,2]=-(-x*s+y*c);out.append((n.replace('Home_','Building_'),B))
    return out,EYEY-1.65,(c,s)
def DCHS():
    WC=('e2b271','e8c48f','e6bb7e','e9cd9f');HS={};NW={}
    old=json.load(open('/tmp/h/all_dc.json'));nw=json.load(open('/mnt/project-files/story/窗户重做/新窗/东岔口.json'))
    for b in old:
        E=b['外观'];R=(E['屋顶'] or [{}])[0]
        def rr(R,x0,y0,x1,y1):
            sp=(y1-y0 if R['屋脊']=='左右' else x1-x0)/2;ln=(x1-x0 if R['屋脊']=='左右' else y1-y0)/2;o=R.get('伸出',.6);k=(R['脊高']-R['檐口'])/(sp+o);return R['檐口']+o*k,('u' if R['屋脊']=='左右' else 'v'),max(.3,ln-R.get('脊半长',ln))
        if '檐口' not in R or '屋脊' not in R:continue
        hw=b['宽']/2;ev,ax,hip=rr(R,-hw,0,hw,b['深']);lv=[l['底'] for l in E['层']];col='#'+WC[int(b['r'][0]*4)%4]
        e=dict(E);e['屋顶']={'檐口':ev,'脊高':R['脊高'],'脊':'山墙朝街' if ax=='v' else '左右','形':'四面','屋脊两头缩进':hip,'出檐':R.get('伸出',.6),'山墙出檐':R.get('伸出',.6),'料':R['料'][-1]}
        e['墙料']=col;e['层']=[dict(l,料=col) for l in E['层']];e['石脚']={'高':.34};e['块屋顶']=[]
        for q in b.get('旁边的块',[]):
            if not q.get('屋顶'):continue
            r=q['屋顶'][0]
            if '屋脊' not in r:continue
            x0,y0,x1,y1=q['范围'];v,a,h=rr(r,x0,y0,x1,y1);e['块屋顶'].append({'范围':(x0,y0,x1,y1),'檐口':v,'升高':r['脊高']-v,'脊':a,'hip':h,'eo':r.get('伸出',.6)})
        e['门']=[dict(d,种='') for d in E['门']];e['门颜色']=E['门'][0].get('颜色') if E['门'] else None
        fx=lambda W:[dict(w,底=w['底']-(lv[w['层']-1] if w['层']<=len(lv) else 0),式='') for w in W]
        e['窗']=fx(E['窗']);n=nw.get(str(b['编号']));NW[str(b['编号'])]={'窗':fx(n['窗'])} if n and n.get('窗') else {}
        e['烟囱']=[dict(c,深=c['宽'],陶管=1) for c in E.get('烟囱',[])]
        HS[b['编号']]=dict(b,外观=e)
    return HS,NW
_t=open('/tmp/w/town.py').read()
def _r(a,b):
    global _t
    assert a in _t,a;_t=_t.replace(a,b)
_r('L,G,(CA,SA)=rload(TOWN,*DIR)','L,G,(CA,SA)=DCLOAD()')
i=_t.index('HS={b[');j=_t.index('\n',i);_t=_t[:i]+'HS,NW=DCHS()'+_t[j:]
_r("abs(h-1.45)<.01","h>1.1");_r("c['脊'],k+1,0))","c['脊'],k+1,c.get('hip',0)))")
_r("if bk==0 else .3;go=","if bk==0 else .7;go=");_r("if bk==0 else .16\n","if bk==0 else .7\n")
_r("'bb6e5e' if fog else 'c39a80'","'bdb3a2','cfc6b4'")
_r("exec(open('/tmp/w/town_ground.py').read())","exec(open('/tmp/w/town_ground.py').read().replace(\"'MULTIPLY_ADD',a,.20,.66\",\"'MULTIPLY_ADD',a,.06,.74\"))")
exec(_t)
LAND=[]
for n_,A in L:
    if n_.endswith('Land') or n_=='Land':LAND.append(np.c_[A[:,0],-A[:,2],A[:,1]-G])
LAND=np.concatenate(LAND);LAND=LAND[(LAND[:,0]>-14)&(LAND[:,0]<175)&(np.abs(LAND[:,1])<140)]
hl_=Hgt(LAND,1.0,.5);hland=lambda xy:hl_(xy,16)
from shapely import contains_xy
from shapely.geometry import shape
PZ=unary_union([Polygon([RT(p[0]-EYE[0],p[1]-EYE[1]) for p in g['geometry']['coordinates'][0]]).buffer(0) for g in json.load(open('/tmp/dc/地块.geojson'))['features'] if g['properties'].get('kind')=='plaza'])
W2=lambda x,y:RT(x-EYE[0],y-EYE[1])
def dirw(a):x,y=RT(math.cos(a),math.sin(a));return x,y
# ---------- 压实的沙地：踩过的路浅而平，没人走的地方有碎石和草 ----------
def nz(p,k,s=0.):return np.array([noise_(V((q[0]*k,q[1]*k,s))) for q in p])
def sandground(area,paths,near=((0,8.5,.045),(8.5,17,.10),(17,40,.28),(40,120,.8))):
    """paths: [(点, 半宽)]"""
    global MKT,MARKW
    MARKW=np.array(MARKW);MKT=cKDTree(np.array(MARKS)) if len(MARKS) else None
    LS=[(LineString(p),w) for p,w in paths]
    import shapely
    def mask(p):
        q=shapely.points(p);m=np.zeros(len(p));wob=nz(p,.55,3.)
        for l,w in LS:d=shapely.distance(l,q)+wob*.55;m=np.maximum(m,1-np.clip((d-w*.55)/(w*.75),0,1))
        return m*m*(3-2*m)
    A,B,C_=[np.array(lin(q)) for q in('d2bd97','e6d8b9','b9a07c')]
    def colf(p):
        m=mask(p);a=nz(p,.23,7.);b=nz(p,1.9,5.);c=A*(1+.10*a+.07*b)[:,None];c=c+(C_-c)*np.clip(b*1.2+a*.7-.18,0,.55)[:,None]*(1-m)[:,None];c=c+(B*(1+.03*a)[:,None]-c)*(m*.80)[:,None]
        # 像用笔一块一块点上去的深浅
        w_=p+np.c_[nz(p,1.1,2.),nz(p,1.1,6.)]*.35;e=nz(w_*[1.,1.7],2.3,11.);h=nz(w_*[1.7,1.],5.2,4.);c=c*(1-.085*np.clip((e-.10)*14,0,1)-.055*np.clip((h-.20)*12,0,1)+.05*np.clip((-e-.16)*14,0,1))[:,None]
        if len(MARKS):
            d_,i_=MKT.query(p);c=c*(1-.13*np.clip((MARKW[i_]-d_)/.012,0,1))[:,None]
        return c
    for a_,b_,cell in near:
        g=area.intersection(Point(0,0).buffer(b_+cell*2,64)).difference(Point(0,0).buffer(a_,64) if a_ else Point(-99,0))
        if g.is_empty:continue
        o=ground('sand',g,lambda p:hland(p)+.012*(cell<.2)*nz(p,3.1,1.),cell,(1,1,1),'plain',.0 if a_==0 else -.01)
        P=np.array([v.co[:2] for v in o.data.vertices]);C=colf(P);vi=np.zeros(len(o.data.loops),int);o.data.loops.foreach_get('vertex_index',vi);o.data.color_attributes['c'].data.foreach_set('color',np.c_[C[vi],np.ones(len(vi))].astype('f4').ravel())
    return mask
MARKS=[];MARKW=[]
def steps(pts,n,seed,off=.0):
    '''脚印：左右交替，往路的方向'''
    r=np.random.default_rng(seed);q=smooth_line(pts,.05,.5);d=np.gradient(q,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True);sg=1
    i=int(r.uniform(0,12))
    while i<len(q)-3:
        p=q[i]+np.array([-d[i][1],d[i][0]])*(off+.09*sg+r.normal(0,.025));a=d[i]
        for t,w in((-.075,.030),(-.05,.034),(.02,.030),(.05,.040),(.08,.040),(.10,.032)):MARKS.append(p+a*t);MARKW.append(w)
        sg=-sg;i+=int(r.uniform(11,15))
def ruts(pts,g=.62,w=.045):
    q=smooth_line(pts,.03,.8);d=np.gradient(q,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)
    for s in(-g,g):
        for k,a in enumerate(q+np.c_[-d[:,1],d[:,0]]*s):
            v=noise_(V((k*.02,s*3,1)))
            if v>-.30:MARKS.append(a);MARKW.append(w*(.7+.7*v))
def pebbles(area,mask,n,R=22,s=(.014,.046)):
    r=np.random.default_rng(3);p=np.c_[1.5+R*r.random(n)**1.0,r.uniform(-R,R,n)];p=p[contains_xy(area,p[:,0],p[:,1])];p=p[mask(p)<r.random(len(p))*.75];p=p[nz(p,.9,9.)+r.normal(0,.2,len(p))>.02];z=hland(p);PC_=[lin(q) for q in('d8c7a4','b9a688','cbb795','a99a82')]
    P=[];F=[];C=[]
    ico=[(0,0,.62)]+[(math.cos(a),math.sin(a),.25) for a in np.linspace(0,2*pi,7)[:-1]]+[(1.05*math.cos(a),1.05*math.sin(a),-.3) for a in np.linspace(0,2*pi,7)[:-1]]
    for q,h in zip(p,z):
        k=r.uniform(*s);a=r.uniform(0,6);e=r.uniform(.6,1.);c,s_=math.cos(a),math.sin(a);b=len(P);P+=[(q[0]+k*(x*c-y*e*s_),q[1]+k*(x*s_+y*e*c),h+k*zz) for x,y,zz in ico]
        F+=[(b,b+1+i,b+1+(i+1)%6) for i in range(6)];col=pk(PC_);C+=[col]*6
        for i in range(6):j=(i+1)%6;F+=[(b+1+i,b+7+i,b+7+j),(b+1+i,b+7+j,b+1+j)];C+=[col]*2
    if P:tris('pebble',P,F,C,'plain',smooth=True)
def tufts(cs,h=(.10,.24),dens=60,rad=.16,tone=(.3,.9),hf=None):
    P=[]
    for c in cs:m=int(dens*rng.uniform(.5,1.3));P.append(np.asarray(c)+rng.normal(0,rad*rng.uniform(.5,1.2),(m,2)))
    if not P:return
    p=np.concatenate(P);m=len(p);z=(hf or hland)(p);a=rng.uniform(0,2*pi,m);H_=rng.uniform(*h,m);d=np.c_[np.cos(a),np.sin(a)];s=np.c_[-d[:,1],d[:,0]];b=rng.uniform(.25,.8,m)*H_;w=.011+.0007*np.hypot(p[:,0],p[:,1])
    s=s*w[:,None]
    v=np.stack([np.c_[p-s/2,z-.02],np.c_[p+s/2,z-.02],np.c_[p+d*b[:,None]*.35+s*.4,z+H_*.62],np.c_[p+d*b[:,None]*.35-s*.4,z+H_*.62],np.c_[p+d*b[:,None],z+H_]],1);i=np.arange(m)[:,None]*5;F=np.concatenate([i+[0,1,2],i+[0,2,3],i+[3,2,4]]);C=green(rng.uniform(*tone,m));tris('grass',v.reshape(-1,3),F,np.tile(C,(3,1)),'leaf')
SLC=[lin(q) for q in('d6ccb4','c9bea4','dfd6c1','cfc4ab')]
def flagpath(pts,w,area,fade=.0,r0=26,seed=2,keep=.93,su=.8,sv=.4):
    """石板路：错缝，边上缺几块，板间漏出沙"""
    r=np.random.default_rng(seed);q=smooth_line(pts,.05,.8);d=np.gradient(q,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True);n=np.c_[-d[:,1],d[:,0]];st=.05;N=len(q);nr_=max(1,round(w/sv))
    for k in range(nr_):
        i=int(r.uniform(0,su)/st)
        while i<N-6:
            j=min(N-1,i+int(su*r.uniform(.55,1.25)/st));c=q[(i+j)//2];edge=k in(0,nr_-1);D=math.hypot(*c)
            if D<r0+r.uniform(-3,3) and r.random()<(keep if not edge else .52) and c[0]>.8:
                off=-w/2+k*sv+r.normal(0,.012);slab(quadp(q,n,i,j,off,off+sv).intersection(area),hland,np.array(SLC[int(r.integers(4))])*r.uniform(.95,1.05),.026,.022+.012*r.random(),.016,.06,.008)
            i=j
    slabs('flag')
# ---------- 木栅栏 ----------
def fence(pts,h=1.02,near=30,cols=('a97b52','9c6f49','b58960'),gate=None):
    C=[lin(c) for c in cols];q=smooth_line(pts,.1,.05);d=np.gradient(q,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];z=gaussian_filter(hland(q),4) if len(q)>20 else hland(q);T_=S[-1]
    at=lambda s:(np.array([np.interp(s,S,q[:,0]),np.interp(s,S,q[:,1])]),float(np.interp(s,S,z)),math.atan2(np.interp(s,S,d[:,1]),np.interp(s,S,d[:,0])))
    np_=max(1,round(T_/2.0))
    for i in range(np_+1):p,zz,a=at(T_*i/np_);box((.095,.095,h+.35),(*p,zz+h/2-.10),rot=M.Rotation(a+rng.normal(0,.05),3,'Z'),axis=2,col=pk(C),bev=.014,kind=1.1);box((.125,.125,.035),(*p,zz+h+.09),rot=M.Rotation(a,3,'Z'),axis=0,col=pk(C),bev=.012,kind=1.1)
    for i in range(np_):
        a_,b_=at(T_*i/np_),at(T_*(i+1)/np_);l=math.hypot(*(b_[0]-a_[0]));sl=math.atan2(b_[1]-a_[1],l);an=math.atan2(*(b_[0]-a_[0])[::-1])
        for f in(.24,.74):box((l/math.cos(sl),.035,.085),(*((a_[0]+b_[0])/2),(a_[1]+b_[1])/2+h*f),rot=M.Rotation(an,3,'Z')@M.Rotation(-sl,3,'Y'),axis=0,col=pk(C),bev=.007,kind=1.1)
    s=.11
    while s<T_-.05:
        p,zz,a=at(s);far=math.hypot(*p)>near;nn=np.array([-math.sin(a),math.cos(a)])*.032;hh=h+rng.normal(0,.012);r_=M.Rotation(a,3,'Z')@M.Rotation(rng.normal(0,.012),3,'Y');c=pk(C)
        if abs(((s/(T_/np_))+.5)%1-.5)*(T_/np_)>.08:
            box((.088,.022,hh-.10),(p[0]+nn[0],p[1]+nn[1],zz+.06+(hh-.10)/2),rot=r_,axis=2,col=c,bev=.006,kind=1.1,va=.03)
            box((.060,.022,.05),(p[0]+nn[0],p[1]+nn[1],zz+hh-.025),rot=r_,axis=2,col=c,bev=.014,kind=1.1,va=.0)
        s+=.145 if not far else .16
    part('fence')
# ---------- 摊子 ----------
WDS=[lin(q) for q in('9a6f4b','8a6141','a87c56')]
def sheet_(fn,nu,nv,col,name='cl',tf=None,mat='cloth'):
    """fn(u,v)->点；col(u,v)->颜色"""
    P=[];C=[]
    for i in range(nu+1):
        for j in range(nv+1):P.append(fn(i/nu,j/nv))
    F=[];
    for i in range(nu):
        for j in range(nv):F.append((i*(nv+1)+j,(i+1)*(nv+1)+j,(i+1)*(nv+1)+j+1,i*(nv+1)+j+1));C.append(col((i+.5)/nu,(j+.5)/nv))
    return tris(name,P,F,C,mat,smooth=True,parent=tf)
def stallframe(tf,W=3.0,D=2.4,cols=('d98350','f1e6cf'),ez=2.28,rz=2.86,ov=.26,ns=9,seed=0):
    r=np.random.default_rng(seed)
    for sx in(-1,1):
        for sy in(-1,1):
            x,y=sx*(W/2-.12),sy*(D/2-.12);lathe((x,y,-.12),[(.13,0),(.135,.17),(.115,.20),(.01,.20)],lin('c2b7a2'),.2,14);tube([(x+r.normal(0,.006),y,-.05),(x+r.normal(0,.012),y+r.normal(0,.008),1.2),(x,y,ez-.02)],.048,pk(WDS),1.1,12)
            tube([(x,y,ez-.55),(x-sx*.42,y,ez-.09)],.026,pk(WDS),1.1,8);tube([(x,y,ez-.50),(x,y-sy*.36,ez-.06)],.026,pk(WDS),1.1,8)
        tube([(sx*(W/2-.12),-D/2-ov+.04,ez-.13),(sx*(W/2-.12),0,rz-.05)],.032,pk(WDS),1.1,10);tube([(sx*(W/2-.12),D/2+ov-.04,ez-.13),(sx*(W/2-.12),0,rz-.05)],.032,pk(WDS),1.1,10);box((.07,D-.1,.08),(sx*(W/2-.12),0,ez-.03),axis=1,col=pk(WDS),bev=.012,kind=1.1);tube([(sx*(W/2-.12),0,ez),(sx*(W/2-.12),0,rz-.06)],.03,pk(WDS),1.1,8)
    for y in(-1,1):box((W+.1,.07,.085),(0,y*(D/2-.12),ez-.03),axis=0,col=pk(WDS),bev=.012,kind=1.1)
    tube([(-W/2-.22,0,rz-.05),(W/2+.22,0,rz-.05)],.038,pk(WDS),1.1,12)
    for sy in(-1,1):tube([(-W/2-.18,sy*(D/2+ov-.03),ez-.13),(W/2+.18,sy*(D/2+ov-.03),ez-.13)],.022,pk(WDS),1.1,8)
    part('stall',tf)
    A,B=[np.array(lin(c)) for c in cols];hx_=W/2+.22;ye=D/2+ov;x_=lambda u:-hx_+2*hx_*u;zb=ez-.10
    cf=lambda u,v:(A if int(u*ns*.99999)%2==0 else B)*(1+.03*math.sin(u*31))
    def zc(x,t):e=abs(abs(x)-(W/2-.12));return -.075*math.sin(pi*t)*(1-math.exp(-(e/.45)**2))+.010*math.sin(x*9+t*4)
    for sy in(-1,1):
        sheet_(lambda u,v,sy=sy:(x_(u),sy*ye*v,rz+(zb-rz)*v+zc(x_(u),v)),ns*6,14,cf,'awn',tf)
        def val(u,v,sy=sy):
            f=(u*ns)%1.;d=.13+.10*math.sin(pi*(f if u<1 else 1.))**.8;return (x_(u),sy*(ye+.012+.018*v*math.sin(x_(u)*8+sy)),zb-d*v)
        sheet_(val,ns*10,3,cf,'awnv',tf)
    # 两头山墙的小垂边
    for sx in(-1,1):
        def gv(u,v,sx=sx):y=-ye+2*ye*u;t=abs(y)/ye;f=(u*10)%1.;return (sx*(hx_+.006+.012*v*math.sin(y*9)),y,rz+(zb-rz)*t+zc(hx_,t)-(.10+.06*math.sin(pi*(f if u<1 else 1)))*v)
        sheet_(gv,60,3,lambda u,v:A*.98,'awnv',tf)
def counter(tf,x0,x1,y0,y1,h=.86,boards='a87f58'):
    c=lin(boards)
    for x in(x0+.05,x1-.05):
        for y in(y0+.05,y1-.05):box((.085,.085,h+.06),(x,y,(h-.06)/2),axis=2,col=pk(WDS),bev=.012,kind=1.1)
    n=max(3,round((x1-x0)/.17));w=(x1-x0-.16)/n
    for i in range(n):box((w-.006,.026,h-.24),(x0+.08+w*(i+.5),y0+.05,.10+(h-.24)/2+rng.normal(0,.004)),axis=2,col=np.array(c)*rng.uniform(.88,1.07),bev=.006,kind=1.1)
    for z in(.14,h-.13):box((x1-x0,.05,.085),((x0+x1)/2,y0+.022,z),axis=0,col=pk(WDS),bev=.010,kind=1.1)
    box((x1-x0-.04,.03,.10),((x0+x1)/2,y0+.04,h-.055),axis=0,col=pk(WDS),bev=.006,kind=1.1)
    for x in(x0+.05,x1-.05):
        for k in range(3):box((.024,(y1-y0-.18)/3-.006,h-.24),(x,y0+.09+(y1-y0-.18)*(k+.5)/3,.10+(h-.24)/2),axis=2,col=np.array(c)*rng.uniform(.88,1.05),bev=.006,kind=1.1)
    for k in range(4):d=(y1-y0+.14)/4;box((x1-x0+.16,d-.006,.045),((x0+x1)/2,y0-.07+d*(k+.5),h),axis=0,col=np.array(lin('c39a6c'))*rng.uniform(.93,1.05),bev=.009,kind=1.1)
    part('counter',tf)
def roll(p,ax,r,L_,col,tf=None,core=True):
    """布卷：外面一层，两头露出一圈一圈"""
    p=np.array(p,float);ax=np.array(ax,float);ax/=np.linalg.norm(ax);s=np.cross(ax,[0,0,1.] if abs(ax[2])<.9 else [1.,0,0]);s/=np.linalg.norm(s);u=np.cross(s,ax);n=22;P=[];F=[];C=[];col=np.array(col);cr=col*.45+np.array(lin('f4ead6'))*.55
    ring=lambda c,rr:[tuple(c+(s*math.cos(a)+u*math.sin(a))*rr*(1+.018*math.sin(a*3+r*90))) for a in np.linspace(0,2*pi,n+1)[:-1]]
    for e in(-1,1):
        c=p+ax*e*L_/2;prev=len(P);P+=ring(c,r)
        for k,rr in enumerate((.82,.66,.50,.36,.20)):
            b=len(P);P+=ring(c-ax*e*(.004 if k%2 else -.0),r*rr)
            for i in range(n):j=(i+1)%n;f=(prev+i,prev+j,b+j,b+i);F.append(f if e>0 else f[::-1]);C.append((cr if k%2 else col*.80) if k<4 else np.array(lin('b08a5c')))
            prev=b
        b=len(P);P.append(tuple(c));F+=[(prev+i,prev+(i+1)%n,b,b) for i in range(n)];C+=[np.array(lin('6d4f35'))]*n
    m=5*n+n+1
    for i in range(n):j=(i+1)%n;F.append((i,j,m+j,m+i));C.append(col*(1+.05*math.sin(i*2.1)))
    a=s*r*1.012;tris('roll',P,F,C,'cloth',smooth=False,parent=tf)
def foldpile(x,y,z,n,col,tf,w=.36,d=.40,t=.042):
    col=np.array(col)
    for k in range(n):
        c=col*rng.uniform(.80,1.12)*(1+rng.normal(0,.03,3));a=rng.normal(0,.035);ox,oy=rng.normal(0,.010,2);hh=t*rng.uniform(.85,1.15)
        def f(u,v,z0=z+k*t,a=a,ox=ox,oy=oy,hh=hh):pass
        box((w+rng.normal(0,.012),d+rng.normal(0,.012),hh),(x+ox,y+oy,z+k*t+hh/2),rot=M.Rotation(a,3,'Z'),axis=0,col=np.clip(c,0,1),bev=.016,kind=.3,seg=3)
        box((w*.985,.012,.006),(x+ox,y+oy-d/2-.0,z+k*t+hh/2),rot=M.Rotation(a,3,'Z'),axis=0,col=np.clip(c*.62,0,1),bev=.002,kind=.3)
def hangcloth(x,y,z,w,l,col,tf,band=None,seed=0,back=.35):
    """搭在横杆上的布：竖的褶子，下摆不齐，有一条边"""
    r=np.random.default_rng(seed);ph=r.uniform(0,6,3);col=np.array(col);bd=np.array(band) if band is not None else col*.75
    def fn(u,v,sg,L_):
        g=.012+.032*v;fo=g*(math.sin(u*2*pi*2.6+ph[0])+.45*math.sin(u*2*pi*5.3+ph[1]+v));xx=(u-.5)*w*(1-.07*v+.03*math.sin(ph[2]));return (x+xx,y+sg*(.030+.01*v)+fo,z-.0-L_*v*(1+.018*math.sin(u*7+ph[1]))+.026*(1-min(1,v*14)))
    cf=lambda u,v:bd if (.80<v<.835 or .86<v<.93) else col*(1+.04*math.sin(u*2*pi*2.6+ph[0]))
    sheet_(lambda u,v:fn(u,v,-1,l),30,30,cf,'hang',tf);sheet_(lambda u,v:fn(u,v,1,l*back),30,10,lambda u,v:col*.92,'hang',tf)
def lantern(x,y,z,s=1.,col='f0dcae',hang=.18):
    """纸灯：木的上下盖，竹骨"""
    tube([(x,y,z+.15*s+hang),(x,y,z+.15*s)],.006,IRON,0.,6);R=[(.05,-.15),(.105,-.11),(.135,-.05),(.142,.0),(.135,.05),(.105,.11),(.05,.15)];lathe((x,y,z),[(a*s,b*s) for a,b in R],lin(col),.3,20)
    for a,b in R[1:-1]:tube([(x+(a*s+.001)*math.cos(t),y+(a*s+.001)*math.sin(t),z+b*s) for t in np.linspace(0,2*pi,21)],.0028,np.array(lin(col))*.62,1.1,5)
    for b in(-1,1):lathe((x,y,z+b*.158*s),[(.01,-.012),(.062*s,-.012),(.062*s,.012),(.01,.012)],WD2,1.1,16)
def crate(x,y,z,a,w=.52,d=.38,h=.28,fruit=None,seed=0,tf=None):
    r=np.random.default_rng(seed);R3=M.Rotation(a,3,'Z');R4=M.Translation((x,y,z))@M.Rotation(a,4,'Z');c=lin('c19a6b')
    for s in(-1,1):
        for k in range(3):hh=h/3;box((w,.016,hh-.014),(0,s*d/2,hh*(k+.5)),axis=0,col=np.array(c)*r.uniform(.9,1.06),bev=.005,kind=1.1,tf=R4);box((.016,d,hh-.014),(s*w/2,0,hh*(k+.5)),axis=1,col=np.array(c)*r.uniform(.9,1.06),bev=.005,kind=1.1,tf=R4)
        for t in(-1,1):box((.035,.035,h+.02),(s*(w/2-.025),t*(d/2-.025),h/2),axis=2,col=np.array(c)*.86,bev=.006,kind=1.1,tf=R4)
    box((w-.02,d-.02,.02),(0,0,.03),axis=0,col=c,bev=.004,kind=1.1,tf=R4)
    if fruit:
        F=[lin(q) for q in fruit[0]];rr=fruit[1]
        n1,n2=int((w-.05)/(rr*1.9)),int((d-.05)/(rr*1.9))
        for l in range(2):
            for i in range(n1-l):
                for j in range(n2-l):
                    if l and r.random()<.35:continue
                    q=rr*r.uniform(.9,1.06);cc=np.array(F[int(r.integers(len(F)))])*r.uniform(.92,1.06);p=((i-(n1-l-1)/2)*rr*1.9+r.normal(0,.006),(j-(n2-l-1)/2)*rr*1.9+r.normal(0,.006),h-.03+l*rr*1.25);lathe(tuple(R4@V(p)),[(q*math.sin(t),-q*.93*math.cos(t)) for t in np.linspace(.12,pi-.12,8)],cc,.3,12)
                    lathe(tuple(R4@V((p[0],p[1],p[2]+q*.86))),[(.004,0),(.004,.018),(.001,.02)],lin('6b5333'),1.1,5)
def basket(x,y,z,r0=.20,h=.20,col='c49a62'):
    c=np.array(lin(col));n=26
    lathe((x,y,z),[(r0*.72,0),(r0*.86,h*.5),(r0*.95,h),(r0*.88,h),(r0*.78,h*.5),(r0*.6,.02),(.01,.02)],c*.80,1.1,n)
    for k in range(6):
        zz=h*(k+.5)/6;rr=r0*(.72+.23*zz/h)+.004;tube([(x+(rr+.004*math.sin(t*13+k*pi))*math.cos(t),y+(rr+.004*math.sin(t*13+k*pi))*math.sin(t),z+zz) for t in np.linspace(0,2*pi,53)],.011,c*rng.uniform(.9,1.1),1.1,6)
    tube([(x+r0*.95*math.cos(t),y+r0*.95*math.sin(t),z+h) for t in np.linspace(0,2*pi,31)],.016,c,1.1,7)
def sack(x,y,z,s,fill,seed=0):
    c=lin('d9c39a');lathe((x,y,z),[(.15*s,0),(.20*s,.06*s),(.215*s,.22*s),(.195*s,.36*s),(.205*s,.41*s),(.22*s,.40*s),(.225*s,.43*s),(.20*s,.455*s),(.175*s,.43*s),(.17*s,.40*s)],c,.3,22);lathe((x,y,z),[(.175*s,.41*s),(.14*s,.45*s),(.08*s,.52*s),(.02*s,.565*s),(.001,.57*s)],lin(fill),.3,22)
def pot(x,y,z,s,col,k=0):
    PF=([(.06,0),(.12,.05),(.155,.14),(.13,.23),(.07,.28),(.065,.32),(.085,.35),(.07,.35),(.05,.30)],[(.07,0),(.10,.10),(.09,.20),(.055,.30),(.06,.36),(.075,.38),(.06,.38),(.04,.32)],[(.05,0),(.13,.04),(.17,.10),(.165,.12),(.12,.07),(.01,.03)])[k];lathe((x,y,z),[(a*s,b*s) for a,b in PF],lin(col),.22,22)
