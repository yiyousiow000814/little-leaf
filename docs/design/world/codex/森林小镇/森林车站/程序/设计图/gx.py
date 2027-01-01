# 眠风其余地方共用的：调色（白天、傍晚、入夜、夜里、雾）、水面、树、几个小零件
import math,random,numpy as np,anime
from fang import face_,B
SKYK=[0,.12,.36,.72,1]
DAY=dict(aod=4,sun=(222,34),cl=(-.55,.62,.5),sky=['#f3f3ec','#d8e8ec','#a8d0e6','#6fb0dc','#4688c4'],skyk=SKYK,cirrus='#ffffff',river=True,rip=.018,
 clouds=[(5,[(.15,-.03,.5,.05),(.70,-.03,.50,.045)],.5,.9),(21,[(.10,-.05,.42,.16)],.16,1),(33,[(.92,-.05,.30,.10)],.28,1)],cpal=['#ffffff','#f0f5f8','#c3d6ea','#e4eef2'],fog='#dcecee',fogd=700,ridges=[(.085,.36,24,.05,'#b3cfe0'),(.055,.24,16,.0,'#9cc0d2')],
 grass=('#a9c184','#8dae74'),sunc='#fff4de',sunk=.97,shc='#a9b4da',shk=.88,bounce='#c0b2cc',term='#ffa07a',aoc='#8f92c8',glass=('#5b6a86','#b4cbd8'),water=['#cfe2dc','#98c8cc','#5fa9b6','#3f8a9c','#2f7088'],refl=.72,cshad=.3,bk=.5,bt=.92,sat=1.0,haze=(.05,.0,.75,'#fff6da',.2),fogh=120,spk=-.6,foam='#ffffff')
DUSK=dict(sun=(262,9),cl=(-.75,.1,.35),sky=['#ffe3b4','#ffc39a','#ef9fa8','#9a86c8','#5667b2'],cirrus='#ffd6c4',cpal=['#ffe6c4','#f8b6a2','#9d86c4','#f0b8b0'],fog='#f0c0ae',fogd=1000,ridges=[(.085,.36,24,.05,'#bb9cc8'),(.055,.24,16,.0,'#9a86bc')],grass=('#b4a878','#8f9470'),sunc='#ffc48c',sunk=1.0,shc='#7f82ca',shk=.80,bounce='#b487a6',term='#ff7a58',aoc='#6f66b0',glass=('#6f6aa4','#eab09c'),water=['#e8c4ac','#b49cc0','#8482ba','#5c66a6','#4a5698'],refl=.8,cshad=0,bk=.8,bt=.82,haze=(.95,.45,.6,'#ffa860',.35),winl=1.12,lampk=.9,glow=(.95,.45,.5,'#fff0c0',.8))
NITE=dict(sun=(140,40),sky=['#5b7ab4','#3f62a4','#2b4a92','#203a7c','#172a5e'],cirrus='#8aa6d8',cpal=['#a8bce6','#7a92ca','#4a639c','#6a84bc'],fog='#44609c',fogd=800,ridges=[(.085,.36,24,.05,'#3d5a98'),(.055,.24,16,.0,'#324c86')],grass=('#5f7f86','#4e7078'),sunc='#a4c0f4',sunk=.60,shc='#5269b8',shk=.52,bounce='#5f5a98',term='#7a8ad8',aoc='#4e5298',glass=('#374c80','#5f80b8'),water=['#567aaa','#3c639a','#2b508a','#21417a','#1c376c'],refl=.85,cshad=0,bk=1.0,bt=.76,haze=(.05,.0,.7,'#6a90dc',.12),winl=1.1,lampk=1.1,lampc='#ffc47e',spk=-1.2)
BLUE=dict(NITE,sun=(250,25),sky=['#f6b49c','#c78fb8','#7f78c0','#4a5cae','#2f418c'],cirrus='#d9a0b8',cpal=['#e8b0b4','#a88cc4','#6a6cb0','#a884b4'],fog='#8a7cb4',fogd=650,ridges=[(.085,.36,24,.05,'#8a7cb8'),(.055,.24,16,.0,'#6a68a8')],sunc='#c4b0e8',sunk=.62,shc='#6a72bc',shk=.62,water=['#c090b0','#8478b4','#5868ac','#3c5296','#2c4080'],refl=.92,rip=.012)
DAWN=dict(sun=(98,16),cl=(.7,.35,.4),sky=['#fff1d2','#ffe0c0','#f2cfd2','#b9c6e6','#86a8da'],cirrus='#fff0e4',cpal=['#fff6e6','#fbdccf','#b9b6dc','#f3dcd8'],fog='#f3e2dc',fogd=520,ridges=[(.085,.36,24,.05,'#c3c4e2'),(.055,.24,16,.0,'#aab4d6')],grass=('#b9c78e','#94ad80'),sunc='#ffe6bc',sunk=1.0,shc='#98a2d8',shk=.86,bounce='#c6a8c0',term='#ff9c74',aoc='#8a86c4',glass=('#7484a8','#f2cfc0'),water=['#f0dccc','#c4cbda','#93acc8','#6a8fb4','#5478a0'],refl=.85,cshad=0,bk=.75,bt=.88,haze=(.1,.4,.65,'#ffdca0',.35))
def base(E,L,v=.03):
    m=E['mat']
    for n,c in dict(woodd='#6a4f48',wood='#b98a64',dark='#4c4658',paper='#fff8ea',pl='#fbf6ec',brs='#eebb4a',noW='#fffaf4',nor3='#4f7fb0',th3='#f0c25a',red='#d8432f',tkb='#6a5660',ink='#46505e',pot='#d0805c',frm='#46505e',st='#ddd6c8',**L).items():m(n,c,var=v)
    m('bal','#bcb7b2','stone','#aeaaa8',bw=.8,rh=.45,mt=.05,mc='#918d92',var=.07)
    for n,c,d in(('lfg','#9cc06c','#76a055'),('lfh','#b9cd74','#8fb05c'),('lfp','#4f8a70','#39705a'),('lfr','#ee8a5c','#c86848'),('lfs','#f6b9cc','#e694b4')):m(n,c,var=0);m(n+'d',d,var=0)
    m('gls0','#7f92ac',var=0);m('glsN','#ffc676',em=.95,var=0);m('gloW','#ffcf7e',em=1.05,var=0);m('gloP','#fff0c4',em=1.0,var=0);m('wtr','#6fb0ba',var=0)
