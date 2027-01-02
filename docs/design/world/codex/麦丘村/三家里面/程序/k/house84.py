# 麦丘村 11084 四间：编蒜头和洋葱的一家，带一个小女孩。房子坐标 u v，z 从一楼地板量
import shell as SHM
from shell import *
import room as _room2,things3,things4,things5
from things3 import *
from things4 import *
from things5 import *
from things6 import *
import kit2 as _K
HID='11084';HTOP=3.05;SHADE=((-6.15,.05),(6.15,.05),(6.15,8.65),(-6.15,8.65));H=SHM.H
AZ=114.9
for d in(ROOMS,NAME,WIN,DOOR,SIDE,SHM.DEEP,CUT,CEIL):d.clear()
ROOMS.update(T1=(-5.8,.4,5.8,3.46),T2=(-5.8,3.58,4.58,5.58),T3=(4.70,3.58,5.8,5.58),T4=(-5.8,5.70,5.8,8.30))
NAME.update(T1='客厅和厨房',T2='洗澡间',T3='小过道',T4='卧室')
WIN.update(C1=('S',-4.25,.95,1.7,1.15,2),C2=('S',4.15,.95,1.7,1.15,2),C3=('E',1.93,.95,1.8,1.15,2),C4=('E',7.0,.95,.9,1.15,1),C5=('N',-1.42,.95,.9,1.15,1),C6=('W',4.58,1.35,.6,.75,1))
DOOR.update(M1=('u',0,.40,-.04,1.1,2.15),M2=('u',8.30,8.70,-5.1,.9,2.10),M3=('u',3.46,3.58,5.25,1.1,2.20),M4=('v',4.58,4.70,4.20,.95,2.20),M5=('u',5.58,5.70,5.25,.95,2.20))
SIDE.update(S=(0,1),N=(8.70,-1),W=(-6.2,1),E=(6.2,-1));SHM.DEEP.update(M1=.25,M2=.25)
def planks(r,w=.29):       # 宽木板：缝只留一条淡线，深浅几乎一样
    x0,y0,x1,y1=ROOMS[r];D_='#e6ddd6';box(x0-.0,y0,-.03,x1,y1,-.0045,'oaktop',.001,tint='#b8a89c',var=0)
    along=(x1-x0)>=(y1-y0);a0,a1,b0,b1=(x0,x1,y0,y1) if along else (y0,y1,x0,x1);n=round((b1-b0)/w)
    for j in range(n):
        p,q=b0+(b1-b0)*j/n+.0010,b0+(b1-b0)*(j+1)/n-.0010;a=a0-R.uniform(0,2.2)
        while a<a1:
            e=a+R.uniform(2.8,3.8);u,v=max(a,a0)+.0006,min(e,a1)-.0006;a=e
            if v-u<.03:continue
            z=R.uniform(-.0005,.0005);t=R.choice(['#e6ddd6','#e4dad2','#e8dfd8','#e3dad4']);box(*((u,p,-.02,v,q,z) if along else (p,u,-.02,q,v,z)),'oaktop',.002,seg=2,grain=0 if along else 1,tint=t,var=.025,edge=.3)
    for s in'SNWE':
        ax,a,_,_,sg=sides(r)[s]
        for k,u0,u1,z0,z1 in holes(r,s):
            if k[0]=='M':d=.06 if k not in SHM.DEEP else SHM.DEEP[k];box(*((u0,min(a,a-sg*d),-.02,u1,max(a,a-sg*d),0) if ax=='y' else (min(a,a-sg*d),u0,-.02,max(a,a-sg*d),u1,0)),'oaktop',.002,grain=0 if ax=='y' else 1,tint=D_,edge=.3)
def btiles(r):
    import house51 as q;q.tiles(r,.24,('#f2e6d2','#fff8ea','#d9a184','#f6ecda','#f8f0e0'),'glaze')
for r in ROOMS:
    for s,nm in(('S','前'),('N','后'),('W','左'),('E','右')):FN[f'墙_{NAME[r]}{nm}']=lambda r=r,s=s:wall_(r,s)
    FN['地_'+NAME[r]]=lambda r=r:planks(r) if r!='T2' else tiles84(r);FN['顶_'+NAME[r]]=lambda r=r:ceil_(r,CEIL.get(r,0));FN['踢脚_'+NAME[r]]=lambda r=r:skirt_(r,CUT.get(r,{}))
