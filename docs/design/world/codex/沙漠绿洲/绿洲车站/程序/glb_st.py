# 车站 -> glb：python3 glb_st.py forst|sea_st 输出文件夹。环境变量 TM=far 只出远看的瓦
import sys,os,io,json,struct,re,math,numpy as np
K,OUTD=sys.argv[1:3];os.makedirs(OUTD,exist_ok=True);sys.path.insert(0,'/tmp/t')
import lkit as _lk
_lk.TMODE=os.environ.get('TM','game')
RLOG=[];_ir0=_lk.irail
def _irl(m,path,h=1.10,*a,**k):RLOG.append(([[float(v) for v in p] for p in path],h));return _ir0(m,path,h,*a,**k)
_lk.irail=_irl
s=open(f'/tmp/t/{K}.py').read();s=s[:s.rindex("\nsave('/tmp/t/")]
s=s.replace('-230,230,','-62,96,').replace('-190,210,','-80,90,')
s=s.replace("        for u,v in zip(Q,Q[1:]):t.beam((a,","        for u,v in ([] if lkit.TMODE=='far' else zip(Q,Q[1:])):t.beam((a,")
s=s.replace('def gate(x,z0,z1):','def gate(x,z0,z1):\n    RLOG.append(([[x,0,z0],[x,0,z1]],1.1))').replace('exec(cut("def gate(","LX=34.6"))','exec(cut("def gate(","LX=34.6").replace("z1):\\n","z1):\\n    RLOG.append(([[x,0,z0],[x,0,z1]],1.1))\\n",1))')
exec(compile(s,K,'exec'))
ROT=dict(forst=lambda q:np.stack([-q[:,2],q[:,1],q[:,0]],1),sea_st=lambda q:np.stack([q[:,0]*.1205-q[:,2]*.9927,q[:,1],q[:,0]*.9927+q[:,2]*.1205],1),oas_st=lambda q:np.stack([-q[:,0],q[:,1],-q[:,2]],1),lb_st=lambda q:np.array(q,float),old_st=lambda q:np.stack([q[:,0]*.9394+q[:,2]*.3429,q[:,1],-q[:,0]*.3429+q[:,2]*.9394],1))[K]
g=open('/tmp/t/glb_out.py').read();g=g[g.index('from PIL import Image'):g.index("S_=lambda f")]
def rp(a,b):
    global g
    assert a in g,a;g=g.replace(a,b,1)
rp("if x.shade=='glass':cls[:]='glass'","if x.shade=='glass':cls[:]='glass'\n        if x.shade=='clear':cls[:]='glass_clear'\n        if x.shade=='leaf':cls[:]='leaf'")
rp("x.arrays()\n","x.arrays();v,n=ROT(v),ROT(n)\n")
rp("'lamp_paper':.6}","'lamp_paper':.6,'glass_clear':.08,'leaf':.85}");rp("mats.append(dict(name=q,","mats.append(dict(name=q,**(dict(alphaMode='BLEND',doubleSided=True) if q=='glass_clear' else dict(doubleSided=True) if q=='leaf' else {}),");rp("baseColorFactor=[1,1,1,1]","baseColorFactor=[1,1,1,.16 if q=='glass_clear' else 1]")
if K=='old_st':
    rp("np.where(k>.3,'stone',","np.where(np.abs(k-.25)<.004,'brick',np.where(np.abs(k-.26)<.004,'ashlar',np.where(k>.3,'stone',");rp("'rough','paint'))))","'rough','paint'))))))")
    rp("            else:u=u*0","            elif q=='brick':u=u/[1.,.166]\n            elif q=='ashlar':u=u/[1.84,.86]\n            else:u=u*0")
    rp("def gather(ms):",'''def wallpng(W,H,bw,bh,nb,c1,c2,mo,ms):          # 两排错开半块的砖，可以一直接下去
    r=np.random.RandomState(7);y,x=np.mgrid[0:H,0:W];X=(x+.5)/W*nb*bw;Y=(y+.5)/H*2*bh;j=(Y//bh).astype(int);X=(X+j*bw/2)%(nb*bw);i=(X//bw).astype(int);fx,fy=X%bw,Y%bh
    c=np.array(c1)+(np.array(c2)-np.array(c1))*r.rand(2,nb)[j,i][...,None];c[np.minimum(np.minimum(fx,bw-fx),np.minimum(fy,bh-fy))<ms]=mo
    v=np.clip(c/1.3,0,1);v=np.where(v<=.0031308,v*12.92,1.055*v**(1/2.4)-.055);b=io.BytesIO();Image.fromarray((v*255).round().astype('uint8')).save(b,'JPEG',quality=92,subsampling=0);return b.getvalue()
BRK=wallpng(1024,170,.25,.083,4,(.93,.93,.93),(1.09,1.07,1.05),(1.20,1.30,1.30),.007);ASL=wallpng(1024,480,.92,.43,2,(.95,.95,.95),(1.05,1.05,1.04),(.74,.73,.72),.009)
def gather(ms):''')
    rp("'lamp_paper':.6,","'lamp_paper':.6,'brick':.9,'ashlar':.92,")
    rp("(GAIN if q in('wood','board') else 1)","(GAIN if q in('wood','board') else 1.3 if q in('brick','ashlar') else 1)")
    rp("if q in('wood','board'):p['base","if q in('brick','ashlar'):p['baseColorTexture']=dict(index=image(BRK if q=='brick' else ASL))\n        if q in('wood','board'):p['base")
    rp("if q in('wood','board'):at","if q in('wood','board','brick','ashlar'):at")
