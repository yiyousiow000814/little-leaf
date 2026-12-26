# small scenes in open country (exec'd in wild.py): every kind has several designs, and every one is drawn with its own sizes, angle and leftovers
_n9={'hut':0,'fold':0,'well':0,'camp':0,'ruin':0,'cairn':0}
_U=lambda a,b:_r.uniform(a,b)
_ROOF=['#8b6a4b','#a57c55','#7a5b42','#8f6f58','#6f6a63','#96794f','#7d6a5a','#b0593f','#66707a']
_S9=[None]
def _site9(x,y,k): _n9[k]+=1;_S9[0]=_Site(x,y,_U(0,6.28),k);return _S9[0],_n9[k]-1
def _open9(s): 
    for q in blds[::-1]:
        if q.get('lone')!=1: break
        q['lone']=0
def _hut(x,y):
    s,i=_site9(x,y,'hut');c=_r.choice(_ROOF);w,d=_U(6.4,9.5),_U(5.2,7.4);J=_U(-2,2);i%=18
    if i==0: s.b(0,0,w,d,0,'gable',c,'cabin','伐木工歇脚的小屋',wing=((w*.5+1.4,.6,3,d*.7,'gable',c),));[s.p('logs',10,-6+j*4+J,.1*j,_U(.7,1)) for j in range(3)];s.ps('stump',[(-9,5),(-12,-2),(-7,10)],J)
    elif i==1: s.b(-2,1,w,d,.2,'thatch','#b99a5c','cabin','牧人的草顶小屋');s.ring('fence',4,3,13,9,.4,3);s.p('trough',9,2,.3,.8);s.p('hay',5,8,1)
    elif i==2: s.b(0,0,5,5,0,'cone','#b9b2a4','hut','石头圆屋');s.p('fire',7,-3);s.ps('stone',[(9.5,-3),(7,-6),(4.6,-5)],J,.6)
    elif i==3: s.b(0,-2,w+3,d,0,'gable',c,'cabin','两家合用的割草棚');s.b(3,9,9,4,.1,'flat','#a89a80','shed','');s.ps('hay',[(-9,8),(-6,11),(-10,12)],J,1);s.p('barrow',9,3,1)
    elif i==4: s.rc('deck',0,3,w+4,6);s.b(0,-3,w,d,0,'gable',c,'cabin','周末来住的小屋');s.p('tableset',1,4,.4,.8);s.p('linen',12,0,1.4,.6)
    elif i==5: s.b(-4,0,6,8,0,'hip',c,'cabin','护林人的屋子');s.p('board',4,-7,.1);s.p('flag',5,3);s.p('logs',-11,2,1.57,.8);s.p('signpost',7,-6)
    elif i==6: s.b(0,0,4.4,4.4,.1,'hip','#7a5b42','tower','看火情的木塔');s.p('ladder',4,1,0);s.b(-8,6,6,5,.4,'gable',c,'cabin','');s.p('bench',-2,8,.3)
    elif i==7: s.b(0,0,w,d,0,'flat','#7f8f55','cabin','长草的屋顶，远看像个小土包');s.ps('round',[(-8,-4),(-9,3),(8,6)],0,1.2);s.rc('herb',8,-3,5,5)
    elif i==8: s.b(0,2,w,d,0,'gable',c,'cabin','只剩夏天有人的小屋');s.rc('veg',-10,2,7,10);s.p('pot',2,-4);s.ln('fence',[(-14,-4),(-14,8),(-6,8)])
    elif i==9: s.b(-3,0,7,6,0,'gable',c,'kiln','烧炭人的棚子');[s.el('step',7+j*6-J,5-j*5,2.5,2.5,j+1,.1) for j in range(2)];s.p('logs',-3,8,0,1);s.p('logs',-10,5,.9,.8)
    elif i==10: s.b(0,0,d,w,0,'gable','#66707a','cabin','观鸟人的小屋');s.ps('hive',[(9,7),(11,4)],J);s.p('bench',6,-4,.8);s.ps('fern',[(-7,6),(-9,2)],J)
    elif i==11: s.b(-5,-1,6,5,-.2,'gable',c,'shed','');s.b(4,1,5,6,.35,'gable',_r.choice(_ROOF),'cabin','修路工人的两间小屋');s.p('cart',0,8,.5);s.ps('barrel',[(9,-3),(10,-1.6)],0)
    elif i==12: s.b(0,0,w,d,0,'hip',c,'cabin','采蘑菇的人用的小屋');s.ps('basket',[(6,-4),(7.5,-3)],J);s.p('rack',-8,3,1.57,.9);s.p('mushlog',2,8,.2);s.p('mushlog',5,9.5,.4)
    elif i==13: s.b(-2,-3,w,5,0,'flat','#a89a80','shed','避雨的长棚');s.p('tableset',-2,4,0,.8);s.p('fire',6,4);s.p('logs',8,-3,1.4,.7)
    elif i==14: s.b(0,0,6,6,0,'gable','#efe6d2','cabin','一个画画的人的小屋',wing=((0,5,4,4,'glass','#bfe0e4'),));s.p('table',8,2,.4);s.ps('flowerbed',[(-7,-4),(-7,4)],1.57,.7)
    elif i==15: s.b(3,-2,8,6,.1,'gable',c,'cabin','赶集人过夜的小屋');s.p('cart',-7,2,.2);s.p('horse',-9,8,1);s.p('trough',-4,9,.2,.7)
    elif i==16: s.b(0,0,w,d,0,'gable',c,'ruin','塌了一半的旧屋，已经没有人住');s.ps('stone',[(7,3),(9,-1),(5,7),(-7,5)],J,.8);s.ps('fern',[(3,6),(-6,-5),(8,6)],0)
    else: s.b(-1,0,w,d,.1,'gable',c,'cabin','装工具的小屋');s.p('tiller',9,2,.6);s.ps('crate',[(7,-4),(8.6,-4.4)],.1);s.p('hay',-9,5,.3,.9)
    _open9(s)
