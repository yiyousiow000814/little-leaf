# 小村子：740 的房子数字换成 town.py 的格式；石头墙、木板墙；打开的店面；斑马线、盲道、树
import json,math,os,sys
sys.path.insert(0,'/tmp/w');sys.path.insert(0,'/tmp/n/D')
import numpy as np
import base
STONEV=ZONE=='桥头村'
def DCLOAD():
    L,G=base.load(TOWN);a=math.atan2(DIR[1],DIR[0]);c,s=math.cos(a),math.sin(a);out=[]
    for n,A in L:
        B=A.copy();x=A[:,0]-(EYE[0]-CEN[0]);y=-(A[:,2]-(EYE[1]-CEN[1]));B[:,0]=x*c+y*s;B[:,2]=-(-x*s+y*c);out.append((n.replace('Home_','Building_'),B))
    return out,EYEY-1.65,(c,s)
def DCHS():
    HS={}
    for b in json.load(open(HFILE)):
        if '外观' not in b:continue
        E=b['外观'];R=(E['屋顶'] or [{}])[0]
        if '截面' not in R or not E.get('层') or not b.get('宽'):continue
        def rr(R,x0,y0,x1,y1):
            if len(R['截面'])==5:
                sp=(y1-y0 if R['屋脊']=='左右' else x1-x0)/2;S=R['截面'];rd=S[2][1];ev=float(np.interp(-sp,[q[0] for q in S[:3]],[q[1] for q in S[:3]]));FOLD[(round(ev,2),round(rd,2))]=(abs(S[1][0]),S[1][1]);return ev,rd,('u' if R['屋脊']=='左右' else 'v'),max(.02,abs(S[0][0])-sp),R.get('两头伸出',.1)
            sp=(y1-y0 if R['屋脊']=='左右' else x1-x0)/2;S=R['截面'];a=S[-1][0];rd=S[1][1];k=(rd-S[0][1])/a;return rd-k*sp,rd,('u' if R['屋脊']=='左右' else 'v'),max(.02,a-sp),R.get('两头伸出',.1)
        hw=b['宽']/2;ev,rd,ax,eo,go=rr(R,-hw,0,hw,b['深']);lv=[l['底'] for l in E['层']];col='#'+WCOL[(b['编号']*7)%len(WCOL)]
        e=dict(E);e['屋顶']={'檐口':ev,'脊高':rd,'脊':'山墙朝街' if ax=='v' else '左右','形':'两面','出檐':eo,'山墙出檐':go,'料':RCOL[(b['编号']*5)%len(RCOL)]}
        e['墙料']=col;e['层']=[dict(l,料=col) for l in E['层']];e['石脚']={'高':.34};e['块屋顶']=[]
        for q in b.get('旁边的块',[]):
            if not q.get('屋顶') or '截面' not in q['屋顶'][0]:continue
            x0,y0,x1,y1=q['范围'];v,r_,a,_,_=rr(q['屋顶'][0],x0,y0,x1,y1);e['块屋顶'].append({'范围':(x0,y0,x1,y1),'檐口':v,'升高':r_-v,'脊':a,'hip':0})
        e['门']=[dict(d,种='') for d in E['门']];e['门颜色']='#'+DCOL[b['编号']%len(DCOL)]
        e['窗']=[dict(w,底=w['底']-(lv[w['层']-1] if w['层']<=len(lv) else 0),式='') for w in E['窗']]
        e['烟囱']=[dict(c,深=c['宽'],陶管=1) for c in E.get('烟囱',[])]
        HS[b['编号']]=dict(b,外观=e)
    MODH(HS);return HS,{}
_t=open('/tmp/w/town.py').read()
def _r(a,b,n=1):
    global _t
    assert a in _t,a;_t=_t.replace(a,b)
