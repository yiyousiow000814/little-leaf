# 桥头村 2012 楼上：茶亭一家人住的地方。房子坐标 u v，z 从二楼地板量（海拔加 3.2）
import shell as SHM
SHM.H=2.48
from shell import *
import things3,things4,things5
from things3 import *
from things4 import *
from things5 import *
from things6 import *
from things9 import *
import kit2 as _K,woods
DOLL=int(os.environ.get('DOLL','0'));GAME=int(os.environ.get('GAME','0'));H=2.48;HC=1.50 if DOLL else H+.05      # DOLL：墙切到 1.5 米，从上面看
HTOP=2.55;HBOT=-3.3;SHADE=((-5.4,.02),(5.4,.02),(5.4,9.58),(-5.4,9.58));AZ=-58
for d in(ROOMS,NAME,WIN,DOOR,SIDE,SHM.DEEP,CUT,CEIL):d.clear()
RID='T9';ROOMS[RID]=(-5.,.4,5.,9.2);NAME[RID]='二楼'
WIN.update(C1=('S',-4.05,.75,.85,1.09,1),C2=('S',0,.75,.85,1.09,1),C3=('S',4.05,.75,.85,1.09,1),C4=('W',1.6,.75,1.53,1.15,2),C5=('W',7.7,.75,.85,1.15,1),C6=('N',-3.6,.75,.85,1.15,1),C7=('N',.115,1.15,.6,.75,1),C8=('N',1.86,1.15,.6,.75,1),C9=('N',3.6,.75,.85,1.15,1))
SIDE.update(S=(0,1),N=(9.6,-1),W=(-5.4,1),E=(5.4,-1))
DHT=2.05
# 门：墙方向, 两个墙面, 中, 宽, 高
DR=dict(M1=('v',-.02,.10,6.60,.76),M2=('v',.98,1.10,6.60,.76),M3=('u',6.06,6.18,-1.70,.84),M4=('v',-.87,-.75,7.68,.76),M5=('v',2.62,2.74,3.38,.84))
# 每一面墙：平面轴, 位置, 从, 到, 屋里在 + 还是 - 那边
WALLS=[('y',.4,-5,2.62,1),('x',-5,.4,5.0,1),('y',5.0,-5,-.90,-1),('x',-.90,5.0,6.06,1),('y',6.06,-.90,.10,-1),('x',.10,6.06,7.0,1),('y',7.0,.10,.98,-1),('x',.98,6.06,7.0,-1),('y',6.06,.98,2.74,-1),('x',2.62,.4,4.02,-1),('y',4.02,2.62,5,1),('x',5,4.02,9.2,-1),
 ('x',2.74,6.06,9.2,1),('y',9.2,2.74,5,-1),                                                         # 楼梯
 ('y',6.18,-5,-.02,1),('x',-5,6.18,9.2,1),('y',9.2,-5,-.87,-1),('x',-.87,7.0,9.2,-1),('y',7.0,-.87,-.02,-1),('x',-.02,6.18,7.0,-1),   # 爸妈的房间
 ('x',-.75,7.12,9.2,1),('y',7.12,-.75,.98,1),('x',.98,7.12,9.2,-1),('y',9.2,-.75,.98,-1),                  # 爸妈的洗澡间
 ('x',1.10,6.18,9.2,1),('y',6.18,1.10,2.62,1),('x',2.62,6.18,9.2,-1),('y',9.2,1.10,2.62,-1),               # 孩子的洗澡间
 ('y',5.1,-5,-1.02,1),('x',-5,5.1,6.06,1),('y',6.06,-5,-1.02,-1),('x',-1.02,5.1,6.06,-1),                  # 衣帽间
 ('x',2.74,.4,3.9,1),('y',.4,2.74,5,1),('x',5,.4,3.9,-1),('y',3.9,2.74,5,-1)]                              # 孩子的房间
