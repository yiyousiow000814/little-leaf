# 精灵森林地上的树屋（不规则的形状）：每个尺寸都从 spec2.json 来
import os,re
exec(open('/tmp/t/chlin.py').read().replace('/tmp/r/lin/spec.json','/tmp/r/di/spec2.json').replace("s['外观']['平台']['高']","s['外观'].get('平台',{'高':6.4})['高']"))
from scipy.ndimage import gaussian_filter1d as gf,gaussian_filter
from shapely.geometry import Polygon,LineString,Point,box
sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1));Z0=0.
_a=open('/tmp/t/chxin.py').read();_a=_a[_a.index('def dense('):_a.index('def bush(')]
_a=_a.replace("(r+i//2)%2","((i//2) if s.get('竖') else (r+i//2))%2").replace("    if s.get('门'):i=near(s['门']);f,nn=fr(i,1);door(E,f,nn,bo,cols);op.append(i)","    for q in s['门']:i=near(q);f,nn=fr(i,1);door(E,f,nn,bo,cols,q[2]);op.append(i)").replace("    # 屋顶：一片片","    if not s.get('脊'):two(E,'wv1',[W(i,0) for i in range(0,n,2)]);skirt(E,s,P,z,n);return P\n    skirt(E,s,P,z,n)\n    # 屋顶：一片片")
exec(_a)
_b=open('/tmp/t/chao.py').read();exec(_b[_b.index('def poly('):_b.index('def front(')]);exec(_b[_b.index('def btube('):_b.index('def ledge(')]);exec(_b[_b.rindex('def door('):_b.rindex('def shop(')])
def door(E,f,n,bo,cols,big=1):
    V=lambda x,z,o=0:f(x,o+.08,z);R=random.Random(5);w=1.05 if big else .9;simple_door(E,V,0,0,w,2.05,R);h=w/2+.06;[tube(E,bo,[V(e*h,-.05,.1),V(e*(h+.02),2.2,.1)],.085,6) for e in(-1,1)];tube(E,bo,[V(-h-.22,2.16,.12),V(h+.27,2.2,.12)],.085,6)
    if big:thatch(E,V,-h-.45,h+.45,2.75,2.32,.85,cols,R,.12)
