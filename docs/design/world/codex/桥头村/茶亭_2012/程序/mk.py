# 桥头村茶亭 2012：画设计图的那套程序（工具/、村子/），加上新的两扇窗、照里面的图隔开门厅，出成一份数据
import re,sys,os
Q=open('/茶亭/qt.py').read();X=open('/茶亭/qt_x.py').read()
head=Q[:Q.index("exec(open('/茶亭/vkit.py')")]
_W=lambda f,c,a,b,w,h,l,**k:dict(面=f,中=c,墙在=a,底=b,宽=w,高=h,形='方',层=l,式='',**k)
# 照新的里面开窗：E 只有一楼和阁楼两扇；W、N 跟着厨房、睡房、洗澡间；烟囱在二楼壁炉上面
NEWW=[_W('E',4.8,5.4,.95,1.0,1.15,1),_W('W',7.7,-5.4,.95,.85,1.15,1),_W('W',7.7,-5.4,.75,.85,1.15,2),
 _W('N',-3.6,9.6,1.05,.85,1.15,1),_W('N',1.9,9.6,1.35,.5,.75,1),_W('N',-3.6,9.6,.75,.85,1.15,2),_W('N',.115,9.6,1.15,.6,.75,2),_W('N',1.86,9.6,1.15,.6,.75,2)]
DROP=lambda w:(w['面']=='E' and w['中']==8.0) or (w['面'] in'EW' and w['中']==4.8 and w['层']==2) or (w['面']=='N' and not(w['中']==3.6 and w['层']==2))
head=head.replace("    E['招牌']","    E['窗']=[w for w in E['窗'] if not DROP(w)]+NEWW;E['烟囱']=[dict(E['烟囱'][0],u=1.86,v=5.70,顶=10.75)]\n    E['招牌']")
exec(head)
_v=open('/茶亭/vkit.py').read()
_v=_v.replace("exec(_t)","_r('if not vis:','if False:');exec(_t)",1)
assert 'box((w+.10,.46,.06),(c,-.06,b+.0),axis=0,col=lin(\'b08d64\'),bev=.014,kind=1.1)' in _v;_v=_v.replace(';box((w+.10,.46,.06),(c,-.06,b+.0),axis=0,col=lin(\'b08d64\'),bev=.014,kind=1.1)','')   # 窗台板另外做，见下面
_v=_v.replace('exec(_d[i:j]+_d[k:])','exec(_d[k:])');exec(_v)
def _tpl(w=.185,L=.36,t=.014,n=5):
    P=[];F=[]
    for y,q in((0,1),(.315,1),(.36,.62)):
        for i in range(n):u=i/(n-1)*2-1;P.append((u*w/2*q,-y,.010*(1-u*u)+t))
    F=[(k*n+i,(k+1)*n+i,(k+1)*n+i+1,k*n+i+1) for k in range(2) for i in range(n-1)];b=len(P);P+=[(p[0],p[1],p[2]-t) for p in P[2*n:3*n]]+[(p[0],p[1],p[2]-t) for p in P[n:2*n]]
    F+=[(2*n+i,b+i,b+i+1,2*n+i+1) for i in range(n-1)]+[(n,b+n,b,2*n),(3*n-1,b+n-1,b+2*n-1,2*n-1)];return np.array(P),np.array(F)