exec(compile(g,'glb','exec'))
USED=set()
def S(*p):
    r=[x for k,x in M.items() if any(re.fullmatch(q,k) for q in p)];USED.update(x.name for x in r);assert r,p;return r
if _lk.TMODE=='far':glb('站_远看的屋顶',S('.*_tiles',*(['c[iw]_roof'] if K=='sea_st' else [])));sys.exit()
PART=dict(
forst=[('站_月台_西',['west']),('站_月台_中间',['island']),('站_护栏',['rail']),('站_雨棚_西',['cw']),('站_雨棚_西瓦',['cw_tiles']),('站_雨棚_中间',['ci[ns]']),('站_雨棚_中间瓦',['ci[ns]_tiles']),('站_石阶',['well','sr[12]']),('站_石阶瓦',['sr[12]_tiles']),('站_电梯',['l[123]','l[123]_clear','lframe','lglow']),('站_天桥和楼梯',['bridge','st[12]']),('站_天桥瓦',['bridge_tiles']),('站_站房_原木和木板',['logs']),('站_站房_石脚和屋架',['hbase','hroof','lugr','tear']),('站_站房_窗玻璃和灯',['fglass','glow']),('站_站房瓦',['hroof_tiles','lugr_tiles','tear_tiles','coner_tiles']),('站_正门雨棚',['porch']),('站_正门雨棚瓦',['porch_tiles']),('站_木平台和大石阶',['deck']),('站_东边矮石墙',['ewall']),('站_花和蕨',['plants']),('站_月台上的东西',['things']),('站_铁轨',['track'])],
sea_st=[('站_月台_西',['west']),('站_月台_中间',['island']),('站_看海的平台',['head']),('站_护栏',['rail']),('站_雨棚_西',['cw','cw_roof']),('站_雨棚_中间',['ci','ci_roof']),('站_站房外面',['walls']),('站_站房_窗玻璃和灯',['fglass','glow']),('站_屋顶瓦',['hr_tiles','tower_tiles','bike_tiles','wc_tiles']),('站_正门雨棚',['porch','porch_clear']),('站_石拱挡土墙',['wall','swall']),('站_室外楼梯',['stair']),('站_电梯',['l1','l1_clear','lframe','lglow']),('站_车挡',['buf']),('站_停车场的棚',['solar']),('站_东边矮石墙',['ewall']),('站_花',['plants']),('站_椅子牌子和小东西',['things']),('站_铁轨',['track'])])
if K=='sea_st':
    # 站前广场的地面：石板、树坑、圆环、停车场。高度跟着坡走
    from shapely.geometry import Polygon,Point,LineString,box as _bx
    from shapely.ops import triangulate
    from shapely import constrained_delaunay_triangles as CDT
    c_=open('/tmp/t/c_海边车站.py').read();i_=c_.index('PL=[');exec(c_[i_:c_.index('def GROUND')])
    GZ=lambda z:-7.55-.85*min(1,max(0,(z-22)/16));gm=mesh('ground')
    def flat(g,c,dy,kd):
        for q in getattr(g,'geoms',[g]):
            if q.is_empty or q.geom_type!='Polygon' or q.area<.004:continue
            for band in range(8,62,2):                 # 每两米切一段，坡才平顺
                w=q.intersection(_bx(-60,band,90,band+2))
                for p in getattr(w,'geoms',[w]):
                    if p.is_empty or p.geom_type!='Polygon' or p.area<.002:continue
                    if len(p.exterior.coords)==5 and not p.interiors and abs(p.area-p.minimum_rotated_rectangle.area)<1e-6:
                        gm.quad([(a,GZ(b)+dy,b) for a,b in p.exterior.coords[:4]],c,kd,UP);continue
                    for t in CDT(p).geoms:gm.tri(np.array([(a,GZ(b)+dy,b) for a,b in t.exterior.coords[:3]]),UP,c,np.zeros((3,2)),kd)
    cir=lambda q:Point(LC).buffer(q,24);h=lambda s:col(s)
    rw=LineString([(27.4,44.8),(33,49),(39.6,50.7),(47.3,51.2)]).buffer(6.6,cap_style=2);pg=Polygon(PL).union(Point(LC).buffer(12.5)).union(rw.intersection(_bx(28,40,47,60)));pg=pg.buffer(7).buffer(-7).buffer(-.8).buffer(.8).difference(cir(9.9)).simplify(.03)
    pits=[_bx(x-1,z-1,x+1,z+1) for x,z in TREES]
    U=lambda a,b:(43.0+a*.9927+b*.1205,25.4-a*.1205+b*.9927)
    P1=Polygon([U(-.6,-.6),U(18.6,-.6),U(18.6,13.2),U(11.6,13.2),U(11.6,22),U(4,22),U(4,13.2),U(-.6,13.2)]);P2=Polygon([U(-.2,-.2),U(18.2,-.2),U(18.2,12.8),U(11.2,12.8),U(11.2,22),U(4.4,22),U(4.4,12.8),U(-.2,12.8)])
    rd=LineString([(33,49),(39.6,50.7),(47.3,51.2),(55.4,50.5),(63,48.6)]).buffer(4.3,cap_style=2)
    hole=cir(9.9).union(P1).union(rd)
    for p in pits:hole=hole.union(p)
    pa=pg.difference(hole);flat(pa,h('#c2b496'),-.012,.2)
    bands=[_bx(x0,18.4,x0+.8,37.4) for x0 in(-2.6,1.8)]
    r=np.random.RandomState(5)
    for i in range(-30,47):
        for j in range(8,60):
            x,z=i*1.0+(j%2)*.5,j*1.0;q=_bx(x+.004,z+.004,x+.996,z+.996)
            v=r.uniform(.94,1.05);cc=h('#e0d4ba')*v
            if not pa.intersects(q):continue
            q=q.intersection(pa)
            for b in bands:q=q.difference(b)
            flat(q,cc,0.,.35)
    for b in bands:
        x0,_,x1,_=b.bounds
        for j in range(19):flat(_bx(x0+.004,18.404+j,x1-.004,19.396+j).intersection(pa),h('#bbcac6')*r.uniform(.95,1.04),0.,.35)
    for x,z in TREES:
        o=_bx(x-1,z-1,x+1,z+1);i=_bx(x-.82,z-.82,x+.82,z+.82);flat(o.difference(i),h('#cdbf9f'),.01,.35);flat(i,h('#8d7a5e'),-.03,.2)
    flat(cir(9.9).difference(cir(9.6)).difference(rd),h('#d9ceb7'),.01,.35);flat(cir(9.6).difference(cir(3.5)),h('#94928e'),-.032,.2)
    for q in np.arange(3.6,9.5,.34):
        n=int(2*math.pi*q/.36)
        for t in range(n):
            a0=(t+.5*(int(q/.34)%2))/n*2*math.pi;w=.95*math.pi/n;p=[(LC[0]+(q+e)*math.cos(a0+g),LC[1]+(q+e)*math.sin(a0+g)) for e,g in((.01,-w),(.01,w),(.325,w),(.325,-w))];gm.quad([(a,GZ(b)-.02,b) for a,b in p],h('#adaba6')*r.uniform(.94,1.05),.35,UP)
    flat(cir(3.5).difference(cir(3.15)),h('#d9ceb7'),.10,.35);flat(cir(3.15),h('#9dbb74'),.08,.2)
    for t in range(48):
        a,b=[(LC[0]+3.5*math.cos(k*math.pi/24),LC[1]+3.5*math.sin(k*math.pi/24)) for k in(t,t+1)];gm.quad([(a[0],GZ(a[1])-.04,a[1]),(b[0],GZ(b[1])-.04,b[1]),(b[0],GZ(b[1])+.10,b[1]),(a[0],GZ(a[1])+.10,a[1])],h('#d9ceb7'),.35,unit((a[0]-LC[0],0,a[1]-LC[1])))
    flat(P1.difference(P2),h('#d9ceb7'),.01,.35);flat(P2,h('#a3a2a0'),-.02,.2)
    for q in range(5):flat(Polygon([U(q*4.5-.06,.2),U(q*4.5+.06,.2),U(q*4.5+.06,6),U(q*4.5-.06,6)]),h('#f3efe4'),-.012,.2)
    PART['sea_st'].append(('站_站前广场的地面',['ground']))
    w=lambda P,y=0:[[round(float(v),2) for v in(ROT(np.array([[x,GZ(z),z]],float))[0]+[6149.55,20.40,10849.54])] for x,z in P]
    json.dump(dict(说明='世界坐标 [X, 高, Z]，米',石板地外边=w(pg.exterior.coords),圆环中心=w([LC]),圆环路面外半径=9.6,圆环草地半径=3.15,停车场外边=w(P1.exterior.coords),树=w(TREES)+w([LC]),圆环出口接站前路的中线=w([(33,49),(39.6,50.7),(47.3,51.2),(55.4,50.5),(63,48.6)])),open(OUTD+'/../sea_ground.json','w'),ensure_ascii=False,indent=0)