def skirt(E,s,P,z,n):
    if s.get('地'):
        for i in range(n):a,b=P[i],P[(i+1)%n];E['face']('brk%d'%((i//3)%2),[(a[0],a[1],z-1.0),(b[0],b[1],z-1.0),(b[0],b[1],z+.06),(a[0],a[1],z+.06)],None,True)
        for i in range(0,n,4):q=P[i];E['ball']('rs%d'%(i%2),(q[0],q[1],E['H'](q[0],q[1])+.05),.22+.1*(i%3),.6,7)
_m7=MATS
def MATS(E):
    _m7(E);m=E['mat'];C=set();L=set()
    for s in SP.values():C|=set(s['外观']['墙色']);L|=set(s['外观']['叶色'])
    [m('nw'+c[1:],c,var=.04) for c in C];[m('nl'+c[1:],c,var=.03) for c in L];[m('brk%d'%i,c,var=.02) for i,c in enumerate(['#94805f','#8a7556'])];m('nlc9b45a','#c9b45a',var=.03);m('dkw2','#5d4632',var=.03);m('dim2','#a89a62',var=.02);m('drk','#3b2f26',var=.02);m('gloG0','#ffe9b4',em=1.);m('mo0','#6f9a4a',var=.05);m('mo1','#86ad55',var=.05);m('mo2','#557f42',var=.05)
def planks(E,D,z,ang,R,w0=.3):
    c=D.centroid;x0,y0,x1,y1=D.bounds;L=max(x1-x0,y1-y0);t=-L;ca,sa=math.cos(ang),math.sin(ang)
    while t<L:
        w=R.uniform(.22,.36);B=Polygon([(c.x+ca*a-sa*b,c.y+sa*a+ca*b) for a,b in((t,-L),(t+w-.02,-L),(t+w-.02,L),(t,L))]);t+=w
        for g in poly(B.intersection(D)):
            if g.interiors:continue
            T=[(x,y,z) for x,y in list(g.exterior.coords)[:-1]];lo=[(x,y,k-.1) for x,y,k in T];two(E,'wv%d'%(R.random()<.4),T);two(E,'bk1',lo);[two(E,'bk1',[T[q],T[(q+1)%len(T)],lo[(q+1)%len(T)],lo[q]]) for q in range(len(T)) if len(T)<9]
def railing(E,L,z,R,h=1.05):
    l=LineString(L);n=max(1,round(l.length/1.25));pr=None
    for i in range(n+1):
        p=l.interpolate(min(1,max(0,i/n+(R.uniform(-.12,.12)/n if 0<i<n else 0))),normalized=True);e=R.uniform(-.05,.05);tp=(p.x+e,p.y+e*.6,z+h+R.uniform(-.05,.06));tube(E,'bk1',[(p.x,p.y,z-.12),(p.x+e*.3,p.y,z+.5),tp],[.055,.045,.04],5)
        if pr:
            a,b=pr[1],l.project(p);M=[l.interpolate(a+(b-a)*t) for t in(0,.33,.67,1)]
            for k,rr_ in((0,.042),(.5,.024)):tube(E,'vn',[(q.x,q.y,pr[0][2]*(1-t)+tp[2]*t-k-.05*math.sin(math.pi*t)) for q,t in zip(M,(0,.33,.67,1))],rr_,4)
            if R.random()<.3:q=M[1];[petal(E,'lv%d'%(j%3),(q.x+.1*j,q.y,z+h-.05),R.uniform(-3,3),0,0,.26,-.2,.12,.2,3) for j in range(-1,2)]
        pr=(tp,l.project(p))
def hdi(E,s,q):
    W=s['外观'];Pz=s['位置'];ox,oy=E['OX'],E['OY'];F0=Pz['门面正中'];Rt=Pz['往右'];Iv=Pz['往屋里'];z=Pz['一楼地板海拔'];Yc=s['深']/2;i0=s['编号'];R=random.Random(i0);NI=E['C'].DARK;H=E['H']
    w2=lambda u,v:(F0[0]+Rt[0]*u+Iv[0]*v-ox,F0[1]+Rt[1]*u+Iv[1]*v-oy);pw=lambda u,v,h:(*w2(u,v),z+h);PW=lambda P:Polygon([w2(*p) for p in P]);c=w2(0,Yc);D=E['dc'](*c);near=D<45;mid=D<160;cols=['nl'+c_[1:] for c_ in W['叶色']];bk='bk%d'%(i0%3);bo='bk%d'%(i0%2)
    T=W['树'];tu,tv=T['心'];r=T['半径'];lx,ly=T['斜'];Ht=W['总高'];cf=W['树冠']['从'];tp=lambda h:(tu+lx*max(0,h/cf)**2,tv+ly*max(0,h/cf)**2);tr_=lambda h:r*(1.0-.38*max(0,h)/cf)
    hs=[-1.2,0,1.5,3.2,5,6.8,8.6,cf-.4,cf+1.5]
    Q=[(*pw(*tp(h),h),tr_(h)*(1.35 if h<-.5 else 1.12 if h<.5 else 1)) for h in hs]
    if near:btube(E,[(a+ox,b+oy,c_,d) for a,b,c_,d in Q],200+i0,.8)
    else:tube(E,bk,curve([p[:3] for p in Q],2),np.interp(np.linspace(0,1,17),np.linspace(0,1,9),[p[3] for p in Q]),14,.05,i0,.2)
    dm=[d for d in s['里面'][0]['门'] if d['种']=='大门'][0]['中'];st=W.get('外面的楼梯');bodyP=Polygon(W['屋身'][0]['边'])
    for i in range(8):          # 根：避开门，越远越细，钻进泥土
        a=math.tau*i/8+R.uniform(-.25,.25);L=R.uniform(1.6,4.2)*r;g=lambda d,u,e=0:(lambda p:(p[0],p[1],H(*p)+u))(w2(tu+math.cos(a+e)*d,tv+math.sin(a+e)*d))
        if LineString([(tu,tv),(tu+math.cos(a)*(r+L),tv+math.sin(a)*(r+L))]).intersects(LineString([(0,-1.5),dm]).buffer(1.1)):continue
        e=R.uniform(-.3,.3);tube(E,bk,curve([g(r*.55,1.5),g(r*1.1,.6),g(r+L*.5,.2,e*.5),g(r+L*.85,.0,e),g(r+L*1.2,-.35,e*1.3)],3),[.42*r*(1-.92*j/12) for j in range(13)],8,.06,i)
    if mid:
        for i in range(10):a=R.uniform(0,6.28);h=R.uniform(.2,3);u,v=tp(h);E['ball']('ms%d'%(i%2),pw(u+math.cos(a)*r,v+math.sin(a)*r,h),R.uniform(.15,.36),.5,8)
    big=s['宽']>13;cd=W['树冠']['直径']/2;top=pw(*tp(cf),cf);m=11 if not big else 14;tz=z+cf+(Ht-cf)*.4
    for g in range(m):
        a=g*2.4;o=0 if g<2 else cd*R.uniform(.45,.74);h=z+Ht-3.2-g*2.0 if g<2 else tz+(z+Ht-tz)*R.uniform(.05,.6);p=(top[0]+o*math.cos(a),top[1]+o*math.sin(a),h);leafs(E,'lfb' if g%4 else 'lfe',*p,cd*R.uniform(.42,.58),max(22,D*.8),i0*9+g)
        if mid:tube(E,bk,curve([(top[0],top[1],top[2]-.3),(top[0]+o*.35*math.cos(a+.3),top[1]+o*.35*math.sin(a+.3),(top[2]+h)/2+.5),p],4),[tr_(cf)*(.8 if g<2 else .5)*(1-.85*j/8) for j in range(9)],8,.05,g)
    for b in W['屋身']:
        F=s['里面'][b['层']-1];gx=b.get('墙顶斜');k=dict(号=i0*7+b['层'],z=z+b['底'],边=[w2(*p) for p in b['边']],墙高=b['墙高'],墙=W['墙色'] if b['层']%2 else W['墙色'][::-1],叶=W['叶色'],竖=b['墙']=='竖木片',地=b['层']==1,
          门=[(*w2(*d['中']),d['种']=='大门') for d in F['门'] if d['种'] in('大门','平台门')],窗=[(*w2(*v['中']),v['宽'],v['底'],v['高'],0) for v in F['窗']])
        if '屋脊' in b:
            cc=w2(gx[2],gx[3]);k.update(坡向=[gx[0]*Rt[0]+gx[1]*Iv[0],gx[0]*Rt[1]+gx[1]*Iv[1],*cc],脊=[(*w2(p[0],p[1]),z+p[2]) for p in b['屋脊']],檐=b['檐'],排=b['叶子几排'] if D<90 else 3,弯=.95,垂=.22)
        build(E,k)
        if NI and D<70:[glow(E,*w2(*v['中']),z+b['底']+1.4,v['宽']*1.5,.22,'#ffd98a') for v in F['窗']]
        if b.get('腰檐') and mid:
            P=PW(b['边']);C=P.exterior;q=b['腰檐'];LL=C.length*q['长'];sg=-1 if C.is_ccw else 1
            for rw in(1,0):
                t=0
                while t<LL:
                    wd=R.uniform(.42,.68);u=C.length*q['从']+t;a_,b_=C.interpolate((u-.2)%C.length),C.interpolate((u+.2)%C.length);p=C.interpolate(u%C.length);n_=math.atan2(-(b_.x-a_.x)*sg*-1,(b_.y-a_.y)*sg*-1);f_=min(1,(t+.4)/1.2,(LL-t+.4)/1.2)
                    petal(E,cols[R.randrange(3)],(p.x,p.y,z+b['底']+b['墙高']-.02-.22*(1-rw)*0-.18*(1-rw)),n_+R.uniform(-.12,.12),0,.0,q['宽']*f_*(1.15 if rw==0 else .8),-.42*f_,wd*.62,.18,4,cols[R.randrange(3)]);t+=wd*.72
        if b.get('屋顶种') and mid:
            P=PW(b['边']);C=P.buffer(b['檐']*.85).exterior;zr=z+b['底']+b['墙高'];S_=[(w2(p[0],p[1]),z+p[2]) for p in b['屋脊']]
            for j in range(int(P.area*1.5)):
                x0,y0,x1,y1=P.bounds;x,y=R.uniform(x0,x1),R.uniform(y0,y1)
                if not P.contains(Point(x,y)):continue
                d_=P.exterior.distance(Point(x,y));k_=min(S_,key=lambda q:math.dist(q[0],(x,y)));e_=math.dist(k_[0],(x,y));h=zr+(k_[1]-zr)*d_/(d_+e_+.01)
                E['ball']('mo%d'%R.randrange(3),(x,y,h),R.uniform(.22,.5),.45,8) if R.random()<.55 else jing.fern(E,x,y,h+.1,R.uniform(.4,.75),j,True)
            for j in range(int(C.length/.55)):
                p=C.interpolate(j*.55+R.uniform(-.2,.2));l=R.uniform(.25,1.3) if R.random()<.8 else 0
                if l:tube(E,'vn',[(p.x,p.y,zr-.1),(p.x+.04,p.y,zr-.1-l*.5),(p.x,p.y+.03,zr-.1-l)],.025,4);[petal(E,'lv%d'%(q_%3),(p.x,p.y,zr-.15-l*q_/4),q_*2.1+j,0,0,.24,-.18,.11,.2,3) for q_ in range(5)]
        for g in b.get('露出来的顶',[]):    # 楼下露出来的一块顶：铺厚的苔和叶子
            P=PW(g);h=z+b['底']+b['墙高'];two(E,'mo0',[(x,y,h+.12) for x,y in P.exterior.coords[:-1]]);tube(E,'bk1',[(x,y,h+.05) for x,y in P.exterior.coords],.11,5)
            if mid:
                for j in range(int(P.area*2.2)):
                    x0,y0,x1,y1=P.bounds;x,y=R.uniform(x0,x1),R.uniform(y0,y1)
                    if P.contains(Point(x,y)):E['ball']('mo%d'%R.randrange(3),(x,y,h+.12),R.uniform(.14,.3),.5,7) if R.random()<.6 else jing.fern(E,x,y,h+.15,R.uniform(.3,.55),j,True)
        if b.get('托') and mid:
            P=PW(b['边']);cx,cy=P.centroid.coords[0];zz=z+b['底']
            if '吊' in b['托']:
                for j in range(5):p=P.buffer(.12).exterior.interpolate(j/5+.07,normalized=True);u=tp(b['底']+7.5);q_=pw(*u,b['底']+7.5);tube(E,'vn',curve([(p.x,p.y,zz-.1),(p.x*.75+q_[0]*.25,p.y*.75+q_[1]*.25,zz+3.6),q_],5),.05,5)
            for j in range(4):p=P.buffer(-.4).exterior.interpolate(j/4,normalized=True);q_=pw(*tp(b['底']-2.6),b['底']-2.8);tube(E,bk,curve([q_,((p.x+q_[0])/2,(p.y+q_[1])/2,zz-1.0),(p.x,p.y,zz-.05)],4),[.22-.012*t for t in range(9)],7)
    pf=W.get('平台')
    if pf:
        zt=z+pf['高'];P=Polygon([w2(*p) for p in pf['边']],[[w2(*p) for p in q_] for q_ in pf['洞']]).buffer(0);planks(E,P,zt,R.uniform(0,3),R);[railing(E,[w2(*p) for p in l],zt,R) for l in pf['栏杆']]
        tube(E,'bk1',[(x,y,zt-.13) for x,y in P.exterior.segmentize(.8).coords],.09,5)
        for b in W['桥头']:
            e=w2(*b['点']);t0=w2(*tp(pf['高']-2.4));l=math.dist(e,t0);tt=min(1,r/l*.8)
            if s['形'] and st is not None or '梯' in W or st:tube(E,bk,curve([(t0[0]+(e[0]-t0[0])*tt,t0[1]+(e[1]-t0[1])*tt,zt-2.6),(t0[0]+(e[0]-t0[0])*.55,t0[1]+(e[1]-t0[1])*.55,zt-.75),(e[0],e[1],zt-.14)],5),[.24-.014*t for t in range(11)],7)
            else:
                g=LineString([t0,e]).intersection(PW(W['屋身'][-1]['边']).exterior);g=max(getattr(g,'geoms',[g]),key=lambda q_:Point(t0).distance(q_)) if not g.is_empty else Point(t0);tube(E,bk,curve([(g.x,g.y,zt-2.2),((g.x+e[0])/2,(g.y+e[1])/2,zt-.85),(e[0]*.95+g.x*.05,e[1]*.95+g.y*.05,zt-.14)],5),[.2-.011*t for t in range(11)],7)
        if mid:
            for j in range(5):p=P.exterior.interpolate(j/5+.03,normalized=True);fruit(E,(p.x,p.y,zt-.1),.3+.2*(j%2),.12)
    if st:
        K=[[],[]]
        for i,(x,y,a,h) in enumerate(st['级']):
            a=rad_(a);d=(math.cos(a),math.sin(a));n_=(-d[1],d[0]);V=lambda t,o,k=0:pw(x+d[0]*t+n_[0]*o,y+d[1]*t+n_[1]*o,h+k);j=R.uniform(-.05,.05);Tq=[V(-.17,-.55+j),V(.15,-.55+j),V(.15,.55+j),V(-.17,.55+j)];lo=[(a_,b_,c_-.09) for a_,b_,c_ in Tq];two(E,'wv%d'%(i%2),Tq);two(E,'bk1',lo);[two(E,'bk1',[Tq[q_],Tq[(q_+1)%4],lo[(q_+1)%4],lo[q_]]) for q_ in range(4)]
            for e in(0,1):K[e].append(V(0,-.56 if e==0 else .56))
        for l in st['平台']:planks(E,LineString([w2(*p) for p in l['中线']]).buffer(.58,cap_style=2).buffer(.05),z+l['高'],R.uniform(0,3),R)
        for e in(0,1):
            tube(E,bk,[(x,y,h-.16) for x,y,h in K[e][::3]+[K[e][-1]]],.085,6)
            for i in range(3,len(K[e]),3):x,y,h=K[e][i];tube(E,'bk1',[(x,y,h-.1),(x+R.uniform(-.05,.05),y,h+1.02)],.04,4)
            tube(E,'vn',[(x,y,h+1.0+.03*(i%2)) for i,(x,y,h) in enumerate(K[e][3::3]+[K[e][-1]])],.045,5);tube(E,'vn',[(x,y,h+.5) for x,y,h in K[e][3::3]+[K[e][-1]]],.025,4)
        for i in range(8,38,6):       # 树杈柱子
            a,b=K[0][i],K[1][i];x,y=(a[0]+b[0])/2,(a[1]+b[1])/2;g=H(x,y);h=a[2]-.2
            if h-g>1.0:tube(E,bk,[(x+R.uniform(-.1,.1),y,g-.4),(x+R.uniform(-.1,.1),y+R.uniform(-.1,.1),g+(h-g)*.62)],[.15,.12],7);[tube(E,bk,[(x,y,g+(h-g)*.58),(q_[0],q_[1],h+.05)],[.11,.075],6) for q_ in(a,b)]
        [fruit(E,(K[1][i][0],K[1][i][1],K[1][i][2]+1.5),.35,.11) for i in(6,20,33)] if mid else 0
    if mid:                      # 门前
        dx,dy=dm;L=LineString([(0,-1.3),(dx*.4,dy*.4-.5),(dx,dy-.45)])
        for i in range(int(L.length/.62)+1):p=L.interpolate(i*.62);u=w2(p.x+R.uniform(-.1,.1),p.y);E['ball']('rs%d'%(i%2),(u[0],u[1],min(z,H(*u))-.02),R.uniform(.3,.42),.2,10)
        for d in W['门灯']:
            e=1 if d['偏']>0 else -1;p=pw(dx+e*1.15,dy-.75,2.05);tube(E,'bk1',curve([pw(dx+e*.95,dy-.02,1.9),pw(dx+e*1.05,dy-.4,2.4),p],3),.04,5);fruit(E,p,.25,.13) if d['亮'] else E['ball']('wv1',(p[0],p[1],p[2]-.35),.12,1.2,8)
        e=-1 if dx>0 else 1;gz=lambda u,v,h:(lambda p:(p[0],p[1],H(*p)+h))(w2(u,v));E['cyl']('bk0',gz(dx+e*2.0,dy-1.3,-.3),gz(dx+e*2.0,dy-1.3,.5),.42,14,.38);E['cyl']('wv1',gz(dx+e*2.0,dy-1.3,.5),gz(dx+e*2.0,dy-1.3,.52),.36,14);E['ball']('gloL',gz(dx+e*2.05,dy-1.3,.58),.07,1,7)
    if mid:side(E,s,pw,dm)
    if NI:glow(E,*pw(0,Yc,1.6),6,.2,'#ffd98a')
    if NI and near:p=pw(dm[0]+.9,dm[1]-2.0,2.5);E['lamp'](p,150,'#ffd98a',.5)
rad_=math.radians
import inspect
_x=open('/tmp/t/chlin.py').read();_x=_x[_x.index('def extra('):_x.index('_mats=MATS')].replace("fr=lambda u,o,h:P(270+math.degrees(u/_r),_r+o,h);","").replace('def extra','def extra2')
exec(_x)
def side(E,s,pw,dm):           # 门边：看得出是谁家
    d=s['外观']['门边'];k=d['东西'];dx,dy=dm;low=k in('晾叶布','鸟窝');e=1 if d['偏']>0 else -1;fr=lambda u,o,h:pw(dx+u,dy-o,h);P=lambda a,r,h:pw(dx+e*3.0+(a-285)/60*2.2,dy-.75,(1.25 if low else 2.45)+h)
    if low:
        a,b=pw(dx+e*1.7,dy-.75,0),pw(dx+e*4.4,dy-.75,0);[tube(E,'bk1',[(q[0],q[1],E['H'](*q[:2])-.2),(q[0],q[1],q[2]+2.35)],.05,6) for q in(a,b)];tube(E,'vn',[(a[0],a[1],a[2]+2.3),(b[0],b[1],b[2]+2.3)],.03,5)
    extra2(E,s,k,P,fr,E['H'],lambda h:0.,0.,0.,0.,True,lambda a:False)
def hlin(E,s,q):hdi(E,s,q)
