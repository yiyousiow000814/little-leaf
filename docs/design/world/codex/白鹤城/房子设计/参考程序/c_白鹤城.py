# 白鹤城：长翅膀的人从天上回家，门开在高处
import math,random,sys,feng,he,anime,shu,oas,cun
import numpy as np
from shapely.geometry import Point,LineString
import tk,streets;tk.DEDUP=True;streets.PAT['pale']=('#d6d5d0',['#dedcd7','#d2d1cc','#e6e4df','#c9c8c4'],'slab')
TITLE='白鹤城';OUT='新_白鹤城'
V_=sys.argv[2] if len(sys.argv)>2 else '';MOAT={}
P=dict(org=(25770,11990),land='#b9c08e',trees=['pine','pine','round'],wood=.1,sea=True,noclouds=True,watc='#8cc3cc',horizon='#b4bd92',lowhor=True,rc={'人行道石板':'#dedcd4','平石收边':'#d2cfc6','巷子':'#d0ccc0','石砖':'#d8d5cb','柏油（大街）':'#b9b9b8','柏油（公路）':'#a5a7a8'},pc=dict(jgarden='#b4c088',garden='#b0bf82',court='#dedacd',walk='#dcd8cb',gravelc='#e2dfd5',moat='#8cc3cc'),
pave=[(k,'pale',(0,1),None) for k in('盐屋坊','锻冶坊','酒家坊','寺前街','茶馆坊','米藏坊','曲角','城前大街','老宅大街')])
STY=dict(kind='pl',walls=['#f4f2ec'],paint=['#2f3440'],two=.0,shopfl=[1,1,1])
A=dict(aod=4,sun=(222,32),cl=(-.55,.62,.5),sky=['#f2f6ee','#d3ecec','#a2d6ea','#66b2de','#3f8ccc'],skyk=[0,.12,.36,.72,1],cirrus='#ffffff',river=True,rip=.018,
 clouds=[(5,[(.15,-.03,.5,.05),(.70,-.03,.50,.045)],.5,.9),(21,[(.10,-.05,.42,.16)],.16,1),(33,[(.92,-.05,.30,.10)],.28,1)],cpal=['#ffffff','#f0f5f8','#c3d6ea','#e4eef2'],fog='#dcecee',fogd=950,ridges=[(.085,.36,24,.05,'#b3cfe0'),(.055,.24,16,.0,'#9cc0d2')],
 grass=('#bcc983','#a5b574'),sunc='#fff4de',sunk=.97,shc='#a9b4da',shk=.88,bounce='#c0b2cc',term='#ffa07a',aoc='#8f92c8',glass=('#5b6a86','#b4cbd8'),water=['#cfe4d6','#a0d3d3','#6cb7c6','#4697b4','#357fa6'],refl=.72,cshad=.3,bk=.5,bt=.92,sat=1.1,haze=(.05,.0,.75,'#fff6da',.2),fogh=120,spk=-.6,foam='#ffffff')
