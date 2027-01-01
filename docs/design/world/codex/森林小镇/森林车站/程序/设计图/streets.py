# 街的中线（本地坐标）、铺地花样
import math,random
from shapely.geometry import LineString,Point,Polygon,box
from shapely.ops import linemerge,unary_union
from collections import defaultdict
def streets(R,ox,oy,alias={},cut={}):
    S=defaultdict(list);W={}
    un=[(g,p) for g,p in R['道路'] if not p.get('name')]
    for n,(x,y) in alias.items():
        g,p=min(un,key=lambda q:q[0].distance(Point(x,y)));S[n].append(LineString([(a-ox,b-oy) for a,b,*_ in g.coords]));W[n]=p['width']
    for g,p in R['道路']:
        if p.get('name'):S[p['name']].append(LineString([(x-ox,y-oy) for x,y,*_ in g.coords]));W[p['name']]=p['width']
    SL={}
    for k,v in S.items():
        m=linemerge(v) if len(v)>1 else v[0];SL[k]=max(m.geoms,key=lambda g:g.length) if m.geom_type!='LineString' else m
    for n,q in cut.items():
        k,a,b=q[:3]
        from shapely.ops import substring
        g=min(S[k],key=lambda g:g.distance(Point(a[0]-ox,a[1]-oy))+g.distance(Point(b[0]-ox,b[1]-oy)));u,v=[g.project(Point(p[0]-ox,p[1]-oy)) for p in(a,b)];SL[n]=substring(g,min(u,v),max(u,v));W[n]=W[k];SL.pop(k,None) if len(q)>3 else None
    return SL,W
def nm(L,t):
    t=max(0,min(L.length,t));a,b=L.interpolate(max(0,min(t,L.length-.7))),L.interpolate(min(L.length,max(.7,t+.7) if t<L.length-.7 else L.length));l=math.hypot(b.x-a.x,b.y-a.y) or 1;c=L.interpolate(t);return c.x,c.y,(b.x-a.x)/l,(b.y-a.y)/l
def sub(L,a,b):
    from shapely.ops import substring
    return substring(L,a*L.length,b*L.length)