def two(f,m,Q):f.quad(m,Q);f.quad(m,Q[::-1])
def TREE(E,x,y,z,s,k='lfg'):p=k=='lfp';anime.leaftree(x,y,z,s*1.2,4.2 if p else 3.1,2.0 if p else 2.7,k,D=E['dc'](x,y),seed=int(abs(x*7+y*3)))
def ROUND(E,x,y,z,s):r=random.Random(int(x*7+y*13));TREE(E,x,y,z,s*r.uniform(.9,1.3),r.choice(['lfg','lfg','lfh']))
def PINE(E,x,y,z,s):TREE(E,x,y,z,s,'lfp')
MAPT={'jpine':'lfp','redmaple':'lfr','sakura':'lfg','ginkgo':'lfh'}
def maptrees(E,far=420,mp=MAPT):
    for g,p in E['R']['小物件']:
        x,y=g.x-E['OX'],g.y-E['OY']
        if p['kind'] in mp and E['ok'](x,y,far) and E['dc'](x,y)>6:TREE(E,x,y,E['H'](x,y),max(.7,min(1.25,(p.get('scale') or 1)**.5)),mp[p['kind']])
def wz(E):
    from scipy.ndimage import distance_transform_edt as dt,gaussian_filter as gf,map_coordinates as mc
    hw=E['R']['hw'];n=np.isnan(hw)
    if n.all():return lambda x,y:0.
    i=dt(n,return_distances=False,return_indices=True);h=gf(hw[tuple(i)],1.0);hx,hy=E['R']['h0'];return lambda x,y:float(mc(h,[[(y+E['OY'])/6-.5-hy],[(x+E['OX'])/6-.5-hx]],order=1,mode='nearest')[0])
def sheet(E,g,Zf,s=6,rad=420,m='wtr'):          # 一片水面，切成小块，跟着水的高度
    from shapely.geometry import box
    import shapely
    OX,OY=E['OX'],E['OY'];cx,cy=E['cam'][0]+OX,E['cam'][1]+OY;g=g.intersection(box(cx-rad,cy-rad,cx+rad,cy+rad))
    for q in getattr(g,'geoms',[g]):
        if q.is_empty or q.geom_type!='Polygon':continue
        x0,y0,x1,y1=q.bounds;shapely.prepare(q);x0,y0=x0//s*s,y0//s*s
        for i in range(int((x1-x0)/s)+1):
            for j in range(int((y1-y0)/s)+1):
                b=box(x0+i*s,y0+j*s,x0+i*s+s,y0+j*s+s)
                if not q.intersects(b):continue
                b=b if q.contains(b) else b.intersection(q)
                for k in getattr(b,'geoms',[b]):
                    if k.geom_type=='Polygon' and k.area>.03:
                        C=list(k.exterior.coords)[:-1];C=C if k.exterior.is_ccw else C[::-1];E['face'](m,[(a-OX,d-OY,Zf(a-OX,d-OY)) for a,d in C],None,True)
def river(E):
    Z=wz(E)
    for g,p in E['R']['水面']:sheet(E,g.buffer(1.0),Z)
def lam(E,f,p,e,c='#ffc47e',near=70):
    q=f(*p)
    if E['NIGHT'] and E['dc'](q[0],q[1])<near:E['lamp'](q,e,c,.3)
def truss(f,m,a,b,h,n,r=.09,up=(0,0,1),deck=None):       # 一节铁桁架：a、b 是下弦两头，h 是高
    P=lambda t,k:tuple(a[i]+(b[i]-a[i])*t+up[i]*h*k for i in range(3))
    f.cyl(m,P(0,0),P(1,0),r*1.25,4);f.cyl(m,P(0,1),P(1,1),r*1.25,4)
    for i in range(n):
        t,u=i/n,(i+1)/n;f.cyl(m,P(t,0),P(t,1),r,4);k=i%2;f.cyl(m,P(t,k),P(u,1-k),r*.85,4)
    f.cyl(m,P(1,0),P(1,1),r,4)