TILE=_tpl();TP,TF=TILE                       # 瓦的样子一样，面少一半多
_sh=sheet_
def sheet_(fn,nu,nv,*a,**k):return _sh(fn,min(nu,16),min(nv,8),*a,**k)
_keep=set(o.name for o in sc.collection.objects)
T_={};T_[2012]=house(2012,{},1);tf=T_[2012];b=HS[2012]
_hn=set(o.name for o in sc.collection.objects if o.name not in _keep)
LMP=[(-3.6,1.3,2.1),(-1.4,2.4,2.1),(.8,1.3,2.1),(3.87,3.4,2.1),(-2.4,4.9,2.1)]
Y0=.20;H0=3.05
def room(x0,x1,y0,y1,wc,fl,holes):
    """一间房：holes 里每面墙的洞 [(沿墙中心,底,宽,高)]；离灯近的地方亮"""
    lp=np.array(LMP);wc=np.array(lin(wc));fl=np.array(lin(fl));P=[];F=[];C=[]
    def face(o,u,v,U,Vv,c,hs=()):
        o,u,v=map(np.array,(o,u,v));bu=set(np.linspace(0,U,max(3,int(U/.45)))) ;bv=set(np.linspace(0,Vv,8))
        for a,b_,w,h in hs:bu|={a-w/2,a+w/2};bv|={b_,b_+h}
        bu=sorted(q for q in bu if 0<=q<=U);bv=sorted(q for q in bv if 0<=q<=Vv)
        for i in range(len(bu)-1):
            for j in range(len(bv)-1):
                m,n=(bu[i]+bu[i+1])/2,(bv[j]+bv[j+1])/2
                if bu[i+1]-bu[i]<1e-4 or bv[j+1]-bv[j]<1e-4 or any(a-w/2<m<a+w/2 and b_<n<b_+h for a,b_,w,h in hs):continue
                k=len(P)
                for s,t in((bu[i],bv[j]),(bu[i+1],bv[j]),(bu[i+1],bv[j+1]),(bu[i],bv[j+1])):P.append(o+u*s+v*t)
                F.append((k,k+1,k+2,k+3));dd=np.linalg.norm(lp-(o+u*m+v*n),axis=1);C.append(c*(.42+.80*np.exp(-(dd/1.5)**2).max()))
    W=x1-x0;D=y1-y0
    face((x0,y1,0),(1,0,0),(0,0,1),W,H0,wc,holes.get('N',()))           # 里面那面，朝街
    face((x1,y0,0),(-1,0,0),(0,0,1),W,H0,wc,[(x1-a,b_,w,h) for a,b_,w,h in holes.get('S',())])
    face((x0,y0,0),(0,1,0),(0,0,1),D,H0,wc,[(a-y0,b_,w,h) for a,b_,w,h in holes.get('W',())])
    face((x1,y1,0),(0,-1,0),(0,0,1),D,H0,wc,[(y1-a,b_,w,h) for a,b_,w,h in holes.get('E',())])
    face((x0,y0,0),(1,0,0),(0,1,0),W,D,fl);face((x0,y1,H0),(1,0,0),(0,-1,0),W,D,wc*.8)
    tris('win_room',P,F,C,'gl_room',parent=tf)
clearrooms(tf,-5.45,5.45,.05,6.3,3.1)
DR=[(5.51,0,.95,2.15)]
room(-5.0,2.62,Y0,6.06,'ead9b6','a98459',{'S':[(-3.35,.80,3.2,1.95),(.55,.80,3.2,1.95)],'E':DR,'W':[(1.6,.95,.85,1.15),(4.8,.95,.85,1.15)]})
room(2.74,5.0,Y0,6.24,'e6dcc6','a98459',{'S':[(4.16,0,1.0,2.15)],'W':DR,'E':[(4.8,.95,1.0,1.15)]})
for s in(-1,1):box((.16,.05,2.15),(2.68,5.51+s*.495,1.075),axis=2,col=WD1,bev=.008)   # 里面那道门洞的木边
box((.16,1.04,.06),(2.68,5.51,2.17),axis=1,col=WD1,bev=.008)
box((1.0,.22,.06),(4.16,.10,-.031),axis=0,col=lin('c9bb9a'),bev=.004,kind=.2);box((.16,.95,.05),(2.68,5.51,-.026),axis=1,col=WD1,bev=.004)   # 两道门槛，跟地面平
for x,y,z in LMP:pend(x,y,z,lin('f4e3b8'))
t=X[X.index('# 茶亭里面'):X.index('# 茶亭旁边的空地')]
t=t.replace(t[t.index('LMP='):t.index('for z in(.95,1.35,1.75):\n    box((4.6')],'')
S=lambda a,b_:globals().__setitem__('t',t.replace(a,b_)) if a in t else sys.exit('没有 '+a)
S('(-2.4,4.42,z)','(-2.4,5.89,z)');S('(-4.55+.27*k,4.42,z+.02)','(-4.55+.27*k,5.89,z+.02)')     # 架子靠后墙
S('(1.6,3.9,.40)','(.75,4.10,.40)');S('(1.6,3.88,.83)','(.75,4.08,.83)')                        # 石炉台让出去门厅的路
S("kettle(.9,3.8,.87,1.25);kettle(1.9,3.85,.87,1.);kettle(2.55,3.75,.87,.85,'6f7f78')","kettle(.05,4.0,.87,1.25);kettle(1.05,4.05,.87,1.);kettle(1.7,3.95,.87,.85,'6f7f78')")
S('(-4.82,2.4,z)','(-4.82,3.05,z)');S('box((.26,3.2,.04)','box((.26,2.1,.04)');S('for k in range(12):lathe((-4.80,.95+.26*k','for k in range(7):lathe((-4.80,2.25+.27*k') # 左墙架子让开两扇窗
# 门厅：长凳、矮柜，照里面的数字
S("part('tea',tf);bulbs(tf)","box((.35,1.4,.05),(4.82,4.4,.43),axis=1,col=WD1,bev=.01)\nfor v in(3.8,5.0):box((.30,.06,.41),(4.82,v,.205),axis=2,col=WD2,bev=.008)\nbox((.42,1.1,.80),(2.96,2.15,.42),axis=1,col=WD1,bev=.01);box((.46,1.16,.04),(2.97,2.15,.84),axis=1,col=WD2,bev=.008)\npart('tea',tf);bulbs(tf)")
# 外面的东西分开：高凳、花盆，高度由 ground 给
import json as _j
GR=_j.load(open('/茶亭/front.json'))
STX=(-3.90,-2.80,0.0,1.10);SY=-.57      # 四张高凳：每扇店窗两张，对着窗的中间
def counter(c,b=.80,w=3.2,out=.42):
    """窗台板：伸出来 42 厘米，下面三个木托架"""
    q=np.array(lin('b08d64'));box((w+.14,.17+out,.07),(c,(.17-out)/2,b-.005),axis=0,col=q,bev=.016,kind=1.1);box((w+.02,.035,.075),(c,-out+.075,b-.075),axis=0,col=q*.90,bev=.008,kind=1.1)
    for u in(-1.28,0.,1.28):
        x=c+u;d=q*.78;box((.065,.06,.42),(x,-.062,b-.25),axis=2,col=d,bev=.008,kind=1.1);box((.065,.30,.06),(x,-.185,b-.07),axis=1,col=d,bev=.008,kind=1.1);box((.055,.40,.055),(x,-.205,b-.265),rot=M.Rotation(-.90,3,'X'),axis=1,col=d,bev=.008,kind=1.1)