DUSK=dict(sun=(262,9),cl=(-.75,.1,.35),sky=['#ffe3b4','#ffc39a','#ef9fa8','#9a86c8','#5667b2'],cirrus='#ffd6c4',cpal=['#ffe6c4','#f8b6a2','#9d86c4','#f0b8b0'],fog='#f0c0ae',fogd=1000,ridges=[(.085,.36,24,.05,'#bb9cc8'),(.055,.24,16,.0,'#9a86bc')],grass=('#b4a878','#8f9470'),sunc='#ffc48c',sunk=1.0,shc='#7f82ca',shk=.80,bounce='#b487a6',term='#ff7a58',aoc='#6f66b0',glass=('#6f6aa4','#eab09c'),water=['#e8c4ac','#b49cc0','#8482ba','#5c66a6','#4a5698'],refl=.8,cshad=0,bk=.8,bt=.82,haze=(.95,.45,.6,'#ffa860',.35),winl=1.12,lampk=.9,glow=(.95,.45,.5,'#fff0c0',.8))
NITE=dict(sun=(140,40),sky=['#5b7ab4','#3f62a4','#2b4a92','#203a7c','#172a5e'],cirrus='#8aa6d8',cpal=['#a8bce6','#7a92ca','#4a639c','#6a84bc'],fog='#44609c',fogd=800,ridges=[(.085,.36,24,.05,'#3d5a98'),(.055,.24,16,.0,'#324c86')],grass=('#5f7f86','#4e7078'),sunc='#a4c0f4',sunk=.60,shc='#5269b8',shk=.52,bounce='#5f5a98',term='#7a8ad8',aoc='#4e5298',glass=('#374c80','#5f80b8'),water=['#567aaa','#3c639a','#2b508a','#21417a','#1c376c'],refl=.85,cshad=0,bk=1.0,bt=.76,haze=(.05,.0,.7,'#6a90dc',.12),winl=1.1,lampk=1.1,lampc='#ffc47e',spk=-1.2)
KIND={'海边夜':DUSK,'城河':dict(sun=(120,28)),'落脚夜':dict(DUSK,lampclip=.12),'老宅':{},'坊夜':dict(NITE,shk=.64,sunk=.7),'纸鹤':dict(sun=(250,30)),'城上夜':dict(DUSK,spk=-3,rip=.006,plain=1,bandc='#a590c4')}
A.update(KIND.get(V_,{}))
FAR=900 if V_ in('海边夜','城上夜') else 330
V={'海边夜':((-655,-30,1.6),(-200,-185,60),44,(-600,-50),60),'城河':((14,57,1.9),(-150,-140,49),22,(-20,40),90),'大街':('城前大街',.30,40,.8,1.7,5,24,70),'落脚夜':('盐屋坊',.30,36,.6,1.7,4.6,24,70),'老宅':('老宅大街',.55,40,.8,1.7,4.2,24,70),'坊夜':('酒家坊',.55,36,.7,1.7,3.6,24,70),'纸鹤':((447.6,-183.5,1.65),(453.2,-196,23.1),24,(450,-192),40),'城上夜':((-190.45,-186.72,66.4),(200,60,58),21,(-184,-188),60)}
def LEVEL(Gs,R,ox,oy,hx,hy):          # 护城河往下挖
    from shapely import prepare,contains_xy
    h,w=Gs.shape;X,Y=np.meshgrid((np.arange(w)+hx+.5)*6,(np.arange(h)+hy+.5)*6)
    for g,p in R['地块']:
        if p['kind']!='moat':continue
        g2=g.buffer(2.5);m=contains_xy(g2,X.ravel(),Y.ravel()).reshape(X.shape);z=float(np.percentile(Gs[m],12));MOAT[round(g.area)]=z-1.7;Gs[m]=np.minimum(Gs[m],z-3.2)
def MATS(E):
    m=E['mat'];v=.02
    for n,c in(('pl0','#f3f0e8'),('pl1','#ebe6da'),('pl2','#fbfaf6'),('ink','#39405a'),('noW','#fbfaf4'),('crW','#ffffff'),('red','#d8432f'),('paper','#fffaf0'),('dark','#3a3a4c'),('brs','#eebb4a'),('wood','#a07a62'),('woodd','#4a4a60'),('brown','#6e6470'),('moss','#93a566'),('tilee','#39405a'),('tkb','#6a5660'),('nor3','#3f6fa8'),('nor4','#5d8f63'),('th0','#d8432f'),('th1','#ea6a35'),('th3','#f6c04a')):m(n,c,var=v)
    for n,c,d,e in(('tile0','#5a678a','#525f80','#3a4564'),('tile1','#4f5c80','#485577','#333e5c'),('tile2','#68759a','#5f6c90','#445070')):m(n,c,'brick',d,bw=.3,rh=.3,mt=.045,mc=e,var=.04)
    m('st','#cfccc6','stone','#c3c0ba',bw=1.1,rh=.6,mt=.05,mc='#9b9aa0',var=.05)
    for n,c,d in(('lfr','#e8473a','#b8323a'),('lfo','#f58340','#cf5a38'),('lfy','#fbd05c','#dea43c'),('lfg','#a3c065','#7aa352'),('lfp','#4a8a6c','#356f5a')):m(n,c,var=0);m(n+'d',d,var=0)
    m('gls0','#7f92ac',var=0);m('gls1','#fff7e2',var=0);m('glsN','#ffc27a',em=.95,var=0);m('gloW','#ffe6b0',em=1.0,var=0);m('wtr','#8cc3cc',var=0)