if K=='old_st':
    from shapely.geometry import Polygon,Point,box as _bx
    from shapely import constrained_delaunay_triangles as CDT
    c_=open('/tmp/t/c_旧城车站.py').read();i_=c_.index('PL=[');exec(c_[i_:c_.index('def GROUND')])
    h=col;gm=mesh('ground');r=np.random.RandomState(5)
    G_=lambda x,z:min(1,max(0,(z-12.5)/(RE(x)-12.5)))*RH(x)*min(1,max(0,(x-27)/4))          # 东边的口慢慢接到街上
    def flat(gg,c,y,kd,cutup=True):
        for p in getattr(gg,'geoms',[gg]):
            if p.is_empty or p.geom_type!='Polygon' or p.area<.002:continue
            if cutup and p.area>2 and p.bounds[2]>27 and p.bounds[3]>12.5:
                flat(p.difference(_bx(27,12.5,50,30)),c,y,kd,False)
                for i in range(27,46):
                    for j in range(0,10):flat(p.intersection(_bx(i,12.5+j,i+1,13.5+j)),c,y,kd,False)
                continue
            Y=lambda a,b:y+G_(a,b)
            if len(p.exterior.coords)==5 and not p.interiors and abs(p.area-p.minimum_rotated_rectangle.area)<1e-6:gm.quad([(a,Y(a,b),b) for a,b in p.exterior.coords[:4]],c,kd,UP);continue
            for t in CDT(p).geoms:gm.tri(np.array([(a,Y(a,b),b) for a,b in t.exterior.coords[:3]]),UP,c,np.zeros((3,2)),kd)
    PLM=Polygon([(-41,-12.6),(44,-12.6)]+[(x,RE(x)) for x in(44,42,40,37.53,35.5,33.25)]+[(33.25,17.6),(-41,17.6)])
    house=_bx(-36.1,-12.1,-23.9,3.1).union(_bx(-24,-10.6,24,-.4)).union(_bx(23.9,-12.1,36.1,3.1)).union(_bx(-6.1,-11.1,6.1,3.1))
    ro=Polygon([(-37.5,8.2),(38,8.2),(42,10.5),(43,14),(43,19.5),(33.5,20),(33.5,14.5),(31.5,12),(-37.5,12)]).buffer(-.6).buffer(.6).intersection(Polygon([(-50,0),(60,0)]+[(x,RE(x)) for x in(60,44,42,40,37.53,35.5,33.,28.5,18.6,0,-50)]))
    bay=_bx(-37.5,12.,-10.2,16.9);pits=[_bx(x-1,z-1,x+1,z+1) for x,z in TREES];steps=_bx(-1.62,16.8,5.42,17.7)
    hole=house.union(ro.buffer(.25)).union(bay).union(steps)
    for p in pits:hole=hole.union(p)
    pa=PLM.difference(hole);flat(pa,h('#bdb095'),-.012,.2)
    for i in range(-42,46):
        for j in range(-13,20):
            x,z=i*1.0+(j%2)*.5,j*1.0;q=_bx(x+.006,z+.006,x+.994,z+.994)
            if pa.intersects(q):flat(q.intersection(pa),h('#d9ccb0')*r.uniform(.94,1.05),0.,.35)
    flat(ro.buffer(.25).difference(ro).difference(bay),h('#e2d8c2'),.0,.35);flat(ro,h('#94908a'),-.030,.2);ri=ro.buffer(-.03)
    for i in range(-110,130):
        for j in range(0,38):
            x,z=i*.36+(j%2)*.18,8.2+j*.32;q=_bx(x+.012,z+.012,x+.348,z+.308)
            if ri.contains(q):gm.quad([(a,G_(a,b)-.020,b) for a,b in q.exterior.coords[:4]],h('#b0aca4')*r.uniform(.94,1.05),.35,UP)
    flat(bay.difference(ro),h('#aaa69d'),-.020,.2)
    for i in range(7):x=-37.3+i*4.5;flat(_bx(x-.06,12.1,x+.06,16.8),h('#f3efe4'),-.012,.2)
    for x,z in TREES:
        o=_bx(x-1,z-1,x+1,z+1);i=_bx(x-.82,z-.82,x+.82,z+.82);flat(o.difference(i),h('#c9bb9d'),.01,.35);flat(i,h('#86745a'),-.03,.2)
    w=lambda P,y=0:[[round(float(v),2) for v in(ROT(np.array([[x,y+G_(x,z),z]],float))[0]+[9881.99,88.30,9859.27])] for x,z in P]
    json.dump(dict(说明='世界坐标 [X, 高, Z]，米',广场外边=w(PLM.exterior.coords),车走的小石块路外边=w(ro.exterior.coords,-.02),停车位外边=w(bay.exterior.coords,-.02),停车位分线=[w([(-37.3+i*4.5,12.1),(-37.3+i*4.5,16.8)],-.02) for i in range(7)],树=w(TREES),街边人行道_我们的=[[round(float(v),2) for v in(ROT(np.array([[x,yS(x)+.03,z]],float))[0]+[9881.99,88.30,9859.27])] for x,z in WP.simplify(.02).exterior.coords],广场台阶_下边和上边=w([(-1.2,17.0),(5.0,17.0),(5.0,20.06),(-1.2,20.06)])),open(OUTD+'/../old_ground.json','w'),ensure_ascii=False,indent=0)
    PART['old_st']=[('站_月台_一',['p1']),('站_月台_二',['p2']),('站_月台_三',['p3']),('站_护栏',['rail']),('站_大棚_铁架',['shed']),('站_大棚_玻璃',['shedglass']),('站_站房外面',['walls']),('站_站房_窗玻璃和灯',['fglass','glow']),('站_屋顶瓦',['[ew][12]_tiles']),('站_圆顶',['dome']),('站_正门雨棚',['porch','porch_clear']),('站_天桥和楼梯',['bridge']),('站_电梯',['l[012]','l[012]_clear','lframe','lglow']),('站_广场矮石墙和台阶',['swall','stair']),('站_街边人行道',['walk']),('站_站前广场的地面',['ground']),('站_花',['plants']),('站_椅子牌子和小东西',['things']),('站_铁轨',['track'])]