_r('L,G,(CA,SA)=rload(TOWN,*DIR)','L,G,(CA,SA)=DCLOAD()')
i=_t.index('HS={b[');j=_t.index('\n',i);_t=_t[:i]+'HS,NW=DCHS()'+_t[j:]
_r("abs(h-1.45)<.01","h>1.1")
_r("            elif fog:\n                clap(","            elif ZONE=='桥头村':stonewall(LW,zt,ops,wcol,t,top,detail)\n            elif ZONE=='湖尾村':woodwall(LW,zt,e_,ops,wcol,t,top)\n            elif ZONE=='渡口村':timberwall(LW,zt,e_,ops,wcol,t,top,lv[1:-1] if bk==0 else [])\n            elif ZONE=='南麦村':barnwall(LW,zt,e_,ops,wcol,t,top,i)\n            elif fog:\n                clap(")
_r("                if '店面' in a['式']","                if a['式']=='开':continue\n                if '店面' in a['式']")
_r("                    if fog:\n                        c0=V","                    if g.get('杯'):\n                        c0=V")
_r("rf(tf,x0,y0,x1,y1,e_,r_,ax,eo,max(go,.02),tc,hip,fog,tr)","rf(tf,x0,y0,x1,y1,e_,r_,ax,eo,max(go,.02),tc,hip,fog or ZONE=='湖尾村',tr)")
_r("lin('5d7480') if slate else tc","(lin('5d7480') if ZONE=='灯河港' else np.array(tc)*.86) if slate else tc")
_r("if bk==0 else .3;go=","if bk==0 else EO2;go=");_r("if bk==0 else .16\n","if bk==0 else GO2\n")
_r("tr=lin(('85705a','7d674f','8f7a62')[i%3]) if not fog","tr=lin(TRIM[i%len(TRIM)]) if not fog")
if STONEV:
    i=_t.index('def chimn(');j=_t.index('# ---------- 门、灯');c=_t[i:j].replace('/.085)','/.21)').replace('.085*(k+.5)','.21*(k+.5)').replace('L_/.24','L_/.34').replace('.05,.072)','.05,.198)').replace("bev=.005,kind=.2,va=.10","bev=.012,kind=.2,va=.07");_t=_t[:i]+c+_t[j:]
_r("'bb6e5e' if fog else 'c39a80'","'c6b68f' if STONEV else 'a7a499'")
_r("exec(open('/tmp/w/town_ground.py').read())","exec(open('/tmp/w/town_ground.py').read().replace(\"'MULTIPLY_ADD',a,.20,.66\",\"'MULTIPLY_ADD',a,.06,.74\").replace('    return np.concatenate(out)','    return np.concatenate(out) if out else np.zeros((0,3,3))',1))")
_r('(c[0],y-sg*.03,c[1]-.10)','(c[0],y-sg*.03,c[1]-.02)');_r('box((.035,l,.20),(ctr','box((.05,l,.32),(ctr');_r('box((l,.035,.20),ctr','box((l,.05,.32),ctr')
_r("                for f in(.0,.5,.96):","                if fl:box((.17,l+.12,.055),(ctr[1]+sg*.03,ctr[0],ctr[2]+.21),rot=M.Rotation(-s*th,3,'X'),axis=1,col=np.array(tc_)*1.08,bev=.012,kind=1.1)\n                else:box((l+.12,.17,.055),(ctr[0],ctr[1]+sg*.03,ctr[2]+.21),rot=rot,axis=0,col=np.array(tc_)*1.08,bev=.012,kind=1.1)\n                for f in(.0,.5,.96):")
_r("top=(lambda x,e_=e_,r_=r_,LW=LW:e_+(r_-e_)*(1-min(1,abs(x)/(LW/2)))) if gab else None","top=(lambda x,e_=e_,r_=r_,LW=LW:gtop(x,e_,r_,LW)) if gab else None")
FOLD={}
def gtop(x,e,r,W):
    f=FOLD.get((round(e,2),round(r,2)));x=min(1,abs(x)/(W/2))
    return e+(r-e)*(1-x) if not f else float(np.interp(x*W/2,[0,f[0],W/2],[r,f[1],e]))
