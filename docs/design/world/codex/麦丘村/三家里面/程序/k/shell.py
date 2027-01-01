# 11082 每间房的墙、地、顶、窗、门套：按同一份尺寸表做。房子坐标 u v z
import kit2
from things2 import *
R=kit2.RND
H=2.98
DEEP=dict(M1=.25,M2=.25)
ROOMS=dict(R1=(-4.95,.40,1.43,3.96),R2=(1.55,.40,4.95,3.96),R3=(-4.95,4.08,4.95,5.28),R4=(1.55,5.40,4.95,8.40),R5=(-.47,5.40,1.43,8.40),R6=(-4.95,5.40,-.59,8.40))
NAME=dict(R1='客厅',R2='厨房',R3='过道',R4='卧室',R5='洗澡间',R6='放粮食的房间')
# 窗：编号 -> 面, 中, 底, 宽, 高, 并；墙厚 .40
WIN=dict(C1=('S',-3.55,.95,1.0,1.15,1),C2=('S',3.65,.95,1.0,1.15,1),C3=('W',2.18,.95,1.8,1.15,2),C4=('E',6.9,.95,.85,1.15,1),C5=('N',.48,1.35,.6,.75,1),C6=('N',-2.77,.95,1.62,1.15,2))
# 门：编号 -> 墙的方向(沿哪条轴), 两个墙面, 中, 宽, 高
DOOR=dict(M1=('u',0,.40,.08,1.1,2.50),M2=('u',8.40,8.80,2.15,.9,2.50),M3=('u',3.96,4.08,-1.76,1.2,2.20),M4=('v',1.43,1.55,3.21,.95,2.20),M5=('u',5.28,5.40,3.65,.95,2.20),M6=('u',5.28,5.40,.48,.95,2.20),M7=('u',5.28,5.40,-2.37,.95,2.20))
SIDE=dict(S=(0,1),N=(8.80,-1),W=(-5.35,1),E=(5.35,-1))      # 外墙面在哪里，往里是 + 还是 -
def sides(r):x0,y0,x1,y1=ROOMS[r];return dict(S=('y',y0,x0,x1,1),N=('y',y1,x0,x1,-1),W=('x',x0,y0,y1,1),E=('x',x1,y0,y1,-1))   # 轴, 墙面, 从, 到, 往里
def holes(r,s):
    ax,a,p,q,_=sides(r)[s];L=[]
    for k,(f,c,z,w,h,b) in WIN.items():
        if f==s and abs(a-SIDE[s][0])<.45 and p<c<q:L.append((k,c-w/2,c+w/2,z,z+h))
    for k,(d,f0,f1,c,w,h) in DOOR.items():
        if (d=='u')==(ax=='y') and min(abs(a-f0),abs(a-f1))<.01 and p<c<q:L.append((k,c-w/2,c+w/2,0,h))
    return L
def wall_(r,s):
    ax,a,p,q,sg=sides(r)[s];f=AX[ax];HL=holes(r,s);us=sorted({p-.012,q+.012}|{round(v,4) for k,u0,u1,z0,z1 in HL for v in((u0-.06,u1+.06) if k[0]=='C' else(u0,u1))});zs=sorted({0,H+.05}|{round(v,4) for k,u0,u1,z0,z1 in HL for v in((z0-.002,z1+.05) if k[0]=='C' else(z1,))})
    V={};P=[];F=[]
    def v(u,z,d=0):
        k=(round(u,4),round(z,4),round(d,4))
        if k not in V:V[k]=len(P);P.append(f((u,z),a-sg*d))
        return V[k]
    def inh(u,z):return any((u0-(.06 if k[0]=='C' else 0)<u<u1+(.06 if k[0]=='C' else 0)) and (z0-.01<z<z1+(.05 if k[0]=='C' else 0)) for k,u0,u1,z0,z1 in HL)
    for i in range(len(us)-1):
        for j in range(len(zs)-1):
            if not inh((us[i]+us[i+1])/2,(zs[j]+zs[j+1])/2):F.append((v(us[i],zs[j]),v(us[i+1],zs[j]),v(us[i+1],zs[j+1]),v(us[i],zs[j+1])))
    for k,u0,u1,z0,z1 in HL:
        if k[0]!='C':continue
        O=[(u0-.06,z0-.002),(u1+.06,z0-.002),(u1+.06,z1+.05),(u0-.06,z1+.05)];I=[(u0,z0-.002),(u1,z0-.002),(u1,z1),(u0,z1)];D=.232
        for i in range(4):j=(i+1)%4;F.append((v(*O[i]),v(*O[j]),v(*I[j],D),v(*I[i],D)))
    obj(P,F,'plaster',bev=.018,seg=4,var=0,edge=.4,name='w')
