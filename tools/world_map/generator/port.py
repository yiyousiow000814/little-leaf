# 旧城港: a stone harbour in three parts, ferries, cargo and fishing (exec'd in facil.py after salt.py). Local metres of 欧洲旧城区
_P=PL['欧洲旧城区'];_o=(_P.x,_P.y);R4='#a86a55';S4='#8f9aa0'
s=_frame(*_o,0,1,1);s.w=s.d=0
_wipe(affinity.translate(box(497,18,780,462),*_o),rd=0)
Q9=affinity.translate(Polygon([(505,34),(520,30),(536,44),(536,206),(546,210),(546,308),(536,312),(536,440),(520,456),(480,462),(476,452),(486,392),(497,336),(499,250),(494,150),(486,92),(492,52)]).difference(unary_union([box(528,50,540,64),box(529,196,540,201)])),*_o)
area('quay',Q9,a=0);RES.append(Q9);KEEP9.append(Q9)
_st9=affinity.translate(box(452,64,512,462),*_o).intersection(LAND.buffer(1)).difference(unary_union([r['l'].buffer(r['w']/2+1.2) for r in roads if r['n']=='船坞路']));_st9=max(getattr(_st9.intersection(affinity.translate(Polygon([(456,64),(540,64),(540,462),(462,462),(478,400),(486,300),(486,240),(470,130)]),*_o)),'geoms',[_st9]),key=lambda g:g.area) if 1 else _st9;area('court',_st9,a=0,pri=1.9)
bw=lambda L,w:affinity.translate(LineString(smooth(L,8)).buffer(w,cap_style=1),*_o)
N9=[(560,-52),(596,-46),(650,-22),(704,24),(736,92),(748,170),(742,244)];M9=[(486,456),(520,472),(580,484),(644,474),(690,440),(708,404)]
for L in(N9,M9):
    area('riprap',bw(L,8.5));area('quay',bw(L,3.4),a=.4);l=LineString(smooth(L,8))
