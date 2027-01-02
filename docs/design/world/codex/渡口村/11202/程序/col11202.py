import sys,glob,os,csv,numpy as np;sys.path.append('/tmp/x')
from cmp import acc
from gl import rd
N=dict(mq_plaster='灰泥、地面、草',mq_stone='石头',mq_wood='木',mq_paint='上漆的木和铁',mq_tile='红陶瓦',mq_metal='铁件',mq_leaf='叶子')
T=dict(house_body='房子',house_roof='屋顶',door_M1='前门',door_M2='后门',door_lamp='门灯',front_steps='门前石阶',stair_rail='石阶栏杆',pavement='人行道石板',kerb='路沿石',front_paving='门里的石板',bay_paving='车位石板',drain='排水沟',front_wall='矮墙',small_gate_posts='小门门柱',car_gate_posts='大门门柱',left_wall='左边的墙',right_wall='右边的院墙',bay_walls='车位的挡土墙',yard_step_wall='右角高低差的矮墙',yard_step_rail='右角栏杆',bay_rail='车位后面的栏杆',car_gate='推拉大门',gate_track='大门的轨道',gate_guide='大门的导轮',small_gate='小院门',flower_box='窗下花箱',fish_creel_1='鱼篓大',fish_creel_2='鱼篓小',rope_coil='麻绳',net='晾着的渔网',bench='长凳',rain_barrel='雨水桶',planting='灌木',front_grass='草地',back_ground='院子后面的草地')
h=lambda c:'#'+''.join('%02x'%round(255*min(1,max(0,(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055)))) for v in c[:3])
W=csv.writer(open('/mnt/project-files/story/渡口村11202门前/图纸/色号.csv','w',encoding='utf-8-sig',newline=''));W.writerow('文件 部位 材料 最浅 主要 最深'.split());n=0
for k,t in T.items():
    f=f'/tmp/f2/maiqiu_houses/house_11202/{k}.glb'
    if not os.path.exists(f):print('没有',k);continue
    j,b=rd(f);D={}
    for m in j['meshes']:
        for p in m['primitives']:
            if 'COLOR_0' in p['attributes']:D.setdefault(j['materials'][p['material']]['name'],[]).append(acc(j,b,p['attributes']['COLOR_0'])[acc(j,b,p['indices']).astype(int).ravel()][:,:3])
    for m,c in sorted(D.items()):
        c=np.concatenate(c);l=c@[.2126,.7152,.0722];o=np.argsort(l);q=lambda a:c[o[int(a*(len(o)-1))]];W.writerow([k+'.glb',t,m,h(q(.95)),h(q(.5)),h(q(.05))]);n+=1
print(n,'行')