def floor_(r,g_=.0):
    from room import slabs
    x0,y0,x1,y1=ROOMS[r];rc=[(x0,y0,x1,y1)]
    for s in'SNWE':          # 门洞底下一半也铺
        ax,a,p,q,sg=sides(r)[s]
        for k,u0,u1,z0,z1 in holes(r,s):
            if k[0]=='M':
                d=.06 if k not in DEEP else DEEP[k];rc.append((u0,min(a,a-sg*d),u1,max(a,a-sg*d)) if ax=='y' else (min(a,a-sg*d),u0,max(a,a-sg*d),u1))
    for a,b,c,d in rc:obj([(a,b,-.0022),(c,b,-.0022),(c,d,-.0022),(a,d,-.0022)],[(0,1,2,3)],'flag',var=0,fix=False,tint='#dcd4c6')
    L=[];slabs(*rc[0],L);L+=rc[1:]
    for a,b,c,d in L:
        g=.0038;q=[(a+g,b+g),(c-g,b+g),(c-g,d-g),(a+g,d-g)];P=[]
        for i in range(4):
            p,n,l=q[i],q[(i+1)%4],q[i-1];cu=min(R.uniform(.016,.040),.3*min(c-a,d-b));u=Vector(n)-Vector(p);v=Vector(l)-Vector(p);e=Vector(p);P+=[e+v.normalized()*cu,e+(u.normalized()+v.normalized())*cu*.26,e+u.normalized()*cu]
            for t in(.35,.7):w=Vector(p).lerp(Vector(n),t);nn=Vector((-u.y,u.x)).normalized();P.append(w+nn*R.uniform(0,.006))
        z=R.uniform(-.0006,.0006);prism([(p.x,p.y) for p in P],'z',-.03,z,'flag',.004,seg=3,tint=R.choice(['#ffffff','#fbf8f2','#f7f4ee','#fffaf2']),var=.025,edge=.3)
def ceil_(r,ax=0):
    x0,y0,x1,y1=ROOMS[r]
    if ax==0:
        n=round((y1-y0)/.162);w=(y1-y0)/n
        for i in range(n):box(x0,y0+i*w+.001,H,x1,y0+(i+1)*w-.001,H+.02,'cream',.005,grain=0,var=.035)
    else:
        n=round((x1-x0)/.162);w=(x1-x0)/n
        for i in range(n):box(x0+i*w+.001,y0,H,x0+(i+1)*w-.001,y1,H+.02,'cream',.005,grain=1,var=.035)
def skirt_(r,cut):       # cut: 每面墙不要踢脚的一段
    for s in'SNWE':
        ax,a,p,q,sg=sides(r)[s];C=sorted([(u0-.075 ,u1+.075) for k,u0,u1,z0,z1 in holes(r,s) if k[0]=='M']+cut.get(s,[]));cur=p;I=[]
        for c0,c1 in C:
            if c0-cur>.02:I.append((cur,c0))
            cur=max(cur,c1)
        if q-cur>.02:I.append((cur,q))
        pr=[(0,0),(.016,0),(.016,.075),(.012,.088),(.006,.094),(0,.095)]
        for b,c in I:prism([(a+sg*d,z) for d,z in pr],'x' if ax=='y' else 'y',b,c,'cream',.0015,grain=0 if ax=='y' else 1)
CUT={};CEIL={}
for r in ROOMS:
    if r=='R2':continue
    for s,nm in(('S','前'),('N','后'),('W','左'),('E','右')):FN[f'墙_{NAME[r]}{nm}']=lambda r=r,s=s:wall_(r,s)
    FN['地_'+NAME[r]]=lambda r=r:floor_(r);FN['顶_'+NAME[r]]=lambda r=r:ceil_(r,CEIL.get(r,0));FN['踢脚_'+NAME[r]]=lambda r=r:skirt_(r,CUT.get(r,{}))
# ───── 窗：外墙面 y=0，屋里 +y，洞口底 z=0，正中 x=0
def sash_(x0,x1,z1,zt):
    W='white';T='#f4ecd8';c=(x0+x1)/2;a0,a1,b0,b1=x0+.058,x1-.058,.058,z1-.058;m=h=.028
    box(c-m,.102,b0-.004,c+m,.167,b1+.004,W,.005,tint=T);prism([(.172,zt-h),(.172,zt+h),(.103,zt+h),(.088,zt+h-.014),(.088,zt+h-.026),(.103,zt+h-.030),(.103,zt-h)],'x',a0-.004,a1+.004,W,.004,tint=T)
    for p,q in((a0,c-m),(c+m,a1)):
        for u,v in((b0,zt-h),(zt+h,b1)):g=.002;k=.041;frame([(p+g,u+g),(q-g,u+g),(q-g,v-g),(p+g,v-g)],[(p+k,u+k+.006),(q-k,u+k+.006),(q-k,v-k),(p+k,v-k)],'y',.113,.158,W,.006,seg=3,tint=T)
    zc=min(.50,zt*.62);lathe([(0,0),(.014,0),(.014,.004),(.008,.008),(.008,.02),(0,.021)],'brass',at=(c,.172,zc),rot=(-90,0,0),seg=18);tube([(c,.186,zc+.015),(c,.190,zc-.01),(c+.002,.194,zc-.06),(c+.004,.190,zc-.095)],[.005,.006,.0065,.008],'brass',n=5,seg=10)
    for x in(x0+.060,x1-.060):
        for z in(.20,z1-.20):tube([(x,.172,z-.03),(x,.172,z+.03)],.006,'brass',seg=10)