BATH=(20,21,22,23,24,25,26,27);STAIR=(11,12,13)
def hol(i):
    ax,a,p,q,sg=WALLS[i];L=[]
    for k,(f,c,z,w,h,b) in WIN.items():
        if (f in'SN')==(ax=='y') and abs(a-SIDE[f][0])<.45 and p<c<q and SIDE[f][1]==sg:L.append((k,c-w/2,c+w/2,z,z+h))
    for k,(d,f0,f1,c,w) in DR.items():
        if (d=='u')==(ax=='y') and min(abs(a-f0),abs(a-f1))<.01 and p<c<q:L.append((k,c-w/2,c+w/2,0,DHT))
    return L
def wf(i):
    ax,a,p,q,sg=WALLS[i];f=AX[ax];HL=hol(i);z_=(-.20 if GAME else -3.2) if i in STAIR else 0;T=HC
    us=sorted({p-.012,q+.012}|{round(v,4) for k,u0,u1,z0,z1 in HL for v in((u0-.06,u1+.06) if k[0]=='C' else(u0,u1))});zs=sorted({z_,0,T}|{min(T,round(v,4)) for k,u0,u1,z0,z1 in HL for v in((z0-.002,z1+.05) if k[0]=='C' else(z1,))})
    V={};P=[];F=[]
    def v(u,z,d=0):
        k=(round(u,4),round(z,4),round(d,4))
        if k not in V:V[k]=len(P);P.append(f((u,z),a-sg*d))
        return V[k]
    inh=lambda u,z:any((u0-(.06 if k[0]=='C' else 0)<u<u1+(.06 if k[0]=='C' else 0)) and (z0-.01<z<z1+(.05 if k[0]=='C' else 0)) for k,u0,u1,z0,z1 in HL)
    for m in range(len(us)-1):
        for j in range(len(zs)-1):
            if zs[j+1]-zs[j]>1e-4 and not inh((us[m]+us[m+1])/2,(zs[j]+zs[j+1])/2):
                if i==11 and zs[j+1]<=0 :F.append((v(max(us[m],6.3) if us[m]<6.3<us[m+1] else us[m],zs[j]),v(us[m+1],zs[j]),v(us[m+1],zs[j+1]),v(max(us[m],6.3) if us[m]<6.3<us[m+1] else us[m],zs[j+1]))) if us[m+1]>6.3 else None
                else:F.append((v(us[m],zs[j]),v(us[m+1],zs[j]),v(us[m+1],zs[j+1]),v(us[m],zs[j+1])))
    for k,u0,u1,z0,z1 in HL:
        if k[0]!='C':continue
        t1,t2=min(z1+.05,T),min(z1,T);O=[(u0-.06,z0-.002),(u1+.06,z0-.002),(u1+.06,t1),(u0-.06,t1)];I=[(u0,z0-.002),(u1,z0-.002),(u1,t2),(u0,t2)];D=.232
        for m in range(4):
            j=(m+1)%4
            if m==2 and DOLL:continue
            F.append((v(*O[m]),v(*O[j]),v(*I[j],D),v(*I[m],D)))
    obj(P,F,'plaster',bev=.018,seg=4 if not DOLL else 2,var=0,edge=.4,name='w')
