# 两层平面图：墙、门、窗、家具、房间名、尺寸。数字从做模型的同一份程序来
import sys,json,re,math
sys.path.insert(0,'/室内')
from regs9 import *
from PIL import Image,ImageDraw,ImageFont
src=dict(T8=open('/室内/house2012g.py').read(),T9=open('/室内/house2012.py').read());bx=open('/室内/boxes9.py').read()
def grab(t,nm):m=re.search(nm+r'\((.*?)\)\n',t,re.S);return eval('dict('+m.group(1)+')')
U=eval(re.search(r"U_=(dict\(.*?\))\[RID\]",bx).group(1))
FP='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc';F=lambda s:ImageFont.truetype(FP,s);INK='#3a3550';RED='#b5402f';BL='#2f6fb0';mm=lambda v:str(int(round(v*1000)))
SKIP=('墙','地_','地垫','顶','踢脚','门','窗_','窗台','窗帘','动_','玻璃','瓷砖','梁','茶杯','茶壶','花瓶','桌巾','罐','陶罐','面包','切菜板','木盒','铜水壶','靠枕','画框','挂','书','草编筐','藤篮','毛巾','瓶','牙刷','圆镜','搁板','小音箱','机顶','平板','杯','坐榻垫','枕头','床垫','单人床垫','烛台','座钟','小钟','床头灯','木窗帘杆','帘杆','滑轨','水龙头','沥碗','盘','碗_','肥皂','勺子','锅','炉火','烟管','茶罐墙','木毛巾','木雕','稻穗','布','蜡笔','草帽','拖鞋','卷纸','抽油烟机','壁灯','毛线','店窗','碗','积木','小火车','盐','长坐')
for f,ti in(('T8','一楼：茶亭'),('T9','二楼：一家人住的地方')):
    WIN=grab(src[f],'WIN.update');DR=eval(re.search(r"^DR=(dict\(.*\))",src[f],re.M).group(1));K=196;W0,H0=3307,2339;im=Image.new('RGB',(W0,H0),'#fffdf7');d=ImageDraw.Draw(im);d.rectangle([40,40,W0-40,H0-40],outline=INK,width=4)
    OX,OY=1325,2180;X=lambda u:OX+u*K;Y=lambda v:OY-v*K;R=lambda a,b,c,e,**k:d.rectangle([X(a),Y(e),X(c),Y(b)],**k)
    d.text((80,58),f'2012 桥头茶亭 · {ti} · 平面图',font=F(54),fill=INK);d.text((80,132),f'比例约 1:40，下面是街。尺寸：毫米。净高 {"2950" if f=="T8" else "2480"}，地板高 {"0（海拔 78.72 米）" if f=="T8" else "3200"}。',font=F(28),fill='#6a6480')
    R(-5.4,0,5.4,9.6,fill='#b9ac8c',outline=INK,width=3);R(-5,.4,5,9.2,fill='#fffaf0')
    for r,L in REG[f].items():
        for a in L:R(*a,fill=dict(A='#f6ead2',L='#f6ead2',B='#f3ddcf',S='#ece6da',P='#e6edda',K='#f5e7bd',C='#dde8ec',Q='#dde8ec',W='#eee3d3')[r])
    for a in U[f]:R(*a,fill='#8f8468')
    for k,(s,c,z,w,h,b) in WIN.items():
        q=dict(S=(c-w/2,0,c+w/2,.4),N=(c-w/2,9.2,c+w/2,9.6),W=(-5.4,c-w/2,-5,c+w/2),E=(5,c-w/2,5.4,c+w/2))[s];R(*q,fill='#cfe6f5',outline=INK,width=2);m=((q[0]+q[2])/2,(q[1]+q[3])/2)
        d.line([(X(q[0]),Y(m[1])),(X(q[2]),Y(m[1]))] if s in'SN' else [(X(m[0]),Y(q[1])),(X(m[0]),Y(q[3]))],fill=INK,width=2)
    for k,(t,a,b,c,w) in DR.items():
        q=(c-w/2,a-.01,c+w/2,b+.01) if t=='u' else (a-.01,c-w/2,b+.01,c+w/2);R(*q,fill='#fffaf0')
    def arc(hu,hv,L,a0,a1):
        P=[(X(hu+L*math.cos(math.radians(a))),Y(hv+L*math.sin(math.radians(a)))) for a in[a0+(a1-a0)*i/24 for i in range(25)]];d.line(P,fill=BL,width=3);d.line([(X(hu),Y(hv)),P[-1]],fill=BL,width=6)
    if f=='T8':
        arc(3.66,.125,1.0,0,86);arc(1.53,6.10,.79,0,86)
        for c,y,w,tr,n in((-4.30,6.20,.96,.925,'滑门'),(3.42,5.53,.92,.885,'滑门')):
            R(c-w/2,y,c+w/2,y+.03,fill=BL);R(c-w/2+tr,y+.033,c+w/2+tr,y+.062,outline=BL,width=3);d.text((X(c+tr-(.35 if c>0 else 0)),Y(y+.22)),n+'，往右滑 '+mm(tr),font=F(22),fill=BL,anchor='mm')
    else:
        arc(1.035,6.222,.75,90,4);R(-.77,6.20,-.03,6.245,fill=BL);R(-.94,8.06,-.895,8.80,fill=BL);R(2.75,3.825,3.57,3.87,fill=BL)
    J=json.load(open(f'/室内/give/{f}/位置.json'));seen=[]
    if f=='T8':
        for k in range(7):R(2.74,6.3+k*.27,3.84,min(8.18,6.3+k*.27+.27),outline='#8a7a60',width=2)
        for k in range(8):R(3.9,6.3+k*.235,5,6.3+k*.235+.235,outline='#8a7a60',width=2)
        R(2.74,8.18,5,9.2,outline='#8a7a60',width=3);d.text((X(3.29),Y(7.1)),'上',font=F(30),fill='#8a7a60',anchor='mm');d.text((X(4.45),Y(7.1)),'再上',font=F(30),fill='#8a7a60',anchor='mm')
    else:
        for k in range(8):R(3.9,6.3+k*.235,5,6.3+k*.235+.235,outline='#8a7a60',width=2)
        R(2.74,8.18,5,9.2,outline='#8a7a60',width=2);d.text((X(4.45),Y(7.1)),'下',font=F(30),fill='#8a7a60',anchor='mm');R(2.78,6.2,3.9,6.27,fill='#8a5a3c')
    for o in J['东西']:
        k=o['东西'];n=re.sub(r'_[^_]*换.*$','',k).split('_')[0]
        if k.startswith(SKIP) or k.startswith(('楼梯','栏杆')) or o['位置'][2]>1.0:continue
        b=J['每件'][k]['盒子'];m=o['矩阵'];P=[]
        for x in(b['从'][0],b['到'][0]):
            for y in(b['从'][1],b['到'][1]):z=b['从'][2];P.append((m[0]*x+m[4]*z+m[8]*-y+m[12],-(m[2]*x+m[6]*z+m[10]*-y+m[14])))
        u0,u1,v0,v1=min(p[0] for p in P),max(p[0] for p in P),min(p[1] for p in P),max(p[1] for p in P);rug='毯' in n
        q=[(X(p[0]),Y(p[1])) for p in(P[0],P[1],P[3],P[2])];d.polygon(q,outline='#b9a98c' if rug else INK,fill=None if rug else '#fffdf7');d.line(q+[q[0]],fill='#b9a98c' if rug else INK,width=2);seen.append((n,(u0+u1)/2,(v0+v1)/2,(u1-u0)*K,(v1-v0)*K,rug))
    for n,u,v,w,h,rug in sorted(seen,key=lambda s:-s[3]*s[4]):
        if rug:continue
        s=22;V=h>w*1.3 and h>60;L=max(h if V else w,1)
        while s>13 and F(s).getlength(n)>L-6:s-=1
        g=Image.new('RGBA',(int(F(s).getlength(n))+6,s+8),(255,253,247,210));ImageDraw.Draw(g).text((g.size[0]/2,g.size[1]/2),n,font=F(s),fill='#4a4560',anchor='mm');g=g.rotate(90,expand=True) if V else g;im.paste(g,(int(X(u)-g.size[0]/2),int(Y(v)-g.size[1]/2)),g)
    LB=dict(T8=dict(A=(2.0,3.4),B=(-2.9,6.72),C=(1.92,6.65),S=(3.9,6.05)),T9=dict(L=(-.1,4.35),P=(-3.5,8.2),Q=(.1,7.6),C=(1.75,7.45),W=(-2.6,5.38),K=(3.55,2.75)))[f]
    for r,(u,v) in LB.items():d.text((X(u),Y(v)),NM[f+r],font=F(34),fill=RED,anchor='mm',stroke_width=5,stroke_fill='#fffdf7');d.text((X(u),Y(v)+30),f+r,font=F(20),fill=RED,anchor='mm',stroke_width=4,stroke_fill='#fffdf7')
    def ch(P,pos,hor,tx=24):
        for p,q in zip(P,P[1:]):
            if hor:
                y=pos;d.line([(X(p),y),(X(q),y)],fill=INK,width=2);[d.line([(X(t)-8,y+8),(X(t)+8,y-8)],fill=INK,width=3) for t in(p,q)];d.text(((X(p)+X(q))/2,y-4),mm(q-p),font=F(tx if (q-p)*K>60 else 16),fill=INK,anchor='mb')
            else:
                x=pos;d.line([(x,Y(p)),(x,Y(q))],fill=INK,width=2);[d.line([(x-8,Y(t)+8),(x+8,Y(t)-8)],fill=INK,width=3) for t in(p,q)];g=Image.new('RGBA',(160,34),(0,0,0,0));ImageDraw.Draw(g).text((80,30),mm(q-p),font=F(tx if (q-p)*K>60 else 16),fill=INK,anchor='mb');g=g.rotate(90,expand=True);im.paste(g,(int(x-33),int((Y(p)+Y(q))/2-80)),g)
    wl=lambda s:sorted({v for (g,c,z,w,h,b) in WIN.values() if g==s for v in(round(c-w/2,3),round(c+w/2,3))}|({3.66,4.66} if s=='S' and f=='T8' else set()))
    ch([-5.4]+wl('S')+[5.4],Y(0)+50,1);ch([-5.4,5.4],Y(0)+95,1);ch([-5.4]+wl('N')+[5.4],Y(9.6)-30,1);ch([0]+wl('W')+[9.6],X(-5.4)-40,0);ch([0,9.6],X(-5.4)-95,0);ch([0]+wl('E')+[9.6] if wl('E') else [0,9.6],X(5.4)+55,0)
    IN=dict(T8=([-5,1.10,1.22,2.62,2.74,5],8.95,[.4,6.06,6.18,9.2],-.95,[.4,5.4,5.5,9.2],3.0),T9=([-5,-.87,-.75,.98,1.10,2.62,2.74,5],8.98,[.4,5.0,5.1,6.06,6.18,9.2],-3.15 if 0 else -2.2,[.4,3.9,4.02,9.2],3.0))[f]
    ch(IN[0],Y(9.6)-75,1);ch(IN[4],X(5.4)+110,0);ch(IN[2],X(-5.4)-150,0)
    # 表
    x0=2610;y=230;d.text((x0,y),'门窗（u 往右，v 往屋里，从正面墙外皮正中量）',font=F(24),fill=INK);y+=42
    for t in('编号','在哪里','中心','宽×高','底'):d.text((x0+dict(编号=0,在哪里=90,中心=250,**{'宽×高':380,'底':540})[t],y),t,font=F(22),fill='#6a6480')
    y+=34
    for k,(s,c,z,w,h,b) in sorted(WIN.items()):
        for t,q in zip((k,dict(S='前墙',N='后墙',W='左墙',E='右墙')[s],('u ' if s in'SN' else 'v ')+mm(c),f'{mm(w)}×{mm(h)}',mm(z)),(0,90,250,380,540)):d.text((x0+q,y),t,font=F(22),fill=INK)
        y+=32
    DN=dict(T8=dict(M1='厨房，滑门',M2='厕所，转',M3='自家人，滑门',M0='大门，转'),T9=dict(M1='爸妈的房间',M2='孩子的洗澡间',M3='衣帽间，布帘',M4='爸妈的洗澡间',M5='孩子的房间'))[f]
    for k,(t,a,b,c,w) in sorted(DR.items()):
        for t_,q in zip((k,DN[k],('u ' if t=='u' else 'v ')+mm(c),f'{mm(w)}×{"2150" if k=="M0" else "2050"}'),(0,90,250,380)):d.text((x0+q,y),t_,font=F(22),fill=BL)
        y+=32
    y+=20
    for t in(dict(T8=['客人只在茶室、柜台前和厕所。','厨房和楼梯给自家人，滑门平常关着。','滑门挂在里面那一侧，往右滑，不是转的。','楼梯：左边 8 级、平台、右边 9 级，每级高 188。','家具准确位置看逐件清单，或直接用场景。'],T9=['楼上是一家人住的，客人不上来。','爸妈的洗澡间只从爸妈的房间进去。','没有阁楼窗；楼梯口靠墙没有窗。','房门平常开着靠墙；孩子的洗澡间门平常关着。','家具准确位置看逐件清单，或直接用场景。'])[f]):d.text((x0,y),'· '+t,font=F(24),fill='#5a5470');y+=38
    n=f'/茶亭/sheets/A-01_{"一楼" if f=="T8" else "二楼"}平面.png';im.save(n)
a=[Image.open(f'/茶亭/sheets/A-01_{t}平面.png').resize((1500,1061)) for t in('一楼','二楼')];s=Image.new('RGB',(1500,2125));s.paste(a[0],(0,0));s.paste(a[1],(0,1064));s.save('/室内/gd/o/p.jpg')
