# 小村自己的房子：每个村一种房形。house(E,q) 由 c_<村>.py 的 SV 决定样子
import math,random
S0=dict(wall=['a0'],base='st',plinth=.35,h=2.9,fl2=.12,roof=['ro'],shape='gable',pitch=.42,eave=.45,trim='woodd',door=['d0','d1','d2'],chim='st',chimp=.6,win=(.95,1.15),shut=None,lintel=None,th=.14)
def box(f,m,a,b,c,d,e,g):f.box(m,min(a,d),min(b,e),min(c,g),max(a,d),max(b,e),max(c,g))
def face_(f,side,hw,hd):
    # 返回 (沿墙位置,向外,高) -> 本地
    return {'f':lambda t,o:(t,hd+o),'b':lambda t,o:(-t,-hd-o),'r':lambda t,o:(hw+o,-t),'l':lambda t,o:(-hw-o,t)}[side]
def B(f,P,m,t0,o0,z0,t1,o1,z1):a=P(t0,o0);b=P(t1,o1);box(f,m,a[0],a[1],z0,b[0],b[1],z1)
def window(f,P,t,z,w,h,S,rich=True):
    tr=S['trim'];B(f,P,'dark' if S.get('dk') and random.random()<S['dk'] else 'glass',t-w/2,-.02,z,t+w/2,.035,z+h)
    for a in(-1,1):B(f,P,tr,t+a*w/2-.05,0,z-.05,t+a*w/2+.05,.08,z+h+.05)
    for zz in(z,z+h):B(f,P,tr,t-w/2-.05,0,zz-.05,t+w/2+.05,.08,zz+.05)
    if rich:B(f,P,tr,t-.025,0,z,t+.025,.06,z+h);B(f,P,tr,t-w/2,0,z+h*.6-.02,t+w/2,.06,z+h*.6+.02)
    if S['lintel']:B(f,P,S['lintel'],t-w/2-.22,0,z+h+.05,t+w/2+.22,.05,z+h+.3);B(f,P,S['lintel'],t-w/2-.12,0,z-.16,t+w/2+.12,.12,z-.05)
    if S['shut']:
        for a in(-1,1):B(f,P,S['shut'],t+a*(w/2+.09),.01,z-.02,t+a*(w/2+.09+w*.48),.07,z+h+.02)
def door(f,P,t,S,m,w=1.0,h=2.1):
    B(f,P,S['trim'],t-w/2-.1,0,0,t+w/2+.1,.07,h+.1);B(f,P,m,t-w/2,.02,0,t+w/2,.1,h);B(f,P,'brs',t+w*.34,.1,1,t+w*.34+.06,.15,1.08)
    if S['lintel']:B(f,P,S['lintel'],t-w/2-.25,0,h+.1,t+w/2+.25,.06,h+.36)
    B(f,P,S['base'],t-w/2-.25,0,-1.2,t+w/2+.25,.55,-.0)
