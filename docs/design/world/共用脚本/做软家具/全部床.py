# OLD=旧款的家具夹 python3 全部床.py 出的夹 型号…    照用户点头的样品把床做软：床架按地方，被子真的垂下来。印：名字、面数、大小
import sys,os,re,math,traceback;from 软床 import *;from 拆床 import parts,roles
import 样品床 as Y
dk=Y.dk;CL=Y.CL
def mix(a,b,f): a,b=rgb(a),rgb(b);return '#%02x%02x%02x'%tuple(int(round(q*255)) for q in a*(1-f)+b*f)
lum=lambda c:float(rgb(c)@[.3,.6,.1])
CREAM='#f3eee2'
def split(name):
    a=name.split('@');reg=a[1] if len(a)>1 else '';k=a[0];v=''
    if k[-2:] in('_A','_B','_C'): v=k[-1];k=k[:-2]
    return k,v,reg
# ---------- 被褥：每个地方的布
def sty(reg,k):
    S={'城':dict(被=('星',),翻='细条',尾='人字',小枕=1),'枫':dict(被=('织带',),厚=.017,翻='细条',枕='细条',流苏=1),'叶':dict(被=('叶',),翻='细条',尾='花'),
    '晴':dict(被=('毛衣',),翻='平',枕='细条'),'桥':dict(被=('格线',),绗=.26,翻='平',枕='格'),'海':dict(被=('宽条',),翻='平',枕='条'),'湾':dict(被=('横',),翻='平',枕='横'),
    '灯':dict(被=('点',),翻='细条',枕='平'),'眠':dict(被=('菱',),翻='平',枕='细条'),'鹿':dict(被=('点大',),厚=.020,翻='绒',枕='平'),'森':dict(被=('格',),翻='平',枕='平',厚=.022),
    '麦':dict(被=('拼布',),绗=.21,鼓=.016,翻='平',枕='平'),'云':dict(被=('绒',),绗=.30,鼓=.034,翻='平',枕='绒'),'雪':dict(被=('格线深',),绗=.1967,鼓=.030,翻='绒',枕='格'),'鹤':dict(被=('羽',),翻='平',枕='细条'),
    '樱':dict(被=('花',),翻='平',枕='花'),'沙':dict(被=('织带',),厚=.012,鼓=-.006,流苏=1,枕='菱'),'岛':dict(被=('宽条',),厚=.014,翻='平',枕='细条'),'笠':dict(被=('格线浅',),绗=.27,鼓=.026,翻='平',枕='菱'),
    '雾':dict(被=('菱',),绗=.34,鼓=.024,翻='平',枕='细条'),'':dict(被=('双格',),翻='平',枕='细条')}.get(reg,dict(被=('人字',),翻='平',枕='平'))
    return dict(S)
def feather(c,c2,n=256):
    A=cloth(c,'平');y,x=np.mgrid[:n,:n]
    for i in range(4):
        for j in range(4):
            cx,cy=(i+.5*(j%2)+.25)*n/4%n,(j+.5)*n/4;dx,dy=(x-cx+n/2)%n-n/2,(y-cy+n/2)%n-n/2;L=n*.10;k=abs(dy)<L;w=.34*L*np.sqrt(np.clip(1-(dy/L)**2,0,1))*(1+.5*dy/L);A[k&(abs(dx)<w)&(abs(dx)>n*.006)]=rgb(c2)
    return A
