# sheet.py : the drawings of tracks, bridges, portals and the motorway in true proportion
import math,json,subprocess
P=[];INK='#4a3f3a'
class V:
    def __init__(s,t,x0,y0,k,ox,oy): s.t=t;s.k=k;s.x0=x0;s.y0=y0;s.ox=ox;s.oy=oy;s.o=[]
    def X(s,x): return s.x0+s.ox+x*s.k
    def Y(s,z): return s.y0+s.oy-z*s.k
    def poly(s,p,f,st=INK,w=1.4,op=1): s.o.append(f'<path d="M'+' L'.join(f'{s.X(a):.1f} {s.Y(b):.1f}' for a,b in p)+f' Z" fill="{f}" stroke="{st}" stroke-width="{w}" stroke-linejoin="round" opacity="{op}"/>')
    def box(s,a,b,c,d,f,st=INK,w=1.4): s.poly([(a,b),(c,b),(c,d),(a,d)],f,st,w)
    def line(s,p,c=INK,w=1.5,dash=''): s.o.append(f'<path d="M'+' L'.join(f'{s.X(a):.1f} {s.Y(b):.1f}' for a,b in p)+f'" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" {f"stroke-dasharray={dash!r}" if dash else ""}/>')
    def circ(s,x,z,r,f,st=INK): s.o.append(f'<circle cx="{s.X(x):.1f}" cy="{s.Y(z):.1f}" r="{r*s.k:.1f}" fill="{f}" stroke="{st}" stroke-width="1.2"/>')
    def txt(s,x,z,t,a='middle',sz=19): s.o.append(f'<text x="{s.X(x):.1f}" y="{s.Y(z):.1f}" font-size="{sz}" text-anchor="{a}" fill="#3b322e" paint-order="stroke" stroke="#fbf6ea" stroke-width="5">{t}</text>')
    def dim(s,a,b,z,t,up=8):
        s.o.append(f'<path d="M{s.X(a):.1f} {s.Y(z):.1f} H{s.X(b):.1f} M{s.X(a):.1f} {s.Y(z)-6:.1f} v12 M{s.X(b):.1f} {s.Y(z)-6:.1f} v12" stroke="#b5432f" stroke-width="1.6" fill="none"/>');s.o.append(f'<text x="{(s.X(a)+s.X(b))/2:.1f}" y="{s.Y(z)-up:.1f}" font-size="18" text-anchor="middle" fill="#b5432f" paint-order="stroke" stroke="#fbf6ea" stroke-width="5">{t}</text>')
    def vdim(s,x,a,b,t,side=1):
        s.o.append(f'<path d="M{s.X(x):.1f} {s.Y(a):.1f} V{s.Y(b):.1f} M{s.X(x)-6:.1f} {s.Y(a):.1f} h12 M{s.X(x)-6:.1f} {s.Y(b):.1f} h12" stroke="#b5432f" stroke-width="1.6" fill="none"/>');s.o.append(f'<text x="{s.X(x)+10*side:.1f}" y="{(s.Y(a)+s.Y(b))/2+6:.1f}" font-size="18" text-anchor="{"start" if side>0 else "end"}" fill="#b5432f" paint-order="stroke" stroke="#fbf6ea" stroke-width="5">{t}</text>')
    def train(s,x,z=0):
        s.poly([(x-1.45,z+.9),(x+1.45,z+.9),(x+1.45,z+3.4),(x+1.1,z+4),(x-1.1,z+4),(x-1.45,z+3.4)],'#eef1ee');s.box(x-1.15,z+2,x-.1,z+3,'#a9cdd3',w=1);s.box(x+.1,z+2,x+1.15,z+3,'#a9cdd3',w=1);s.box(x-1.45,z+1.35,x+1.45,z+1.6,'#d2453c',w=0);s.box(x-1.2,z+.35,x+1.2,z+.9,'#5a5552',w=1)
        for e in(-.72,.72): s.box(x+e-.08,z,x+e+.08,z+.75,'#3d3a3a',w=.6)
    def side(s,a,n,z=0):
        for i in range(n):
            u=a+i*20.2;s.poly([(u,z+.9),(u+19.6,z+.9),(u+19.6,z+3.6),(u+19.2,z+4),(u+.4,z+4),(u,z+3.6)],'#eef1ee',w=1);s.box(u+.1,z+1.35,u+19.5,z+1.6,'#d2453c',w=0)
            for j in range(6): s.box(u+1.6+j*2.9,z+2,u+3.6+j*2.9,z+3,'#a9cdd3',w=.7)
            for w in(2.2,4.2,15.2,17.2): s.circ(u+w,z+.45,.42,'#5a5552')
    def rail(s,x,bal=True,bed='#b9ad9c'):
        if bal: s.poly([(x-1.9,-.62),(x+1.9,-.62),(x+1.45,-.2),(x-1.45,-.2)],bed)
        s.box(x-1.3,-.38,x+1.3,-.17,'#7a5a42')
        for e in(-.72,.72): s.box(x+e-.07,-.17,x+e+.07,-.14,'#4f4b4c',w=.8);s.box(x+e-.015,-.14,x+e+.015,-.04,'#4f4b4c',w=.8);s.box(x+e-.035,-.05,x+e+.035,0,'#b9bcc0',w=.8)
