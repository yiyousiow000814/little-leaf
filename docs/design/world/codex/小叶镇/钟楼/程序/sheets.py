# 图纸：从成品场景正投影拍出来，再照模型的数字标尺寸。python3 sheets.py <出的文件夹>
import sys,json,math,subprocess,os
sys.path.insert(0,'/tmp/k');OUT=sys.argv[1];sys.argv=['x'];os.makedirs(OUT,exist_ok=True)
exec(open('/tmp/k/tower.py').read());PL_=json.load(open('/tmp/k/out/place.json'))
from PIL import Image,ImageDraw,ImageFont
T_='/tmp/k/fin/sh';os.makedirs(T_,exist_ok=True);FP='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc';Fo=lambda s:ImageFont.truetype(FP,s)
INK='#27404a';RED='#b2452f';BG='#fbf7ec';SH=[];VW={}
def view(n,eye,at,wm,hm,ppm,**k):
    """正投影：wm×hm 米，ppm 像素一米"""
    e,a=np.array(eye,float),np.array(at,float);f=(a-e)/np.linalg.norm(a-e);up=np.array((0,0,-1.)) if abs(f[1])>.99 else np.array((0,1.,0));r=np.cross(f,up);VW[n]=(a,r,up,wm,hm,ppm)
    SH.append(dict(out=f'{T_}/{n}.png',w=round(wm*ppm),h=round(hm*ppm),eye=list(map(float,e)),at=list(map(float,a)),size=hm,bg=BG,**k))
TOP=AP+2.6;H_=TOP+1.6
for n,d in(('北',(0,-1)),('东',(1,0)),('南',(0,1)),('西',(-1,0))):
    yc=H_/2-1.;view('立面_'+n,(d[0]*40,yc,d[1]*40),(0,yc,0),14.,H_,44,square=False,sun=[-d[0]-.55*d[1],-1.1,-d[1]+.55*d[0]])
