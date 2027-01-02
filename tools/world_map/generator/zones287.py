# shopping areas the user agreed to on 2026-12-26: per town (core, transition), from the two sketches in 分区草图
import pickle,sys
from shapely.geometry import box,Point,Polygon
from shapely.ops import unary_union
ZT287=[('枫林城',24730,6800,620,[(24690,6690,200),(24820,7120,115)]),('星川',25400,10350,620,[(25610,10220,250),(25118,10560,170)]),('白鹤城',25900,11950,480,[(26170,12010,160)]),('灯河港',23850,13280,400,[(23900,13250,130)]),('樱花小镇',21370,12880,430,[(21410,13000,145)]),('旧城区',10230,10230,430,[(10130,10205,135)]),('海边小镇',6480,11290,360,[(6470,11360,125)]),('沙漠绿洲',14000,7780,360,[(13920,7700,130)]),('森林小镇',3430,7700,330,[(3450,7680,105)]),('云端城市',14120,3080,330,[(14020,3040,105)])]
def zones(BL,RDS):
    o={}
    for t,cx,cy,R,Cs in ZT287:
        Z=box(cx-R,cy-R,cx+R,cy+R);B=[b['g'] for b in BL if b['g'].area>45 and b['g'].intersects(Z)];RD=[r for r in RDS if not r.get('gone') and r['c'] not in('path','trail','ghost','track') and r['l'].intersects(Z)]
        res=unary_union([g.simplify(.3).buffer(32,quad_segs=4) for g in B]).buffer(-20);core=unary_union([r['l'].intersection(Point(x,y).buffer(rr)).buffer(30) for x,y,rr in Cs for r in RD]).buffer(28).buffer(-28).intersection(res.buffer(8));core=unary_union([q for q in getattr(core,'geoms',[core]) if q.area>3000]);o[t]=(core,core.buffer(55).intersection(res).difference(core))
    C=Polygon([(8898,7068),(8955,7050),(8985,7040),(8998,6985),(9010,6955),(9050,6925),(9110,6920),(9170,6972),(9225,7020),(9262,7050),(9283,7110),(9268,7165),(9205,7215),(9140,7215),(9060,7205),(9010,7165),(8898,7160)]).buffer(14).buffer(-7)
    M=Polygon([(8800,7060),(8880,7045),(8925,7020),(8950,6950),(8890,6845),(8860,6760),(8990,6745),(9080,6860),(9170,6930),(9245,6985),(9290,7050),(9290,7170),(9210,7260),(9130,7300),(9020,7300),(8960,7270),(8985,7190),(8800,7180)]).buffer(14).buffer(-7).union(C)
    # four single rows of shops inside the homes areas
    for n,x,y,r in(('新苗大街',8720,6600,70),('学堂坡',8545,6860,75),('公园路',8590,7240,65),('站前街',8650,7118,75)):
        l=[q['l'] for q in RDS if q.get('n')==n and not q.get('gone') and q['l'].distance(Point(x,y))<r]
        if l: C=C.union(unary_union(l).intersection(Point(x,y).buffer(r)).buffer(19))
    o['小叶镇']=(C,M.difference(C));return o