for (x,y),c,n in(((742,244),'#c0453a','防波堤的红灯'),((708,404),'#4f8a63','防波堤的绿灯')): s.bl([(x,y,4.6,4.6,'cone',c)],n,k='lighthouse',h=4);s.pt('lamp',x,y-6)
s.ln('wall',[(478,462),(474,490),(468,520)],1)
def pier(L,w,k='pier'): area(k,affinity.translate(LineString(L).buffer(w,cap_style=2,join_style=2),*_o),a=math.atan2(L[-1][1]-L[0][1],L[-1][0]-L[0][0])+1.5708)
# ferries: waiting hall with the ticket office, two berths, a covered gangway
s.bl([(513,140,15,36,'hip',R4),(513,140,8,8,'cone','#5f7480')],'等船大厅，左边买票，右边寄行李','渡轮码头',3,'stone');s.pt('clockf',521.5,140);s.pt('board',524,150,1.57);s.ps('bench',[(526,126,1.57),(526,132,1.57),(526,154,1.57)]);s.bikes(501,112,8,1);s.ps('lamp',[(533,112),(533,146),(533,190)]);s.pt('flag',529,166)
s.bl([(513,108,10,13,'gable',R4)],'等船的人吃面的小店','船票面馆',2,'stone');s.ps('umbrella',[(523,104),(523,111)],z=.8);s.ps('planter',[(505,166),(505,186)])
pier([(536,176),(612,176)],3.4);pier([(536,122),(586,122)],2.6);s.bl([(566,176,26,3.6,'gable',S4)],'有顶的登船道',k='canopy')
s.pt('ferryboat',592,186.4,0,1);s.pt('ferryboat_s',572,114.8,3.14,1);s.ps('bollard',[(542,172.8),(560,172.8),(590,172.8),(610,172.8),(610,179.2),(560,179.2),(545,119.6),(584,119.6)])
s.ps('prop',[]);s.ps('quaystep',[(536,196.4,0),(534,57,0)]);s.ps('taps',[(530,92)],z=.8)
# a small basin with a slip and stone steps for rowing boats
s.pt('hull',524,66,1.57,.9);s.ps('rowboat',[(541,52,.1),(541,60,-.1),(543,72,1.5),(541,82,1.7),(542,92,1.5)]);s.ps('sailer',[(560,64,.2),(574,52,.4),(588,68,.1),(604,48,.5),(566,86,0),(600,84,.3)],z=1);s.pt('winch',518,56);s.bl([(508,66,12,18,'gable',S4)],'修帆和刷船底的船棚',k='ware');s.ps('buoy',[(556,64),(570,52),(584,68),(600,48),(562,86),(596,84)],z=.7)
# cargo: sheds behind the cranes, a light rail along the edge, a coaster alongside
s.bl([(516,232,18,30,'gable',R4),(516,263,18,30,'gable','#b0705a')],'一号和二号货仓','旧港货仓',4,'ware');s.bl([(516,293,16,18,'hip',S4)],'海关和称重房','老海关',3,'stone')
s.ln('narrow',[(531.5,212),(531.5,304)]);s.ln('narrow',[(534,206),(531.5,214)]) if 0 else None;s.ps('wagon2',[(531.5,226,1.57),(531.5,234,1.57),(531.5,282,1.57)]);s.ps('portcrane',[(541,226,0),(541,256,0),(541,288,.35)]);s.pt('coaster',554.6,252,1.57,1);s.pt('lighter',553,296,1.57,1)
s.ps('crate',[(528,216,.1),(528,219,.3),(528,246,.2),(528,248.8,0),(530,250.8,.1),(528,270,.1),(528,273,.2)]);s.ps('barrel',[(537,240),(537,242),(538.6,241),(537,272),(538.6,273)]);s.ps('bollard',[(545.2,232),(545.2,250),(545.2,270),(545.2,302)])
# fishing: finger jetties, the auction shed, the ice house, nets on racks
s.bl([(514,362,18,34,'gable',S4)],'清早拍卖鱼的大棚，中午以前就冲洗干净','旧港鱼市',2,'ware');s.bl([(512,392,12,12,'hip','#e7e2d3')],'冰库',k='ware',h=2);s.bl([(508,324,12,12,'gable',R4)],'渔民合作社，补网也在这里',k='stone',h=2)
for i,(y,w,L_) in enumerate(((334,2,592),(362,1.8,582),(392,2,598),(420,1.8,574))): pier([(536,y),(L_,y)],w)
for x,y,r,k,z in((552,329.4,0,'trawler',1),(574,329,3.14,'trawler',.9),(554,338.6,0,'trawler',.95),(576,367,0,'trawler',.85),(556,357.6,3.14,'trawler',.95),(552,366.6,0,'rowboat',1.1),(560,387,3.14,'trawler',1.05),(582,387.6,0,'trawler',.85),(556,396.8,0,'trawler',.9),(580,397,3.14,'sailer',.9)): s.pt(k,x,y,r+_fr.uniform(-.03,.03),z)
s.ps('net',[(529,344,1.57),(529,374,1.4),(538,392,0)],z=.7);s.ps('rack',[(502,404,0),(512,406,0),(502,412,0),(512,414,0)],z=.8);s.ps('fishbox',[(526,356,0),(526,359,.1),(526,366,0),(541,362,0),(545,334,.1)]);s.ps('barrel',[(505,378),(505,380)]);s.ps('lamp',[(533,322),(533,378),(533,410)]);s.pt('winch',533,350);s.pt('crane',532,398,.2,.7)
# fuel for boats at the far end, away from the other quays
s.bl([(526,432,8,6,'flat','#e9e4d6')],'船用加油间','船用加油码头',k='shed');s.ps('pump',[(540,418.6,0),(544,418.6,0)]);s.pt('fuelsign',531,424);s.pt('fueltank',516,434,1.57,1);s.pt('tyres',560,421,0,.6);s.pt('trawler',556,425.6,0,.9)
s.poi('fuel','船用加油码头','渔船和渡轮都在这里加油。离别的码头远，是为了安全。',548,421,2)
s.poi('ferry','旧城港','往热带岛屿、海边小镇、樱花小镇和守望岛的船都在这里。北边搭渡轮，中间装货，南边是渔船。',513,122,2);s.poi('fish','旧港鱼市','天亮以前开始拍卖，猫比人先到。',514,362,1)
s.tag(('等船大厅',513,133),('渡轮泊位',592,196),('短途船泊位',572,106),('小船湾',578,74),('货仓',516,247),('货轮泊位',566,262),('老海关',513,300),('渔船码头',566,378),('冰库',512,400),('防波堤',700,16))
s.ps('buoy',[(752,300,0),(722,356,0),(790,330,0)],z=1.6)
_P.lead=[(_o[0]+a,_o[1]+b) for a,b in((612,186),(650,206),(694,268),(728,322))]
