# 麦丘村 11051 楼上六间：种豆子的一家四口。房子坐标 u v，z 从一楼地板量（海拔 68.0）
import shell as SHM
from shell import *
import room as _room2,things3,things4
from things3 import *
from things4 import *
from things6 import *
import kit2 as _K
HID='11051';AZ=229.5;HTOP=3.05;SHADE=((-6.55,.05),(6.55,.05),(6.55,9.95),(-6.55,9.95));H=SHM.H
for d in(ROOMS,NAME,WIN,DOOR,SIDE,SHM.DEEP,CUT,CEIL):d.clear()
ROOMS.update(S1=(-6.2,.4,2.68,4.85),S2=(2.80,.4,6.2,4.85),S3=(-6.2,4.97,6.2,6.17),S4=(1.05,6.29,6.2,9.6),S5=(-.97,6.29,.93,9.6),S6=(-6.2,6.29,-1.09,9.6))
NAME.update(S1='客厅',S2='厨房',S3='过道',S4='右卧室',S5='洗澡间',S6='左卧室')
WIN.update(C1=('S',-4.35,.95,1.0,1.15,1),C2=('S',4.35,.95,1.0,1.15,1),C3=('W',2.62,.95,1.62,1.15,2),C4=('W',7.95,.95,.9,1.15,1),C5=('N',2.40,.95,1.0,1.15,1),C6=('N',-.02,1.35,.6,.75,1),C7=('N',-2.43,.95,1.0,1.15,1),C8=('E',7.95,.95,.9,1.15,1))
DOOR.update(M1=('u',0,.40,.02,1.1,2.15),M2=('v',-6.6,-6.2,5.57,.9,2.10),M4=('u',4.85,4.97,-1.76,1.2,2.20),M5=('v',2.68,2.80,4.10,.95,2.20),M6=('u',6.17,6.29,1.72,.95,2.20),M7=('u',6.17,6.29,-.02,.95,2.20),M8=('u',6.17,6.29,-4.04,.95,2.20))
SIDE.update(S=(0,1),N=(10.0,-1),W=(-6.6,1),E=(6.6,-1));SHM.DEEP.update(M1=.25,M2=.25)
STAIR=2.40
def tiles(r,t=.42,色=('#ffffff','#fbf7f5','#f6f1ee','#fffaf4'),m='cotto',cr=.014):       # 赤陶方砖，四角磨圆一点，每块高低深浅差一点点
    x0,y0,x1,y1=ROOMS[r]
    if r=='S3':x1=STAIR-.03
    rc=[(x0,y0,x1,y1)]
    for s in'SNWE':
        ax,a,p,q,sg=sides(r)[s]
        for k,u0,u1,z0,z1 in holes(r,s):
            if k[0]=='M':d=.06 if k not in SHM.DEEP else SHM.DEEP[k];rc.append((u0,min(a,a-sg*d),u1,max(a,a-sg*d)) if ax=='y' else (min(a,a-sg*d),u0,max(a,a-sg*d),u1))
    for a,b,c,d in rc:obj([(a,b,-.0022),(c,b,-.0022),(c,d,-.0022),(a,d,-.0022)],[(0,1,2,3)],'mortar',var=0,fix=False,tint='#fff0ec')
    n=max(1,round((x1-x0)/t));k=max(1,round((y1-y0)/t));X=[x0+(x1-x0)*i/n for i in range(n+1)];Y=[y0+(y1-y0)*i/k for i in range(k+1)];L=[(X[i],Y[j],X[i+1],Y[j+1]) for i in range(n) for j in range(k)]
    for a,b,c,d in rc[1:]:
        e=max(1,round((c-a)/t)) if c-a>d-b else 1;f=max(1,round((d-b)/t)) if d-b>=c-a else 1;L+=[(a+(c-a)*i/e,b+(d-b)*j/f,a+(c-a)*(i+1)/e,b+(d-b)*(j+1)/f) for i in range(e) for j in range(f)]
    for a,b,c,d in L:g=.0032;w=min(c-a,d-b);z=R.uniform(-.0006,.0006);prism(rr(a+g,b+g,c-g,d-g,min(cr,w*.2),3),'z',-.03,z,m,.003,seg=2,tint=R.choice(色),var=.025,edge=.3)