def stool(x,y,z):
    """高凳：坐面直径 37 厘米、离地 84 厘米，比台面低 30 厘米；四条腿几乎直，一圈踩脚横杆"""
    q=np.array(lin('a98058'));H_=.84;lathe((x,y,z+H_-.05),[(.01,0),(.165,0),(.181,.010),(.187,.028),(.180,.044),(.150,.050),(.09,.046),(.0008,.044)],q,1.1,28)
    lathe((x,y,z+H_-.10),[(.01,0),(.132,0),(.136,.008),(.136,.05),(.01,.05)],q*.80,1.1,24)
    L=[pi/4+k*pi/2 for k in range(4)];p=lambda a,r,h:(x+r*math.cos(a),y+r*math.sin(a),z+h);R=lambda h:.172-.052*h/H_
    for a in L:tube([p(a,R(H_-.07),H_-.07),p(a,R(.4),.4),p(a,R(.0),.0)],.0235,q*.84,1.1,10)
    for k in range(4):
        h=.36 if k%2 else .40;a,b_=L[k],L[(k+1)%4];tube([p(a,R(h),h),p(b_,R(h),h)],.0165,q*.80,1.1,8)
t=t.replace(t[t.index('def stool(x,y,z):'):t.index('for x in(-4.3,-3.3')],'')
S("for x in(-4.3,-3.3,-2.35,-.4,.55,1.4):stool(x,-.62,gz_(x,-.62))","for x in STX:stool(x,SY,float(np.interp(x,[-5.4,-4.,0.,4.1],[-.30,-.31,-.35,-.38]))+.018)")
S("for u in(-.9,.05,.8):","for u in(-.47,.63):");S("lathe((x,-.10,.835)","lathe((x,-.25,.835)");S("lathe((x,-.10,.83)","lathe((x,-.25,.83)");S("kettle(c+.42,-.06,.83,.55,'7f9a92')","kettle(c+.06,-.13,.83,.55,'7f9a92')")
S("part('tea',tf);bulbs(tf)","part('tea',tf);bulbs(tf)\nfor c in(-3.35,.55):counter(c)\npart('cntr',tf)")
t=t.replace(',tf,f,380)',',tf,f,190)').replace('gz_(x,-.4)',"GR['pot'][str(x)]")
S("for x,s,f in((5.02,1.25,lin('e8b8b0')),(3.05,1.0,None))","part('stool',tf)\nfor x,s,f in((5.30,1.2,lin('e8b8b0')),(2.98,1.0,None))")
exec(t)
exec(open('/茶亭/front.py').read())
_mk={'house':[o for o in sc.collection.objects if o.name in _hn],'tea':[o for o in sc.collection.objects if o.name not in _keep and o.name not in _hn]}
exec(open('/茶亭/exp2.py').read())
