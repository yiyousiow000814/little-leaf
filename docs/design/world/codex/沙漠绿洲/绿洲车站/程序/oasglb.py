# glb_st.py oas_st 用：院子和广场的地面、椰枣树的位置、分成哪些模型
from shapely.geometry import Polygon,Point,box as _bx
from shapely import constrained_delaunay_triangles as CDT
gm=mesh('ground');r=np.random.RandomState(5);h=col
def flat(gg,c,Y,kd):
    for p in getattr(gg,'geoms',[gg]):
        if p.is_empty or p.geom_type!='Polygon' or p.area<.0015:continue
        if len(p.exterior.coords)==5 and not p.interiors and abs(p.area-p.minimum_rotated_rectangle.area)<1e-6:gm.quad([(a,Y(a),b) for a,b in p.exterior.coords[:4]],c,kd,UP);continue
        for t in CDT(p).geoms:gm.tri(np.array([(a,Y(a),b) for a,b in t.exterior.coords[:3]]),UP,c,np.zeros((3,2)),kd)
def slabs(x0,x1,z0,z1,s,c,Y,area):
    for j in range(int((z1-z0)/s+.99)):
        for i in range(int((x1-x0)/s)+2):
            x=x0+(i-(j%2)*.5)*s;a,b=max(x,x0)+.006,min(x+s,x1)-.006
            if b-a<.02:continue
            q=_bx(a,z0+j*s+.006,b,min(z0+(j+1)*s,z1)-.006)
            if area.intersects(q):flat(q.intersection(area),h(c)*r.uniform(.94,1.05),Y,.35)
cir=lambda q:Point(0,12).buffer(q,24);Y0_=lambda d:(lambda x:d);YU=lambda d:(lambda x:UPY+sq(x)+d)
hs=_bx(-24.6,1.5,-9.4,12.6).union(_bx(9.4,1.5,24.6,12.6));yd=_bx(-29.8,.3,40,17.2).difference(hs).difference(cir(3.1))
for x,z in((6.6,14.),(-6.6,14.),(27.6,9.),(-27.6,9.)):yd=yd.difference(Point(x,z).buffer(.85))
flat(yd,h('#c9ab7c'),Y0_(-.012),.2);slabs(-29.8,40,.3,17.2,.8,'#e6d0a4',Y0_(0.),yd)
for a,b,c in((3.1,2.98,'#b98f62'),(2.98,2.62,'#7fb0b2'),(2.62,2.5,'#b98f62')):flat(cir(a).difference(cir(b)),h(c),Y0_(.0),.35)
flat(cir(2.5).difference(cir(.9)),h('#b99a6c'),Y0_(-.012),.2)
for i in range(24):
    t0,t1=i*PI/12+.012,(i+1)*PI/12-.012;e=lambda q,t:(q*math.sin(t),12+q*math.cos(t));flat(Polygon([e(1.,t0),e(2.49,t0),e(2.49,(t0+t1)/2),e(2.49,t1),e(1.,t1)]),h('#ecd9b0')*r.uniform(.96,1.04),Y0_(0.),.35)
pv=_bx(-40.5,20.75,38,29).difference(_bx(-39.5,17,-34.5,21.45))
for x in(-8.6,8.6,-32.,33.):pv=pv.difference(Point(x,26.9).buffer(1.05))
for a in(_bx(-41,20,26,30),_bx(26,20,40,30)):flat(pv.intersection(a),h('#c9ab7c'),YU(-.012),.2)
bd=[_bx(-40.5,z0,38,z0+.34) for z0 in(21.5,23.7)];rest=pv.difference(_bx(-2.6,20,2.6,29.1))
for b in bd:rest=rest.difference(b)
slabs(-40.5,38,20.75,29,.8,'#e3cb9e',YU(0.),rest);slabs(-2.5,2.5,20.75,29,.5,'#ecd9b0',YU(0.),pv.intersection(_bx(-2.5,20,2.5,29)))
for b in bd:
    for i in range(-41,38):flat(b.intersection(_bx(i+.005,20,i+.995,30)).intersection(pv).difference(_bx(-2.6,20,2.6,29.1)),h('#8fb6b2')*r.uniform(.96,1.04),YU(0.),.35)
w=lambda P:[[round(14228-x,2),round(85.95+y,2),round(8192-z,2)] for x,y,z in P]
PM=[(-8.6,26.9,1.),(8.6,26.9,1.05),(-32,26.9,.95),(33,26.9,1.),(44,8,1.1),(48,14,.9),(-38,8,1.),(-46,5,1.1),(-46,24,.95),(46,24,1.),(-30,-47,1.),(-12,-50,1.1),(10,-46,.95),(26,-49,1.05),(48,-47,1.),(-52,-46,1.05),(-20,-60,1.),(34,-62,1.1),(0,-70,1.)]
json.dump(dict(说明='世界坐标 [X, 高, Z]，米',院子外边=w([(-30,0,.3),(40,0,.3),(40,0,17.2),(-30,0,17.2)]),广场外边=w([(x,UPY+sq(x),z) for x,z in((-40.5,20.7),(26,20.7),(38,20.7),(38,29),(26,29),(-40.5,29))]),椰枣树=[dict(位置=[round(14228-x,2),round(8192-z,2)],大小=round(s_*1.05,2),用第几棵=int(abs(x*3+z*7))%4+1,在='广场石圈里，树脚高 '+str(round(85.95+UPY+sq(x),2)) if 26<z<28 else '沙地上，树脚跟着地面') for x,z,s_ in PM]),open(OUTD+'/../oas_ground.json','w'),ensure_ascii=False,indent=0)
PART['oas_st']=[('站_月台_一',['p1']),('站_月台_二',['p2']),('站_月台_三',['p3']),('站_护栏',['rail']),('站_布棚',['cloth']),('站_木柱和木梁',['wood']),('站_土墙',['walls','tile']),('站_圆顶',['dome']),('站_窗玻璃和灯',['fglass','glow']),('站_宽台阶和坡道',['steps']),('站_土桥楼梯和电梯塔',['bridge','lframe']),('站_楼梯的踏步',['bstep','sstep']),('站_土桥的木格和门',['bwood']),('站_土桥的玻璃和灯',['bglass','bclear','bglow','lglow']),('站_院子和广场的地面',['ground']),('站_花',['plants']),('站_院子的椰枣树叶',['palm']),('站_椅子牌子和小东西',['things']),('站_铁轨',['track'])]