def roof(f,S,m,w,d,z,ru,shape,wm):
    # 返回脊高。w 沿 u，d 沿 v
    o=S['eave'];th=S['th'];oe=S.get('rake',.3);A,Bb=(d/2,w/2) if ru else (w/2,d/2);R=(lambda s,l,zz:(l,s,zz)) if ru else (lambda s,l,zz:(s,l,zz));p=S['pitch'];ph=A*2*p;k=ph/A
    def slab(q,uv=None):
        f.quad(m,q);lo=[(a,b,c-th) for a,b,c in q];f.quad(S.get('soffit',S['trim']),lo[::-1])
        for a,b,c,e in zip(q,q[1:]+q[:1],lo,lo[1:]+lo[:1]):f.quad(S.get('fascia',S['trim']),[c,e,b,a])
    if shape in('gable','half'):
        cut=.0 if shape=='gable' else .42
        for e in(-1,1):
            f.quad(wm,[R(-A,e*Bb,z),R(A,e*Bb,z),R(A*cut,e*Bb,z+ph*(1-cut)),R(-A*cut,e*Bb,z+ph*(1-cut))] if cut else [R(-A,e*Bb,z),R(A,e*Bb,z),R(0,e*Bb,z+ph)])
            if not cut:slab([R(e*(A+o),-Bb-oe,z-o*k+th),R(e*(A+o),Bb+oe,z-o*k+th),R(0,Bb+oe,z+ph+th),R(0,-Bb-oe,z+ph+th)])
            else:
                c=A*cut;y=Bb+oe;slab([R(e*(A+o),-y,z-o*k+th),R(e*(A+o),y,z-o*k+th),R(e*c,y,z+ph*(1-cut)+th),R(0,y-c*1.1,z+ph+th),R(0,-y+c*1.1,z+ph+th),R(e*c,-y,z+ph*(1-cut)+th)])
        if cut:
            c=A*cut;y=Bb+oe
            for e in(-1,1):slab([R(-c,e*y,z+ph*(1-cut)+th),R(c,e*y,z+ph*(1-cut)+th),R(0,e*(y-c*1.1),z+ph+th)])
        return z+ph
    if shape=='gambrel':   # 谷仓的折线屋顶
        x1=A*.62;z1=z+A*.78;z2=z1+x1*.42;y=Bb+oe
        for e in(-1,1):
            f.quad(wm,[R(-A,e*Bb,z),R(A,e*Bb,z),R(x1,e*Bb,z1),R(-x1,e*Bb,z1)]);f.quad(wm,[R(-x1,e*Bb,z1),R(x1,e*Bb,z1),R(0,e*Bb,z2)])
            slab([R(e*(A+o),-y,z-o*1.3+th),R(e*(A+o),y,z-o*1.3+th),R(e*x1,y,z1+th),R(e*x1,-y,z1+th)]);slab([R(e*x1,-y,z1+th),R(e*x1,y,z1+th),R(0,y,z2+th),R(0,-y,z2+th)])
        return z2
    if shape=='hip':
        y=Bb+o;x=A+o;zl=z-o*k+th;rr=max(.05,y-x);T1,T2=R(0,-rr,z+ph+th),R(0,rr,z+ph+th)
        for e in(-1,1):slab([R(e*x,-y,zl),R(e*x,y,zl),T2,T1]);slab([R(-x,e*y,zl),R(x,e*y,zl),T2 if e>0 else T1])
        return z+ph
    if shape=='shed':   # 单坡：前低后高
        rise=d*p;kk=p;n=[(-w/2-oe,d/2+o,z-o*kk+th),(w/2+oe,d/2+o,z-o*kk+th),(w/2+oe,-d/2-o*.6,z+rise+o*.6*kk+th),(-w/2-oe,-d/2-o*.6,z+rise+o*.6*kk+th)];slab(n)
        for e in(-1,1):f.quad(wm,[(e*w/2,d/2,z),(e*w/2,-d/2,z),(e*w/2,-d/2,z+rise)])
        f.quad(wm,[(-w/2,-d/2,z),(w/2,-d/2,z),(w/2,-d/2,z+rise),(-w/2,-d/2,z+rise)]);return z+rise
    if shape=='step':   # 接雨水的白石灰屋顶：四面坡，一级一级
        n=7;zt=z-.05
        for i in range(n):
            t=i/n;a=(A+o)*(1-t)+.12;b=Bb+o-(A+o)*t+.12
            if b<.2:b=.2
            q0=R(-a,-b,0);q1=R(a,b,0);box(f,m,q0[0],q0[1],zt+ph*t,q1[0],q1[1],zt+ph*(t+1/n)+.02)
        return zt+ph
    if shape=='flat':
        hw,hd=w/2,d/2;f.box(wm,-hw,-hd,z,hw,hd,z+.12);t=.3
        for a in((-hw,-hd,hw,-hd+t),(-hw,hd-t,hw,hd),(-hw,-hd,-hw+t,hd),(hw-t,-hd,hw,hd)):f.box(wm,a[0]-.02,a[1]-.02,z,a[2]+.02,a[3]+.02,z+.75);f.box(S.get('cope',wm),a[0]-.06,a[1]-.06,z+.75,a[2]+.06,a[3]+.06,z+.83)
        return z+.8
