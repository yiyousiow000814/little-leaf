import json,math
P=json.load(open('src_oasis/pack.json'));K=json.load(open('src_oasis/keep.json'));O=[14228,85.95,8192]
EN=[('月台_一','platform_1',1,0),('月台_二','platform_2',1,0),('月台_三','platform_3',1,0),('护栏','railings',1,0),('栏杆影','rail_cast',1,0),('布棚','awnings',1,0),('木柱和木梁','timber',1,0),('土墙','walls',1,0),('圆顶','domes',0,0),('门窗','doors_windows',0,0),('屋里的墙','rooms',1,0),('屋里的墙_洗手间','rooms_wc',0,0),('屋里的地','rooms_floor',0,0),('桥里的花砖和线脚','bridge_tiles',1,70),('桥里的墙','bridge_walls',1,0),('桥里的座位和花槽','bridge_seats',1,60),('屋里家具','furniture',1,90),('洗手间的花砖','wc_tiles',1,40),('洗手间外面的花砖','wc_front',1,70),('墙上的雕花边','arch_trim',1,90),('屋里的线脚和花砖','rooms_trim',1,60),('地上的花砖','floor_tiles',1,80),('镜子','mirrors',0,30),('灯罩','lamp_shades',0,0),('宽台阶和坡道','steps',1,0),('土桥楼梯和电梯塔','bridge',1,0),('楼梯的踏步','treads',0,0),('土桥的木格和门','bridge_timber',1,0),('土桥的玻璃和灯','bridge_panes',0,0),('院子和广场的地面','paving',1,0),('花','flowers',1,90),('椰枣树叶','palm_leaves',0,0),('椅子牌子和小东西','things',1,160),('铁轨','track',1,0)]
IN=('洗手间的花砖','屋里的线脚和花砖','镜子','屋里的墙','屋里的墙_洗手间','屋里的地','屋里家具')
parts=[dict(src='站_'+k,file=e,name=k,split=bool(s),far=f,near=0,solid=k in('土墙','土桥楼梯和电梯塔'),indoor=k in IN,cloth=k=='布棚') for k,e,s,f in EN]
FD=170          # 过了这个距离换成远看版（far_glb.py 出的），人走近才是细的
FARV=('月台_一','月台_二','月台_三','宽台阶和坡道','院子和广场的地面','土墙','土桥楼梯和电梯塔','木柱和木梁','布棚','铁轨','土桥的木格和门')
for q in list(parts):
    if q['name'] in FARV:q['far']=FD;parts.append(dict(q,src='站_远看_'+q['name'],file=q['file']+'_far',name='远看_'+q['name'],far=0,near=FD,solid=False))
for q in parts:
    if q['name'] in('屋里的墙','屋里的墙_洗手间','屋里的地','桥里的墙','楼梯的踏步'):q['far']=200
    if q['name'] in('护栏','栏杆影'):q['far']=260
L=lambda x,y,z:[round(x-O[0],3),round(y-O[1],3),round(z-O[2],3)]
lamps=[[x-O[0],0.,z-O[2]] for x,z in((14283,8193.2),(14258.2,8192.28),(14197,8193.2),(14185,8193.2),(14173,8193.2),(14288,8206.2),(14282,8206.2),(14178,8206.2),(14168,8206.2),(14288,8225.8),(14282,8225.8),(14178,8225.8),(14168,8225.8))]+[[x-O[0],-.03,z-O[2]] for x,z in((14238.8,8176.4),(14217.2,8176.4),(14254.5,8177.5),(14201.5,8177.5))]+[[x-O[0],1.42,z-O[2]] for x,z in((14255,8169.4),(14241.5,8169.4),(14214.5,8169.4),(14200,8169.4))]
lamps=[[round(v,3) for v in p] for p in lamps];json.dump(lamps,open('cfg_oasis_lamps.json','w'))
INK='#4a3526';S=[]
def sg(t,p,yaw,h,c=INK,b=None):S.append([t,*[round(v,3) for v in p],yaw,h,c]+([b] if b else []))
sg('绿 洲 车 站',[0,5.88,-8.164],180,.60)
for x,y,z,s in K['SIGNS']:
    for t,dy,h in(('绿洲车站',0.,.25),):sg(t,[-x,y+dy,-z],180 if s>0 else 0,h)
for t,x,y,z,a,h,*q in K['SIGN3']:sg(t,[-x,y,-z],(round(a)+180)%360,abs(h),q[0] if q else INK)
C=[]
for x,y,z,r in K['CLOCKS']:
    if r<.4:
        cx=round(x+.08) if abs(x-round(x+.08)+.08)<.02 else round(x-.08);d=1 if x>cx else -1;C.append([round(-x-d*.014,3),y,-z,-90*d%360 if d>0 else 90,r])
    else:o=1 if z>4 else -1;C.append([-x,y,round(-z-o*.02,3),180 if o>0 else 0,r])
M=json.load(open('src_oasis/lift_move.json'))
LF=[dict(id=i,at=[47.03,0,z],a=[0,d],b=[-1,0],face=1.49,w=1.10,rise=5.495,top=7.9,mirror=True,rope=True,slide={k:v for k,v in M.items() if k.startswith(f'{i}_') and v}) for i,z,d in((1,1.75,1),(2,14.2,-1),(3,31.9,-1))]
GL=[[p[0],round(p[1]-.2,3),p[2],.3,6.] for p in P['灯罩'] if p[3]>.325]+[[-17,3.5,-7,.42,9.],[17,3.5,-7,.38,8.]]+[[p[0],round(p[1]-.2,3),p[2],.26,5.] for p in P['桥灯'] if p[1]>4]+[[x,3.95,-25.4,.28,7.] for x in(-27,-19,19,27)]
MR=dict(split=-19.5,lo=[[34.8,1.456,-21.06],[34.8,1.456,-19.46]],hi=[[39.2,3.97,-19.54],[36.985,3.97,-17.74]],eye=[[35.75,2.95,-20.3],[35.6,2.95,-18.45]])
json.dump(dict(mirrors=MR,id='oasis',shade_tint=[1.16,1.03,1.07],cloth_tint=[1.62,1.46,1.34],grained=.5,calm=.5,name='绿洲车站',origin=O,along=0,parts=parts,lamp=dict(src='沙漠绿洲_大街_低',at=lamps,h=3.7,colors={'光_井':'#ffe2ae','瓷砖甲':'#2f8f8a','瓷砖乙':'#3aa59a','瓷砖丙':'#287f88','旧木':'#8a5f41','土':'#dda566','砂岩':'#d8c096','铜':'#c98f5a'},color='#ffe0b4',energy=.5,range=9.),glow=GL,signs=S,clocks=C,lifts=LF,ballast=P['碎石'],tactile=P['盲道'],things=P['盒子_东西']),open('cfg_oasis.json','w'),ensure_ascii=False)