W,H=1000,620
def panel(t,k,ox,oy): v=V(t,(len(P)%2)*(W+24)+24,(len(P)//2)*(H+24)+100,k,ox,oy);P.append(v);return v
G='#a9bf7c'
# 1 track
v=panel('铁轨和路基，横着切开',105,500,400);v.poly([(-4.6,-2),(-2.6,-.62),(2.6,-.62),(4.6,-2)],'#c9b48e');v.rail(0);v.dim(-.72,.72,.35,'两条钢轨中间 1.44');v.dim(-1.3,1.3,.85,'枕木长 2.6，宽 0.25，厚 0.21，每 0.75 一根');v.dim(-1.9,1.9,-1.0,'道砟底宽 3.8，顶宽 2.9，厚 0.42');v.dim(-2.6,2.6,-1.5,'路基顶宽 5.2，两边斜坡 1 比 1.5');v.txt(0,1.9,'轨面 = 铁路高度.json 里的高度',sz=22);v.line([(0,1.75),(0,1.4)],w=1);v.txt(2.05,-.35,'道砟 #b9ad9c','start',17);v.txt(-2.05,-.35,'枕木 #7a5a42','end',17)
# 2 arch
def arch(v,a,b,top,spr,col,ring,g0):
    r=(b-a)/2;h=top-spr;m=(a+b)/2;pts=[(m-r*math.cos(math.pi*i/24),spr+h*math.sin(math.pi*i/24)) for i in range(25)];return pts
v=panel('石拱桥，每跨约 17 米（老线和山里的线）',13.2,120,150);col='#c9b795'
gr=lambda x:-20-9*math.sin((x+4)/60*math.pi) if -4<x<56 else -20
v.poly([(-9,-20)]+[(x,gr(x)) for x in range(-4,58,2)]+[(66,-20),(66,-33),(-9,-33)],G,w=1)
pt=[(-9,-.6),(66,-.6),(66,-20)]
xs=[56,38,20,2];v.poly([(-9,-.6),(66,-.6),(66,-20),(54,-20)],col)
bodies=[]
for i,x in enumerate((2,19,36,53)): bodies.append(x)
v.o.pop()
top=-1.5
path=[(-9,.5),(66,.5),(66,-20.5)]
for i in range(len(bodies)-1,-1,-1):
    x=bodies[i];path+=[(x+1.0,-9)] if i<len(bodies)-1 else [];path+=[]
    if i==0: path+=[(x+1.35,gr(x)-.5),(-9,-20.5)];break
    path+=([(x+1.35,gr(x)-.5)] if i<len(bodies)-1 else [])+[(x-1.35,gr(x)-.5)];a=bodies[i-1]+1.;b=x-1.;path+=arch(v,a,b,top,-9,col,1,0)[::-1]
path=[p for j,p in enumerate(path) if j<3 or True]
v.poly(path,col)
for i in range(3):
    a=bodies[i]+1;b=bodies[i+1]-1;A=arch(v,a,b,top,-9,0,0,0);O=[((x-(a+b)/2)*1.09+(a+b)/2,(z+9)*1.09-9) for x,z in A];v.poly(A+O[::-1],'#ddcfb0',w=1)
for x in bodies: v.box(x-1.35,-9.5,x+1.35,-8.8,'#ddcfb0',w=1)
v.box(-9,.1,66,.55,'#ddcfb0',w=1);v.side(4,2);v.dim(2,19,-14.5,'17');v.vdim(28,-1.5,0,'顶上 1.5');v.txt(28.5,-28.4,'墩顶 2.0，往下每 40 米宽 1 米',sz=18);v.txt(28.5,-31.6,'桥面外宽 5.9，石栏高 0.55，上面铁栏到 1.1',sz=18)
# 3 beam
v=panel('梁桥（横贯线、南环线，还有矮的地方）',13.2,120,170);v.poly([(-9,-17),(66,-13),(66,-32),(-9,-32)],G,w=1)
for x in(2,19,36,53): v.box(x-.9,-18.5,x+.9,-3.6,'#cfc8ba');v.poly([(x-1.3,-2.3),(x+1.3,-2.3),(x+.9,-3.6),(x-.9,-3.6)],'#ddd7ca')
v.box(-9,-2.2,66,-.6,'#d9d2c4');[v.line([(x,-2.2),(x,-.6)],w=2) for x in(2,19,36,53)];v.line([(-9,1.1),(66,1.1)],'#5c6a62',2);[v.line([(x,-.6),(x,1.1)],'#5c6a62',1.4) for x in range(-9,67,2)];v.side(4,2);v.vdim(44.5,-2.2,0,'2.1');v.dim(19,36,-10,'17');v.txt(28,-25,'一根圆柱，直径 1.8，上面托梁长 4.8',sz=18);v.txt(28,-28,'混凝土 #cfc8ba，梁 #d9d2c4，栏杆 #5c6a62',sz=18)
# 4 girder over a road: section
v=panel('下承钢板梁：过马路，桥底要高的时候',44,330,330);v.box(-2.95,-.9,2.95,-.62,'#4f6b5c');v.rail(0)
for e in(-1,1): v.box(e*2.35-.12,-.9,e*2.35+.12,1.1,'#5f7f6d');v.box(e*2.35-.3,1.05,e*2.35+.3,1.17,'#4f6b5c');v.box(e*2.35-.3,-.98,e*2.35+.3,-.86,'#4f6b5c');v.box(min(e*2.6,e*3.5),-.7,max(e*2.6,e*3.5),-.6,'#8a8d8e');v.line([(e*3.45,-.6),(e*3.45,.55)],'#4f6b5c',3)
v.train(0);v.box(-7,-6.1,14.5,-5.9,'#8f8d88');v.poly([(-1.2,-5.9),(1.3,-5.9),(1.3,-2.5),(-1.2,-2.5)],'#e7d7a8');v.txt(.05,-4.4,'车高 3.4',sz=17);v.vdim(3.1,-5.9,-.9,'路面到桥底 5 以上');v.vdim(-3.0,-.9,0,'0.9',-1);v.vdim(-3.9,0,1.1,'梁高出轨面 1.1',-1);v.dim(-2.23,2.23,4.6,'两片梁中间净宽 4.4');v.txt(9.6,3.4,'36 米以上换桁架：',sz=18);v.txt(9.6,2.75,'节间 6 米，桁架高 7.5，',sz=18);v.txt(9.6,2.1,'中间净宽 5.0，净高 6.0',sz=18);v.txt(9.6,1.1,'钢 #5f7f6d，边 #4f6b5c',sz=18)
# 5 sea bridge
v=panel('跨海桥：34 米一跨，过大船的地方一孔 68 米',6.6,60,330);v.box(-9,-29,137,-20,'#7cc3cb',w=0);v.box(-9,-40,137,-29,'#d9c79c',w=0)
X=[0,34,102,136];v.box(130,-29,150,-20,'#7cc3cb',w=0);v.box(130,-40,150,-29,'#d9c79c',w=0)
for x in X[:4]:
    if x in(0,34,102,136): v.box(x-1.3,-19,x+1.3,-2.6,'#d4cdbd');v.box(x-3.1,-30,x+3.1,-18.6,'#c9c1ae');v.box(x-3.4,-19.2,x+3.4,-18.4,'#e4ddcc')
v.box(-9,-2.6,34,-.6,'#e4ddcc');v.box(102,-2.6,150,-.6,'#e4ddcc');v.box(34,-1.5,102,-.6,'#eef0ec')
A=[(34+68*i/40,13.6*math.sin(math.pi*i/40)-.6) for i in range(41)];v.line(A,INK,9);v.line(A,'#f4f1e8',6)
for i in range(1,14): x=34+68*i/14;v.line([(x,-.6),(x,13.6*math.sin(math.pi*i/14)-.6)],'#8a8d8e',1.5)
v.side(40,2);v.side(-6,1);v.poly([(52,-19),(84,-19),(87,-15.5),(49,-15.5)],'#c8563c',w=1);v.box(56,-15.5,63,-9,'#f4f1e8',w=1);v.box(66,-15.5,82,-12.5,'#d2b04a',w=1);v.dim(34,102,17,'68');v.dim(0,34,-7,'34');v.vdim(68,-2.0,13,'拱高 13.6');v.txt(64,-34.5,'水里的墩座直径 6.2，露出水面 1.5；柱子直径 2.6；桥面外宽 5.9',sz=18);v.txt(64,-38,'石白 #e4ddcc，拱 #f4f1e8。航道两边的桥边挂黄色方牌，没有字',sz=18)
# 6 portal
v=panel('隧道口',38,360,430);v.poly([(-9.5,-1),(-9.5,3),(-6,7),(-1,9.6),(3,9.3),(8,6),(16,4),(16,-1)],G,w=1);v.poly([(-5,-.7),(5,-.7),(5,7.6),(-5,7.6)],'#b9b1a0');v.box(-5.3,7.6,5.3,8.2,'#d6cdb9')
o=lambda R,z:[(-R,-.7)]+[(-R*math.cos(math.pi*i/20),z+R*math.sin(math.pi*i/20)) for i in range(21)]+[(R,-.7)]
v.poly(o(3.25,3.8),'#d6cdb9');v.poly(o(2.6,3.8),'#3b3634');v.poly([(-9,-.7),(-5,-.7),(-5,6.4),(-9,1.6)],'#a89f8d');v.poly([(9,-.7),(5,-.7),(5,6.4),(9,1.6)],'#a89f8d');v.rail(0);v.train(0);v.dim(-2.6,2.6,-1.3,'洞宽 5.2',-14);v.vdim(2.95,0,6.4,'轨面到洞顶 6.4');v.txt(6.3,8.6,'坡上的草和树盖到墙后面','start',18);v.txt(9.4,3,'两边斜墙 45 度','start',18);v.txt(9.4,2.3,'石头 #b9b1a0','start',18);v.txt(9.4,1.6,'拱圈 #d6cdb9','start',18)
# 7 crossing plan
v=panel('平交道，从上面看',30,430,300);v.box(-14,-9,18,9,G,w=0);v.box(-4,-9,4,9,'#9a9893',w=0);v.box(-6,-9,-4,9,'#d6cdb9',w=1);v.box(4,-9,6,9,'#d6cdb9',w=1)
v.box(-14,-1.9,18,1.9,'#b9ad9c',w=1);x=-13.8
while x<18:
    if not -6.2<x<6.2: v.box(x-.12,-1.3,x+.12,1.3,'#7a5a42',w=.4)
    x+=.75
v.box(-6.3,-1.95,6.3,1.95,'#a68e6c');[v.line([(-6.3,z),(6.3,z)],'#7d6748',1) for z in(-1.5,-1.05,-.35,.35,1.05,1.5)]
for e in(-.72,.72): v.line([(-14,e),(18,e)],'#4f4b4c',5);v.line([(-14,e),(18,e)],'#c3c6ca',2)
for sx,sz in((-1,-1),(1,1)):
    v.line([(sx*6.4,sz*4.2),(sx*.2,sz*4.2)],'#fff',9);v.line([(sx*6.4,sz*4.2),(sx*.2,sz*4.2)],'#d2453c',7,'16 16');v.circ(sx*6.6,sz*4.2,.4,'#e0a53a');v.line([(sx*4,sz*5.4),(0,sz*5.4)],'#fff',5)
v.txt(11.8,5.8,'横杆离轨道中线 4.2',sz=18);v.txt(11.8,4.9,'停车线 5.4，靠左行驶',sz=18);v.txt(11.8,-3.6,'木板和轨面一样平',sz=18);v.txt(11.8,-4.5,'轨边留 6 厘米的槽',sz=18);v.txt(11.8,-6.4,'路在两边各 8 米内放平',sz=18)
# 8 motorway
v=panel('高速高架，横着切开',30,480,250);v.box(-15,-9.6,16,-8.8,G,w=0);D='#d9d6cc'
v.poly([(-13.2,-.0),(13.2,0),(13.2,-.35),(8,-.6),(7,-1.8),(-7,-1.8),(-8,-.6),(-13.2,-.35)],D);v.box(-12.7,0,12.7,.08,'#8b8985',w=.6)
v.poly([(-7.6,-1.8),(7.6,-1.8),(7.6,-2.6),(6.9,-3.4),(-6.9,-3.4),(-7.6,-2.6)],'#cfcabd')
for e in(-6,6): v.box(e-.9,-9.2,e+.9,-3.4,'#cfcabd')
for e in(-12.95,12.95): v.box(e-.22,0,e+.22,1.05,'#eceae2')
v.box(-1.5,.0,1.5,.35,'#e3e0d5');v.box(-1.1,.35,1.1,1.1,'#6b8a49')
for e,c in((-8.7,'#c8433a'),(-4.5,'#4f7fb0'),(4.5,'#d2b04a'),(8.7,'#eef1ee')): v.poly([(e-1.2,.3),(e+1.2,.3),(e+1.2,1.3),(e+.85,2.4),(e-.85,2.4),(e-1.2,1.3)],c)
v.dim(-13.2,13.2,3.6,'26.4');v.dim(-6,6,-6.8,'两根柱子中到中 12');v.vdim(9.2,-1.8,0,'1.8');v.txt(0,-10.6,'每跨 32 米。车道线在离中线 6.6 米，边线在 2.3 和 10.7 米，护栏在 12.9 米',sz=18);v.txt(0,-11.5,'过马路的几跨，路面到桥底薄到 1.0 到 1.6，照表',sz=18)
n=(len(P)+1)//2;TW,TH=2*W+72,n*(H+24)+110
o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{TW}" height="{TH}" font-family="Noto Sans CJK SC,Noto Sans SC,sans-serif"><rect width="100%" height="100%" fill="#efe6d2"/><text x="28" y="64" font-size="40" fill="#3b322e">铁轨、桥和隧道的样子（单位米，照比例画）</text>']
for i,v in enumerate(P): o.append(f'<g><clipPath id="c{i}"><rect x="{v.x0}" y="{v.y0}" width="{W}" height="{H}" rx="14"/></clipPath><rect x="{v.x0}" y="{v.y0}" width="{W}" height="{H}" rx="14" fill="#fbf6ea"/><g clip-path="url(#c{i})">'+''.join(v.o)+f'</g><text x="{v.x0+22}" y="{v.y0+38}" font-size="25" font-weight="700" fill="#3b322e" paint-order="stroke" stroke="#fbf6ea" stroke-width="6">{v.t}</text></g>')
open('/tmp/cw/sheet.html','w').write('<body style="margin:0">'+''.join(o)+'</svg></body>')
subprocess.run(['node','-e',f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:{TW},height:{TH}}}}});await p.goto('file:///tmp/cw/sheet.html');await p.screenshot({{path:'/tmp/cw/sheet.png'}});await b.close()}})()"])