def special(E,S,f,q,w,d,wm,rm,dm,role,R,near,det,pk):
    hw,hd=w/2,d/2;sh=role=='shop';P=face_(f,'f',hw,hd)
    if S['shape']=='dome':     # 土圆顶：方墙上一个接一个的圆顶
        big=min(w,d)>9;h=3.4 if big or role=='ware' else S['h'];h+= 2.4 if q['fl']>1 else 0
        f.box(wm,-hw,-hd,-1.5,hw,hd,h);f.box(S['base'],-hw-.06,-hd-.06,-1.5,hw+.06,hd+.06,.4);f.box(wm,-hw-.07,-hd-.07,h-.16,hw+.07,hd+.07,h+.03)
        a,b=(w,d) if w>=d else (d,w);n=max(1,round(a/b));m=1
        if big:m=max(1,round(b/7));n=max(1,round(a/7))
        r=min(a/n,b/m)/2*.95
        for i in range(n):
            for j in range(m):
                u=-a/2+(i+.5)*a/n;v=-b/2+(j+.5)*b/m;x,y=(u,v) if w>=d else (v,u);k=(1.12 if r<3.6 else .8)*R.uniform(.94,1.06)
                f.ball(wm,(x,y,h-.1),r,k,24);f.cyl(S['base'],(x,y,h-.1+r*k-.06),(x,y,h+r*k+.12),.16,8,.1)
        if not det:return
        def pane(P,t,z):       # 小圆窗，一块一块不同颜色的玻璃
            B(f,P,wm,t-.42,0,z-.42,t+.42,.07,z+.42);c=[(-.17,-.17),(.17,-.17),(-.17,.17),(.17,.17)]
            for i,(x,y) in enumerate(c):B(f,P,R.choice(['g1','g1','g2','g3','g4']),t+x-.15,.05,z+y-.15,t+x+.15,.1,z+y+.15)
        if role=='ware' or big:
            door(f,P,0,S,dm,2.6,2.7)
            for t in range(1,int(hw/2.4)):pane(P,t*2.4+.6,1.9);pane(P,-t*2.4-.6,1.9)
            return
        if q['main']:
            dt=0 if w<6 else (-1 if q['r']<.5 else 1)*w*.16;door(f,P,dt,S,dm)
            if sh:B(f,P,S['trim'],dt+1.0,0,.85,min(hw-.3,dt+3.2),.06,2.1);B(f,P,'glass',dt+1.1,.02,.95,min(hw-.4,dt+3.1),.09,2.0)
            for t in(-w*.36,w*.0,w*.36):
                if abs(t-dt)>1.2 and abs(t)<hw-.6 and not(sh and t>dt):pane(P,t,1.6)
            if near:
                E['pot'](*f(dt+1.0,hd+.4,0),.9,'geo');f.box(S['base'],-dt*1.5-.9,hd,0,-dt*1.5+.9,hd+.45,.42)
        for sd,l in(('b',w),('l',d),('r',d)):pane(face_(f,sd,hw,hd),0,1.6)
        return
    # 尖顶屋：屋顶一直落到地上
    fr=q['main'] or d>=w;A=(w if fr else d)/2;p=min(.84,7.6/(2*A)) ;h=.5;ph=A*2*p
    f.box(S['base'],-hw-.1,-hd-.1,-1.5,hw+.1,hd+.1,.12);f.box(wm,-hw,-hd,0,hw,hd,h)
    rz=roof(f,dict(S,pitch=p,eave=.28,rake=.35),rm,w,d,h,not fr,'gable',wm)
    if S.get('sod') and near:sod(f,S,w,d,h,p,not fr,R)
    if q['main'] and q['r']<S['chimp'] and S['chim']:f.box(S['chim'],A*.42-.33,-hd*.4-.33,1,A*.42+.33,-hd*.4+.33,rz+.35)
    if not det:return
    W_=lambda z:A*(1-(z-h)/ph)
    for sd in(('f','b') if fr else ('l','r')):
        P=face_(f,sd,hw,hd);ft=sd=='f' and q['main']
        if role=='ware' and sd in('f','l'):door(f,P,0,S,dm,min(3,A*.9),2.5)
        elif ft:
            door(f,P,0,S,dm)
            x=W_(2.35)-.3
            if x>1.5:
                for e in(-1,1):window(f,P,e*(.85+x)/2,.75,(x-.85)*(.95 if sh else .75),1.35,S,near)
            f.box('woodd',-1.5,hd+.02,-.4,1.5,hd+1.1,.06)
        else:window(f,P,0,.9,min(1.3,A*.6),1.1,S,near)
        if W_(4.6)>.75:window(f,P,0,3.05,min(1.5,W_(4.6)*1.1),1.2,S,near)
    if near and q['main']:f.box('wood',hw*.55,hd+.15,0,hw*.9,hd+.6,.7)   # 柴堆
