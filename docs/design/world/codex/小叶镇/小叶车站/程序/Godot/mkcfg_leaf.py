import json,glob
P=json.load(open('src_leaf/pack.json'));O=[9333,65.10,7115];EN={'月台_西':'platform_west','西边人行道':'walk_west','西边人行道栏杆':'walk_west_rail','西边人行道花':'walk_west_flowers','月台_中间':'platform_middle','月台_货运':'platform_goods','护栏':'railings','栏杆影':'rail_cast','东边护栏':'railings_east','石拱挡土墙':'arches','东边石拱墙':'arches_east','雨棚_西月台北段':'canopy_wn','雨棚_西月台南段':'canopy_ws','雨棚_中间月台北段':'canopy_mn','雨棚_中间月台南段':'canopy_ms','天桥厅':'bridge_hall','楼梯_西':'stairs_west','楼梯_中间':'stairs_middle','电梯':'lift_shafts','站房外面':'hall','站房里面的底':'hall_lining','站房瓦':'hall_tiles','站房家具':'hall_furniture','天桥厅家具':'bridge_furniture','东口里面':'east_lining','东口':'east_hall','东口瓦':'east_tiles','东口小广场':'forecourt','货棚':'sheds','货棚瓦':'shed_tiles','南天桥':'south_bridge','铁轨':'track','花和藤':'plants','月台上的东西':'things'}
far={'花和藤':100,'西边人行道花':100,'月台上的东西':160,'站房瓦':120,'东口瓦':120,'货棚瓦':120,'站房家具':90,'天桥厅家具':90};solid={'站房里面的底','石拱挡土墙','东边石拱墙','天桥厅','站房外面','东口','东口小广场','货棚','电梯'}
parts=[dict(src='站_'+k,file=e,name=k,split=k[:2] in('月台','护栏','东边','石拱','雨棚','铁轨','花和','站房','南天','西边') ,far=far.get(k,0),near=0,solid=k in solid,indoor=k in('站房里面的底','站房家具','东口里面')) for k,e in EN.items()]+[dict(src='站_远看的瓦',file='tiles_far',name='远看的瓦',split=False,far=0,near=120,solid=False)]
L=lambda x,y,z:[round(x-O[0],3),round(y-O[1],3),round(z-O[2],3)]
lamps=[L(9312.4,65.1,z) for z in(7064,7153,7163)]+[L(x,65.25,z) for x,z in((9333.3,7064),(9333.5,7158),(9333.8,7195))]+[L(9308.5,70.1,z) for z in(7059,7072)]+[L(9370.0,70.57,7094.5),L(9372.5,70.17,7123.6)]
INK='#4a6b58';S=[]
def sg(t,x,y,z,yaw,h,c=INK,b=None):S.append([t,*L(x,y,z),yaw,h,c]+([b] if b else []))
sg('小叶车站 东口',9369.4,74.28,7109,90,.62,INK,[7.3,.86,0]);sg('小叶车站 东口',9361.2,73.76,7100.9,180,.46,INK,[5.7,.58,0]);sg('小叶车站 东口',9361.2,73.76,7117.1,0,.46,INK,[5.7,.58,0]);sg('小叶车站',9304.6,75.08,7077.9,180,.72,'#fbf6ea');sg('小叶车站',9304.6,75.08,7152.1,0,.72,'#fbf6ea')
sg('小叶车站',9333-39.9-.123,74.23,7115,-90,.44,INK,[4.8,.64,0])
for t_,u_ in(('售票 1',-17.2),('售票 2',-14.6)):sg(t_,9333-(30.78-.16),72.55,7115+u_,90,.17,INK,[2.0,.22,0])
G=json.load(open('src_leaf/signs.json'))
for x,y,z,s in G['signs']:
    for t,dy,h in(('小叶车站',.055,.22),('Little Leaf Station',-.088,.08)):S.append([t,x,round(y+dy,3),z,90 if s<0 else -90,h,INK]+([[2.0,.41,.055]] if h==.22 else []))
sg('线 路 图',9333-22.2-.03,72.93,7115+3.1,-90,.15,INK)
import signfit;signfit.fit(S,['src_leaf/站_东口.glb','src_leaf/站_站房外面.glb','src_leaf/站_月台上的东西.glb','src_leaf/站_站房家具.glb'])
C=[[x,y,round(z+s*.079,3),0 if s>0 else 180,.27] for x,y,z in G['clocks'] for s in(-1,1)]
C.append([round(-22.2-.112,3),8.66,-4.72,-90,.44])
M=json.load(open('src_leaf/lift_move.json'));pt=P['点'];LF=[dict(id=i,at=at,a=[0,-1],b=[0,1],face=1.11,w=.92,rise=5.0-at[1],top=7.85-at[1],mirror=False,rope=True,slide={k:v for k,v in M.items() if k.startswith(f'{i}_') and v}) for i,at in((1,pt['电梯西']),(2,pt['电梯中']))]
GL=[[p[0],p[1]-.25,p[2],.35,6.] for p in P['灯罩']]+[[-28.4,8.3,z,.3,11.] for z in(-24,0,24)]+[[-36.3,8.2,0,.25,6.],[-39.3,8.2,0,.3,5.]]+[[39.,8.4,-6,.35,6.]]
for t,x,y,z,a,h,*q in G['sign3']:S.append([t,round(x,3),round(y,3),round(z,3),{0:-90,180:90,90:0,-90:180}[round(a)],abs(h),q[0] if q else INK])
json.dump(dict(id='leaf',shade_tint=[1.07,1.04,1.03],grained=.5,calm=.5,name='小叶车站',origin=O,along=2,parts=parts,lamp=dict(src='小叶镇_大街_低',at=lamps,h=3.55,colors={'石':'#a39f9c','铁':'#2c5a40','光_芯':'#ffe9bf','光_叶':'#dfe6a0','光_滴':'#fff0cc'},color='#ffe6b8',energy=.5,range=9.),glow=GL,signs=S,clocks=C,lifts=LF,ballast=P['碎石'],tactile=P['盲道'],things=P['盒子_东西'],marks=[['街树_1',*L(9369.3,70.70,7097.4)],['街树_2',*L(9371.4,70.30,7123.2)]]+[['街树_%d'%(i+3),*L(9333+x,65.1+y,7115+z)] for i,(x,z,y) in enumerate(json.load(open('/tmp/t/walk_trees.json')))]),open('cfg_leaf.json','w'),ensure_ascii=False)