exec(_t)
def stonewall(LW,zt,ops,col,t,top,detail):
    """石头屋：一行高一行低，长短不一，墙角和窗边用浅色大石"""
    col=np.array(col);cutwall('wallb',LW,-1.2,zt,ops,col*.62,'plain',t@M.Translation((0,.05,0)),(lambda x:top(x)-.02) if top else None,.5)
    if not detail:
        cutwall('wall',LW,-1.2,zt,ops,col,'rubble',t,top)
    else:
        z=-.75;tz=lambda x:top(x) if top else zt;hgt=max(tz(0),zt)
        while z<hgt-.05:
            hh=min(rng.choice([.17,.21,.25,.29,.33],p=[.15,.25,.28,.2,.12]),hgt-z);hh=hh if hgt-z-hh>.10 else hgt-z;h2=LW/2
            if top and top(LW/2)<z+hh:
                h2=LW/2*(top(0)-(z+hh*.55))/max(1e-6,top(0)-top(LW/2));h2=min(LW/2,h2)
            if h2>.06:
                iv=[(-h2,h2)]
                for c,ob,w,oh in ops:
                    if ob<z+hh-.03 and ob+oh>z+.03:iv=[q for s in iv for q in((s[0],min(s[1],c-w/2)),(max(s[0],c+w/2),s[1])) if q[1]-q[0]>.03]
                for s,e in iv:
                    x=s
                    while x<e-.01:
                        l=min(rng.uniform(.26,.72)*(1.15 if hh>.24 else 1),e-x);l=e-x if e-x-l<.18 else l;c=col*rng.normal(1,.055)*(1+rng.normal(0,.018,3))
                        if rng.random()<.10:c=c*np.array([.93,.95,1.0])
                        if rng.random()<.07:c=c*np.array([1.07,1.0,.88])
                        box((l-.013,.13,hh-.013),(x+l/2,.055+rng.normal(0,.006),z+hh/2),axis=0,col=np.clip(c,0,1),bev=.020,kind=.2,va=.05);x+=l
            z+=hh
    q=lin('d9cdae')
    for s in(-1,1): # 墙角石
        k=0;z=-.75;ez=zt if not top else top(LW/2)
        while z<ez-.15:hh=.34;l=.46 if k%2 else .27;box((l,.12,hh-.014),(s*(LW/2-l/2+.012),.035,z+hh/2),axis=0,col=np.array(q)*rng.uniform(.94,1.04),bev=.02,kind=.2);z+=hh;k+=1
    for c,b,w,h in ops:
        if b<.05 or w>1.8:continue
        box((w+.44,.16,.24),(c,.02,b+h+.13),axis=0,col=np.array(q)*1.03,bev=.018,kind=.2)
def woodwall(LW,zt,ev,ops,col,t,top):
    """晒灰的横木板，坐在石脚上"""
    clap(LW,.40,zt,ops,np.array(col),t,top,e=.19);plinth(LW,-.9,.36,ops,[lin('a9a89f'),lin('b8b5aa'),lin('9b9b94'),lin('b1a996')],t,.07,.31,(.36,.85));cutwall('wallb',LW,-1.2,.42,[(c,b,w,min(h,.42-b)) for c,b,w,h in ops if b<.40],lin('807e78'),'plain',t@M.Translation((0,.06,0)))
    wd=np.array(lin('6f5b48'));box((LW+.16,.20,.09),(0,-.02,.38),axis=0,col=wd,bev=.018,kind=1.1)
    for s in(-1,1):box((.17,.085,ev-.40),(s*(LW/2-.05),-.022,.40+(ev-.40)/2),axis=2,col=wd*1.05,bev=.010,kind=1.1)
    for c,b,w,h in ops: # 木窗套
        if w>1.75:continue
        for s in(-1,1):box((.12,.06,h+(.24 if b>.05 else .12)),(c+s*(w/2+.10),-.03,b+h/2+(0 if b>.05 else .06)),axis=2,col=wd,bev=.008,kind=1.1)
        box((w+.42,.075,.13),(c,-.035,b+h+.11),axis=0,col=wd,bev=.010,kind=1.1)
        if b>.05:box((w+.40,.10,.07),(c,-.045,b-.09),axis=0,col=wd,bev=.010,kind=1.1)