view('剖面',(1.2,H_/2-1.,0),(-20,H_/2-1.,0),14.,H_,60,square=False,near=.01,door=0)
for n,y in(('一楼',1.9),('二楼',H1+1.5),('三楼',H2+1.5),('钟室',H3+1.5)):view('平面_'+n,(0,y,0),(0,y-10,0),12.4,12.4,70,square=n=='一楼',near=.01,far=4.,door=1. if n=='一楼' else 0)
view('屋顶',(0,40,0),(0,0,0),12.4,12.4,70,square=False)
view('总平面',(-.5,60,-.5),(-.5,0,-.5),32.,42.,40,hide=[f'Square/tree_{i}/leaves' for i in(1,2,3,4)])
view('大样_门',(0,1.95,-30),(0,1.95,0),5.6,5.0,170,square=False,sun=[.55,-1.1,1.]);view('大样_窗',(0,6.1,-30),(0,6.1,0),4.6,3.4,170,square=False,sun=[.55,-1.1,1.]);view('大样_一楼窗',(3.15,2.3,-30),(3.15,2.3,0),2.0,3.0,170,square=False,sun=[.55,-1.1,1.])
view('大样_钟面',(0,CY,-30),(0,CY,0),4.8,4.6,170,square=False,sun=[.55,-1.1,1.],hour=10.14);view('大样_钟室',(0,14.9,-30),(0,14.9,0),8.0,3.8,130,square=False,sun=[.55,-1.1,1.])
view('大样_机芯',(0,H2+.9,2.0),(0,H2+.9,-9),3.2,2.6,170,square=False,near=.01)
b=PL_['obj']['长椅1'];view('大样_长椅',(b[0],b[1]+.55,b[2]+6),(b[0],b[1]+.55,b[2]),2.5,1.5,200,near=5.,far=9.);view('大样_长椅侧',(b[0]+6,b[1]+.55,b[2]),(b[0],b[1]+.55,b[2]),1.6,1.5,200,near=5.,far=8.)
t=PL_['obj']['圆椅'];view('大样_圆椅',(t[0],t[1]+1.2,t[2]),(t[0],t[1]-5,t[2]),4.2,4.2,110,near=.01)
if 'noshot' not in os.environ:
    json.dump(SH,open(f'{T_}/a.json','w'));ps=[]
    for i in range(3):json.dump(SH[i::3],open(f'{T_}/s{i}.json','w'));ps.append(subprocess.Popen(['bash','/tmp/k/pkt.sh','shots',f'{T_}/s{i}.json'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT))
    for p in ps:o=p.communicate()[0].decode();print('拍好' in o or o)
class S:
    def __init__(s,w,h,title,note=''):
        s.im=Image.new('RGB',(w,h),BG);s.d=ImageDraw.Draw(s.im);s.d.text((36,22),title,font=Fo(40),fill=INK);x=36+s.d.textlength(title,font=Fo(40))+26;s.d.text((x,36),note or '从成品模型正投影拍的，尺寸单位：米',font=Fo(22),fill='#7a7365')
    def put(s,n,x,y,cap=None):
        a,r,u,wm,hm,p=VW[n];i=Image.open(f'{T_}/{n}.png').convert('RGB');s.im.paste(i,(x,y));s.o=(x+i.width/2,y+i.height/2,a,r,u,p);s.box=(x,y,x+i.width,y+i.height)
        if cap:s.d.text((x+i.width/2-s.d.textlength(cap,font=Fo(28))/2,y+i.height+6),cap,font=Fo(28),fill=INK)
        return i.width,i.height
    def P(s,w):x,y,a,r,u,p=s.o;q=np.array(w,float)-a;return(x+float(q@r)*p,y-float(q@u)*p)
    def dim(s,a,b,off,txt=None,c=RED,fs=21,ext=True):
        """a、b 是世界坐标；off=(右,上) 像素，把尺寸线挪开"""
        p,q=np.array(s.P(a)),np.array(s.P(b));o=np.array((off[0],-off[1]),float);p2,q2=p+o,q+o;d=s.d
        if ext and (off[0] or off[1]):d.line([*p,*p2],fill='#c9a79b',width=1);d.line([*q,*q2],fill='#c9a79b',width=1)
        d.line([*p2,*q2],fill=c,width=2);v=q2-p2;L=np.linalg.norm(v);v=v/max(L,1e-6);nn=np.array((-v[1],v[0]))
        for e in(p2,q2):d.line([*(e-(v+nn)*7),*(e+(v+nn)*7)],fill=c,width=2)
        txt=txt or f'{np.linalg.norm(np.array(a,float)-np.array(b,float)):.2f}';f=Fo(fs);w=d.textlength(txt,font=f);m=(p2+q2)/2
        if abs(v[0])>.7:x,y=m[0]-w/2,m[1]-fs-5
        else:x,y=m[0]+7,m[1]-fs/2
        d.rectangle([x-2,y-1,x+w+2,y+fs+3],fill=BG);d.text((x,y),txt,font=f,fill=c)
    def lab(s,w,txt,off=(40,-40),fs=21,c=INK):
        p=s.P(w);q=(p[0]+off[0],p[1]-off[1]);s.d.line([*p,*q],fill=c,width=2);s.d.ellipse([p[0]-4,p[1]-4,p[0]+4,p[1]+4],fill=c);f=Fo(fs);W=s.d.textlength(txt,font=f);x=q[0] if off[0]>=0 else q[0]-W;s.d.rectangle([x-3,q[1]-fs/2-3,x+W+3,q[1]+fs/2+5],fill=BG);s.d.text((x,q[1]-fs/2),txt,font=f,fill=c)
    def poly(s,pts,c='#a5705c'):s.d.polygon([s.P(p) for p in pts],fill=c)
    def text(s,x,y,t,fs=22,c=INK):
        for l in t.split('\n'):s.d.text((x,y),l,font=Fo(fs),fill=c);y+=fs*1.5
    def save(s,n):s.im.save(f'{OUT}/{n}.png',optimize=True);print(n,s.im.size)
LV_=[(0,'广场、一楼 0.00'),(H1,f'二楼 {H1:.2f}'),(H2,f'三楼 {H2:.2f}'),(H3,f'钟室 {H3:.2f}'),(HE,f'屋檐 {HE:.2f}'),(AP,f'屋尖 {AP:.2f}')]
# ---- 立面 ----
W0,HH=round(14*44),round(H_*44);s=S(W0*4+5*40+230,HH+170,'钟楼 2：四个立面')
for i,(n,d,c) in enumerate((('北',(0,-1),'北面（正门，朝站前街）'),('东',(1,0),'东面'),('南',(0,1),'南面'),('西',(-1,0),'西面（楼梯在里面）'))):
    s.put('立面_'+n,40+i*(W0+40),90,c);R_=s.o[3]
    for hw,y in((S1,1.0),(S2,H2+.5),(S3,H3+.6)):
        if i in(0,1):s.dim(-R_*hw+(0,y,0),R_*hw+(0,y,0),(0,0),f'{2*hw:.2f}',ext=False) if i==1 else None
    if i==0:
        s.dim(-R_*S1,R_*S1,(0,-22),f'{2*S1:.2f}');s.dim(-R_*(S3+EO)+(0,HE,0),R_*(S3+EO)+(0,HE,0),(0,-34),f'檐宽 {2*(S3+EO):.2f}')
for y,t in LV_:
    x0=40;q=s.P((0,y,0))[1];s.d.line([40,q,s.im.width-225,q],fill='#9db0b4',width=1);s.d.text((s.im.width-215,q-14),t,font=Fo(23),fill=INK)
s.save('2_四个立面')
# ---- 剖面 ----
s=S(round(14*60)+850,round(H_*60)+150,'钟楼 3：剖面（从正中间切开，往西看）');s.put('剖面',60,90)
at=lambda z,y:(0,y,z)
for k,sg in((0,-1),(2,1)):
    for hw,v0,v1,ops in((S1,-.5,H2,OPN[k]),(S2,H2,H3,[CLK]),(S3,H3,HE,[BA])):
        iv=[(v0,v1)]
        for o in ops:
            l=o.intersection(shapely.LineString([(0,v0),(0,v1)]))
            if l.length>.05:a,b=l.bounds[1],l.bounds[3];iv=[q for p,r in iv for q in((p,min(r,a)),(max(p,b),r)) if q[1]-q[0]>.02]
        for p,r in iv:s.poly([at(sg*(hw-WT),p),at(sg*hw,p),at(sg*hw,r),at(sg*(hw-WT),r)])
for y,hw in((0,S1-WT),(H1,S1-WT),(H2,S2-WT),(H3,S3-WT)):s.poly([at(-hw,y-.22),at(hw,y-.22),at(hw,y),at(-hw,y)])
for (a,_),(b,_2) in zip(LV_[:-1],LV_[1:]):s.dim(at(7,a) if 0 else at(-S1,a),at(-S1,b),(-40,0),f'{b-a:.2f}')
for y,t in LV_:q=s.P((0,y,0))[1];s.d.line([60,q,930,q],fill='#9db0b4',width=1);s.d.text((935,q-14),t,font=Fo(24),fill=INK)
s.dim(at(-S1,.6),at(-S1+WT,.6),(0,0),f'墙厚 {WT:.2f}',ext=False);s.dim(at(-S3+WT,H3+.25),at(S3-WT,H3+.25),(0,0),f'钟室净宽 {2*(S3-WT):.2f}',ext=False)
s.dim(at(-S1+WT,.25),at(S1-WT,.25),(0,0),f'一楼净宽 {2*(S1-WT):.2f}',ext=False)
s.text(1100,420,f'''楼梯在西边，每层两段，中间一个转角平台
  一楼到二楼 24 级，每级高 {H1/24:.3f}、深 0.28
  二楼到三楼 24 级，每级高 {(H2-H1)/24:.3f}
  三楼到钟室 25 级，每级高 {(H3-H2)/25:.3f}
  梯宽 1.05，扶手高 0.95，平台深 1.10
楼板厚 0.22
大钟：口径 1.90，口离钟室地板 {14.98-H3:.2f}
钟摆：长 2.85，穿过三楼地板的长缝
  （0.34 × 0.16）
钟面中心高 {CY:.2f}，四根横轴连到四个钟面
红棕色是切开的墙和楼板''',23);s.save('3_剖面')
# ---- 各层平面 ----
K=round(12.4*70);s=S(K*3+4*40,K*2+250,'钟楼 4：各层平面和屋顶（上面是北）')
def walls(y,hw,ops4):
    for k in range(4):
        iv=[(-hw,hw)]
        for o in ops4[k]:
            l=o.intersection(shapely.LineString([(-9,y),(9,y)]))
            if l.length>.05:a,b=l.bounds[0],l.bounds[2];iv=[q for p,r in iv for q in((p,min(r,a)),(max(p,b),r)) if q[1]-q[0]>.02]
        for p,r in iv:s.poly([(TF[k]@np.array((u,y,w,1)))[:3] for u,w in((p,hw),(r,hw),(min(r,hw-WT) if r==hw else r,hw-WT),(max(p,-hw+WT) if p==-hw else p,hw-WT))])
ALL=[('一楼',1.9,S1,OPN,'一楼 0.00（切在 1.90 高）'),('二楼',H1+1.5,S1,OPN,'二楼 4.20（切在 5.70 高）'),('三楼',H2+1.5,S2,[[CLK]]*4,'三楼 8.40，机芯（切在 9.90 高）'),('钟室',H3+1.5,S3,[[BA]+BS]*4,'钟室 12.80（切在 14.30 高）')]
for i,(n,y,hw,o4,c) in enumerate(ALL):
    s.put('平面_'+n,40+(i%3)*(K+40),90+(i//3)*(K+60),c);walls(y,hw,o4);s.dim((-hw,y,hw),(hw,y,hw),(0,-38),f'{2*hw:.2f}');s.dim((hw-WT-.35,y,-hw+WT),(hw-WT-.35,y,hw-WT),(0,0),f'净 {2*(hw-WT):.2f}',ext=False)
    X0,X1=-ST1,-ST0
    if n!='钟室':s.dim((X0,y,3.05),(X1,y,3.05),(0,0),f'楼梯 {X1-X0:.2f}',ext=False);s.lab((-2.62,y,-1.3),'上',(70,40),26)
    if n=='一楼':s.dim((-.98,y,-hw),(.98,y,-hw),(0,26),'门洞 1.96');s.lab((1.9,y,1.2),'守钟人的房间，家具还没给',(-20,0),22)
    if n=='二楼':s.lab((0,y,.1),'重锤落下来的地方，木栏杆 2.00 × 1.30',(60,-150),22)
    if n=='三楼':s.lab((0,y,0),'机芯 2.10 × 1.20',(80,120),22)
    if n=='钟室':s.dim((-1.25,y,-hw),(1.25,y,-hw),(0,26),'拱洞 2.50');s.lab((0,y,0),'大钟 口径 1.90，木架 3.10 × 2.90',(60,-190),22)
s.put('屋顶',40+K+40,90+K+60,f'屋顶，四面坡，檐宽 {2*(S3+EO):.2f}，尖 {AP:.2f}');s.dim((-S3-EO,HE,S3+EO),(S3+EO,HE,S3+EO),(0,-20),f'{2*(S3+EO):.2f}')
s.text(40+2*(K+40)+30,90+K+120,f'''外墙厚 {WT:.2f}
往上每一层收进去一点：
  一、二楼外宽 {2*S1:.2f}
  钟面那一层 {2*S2:.2f}
  钟室 {2*S3:.2f}
门：两扇，各 0.865 × 2.30，往屋里开 90 度
一楼窗 0.86 × 1.75，窗台高 1.55
二楼双窗 两个 0.80 × 2.00，窗台高 5.35
钟室小百叶窗 0.86 × 1.76，不能开
钟室拱洞 2.50 宽，木栏杆高 1.00''',26);s.save('4_各层平面')
# ---- 总平面 ----
g0=json.load(open('/mnt/project-files/story/站前街四车道/钟楼广场_地面/广场地面.json'));ca,sa=math.cos(.05),math.sin(.05);L2=lambda x,z:((x-9056)*ca+(z-7131)*sa,-(x-9056)*sa+(z-7131)*ca)
OB=PL_['obj'];s=S(32*40+760,42*40+150,'钟楼 1：总平面（上面是塔的北面）');s.put('总平面',40,90)
e=[L2(a[0],a[2]) for a in g0['可以铺的地面'][0]['外']];s.d.line([s.P((x,0,z)) for x,z in e+e[:1]],fill='#2f7f8f',width=3)
TR={1:(8.6,3.3),2:(7.4,2.5),3:(8.0,3.0),4:(7.0,2.5)}
for i,(h,r) in TR.items():
    p=OB[f'树{i}'];c=s.P(p[:3]);k=r*40
    for a in range(0,360,12):s.d.arc([c[0]-k,c[1]-k,c[0]+k,c[1]+k],a,a+7,fill='#4f7d45',width=3)
    s.d.text((c[0]-30,c[1]+k-34),f'树{i}',font=Fo(24),fill='#2f5a2a')
for i,l in enumerate(PL_['lamps']):
    c=s.P(l[:3]);s.d.ellipse([c[0]-11,c[1]-11,c[0]+11,c[1]+11],fill='#f0b93a',outline=INK,width=3);s.d.text((c[0]+14,c[1]-14),f'灯{i+1}',font=Fo(24),fill=INK)
for i in range(6):c=s.P(OB[f'长椅{i+1}'][:3]);s.d.text((c[0]-24,c[1]+14),f'椅{i+1}',font=Fo(22),fill=INK)
for i in range(3):
    c=s.P(OB[f'花坛{i+1}'][:3]);s.d.text((c[0]-24,c[1]-12),f'花坛{i+1}' if i<2 else '花\n坛\n3',font=Fo(22),fill='#8a2f5a')
s.dim((-S1,0,S1),(S1,0,S1),(0,-60),'塔 10.60');s.dim((S1,0,-S1),(S1,0,S1),(36,0),'10.60');s.dim((-8.84,0,-8.84),(8.84,0,-8.84),(0,0),'浅色石板一圈 17.68',ext=False);s.dim((0,0,-S1),(0,0,-15.6),(0,0),'正门前 10.30',ext=False)
x0=32*40+70;t='物件位置（塔的坐标，x 往东、z 往南，单位米）\n\n'
for i,(h,r) in TR.items():p=OB[f'树{i}'];t+=f'树{i}   x {p[0]:.2f}  z {p[2]:.2f}  高 {h:.1f}  树冠 {2*r:.1f}\n'
for i in range(6):p=OB[f'长椅{i+1}'];t+=f'长椅{i+1}  x {p[0]:.2f}  z {p[2]:.2f}  转 {math.degrees(p[3]):.0f}°\n'
p=OB['圆椅'];t+=f'六角长椅  绕着树1，外边到外边 3.32\n'
for i in range(3):p=OB[f'花坛{i+1}'];t+=f'花坛{i+1}  x {p[0]:.2f}  z {p[2]:.2f}  '+('3.10 × 0.82' if i<2 else '1.10 × 11.40')+'\n'
for i,l in enumerate(PL_['lamps']):t+=f'灯{i+1}   x {l[0]:.2f}  z {l[2]:.2f}  转 {math.degrees(l[3]):.0f}°\n'
t+='\n绿色虚线：树冠\n蓝线：广场可以铺的范围（站前街那一份地面）\n\n铺地\n  塔边一圈：浅色石板，每排宽 0.65，长 0.62 到 1.08\n  红砖收边：宽 0.24\n  其他：每排宽 0.56，长 0.60 到 1.02\n  缝宽 9 毫米，地面往北斜 1.2% 排水'
s.text(x0,110,t,23);s.save('1_总平面')
# ---- 门窗 ----
s=S(2450,1380,'钟楼 5：门和窗');s.put('大样_门',60,90,'正门（北面）');z=-S1
U=lambda u,v:(-u,v,z)   # 从外面看，u 往右
s.dim(U(-.98,2.10),U(.98,2.10),(0,60),'门洞宽 1.96');s.dim(U(-.875,0),U(-.01,0),(0,40),'门扇 0.865',ext=False);s.dim(U(.90,0),U(.90,2.30),(-46,0),'门扇高 2.30',ext=False);s.dim(U(1.9,0),U(1.9,3.08),(20,0),'门洞高 3.08',ext=False);s.dim(U(-1.62,3.40),U(1.62,3.40),(0,96),'雨棚宽 3.24，伸出 1.25');s.dim(U(-2.2,0),U(-2.2,1.04),(0,0),'石脚高 1.04',ext=False)
s.put('大样_窗',1060,90,'二楼双窗（北、东、南三面）');s.dim(U(-.96,5.35),U(-.16,5.35),(0,-50),'0.80');s.dim(U(.16,5.35),U(.96,5.35),(0,-50),'0.80');s.dim(U(-.16,5.35),U(.16,5.35),(0,-50),'0.32');s.dim(U(0,5.35),U(0,7.35),(0,0),'窗高 2.00',ext=False);s.dim(U(-1.768,5.366),U(-.968,5.366),(0,-100),'窗板 0.80')
s.put('大样_一楼窗',1900,90,'一楼窗，北东南各两个');s.dim(U(3.15-6.3-.43,1.55),U(3.15-6.3+.43,1.55),(0,-60),'0.86');s.dim(U(-3.15,1.55),U(-3.15,3.30),(0,0),'1.75',ext=False);s.dim(U(-4.0,0.85),U(-4.0,1.55),(0,0),'',ext=False) if 0 else None
s.text(60,1010,f"""门窗表
  正门：1 个，两扇，往屋里开 90 度。合页在两边的门框上。左边那扇（从外面看）带盖缝条，右边先开；两扇一起开也不会碰
  一楼窗：北 2、东 2、南 2，共 6 个，0.86 × 1.75，窗台高 1.55，不能开，窗框 0.055
  二楼双窗：北、东、南各 1 组（两个 0.80 × 2.00），共 6 个洞，窗台高 5.35，每组两扇绿窗板，合页在窗洞边，关上刚好盖住一个窗
  楼梯窗：西 2 个，0.62 × 1.35，窗台高 2.35 和 6.55
  钟室小百叶窗：每面 2 个，共 8 个，0.86 × 1.76，不能开
  钟室拱洞：每面 1 个，共 4 个，2.50 宽，底 13.62，顶 16.10，里面木栏杆高 1.00
  屋顶小气窗：每面 1 个，共 4 个，宽 0.92
  窗玻璃离外墙面 0.20；拱石和门框石突出墙面 0.05，中间那块再突出 0.02 到 0.05；石缝宽 6 到 10 毫米，两边的缝是直线
  所有石头的边磨圆 1 到 2 厘米，木头的边 0.5 到 1.2 厘米""",23);s.save('5_门和窗')
# ---- 钟 ----
s=S(2130,1420,'钟楼 6：钟面、钟室、机芯');s.put('大样_钟面',50,90,'钟面（四面一样），图上是 10:08');z=-S2
s.dim(U(-1.5,CY),U(1.5,CY),(0,0),'玻璃 3.00',ext=False);s.dim(U(-1.9,CY),U(1.9,CY),(0,-345),'石圈外边 3.80（上下左右四块到 4.00）',ext=False);s.dim(U(0,CY),U(0,CY+1.30),(0,0),'分针 1.30',ext=False)
s.put('大样_机芯',1000,90,'机芯（三楼，从正中切开往北看）');z=0;P_=lambda u,v:(-VW['大样_机芯'][1][0]*0+u,v,-9);s.dim(P_(-1.05,H2),P_(1.05,H2),(0,-26),'2.10');s.dim(P_(1.15,H2),P_(1.15,H2+1.40),(0,0),'1.40',ext=False)
z=-S3;s.put('大样_钟室',50,930-10,'');s.dim(U(-1.25,13.62),U(1.25,13.62),(0,-20),'2.50',ext=False);s.dim(U(1.45,13.62),U(1.45,16.10),(0,0),'2.48',ext=False);s.dim(U(-2.62-.43,13.72),U(-2.62+.43,13.72),(0,-20),'0.86',ext=False);s.dim(U(-.95,14.98),U(.95,14.98),(0,0),'大钟 1.90',ext=False)
s.text(1130,620,f"""钟面
  中心高 {CY:.2f}。乳白玻璃分 12 格，加中间一个圆
  铜圈内 1.47、外 1.625，凸出墙面 0.085
  数字用长条，12、3、6、9 是两条
  时针 0.86，分针 1.30；时针离墙 0.045，分针 0.085
  东面 10 点那一格玻璃偏黄，是后来换的，不是错

机芯在三楼正中，竖轴上到钟面高，再分四根横轴
钟摆 2.85 长，一个来回 3.4 秒，左右各 2 度
两个重锤，钢绳穿过三楼地板，落到二楼木栏杆里

大钟
  口径 1.90，高 1.37，挂在木架上，钟口高 14.98
  整点敲，钟身前后轻轻摆 6 度，约 9 秒停""",24);s.save('6_钟面_钟室_机芯')
# ---- 广场的东西 ----
s=S(1560,1030,'钟楼 7：长椅、六角长椅、花坛');s.put('大样_长椅',50,90,'长椅，正面');b=OB['长椅1'];Q=lambda u,v:(b[0]+u,b[1]+v,b[2]);s.dim(Q(-.925,0),Q(.925,0),(0,-22),'1.85');s.dim(Q(-1.05,0),Q(-1.05,.45),(0,0),'0.45',ext=False);s.dim(Q(1.02,0),Q(1.02,.88),(0,0),'0.88',ext=False)
s.put('大样_长椅侧',620,90,'长椅，侧面');Q=lambda u,v:(b[0],b[1]+v,b[2]+u);s.dim(Q(-.37,0),Q(.28,0),(0,-22),'0.65')
c=OB['圆椅'];s.put('大样_圆椅',50,480,'六角长椅，绕着树1');s.dim((c[0],c[1],c[2]-1.66),(c[0],c[1],c[2]+1.66),(0,0),'3.32',ext=False);s.dim((c[0]-.6,c[1],c[2]+1.16),(c[0]-.6,c[1],c[2]+1.66),(0,0),'0.50',ext=False)
s.text(980,120,"""长椅 6 张，同一个模型
  橡木条：坐的 5 条，宽 8.8 厘米、厚 3.2 厘米
          靠背 3 条，往后斜 15 度
  墨绿铸铁脚 3 个，铁管直径 3.8 厘米
  坐高 0.45
六角长椅 1 张，绕着树1
  6 段，每段 5 条木条，坐高 0.45
花坛 3 个
  石边宽 0.15，高 0.34 到 0.36
  1、2 在正门两边，3.10 × 0.82
  3 在西北边，1.10 × 11.40
  叶子 620、620、2700 片
树坑
  树1 六角形，外接半径 1.02
  其他三棵 1.70 × 1.70，石边高 0.10
路灯 5 盏（小叶镇_大街_低）、墙灯 2 盏
  （小叶镇_墙上），模型在 PR 740
  共用/路灯/款式，这一包不重复给""",24);s.save('7_长椅和花坛')
