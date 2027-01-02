import json,glob
P=json.load(open('src_forest/pack.json'));G=json.load(open('src_forest/signs.json'));O=[3988,76.80,7840]
EN=[('月台_西','platform_west',1,0),('月台_中间','platform_middle',1,0),('护栏','railings',1,0),('雨棚_西','canopy_west',1,0),('雨棚_西瓦','canopy_west_tiles',1,120),('雨棚_中间北','canopy_north',1,0),('雨棚_中间北瓦','canopy_north_tiles',1,120),('雨棚_中间南','canopy_south',1,0),('雨棚_中间南瓦','canopy_south_tiles',1,120),('石阶','stone_stairs',0,0),('石阶瓦','stone_stairs_tiles',0,120),('电梯','lift_shafts',0,0),('天桥','bridge',0,0),('天桥瓦','bridge_tiles',0,120),('站房外面','houses',1,0),('站房瓦','house_tiles',1,120),('门廊','porch',0,0),('门廊瓦','porch_tiles',0,120),('木平台','deck',1,0),('小广场的地砖','plaza_paving',1,0),('东边矮石墙','east_wall',1,0),('花和蕨','plants',1,100),('月台上的东西','things',1,160),('大树','oak',0,0),('大树叶','oak_leaves',0,0),('大树影','oak_shade',0,0),('等车的东西','waiting_things',0,90),('铁轨','track',1,0),('灯罩','lanterns',0,120),
('大厅的底','hall_lining',1,0),('屋里的木墙','log_walls_inside',1,0),('大厅家具','hall_furniture',1,90),('茶屋的底','tea_lining',0,0),('茶屋家具','tea_furniture',0,70),('行李房的底','luggage_lining',0,0),('行李房家具','luggage_furniture',0,70),('小圆厅','signal_room',0,90),('屋里的灯和火','hall_lamps',0,90)]
import os;EN=[e for e in EN if os.path.exists('src_forest/站_'+e[0]+'.glb')]          # 没出的件先不放
IN=('大厅的底','屋里的木墙','大厅家具','茶屋的底','茶屋家具','行李房的底','行李房家具','小圆厅','屋里的灯和火')
parts=[dict(src='站_'+k,file=e,name=k,split=bool(s),far=f,near=0,solid=k=='电梯',indoor=k in IN) for k,e,s,f in EN]+[dict(src='站_远看的瓦',file='tiles_far',name='远看的瓦',split=False,far=0,near=120,solid=False)]
INK='#4f3a28';S=[]
def sg(t,p,yaw,h,c=INK,b=None):S.append([t,*p,yaw,h,c]+([b] if b else []))
b=G['board'];sg('森林车站',[round(b[0]-.056,3),b[1],b[2]],-90,.60,INK,[4.5,.84,0])
e=G['exit'];sg('出口',[round(e[0]+.032,3),e[1],e[2]],90,.27,INK,[2.4,.48,0])
for x,y,z,s in G['signs']:
    for t,dy,h in(('森林车站',.055,.22),('Forest Station',-.088,.08)):sg(t,[x,round(y+dy,3),z],-90 if s>0 else 90,h,INK,[2.05,.44,.055] if h==.22 else None)
for t,x,y,z,a,h in G['sign3']:sg(t,[x,y,z],0 if a=='x' else -90,h,INK)          # a：在设计坐标里朝 x 还是朝 z
import math
C=[[round(c[0]+c[4]*.014,3),c[1],round(c[2]+c[6]*.014,3),round(math.degrees(math.atan2(c[4],c[6]))),c[3]] for c in G['clocks']]
M=json.load(open('src_forest/lift_move.json'));pt=P['点'];sl=lambda i:{k:v for k,v in M.items() if k.startswith(f'{i}_') and v}
LF=[dict(id=1,at=pt['电梯1'],a=[-1,0],b=[1,0],face=1.11,w=.92,rise=3.9,top=6.45,mirror=False,rope=True,slide=sl(1))]+[dict(id=i,at=pt[f'电梯{i}'],a=[0,-1],b=[0,-1],face=1.11,w=.92,rise=5.55,top=8.0,mirror=True,rope=True,slide=sl(i)) for i in(2,3)]
GL=[[p[0],round(p[1]-.25,3),p[2],.3,6.] for p in P['灯罩']]+[[round(p[0],3),round(p[1]-.35,3),round(p[2],3),.28,5.] for p in P['吊灯'][::2]]
json.dump(dict(id='forest',name='森林车站',origin=O,along=2,parts=parts,lamp=dict(src='森林小镇_街上_低',at=G['lamps'],h=3.1,colors={'石':'#c6c6b2','木':'#8a6650','铜':'#b98a5a','光_蜜':'#ffe2a0'},color='#ffe0a8',energy=.5,range=9.),glow=GL,signs=S,clocks=C,lifts=LF,ballast=P['碎石'],tactile=P['盲道'],things=P['盒子_东西']),open('cfg_forest.json','w'),ensure_ascii=False)