brickm('rubble',.46,.23,.012,.13)
exec(open('/tmp/w/vk2.py').read())
_d=open('/tmp/w/dckit.py').read();i=_d.index('LAND=[]');j=_d.index('from shapely.geometry import shape');k=_d.index('W2=lambda');exec(_d[i:j]+_d[k:])
NEARF=json.load(open(MAPD+'/线状物.geojson'))['features'];OBJ=[(f['properties'],tuple(W2(*f['geometry']['coordinates'][:2]))) for f in json.load(open(MAPD+'/小物件.geojson'))['features'] if f['geometry']['type']=='Point']
def lines(kind,r=90):
    for f in NEARF:
        if f['properties'].get('kind')==kind:
            P=[tuple(W2(*p[:2])) for p in f['geometry']['coordinates']]
            if min(math.hypot(*p) for p in P)<r and max(p[0] for p in P)>-2:yield P
def paint(name='Paint',col='f3eee0'):
    """白线、斑马线：照原来的位置，贴在路上"""
    for n_,A in L:
        if n_ not in(name,'Kerb'):continue
        T=A.reshape(-1,3,6)
        if n_=='Kerb':T=T[(np.abs(T[:,0,3:6]-np.array((1.,.93,.75)))<.012).all(1)]
        T=T[(T[:,:,0].min(1)>-8)&(T[:,:,0].max(1)<110)&(np.abs(T[:,:,2]).max(1)<80)]
        if not len(T):continue
        P=np.stack([T[:,:,0],-T[:,:,2]],-1).reshape(-1,2);z=hroad2(P)+.034;tris('stripe',np.c_[P,z],np.arange(len(P)).reshape(-1,3),np.array(lin(col)),'plain')
def tactile():
    for p,(x,y) in OBJ:
        if p['kind']!='tactile' or not -3<x<60 or abs(y)>50:continue
        a=math.atan2(-DIR[1],DIR[0])-p['angle'];z=float(hwalk((x,y))[0]);sl=float(hwalk((x+math.cos(a)*.6,y+math.sin(a)*.6))[0]-hwalk((x-math.cos(a)*.6,y-math.sin(a)*.6))[0])/1.2;t=M.Translation((x,y,z+.012))@M.Rotation(a,4,'Z')@M.Rotation(-math.atan(sl),4,'Y');c=np.array(lin('d8b765'))
        for i in range(4):
            for j in(0,1):box((.39,.39,.03),(-.6+.4*i,-.2+.4*j,0),axis=0,col=c*rng.uniform(.95,1.04),bev=.006,kind=.2,tf=t)
        if math.hypot(x,y)<22:
            for i in range(16):
                for j in range(8):box((.045,.045,.012),(-.75+.1*i,-.35+.1*j,.018),axis=0,col=c*1.05,bev=.005,kind=.2,tf=t)
        part('tact')
def warmroad(f=lambda x,y:0.):
    """车轮压过的地方深一点点，大片的深浅很慢"""
    o=bpy.data.objects['road'];n_=len(o.data.vertices);P=np.zeros(n_*3);o.data.vertices.foreach_get('co',P);P=P.reshape(-1,3);d_=np.array([f(x,y) for x,y in P[:,:2]]);k=1-.075*sum(np.exp(-((np.abs(d_)-q)/.42)**2) for q in(1.15,2.75))*(np.hypot(P[:,0],P[:,1])<75)+.03*np.array([noise_(V((a*.12,b*.12,2))) for a,b in P[:,:2]]);vi=np.zeros(len(o.data.loops),int);o.data.loops.foreach_get('vertex_index',vi);C=np.array(lin(ROADCOL))[None]*k[:,None];o.data.color_attributes['c'].data.foreach_set('color',np.c_[C[vi],np.ones(len(vi))].astype('f4').ravel())