for i in range(len(WALLS)):FN[f'墙_{i}']=lambda i=i:wf(i)
@item
def 墙头():     # 只在从上面看的时候有：墙切开的那一面
    U=[(-5.4,0,5.4,.4),(-5.4,9.2,5.4,9.6),(-5.4,.4,-5,9.2),(5,.4,5.4,9.2),(-5,5.0,-.90,5.1),(-1.02,5.1,-.90,6.06),(-5,6.06,.10,6.18),(-.02,6.18,.10,7.0),(-.87,7.0,.98,7.12),(-.87,7.12,-.75,9.2),(.98,6.06,1.10,9.2),(1.10,6.06,2.74,6.18),(2.62,6.18,2.74,9.2),(2.62,.4,2.74,4.02),(2.74,3.9,5,4.02)]
    cut=[]
    for k,(f,c,z,w,h,b) in WIN.items():cut.append({'S':(c-w/2,0,c+w/2,.4),'N':(c-w/2,9.2,c+w/2,9.6),'W':(-5.4,c-w/2,-5,c+w/2),'E':(5,c-w/2,5.4,c+w/2)}[f])
    for k,(d,f0,f1,c,w) in DR.items():cut.append((f0-.01,c-w/2,f1+.01,c+w/2) if d=='v' else (c-w/2,f0-.01,c+w/2,f1+.01))
    for x0,y0,x1,y1 in U:
        xs=sorted({x0,x1}|{min(max(v,x0),x1) for q in cut for v in(q[0],q[2])});ys=sorted({y0,y1}|{min(max(v,y0),y1) for q in cut for v in(q[1],q[3])})
        for a,b in zip(xs,xs[1:]):
            for c,e in zip(ys,ys[1:]):
                if not any(q[0]-.001<(a+b)/2<q[2]+.001 and q[1]-.001<(c+e)/2<q[3]+.001 for q in cut):obj([(a,c,HC),(b,c,HC),(b,e,HC),(a,e,HC)],[(0,1,2,3)],'mortar',var=0,fix=False,tint='#a08c78')
    for f,x0,y0,x1,y1 in(('S',-5.4,0,5.4,.385),('N',-5.4,9.215,5.4,9.6),('W',-5.4,.38,-5.015,9.22),('E',5.015,.38,5.4,9.22)):
        h=f in'SN';p,q=(x0,x1) if h else (y0,y1);C=sorted((c-w/2,c+w/2) for k,(g,c,z,w,hh,b) in WIN.items() if g==f);cur=p
        for a,b in C+[(q,q)]:
            for u,v,t in((cur,a,HC-.004),(a,b,.74)):
                if v-u>.01:box(*((u,y0) if h else (x0,u)),-.30,*((v,y1) if h else (x1,v)),t,'plaster',0,var=0,tint='#e6d9bd')
            cur=b
FLR=[(-5.1,.3,5.0,6.3),(-5.1,6.3,-.81,9.2),(-.81,6.3,1.04,7.06)]
@item
def 地_木板(w=.29):       # 一整层同一种宽木板，顺着客厅长的方向
    box(-5.1,.3,-.06,5.,6.3,-.0045,'oaktop',.001,tint='#b8a89c',var=0);box(-5.1,6.3,-.06,1.04,9.2,-.0045,'oaktop',.001,tint='#b8a89c',var=0)
    for X0,Y0,X1,Y1 in FLR:
        n=round((Y1-Y0)/w)
        for j in range(n):
            p,q=Y0+(Y1-Y0)*j/n+.0010,Y0+(Y1-Y0)*(j+1)/n-.0010;a=X0-R.uniform(0,2.2)
            while a<X1:
                e=a+R.uniform(2.8,3.8);u,v=max(a,X0)+.0006,min(e,X1)-.0006;a=e
                if v-u<.03:continue
                box(u,p,-.02,v,q,R.uniform(-.0005,.0005),'oaktop',.002,seg=1 if GAME else 2,grain=0,tint=R.choice(['#e6ddd6','#e4dad2','#e8dfd8','#e3dad4']),var=.025,edge=.3)
@item
def 搁板(l=.9):
    box(-l/2,-.16,-.024,l/2,0,0,'oaktop',.006,grain=0,seg=3)
    for s in(-1,1):
        x=s*(l/2-.13);prism([(0,-.024),(-.13,-.024),(-.125,-.045),(-.085,-.060),(-.055,-.10),(-.035,-.15),(-.030,-.17),(0,-.17)],'y' if 0 else 'x',x-.011,x+.011,'oak',.004,grain=2)
def tile(x0,y0,x1,y1,c,t=.28):
    obj([(x0,y0,.0026),(x1,y0,.0026),(x1,y1,.0026),(x0,y1,.0026)],[(0,1,2,3)],'mortar',var=0,fix=False,tint='#fff6ea');n=round((x1-x0)/t);k=round((y1-y0)/t)
    for i in range(n):
        for j in range(k):a,b,c_,d=x0+(x1-x0)*i/n,y0+(y1-y0)*j/k,x0+(x1-x0)*(i+1)/n,y0+(y1-y0)*(j+1)/k;g=.003;prism(rr(a+g,b+g,c_-g,d-g,.005,3),'z',-.02,.0055,'white',.003,seg=1 if GAME else 2,tint=R.choice(c),var=.02,edge=.3)
