# 店里面和门口的东西
def lathe(at,prof,col,kind,n=20,tf=None):
    H.loft([[V((at[0]+math.cos(t)*r,at[1]+math.sin(t)*r,at[2]+z)) for t in np.linspace(0,2*pi,n+1)[:-1]] for r,z in prof],[[(0,0,0)]*n]*len(prof),True,False,vary(col,.03),kind)
WD1,WD2=lin('a5835b'),lin('8a6a48');CR=lin('efe6d2');TER=lin('b9694a')
def room(tf,hw,De,wc,fl='b08d66',h=3.0,lit=.35):
    P=[(-hw,.42,0),(hw,.42,0),(hw,De,0),(-hw,De,0),(-hw,.42,h),(hw,.42,h),(hw,De,h),(-hw,De,h)];wc=np.array(lin(wc));tris('room',P,[(0,1,2,3),(3,2,6,7),(0,3,7,4),(2,1,5,6),(4,7,6,5)],[np.array(lin(fl)),wc,wc*.95,wc*.95,np.array(lin('e9dcc2'))],'plain',parent=tf)
    l=bpy.data.lights.new('r','AREA');l.energy=60*lit*hw;l.size=hw*1.4;l.color=(1.,.80,.55);o=bpy.data.objects.new('r',l);sc.collection.objects.link(o);o.matrix_world=tf@M.Translation((0,De*.5,h-.08))
def chair(x,y,a,c=WD2):
    t=M.Translation((x,y,0))@M.Rotation(a,4,'Z');b=lambda *k,**q:box(*k,**q,col=c,tf=t)
    for sx in(-1,1):b((.035,.035,.45),(sx*.19,-.19,.225),axis=2);b((.035,.04,.88),(sx*.19,.20,.44),axis=2)
    b((.43,.43,.035),(0,0,.46),bev=.012)
    for z in(.62,.74,.86):b((.36,.022,.06),(0,.205,z),bev=.006)
def tbl(x,y,r=.42,cloth=None):
    lathe((x,y,0),[(.22,0),(.22,.03),(.05,.06),(.04,.40),(.05,.70),(r*.5,.715)],WD2,1.05);lathe((x,y,.715),[(.01,0),(r,0),(r+.01,.015),(r,.035),(.01,.036)],WD1,1.1,28)
    if cloth is not None:lathe((x,y,.752),[(.01,0),(r+.012,.0),(r+.02,-.02),(r+.035,-.17),(r+.030,-.175)],cloth,.9,40)
def pend(x,y,z,c=None,on=True):
    tube([(x,y,z+.9),(x,y,z+.12)],.006,IRON,0.,6);lathe((x,y,z),[(.03,.14),(.05,.12),(.17,.0),(.165,.0),(.045,.11)],c or CR,.1,24);BLB.append((x,y,z+.01))
BLB=[]
def bulbs(tf,name='bulb'):
    for x,y,z in BLB:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=.045,location=tuple(tf@V((x,y,z+.02))));o=bpy.context.object;o.data.materials.append(BULB)
    BLB.clear()
BULB=bpy.data.materials.new('bulb');BULB.use_nodes=True;q=BULB.node_tree.nodes['Principled BSDF'];q.inputs['Emission Color'].default_value=(1.,.72,.40,1);q.inputs['Emission Strength'].default_value=9.
def plate(x,y,z,r=.11):lathe((x,y,z),[(.01,.004),(r*.6,.004),(r,.018),(r+.004,.018),(r*.6,.0),(.01,0)],lin('f3ecdd'),.1,24)
def potplant(x,y,z,s=1.,tf=None,fl=None,n=260):
    lathe((x,y,z),[(.10*s,0),(.145*s,.24*s),(.165*s,.24*s),(.165*s,.29*s),(.14*s,.29*s),(.13*s,.25*s),(.01,.25*s)],TER,.22,24)
    m=n;d=rng.normal(0,1,(m,3));d[:,2]=np.abs(d[:,2]);d/=np.linalg.norm(d,axis=1,keepdims=True);p=np.array([x,y,z+.30*s])+d*rng.uniform(.4,1,(m,1))*[.24*s,.24*s,.34*s]
    q=np.array([tf@V(v) for v in p]) if tf else p;leaves('pot',q,d+[0,0,.4],.085*s,green(.3+.5*rng.random(m)))
    if fl is not None:
        k=int(26*s);d=rng.normal(0,1,(k,3));d[:,2]=np.abs(d[:,2])+.3;d/=np.linalg.norm(d,axis=1,keepdims=True);p=np.array([x,y,z+.33*s])+d*[.24*s,.24*s,.32*s]
        p5=np.repeat(p,5,0)+rng.normal(0,.012,(k*5,3));q=np.array([tf@V(v) for v in p5]) if tf else p5;leaves('fl',q,np.repeat(d,5,0)+rng.normal(0,.5,(k*5,3)),.055*s,np.tile(fl,(k*5,1))*rng.uniform(.85,1.1,(k*5,1)))