for r in ROOMS:
    for s,nm in(('S','前'),('N','后'),('W','左'),('E','右')):FN[f'墙_{NAME[r]}{nm}']=lambda r=r,s=s:wall_(r,s)
    FN['地_'+NAME[r]]=lambda r=r:tiles(r) if r!='S5' else tiles(r,.28,('#e4d8c3','#e2d5bf','#e6dac6','#e0d3bd','#e4d8c3','#e2d5bf','#e6dac6','#e0d3bd','#bccbb0'),'white',.004);FN['顶_'+NAME[r]]=lambda r=r:ceil_(r,CEIL.get(r,0));FN['踢脚_'+NAME[r]]=lambda r=r:skirt_(r,CUT.get(r,{}))
def leaf51(k):       # 过道后面三扇门：门扇和房间这面的门套
    x=DOOR[k][3];put('门套_橡木',(x,6.29,0),180);put('动_室内门',*(((x-.451,6.245,0),0) if k=='M8' else ((x+.451,6.245,0),180)))      # M8 往右墙那边开，不挡床尾
def frames51():
    for k in('M6','M7','M8'):x=DOOR[k][3];put('门洞木套',(x,6.17,0),0,厚=.12);put('门套_橡木',(x,6.17,0),0);put('门槛',(x,6.17,0),0)
def kdoor():put('动_室内门',(2.725,4.551,0),-90)
def front():put('动_大门里面',(-.505,.16,0),0)
def curtain(k,s=1.0):       # 窗台、木杆、两边长帘
    at,ro=win(k);w=WIN[k][3];put('窗台_橡木',at,ro,宽=w);put('木窗帘杆',wat(k,0,.485,1.27),ro+180,l=w+.56)
    for q in(-1,1):put('动_长窗帘',wat(k,q*(w/2+.10),.485,1.27),ro+180,h=1.40)

_K.DEF.update({'衣柜':'sage>cream','五斗柜':'cream>sage','矮柜':'blue>sage,oaktop>oaktop*#bcaeaa','动_搪瓷灯':'glazegreen>glazeblue','动_布罩吊灯':'mustard>linen*#c9785a','床头灯':'glazeblue>terra','动_外套':'linen>linen*#a58e74','动_窗帘半扇':'ticking>ticking*#a8b88a','动_长窗帘':'linen>linen*#b9c9a4','草帽':'blue>linen*#c9603e','灶台':'enamel>glazegreen'})

# 这一家的木头都是同一种深一点的棕，跟地面拉开
_W='oaktop>oaktop*#bcaeaa,oak>oak*#b6aaa8,pine>pine*#a89888'
for _n in('长木桌','条凳','圆凳','木长椅','木壳电视','换鞋凳','花架','圆几','挂钩板','门套_橡木','门洞木套','窗台_橡木','木窗帘杆','画框','长搁板','晒豆荚的架子','木箱'):_K.DEF[_n]=_W
_W2='oaktop>oaktop*#bcaeaa,oak>oak*#b6aaa8,pine>oak*#b6aaa8'      # 松木做的大件也换成同一种棕
for _n in('饭桌','食品柜','搁板','双人床架','单人床架','床头桌','圆镜','长镜子','缝纫桌','孩子桌','玩具架','木毛巾架','木桶','窄凳','墙扶手','动_室内门','动_大门里面','马桶','地垫_洗澡间','木盒','墙_楼梯井','楼梯_库房'):_K.DEF[_n]=_W2
_K.DEF.update({'衣柜':'sage>cream,'+_W2,'五斗柜':'cream>sage,'+_W2,'楼梯_库房':'darkoak>oak*#b6aaa8,'+_W2,'草编筐':'straw>straw*#dcc8a4','藤篮':'straw>straw*#dcc8a4'})
