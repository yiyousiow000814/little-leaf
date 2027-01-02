import json,glob
P=json.load(open('src_sea/pack.json'));G=json.load(open('src_sea/signs.json'));O=[6149.55,20.40,10849.54]
EN=[('月台_西','platform_west',1,0),('月台_中间','platform_middle',1,0),('看海的平台','sea_terrace',1,0),('护栏','railings',1,0),('栏杆影','rail_cast',1,0),('雨棚_西','canopy_west',1,0),('雨棚_西瓦','canopy_west_roof',1,120),('雨棚_中间','canopy_middle',1,0),('雨棚_中间瓦','canopy_middle_roof',1,120),('石拱挡土墙','stone_wall',1,0),('室外楼梯','outdoor_stairs',0,0),('电梯','lift_shafts',0,0),('车挡','buffers',0,0),('站房外面','houses',1,0),('屋顶瓦','house_tiles',1,120),('正门雨棚','porch',0,0),('正门雨棚的细梁','porch_bars',0,0),('停车场的棚','solar_roof',0,0),('站前广场的地面','square',1,0),('东边矮石墙','east_wall',1,0),('月台上的东西','things',1,160),('花和叶子','plants',1,100),('铁轨','track',1,0),('灯罩','lanterns',0,120),
('大厅的底','hall_lining',1,0),('大厅楼梯','hall_stairs',1,0),('大厅家具','hall_furniture',1,90),('售票处','ticket_office',0,70),('寄物走廊的底','passage_lining',0,0),('寄物走廊家具','passage_furniture',0,70),('候车室的底','waiting_lining',0,0),('候车室家具','waiting_furniture',0,70),('书店的底','shop_lining',0,0),('书店家具','shop_furniture',1,70),('屋里的灯','hall_lamps',0,90)]
IN=('大厅的底','大厅楼梯','大厅家具','售票处','寄物走廊的底','寄物走廊家具','候车室的底','候车室家具','书店的底','书店家具','屋里的灯')
parts=[dict(src='站_'+k,file=e,name=k,split=bool(s),far=f,near=0,solid=k=='电梯',indoor=k in IN) for k,e,s,f in EN]+[dict(src='站_远看的瓦',file='tiles_far',name='远看的瓦',split=False,far=0,near=120,solid=False)]
INK='#2f5a6b';S=[]
def sg(t,p,yaw,h,c=INK,b=None):S.append([t,*p,yaw,h,c]+([b] if b else []))
b=G['board'];sg('海 边 车 站',[round(b[0]-.052,3),round(b[1]+.10,3),b[2]],-90,.60,INK,[5.3,.80,.10]);sg('Seaside Station',[round(b[0]-.052,3),round(b[1]-.29,3),b[2]],-90,.15)
e=G['shop'];sg('明信片和旧书',[round(e[0]-.004,3),e[1],e[2]],-90,.29,INK,[4.1,.42,0])
for x,y,z,s in G['signs']:
    for t,dy,h in(('海边车站',.055,.22),('Seaside Station',-.088,.08)):sg(t,[x,round(y+dy,3),z],-90 if s>0 else 90,h,INK,[2.05,.44,.055] if h==.22 else None)
for t,x,y,z,a,h,*q in G['sign3']:sg(t,[x,y,z],{0:-90,90:0,-90:180,180:90}[a],abs(h),q[0] if q else INK if h>0 else '#fbf3e0')          # a：设计里朝广场 0、朝尽头 90、朝轨道 180、朝车来的方向 -90
import math
C=[[round(c[0]+c[4]*.014,3),c[1],round(c[2]+c[6]*.014,3),round(math.degrees(math.atan2(c[4],c[6]))),c[3]] for c in G['clocks']]
M=json.load(open('src_sea/lift_move.json'));pt=P['点'];sl=lambda i:{k:v for k,v in M.items() if k.startswith(f'{i}_') and v}
LF=[dict(id=i,at=pt[f'电梯{i}'],a=[-1,0],b=[1,0],face=1.11,w=.92,rise=7.5,top=t,mirror=True,rope=True,slide=sl(i)) for i,t in((1,10.1),(2,10.24))]
GL=[[p[0],round(p[1]-.25,3),p[2],.3,6.] for p in P['灯罩']]+[[round(p[0],3),round(p[1]-.3,3),round(p[2],3),.26,5.5] for p in P['吊灯'][::3]]
LC_={'石':'#cfc3a8','漆白':'#f3efe2','漆蓝':'#4d8fa3','铜':'#c98f5a','光_透镜':'#fff3d6','光_芯':'#fff0cc'}
json.dump(dict(id='sea',facade=1.0,shade_tint=[1.04,1.08,1.24],grained=.5,calm=.5,name='海边车站',origin=O,along=2,parts=parts,lamp=dict(src='海边小镇_大街和海边_低',at=G['lamps'],h=3.1,colors=LC_,color='#ffe0a8',energy=.5,range=9.),glow=GL,signs=S,clocks=C,lifts=LF,ballast=P['碎石'],tactile=P['盲道'],things=P['盒子_东西']),open('cfg_sea.json','w'),ensure_ascii=False)