def TREE(E,x,y,z,s,k):anime.leaftree(x,y,z,s*1.2,3.1 if k!='lfp' else 4.4,2.7 if k!='lfp' else 1.9,k,D=E['dc'](x,y),seed=int(abs(x*7+y*3)))
def ROUND(E,x,y,z,s):r=random.Random(int(x*7+y*13));TREE(E,x,y,z,s*r.uniform(.9,1.3),r.choice(['lfg','lfg','lfy','lfr']))
def PINE(E,x,y,z,s):          # 老松：斜的干，一层一层平的叶
    r=random.Random(int(abs(x*7+y*3)));D=E['dc'](x,y);s*=r.uniform(1.0,1.5);a=r.uniform(0,6.28);P_=[(x+math.cos(a+i*.9)*.45*i**.8*s*.6,y+math.sin(a+i*.9)*.45*i**.8*s*.6,z-.3+i*1.45*s) for i in range(5)]
    for i,(p,q) in enumerate(zip(P_,P_[1:])):E['cyl']('tkb',p,q,(.24-.04*i)*s,7,(.2-.04*i)*s)
    for i in range(6):
        p=P_[min(4,2+i//2)];b=a+i*2.2;k=(2.0-.24*i)*s if i<5 else 0;c=(p[0]+math.cos(b)*k,p[1]+math.sin(b)*k,p[2]-.3*s+.35*(i%2)*s);E['cyl']('tkb',p,c,.07*s,5);pad(E,c,(1.75-.13*i)*s,D)
def pad(E,c,r,D):anime.leaftree(c[0],c[1],c[2]-r*.3,1,0,r*.9,'lfp',trunk=None,n=5 if D<200 else 2,D=D)
FR={'盐屋坊':dict(front=.85,door=.75,shop=.35),'老宅大街':dict(front=.35,door=.5,shop=.05,eave=.5),'松影路':dict(front=.4,door=.6,shop=.03),'竹垣路':dict(front=.4,door=.4,shop=.03),'梅屋敷路':dict(front=.35,door=.4,shop=.05),'城前大街':dict(front=.75,door=.4,shop=.6)}
def HOUSE(E,q):
    k=q['kind'];i=q['id']
    if i==205:return he.tower(E,q)
    if i in(209,210,211,212):return he.slim(E,q,{209:19,210:27,211:22,212:33}[i])
    if i==216:return he.gate(E,q)
    if k=='temple':return he.hall(E,q,cr=q['name']=='鹤寿寺')
    if k=='tower':return he.slim(E,q,11)
    if k in('school','hospital','market','station','public','house') :return he.big(E,q)
    if k in('ware','barn'):return he.kura(E,q)
    if k in('pdeck','footbridge'):return
    if k in('shed','canopy','shop'):
        if E['dc'](q['x'],q['y'])<300 or q['w']*q['d']>20:he.shed(E,q)
        return
    he.house(E,q,dict(FR.get(q['street'],{}),lit=.25) if V_=='坊夜' else FR.get(q['street'],{}))
def PRE(E):MATS(E);oas.mats(E);E['WZ']=wz(E)
def wz(E):
    from scipy.ndimage import distance_transform_edt as dt,gaussian_filter as gf,map_coordinates as mc
    hw=E['R']['hw'];n=np.isnan(hw)
    if n.all():return lambda x,y:0.;i=dt(n,return_distances=False,return_indices=True);h=gf(hw[tuple(i)],1.0);hx,hy=E['R']['h0'];return lambda x,y:float(mc(h,[[(y+E['OY'])/6-.5-hy],[(x+E['OX'])/6-.5-hx]],order=1,mode='nearest')[0])
def river(E):
    from shapely.geometry import box
    import shapely
    OX,OY=E['OX'],E['OY'];cx,cy=E['cam'][0]+OX,E['cam'][1]+OY;s=6;Z=E['WZ']
    PZ={}
    for i,(g,p) in enumerate(E['R']['地块']):
        if p['kind'] in('water','moat') and g.distance(box(cx-1,cy-1,cx+1,cy+1))<300:PZ[i]=max(E['H'](a-OX,b-OY) for a,b,*_ in list(g.exterior.coords)+[(g.centroid.x,g.centroid.y)])+.06 if p['kind']=='water' else MOAT.get(round(g.area),18)
    for g,p,z_ in [(g,p,None) for g,p in E['R']['水面']]+[(E['R']['地块'][i][0],0,z) for i,z in PZ.items()]:
        Zf=Z if z_ is None else (lambda a,b,z_=z_:z_)
        g=g.buffer(1.0 if z_ is None else 0).intersection(box(cx-420,cy-420,cx+420,cy+420))
        for q in getattr(g,'geoms',[g]):
            if q.is_empty or q.geom_type!='Polygon':continue
            x0,y0,x1,y1=q.bounds;shapely.prepare(q);x0,y0=x0//s*s,y0//s*s
            for i in range(int((x1-x0)/s)+1):
                for j in range(int((y1-y0)/s)+1):
                    b=box(x0+i*s,y0+j*s,x0+i*s+s,y0+j*s+s)
                    if not q.intersects(b):continue
                    b=b if q.contains(b) else b.intersection(q)
                    for k in getattr(b,'geoms',[b]):
                        if k.geom_type=='Polygon' and k.area>.05:
                            C=list(k.exterior.coords)[:-1];C=C if k.exterior.is_ccw else C[::-1];E['face']('wtr',[(a-OX,d-OY,Zf(a-OX,d-OY)) for a,d in C],None,True)
def bridge(E,x,y,a,l,w,rise=.9,m='wood'):
    H=E['H'];z=max(H(x+math.cos(a)*l/2,y+math.sin(a)*l/2),H(x-math.cos(a)*l/2,y-math.sin(a)*l/2))+.25;f=E['Fr'](x,y,a,z);n=14;Z=lambda t:rise*(1-(2*t-1)**2)
    for i in range(n):
        t,t2=i/n,(i+1)/n;u,u2=-l/2+l*t,-l/2+l*t2;Q=[(u,-w/2,Z(t)),(u2,-w/2,Z(t2)),(u2,w/2,Z(t2)),(u,w/2,Z(t))];f.quad('wood',Q);f.quad('wood',Q[::-1])
        for e in(-1,1):
            v=e*w/2;S=[(u,v,Z(t)-.5),(u2,v,Z(t2)-.5),(u2,v,Z(t2)+.08),(u,v,Z(t)+.08)];f.quad('woodd',S);f.quad('woodd',S[::-1]);f.cyl('woodd',(u,v,Z(t)),(u,v,Z(t)+1.05),.09,7);f.cyl(m,(u,v,Z(t)+1.0),(u2,v,Z(t2)+1.0),.09,7);f.cyl('woodd',(u,v,Z(t)+.55),(u2,v,Z(t2)+.55),.05,6)
    for t in(.25,.5,.75):
        for e in(-1,0,1):f.cyl('woodd',(-l/2+l*t,e*w*.4,-6),(-l/2+l*t,e*w*.4,Z(t)-.1),.2,8)
def wing(E,x,y,z,a,c,sp=1):     # 长翅膀的人
    E['person'](x,y,z,a,c,ear=0,skin='sk1');f=E['Fr'](x,y,a,z)
    for e in(-1,1):
        P_=[(e*.08,-.2,1.12),(e*.55*sp,-.42,1.45),(e*1.0*sp,-.5,1.2),(e*.85*sp,-.46,.7),(e*.4*sp,-.36,.55),(e*.08,-.22,.8)]
        for i in range(1,5):f.quad('crW',[P_[0],P_[i],P_[i+1],P_[0]][:3])
        f.quad('ink',[P_[2],P_[3],(P_[3][0]*.92,P_[3][1],P_[3][2]+.08)])
he.WING=wing
def flock(E,n,d,h,spread,seed,s=1.0):       # 一队鹤，斜着飞过去
    r=random.Random(seed);cam,tgt=E['cam'],E['tgt'];a0=math.atan2(tgt[1]-cam[1],tgt[0]-cam[0]);X,Y=cam[0]+math.cos(a0)*d,cam[1]+math.sin(a0)*d;z0=E['H'](cam[0],cam[1])+h;c=a0+math.pi/2
    for i in range(n):k=(i-n*.35);o=k*spread;b=abs(k)*spread*.7;E and he.bird(E,X+math.cos(c)*o+math.cos(a0)*b,Y+math.sin(c)*o+math.sin(a0)*b,z0+r.uniform(-1,1)*spread*.25-abs(k)*.5,c+math.pi*1.5+.35,s,r.choice([.45,.2,-.1,.5,.32]))
def things(E):
    H,Fr,ok,SL,W,cyl,ball,R=[E[k] for k in('H','Fr','ok','SL','W','cyl','ball','R')];r=random.Random(5);OX,OY=E['OX'],E['OY'];dc=E['dc'];NI=E['NIGHT'];VW=E['VW'];nm=__import__('streets').nm
    river(E)
    for g,p in R['地块']:          # 护城河的石岸
        if p['kind']!='moat':continue
        zw=MOAT[round(g.area)]
        for L in[g.exterior]+list(g.interiors):
            n=max(4,int(L.length/3));C=[L.interpolate(i/n,normalized=True) for i in range(n+1)]
            for a,b in zip(C,C[1:]):
                x,y,x2,y2=a.x-OX,a.y-OY,b.x-OX,b.y-OY
                if ok(x,y,420):za,zb=zw+2.1,zw+2.1;E['face']('st',[(x,y,zw-2),(x2,y2,zw-2),(x2,y2,zb),(x,y,za)],[(0,0),(3,0),(3,4),(0,4)])
    for g,p in R['线状物']:          # 白墙，黑瓦盖顶
        if p['kind'] not in('whitewall','lowwall'):continue
        C=[(a-OX,b-OY) for a,b,*_ in g.coords]
        if not ok(*C[0],230):continue
        for a,b in zip(C,C[1:]):
            l=math.hypot(b[0]-a[0],b[1]-a[1])
            if l<.3:continue
            n=max(1,int(l/6))
            for i in range(n):
                p0=(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n);f=Fr(*p0,math.atan2(b[1]-a[1],b[0]-a[0]),H(*p0));L=l/n;h=2.0 if p['kind']=='whitewall' else 1.1;f.box('st',-.02,-.2,-1.5,L+.02,.2,.35);f.box('pl2',0,-.15,.3,L,.15,h)
                for e in(-1,1):f.quad('tile1',[(0,e*.42,h-.04),(L,e*.42,h-.04),(L,0,h+.28),(0,0,h+.28)])
                f.box('ink',0,-.07,h+.2,L,.07,h+.36)
    for g,p in R['小物件']:
        x,y=g.x-OX,g.y-OY;k=p['kind'];s=(p.get('scale') or 1)
        if k in('redmaple','jpine','ginkgo','sakura') and ok(x,y,520 if FAR<500 else 900) and dc(x,y)>6:
            s=max(.7,min(1.25,s**.5));PINE(E,x,y,H(x,y),s) if k=='jpine' else TREE(E,x,y,H(x,y),s,{'redmaple':'lfr','ginkgo':'lfy','sakura':r.choice(['lfg','lfo'])}[k])
        elif k in('lantern','toro') and ok(x,y,90):f=Fr(x,y,0,H(x,y));f.box('st',-.2,-.2,-.2,.2,.2,.15);f.box('ink',-.05,-.05,.1,.05,.05,1.1);he.lampbox(E,f,0,0,1.1,NI and int(abs(x*17+y*5))%13>0,dc(x,y)<60)
    for g,p in R['桥和隧道']:
        c=g.centroid;x,y=c.x-OX,c.y-OY
        if p.get('kind')!='bridge' or not ok(x,y,420) or dc(x,y)<8 or not -300<x<100:continue
        b=g.minimum_rotated_rectangle.exterior.coords if g.geom_type!='LineString' else None
        if b:
            e=[(math.hypot(b[i+1][0]-b[i][0],b[i+1][1]-b[i][1]),math.atan2(b[i+1][1]-b[i][1],b[i+1][0]-b[i][0])) for i in(0,1)];e.sort();l,a=e[1];w=e[0][0]
        else:c0=g.coords;l=g.length;a=math.atan2(c0[-1][1]-c0[0][1],c0[-1][0]-c0[0][0]);w=6
        bridge(E,x,y,a,max(l,14),max(w,4),1.3,'red')
    folk=E['folk']
    if VW in('城河','大街','老宅'):flock(E,7,{'城河':120,'大街':90,'老宅':80}[VW],{'城河':44,'大街':34,'老宅':26}[VW],5.5,3,1.5)
    if VW in('海边夜','城上夜'):flock(E,9,{'海边夜':260,'城上夜':75}[VW],{'海边夜':84,'城上夜':58}[VW],10 if VW=='海边夜' else 5,4,3.0 if VW=='海边夜' else 1.8)
    n={'大街':'城前大街','落脚夜':'盐屋坊','老宅':'老宅大街','坊夜':'酒家坊'}.get(VW)
    if n:
        folk(n,[(10,1.0,'nor3'),(20,-1.0,'pl2'),(31,.9,'red')])
        L=SL[n];q=L.project(Point(*E['cam'][:2]));d=1 if L.project(Point(*E['tgt'][:2]))>=q else -1;x,y,tx,ty=nm(L,q+d*13);wing(E,x+ty*.6,y-tx*.6,H(x,y)+.05,math.atan2(ty*d,tx*d)-math.pi/2,'noW',.75);x,y,tx,ty=nm(L,q+d*30);wing(E,x-ty*(2.6 if VW!='老宅' else -5),y+tx*(2.6 if VW!='老宅' else -5),H(x,y)+(9 if VW!='老宅' else 7),math.atan2(ty*d,tx*d)-math.pi/2,'nor3',1.7)
    if VW=='城河':          # 浅水里站着几只
        for x,y in((-85,64),(-80,60),(-95,70)):pass
    if VW=='海边夜':         # 潮水退了，浅水里站着几只鹤
        for d,o,a,s in((30,-7.5,.6,1),(33,-5.2,2.2,.95),(37,-9.5,-1.1,1.05),(44,8.5,.2,1),(52,11,2.6,.9),(60,-3,1.2,1)):
            ta=math.atan2(E['tgt'][1]-E['cam'][1],E['tgt'][0]-E['cam'][0]);x=E['cam'][0]+math.cos(ta)*d-math.sin(ta)*o;y=E['cam'][1]+math.sin(ta)*d+math.cos(ta)*o;he.bird(E,x,y,1.0*s,a,s,fly=False)
    if VW=='纸鹤':wing(E,449.6,-192.5,H(449.6,-192.5)+.05,-1.6,'nor3',.75)
    if VW=='城上夜':z=H(-190,-192)+63.85;0 and wing(E,-188.53,-186.42,z,math.atan2(252,390)-math.pi/2,'nor3',.75)
def girl(E,x,y,z):
    import c_试画港口 as T;m=E['mat']
    for n,c in(('chhr','#5a4a6e'),('chsk','#ffdfcb'),('chdr','#f6efe0'),('chbl','#c93f45'),('chht','#f3cf83'),('chrd','#7a4a3a')):m(n,c,var=0)
    T.girl(E,x,y,z)

DOTS=[]
C_='#d8432f'
CHG=[('白鹤楼','原地重画：一根细白塔，塔顶是两头扬起的长屋顶，台上让人落脚','b',205),('四座细塔','同一家的样子，高矮不同，屋顶朝着不同的方向','b',211),('正门','原地重画：石墩、白墙、一排窗','b',216),('盐屋坊','山墙朝街，多数人家高处开一道红门','s',('盐屋坊',.35)),('城前大街','店的门帘是白的，偶尔一家红','s',('城前大街',.3)),('老宅大街','大一点的老屋，矮石墙；翅膀飞不动的老人家，红门封起来了','s',('老宅大街',.5)),('酒家坊','晚上高处的门口也点灯，喝晚了的人看得见家','s',('酒家坊',.5)),('鹤寿寺','檐下挂纸鹤，最久的褪成白色','b',218),('一百二十片糕铺','你同意过的样板，不动','b',7747),('海边浅水','退潮时有鹤站着','p',(-560,-60))]
import os as _oo;MD=open("/tmp/t/白鹤城_新设计.md").read() if _oo.path.exists("/tmp/t/白鹤城_新设计.md") else ""
def draw2(d,l,px):pass