def interior(tf,x0,x1,d,h,wc,fl,lamps,lit=1.):
    """打开的门面后面的一间房：离灯近的地方亮"""
    lp=np.array([(x,y,z) for x,y,z in lamps]);wc=np.array(lin(wc));fl=np.array(lin(fl))
    def surf(P0,U_,V_,n,m,c):
        P=[];C=[]
        for i in range(n+1):
            for j in range(m+1):P.append(np.array(P0)+np.array(U_)*i/n+np.array(V_)*j/m)
        F=[(i*(m+1)+j,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1,i*(m+1)+j+1) for i in range(n) for j in range(m)]
        for f in F:
            p=np.mean([P[q] for q in f],0);dd=np.linalg.norm(lp-p,axis=1);C.append(c*(.34+.85*np.exp(-(dd/1.35)**2).max())*lit)
        tris('win_room',P,F,C,'gl_room',parent=tf)
    surf((x0,d,0),(x1-x0,0,0),(0,0,h),16,8,wc);surf((x0,.16,0),(0,d-.16,0),(0,0,h),8,8,wc);surf((x1,d,0),(0,.16-d,0),(0,0,h),8,8,wc);surf((x0,.16,0),(x1-x0,0,0),(0,d-.16,0),16,8,fl);surf((x0,.16,h),(0,d-.16,0),(x1-x0,0,0),8,16,wc*.8)
    for x,y,z in lamps:pend(x,y,z,lin('f4e3b8'));ptl(tf@V((x,y,z-.15)),14.,.12)
def openfr(tf,c,b,w,h,col,panes=3,fold=True):
    """木框、木台面，两边折起来的窗扇"""
    q=np.array(lin(col))
    for s in(-1,1):box((.10,.24,h),(c+s*(w/2-.05),.07,b+h/2),axis=2,col=q,bev=.012,kind=1.1)
    box((w,.24,.11),(c,.07,b+h-.055),axis=0,col=q,bev=.012,kind=1.1);box((w+.10,.46,.06),(c,-.06,b+.0),axis=0,col=lin('b08d64'),bev=.014,kind=1.1)
    if fold:
        for s in(-1,1):
            for k in range(2):
                r4=M.Translation((c+s*(w/2-.13-.05*k),-.02,b+.05))@M.Rotation(s*(1.35+.10*k),4,'Z')
                pw=.46
                for u in(-1,1):box((.045,.035,h-.20),(-s*(pw/2)+u*(pw/2-.022),0,(h-.2)/2),axis=2,col=q*1.04,bev=.005,kind=1.1,tf=r4)
                for z in(.025,(h-.2)*.5,h-.225):box((pw,.035,.045),(-s*pw/2,0,z),axis=0,col=q*1.04,bev=.005,kind=1.1,tf=r4)
def wild(rmax=170,skip=lambda x,y:False):
    """野树照地图的位置"""
    import csv;n=0
    for r in csv.DictReader(open(MAPD+'/野树.csv',encoding='utf-8-sig')):
        x,y=W2(float(r['x']),float(r['y']));R=float(r['树冠半径']);d=math.hypot(x,y)
        if x<6 or d>rmax or abs(y)>x*1.0+6 or skip(x,y):continue
        n+=1;tree(x,y,R*rng.uniform(1.7,2.2),R*.80,int(x*7+y)%97,leaf=max(.15,.0032*d+.06),n=int(26000 if d<40 else 12000 if d<90 else 6000))
    print('野树',n)
import shapely
_hl0=hland;_FL=[]
def hland(xy):
    """草地慢慢升到人行道边，不留一道坎"""
    p=np.atleast_2d(np.asarray(xy,float));z=np.asarray(_hl0(p),float).copy();d=shapely.distance(shapely.points(p),WPV);k=(d<2.6)
    if k.any():w=(1-d[k]/2.6);w=w*w*(3-2*w);z[k]=z[k]*(1-w)+(hwalk(p[k])-.05)*w
    return z
WPV=WP.intersection(view.buffer(8));shapely.prepare(WPV)
def roadlines():
    from shapely.geometry import MultiLineString
    return MultiLineString([[tuple(W2(*p[:2])) for p in f['geometry']['coordinates']] for f in json.load(open(MAPD+'/道路.geojson'))['features'] if f['geometry']['type']=='LineString' and f['properties'].get('kind',f['properties'].get('type')) not in('path','foot','walk')])