@item
def 窗_白框四扇(宽=1.0,高=1.15,并=1,横=.782):
    T='#f4ecd8';w=宽/2;O=[(-w,0),(w,0),(w,高),(-w,高)];frame(O,[(-w+.058,.058),(w-.058,.058),(w-.058,高-.058),(-w+.058,高-.058)],'y',.10,.175,'white',.005,tint=T)
    if 并==2:box(-.05,.096,.050,.05,.180,高-.050,'white',.006,tint=T);sash_(-w,.008,高,横);sash_(-.008,w,高,横)
    else:sash_(-w,w,高,横)
@item
def 玻璃_窗(宽=1.0,高=1.15):w=宽/2-.05;obj([(-w,.134,.05),(w,.134,.05),(w,.134,高-.05),(-w,.134,高-.05)],[(0,1,2,3)],'glass',var=0,fix=False)
@item
def 窗台_橡木(宽=1.0):          # 里面的窗台板，伸出墙面 .05
    prism([(.168,-.028),(.440,-.028),(.447,-.022),(.450,-.012),(.447,-.003),(.440,0),(.168,0)],'x',-宽/2-.10,宽/2+.10,'oaktop',.004,seg=3,grain=0);prism([(.400,-.085),(.416,-.085),(.420,-.060),(.430,-.040),(.432,-.028),(.400,-.028)],'x',-宽/2-.07,宽/2+.07,'oak',.003,grain=0)
# ───── 门套：墙面 y=0，屋里 -y，正中 x=0
@item
def 门套_橡木(宽=.95,高=2.20):
    w=宽/2
    for s in(-1,1):box(min(s*(w-.006),s*(w+.075)),-.018,0,max(s*(w-.006),s*(w+.075)),0,高,'oak',.005,grain=2)
    box(-w-.095,-.024,高-.006,w+.095,0,高+.085,'oak',.007,grain=0)
@item
def 门洞木套(宽=.95,高=2.20,厚=.12):      # 墙里的衬板：y 0..厚
    w=宽/2;[box(min(s*w,s*(w-.022)),0,0,max(s*w,s*(w-.022)),厚,高,'oak',.003,grain=2) for s in(-1,1)];box(-w,0,高-.022,w,厚,高,'oak',.003,grain=0)
@item
def 门槛(宽=.95,厚=.12):box(-宽/2+.02,.01,0,宽/2-.02,厚-.01,.007,'oaktop',.003,grain=0)      # 7 毫米，门底离地 7.6
@item
def 梁(长=3.58,顶高=.158,半宽=.075,色='darkoak'):   # 沿 x，顶 z=0
    P=[];n=14;b=半宽;h=顶高
    for i in range(n+1):
        x=-长/2-.05+(长+.10)*i/n;e=lambda:R.uniform(-.005,.005);P.append([(x,-b+e(),0),(x,-b-.003+e(),-h+.023+e()),(x,-b+.019+e(),-h+e()),(x,b-.019+e(),-h+e()),(x,b+.003+e(),-h+.023+e()),(x,b+e(),0)])
    obj([p for q in P for p in q],[(i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j) for i in range(n) for j in range(6)],色,grain=0,ang=30,bev=.004,seg=1)