def paver(P,SL,W):
    # P: [(街, 花样, (起,止), 宽或None)]  返回给 rp.draw 用的 over
    def over(d,T0,poly,X,im):
        ox,oy=P['org'];T=lambda c:T0([(x+ox,y+oy) for x,y in c]);w_,h_=im.size
        for k,pt,rg,w in P['pave']:
            if k not in SL:continue
            L=sub(SL[k],*rg);w=w or W[k];base,cs,mode=PAT[pt];[d.polygon(T(g_.exterior.coords),fill=base) for g_ in[sub(L,i/6,(i+1)/6).buffer(w/2+.02,cap_style=2) for i in range(6)] if g_.geom_type=='Polygon']
            if X<4:continue
            rs=random.Random(3);sz=.5 if mode in('sett','shell','mosaic') else .42
            def vis(x,y):u,v=T([(x,y)])[0];return -60<u<w_+60 and -60<v<h_+60
            if mode in('sett','shell','mosaic','slab','ring','gold','star'):
                sz=.5 if mode!='slab' else .95;sz=.3 if pt in('cob','wcob') and P.get('fine') else sz;n=int(w/sz)
                for i in range(int(L.length/sz)):
                    x,y,tx,ty=nm(L,i*sz)
                    if not vis(x,y):continue
                    for j in range(n+1):
                        o=(j+.5)*sz-w/2
                        if abs(o)>w/2:continue
                        u=(.5 if j%2 else 0)*sz;cx,cy=x+tx*u-ty*o,y+ty*u+tx*o;s=sz*.45;d.polygon(T([(cx+tx*a*s-ty*b*s,cy+ty*a*s+tx*b*s) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]),fill=rs.choice(cs))
            if mode=='soil':     # 踩实的土路：中间亮一点，边上草长进来
                for i in range(int(L.length*3.2)):
                    x,y,tx,ty=nm(L,rs.uniform(0,L.length))
                    if not vis(x,y):continue
                    o=rs.uniform(-1,1)*w/2;r=rs.uniform(.12,.75)*(1-.5*abs(o)/(w/2));k=rs.uniform(1.3,3.5);c=cs[0] if abs(o)<w*.22 else rs.choice(cs[1:]);cx,cy=x-ty*o,y+tx*o;d.polygon(T([(cx+r*(k*math.cos(a)*tx-math.sin(a)*ty),cy+r*(k*math.cos(a)*ty+math.sin(a)*tx)) for a in[j*math.pi/6 for j in range(12)]]),fill=c)
                for i in range(int(L.length*7)):
                    x,y,tx,ty=nm(L,rs.uniform(0,L.length))
                    if not vis(x,y):continue
                    o=rs.uniform(-1,1)*w/2;r=rs.uniform(.02,.06);cx,cy=x-ty*o,y+tx*o;d.polygon(T([(cx+r*math.cos(a),cy+r*math.sin(a)) for a in(0,1.6,3,4.6)]),fill=rs.choice([cs[-1],P.get('chip','#efe6cf')]))
                for i in range(int(L.length*2.6)):
                    x,y,tx,ty=nm(L,rs.uniform(0,L.length))
                    if not vis(x,y):continue
                    o=rs.choice([-1,1])*(w/2+rs.uniform(-.2,.5));r=rs.uniform(.06,.26);cx,cy=x-ty*o,y+tx*o;d.polygon(T([(cx+r*(1.7*math.cos(a)*tx-math.sin(a)*ty),cy+r*(1.7*math.cos(a)*ty+math.sin(a)*tx)) for a in[j*math.pi/5 for j in range(10)]]),fill=rs.choice([P.get('land','#a9bf74'),P.get('verge',P.get('land','#a9bf74'))]))
            if mode=='plank':
                for i in range(int(L.length/.22)):
                    x,y,tx,ty=nm(L,i*.22)
                    if vis(x,y):d.line(T([(x-ty*w/2,y+tx*w/2),(x+ty*w/2,y-tx*w/2)]),fill=cs[i%len(cs)],width=max(1,int(.05*X)))
            if mode=='shell':
                for i in range(int(L.length/2.1)):
                    x,y,tx,ty=nm(L,i*2.1)
                    if not vis(x,y):continue
                    m=int(w/1.35)
                    for j in range(m):
                        o=(j-(m-1)/2)*1.35;cx,cy=x-ty*o,y+tx*o
                        for r,c in((.62,'#fbf8f0'),(.47,'#efe7d8'),(.34,'#a9c9cf'),(.2,'#efe7d8')):d.polygon(T([(cx+tx*r*math.sin(b)-ty*r*1.05*math.cos(b),cy+ty*r*math.sin(b)+tx*r*1.05*math.cos(b)) for b in[math.pi*q/10 for q in range(11)]]),fill=c)
            if mode=='ring': # 年轮
                for i in range(int(L.length/7)):
                    x,y,tx,ty=nm(L,i*7+3)
                    if not vis(x,y):continue
                    for q,r in enumerate((1.7,1.35,1.02,.7,.4,.15)):d.polygon(T([(x+r*(1+.05*math.sin(a*.9+i))*math.cos(a*.26),y+r*(1+.05*math.cos(a*.7))*math.sin(a*.26)) for a in range(24)]),fill=['#7d5c3c','#d8b27c','#b98c58','#e2c08c','#a87c4c','#6a4a30'][q])
            if mode=='hex':
                s=.55;n=int(w/(s*1.5))+1
                for i in range(int(L.length/(s*1.732))):
                    x,y,tx,ty=nm(L,i*s*1.732)
                    if not vis(x,y):continue
                    for j in range(n):
                        o=(j-(n-1)/2)*s*1.5
                        if abs(o)>w/2-.3:continue
                        u=(j%2)*s*.866;cx,cy=x+tx*u-ty*o,y+ty*u+tx*o;d.polygon(T([(cx+s*.92*(math.sin(a)*tx-math.cos(a)*ty),cy+s*.92*(math.sin(a)*ty+math.cos(a)*tx)) for a in[k*math.pi/3 for k in range(6)]]),fill=rs.choice(cs))
            if mode=='gold':
                for i in range(int(L.length/2.2)):
                    x,y,tx,ty=nm(L,i*2.2)
                    if not vis(x,y):continue
                    o=-w/2;u=rs.uniform(-1,1);p=[]
                    while o<=w/2+.01:p.append((x+tx*u-ty*o,y+ty*u+tx*o));o+=w/6;u+=rs.uniform(-.6,.6)
                    if i%2==0:d.line(T(p),fill='#d9a93c',width=max(2,int(.07*X)))
                    k=rs.randrange(1,6);a=p[k];d.line(T([a,(a[0]+tx*rs.uniform(1,2.4)+ty*.3,a[1]+ty*rs.uniform(1,2.4)-tx*.3)]),fill='#d9a93c',width=max(2,int(.05*X)))
            if mode=='star':
                for i in range(int(L.length*1.3)):
                    x,y,tx,ty=nm(L,i/1.3)
                    if not vis(x,y):continue
                    o=rs.uniform(-w/2+.3,w/2-.3);r=rs.choice([.1,.13,.18,.3]);cx,cy=x-ty*o,y+tx*o;d.polygon(T([(cx+r*(1 if q%2==0 else .42)*math.cos(q*math.pi/5),cy+r*(1 if q%2==0 else .42)*math.sin(q*math.pi/5)) for q in range(10)]),fill=rs.choice(['#e6c36a','#f4ecd0','#f0d58c']))
            if mode=='sun':
                C_=[(52,72,120),(104,96,158),(196,122,150),(240,160,112),(250,206,130)]
                for i in range(int(L.length/.5)):
                    x,y,tx,ty=nm(L,i*.5)
                    if not vis(x,y):continue
                    t=i*.5/L.length*4;k=min(3,int(t));f=t-k;c=tuple(int(C_[k][q]*(1-f)+C_[k+1][q]*f)+(6 if i%2 else 0) for q in range(3));d.polygon(T([(x-ty*w/2,y+tx*w/2),(x+ty*w/2,y-tx*w/2),(x+tx*.46+ty*w/2,y+ty*.46-tx*w/2),(x+tx*.46-ty*w/2,y+ty*.46+tx*w/2)]),fill=c)
            if mode=='mosaic':
                for i in range(int(L.length/9)):
                    x,y,tx,ty=nm(L,i*9+4)
                    if not vis(x,y):continue
                    for r,c in((1.15,'#f7f2e6'),(1.0,'#3f86a3'),(.7,'#f2c14e'),(.35,'#e9775a')):d.polygon(T([(x+r*(1 if q%2==0 else .5)*math.cos(q*math.pi/5),y+r*(1 if q%2==0 else .5)*math.sin(q*math.pi/5)) for q in range(10)]) if r<1.1 else T([(x+r*math.cos(q*.3),y+r*math.sin(q*.3)) for q in range(21)]),fill=c)
    return over