def sod(f,S,w,d,h,p,ru,R):     # 屋顶上的草和青苔，一团一团
    A,Bb=(d/2,w/2) if ru else (w/2,d/2)
    for i in range(int(w*d*S['sod'])):
        s=R.uniform(-1,1)*(A+.1);l=R.uniform(-1,1)*Bb;z=h+(A-abs(s))*2*p+S['th']-.07;f.ball(R.choice(['ro','ro1','ro2']),(l,s,z) if ru else (s,l,z),R.uniform(.2,.5),.22,8)
def house(E,q):
    S=dict(S0,**E['C'].SV)
    if isinstance(S['base'],list):S['base']=S['base'][int(q['r2']*991)%len(S['base'])]
    rs=S.get('raise',0) if q['role'] in('home','wing') else 0;f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05+rs);w,d=q['w'],q['d'];hw,hd=w/2,d/2;R=random.Random(int(q['x0']*31+q['y0']*17));role=q['role'];near=E['nr'](q['x'],q['y'],70);det=E['nr'](q['x'],q['y'],130)
    pk=lambda k,r:S[k][int(r*997)%len(S[k])] if isinstance(S[k],list) else S[k]
    wm=pk('wall',q['r']);rm=pk('roof',q['r2']);sh=role=='shop';ru=q['ru']
    if role=='canopy':
        for a in(-1,1):
            for b in(-1,1):f.cyl('woodd',(a*(hw-.2),b*(hd-.2),-.5),(a*(hw-.2),b*(hd-.2),3),.09,6)
        S2=dict(S,pitch=.12,eave=.2);roof(f,S2,rm,w,d,3,w>=d,'gable' if S['shape'] not in('flat','dome') else 'shed',wm);return
    if role=='shed' and min(w,d)>5.5:role='ware'
    if role=='shed':
        f.box(S.get('shedw','wood'),-hw,-hd,-1.5,hw,hd,2.1);roof(f,dict(S,pitch=min(.4,S['pitch']),eave=.2),rm,w,d,2.1,w>=d,'gable' if S['shape'] not in('flat','shed','dome') else 'shed','wood' if S['shape']!='flat' else 'wood');B(f,face_(f,'f',hw,hd),'woodd',-.5,0,0,.5,.06,1.9);return
    if S['shape'] in('dome','aframe'):return special(E,S,f,q,w,d,wm,rm,pk('door',q['r2']*.77+.1),role,R,near,det,pk)
    big=q['kind'] not in('house','adobe','cabin','hut','shop','market');fl=q['fl'];
    if role=='home' and not big and q['r2']<S['fl2'] and w>6:fl=max(fl,2)
    if S.get('tall') and q['main'] and w>5.5:fl=max(fl,S['tall'](q['r']))
    h1=S['h']+(.4 if sh or role=='ware' else 0)-(.35 if role=='wing' else 0);h2=2.6;Hh=h1+(fl-1)*h2;L=S.get('lift',0)
    if role=='wing' and fl>1:Hh=h1;fl=1
    # 墙脚、墙
    if L:
        for a in range(int(w/2.2)+1):
            for b in(-1,0,1):u=-hw+.15+(w-.3)*a/int(w/2.2) if int(w/2.2) else 0;f.box(S['base'],u-.16,b*(hd-.16)-.16,-2,u+.16,b*(hd-.16)+.16,0)
        f.box('wood',-hw-.05,-hd-.05,-.16,hw+.05,hd+.05,.02)
    else:f.box(S['base'],-hw-.07,-hd-.07,-4,hw+.07,hd+.07,S['plinth'])
    up=S.get('upper');zb=S['plinth'] if not L else 0
    if up and fl>1:f.box(wm,-hw,-hd,zb,hw,hd,h1);o=S.get('jet',0);f.box(up,-hw-o,-hd-o,h1,hw+o,hd+o,Hh);gm=up
    elif up:f.box(wm,-hw,-hd,zb,hw,hd,Hh);gm=up
    else:f.box(wm,-hw,-hd,zb,hw,hd,Hh);gm=S.get('gable',wm)
    if S.get('loft') and q['main'] and not sh and w>5:   # 晾茶的矮阁楼：木条一格一格
        z0=Hh;Hh+=.95;f.box('dark',-hw+.12,-hd+.12,z0,hw-.12,hd-.12,Hh);f.box('woodd',-hw-.04,-hd-.04,z0-.08,hw+.04,hd+.04,z0+.06);f.box('woodd',-hw-.04,-hd-.04,Hh-.12,hw+.04,hd+.04,Hh)
        if det:
            for s,l in(('f',hw),('b',hw),('l',hd),('r',hd)):
                P=face_(f,s,hw,hd);n=int(2*l/(.2 if near else .45))
                for i in range(n+1):t=-l+2*l*i/n;B(f,P,'wood',t-.045,-.06,z0,t+.045,.0,Hh)
    if S.get('band') :f.box(S['band'],-hw-.02,-hd-.02,h1-.1,hw+.02,hd+.02,h1+.08) if fl>1 else None
    if S.get('corner'):
        for a in(-1,1):
            for b in(-1,1):box(f,S['corner'],a*(hw+.03),b*(hd+.03),zb,a*(hw-.16),b*(hd-.16),Hh)
    if S.get('frame') and det:   # 露在外面的木架
        m=S['frame']
        for sd,l in(('f',hw),('b',hw),('l',hd),('r',hd)):
            P=face_(f,sd,hw,hd);n=max(2,round(2*l/1.6))
            for i in range(n+1):t=-l+2*l*i/n;B(f,P,m,t-.08,-.01,zb,t+.08,.035,Hh)
            for zz in[zb+.08,Hh-.1]+[h1+j*h2 for j in range(fl-1)]:B(f,P,m,-l,-.01,zz-.09,l,.045,zz+.09)
    shape=S['shape'] if role!='ware' or not S.get('wareshape') else S['wareshape'];wa=S.get('warewall')
    if role=='ware' and wa:f.box(wa,-hw-.04,-hd-.04,zb,hw+.04,hd+.04,Hh);gm=wa
    rz=roof(f,S,rm,w+(2*S.get('jet',0) if up and fl>1 else 0),d+(2*S.get('jet',0) if up and fl>1 else 0),Hh,ru if not S.get('front') or not q['main'] else False,shape,gm)
    if det and shape in('gable','half','gambrel') and role!='ware' and not S.get('loft'):   # 山墙上的阁楼窗
        rr=ru if not S.get('front') or not q['main'] else False
        if rz-Hh>1.75:
            for sd in(('l','r') if rr else ('f','b')):window(f,face_(f,sd,hw+(S.get('jet',0) if up and fl>1 else 0),hd+(S.get('jet',0) if up and fl>1 else 0)),0,Hh+.35,.7,min(.9,(rz-Hh)*.36),S,near)
    if S.get('sod') and near and shape=='gable':sod(f,S,w,d,Hh,S['pitch'],ru,R)
    if S.get('para') and shape=='gable' and role!='ware':   # 山墙高出屋顶
        A,Bb=(hd,hw) if ru else (hw,hd);RR=(lambda s,l,z:(l,s,z)) if ru else (lambda s,l,z:(s,l,z));k=2*S['pitch']
        for y in(-1,1):
            for e in(-1,1):
                a=[RR(e*(A+.12),y*(Bb-.12),Hh-.1),RR(e*(A+.12),y*(Bb+.16),Hh-.1),RR(0,y*(Bb+.16),Hh+A*k),RR(0,y*(Bb-.12),Hh+A*k)];t=[(x_,y_,z_+S['para']) for x_,y_,z_ in a];f.quad(S['cope'],t);f.quad(S['cope'],t[::-1])
                for i in range(4):j=(i+1)%4;Q=[a[i],a[j],t[j],t[i]];f.quad(gm,Q);f.quad(gm,Q[::-1])
    if S.get('stones') and det and shape=='gable':   # 屋檐上压石头
        A,Bb=(hd,hw) if ru else (hw,hd);k=2*S['pitch']
        for e in(-1,1):
            for i in range(int(Bb*2/.9)):
                s=e*(A+S['eave']*.4)*R.choice([1,1,.55]);l=-Bb+.5+i*.9+R.uniform(-.2,.2);zz=Hh+(A-abs(s))*k+S['th']+.05;f.ball('peb',(l,s,zz) if ru else (s,l,zz),R.uniform(.12,.2),.65,7)
    if S['chim'] and q['r']<S['chimp'] and q['main'] and shape!='flat':
        u=(hw-.55)*(1 if q['r2']<.5 else -1) if ru else (hw*.4);v=0 if ru else -hd+.8;f.box(S['chim'],u-.36,v-.36,-1,u+.36,v+.36,rz+.7);f.box(S['base'],u-.43,v-.43,rz+.7,u+.43,v+.43,rz+.82);f.cyl('pot',(u,v,rz+.8),(u,v,rz+1.12),.13,9,.11)
    if not det:return
    # 门窗
    if S.get('steps') and q['main'] and role=='home':   # 高石基，门前石阶
        pass
    if role!='ware' and max(w,d)>11.5 and S.get('hoist') and q['main'] and not sh:role='ware'   # 船坞
    ww,wh=S['win'];P=face_(f,'f',hw,hd);dt=(-1 if q['r']<.5 else 1)*w*S.get('doorat',.16);dm=pk('door',q['r2']*.77+.1);Sg=dict(S)
    if role=='ware':
        for sd,l in(('f',w),('b',w),('l',d),('r',d)):
            P_=face_(f,sd,hw+.04,hd+.04);dw=min(l*.45,4)
            if l>5:B(f,P_,S['trim'],-dw/2-.15,0,0,dw/2+.15,.08,3);B(f,P_,dm,-dw/2,.03,0,dw/2,.12,2.85);B(f,P_,'woodd',-.03,.1,0,.03,.15,2.85)
    elif q['main']:
        if sh:
            sw=w*.5;t0=-hw+.5;t1=t0+sw;B(f,P,dm,t0-.12,0,.25,t1+.12,.09,2.65);n=max(2,int(sw/1.1))
            for i in range(n):a=t0+sw*i/n+.05;b=t0+sw*(i+1)/n-.05;B(f,P,'glass',a,.05,.85,b,.11,2.5)
            door(f,P,min(hw-.8,t1+.95),S,dm);cl=S.get('awn')
            if cl and near:
                n=8
                for i in range(n):a=t0+sw*i/n;b=t0+sw*(i+1)/n;Q=[(a,hd+.08,2.75),(b,hd+.08,2.75),(b,hd+1.3,2.3),(a,hd+1.3,2.3)];f.quad(cl,Q);f.quad(cl,Q[::-1])
            if near:
                for i in range(3):E['crate'](f,t0+.6+i*.9,hd+.75,0,.95,R.choice(['org','lem','leaf1','pot']))
        else:
            door(f,P,dt,S,dm)
            if rs:
                n=int(rs/.17)
                for i in range(n):f.box(S['base'],dt-.8,hd+.5+i*.28,-rs-.6,dt+.8,hd+.8+i*.28,-.17*(i+1)+.02)
            for t in([-w*.3,w*.3] if w<8 else [-w*.38,-w*.16,w*.16,w*.38]):
                if abs(t-dt)>1.15 and abs(t)<hw-.55:window(f,P,t,.95,ww,wh,Sg,near)
            if near and R.random()<.6:E['pot'](*f(dt+R.choice([-1,1])*1.0,hd+.4,0),R.uniform(.7,1),R.choice(['geo','lem','hyd']))
            if near and R.random()<.3:f.box('wood',-dt*1.6-.8,hd+.3,.38,-dt*1.6+.8,hd+.7,.45);[f.box('woodd',-dt*1.6+a-.05,hd+.35,0,-dt*1.6+a+.05,hd+.65,.38) for a in(-.6,.6)]
    elif w>2.6:window(f,P,0,.95,ww,wh,Sg,near)
    jt=S.get('jet',0) if up else 0
    for i in range(1,fl):
        Pu=face_(f,'f',hw+jt,hd+jt);Pb=face_(f,'b',hw+jt,hd+jt);n=max(1,round(w/3))
        for j in range(n):
            t=(j-(n-1)/2)*w/n;window(f,Pu,t,h1+(i-1)*h2+.75,ww,wh,Sg,near);window(f,Pb,t,h1+(i-1)*h2+.75,ww,wh,Sg,False)
        if S.get('balc') and q['main'] and i==1:
            for t in(-w*.36,w*.36):f.cyl('woodd',(t,hd+1.25,-.5),(t,hd+1.25,h1-.05),.08,6)
            f.box('wood',-w*.42,hd,h1-.1,w*.42,hd+1.35,h1+.02);f.box('woodd',-w*.42,hd+1.28,h1+.9,w*.42,hd+1.35,h1+.98)
            for k in range(int(w*.84/.22)+1):u=-w*.42+k*.22;f.box('woodd',u-.025,hd+1.29,h1,u+.025,hd+1.34,h1+.92)
    for s,l in(('b',w),('l',d),('r',d)) if role!='ware' else ():
        P=face_(f,s,hw,hd);n=1 if l<8 else 2
        if l>3.2:[window(f,P,(j-(n-1)/2)*l/n,1,ww*.9,wh*.95,Sg,False) for j in range(n)]
    if S.get('ver') and q['main'] and not role=='ware':   # 前面一条深的门廊
        o=S['ver'];zt=S['h']-.25;f.box('wood',-hw,hd,-.14,hw,hd+o,.02);n=max(2,int(w/2.6))
        for a in range(n+1):u=-hw+.12+(w-.24)*a/n;f.box(S['trim'],u-.07,hd+o-.17,0,u+.07,hd+o-.03,zt-.25);f.box(S['base'],u-.14,hd+o-.24,-2,u+.14,hd+o+.04,-.14)
        Q=[(-hw-.2,hd-.02,zt+.32),(hw+.2,hd-.02,zt+.32),(hw+.2,hd+o+.3,zt-.22),(-hw-.2,hd+o+.3,zt-.22)];f.quad(rm,Q[::-1]);f.quad('wood',[(a,b,c-.07) for a,b,c in Q]);f.box(S['trim'],-hw-.2,hd+o+.26,zt-.34,hw+.2,hd+o+.32,zt-.2);f.box('wood',dt-.7,hd+o,-.9,dt+.7,hd+o+.35,-.2)
        if near:
            for a in range(int(w/.35)):
                u=-hw+.2+a*.35
                if abs(u-dt)>.8:f.box(S['trim'],u-.02,hd+o-.12,0,u+.02,hd+o-.08,.8)
            for e in(-1,1):
                a,b=(-hw,dt-.75) if e<0 else (dt+.75,hw);f.box(S['trim'],a,hd+o-.14,.78,b,hd+o-.06,.86)
    if S.get('stair') and q['main'] and not sh and w>6 and q['r']<.75:   # 外楼梯上屋顶
        n=int(Hh/.24);e=1 if dt<0 else -1
        for i in range(n):box(f,wm,e*(hw),-hd*.7+i*.27,-.5,e*(hw+.95),-hd*.7+i*.27+.29,(i+1)*Hh/n)
    if S.get('shade') and q['main'] and q['r2']<.45 and w>6:   # 屋顶上的凉棚
        a,b=-hw*.6,hw*.1
        for u in(a,b):
            for v in(-hd*.6,hd*.35):f.cyl('woodd',(u,v,Hh),(u,v,Hh+2.3),.06,6)
        for i in range(16):v=-hd*.7+i*(hd*1.15)/15;f.box('wood',a-.3,v-.04,Hh+2.3,b+.3,v+.05,Hh+2.36)
    if S.get('perg') and q['main'] and q['r']<.5 and not sh:   # 门前的葡萄架
        zt=2.5
        for u in(dt-1.9,dt+1.9):f.cyl('woodd',(u,hd+2.3,-.5),(u,hd+2.3,zt),.08,6)
        for v in(.2,1.2,2.3):f.cyl('woodd',(dt-2.2,hd+v,zt),(dt+2.2,hd+v,zt+.02),.05,6)
        for i in range(8):u=dt-2+i*.57;f.cyl('wood',(u,hd,zt+.08),(u,hd+2.6,zt+.08),.035,5)
        if near:
            for _ in range(70):f.ball(R.choice(['leaf1','leaf2']),(dt+R.uniform(-2.1,2.1),hd+R.uniform(.1,2.5),zt+R.uniform(.05,.25)),R.uniform(.12,.24),.5,6)
    if S.get('hoist') and q['main'] and fl>1 and not ru and shape=='gable':f.box('woodd',-.08,hd,rz-1.1,.08,hd+1.0,rz-.95);f.cyl('rope',(0,hd+.85,rz-1.1),(0,hd+.85,rz-2.4),.02,5);f.box('woodd',-.5,hd,h1+.7+(fl-2)*h2,.5,hd+.09,h1+2.5+(fl-2)*h2)