@item
def 地_爸妈洗澡间():tile(-.81,7.12,.98,9.2,['#dfe5d8','#dde3d5','#e2e7db'])
@item
def 地_孩子洗澡间():tile(1.04,6.18,2.62,9.2,['#dce4e6','#d9e2e4','#dfe7e8'])
@item
def 顶():
    n=round(8.8/.162);w=8.8/n
    for i in range(n):box(-5,.4+i*w+.001,H,5,.4+(i+1)*w-.001,H+.02,'cream',.005,grain=0,var=.035,**({'seg':1} if GAME else {}))
    obj([(-5,.4,H+.021),(5,.4,H+.021),(5,9.2,H+.021),(-5,9.2,H+.021)],[(0,3,2,1)],'cream',var=0,fix=False,tint='#b9ad94')       # 板缝后面，不然看得到天
_梁=FN['梁']
def 梁2(长=3.58,**k):      # 两头封起来
    _梁(长,**k);h=.158;w=.075
    for s_ in(-1,1):box(min(s_*(长/2+.04),s_*(长/2+.05)),-w+.004,-h+.012,max(s_*(长/2+.04),s_*(长/2+.05)),w-.004,0,k.get('色','darkoak'),.002,grain=1)
FN['梁']=梁2
@item
def 踢脚():
    for i,(ax,a,p,q,sg) in enumerate(WALLS):
        cur=p;I=[]
        if i==11:q=6.3
        if i in(12,13):continue
        for c0,c1 in sorted((u0-.075,u1+.075) for k,u0,u1,z0,z1 in hol(i) if k[0]=='M'):
            if c0-cur>.02:I.append((cur,c0))
            cur=max(cur,c1)
        if q-cur>.02:I.append((cur,q))
        pr=[(0,0),(.016,0),(.016,.075),(.012,.088),(.006,.094),(0,.095)]
        for b,c in I:prism([(a+sg*d,z) for d,z in pr],'x' if ax=='y' else 'y',b,c,'cream',.0015,grain=0 if ax=='y' else 1)
@item
def 楼梯_上来():     # 回转：先往里走 8 级，转角平台，再往外走 9 级到二楼
    T=dict(tint='#d8cabd',var=.02);r=.188
    for k in range(1,9):z=-k*r;y=6.3+(k-1)*.235;box(3.90,y,z-.04,5.,y+.26,z,'oaktop',.008,grain=0,**T);box(3.90,y+.235,z-r,5.,y+.25,z-.03,'cream',.002,grain=0)
    box(3.90,6.285,-r,5.,6.30,-.03,'cream',.002,grain=0);zl=-9*r;box(2.74,8.18,zl-.05,5.,9.2,zl,'oaktop',.006,grain=0,**T)
    for k in range(1,8):z=zl-k*r;y=8.18-k*.235;box(2.74,y,z-.04,3.84,y+.26,z,'oaktop',.008,grain=0,**T);box(2.74,y-.005,z-r,3.84,y+.01,z-.03,'cream',.002,grain=0)
    P=[(6.28,.02),(8.2,zl+.22),(8.2,zl-.10),(6.28,-.30)];prism(P,'x',3.84,3.90,'oak',.004,grain=1);P=[(8.2,zl+.22),(6.50,zl-7*r+.05),(6.50,zl-7*r-.25),(8.2,zl-.10)];prism(P,'x',3.80,3.84,'oak',.004,grain=1);box(2.74,6.30,-3.25,5,9.2,-3.2,'flag',0,var=0);prism([(6.29,-3.2),(8.22,-3.2),(8.22,zl-.05),(6.29,-.25)],'x',3.862,3.885,'cream',0,grain=1);box(2.74,6.27,-3.2,5,6.29,-.06,'plaster',0,var=0)
@item
def 栏杆():
    for x in(2.80,3.87):box(x-.035,6.20,0,x+.035,6.27,1.02,'oak',.006,grain=2);lathe([(0,0),(.034,.004),(.040,.022),(.030,.046),(0,.056)],'oak',at=(x,6.235,1.02),seg=20)
    prism([(6.235+a,.955+b) for a,b in rr(-.034,-.024,.034,.024,.014)],'x',2.82,3.85,'oak',.002,grain=0);prism([(6.235+a,.12+b) for a,b in rr(-.020,-.020,.020,.020,.008)],'x',2.82,3.85,'oak',.002,grain=0)
    for k in range(7):x=2.80+1.07*(k+1)/8;box(x-.014,6.221,.12,x+.014,6.249,.94,'oak',.004,grain=2)