# ---- 864 餐厅 ----
tf=T_[864];room(tf,5.1,5.2,'e6d3ad',lit=.9)
box((10.1,.05,.95),(0,5.14,.48),axis=0,col=lin('a88a62'),bev=.01,kind=1.42);box((10.1,.08,.06),(0,5.11,.98),axis=0,col=WD2,bev=.01)
RED=lin('c9b48e')
for x,y in((-3.5,1.45),(-2.05,1.5),(2.2,1.45),(3.7,1.5),(-2.9,3.4),(1.3,3.5),(3.2,3.6)):
    tbl(x,y,.44,lin('eee5d2'))
    for a in((.4,.4+pi) if y<2 else (1.2,1.2+pi)):chair(x-math.sin(a)*.62,y+math.cos(a)*.62,a)
    for a in(.4,.4+pi):plate(x+math.sin(a)*.24,y-math.cos(a)*.24,.753)
    lathe((x,y,.753),[(.02,0),(.032,.03),(.028,.08),(.018,.12),(.024,.15)],lin('b9c7bd'),.1,16)
    P=np.array([tf@V((x+a,y+b,.93+c)) for a,b,c in rng.normal(0,.035,(26,3))]);leaves('vase',P,rng.normal(0,1,(26,3)),.05,np.where(rng.random((26,1))<.55,np.array(lin('6f9a4a')),np.array(lin('e9d9a0'))))
    lathe((x+.10,y+.1,.753),[(.022,0),(.026,.005),(.006,.01),(.006,.07),(.03,.10),(.036,.15),(.034,.15),(.028,.10)],lin('dfe8ea'),.1,14);pend(x,y,1.95)
# 墙上两块架子和画
for x in(-3.2,3.0):
    box((1.7,.20,.035),(x,5.0,1.55),axis=0,col=WD1,bev=.006);box((1.7,.20,.035),(x,5.0,1.95),axis=0,col=WD1,bev=.006)
    for z in(1.57,1.97):
        for k in range(8):
            u=x-.72+.205*k
            if rng.random()<.8:lathe((u,5.0,z),[(.05,0),(.07,.02),(.075,.12*rng.uniform(.6,1.4)),(.03,.20),(.032,.22),(.01,.22)],lin(('d8c7a4','b9835c','cfd6cc','a9b8a8','e6d9bd')[int(rng.integers(5))]),.1,16)
for x,w_,h_ in((-.9,.7,.5),(.9,.45,.6)):
    sweep(w_,h_,[(0,.0),(0,-.03),(.05,-.03),(.05,.0)],(x,5.14,1.5),WD2,1.1);box((w_-.08,.01,h_-.08),(x,5.12,1.5+h_/2),col=lin('dcd6bd'),bev=.002,kind=.4)
# 窗边：半截帘子挂在细铜杆上
for sw in(-2.78,2.85):
    tube([(sw-1.17,.17,1.42),(sw+1.17,.17,1.42)],.008,lin('b98f4a'),0.,10);p,f=curtain(sw-1.15,sw+1.15,.62,1.42,.17,None,.020,.085);tris('halfcur',p,f,lin('f0e8d6'),'cloth',smooth=True,parent=tf)
part('r864',tf);bulbs(tf)
# 门口：三只菜箱叠放在窗下，两盆香草；门前一级石阶
fd=FL['864']['door']
gz_=lambda x,y:float(hwalk(tuple((tf@V((x,y,0))).xy))[0])-(tf@V((0,0,0))).z
def crate(x,y,z,a,fill,sz=(.56,.38,.26)):
    t=M.Translation((x,y,z))@M.Rotation(a,4,'Z');w_,d_,h_=sz
    for k in range(3):
        for s in(-1,1):
            box((w_,.014,.075),(0,s*d_/2,.05+.085*k),axis=0,col=lin('b99868'),bev=.003,tf=t,kind=1.1);box((.014,d_,.075),(s*w_/2,0,.05+.085*k),axis=1,col=lin('b99868'),bev=.003,tf=t,kind=1.1)
    for sx in(-1,1):
        for sy in(-1,1):box((.03,.03,h_+.02),(sx*(w_/2-.02),sy*(d_/2-.02),h_/2+.01),axis=2,col=lin('a5835b'),bev=.004,tf=t)
    box((w_-.02,d_-.02,.02),(0,0,.12),col=lin('8a6a48'),tf=t)
    for i in range(6):
        for j in range(4):
            c,r=fill;p=t@V((-w_/2+.06+(w_-.12)*i/5+rng.normal(0,.008),-d_/2+.06+(d_-.12)*j/3+rng.normal(0,.008),.17+rng.uniform(0,.05)));lathe(tuple(p),[(.002,-r*.8),(r*.75,-r*.55),(r,0),(r*.75,r*.6),(.004,r*.85)],np.array(c)*rng.uniform(.9,1.1),.1,10)