PAT={'wcob':('#8b8574',['#a29b88','#948d7b','#aaa28d','#8d8a72','#9b9580'],'sett'),'needle':('#a08462',['#ab8f6c','#947856','#a58863','#86694a'],'soil'),'shard':('#c08d64',['#c99a70','#b98661','#c4906a','#b7825c'],'soil'),'soil':('#d8c49a',['#e0cea6','#d2bd92','#dcc9a0','#cab488'],'soil'),'dust':('#cba976',['#d0b07f','#c6a370','#cfae7b','#c9a774'],'slab'),'ring':('#cbbfa0',['#d2c6a8','#c2b594','#dacfb4'],'ring'),'hex':('#b98a45',['#e0b25e','#d6a24c','#e9c277','#cf9a48'],'hex'),'gold':('#cf9f78',['#d6a883','#c89670','#dcb28f'],'gold'),'star':('#5a6a9c',['#5f70a4','#54648f','#6878ab'],'star'),'sun':('#c08a90',[],'sun'),'mosscob':('#a3a88a',['#b0b494','#96a07c','#bcbda0','#8b9870'],'sett'),'sand':('#ead9b0',['#eedfba','#e4d2a6'],'slab'),'shell':('#efe7d8',['#f3ecdf','#e9dfcd','#f7f2e8','#e6dbc8'],'shell'),'cob':('#cbbfa6',['#d8cdb4','#c6baa0','#dfd6c1','#bdb198','#d3c6aa'],'sett'),'plank':('#c2996a',['#a5805a','#b3895f'],'plank'),'mosaic':('#ddd2ba',['#e2d8c2','#d6cab0','#e8dfcb'],'mosaic'),
'slab':('#d4c8ae',['#dbd0b9','#d2c6ad','#e3dac6','#cbbfa7'],'slab'),'white':('#ece5d6',['#f4efe4','#e8e0d0','#efe8da'],'sett'),'red':('#c99275',['#cf9a7d','#c08569','#d6a58a','#b97d63'],'sett'),'grey':('#a9a69e',['#b3b0a8','#a09d95','#bab7ae','#989589'],'sett'),'ochre':('#d9b98a',['#e0c194','#d3b181','#e6caa0','#cda976'],'slab'),'rust':('#c98f6c',['#d09a78','#c08561','#d8a686'],'slab'),'blue':('#aebfd8',['#b9c8de','#a5b7d2','#c6d2e4','#9fb0cd'],'slab'),'lilac':('#cfc6e0',['#d6cee6','#c5bbd9','#ded7ea'],'slab'),'snow':('#dfe6ea',['#e8eef1','#d6dfe5','#eef3f5'],'sett'),'cookie':('#cda878',['#d6b386','#c49e6d'],'slab')}