# ───── 放窗、门、窗帘
def win_(k):
    f,c,z,w,h,b=WIN[k];a,sg=SIDE[f];ro=dict(S=0,N=180,W=-90,E=90)[f];zt=.782 if h>1 else .465;at=(c,a+sg*.006,z) if f in'SN' else (a+sg*.006,c,z)
    if not DOLL:put('窗_白框四扇',at,ro,宽=w,高=h,并=b,横=zt);put('玻璃_窗',at,ro,宽=w,高=h)
    put('窗台_橡木',at,ro,宽=w);return at,ro
def curtain(k):
    at,ro=win_(k);w,h=WIN[k][3:5]
    if DOLL:return
    put('木窗帘杆',wat(k,0,.485,h+.12),ro+180,l=w+.56)
    for q in(-1,1):put('动_长窗帘',wat(k,q*(w/2+.10),.485,h+.12),ro+180,h=1.30)
def short(k):
    at,ro=win_(k);w,h=WIN[k][3:5]
    if DOLL:return
    z=.60 if h>1 else .47;put('窗帘杆',wat(k,0,.46,z),ro+180,s=1 if w<1.2 else 1.36)
    if w<.7:PL[-1][1].scale=(.62,.62,.62)
    for q in(-1,1):o=put('动_窗帘半扇',wat(k,q*(w/2-(.13 if w<.7 else .24)),.46,z),ro+180);o.scale=(.60,1,.78) if w<.7 else (.85 if w<1.2 else 1.15,1,1)
def frame_(k,both=1):     # 门洞木套和两面门套
    d,f0,f1,c,w=DR[k]
    if DOLL:return
    if d=='u':put('门洞木套',(c,f0,0),0,宽=w,高=DHT,厚=f1-f0);put('门套_橡木',(c,f0,0),0,宽=w,高=DHT);put('门套_橡木',(c,f1,0),180,宽=w,高=DHT)
    else:put('门洞木套',(f1,c,0),90,宽=w,高=DHT,厚=f1-f0);put('门套_橡木',(f1,c,0),90,宽=w,高=DHT);put('门套_橡木',(f0,c,0),-90,宽=w,高=DHT)
def leaf(at,rot,w):o=put('动_室内门',at,rot);o.scale=(w/.92,1,(DHT-.03)/2.17 if not DOLL else .69);return o
WOOD='oaktop>oaktop*#cdbfb2,oak>oak*#c6b9ae,pine>oak*#c6b9ae'      # 楼上的木头全部同一种暖棕，比地板深一点
_K.DEF.clear();woods.apply(_K.DEF,WOOD,{'衣柜':'sage>cream','动_格子毯':'plaid>linen*#9fb08a','坐榻垫':'ticking>ticking*#dfe6cf','五斗柜':'cream>cream','矮柜':'blue>sage','书架':'sage>oak*#c6b9ae','水槽柜_绿':'cream>sage','落地灯':'mustard>linen*#e2c48e','动_搪瓷灯':'glazegreen>glazegreen','动_布罩吊灯':'mustard>linen*#e0b072','床头灯':'glazeblue>glazegreen','动_外套':'linen>linen*#a9b79a','动_长窗帘':'linen>linen*#c3cfae','动_窗帘半扇':'ticking>ticking*#dfe6cf'})
for n_ in('沙发','圆几','毯子箱','木壳电视','长木桌','窗边坐榻','床头桌','双人床架','单人床架','孩子桌','写字桌','圆凳','碗柜','洗澡架','画框','挂钩板','搁板','门套_橡木','门洞木套','窗台_橡木','木窗帘杆','动_室内门','马桶','椅子','摇椅','圆镜','木毛巾架','换鞋凳','楼梯_上来','栏杆','电视矮柜','小音箱'):
    if WOOD not in _K.DEF.get(n_,''):_K.DEF[n_]=(_K.DEF[n_]+',' if n_ in _K.DEF else '')+WOOD