def tracks(line):
    ln=line;o=bpy.data.objects['road'];n_=len(o.data.vertices);P=np.zeros(n_*3);o.data.vertices.foreach_get('co',P);P=P.reshape(-1,3);d_=shapely.distance(shapely.points(P[:,:2]),ln)
    k=1-.085*sum(np.exp(-((d_-q)/.42)**2) for q in(1.0,2.65))*(P[:,0]<75)+.03*np.array([noise_(V((a*.12,b*.12,2))) for a,b in P[:,:2]]);vi=np.zeros(len(o.data.loops),int);o.data.loops.foreach_get('vertex_index',vi);C=np.array(lin(ROADCOL))[None]*k[:,None];o.data.color_attributes['c'].data.foreach_set('color',np.c_[C[vi],np.ones(len(vi))].astype('f4').ravel())
def patches(Q):
    for q,k in Q:
        g=Polygon(q).intersection(RP.buffer(-.3));ground('patch',g,hroad2,.035,np.array(lin(ROADCOL))*k,ASPH,.012)
def grate(x0,side):
    n=min((abs(a[0]-x0)+(0 if (a[1]<0)==(side<0) else 99),i) for i,a in enumerate(KP))[1];a_=math.atan2(*(KP[min(n+4,len(KP)-1)]-KP[max(n-4,0)])[:2][::-1]);u=np.array([-math.sin(a_),math.cos(a_)])*.22;p=KP[n,:2]+u
    if not RP.contains(Point(p)):p=KP[n,:2]-u
    R4=M.Translation((*p,float(hroad2(p[None])[0])+.022))@M.Rotation(a_,4,'Z')
    for k in range(9):box((.030,.34,.03),(-.28+.07*k,0,0),axis=1,col=lin('6d6a66'),bev=.006,kind=.1,tf=R4)
    for k in(-1,1):box((.64,.035,.03),(0,k*.17,0),axis=0,col=lin('6d6a66'),bev=.006,kind=.1,tf=R4)
    part('grate')
def hills(seed=1,k=1.,dz=0.):
    """远处的山坡，一层比一层淡，坡上有树"""
    r=np.random.default_rng(seed);base_=float(hland((90.,0.))[0])
    for x0,h,c,w in((230,16,'9db873',240),(420,42,'97b07c',330),(760,96,'93a98c',560)):
        nx,ny=14,90;P=[];F=[];Y=np.linspace(-1.05,1.05,ny)
        for i in range(nx):
            for y in Y:
                X=x0+w*i/nx;yy=y*X;s=math.sin(pi*min(1,.10+i/nx*.62));P.append((X,yy,base_-6+dz+k*h*s*(.62+.75*mn.noise(V((yy/(x0*.55),seed*3.1,x0*.01)))+.22*mn.noise(V((yy/(x0*.17),seed,5.))))))
        for i in range(nx-1):
            for j in range(ny-1):F.append((i*ny+j,(i+1)*ny+j,(i+1)*ny+j+1,i*ny+j+1))
        tris('hill',P,F,np.array(lin(c)),'plain',smooth=True)
        if x0<700:
            P=np.array(P);S=[]
            for _ in range(60 if x0<300 else 90):
                g=P[int(r.integers(ny*1,ny*9))]
                for q in range(int(r.integers(1,7))):a=g[:2]+r.normal(0,8 if x0<300 else 14,2);S.append((a[0],a[1],g[2]-.6,r.uniform(2.4,4.6)*(1 if x0<300 else 1.4)))
            fartrees(S,seed)