for x,a,c in((-4.55,.03,(lin('c9553c'),.042)),(-3.95,-.02,(lin('d8c79a'),.045)),(-3.36,.02,(lin('7f9a4c'),.045))):crate(x,-.36,gz_(x,-.36)+.01,a,c)
part('crates',tf)
for x,s,f in((1.35,1.15,None),(4.55,1.25,lin('e9e2cf'))):potplant(x,-.36,gz_(x,-.4),s,tf,f,420)
part('pots864',tf)
# ---- 852 理发店 ----
tf=T_[852];room(tf,3.7,5.,'e9dcc0',lit=1.1)
for x in(-2.4,-.9,.9,2.3):
    sweep(.75,1.15,[(0,.0),(0,-.03),(.06,-.03),(.06,.0)],(x,4.95,1.05),WD1,1.1);box((.65,.01,1.05),(x,4.93,1.62),col=lin('cfe0e2'),bev=.002,kind=.1);box((.9,.35,.05),(x,4.8,.92),axis=0,col=WD1)
    lathe((x,3.7,0),[(.28,0),(.28,.04),(.05,.08),(.05,.42)],lin('a9b0b1'),.1);box((.56,.52,.14),(x,3.7,.50),col=lin('8a5a44'),bev=.05,kind=.7);box((.54,.13,.62),(x,3.45,.86),col=lin('8a5a44'),bev=.05,kind=.7);pend(x,3.2,2.1)
part('r852',tf);bulbs(tf)
gz2=lambda x,y:float(hwalk(tuple((tf@V((x,y,0))).xy))[0])-(tf@V((0,0,0))).z
for x,s in((-3.35,1.1),(.85,1.0)):potplant(x,-.42,gz2(x,-.5),s,tf,None,300)
part('pots852',tf)
# ---- 三间店 ----
for i,wl in((17650,'e3cfa8'),(17649,'e9dfc6'),(17648,'e6d3ad')):
    tf=T_[i];hw=BY[i]['宽']/2;room(tf,hw-.12,4.2,wl,lit=1.3)
    for z in(.9,1.35,1.8,2.2):
        box((hw*1.7,.28,.035),(0,4.0,z),axis=0,col=WD1)
        for k in range(int(hw*1.7/.2)):
            if rng.random()<.85:lathe((-hw*.82+.2*k,4.0,z+.02),[(.05,0),(.07,.03),(.07,.16*rng.uniform(.7,1.3)),(.03,.22),(.01,.23)],lin(('d8c7a4','b9835c','cfd6cc','8fa08a','e6d9bd')[int(rng.integers(5))]),.1,10)
    box((hw*1.1,.6,.92),(.4,2.9,.46),axis=0,col=WD1,bev=.01,kind=1.42);pend(-hw*.4,2.,2.1);pend(hw*.4,2.,2.1);part('rs',tf);bulbs(tf)
    gz3=lambda x,y:float(hwalk(tuple((tf@V((x,y,0))).xy))[0])-(tf@V((0,0,0))).z
    if i==17649:
        for k in range(9):
            x=-2.4+.42*k;y=-.45-.3*(k%2)
            if abs(x-[a['中'] for a in BY[i]['外观']['门'] if a['面']=='S'][0])<.75:continue
            potplant(x,y,gz3(x,y),.95,tf,lin(('e8c7bd','efe6cf','d9b7c9','e9cf86')[k%4]),160)
    else:
        for x in(-hw+.45,hw-.5):potplant(x,-.42,gz3(x,-.42),1.,tf,None,200)
    part('ps',tf)
# ---- 旧楼脚下、草地上：木桶、长凳、晾衣绳 ----
def barrel(x,y,s=1.):
    z=float(hland((x,y))[0]);lathe((x,y,z),[(.24*s,0),(.30*s,.22*s),(.315*s,.40*s),(.30*s,.58*s),(.25*s,.80*s),(.22*s,.80*s),(.22*s,.74*s),(.01,.74*s)],lin('9a7650'),1.1,24)
    for h,r in((.12,.275),(.66,.292)):lathe((x,y,z),[(r*s,(h-.03)*s),((r+.012)*s,(h-.03)*s),((r+.012)*s,(h+.03)*s),(r*s,(h+.03)*s)],lin('5d6063'),0.,24)
barrel(49.6,14.5);barrel(48.9,13.8,.8)
def benchz(x,y,a):
    z=float(hland((x,y))[0]);t=M.Translation((x,y,z))@M.Rotation(a,4,'Z')
    for k in range(3):box((1.6,.11,.035),(0,-.13+.13*k,.45),axis=0,col=WD1,bev=.008,tf=t)
    for k in range(2):box((1.6,.03,.10),(0,.24,.65+.15*k),axis=0,col=WD1,bev=.008,tf=t)
    for s in(-1,1):box((.07,.45,.06),(s*.62,.0,.40),axis=1,col=WD2,tf=t);box((.07,.07,.42),(s*.62,-.16,.2),axis=2,col=WD2,tf=t);box((.07,.07,.88),(s*.62,.22,.43),axis=2,col=WD2,tf=t)
benchz(35.4,8.7,2.2);part('yard')
potplant(47.8,13.,float(hland((47.8,13.))[0]),2.4,None,None,500)
x,y=33.8,1.9;part('yard2')