def _fold(x,y):
    s,i=_site9(x,y,'fold');i%=8;rx,ry=_U(19,30),_U(14,22);sd=_r.randint(1,40);k='wall2' if i in(1,4,7) else 'fence'
    s.el('pasture',4,6,rx,ry,sd,.17);e=s.g[-1].buffer(.4).exterior;q=e.project(Point(s(4,6-ry)));L=e.length;lines.append(dict(k=k,l=LineString([e.interpolate((q+t)%L).coords[0] for t in np.linspace(2.4,L-2.4,46)])));an=('sheep','sheep','goose','horse','cow','sheep','hen','cow')[i]
    s.herd(an,4,6,rx*.6,ry*.6,{'horse':4,'cow':6}.get(an,_r.randint(6,13)))
    bx,by=_U(-rx,-rx+8),-ry-_U(-1,3)
    if i==2: s.el('water',9,9,7,4.5,sd,.25,brook=1);s.b(bx,by,6,4,.2,'gable',_r.choice(_ROOF),'shed','')
    elif i==5: s.ln('fence',[(4,6-ry*.95),(4+J if (J:=_U(-3,3)) else 4,6+ry*.95)]);s.b(bx,by,14,6,.1,'gable','#a57c55','barn','剪羊毛的棚')
    elif i==4: s.b(bx,by,8,7,0,'thatch','#b99a5c','barn','');s.b(bx+9,by+1,5,4,.1,'thatch','#a98b52','shed','')
    else: s.b(bx,by,_U(8,15),_U(5.5,8),_U(-.2,.2),'gable',_r.choice(_ROOF),'barn','')
    s.p('trough',_U(-6,10),_U(-2,4),_U(0,3),.9);s.ps('hay',[(bx+_U(7,11),by+_U(-3,3)) for _ in range(_r.randint(1,3))],_U(0,3),_U(.8,1));_r.random()<.5 and s.p('round',4+rx*.5,6+ry*.5,0,1.8);_open9(s)