def patch(c,n=288):
    "拼布：四块乘四块，颜色围着主色走"
    A=cloth('#ffffff','平',n=n);P=[c,mix(c,'#f6ecd4',.55),mix(c,'#d98a62',.60),mix(c,'#f6ecd4',.80),mix(c,'#8aa887',.60),mix(c,'#e9c06c',.65),mix(c,'#7e9fb6',.55)];g=n//4;o=[[0,3,2,5],[1,4,3,0],[6,0,5,3],[3,2,1,4]];y,x=np.mgrid[:g,:g]
    for i in range(4):
        for j in range(4):
            q=o[i][j];B=np.ones((g,g,3))*rgb(P[q]);h=rgb(mix(P[q],'#fffaf0',.55) if lum(P[q])<.72 else mix(P[q],c,.45))
            if (i*3+j)%4==1: B[((x//9+y//9)%2)==0]=(rgb(P[q])+h)/2
            if (i*3+j)%4==3: B[np.hypot(x%18-9,y%18-9)<3]=h
            B[(x<2)|(y<2)]=rgb(mix(P[q],'#5a4634',.18));A[i*g:i*g+g,j*g:j*g+g]*=B
    return np.clip(A,0,1)
def knit(c,c2,c3,n=264):
    "小太阳和郁金香的毛衣花纹，一格一针"
    T=['........................','2.2.2.2.2.2.2.2.2.2.2.2.','.2.2.2.2.2.2.2.2.2.2.2.2','........................','.....2........2..2..2...','..2.....2.....2222222...','....222.......2222222...','.2.22222.2.....22222....','2..22222..2......2......','.2.22222.2....2..2..2...','....222.......22.2.22...','..2.....2......22222....','.....2...........2......','........................','3...3...3...3...3...3...','.3.3.3.3.3.3.3.3.3.3.3.3','..3...3...3...3...3...3.','........................','........................','........................','2.....2.....2.....2.....','........................','........................','........................'];g=n//24
    A=cloth(c,'平',n=n);y,x=np.mgrid[:n,:n];m=np.array([[int(q) if q!='.' else 1 for q in r] for r in T])[23-y//g,x//g];A[m==2]=rgb(c2);A[m==3]=rgb(c3);return A*(1-.045*(np.abs((x%g)-g/2+((y%g)-g/2)*.5)>g*.42))[...,None]
def fabric(kind,c,OUT,w=1.5,old=None):
    hi=mix(c,'#f8f0dc',.72) if lum(c)<.62 else dk(c,.72);lo=mix(c,'#f8f0dc',.28) if lum(c)<.7 else dk(c,.88);T=lambda A:tex(A,OUT)
    if kind=='原' and old is not None and old['tex']: return (T(old['A']/255.),old['sz'],None)
    if kind=='星': return (T(starry(c,'#eef0dc' if lum(c)<.66 else '#a8865a')),.62,None)
    if kind=='拼布': return (T(patch(c)),.84,None)
    if kind=='毛衣': return (T(knit(c,hi,mix(c,'#d9a441',.75))),.56,None)
    if kind=='双格': 
        A=cloth(c,'格',mix(c,dk(c,.80),.6));y,x=np.mgrid[:256,:256];A[((x%64)<4)|((y%64)<4)]=rgb(mix(c,'#f8f0dc',.55));return (T(A),.44,None)
    if kind=='羽': return (T(feather(c,hi)),.52,None)
    if kind=='织带': return (T(cloth(c,'织带','#f0e2c4',mix(c,'#3f5a6b',.75) if lum(c)>.3 else '#d9a441')),.60,None)
    if kind=='点大': return (T(cloth(c,'点',hi)),.50,None)
    if kind=='格线深': return (T(cloth(c,'格线',dk(c,.76))),.78667,None)
    if kind=='格线浅': return (T(cloth(c,'格线',hi)),1.08,None)
    if kind=='格线': return (T(cloth(c,'格线',hi)),1.04,None)
    if kind=='宽条': return (T(cloth(c,'宽条','#f1ece0',mix(c,'#f1ece0',.45))),.56,None)
    if kind=='花' and lum(c)<.78: hi='#fbeee6'
    if kind in('格','条','细条','横','菱','花','叶','点'): return (T(cloth(c,kind,hi if kind in('条','细条','叶','花','横','菱','点') else lo)),{'格':.50,'条':.5,'细条':.5,'横':.55,'菱':.42,'花':.52,'叶':.42,'点':.36}[kind],None)
    return (T(cloth(c,kind)),.40,None)
# ---------- 床架：hx 半宽，y0 脚 y1 头，zb 褥子底，H 床头高，w 木色
def legs4(L,hx,y0,y1,z,r=.028,m='木',splay=.05,turn=None):
    for x in(-1,1):
        for y,s in((y0+.10,-1),(y1-.12,1)): L.append(leg((x*(hx-.10),y,z),(x*(hx-.10+splay),y+s*splay*.9,0),r,r*.58,m,8,turn))
def rails(L,hx,y0,y1,z0,z1,m='木',foot=True):
    for s in(-1,1): L.append(box(s*(hx-.045)-.018,s*(hx-.045)+.018,y0+.02,y1-.03,z0,z1,m,.012))
    if foot: L.append(box(-(hx-.045),hx-.045,y0+.012,y0+.048,z0,z1,m,.012))
    L.append(box(-(hx-.08),hx-.08,y0+.06,y1-.06,z1-.035,z1+.006,m,.005))
def arc(hw,z0,z1,rise,n=14,p=.9): x=np.linspace(-hw,hw,n+1);return np.vstack([np.c_[x,z1+rise*np.cos(x/hw*pi/2)**p],[(hw,z0),(0,z0),(-hw,z0)]])
def bar(hw,y,z1,rise,r,m='木',n=14,p=.9): x=np.linspace(-hw,hw,n+1);return tube(np.c_[x,np.full(n+1,y),z1+rise*np.cos(x/hw*pi/2)**p],r,m,False,6)
def fr(reg,hx,y0,y1,zb,H,w,zt):
    "回 零件, 料, 脚那头有没有板（板顶高）"
    L=[];M={'木':(w,.6,None)};yb=y1-.03
    if reg=='城':
        k=3 if hx>.6 else 2;ww=(2*hx-.02)/k
        for i in range(k): L+=[p.at((-hx+.01+ww*(i+.5),y1-.035,(zb-.06+H-.02)/2),rot('x',90)) for p in cushion(ww-.010,H-.02-zb+.06,.085,'头','头边',crown=.022,r=.07,bulge=.004,rings=(1,.95,.82,.55,.25,0),n=4,e=2,wr=0,bottom=False,pr=.004)]
        L.append(box(-hx+.02,hx-.02,y1-.035,y1,zb-.14,H-.02,'木',.012));rails(L,hx,y0,y1,zb-.12,zb-.01);legs4(L,hx,y0,y1,zb-.09);return L,M,0
    if reg=='枫':
        L+=[box(-hx+.12,hx-.12,y0+.16,y1-.08,0,.10,'深',.01),box(-hx+.03,hx-.03,y0+.065,y1,.09,zb,'木',.022)]+[box(s*(hx-.06)-.03,s*(hx-.06)+.03,y1-.055,y1-.005,zb-.02,H-.04,'木',.014) for s in(-1,1)]+[box(-hx,hx,y1-.06,y1,H-.065,H,'木',.02)]
        k=2 if hx>.6 else 1;ww=(2*hx-.12)/k
        for i in range(k):
            x=-hx+.06+ww*(i+.5);L+=[p.at((x,y1-.065,(zb+H-.05)/2+.005),rot('x',83)) for p in cushion(ww-.03,H-.07-zb,.075,'靠','线',crown=.030,r=.06,bulge=.008,n=3,e=3,pr=.004)]
            for q in(-.2,.2): c=x+q*ww/.69;L.append(tube([(c,y1-.11,H-.085),(c,y1-.075,H+.005),(c,y1-.03,H+.013),(c,y1+.003,H-.01),(c,y1,H-.09)],[.004]*5,'带',False,4).bend(lambda V,c=c:np.c_[c+(V[:,0]-c)*5,V[:,1:]]))
        return L,M,0
    if reg=='叶':
        tl=[(0,1),(.10,1.2),(.14,.8),(.18,1.05),(.55,.95),(.60,1.25),(.65,.9),(1,.75)];px=hx-.035
        for x in(-1,1):
            for y,h in((y1-.045,H-.03),(y0+.045,zt+.02)): L+=[leg((x*px,y,h),(x*px,y,0),.027,.024,'木',8,tl),knob((x*px,y,h-.005),.034,'木',(0,0,1),8,1.0)]
            L.append(box(x*px-.016,x*px+.016,y0+.06,y1-.06,zb-.09,zb+.02,'木',.01))
        L+=[board(arc(px-.015,zb+.06,H-.19,.135),y1-.058,y1-.032,'板',.008,c=(0,(zb+H)/2)),bar(px-.01,y1-.045,H-.185,.14,.019),board(arc(px-.015,zb-.09,zt-.11,.06),y0+.033,y0+.057,'板',.008,c=(0,zb-.02)),bar(px-.01,y0+.045,zt-.105,.065,.017)]
        a=np.linspace(0,pi,9);lf=np.vstack([np.c_[-np.cos(a)*.105,.042*np.sin(a)**1.2],np.c_[np.cos(a[1:-1])*.105,-.042*np.sin(a[1:-1])**1.2]]);c,s=cos(.9),sin(.9)
        for x,g in((0,1),) if hx<.6 else ((-.085,-1),(.085,1)):
            l=lf@np.array([[c,s],[-s,c]])*.78*[g,1]+[x,H-.15];L.append(board(l,y1-.072,y1-.054,'叶雕',.006));L.append(tube([(x-.052*g,y1-.073,H-.216),(x,y1-.075,H-.15),(x+.034*g,y1-.074,H-.107)],.003,'木',False,4))
        M.update(板=(w,.45,None));return L,M,zt-.045
    if reg=='沙':
        tl=[(0,1),(.08,1.25),(.14,.85),(.20,1.15),(.48,1.1),(.56,1.3),(.64,.85),(1,.7)];px=hx-.062;cy=(y0+y1)/2;py=(y1-y0)/2-.062;zr=zb-.040;h=H-.035
        for x in(-1,1):
            for y in(-1,1): L+=[leg((x*px,cy+y*py,h),(x*px,cy+y*py,0),.042,.036,'木',8,tl),knob((x*px,cy+y*py,h-.005),.044,'木',(0,0,1),8,.8)]
            L.append(tube([(x*px,cy-py,zr),(x*px,cy+py,zr)],.026,'木',False,8))
        L+=[tube([(-px,cy+y*py,zr),(px,cy+y*py,zr)],.026,'木',False,8) for y in(-1,1)]
        for x in np.linspace(-px+.08,px-.08,max(5,int(px*2/.11))): L.append(tube([(x,cy-py,zr+.036),(x,cy,zr+.026),(x,cy+py,zr+.036)],.0085,'绳',False,4))
        for y in np.linspace(-py+.08,py-.08,int(py*2/.11)):
            L.append(tube([(-px,cy+y,zr+.036),(0,cy+y,zr+.030),(px,cy+y,zr+.036)],.0085,'绳',False,4))
            for s in(-1,1): a=np.linspace(-.6,pi+.6,7);L.append(tube(np.c_[s*px+np.cos(a)*.031,np.full(7,cy+y)+np.linspace(-.012,.012,7),zr+np.sin(a)*.031],.0060,'绳',False,4))
        M['绳']=(None,1,'#dcc08e');return L,M,0
    if reg=='雪':
        px=hx-.045
        for x in(-1,1):
            for y,h in((y1-.045,H-.09),(y0+.045,zt+.12)): L+=[leg((x*px,y,h),(x*px,y,0),.042,.038,'柱',8),knob((x*px,y,h-.012),.049,'柱',(0,0,1),8,.8)]
            L.append(box(x*px-.018,x*px+.018,y0+.06,y1-.06,zb-.13,zb+.02,'木',.012))
        L+=[board(arc(px-.03,zb,H-.19,.13,p=.8),y1-.060,y1-.030,'彩板',.010,c=(0,(zb+H)/2)),bar(px-.02,y1-.045,H-.175,.13,.020,p=.8),board(arc(px-.03,zb-.13,zt+.02,.08,p=.8),y0+.030,y0+.060,'彩板',.010,c=(0,zb)),bar(px-.02,y0+.045,zt+.035,.08,.018,p=.8)]
        def fl(cx,cz,y,r): 
            O=[knob((cx+r*.62*cos(i*pi/3),y,cz+r*.62*sin(i*pi/3)),r*.42,'花',(0,-1.,0),7,.35) for i in range(6)]+[knob((cx,y-.002,cz),r*.34,'花心',(0,-1.,0),7,.6)]
            for k in(-1,1):
                a=np.linspace(0,pi,6);l=np.vstack([np.c_[-np.cos(a)*r*.62,r*.24*np.sin(a)],np.c_[np.cos(a[1:-1])*r*.62,-r*.24*np.sin(a[1:-1])]]);q=k*.6;c,s=cos(q),sin(q);O.append(board(l@np.array([[c,s],[-s,c]])+[cx+k*r*1.45,cz-r*.75],y-.007,y,'叶子',.002))
            return O
        L+=fl(0,H-.15,y1-.059,.075)+fl(0,zt+.02,y0+.031,.055);return L,M,zt+.115
    if reg=='桥':   # 长桥镇：床头是一座拱桥，桥洞是一根根圆木
        px=hx-.04
        for x in(-1,1): L+=[box(x*px-.032,x*px+.032,y1-.075,y1-.011,0,H-.13,'木',.012),knob((x*px,y1-.043,H-.135),.036,'木',(0,0,1),8,.7),box(x*px-.030,x*px+.030,y0+.020,y0+.080,0,zb-.012,'木',.012)]
        L+=[bar(px,y1-.043,H-.17,.15,.030,p=1),bar(px,y1-.043,H-.27,.15,.014,p=1),box(-px,px,y1-.060,y1-.026,zb+.02,zb+.09,'木',.01)]
        for x in np.linspace(-px,px,8 if hx>.6 else 6)[1:-1]: L.append(tube([(x,y1-.043,zb+.05),(x,y1-.043,H-.17+.15*cos(x/px*pi/2))],.013,'木',False,6))
        rails(L,hx-.0,y0+.03,y1-.02,zb-.12,zb+.0);return L,M,0
    if reg=='海':   # 海边：刷白的圆头木板，像沙滩的栅栏，中间高两边低
        k=9 if hx>.6 else 6;ww=(2*hx-.03)/k
        for i in range(k):
            x=-hx+.015+ww*(i+.5);h=H-.16*abs(x/hx)**1.6-(.018 if i%2 else 0);a=np.linspace(0,pi,7);r=ww/2-.004;O=np.vstack([np.c_[r*np.cos(a),h-r*.75+r*.75*np.sin(a)],[(-r,zb-.12),(r,zb-.12)]])+[x,0];L.append(board(O,y1-.040,y1-.018,'木',.006,c=(x,(h+zb)/2)))
        L+=[box(-hx+.01,hx-.01,y1-.020,y1,z,z+.06,'木',.008) for z in(zb+.02,H-.30)]
        rails(L,hx,y0,y1-.02,zb-.12,zb-.01);legs4(L,hx,y0,y1,zb-.09,.032,splay=.0);return L,M,0
    if reg=='晴':   # 冬天的村子：两根车圆的柱子，三道往后弯的横板
        px=hx-.035;tl=[(0,1),(.07,1.15),(.10,.8),(.14,1),(.6,1),(1,.8)]
        for x in(-1,1): L+=[leg((x*px,y1-.045,H-.04),(x*px,y1-.045,0),.026,.024,'木',8,tl),knob((x*px,y1-.045,H-.045),.032,'木',(0,0,1),8,1.1),leg((x*px,y0+.045,zb+.004),(x*px,y0+.045,0),.026,.022,'木',8)]
        for z,h in((H-.135,.085),(H-.25,.080),(H-.36,.075)):
            if z<zt: continue
            n=9;x=np.linspace(-px,px,n);O=np.vstack([np.c_[x,z+h/2+.022*np.cos(x/px*pi/2)],np.c_[x[::-1],np.full(n,z-h/2)]]);p=board(O,y1-.055,y1-.035,'木',.006,c=(0,z));p.bend(lambda V,px=px:V+np.c_[np.zeros(len(V)),.030*np.cos(np.clip(V[:,0]/px,-1,1)*pi/2),np.zeros(len(V))]);L.append(p)
        rails(L,hx+.008,y0+.03,y1-.02,zb-.11,zb+.0);return L,M,0
    if reg=='':     # 旧城区和别的镇：漆过的铁床，圆弯的床头，铜头
        px=hx-.035
        def head(y,h,lo):
            r=.10;a=np.linspace(0,pi/2,5);P=[(-px,y,0),(-px,y,h-r)]+[(-px+r-r*cos(t),y,h-r+r*sin(t)) for t in a[1:]]+[(px-r+r*sin(t),y,h-r+r*cos(t)) for t in a]+[(px,y,0)];L.append(tube(P,.017,'铁',False,6));L.append(tube([(-px,y,lo),(px,y,lo)],.011,'铁',False,6))
            for x in np.linspace(-px,px,8 if hx>.6 else 6)[1:-1]: L.append(tube([(x,y,lo),(x,y,h)],.0075,'铁',False,5));L.append(knob((x,y-.0,lo+(h-lo)*.55),.014,'铜',(0,0,1),6,1.0))
            for x in(-1,1): L.append(knob((x*px,y,h-.012-.03),.0235,'铜',(x,0,0),8,1.0))
        head(y1-.04,H-.02,zb+.10);head(y0+.04,zt+.02,zb-.05)
        for x in(-1,1): L.append(box(x*px-.012,x*px+.012,y0+.04,y1-.04,zb-.07,zb,'铁',.006))
        L.append(box(-px,px,y0+.06,y1-.06,zb-.03,zb+.004,'铁',.004));M.update(铁=(None,1,w if isinstance(w,str) and w[0]=='#' else '#47564f'),铜=(None,1,'#c9a04e'));return L,M,zt+.02
    if reg=='眠':   # 眠风：矮木架，一条一条的床板，床头一排细格
        L+=[box(-hx,hx,y,y+.07,zb-.10,zb-.03,'木',.008) for y in(y0+.0,-.035,y1-.07)]+[box(x-.055,x+.055,y0+.01,y1-.01,zb-.035,zb,'木',.006) for x in np.linspace(-hx+.06,hx-.06,7 if hx>.6 else 5)]
        for x in(-1,1): L+=[box(x*(hx-.12)-.035,x*(hx-.12)+.035,y-.035,y+.035,0,zb-.09,'木',.01) for y in(y0+.10,y1-.10)]
        L+=[box(-hx+.02,hx-.02,y1-.05,y1-.005,z,z+.045,'木',.01) for z in(H-.045,zt+.02)]+[box(x*(hx-.045)-.022,x*(hx-.045)+.022,y1-.048,y1-.008,zb-.03,H-.02,'木',.008) for x in(-1,1)]
        L+=[box(x-.007,x+.007,y1-.034,y1-.020,zt+.05,H-.03,'木',.003) for x in np.linspace(-hx+.10,hx-.10,15 if hx>.6 else 10)];return L,M,0
    if reg=='鹤':   # 白鹤城：床头两片翅膀合在一起
        L+=[box(-hx+.10,hx-.10,y0+.14,y1-.06,0,.07,'木',.01),box(-hx,hx,y0,y1,.065,zb,'木',.03)];n=10;t=np.linspace(0,1,n)
        for g in(-1,1):
            O=np.vstack([np.c_[.012+t*(hx-.02),H-.30*t**1.8-.05*(1-t)**3],[(hx-.008,zb-.01),(.012,zb-.01)]])*[g,1];L.append(board(O,y1-.055,y1-.012,'木',.014,c=(g*hx*.42,(zb+H)/2-.02)))
            for q,f in((.62,.80),(.40,.86)): u=np.linspace(.08,1,8);L.append(tube(np.c_[g*(.012+u*(hx-.06)),np.full(8,y1-.057),zt+.02+(H-zt-.06)*q*(1-.55*u**1.8)+.03],.006,'羽线',False,4))
        return L,M,0
    if reg=='樱':   # 樱花小镇：浅木，圆角，床头刻五瓣花
        O=rrect(2*hx-.02,H-zb+.06,.11,5,3);L.append(board(O+[0,(H+zb-.06)/2],y1-.045,y1-.012,'木',.010))
        for cx,r in(((-.0,.062),) if hx<.6 else((-.34,.062),(.34,.062))): L+=[knob((cx+r*.6*cos(i*2*pi/5+.3),y1-.045,H-.11+r*.6*sin(i*2*pi/5+.3)),r*.46,'花',(0,-1.,0),7,.30) for i in range(5)]+[knob((cx,y1-.047,H-.11),r*.28,'花心',(0,-1.,0),7,.6)]
        rails(L,hx,y0,y1,zb-.12,zb-.01);legs4(L,hx,y0,y1,zb-.09,.032,splay=.03);return L,M,0
    if reg=='湾':   # 千层湾：一层一层的木台像梯田，藤编的圆床头
        L+=[box(-hx,hx,y0,y1,0,zb*.45,'木',.03),box(-hx+.05,hx-.05,y0+.05,y1-.005,zb*.45-.01,zb,'木',.03)];px=hx-.05;x=np.linspace(-px,px,15)
        L+=[bar(px,y1-.035,zt+.02,H-zt-.045,.021,'藤',14,.62),bar(px-.05,y1-.035,zt+.0,H-zt-.09,.009,'藤',14,.62)]+[tube([(s*px,y1-.035,zb-.02),(s*px,y1-.035,zt+.03)],.021,'藤',False,6) for s in(-1,1)]
        O=np.vstack([np.c_[x[1:-1]*.95,zt+.0+(H-zt-.085)*np.cos(x[1:-1]/px*pi/2)**.62],[(px*.9,zb+.01),(-px*.9,zb+.01)]]);L.append(board(O,y1-.041,y1-.029,'藤编',.003,c=(0,zt+.04)));return L,M,0
def reuv(p,c):
    "磨圆的木块沿用旧的木纹方向：每个朝向照旧面量一次"
    def side(V,F): n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);a=np.abs(n).argmax(1);return a*2+(n[np.arange(len(n)),a]>0)
    so=side(c['V'],c['F']);M={}
    for q in range(6):
        I=np.unique(c['F'][so==q])
        if len(I)>=3: M[q]=np.linalg.lstsq(np.c_[c['V'][I],np.ones(len(I))],c['U'][I],rcond=None)[0]
    V=p.V[p.F].reshape(-1,3);sn=np.repeat(side(p.V,p.F),3);U=np.zeros((len(V),2))
    for q in range(6):
        k=sn==q
        if k.any(): U[k]=np.c_[V[k],np.ones(k.sum())]@M.get(q,next(iter(M.values())))
    p.V,p.U,p.F=V,U,np.arange(len(V)).reshape(-1,3)
# ---------- 一张床上的东西
def unit(ms,bl,st,pi_,strips): pass
zb0_=lambda u:u['zb']<u.get('底',-9)+.01     # 直接放在地上的褥子
def dress(u,S,OUT,pre,hard,lim,foot,cols,enc=False):
    "u：hw 半宽 y0 y1 zb zt（都是头朝 +y）；S 布；lim (半宽, 脚)；foot 脚板顶高 0 没有；cols 被、枕…的颜色"
    g0=S.get('厚',.027)+S.get('鼓',.009)+.014
    if not enc: u['hw']-=min(.055,max(0,g0-(lim[0]-u['hw'])));u['y0']+=min(.055,max(0,g0-(u['y0']-lim[1]))) if not foot else 0
    if zb0_(u): u['zb']+=.006;u['y1']-=.02
    L=[];M={};hw,y0,y1,zb,zt=u['hw'],u['y0'],u['y1'],u['zb'],u['zt'];c=cols['被'];F=lambda k,c,**o:fabric(k,c,OUT,old=cols.get('旧'))
    h=zt-zb;l=y1-y0;cy=(y0+y1)/2;n=lambda s:pre+s
    L+=[p.at((0,cy,zb)) for p in cushion(2*hw,l,h-.010,n('褥'),n('褥边'),crown=.010,r=min(.09,hw*.25),bulge=.010 if h>.08 else .006,rings=(1,.97,.85,.45,0),n=4,e=4,wr=0,pr=.005)]
    M[n('褥')]=F('平',mix(CREAM,c,.03));M[n('褥边')]=(None,1,mix('#cfc6b4',c,.18))
    fz=u.get('底',-9);gz=u.get('地',.06);flo=lambda R:np.concatenate([R[:,:,:2],(lambda z:np.maximum(np.where(z<gz,gz-.25*(gz-z),z),fz+.017))(R[:,:,2:])],2)
    if fz>-5: hard=hard+[block(2*hw+.9,l+.9,fz-.08,fz+.002,.02,c=(0,cy))]
    H=hard+[block(2*hw,l,zb-.02,zt+.003,min(.09,hw*.25),c=(0,cy))];yb=u['yb'];t=S.get('厚',.027);lw,lf=lim
    hang=0 if enc else min(S.get('垂',.24),max(.05,zt-u.get('地',.06)));W=2*hw+2*hang-.02 if not enc else 2*min(hw+.0,lw-.045);ef=.0 if enc else .05
    if foot: y_f=y0+.045;fl=y0-.004
    else: y_f=y0-(hang*.9 if not enc else 0);fl=lf+t+.010+S.get('鼓',.009)
    if enc: fl=y0+.004
    if u.get('柱',-9)>y0-.05: y_f=max(y_f,u['柱']+.02)
    Lq=S.get('绗');ln=yb-y_f
    if Lq: W=max(2,round(W/Lq))*Lq;ln=max(2,round(ln/Lq))*Lq
    gx=.0445 if hw>.55 else .040;nx,ny=int(round(W/gx))+1,int(round(ln/gx))+1
    if Lq: k=6 if Lq<.24 else 7;nx,ny=int(round(W/Lq))*k+1,int(round(ln/Lq))*k+1
    nx,ny=min(nx,46),min(ny,42)
    R,P=drape(W,ln,nx,ny,(yb+yb-ln)/2,zt+.05,H,seed=u.get('seed',2),**CL);R=inside(flo(smooth(R)),max(lw-t-.012-(S.get('鼓',.009)),hw*.9),fl)
    a,b=W/2,ln/2
    if Lq: g=S.get('鼓',.018);puff=lambda x,y:g*np.abs(np.sin(pi*(x+a)/Lq)*np.sin(pi*(y+b)/Lq))**.5
    elif t>.019: qx,qy=W/max(3,round(W/.31)),ln/max(3,round(ln/.31));puff=lambda x,y:.009*np.abs(np.sin(pi*(x+a)/qx)*np.sin(pi*(y+b)/qy))**.5
    else: puff=None
    ab=S['被'][0];M[n('被')]=F(ab,c);uv=(a,b) if Lq else (0,0)
    if Lq and ab.startswith('格线'): M[n('被')]=(M[n('被')][0],4*Lq,None)
    Q=quilt(R,P,n('被'),t,puff,under=.02,uv=uv);L.append(Q)
    if enc:      # 贴着褥子，不浮
        ps=[];f_=lambda x:[f_(q) if isinstance(q,(list,tuple)) else ps.append(q) for q in x];f_([Q]);V_=np.vstack([p.V for p in ps]);k_=(np.abs(V_[:,0])<hw-.05)&(V_[:,1]>y0+.1)&(V_[:,1]<yb-.05);e_=V_[k_,2].min()-zt-.006
        if e_>0:
            for p in ps: p.V[:,2]-=e_
            R[:,:,2]-=e_
    acc=cols.get('配',mix(c,'#d9a441',.5))
    if S.get('流苏') and not enc:
        M[n('流苏')]=(None,1,'#f0e2c4');z=R[:,:,2].min()
        if z>u.get('地',.06)+.005 or 1:
            if not foot and S['被'][0]=='织带' and u.get('脚苏'): L+=fringe(R[0]+[0,-.006,.004],n('流苏'),.04,int(W/.034),.0052,out=(0,-.06,0))
            else: L+=fringe(R[:,0]+[-.004,0,0],n('流苏'),.045,int(ln/.032),.0052)+fringe(R[:,-1]+[.004,0,0],n('流苏'),.045,int(ln/.032),.0052)
    if S.get('翻') and enc:
        k=S['翻'];M[n('翻')]=F(k if k in('平','绒') else '平',CREAM);ps=[]
        def wk(x):
            for p in x: wk(p) if isinstance(p,(list,tuple)) else ps.append(p)
        wk([Q]);lim_v=b-(Lq if Lq else .17);new=[]
        for p in ps:
            f=p.U[p.F][:,:,1].mean(1)+(0 if Lq is None else -b)>lim_v if 0 else (R[:,:,1].max()-p.V[p.F][:,:,1].mean(1))<(Lq or .17);f2=f;new.append(Part(p.V,p.F[f2],p.U,n('翻')));p.F=p.F[~f2]
        L+=[clean(q) for q in new if len(q.F)]
    elif S.get('翻'):
        k=S['翻'];M[n('翻')]=F(k,CREAM) if k in('平','绒') else (tex(cloth(CREAM,k,mix(c,CREAM,.35)),OUT),.5,None);w2=W-.03;R2,P2=drape(w2,.30,nx,8,yb-.115,zt+.06+t,H+[hardof(R+nrm(R)*(t+.008))],seed=5,**CL);R2=above(inside(smooth(R2),max(lw-.020,hw*.9)),Q);L.append(quilt(R2,P2,n('翻'),.014,under=.02))
    if S.get('尾') and not enc and ln>1.0:
        k=S['尾'];M[n('尾')]=F(k,acc) if k!='花' else (tex(cloth('#f0dcae','花',acc),OUT),.26,None);yc=(y0+.33) if foot else (y0+.36);R3,P3=drape(W-.06,.46,nx,12,yc,zt+.07+t,H+[hardof(R+nrm(R)*(t+.010))],seed=8,skew=3,**CL);R3=above(inside(smooth(R3,2),max(lw-.016,hw*.9),fl if foot else None),Q);L.append(quilt(R3,P3,n('尾'),.013,under=.02))
    for i,p in enumerate(u['枕']):
        w,d,hh=p['w'],p['d'],p['h'];cc=p['col'];pk=S.get('枕','平');q=n('枕%d'%i)
        if lum(cc)>.80 and pk not in('平','绒'): M[q]=(tex(cloth(cc,pk,mix(c,cc,.45)),OUT),.45 if pk!='花' else .40,None)
        else: M[q]=F(pk if pk!='绒' else '绒',cc)
        M[q+'边']=(None,1,mix(c,cc,.35) if lum(cc)>.8 else dk(cc,.78));L+=[z.at((p['x'],p['y'],zt+.004),rot('x',p.get('翘',9)),rot('z',(-3,4,2)[i%3])) for z in lump(w,d,hh,q,q+'边',seed=3+i,dent=.016)]
    if S.get('小枕') and len(u['枕'])>1: M[n('小')]=F('平',acc);L+=[z.at((.02,u['枕'][0]['y']-.155,zt+.150),rot('x',-38)) for z in pillow(.40,.30,.15,n('小'),n('被'),seed=9)]
    return L,M
ACC={'城':'#d9a441','':'#cdb58a','叶':'#dd8a66','晴':'#c9b28a'}
RE={'双人床':['','湾','城','晴','桥','海','眠','叶'],'单人床':['','湾','城','晴','桥','海','眠','叶'],'短床':['','海','晴','叶','鹤','樱','枫','湾'],'绳床':['沙'],'小绳床':['沙'],'窄绳床':['沙'],'屋顶床':['沙'],'矮床':['枫'],'单人矮床':['枫'],'矮双人床':['鹤'],'矮单人床':['鹤'],'浅木双人床':['樱'],'浅木单人床':['樱'],'木床':['雪'],'单人木床':['雪']}
def main(name):
    k,v,reg=split(name);S=sty(reg,k);C=parts(OLD+name+'.glb');M={};L=[]
    if k=='单人竹床':
        C=parts(OLD+f'竹床_{v}@眠.glb')
        for c in C:
            for a in('V',): c[a]=c[a]*[2/3,1,1]
            c['lo'],c['hi']=c['V'].min(0),c['V'].max(0)
        q=[c for c in C if c['cloth'] and c['n']==12 and .2<c['d_'][0]<.5 and c['d_'][1]<.5] if 0 else [c for c in C if c['cloth'] and c['n']==12 and np.ptp(c['V'][:,0])<.35 and np.ptp(c['V'][:,1])<.5]
        for c in q:
            m=c['V'][:,0].mean()
            if m>0: C=[z for z in C if z is not c]
            else: c['V'][:,0]=(c['V'][:,0]-m)*1.5;c['lo'],c['hi']=c['V'].min(0),c['V'].max(0)
    R,T=roles(C);al=np.vstack([c['V'] for c in C]);LO,HI=al.min(0),al.max(0)
    T=[c for c in T if not(c['d'][2]<.018 and c['d'][0]*c['d'][1]<.4) and c['d'][2]>.004 and not(c['d'][2]<.05 and c['hi'][2]<LO[2]+.055)];thin=[c for c in C if c not in T and c not in R['别']] if 0 else []
    for c in C:
        if not c['tex'] and c['n']==12 and c['d'][2]<.09 and c['d'][0]*c['d'][1]>.4 and lum(c['col'])<.8 and any(abs(c['lo'][2]-t['hi'][2])<.03 and t['cloth'] and t['d'][0]*t['d'][1]>.6 for t in T): T.append(c)
    if name.startswith('上下铺') and reg=='鹿':     # 梯子的踏棍原来两头悬空：接到床柱上；护栏加一根立柱
        for c in C:
            if c['n']==28 and c['d'][0]<.5 and c['d'][1]<.06 and c['lo'][1]<-.9: c['V'][:,0]=(c['V'][:,0]+.05)*2.2;c['lo'],c['hi']=c['V'].min(0),c['V'].max(0);c['d']=c['hi']-c['lo'];c['V'][:,1]+=.05
        M['旧柱']=('tex',);w0=[c for c in C if c['n']==28][0];M['旧柱']=(tex(w0['A']/255.,OUT) if w0['tex'] else None,w0['sz'],None if w0['tex'] else w0['col'])
        for z0,z1 in((.31,.60),(1.15,1.44)): L.append(leg((-.425,.385,z1),(-.425,.385,z0),.021,.021,'旧柱',7))
    for c in C:
        d=c['d']
        if not any(c is t for t in T) and not c['tex'] and c['n'] in(12,236,324,224,320) and .30<max(d[:2])<.80 and .20<min(d[:2])<.56 and .06<d[2]<.25: T.append(c)
    R['别']=[c for c in C if not any(c is t for t in T)]
    # 两块拼一件的（樱花的圆角块）合起来
    U=[]
    for c in T:
        for d in U:
            if c['i']==d['i'] and abs(c['lo'][2]-d['lo'][2])<.01 and abs(c['hi'][2]-d['hi'][2])<.01 and (c['lo'][:2]<d['hi'][:2]).all() and (c['hi'][:2]>d['lo'][:2]).all() and {c['n'],d['n']}=={12,236}: d['lo']=np.minimum(d['lo'],c['lo']);d['hi']=np.maximum(d['hi'],c['hi']);break
        else: U.append(dict(c,lo=c['lo'].copy(),hi=c['hi'].copy()))
    T=U
    for c in T: c['d']=c['hi']-c['lo']
    ar=lambda c:c['d'][0]*c['d'][1];mx=max(ar(c) for c in T);mats=[c for c in T if ar(c)>.55*mx and c['d'][2]>.05 and not any(o is not c and ar(o)>.55*mx and o['d'][2]>.05 and o['lo'][2]<c['lo'][2]-.01 and o['lo'][2]>c['lo'][2]-.45 and (o['lo'][:2]<(c['lo']+c['hi'])[:2]/2).all() and (o['hi'][:2]>(c['lo']+c['hi'])[:2]/2).all() for o in T)]
    enc0=k in('箱床','双层箱床','卧铺','帘子箱床','舱床','婴儿床','小床' if reg=='云' else '-','上下铺');rebuild=reg in RE.get(k,[])
    for im_,m in enumerate(mats):
        ch=[c for c in T if c is not m and (c['lo'][:2]>m['lo'][:2]-.15).all() and (c['hi'][:2]<m['hi'][:2]+.15).all() and m['lo'][2]<=c['lo'][2]<m['hi'][2]+.15]
        ax=0 if m['d'][0]>m['d'][1] else 1;ctr=(m['lo']+m['hi'])/2
        bl=max([c for c in ch if ar(c)>.28*ar(m)],key=ar,default=None);st=[c for c in ch if c is not bl and min(c['d'][:2])<.30 and max(c['d'][:2])>.85*m['d'][1-ax]];pw=[c for c in ch if c is not bl and not any(c is s for s in st) and ar(c)<.3*ar(m) and c['d'][2]>.05]
        for c in list(R['别']):
            if (not c['tex'] or c['cloth'] or lum(c['col'])>.78) and c['n']==12 and c['d'][1-ax]>.8*m['d'][1-ax] and c['d'][ax]<.36 and c['lo'][2]>m['lo'][2]+.02 and c['hi'][2]<m['hi'][2]+.2 and abs((c['lo']+c['hi'])[1-ax]/2-(m['lo']+m['hi'])[1-ax]/2)<.08 and bl is not None: st.append(c);R['别']=[z for z in R['别'] if z is not c]
            elif c['d'][2]<.012 and c['n']<=12 and m['hi'][2]-.01<c['lo'][2]<m['hi'][2]+.22 and (c['lo'][:2]>m['lo'][:2]).all() and (c['hi'][:2]<m['hi'][:2]).all() and (bl is not None): R['别']=[z for z in R['别'] if z is not c]
        if bl is None and not pw: R['别'].append(m);continue
        hd=np.sign(np.mean([(c['lo']+c['hi'])[ax]/2 for c in pw])-ctr[ax]) if pw else -np.sign((bl['lo']+bl['hi'])[ax]/2-ctr[ax])
        if reg=='沙': hd=1
        # 转成头朝 +y：local -> world
        A=np.eye(3) if ax==1 else np.array([[0,-1,0],[1,0,0],[0,0,1.]])      # world x -> local y
        if hd<0: A=np.diag([-1,-1,1.])@A
        to=lambda P:(np.asarray(P)-[ctr[0],ctr[1],0])@A.T;bb=lambda c:(lambda q:(q.min(0),q.max(0)))(to(np.array([c['lo'],c['hi']])))
        ml,mh=bb(m);ol,oh=(lambda q:(q.min(0),q.max(0)))(to(np.array([LO,np.max([c['hi'] for c in C if c['hi'][2]-c['lo'][2]<.9 or c['hi'][2]<m['hi'][2]+.8] or [HI],0)])));zb,zt=m['lo'][2],m['hi'][2];cen=(ol+oh)/2
        u=dict(底=LO[2],hw=mh[0],y0=ml[1],y1=mh[1],zb=zb,zt=zt,枕=[]);side=any(o is not m and abs(o['lo'][2]-m['lo'][2])<.1 for o in mats);hx=min(mh[0]-.012,oh[0]) if side else min(mh[0]+.12,oh[0]) if len(mats)>1 else oh[0];lim=(hx-.002,ol[1]);foot=0;fl=LO[2]
        u['yb']=bb(bl)[1][1]+.03 if bl is not None else 0
        if st: u['yb']=max([u['yb']]+[bb(s)[1][1] for s in st])
        for p in sorted(pw,key=lambda c:bb(c)[0][0]):
            a,b=bb(p);w=b[0]-a[0];d=b[1]-a[1]
            if w<.9 and d<.6: u['枕'].append(dict(x=(a[0]+b[0])/2,y=(a[1]+b[1])/2 if reg!='沙' else abs(a[1]+b[1])/2,w=w*1.06 if w>.3 else w,d=max(d,.30 if w>.3 else d),h=min(.155,max(.10,(b[2]-a[2])*1.35)),col=p['col'] if not p['strip'] else '#efe7d6',r=p.get('圆')))
        if u['枕']: u['yb']=min(u['yb'],min(p['y']-p['d']/2 for p in u['枕'])+(.03 if reg!='沙' else -.14))
        bcol=bl['col'] if bl is not None else '#8ea4b5'
        if bl is not None and bl['strip']:
            X=bl['A'].reshape(-1,3);sv=X.max(1)-X.min(1);bcol='#%02x%02x%02x'%tuple(int(q) for q in np.median(X[sv>=np.quantile(sv,.6)],0))
        nc=[c['col'] for c in [bl]+st if c is not None]
        def hang(c):
            a,b=bb(c)
            if c['i'] in [q['i'] for q in [bl]+st if q is not None] and min(b-a)<.08: return True
            if bl is not None and b[2]-a[2]<.03 and a[2]>bb(bl)[1][2]-.05 and b[2]<bb(bl)[1][2]+.03 and abs((a+b)/2)[0]<mh[0] and ml[1]<(a+b)[1]/2<bb(bl)[1][1]+.05: return True
            if c['cloth'] and min((b-a)[:2])<.02 and b[2]<zt+.04 and a[2]>zb-.32 and abs(a[0])<mh[0]+.12 and abs(b[0])<mh[0]+.12: return True
            return not(c['tex'] and not c['cloth']) and min(b-a)<.06 and any(abs(rgb(c['col'])-rgb(q)).max()<.05 for q in nc) and a[2]>zb-.30 and b[2]<zt+.15 and (a[:2]>ml[:2]-.12).all() and (b[:2]<mh[:2]+.12).all()
        if nc: R['别']=[c for c in R['别'] if not hang(c)]
        if k=='病床' and lum(bcol)>.8: bcol={'A':'#a9cfc6','B':'#b5c9e0','C':'#e6c9a8'}[v]
        hard=[];enc=enc0
        if rebuild and im_==0:
            old=[c for c in R['别'] if c['tex']];wc='#a9835a'
            if old: b=max(old,key=lambda c:np.prod(c['d']+.01));wc='#%02x%02x%02x'%tuple(int(q) for q in b['A'].reshape(-1,3).mean(0))
            if reg=='雪': P0=[c for c in old if c['col']]
            hxx=(HI[0]-LO[0])/2;Hh=HI[2]-.0;y0_,y1_=ol[1],oh[1]
            if reg=='海': wc=mix(wc,'#f4efe2',.55)
            if reg=='': wc={'A':'#3f5650','B':'#5a3f3a','C':'#465468'}.get(v,'#3f5650')
            wt=wc if reg=='' else tex(wood(wc),OUT);zt0=zt;
            if reg=='沙': zb=zb+.035;zt=max(zt+.005,zb+.07);u.update(zb=zb,zt=zt,枕=[dict(p,y=abs(p['y']),x=p['x'] if len(u['枕'])>1 else 0) for p in u['枕']])
            u.update(hw=hxx-.072,y0=y0_+(.085 if reg in('叶','雪','') else .07),y1=y1_-.085)
            f,mm,foot=fr(reg,hxx,y0_,y1_,zb,Hh,wt,zt);mm={a:b for a,b in mm.items()}
            if reg=='': mm.pop('木')
            if reg=='城': mm.update(头=(tex(cloth(mix('#d9cbb2',bcol,.10),'人字'),OUT),.4,None),头边=(None,1,'#c3b292'))
            if reg=='枫': mm.update(深=(tex(wood(dk(wc,.7)),OUT),.6,None),靠=(tex(cloth(mix('#d9a25a',bcol,.12),'菱',dk(bcol,.85)),OUT),.45,None),线=(None,1,dk(bcol,.85)),带=(None,1,dk(bcol,.85)))
            if reg=='叶': mm.update(叶雕=(tex(wood('#8fae74'),OUT),.3,None))
            if reg=='雪':
                p=[c for c in old if c['d'][1]<.08 and c['d'][0]>.4 and abs(rgb(c['col'])-rgb(wc)).sum()>.12];pc='#%02x%02x%02x'%tuple(int(q) for q in p[0]['A'].reshape(-1,3).mean(0)) if p else '#5a748d'
                mm.update(柱=(wt,.3,None),彩板=(tex(wood(pc),OUT),.45,None),花=(None,1,'#e9b64d' if lum(pc)<.62 else '#c9654a'),花心=(None,1,'#b8573f' if lum(pc)<.62 else '#e9b64d'),叶子=(None,1,'#9dbb86'))
            if reg=='鹤': mm.update(羽线=(None,1,mix(wc,'#f4efe2',.55)))
            if reg=='樱': mm.update(花=(None,1,'#eab4bd'),花心=(None,1,'#e6c06a'))
            if reg=='湾': mm.update(藤=(tex(wood('#cfa768'),OUT),.3,None),藤编=(tex(cloth('#d9b679','格','#c49a58'),OUT),.10,None))
            FL=[];[FL.extend(q if isinstance(q,list) else [q]) for q in f];M.update(mm);R['别']=[]
            if reg=='枫': u.update(y0=y0_+.10,y1=y1_-.10);u['脚苏']=1;lim=(hxx,y0_+.006)
            if reg in('樱','桥','海','晴','叶'): u['地']={'桥':zb+.006,'晴':zb+.006,'叶':zb-.10}.get(reg,zb-.06)
            if reg=='沙': hard0=[block(2*(hxx-.026),y1_-y0_-.10,zb-.10,zb-.004,.02)];u.update(hw=hxx-.085,y0=y0_+.09,y1=y1_-.09,柱=y0_+.095,地=.22)
            if reg=='湾': u.update(hw=hxx-.09,y0=y0_+.09)
            if reg in('鹤',): u.update(hw=hxx-.05,y0=y0_+.05)
            if reg in('湾','鹤','眠'): u['地']=zb+.012
            if reg=='枫': u['地']=.12
            [q.bend(lambda V:V) for q in FL];L+=[('w',q) for q in FL]
            hard=[(p.V[np.unique(p.F)],np.unique(p.F,return_inverse=True)[1].reshape(-1,3)) for p in FL if p.m in('木','板','彩板','铁') and len(p.F)>20 and np.ptp(p.V[:,2])<.20 and p.V[:,2].max()<zt+.06]
            hard=[block(2*hxx-.05,y1_-y0_-.05,zb-.12,zb+.004,.02)]+([block(2*hxx,.05,.05,foot,.01,c=(0,y0_+.045))] if foot else [])
            if reg=='沙': hard+=hard0
            lim=(hxx,y0_+.003) if reg!='枫' else lim
        elif not enc:
            # 旧架子照用：看脚那头有没有板、旁边的横木
            for c in R['别']:
                a,b=bb(c)
                if b[2]<zb-.25 or a[2]>zt+.5 or (c['d']<.004).any(): continue
                if b[1]<ml[1]+.06 and b[2]>zt-.03 and b[0]-a[0]>1.0*mh[0]: foot=max(foot,b[2])
                if b[1]<ml[1]+.16 and a[1]<ml[1]+.06 and max((b-a)[:2])<.2 and b[2]>zt-.035: u['柱']=max(u.get('柱',-9),b[1]);continue
                if c['n']<200 and a[2]<zt+.03 and b[2]<zt+.25: hard.append(block(b[0]-a[0]+.002,b[1]-a[1]+.002,a[2],b[2],.004,1,c=((a[0]+b[0])/2,(a[1]+b[1])/2)))
            for c in R['别']:
                a,b=bb(c)
                if b[1]-a[1]>.8 and max(abs(a[0]),abs(b[0]))>hx-.05 and zb-.15<b[2]<zt-.03: u['地']=max(u.get('地',.06),b[2]+.008)
            if k in('竹床','单人竹床','竹床和蚊帐','小竹床','绳床','小绳床','窄绳床','屋顶床','诊床','诊疗竹床','检查床','揉肩床'): foot=0
            if k in('地铺','单人地铺','被褥一张','被褥两张'): u['地']=LO[2]+.03;lim=(hx,ol[1])
            if k in('孩子小铺','棉被单铺','棉被大铺'): u['地']=.10
            if reg=='沙': u['地']=.22
        cols=dict(被=bcol,配=ACC.get(reg,mix(bcol,'#d9a441',.5)),旧=bl)
        if k in('诊床','诊疗竹床','检查床','揉肩床','行军床'): S=dict(被=('细条',),厚=.012,枕='平',垂=.10)
        if k=='病床': S=dict(被=('人字',),厚=.018,翻='平',枕='平',垂=.18)
        if k in('婴儿床','午睡小床'): S=dict(被=('点',),厚=.016,翻='平',枕='平',垂=.06)
        if k in('短床','孩子小铺','小床'): S.pop('小枕',None)
        if reg=='沙': S.pop('翻',None)
        if k in('地铺','单人地铺'): S=dict(被=('宽条',),厚=.040,绗=.34,鼓=.018,翻='平',枕='细条',垂=.12)
        if bl is None: 
            q=[p.at((0,(u['y0']+u['y1'])/2,zb)) for p in cushion(2*u['hw'],u['y1']-u['y0'],zt-zb,f'{im_}褥',f'{im_}边',crown=.01,r=.07,bulge=.01,rings=(1,.9,.5,0),n=4,e=4,wr=0)];mm={f'{im_}褥':fabric('平',m['col'],OUT),f'{im_}边':(None,1,dk(m['col'],.85))}
            for i,p in enumerate(u['枕']): mm[f'{im_}枕{i}']=fabric('平',p['col'],OUT);q+=[z.at((p['x'],p['y'],zt+.006)) for z in lump(p['w'],p['d'],p['h'],f'{im_}枕{i}',seed=i)]
            l=q
        else: l,mm=dress(u,S,OUT,str(im_),hard,lim,foot,cols,enc)
        M.update(mm);B=np.linalg.inv(A.T);fl=[]
        def walk(x):
            for p in x: walk(p) if isinstance(p,(list,tuple)) else fl.append(p)
        walk(l)
        for p in fl: p.bend(lambda V:V@B+[ctr[0],ctr[1],0])
        if np.linalg.det(B)<0: 
            for p in fl:p.F=p.F[:,::-1]
        L+=fl
        if rebuild and im_==0:
            X=[q for q in L if isinstance(q,tuple)];L=[q for q in L if not isinstance(q,tuple)]
            for _,p in X: p.bend(lambda V:V@B+[ctr[0]*0+(LO[0]+HI[0])/2*0+ctr[0],ctr[1],0]);L.append(p)
    W=[c for c in R['别'] if k in('孩子小铺','小床') and np.ptp(c['d'])<.03 and .07<c['d'][0]<.22 and lum(c['col'])>.7]
    if W:
        n0=len(L);R['别']=[c for c in R['别'] if not any(c is w for w in W)];lo=min(W,key=lambda c:c['lo'][2]);o=(lo['lo']+lo['hi'])/2;r0=.075;o=np.array([o[0],o[1],lo['lo'][2]+r0]);M.update(兔=(tex(cloth('#f4efe6','绒'),OUT),.3,None),兔里=(None,1,'#eab9b4'),兔眼=(None,1,'#4a3a34'),兔巾=(None,1,'#d98a52'))
        q=lambda d,r,m='兔',ax=(0,0,1),sq=1.: L.extend(knob(tuple(o+np.array(d)),r,m,x,10 if r>.03 else 6,sq) for x in((0,0,1.),(0,0,-1.)));q((0,0,0),.072,sq=.95);q((0,-.012,.108),.058,sq=.92)
        for s in(-1,1): L.append(tube([o+[s*.024,0,.150],o+[s*.034,.004,.195],o+[s*.048,-.006,.235]],[.016,.019,.010],'兔',False,6));L.append(tube([o+[s*.025,-.014,.158],o+[s*.034,-.013,.195],o+[s*.045,-.016,.222]],[.006,.008,.004],'兔里',False,4));q((s*.045,-.055,-.045),.028);q((s*.064,-.020,.020),.022);q((s*.022,-.064,.118),.0065,'兔眼')
        q((0,-.070,.100),.007,'兔里');i0=len(L)*0;L.append(tube([o+[.050*cos(a),-.006+.050*sin(a),.062] for a in np.linspace(0,2*pi,10)[:-1]],.011,'兔巾',True,5))
        for p in L[n0:]: p.bend(lambda V:(V-[*o[:2],o[2]-r0])*.82+[*o[:2],o[2]-r0])
    # 没动到的软件（小东西）照搬
    for j,c in enumerate(R['别']):
        key=(tex(c['A']/255.,OUT) if c['tex'] else None,c['sz'] if c['tex'] else 1,None if c['tex'] else c['col']);mn=next((a for a,b in M.items() if b==key),None)
        if mn is None: mn='旧%d'%j;M[mn]=key
        if c['n']==12 and c['tex'] and sorted(c['d'])[1]>.05 and min(c['d'])>.012:
            p=box(*np.c_[c['lo'],c['hi']].ravel(),mn,min(.014,.25*min(c['d'])))
            reuv(p,c)
        else: p=None
        if p is None: p=Part(c['V'],c['F'],c['U'],mn);p.N=c['N']
        L.append(p)
    if W:       # 兔子坐到被面上
        ps=[];f_=lambda x:[f_(q) if isinstance(q,(list,tuple)) else ps.append(q) for q in x];f_(L);tu=[p for p in ps if p.m.startswith('兔')];V_=np.vstack([p.V for p in ps if not p.m.startswith('兔') and not p.m.startswith('旧')]);c_=np.vstack([p.V for p in tu]);m_=(c_.min(0)+c_.max(0))/2
        q_=V_[np.hypot(V_[:,0]-m_[0],V_[:,1]-m_[1]+.02)<.075,2];e_=c_[:,2].min()-(np.quantile(q_,.9)-.008) if len(q_) else 0
        for p in tu: p.V=p.V-[0,0,e_]
    if k=='竹床和蚊帐':     # 蚊帐的四根杆接到床板
        for p in L:
            if isinstance(p,Part) and np.ptp(p.V[:,2])>1.3 and np.ptp(p.V[:,0])<.9 and p.V[:,2].min()<.6: p.V=p.V.copy();i_=p.V[:,2]<p.V[:,2].min()+.06;p.V[i_,2]-=.06
    t,lo,hi=save(f'{OUT}/{name}.glb',name,L,M);return f'{name} {t} 左右 {lo[0]:.2f} {hi[0]:.2f}（旧 {LO[0]:.2f} {HI[0]:.2f}）前后 {lo[1]:.2f} {hi[1]:.2f}（{LO[1]:.2f} {HI[1]:.2f}）高 {hi[2]:.2f}（{HI[2]:.2f}）底 {lo[2]:.3f}（{LO[2]:.3f}）'
if __name__=='__main__':
    OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True);OLD=os.environ.get('OLD','.').rstrip('/')+'/';Y.OUT=OUT
    for n in sys.argv[2:]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        try: print(main(n),flush=True)
        except Exception as e: print('坏了',n,repr(e)[:160],traceback.format_exc().strip().split('\n')[-3][:150],flush=True)