def tiles84(r,t=.32):       # 洗澡间：一种浅陶红的釉砖
    x0,y0,x1,y1=ROOMS[r];rc=[(x0,y0,x1,y1),(x1,3.725,x1+.06,4.675)]
    for a,b,c,d in rc:obj([(a,b,-.0022),(c,b,-.0022),(c,d,-.0022),(a,d,-.0022)],[(0,1,2,3)],'mortar',var=0,fix=False,tint='#fff6ea')
    n=round((x1-x0)/t);k=round((y1-y0)/t);L=[(x0+(x1-x0)*i/n,y0+(y1-y0)*j/k,x0+(x1-x0)*(i+1)/n,y0+(y1-y0)*(j+1)/k,(i+j)%2) for i in range(n) for j in range(k)]+[(x1,3.725+.2375*j,x1+.06,3.725+.2375*(j+1),j%2) for j in range(4)]
    for a,b,c,d,q in L:g=.0028;w=min(c-a,d-b);prism(rr(a+g,b+g,c-g,d-g,min(.004,w*.2),3),'z',-.03,R.uniform(-.0005,.0005),'white',.003,seg=2,tint=R.choice(['#dcc5ad','#dac3aa','#dec8b1','#dbc4ac']),var=.02,edge=.3)
def bdoor():put('门洞木套',(4.58,4.20,0),-90,宽=.95,高=2.20,厚=.12);put('门套_橡木',(4.58,4.20,0),-90,宽=.95,高=2.20);put('门槛',(4.58,4.20,0),-90);put('动_室内门',(4.625,4.651,0),-90)
def mdoor():put('门套_橡木',(5.25,5.70,0),180,宽=.95,高=2.20);put('动_室内门',(5.701,5.655,0),180)
def front():put('动_大门里面',(-.565,.16,0),0)
def curtain(k):
    at,ro=win(k);w=WIN[k][3];put('窗台_橡木',at,ro,宽=w);put('木窗帘杆',wat(k,0,.485,1.27),ro+180,l=w+.56)
    for q in(-1,1):put('动_长窗帘',wat(k,q*(w/2+.10),.485,1.27),ro+180,h=1.40)
def short(k,s=.55):
    at,ro=win(k);w=WIN[k][3];put('窗台_橡木',at,ro,宽=w);put('窗帘杆',wat(k,0,.46,.60),ro+180,s=1 if w<1.2 else 1.72)
    for q in(-1,1):o=put('动_窗帘半扇',wat(k,q*(w/2-.13),.46,.60),ro+180);o.scale=(s,1,1)

import woods
WOOD='oak>pine*#f0e6e0,oaktop>pine*#f2e9e2,pine>pine*#f0e6e0'      # 这一家是深地板、浅木头
_K.DEF.clear();woods.apply(_K.DEF,WOOD,{'衣柜':'sage>cream','五斗柜':'cream>blue','矮柜':'blue>cream','书架':'sage>pine*#f0e6e0','水槽柜_绿':'cream>cream','扶手椅':'mustard>linen*#c6a677','落地灯':'mustard>linen*#c6a677','动_搪瓷灯':'glazegreen>terra','动_布罩吊灯':'mustard>linen*#7a9aa8','床头灯':'glazeblue>glazegreen','动_外套':'linen>linen*#b0806a','动_窗帘半扇':'ticking>ticking*#d9a184','动_长窗帘':'linen>linen*#e2b79a','草帽':'blue>linen*#5f8f98','收音机':'darkoak>cream','动_隔帘':'ticking>linen*#b4c3c6','动_围裙':'ticking>linen*#a9bcc4','熨衣台':'gingham>linen*#d8ccb0','草编筐':'straw>straw*#dcc8a4','藤篮':'straw>straw*#dcc8a4','动_门_厨房':''.strip() or 'oak>oak'})
for _n in('衣柜','五斗柜'):
    if WOOD not in _K.DEF.get(_n,''):_K.DEF[_n]+=','+WOOD