if K in('oas_st','lb_st'):exec(open('/tmp/t/'+K[:-3]+'glb.py').read())
for n,p in PART[K]:glb(n,S(*p))
LM_=sorted({re.sub('_(玻璃|灯)$','',k) for k in M if k.startswith('lm_')})
os.makedirs(OUTD+'/../动',exist_ok=True);_od=OUTD;OUTD=OUTD+'/../动'
for k in LM_:glb(k[3:],S(k+'(_玻璃|_灯)?'))
OUTD=_od;FL_=[]
def lmv(k):          # 滑开的方向一定是离开另一扇门
    v=ROT(np.array([LMOVE[k]],float))[0];o=k.replace('右','!').replace('左','右').replace('!','左');c=lambda q:ROT(M[q].arrays()[0].reshape(-1,3)).mean(0)
    if v@(c(k)-c(o))<0:v=-v;FL_.append(k)
    return [round(float(q),3) for q in v]
json.dump({k[3:]:lmv(k) if k in LMOVE else None for k in LM_},open(OUTD+'/../lift_move.json','w'),ensure_ascii=False)
print('滑动方向改过',FL_);print('没放进去的',sorted(k for k,x in M.items() if x.v and k not in USED))
O=dict(forst=(3988,76.80,7840),sea_st=(6149.55,20.40,10849.54),old_st=(9881.99,88.30,9859.27),oas_st=(14228,85.95,8192),lb_st=(21290,15.50,7580))[K]
def W(q):v=ROT(np.array([q[:3]],float))[0];return [round(float(v[i]+O[i]),2) for i in range(3)]
print('SIGN',[(W(q),q[3]) for q in SIGNS]);print('CLOCK',[(W(q),q[3]) for q in CLOCKS]);print('BOARD',W(SB))

exec(open('/tmp/t/packdata.py').read())
if os.path.exists('/tmp/t/'+K[:-3]+'pack.py'):exec(open('/tmp/t/'+K[:-3]+'pack.py').read())
if K=='oas_st':
    for i,hh in enumerate((6.4,5.4,7.2,6.0)):M.clear();WD=mesh('wood');palm(0.,0.,0.,hh,i*7+1,1.);glb(f'件_椰枣树_{i+1}',list(M.values()))