@item
def 动_大门里面():       # 转轴在原点，门往 +x 伸 1.04，屋里这面 +y；竖木板，里面两横一斜
    W,h=1.05,2.11;n=7;w=W/n;t='#d9bd9a'
    for i in range(n):box(.002+i*w+.0008,-.045,.010,.002+(i+1)*w-.0008,0,h,'oak',.005,grain=2,tint=t,var=.07)
    for z in(.26,1.06,1.86):box(.04,0,z-.065,W-.04,.026,z+.065,'oak',.006,grain=0,tint=t)
    for z0,z1 in((.33,.99),(1.13,1.79)):prism([(.06,z0),(.19,z0),(W-.06,z1-.10),(W-.06,z1),(W-.19,z1),(.06,z0+.10)],'y',0,.022,'oak',.005,grain=0,tint=t)
    for z in(.26,1.06,1.86):prism([(0,z-.02),(0,z+.02),(.46,z+.013),(.52,z+.022),(.55,z),(.52,z-.022),(.46,z-.013)],'y',.0255,.030,'iron',.0015,edge=1.5);[lathe([(0,0),(.008,0),(.006,.004),(0,.005)],'iron',at=(x,.030,z),rot=(-90,0,0),seg=12,edge=2) for x in(.05,.20,.34,.46)];tube([(-.004,.030,z-.032),(-.004,.030,z+.032)],.009,'iron',seg=12)
    x=W-.10;prism(rr(x-.026,1.145,x+.026,1.36,.018),'y',0,.006,'iron',.002,edge=1.6);tube([(x,.004,1.28),(x,.040,1.28),(x-.012,.050,1.28),(x-.05,.052,1.278),(x-.125,.048,1.268)],[.009,.009,.009,.0095,.008],'iron',n=5,seg=12,edge=1.5)
    tube([(W-.24,.018,1.62),(W-.02,.018,1.62)],.009,'iron',seg=12,edge=1.5);[box(a,.0,1.60,a+.018,.030,1.64,'iron',.003,edge=1.5) for a in(W-.23,W-.11,W-.045)];tube([(W-.17,.018,1.62),(W-.17,.045,1.62)],[.006,.009],'iron',seg=10)
def win(k):      # 把一扇窗连玻璃放好
    f,c,z,w,h,b=WIN[k];a,sg=SIDE[f];at=(c,a,z) if f in'SN' else (a,c,z);ro=dict(S=0,N=180,W=-90,E=90)[f];zt=.782 if h>1 else .465;at=(c,a+sg*.006,z) if f in'SN' else (a+sg*.006,c,z);put('窗_白框四扇',at,ro,宽=w,高=h,并=b,横=zt);put('玻璃_窗',at,ro,宽=w,高=h);return at,ro
def wat(k,x,y,z):       # 窗自己的坐标 -> 房子坐标
    f,c,z0,w,h,b=WIN[k];a,sg=SIDE[f];return {'S':(c+x,a+y),'N':(c-x,a-y),'W':(a+y,c-x),'E':(a-y,c+x)}[f]+(z0+z,)
def shell(r,skip=''):
    n=NAME[r]
    for s in('前','后','左','右'):put(f'墙_{n}{s}')
    put('地_'+n);put('顶_'+n);put('踢脚_'+n)
# ───── 算光和拍照用
def sunny(r):return [k for k,(f,c,z,w,h,b) in WIN.items() if any(k==q[0] for s in'SNWE' for q in holes(r,s))]
def on(b,at,rot=0,n=None,tilt=(0,0),s=1,**k):
    o=put(n,(0,0,0),0,tilt,s,**k);o.matrix_world=b.matrix_world@Matrix.Translation(at)@Matrix.Rotation(rad(rot),4,'Z')@Euler((rad(tilt[0]),rad(tilt[1]),0)).to_matrix().to_4x4()@Matrix.Scale(s,4);return o
OUTM='/室内/样板_11082/模型/外面/'
def outdoor(k):       # 大门、后门的门扇是外面那套的，拍照时借来
    f=OUTM+f'door_{k}.glb'
    if not os.path.exists(f):print('外面的门还没到',k);return
    old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f);new=[o for o in bpy.data.objects if o not in old]
    for o in new:
        if o.parent is None:o.matrix_world=(Matrix.Translation((-.47,.165,0)) if k=='M1' else Matrix.Translation((2.60,8.635,0))@Matrix.Rotation(pi,4,'Z'))@o.matrix_world
    for o in new:
        for m in (o.data.materials if o.type=='MESH' else []):      # 它们的木纹图在游戏里会乘 2，这里照做
            t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');i=b.inputs['Base Color']
            if i.links and any(n.type=='TEX_IMAGE' for n in t.nodes):v=t.nodes.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs['Scale'].default_value=2.6;t.links.new(i.links[0].from_socket,v.inputs[0]);t.links.new(v.outputs[0],i)
    return new
def inner_doors(skip=()):      # 过道那三扇门：门扇和房间这一面的门套（木套、门槛、过道那一面归过道）
    for k in('M5','M6','M7'):
        if k in skip:continue
        x=DOOR[k][3];put('门套_橡木',(x,5.40,0),180);put('动_室内门',(x+.451,5.355,0),180)
def passage_frames():
    for k in('M5','M6','M7'):x=DOOR[k][3];put('门洞木套',(x,5.28,0),0,厚=.12);put('门套_橡木',(x,5.28,0),0);put('门槛',(x,5.28,0),0)