def _well(x,y):
    s,i=_site9(x,y,'well');i%=6
    if i==0: s.p('well',0,0);s.p('bench',7,3,1.2);s.p('round',-9,-5,0,2)
    elif i==1: s.el('water',0,0,_U(4,6),_U(3,4),3,.2,brook=1);s.ps('stone',[(-6,1),(-4,4),(5,-3)],0,.7);s.p('trough',9,2,.4)
    elif i==2: s.b(0,0,5,5,0,'hip','#8f9aa0','shed','路边的凉亭');s.p('bench',0,5,0);s.p('signpost',7,-3)
    elif i==3: s.p('well',0,0);s.p('trough',5,1,.2);s.ln('wall',[(-7,-5),(-8,3),(-3,7)]);s.p('barrow',4,6,1)
    elif i==4: s.p('stele',0,0);s.ps('flowerbed',[(-4,1),(4,1)],0,.6);s.p('bench',0,-6,0);s.ps('round',[(-9,4),(9,5)],0,1.7)
    else: s.p('round',0,0,0,3);s.ps('bench',[(-6,0),(6,0)],1.57);s.p('board',4,-7)
    _open9(s)
def _camp(x,y):
    s,i=_site9(x,y,'camp');n=(3,1,5,2,4)[i%5]
    [s.p('tent',(9+n)*math.cos(a),(8+n)*math.sin(a),a,_U(.85,1.2)) for a in [j*5.2/n+_U(-.25,.25) for j in range(n)]];s.p('fire',0,0);s.ps('crate',[(3,-4),(4.5,-4.4)][:1+i%2],.3)
    if i%3==0: s.herd('camel',-10,12,6,3,_r.randint(2,4))
    elif i%3==1: s.p('table',-4,3,.4);s.p('car2',12,-9,.7)
    else: s.p('cart',-9,-10,.6);s.p('barrel',-6,-9);s.p('cloth',8,-9,.4)
def _ruin(x,y):
    s,i=_site9(x,y,'ruin');i%=5;c='#cdb083'
    if i==0: [s.b(9*math.cos(a),9*math.sin(a),5,1.5,a+1.57,'flat',c,'ruin','') for a in(.2,1.1,2.4,4.1,5)]
    elif i==1: s.b(-4,-6,16,1.6,0,'flat',c,'ruin','');s.b(-11,0,1.6,11,0,'flat',c,'ruin','');s.b(7,-3,1.6,4,0,'flat',c,'ruin','')
    elif i==2: s.b(0,0,6,6,.1,'flat','#bfa274','ruin','塌了顶的旧烽火台');s.b(9,4,4,1.4,.7,'flat',c,'ruin','')
    elif i==3: [s.p('stele',-9+j*4.5,(-4,4)[k],0,_U(.6,1)) for j in range(5) for k in(0,1) if _r.random()<.72];s.rc('step',0,0,22,5)
    else: s.ln('adobewall',[(-13,-8),(3,-10),(9,-6)]);s.ln('adobewall',[(-13,-3),(-12,8),(-4,10)]);s.b(2,3,5,4,.3,'flat',c,'ruin','')
    [s.p('stone',_U(-15,15),_U(-13,13),_U(0,3),_U(.5,1.1)) for _ in range(_r.randint(4,10))];_open9(s)
def _cairn(x,y):
    s,i=_site9(x,y,'cairn');i%=5
    if i==0: s.p('stone',0,0,.4,1);s.ps('stone',[(.6,.4),(-.4,.5)],1,.6);s.p('flag',-3,-2)
    elif i==1: s.p('bench',4,3,.4);s.p('board',-4,1,.2);s.ps('stone',[(7,6),(-7,5)],0,.8)
    elif i==2: s.p('stele',0,0);s.ps('stone',[(3,2),(-3,2),(2,-3)],0,.5)
    elif i==3: s.b(0,0,5,4,0,'gable','#6f6a63','hut','山上避风的石屋');s.p('flag',5,-3);s.p('logs',-5,3,1.4,.6)
    else: [s.p('stone',5*math.cos(a),5*math.sin(a),a,_U(.6,1)) for a in np.arange(0,6.2,.8)];s.p('fire',0,0)
    _open9(s)