def fartrees(S,seed=0):
    """远处的树：几团叶子叠成的树冠，不是一个圆球"""
    r=np.random.default_rng(seed+50);P=[];F=[];C=[];nu,nv=9,5;cs=[lin(q) for q in('7f9e58','8dab62','728f52','9ab26c')]
    for x,y,z,R in S:
        col=np.array(cs[int(r.integers(4))])
        for k in range(7):
            a=k*2.4+r.uniform(-.5,.5);rr=R*(0 if k==0 else .62);c=np.array((x+rr*math.cos(a),y+rr*math.sin(a),z+R*(1.25 if k==0 else r.uniform(.72,1.05))));q=R*(.72 if k==0 else r.uniform(.42,.60));b=len(P)
            for i in range(nv+1):
                e=-pi/2+pi*i/nv
                for j in range(nu):t=2*pi*j/nu+i*.35;w=1+r.normal(0,.07);P.append((c[0]+q*w*math.cos(e)*math.cos(t),c[1]+q*w*math.cos(e)*math.sin(t),c[2]+q*w*.92*math.sin(e)))
            for i in range(nv):
                for j in range(nu):F.append((b+i*nu+j,b+i*nu+(j+1)%nu,b+(i+1)*nu+(j+1)%nu,b+(i+1)*nu+j));C.append(col*(.72+.36*(i+.5)/nv)*(1+r.normal(0,.03)))
        P_=len(P);P+=[(x+dx*.12*R*.3,y+dy*.12*R*.3,z+dz) for dz in(-1.,R) for dx,dy in((1,0),(0,1),(-1,0),(0,-1))];F+=[(P_+i,P_+(i+1)%4,P_+4+(i+1)%4,P_+4+i) for i in range(4)];C+=[np.array(lin('7d6650'))]*4
    if P:tris('fart',P,F,C,'plain',smooth=True)
def belt(pts,n,R=(2.2,3.8),j=3.,seed=0):
    r=np.random.default_rng(seed);q=np.array(pts,float);t=r.uniform(0,len(q)-1,n);p=np.c_[np.interp(t,range(len(q)),q[:,0]),np.interp(t,range(len(q)),q[:,1])]+r.normal(0,j,(n,2));z=hland(np.c_[np.clip(p[:,0],0,160),np.clip(p[:,1],-120,120)]);fartrees([(a,b,c-.4,r.uniform(*R)) for (a,b),c in zip(p,z)],seed)
def grade(names=('road','patch'),a=(40,0),b=(4,0)):
    for o in list(bpy.data.objects):
        if o.name.split('.')[0] in names:
            g=float(hroad2(a)[0]-hroad2(b)[0])/(a[0]-b[0]);nn=np.array([-g,0,1.]);nn/=np.linalg.norm(nn);o.data.normals_split_custom_set_from_vertices([tuple(nn)]*len(o.data.vertices))

_GA=(GA,GB,GC)
def meadow(gz,**k):
    global GA,GB,GC
    GA,GB,GC=[np.array(lin(q)) for q in('668a4a','8aa85e','b6c284')];g=grassland(gz,**k);q=gz.intersection(Point(0,0).buffer(15)).union(WPV.boundary.buffer(.22).intersection(Point(0,0).buffer(15))).difference(WPV.buffer(-.10)).difference(RP);ground('land2',q,hland,.12,(1,1,1),bpy.data.objects['land'].data.materials[0],-.02);return g
def treecol():
    global GA,GB,GC
    GA,GB,GC=_GA
LAMPC={'光':('f1ead2',0),'木':('86684c',0),'铁':('4b5058',0),'石':('c3beb4',0)}

def who(px,py,W=1200,Hh=750):
    """这个像素是什么东西"""
    dg=bpy.context.evaluated_depsgraph_get();cam=sc.camera;bpy.context.view_layer.update();fr=[cam.matrix_world@q for q in cam.data.view_frame(scene=sc)];o=cam.matrix_world.translation;tr,br,bl,tl=fr;p=tl+(tr-tl)*(px/W)+(bl-tl)*(py/Hh);h=sc.ray_cast(dg,o,(p-o).normalized());print('谁',px,py,h[4].name if h[0] else None,[round(q,2) for q in h[1]],[m.name for m in h[4].data.materials] if h[0] else '')

def clearrooms(tf,x0,x1,y0,y1,z1):
    """店面里面有真的房间时，把旁边窗后的假房间拿掉"""
    bpy.context.view_layer.update();iv=tf.inverted();n=0
    for o in list(bpy.data.objects):
        if o.name.startswith(('win_room','win_cur','win_lamp')) and not o.hide_render:
            c=iv@(o.matrix_world@(sum((V(q) for q in o.bound_box),V((0,0,0)))/8))
            if x0<c.x<x1 and y0<c.y<y1 and c.z<z1:bpy.data.objects.remove(o);n+=1
    print('拿掉',n)
