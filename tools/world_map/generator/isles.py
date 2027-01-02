# the islets no train passes: most of them have nothing on them at all, a few have animals, two carry a light (exec'd in polish12.py)
NODE12={}
def _pier12(x,y,L,w=3,boat='boat'):
    e_=s.g.exterior;m=e_.project(Point(x,y));c=e_.interpolate(m);A,B=e_.interpolate((m-14)%e_.length),e_.interpolate((m+14)%e_.length);nx,ny=B.y-A.y,A.x-B.x;l=math.hypot(nx,ny);nx,ny=nx/l,ny/l
    if s.g.contains(Point(c.x+nx*6,c.y+ny*6)): nx,ny=-nx,-ny
    areas.append(dict(k='pier',g=LineString([(c.x-nx*9,c.y-ny*9),(c.x+nx*L,c.y+ny*L)]).buffer(w/2,cap_style=2),a=math.atan2(ny,nx)));pts.append((boat,c.x+nx*(L-8)-ny*5,c.y+ny*(L-8)+nx*5,math.atan2(ny,nx),1)) if boat else 0
    s.keep.append(Point(c.x-nx*9,c.y-ny*9).buffer(4));return (c.x-nx*9,c.y-ny*9),(c.x+nx*L,c.y+ny*L)
# ---- a light, and a boat that stops for people who like to walk
s=isle(23295,9838,'海心');d=s.dock(3.05,46,4.4,None,head=9);NODE12['海心码头']=s.dt;e=s.b(140,30,7,7,'cone','#e9dfcb','内海中央的灯，照得到三块陆地','海心灯塔',k='lighthouse',h=7);s.way(d,(s.x-70,s.y+30),(s.x+30,s.y+44),(s.x+100,s.y+44),e,w=3,n='海心步道');s.many(('sakura','redmaple'),9,20,-60,110,(.9,1.3))
s.poi('light','海心灯塔','每四秒亮一次，三边的人都说自己那边比较亮。岛上只有这一座灯和一条小路。',e)
s=isle(27751,8295,'东望屿');d=s.dock(3.2,22,2.6,None);a=s.b(6,-6,6,6,'cone','#d9d2bf','最东边的灯，自己亮，自己灭','东望无人灯',k='lighthouse',h=5,sm=.6);s.pt('solar',7,2,0,1,a);s.way(d,door(a,6));s.poi('light','东望无人灯','全图最早看见太阳的地方。灯每三个月有人坐船来检查一次。',a)
s=isle(19295,5602,'海缆屿');d=s.dock(3.1,26,3,'boat');a=s.b(0,10,12,8,'flat','#aab4b4','两地之间的电话和电灯都从这间屋子经过','海缆房',k='ware',sm=.5);s.way(d,door(a,7));s.pt('transformer',10,0,0,1,a);s.poi('gear','海缆房','把耳朵贴在管子上，据说能听见对岸有人在讲电话。电线公司每年都要出来说一次，听不见的。',a)
s=isle(16458,5712);s.pt('beacon',0,0,0,1.4);s.poi('light','北口礁灯','半潮时只剩这一盏灯在水上。',(s.x,s.y),0)
# ---- animals, as many as such a place would feed
s=isle(18600,12297,'盐草屿');s.ar('longgrass',10,0,70,44);s.many(('sheep',),7,14,0,60,(.75,1.),gap=5);s.poi('sheep','盐草屿','很久以前有人忘了七只羊在这里。没有房子，也没有主人。',(s.x+10,s.y),0)
s=isle(17999,10350,'海豹滩');s.ar('shingle',-10,34,46,22);s.many(('seal',),16,-10,36,40,(.85,1.2),m=1,gap=4);s.poi('stone','海豹滩','船要离开一百米。它们不怕人，是人怕吵到它们。',(s.x-10,s.y+34),0)
s=isle(1024,11564);s.many(('seal',),4,0,8,26,m=1,gap=5)
s=isle(1151,11498,'海鹦屿');s.many(('egret',),16,10,0,60,(.55,.8),gap=5);s.poi('feather','海鹦屿','四月到七月，整座岛都是鸟。其他时候只有风。',(s.x+10,s.y),0)
s=isle(16897,3893);s.many(('egret',),10,0,0,34,(.7,.9),m=2);s.poi('feather','陡鸟崖','四面都是峭壁，船靠不上去。鸟大概就是喜欢这一点。',(s.x,s.y),0)
s=isle(10807,49,'断崖屿');s.many(('egret',),16,0,10,110,(.6,.85),m=3);s.many(('rocks',),9,0,10,110,(.9,1.6),m=3)
s=isle(12848,13053);s.many(('egret',),7,0,0,30,(.7,1),m=2);s.many(('rocks',),5,0,0,34,(.9,1.5),m=2);s.poi('feather','鸬鹚礁','鸬鹚站在礁上晾翅膀，远看像一排忘了收的雨伞。',(s.x+8,s.y),0)
s=isle(8773,11801);s.many(('deer',),3,0,0,46,(.9,1.05),gap=7)
s=isle(7590,16781,'海龟湾');d,dt=_pier12(7560,16860,42,3.4);NODE12['海龟湾码头']=dt;s.many(('turtle',),8,0,60,70,(.9,1.2),sea=4);s.many(('coral_a','coral_b','coral_c','coral_d'),30,90,40,120,(.8,1.4),sea=22,gap=6);s.way(d,(7640,16985),(7800,16960),(7960,16920),w=3,n='椰林小径');s.poi('shell','海龟湾','没有人住。八月的晚上，对岸全村关灯，让小海龟只看得见月亮。',(s.x,s.y+60),1)
# ---- a thing or two that the sea or the wind has made
s=isle(23650,9202,'独松');s.pt('jpine',0,0,0,3.2);s.poi('tree','独松','种子大概是鸟带来的。渔夫约定不剪它，只有风可以。',(s.x,s.y),0)
s=isle(20348,5198,'风琴石');s.many(('rocks',),9,0,0,38,(1,1.8),m=3);s.many(('menhir',),7,10,-4,22,(.9,1.5),gap=6);s.poi('music','风琴石','石柱上有二十几个被海水钻出来的洞。北风和东风吹出来的，是两首不同的曲子。',(s.x+10,s.y),0)
s=isle(6199,11472);s.many(('rocks',),5,0,0,30,(1,1.7),m=2);s.poi('tide','回声洞','退潮时能划小船进去。喊一声，会听到两声，第二声比较高。',(s.x,s.y),0)
s=isle(12254,489);s.many(('rocks',),4,0,0,24,(.8,1.4),m=2)
s=isle(7257,491);s.many(('rocks',),4,0,0,28,(1,1.6),m=2)
s=isle(5198,14902,'沉船屿');x,y,nx,ny=s.shore(2.5);pts.append(('wreck',x+nx*52,y+ny*52,.6,1.3));s.many(('coral_a','coral_b','coral_c'),16,(x+nx*50)-s.x,(y+ny*50)-s.y,36,(.8,1.3),sea=8);s.poi('anchor','沉船','运椰子的船在浅水里躺了六十年，人都没事，椰子漂回来长成了岸上这一排树。',(x+nx*52,y+ny*52),0)
s=isle(5834,16012,'果蝠屿');s.many(('palm',),30,0,0,170,(.9,1.3));s.many(('round',),26,-60,20,70,(1.2,1.8))
# everything else is left as it is: sand, grass, trees, and no name on the map
