# World layers + helpers. All coordinates are metres, x east, y south, origin = NW corner of the 18000 x 13500 m sheet.
import sys;sys.path.insert(0,'/tmp/h')
from lib import *
import pickle,json
from shapely.prepared import prep
from shapely import make_valid
Z=dict(np.load('/tmp/h/land.npz'));H=Z['H'];TX,TY=-8004,3756;SX,SY=10038,396;SD=Z['sd'];WAT=pickle.load(open('/tmp/h/water.pkl','rb'))
OWN9=Z['own']
import lib as _lib9
def _two(sh,f):                # random fields on the wider sheet: the main island keeps the very same pattern it had on the 18000 x 13500 sheet
    k={(2934,4668):(1,(2250,3000)),(1467,2334):(2,(1125,1500)),(978,1556):(3,(750,1000))}.get(tuple(sh))
    if not k: return f(sh,0)
    a=f(k[1],0);b=f(sh,1);o=OWN9[::k[0],::k[0]][:sh[0],:sh[1]][:k[1][0],:k[1][1]];h_,w_=k[1];t=np.clip((ndi.gaussian_filter(o.astype(np.float32),26/k[0])-.3)/.5,0,1);e=np.clip(np.minimum.outer(np.arange(h_)[::-1],np.arange(w_)[::-1])/(80/k[0]),0,1);t=t*e;t=(t*t*(3-2*t)).astype(np.float32);b[:h_,:w_]=a*t+b[:h_,:w_]*(1-t);return b          # the two patterns melt into each other: no seam in the sea or on the land
def fbm(shape,cell,octv=5,seed=0,gain=.5,ridged=False): return _two(shape,lambda s,e:_lib9.fbm(s,cell,octv,seed+e*500,gain,ridged))
exec(open('/tmp/h/relief.py').read())
SK=lambda x,y:(x+SX,y+SY)            # places of the old cherry-blossom sheet, moved with their island
LAND=make_valid(WAT['land']);LAKES=make_valid(WAT['lakes']);_CRES=Point(1568.1*9,817.9*9).buffer(18.9*9,quad_segs=32).difference(Point(1561.9*9,810.8*9).buffer(17.3*9,quad_segs=32)).buffer(-12).buffer(12);LAKES=unary_union([g for g in getattr(LAKES,'geoms',[LAKES]) if not g.intersects(_CRES)]+[_CRES]);RIVS=[make_valid(g) for g in WAT['rivers']]
_gy,_gx=np.gradient(ndi.gaussian_filter(H,1.2),6.);SLOPE=np.hypot(_gx,_gy)
_tr=affinity.translate(pickle.load(open('/tmp/h/full.pkl','rb'))['river'],7825,6360);RIVS[0]=unary_union([RIVS[0].difference(box(7825,6360,9825,7860)),_tr]).buffer(3).buffer(-3)
def _join(g,cut,line,w):
    u=unary_union([g.difference(box(*cut)),LineString(smooth(line,10)).buffer(w,cap_style=2)]).buffer(1).buffer(-1);z=box(cut[0]-60,cut[1]-110,cut[2]+60,cut[3]+110);s=u.intersection(z.buffer(80)).buffer(40).buffer(-60).buffer(20)
    return unary_union([u.difference(z),s.intersection(z)]).buffer(.5).buffer(-.5)
RIVS[0]=_join(RIVS[0],(7700,6345,8000,6610),[(7932,6235),(7889,6352),(7842,6480),(7782,6612),(7752,6680)],27)      # hand-made joints where the two plans meet
RIVS[0]=_join(RIVS[0],(9900,8030,10120,8390),[(10009,7990),(10012,8040),(10014,8200),(10012,8385),(10012,8430)],28)
RIVS[4]=unary_union([RIVS[4],LineString(smooth([(7770,6222),(7825,6272),(7862,6330),(7880,6390)],8)).buffer(14)])
#   # the town plan has the river at full detail
exec(open('/tmp/h/estuary.py').read())
exec(open('/tmp/h/heads.py').read())
WATER=unary_union([LAKES]+RIVS);WP=prep(WATER);_LB9={}
def landb(k):                                 # the land grown or shrunk by k metres, ready for quick tests; worked out once
    if (id(LAND),k) not in _LB9: _LB9[(id(LAND),k)]=(prep(LAND.buffer(k)),LAND)
    return _LB9[(id(LAND),k)][0]
LP=prep(LAND.buffer(-6))
def hz(x,y): return float(H[min(H.shape[0]-1,max(0,int(y/6))),min(H.shape[1]-1,max(0,int(x/6)))])
def slp(x,y): return float(SLOPE[min(H.shape[0]-1,max(0,int(y/6))),min(H.shape[1]-1,max(0,int(x/6)))])
RW=dict(hw=10,main=7.5,street=5.5,lane=3.6,path=2.2,steps=3,trail=1.8,alley=2.4)
roads=[];rails=[];blds=[];areas=[];pts=[];lines=[];pois=[];labels=[];OCC=Occ(80);RES=[]
PAL=json.loads('{}')
PALS={'red':['#c96f4f','#b95f45','#d98a5f','#c0704f','#a9553f'],'mix':['#c47a5a','#a86a55','#8f9aa0','#c98f62','#b0705a','#7f8d98'],'snow':['#f1f5f7','#e6edf1','#f7f9fa','#dfe8ee','#ecdfd6'],'des':['#e6d2a8','#d8bd8a','#f0e2c2','#dcc093','#e9d9b6'],'sak':['#6f7d86','#7b6a6e','#5f6b75','#84757a','#586670'],'wood':['#8b6a4b','#a57c55','#6f8a5a','#7a5b42','#93744f'],'sea':['#5f93ab','#e7e2d3','#c96f4f','#87b3bf','#f0ead9'],'isl':['#d9b56e','#c9a45c','#c9a766','#6aa99b','#d2ac62'],'cloud':['#a9b8dc','#cfd6ee','#8fa3cf','#e4dff2','#b9a9d8','#9cc4d4'],'ind':['#8d9aa2','#a39588','#7d8b94','#b0a698'],'glass':['#bfe0e4'],'stone':['#b9b2a4','#a8a193','#c6bfb0']}
def road(c,name,p,sm=True,w=None,k=6,**kw):
    p=smooth(p,k) if sm and len(p)>2 else p
    l=LineString(p).simplify(.25);r=dict(c=c,n=name,l=l,w=w or RW[c],**kw);roads.append(r);return r
def area(k,g,**kw):
    if not hasattr(g,'geom_type'): g=Polygon(g)
    a=dict(k=k,g=g,**kw);areas.append(a);return a
def pt(k,x,y,r=0,s=1): pts.append((k,x,y,r,s))
def poi(ic,n,x,y,d='',lv=1): pois.append(dict(i=ic,n=n,x=x,y=y,d=d,lv=lv))
def rng_(s): return random.Random(s)
_rb=None
def road_index():
    """buffers of all roads/rails for collision"""
    global _rb
    gs=[r['l'].buffer(r['w']/2+.8,cap_style=2) for r in roads]+[r['l'].buffer(5.5 if r.get('st') else 4) for r in rails]
    _rb=(STRtree(gs),gs)
def hits_road(R):
    t,gs=_rb
    return any(gs[i].intersects(R) for i in t.query(R))
def reserve(g): RES.append(g)
def blocked(R,smax=.55):
    c=R.centroid
    return WP.intersects(R) or not LP.contains(R) or slp(c.x,c.y)>smax or hits_road(R) or any(g.intersects(R) for g in RES)
def bld(parts,kind='house',name=None,addr=None,hgt=1,add=True):
    """parts: (cx,cy,w,d,ang,roof,colour)"""
    g=unary_union([Point(p[0],p[1]).buffer(p[2]/2) if p[5] in('dome','cone','round') else rect(*p[:5]) for p in parts])
    b=dict(parts=parts,k=kind,n=name,a=addr,h=hgt,g=g);blds.append(b)
    if add: OCC.add(g)
    return b
def sq(x,y,w,d,ang=0,roof='gable',col='#c96f4f',**kw): return bld([(x,y,w,d,ang,roof,col)],**kw)
def off(x,y,a,u,v): c,s=math.cos(a),math.sin(a);return x+u*c-v*s,y+u*s+v*c
def front(line,hw,sty,rnd,name=None,sides=(1,-1),start=5,end=4,n0=None,skip=None,dens=None):
    """house rows along a line. sty: dict w,d,gap,setb,back,roof,pal,L (prob of wing), row (attached), trees"""
    num={1:2,-1:1} if n0 is None else dict(n0);tot=0
    for sd in sides:
        s=start
        while s<line.length-end-5:
            ww=rnd.uniform(*sty['w']);dd=rnd.uniform(*sty['d']);m=s+ww/2
            if m+ww/2>line.length-end+1: break
            a=line.interpolate(max(0,m-ww*.45));b=line.interpolate(min(line.length,m+ww*.45));p=line.interpolate(m)
            th=math.atan2(b.y-a.y,b.x-a.x);p=Point((a.x+b.x+p.x*2)/4,(a.y+b.y+p.y*2)/4);nx,ny=-math.sin(th)*sd,math.cos(th)*sd
            sb=rnd.uniform(*sty['setb']);bk=rnd.uniform(*sty.get('back',(0,0)));o=hw+sb+dd/2
            R=rect(p.x+nx*o,p.y+ny*o,ww-.2,dd,th);lot=rect(p.x+nx*(hw+.8+(sb+dd+bk)/2),p.y+ny*(hw+.8+(sb+dd+bk)/2),ww+(0 if sty.get('row') else 2),sb+dd+bk,th) if bk>3 else R
            ok=False
            if rnd.random()>sty.get('skip',.05):
                if not blocked(lot) and not OCC.hit(lot.buffer(-.15)): ok=True;L=lot
                elif lot is not R and not blocked(R.buffer(.3)) and not OCC.hit(R.buffer(.3)): ok=True;L=None
            if not ok: s+=3.5;continue
            col=rnd.choice(PALS[sty['pal']]);rf=sty['roof'] if isinstance(sty['roof'],str) else rnd.choice(sty['roof'])
            parts=[(p.x+nx*o,p.y+ny*o,ww-.2,dd,th,rf,col)];q=rnd.random()
            if L is not None and q<sty.get('L',0) and bk>7:
                lw=ww*rnd.uniform(.36,.5);ld=min(bk-2.5,rnd.uniform(4,8));sx=rnd.choice((-1,1));u=sx*(ww/2-lw/2-.1);v=sd*(dd/2+ld/2-.3)
                parts.append((*off(p.x+nx*o,p.y+ny*o,th,u,v),lw,ld,th,rf,col))
                if q<sty.get('U',0): parts.append((*off(p.x+nx*o,p.y+ny*o,th,-u,v),lw,ld,th,rf,col))
            num[sd]+=2;tot+=1
            if sty.get('row') and L is not None: OCC.add(L)
            b=bld(parts,sty.get('k','house'),None,(name,num[sd]-2) if name else None,sty.get('h',1),add=not(sty.get('row') and L is not None))
            b['door']=(p.x+nx*(hw+sb),p.y+ny*(hw+sb))
            if L is not None and bk>3 and not sty.get('row'):
                OCC.add(L);area(sty.get('lot','garden'),L,a=th)
                for _ in range(rnd.randint(*sty.get('trees',(0,2)))):
                    u,v=rnd.uniform(-ww/2+1.5,ww/2-1.5),sd*(dd/2+rnd.uniform(2.5,bk-1));q=off(p.x+nx*o,p.y+ny*o,th,u,v)
                    if len(parts)==1 or b['g'].distance(Point(q))>2: pt(sty.get('tk','round'),*q,0,rnd.uniform(.55,.95))
                if bk>9 and rnd.random()<sty.get('shed',.25):
                    u=rnd.choice((-1,1))*(ww/2-2);q=off(p.x+nx*o,p.y+ny*o,th,u,sd*(dd/2+bk-2.2))
                    if b['g'].distance(Point(q))>3.5: bld([(*q,3.4,2.8,th,'gable',rnd.choice(PALS['wood']))],'shed',add=False)
            s+=ww+rnd.uniform(*sty['gap'])
    return tot
def infill(poly,cell,rnd,c='lane',ang=None,jit=.1,mind=26,ko=None):
    """split a district polygon into lanes; returns the new roads"""
    o=[]
    for b in getattr(poly,'geoms',[poly]):
        for l in rsplit(b,cell,rnd,jit,ang,mind)[0]:
            l=l.difference(ko) if ko is not None else l
            o+=[road(c,None,list(u.coords),False) for u in getattr(l,'geoms',[l]) if u.length>14]
    return o
def blocks(P,rs):
    """faces of a district boundary P cut by road lines"""
    ls=[P.exterior]+[r['l'] for r in rs];return [b for b in polygonize(unary_union(ls)) if P.buffer(1).contains(b)]
def ell(x,y,rx,ry,n=40,rot=0,w=0,seed=0):
    r=rng_(seed);return Polygon([off(x,y,rot,rx*(1+r.uniform(-w,w))*math.cos(i*2*math.pi/n),ry*(1+r.uniform(-w,w))*math.sin(i*2*math.pi/n)) for i in range(n)])
def blob(p,k=6): return Polygon(smooth(p,k,True)).buffer(0)
def row(kind,l,step,rnd,off_=0,s=(.8,1.1),jit=.4,start=3):
    l=l if hasattr(l,'length') else LineString(l);d=start
    while d<l.length:
        a=l.interpolate(max(0,d-1));b=l.interpolate(min(l.length,d+1));p=l.interpolate(d);th=math.atan2(b.y-a.y,b.x-a.x)
        pt(kind,p.x-math.sin(th)*off_+rnd.uniform(-jit,jit),p.y+math.cos(th)*off_+rnd.uniform(-jit,jit),th,rnd.uniform(*s));d+=step
class Place:
    def __init__(s,n,ux,uy,dx=0,dy=0): s.n=n;s.x=ux*9+dx;s.y=uy*9+dy;s.gates={}
    def w(s,p): return [(s.x+a,s.y+b) for a,b in p]
    def road(s,c,name,p,sm=True,**k): return road(c,name,s.w(p),sm,**k)
    def area(s,k,p,**kw): return area(k,s.w(p) if isinstance(p,list) else affinity.translate(p,s.x,s.y),**kw)
    def b(s,x,y,w,d,a=0,roof='gable',col='#c96f4f',**k):
        x+=s.x;y+=s.y
        b=sq(x,y,w,d,a,roof,col,**k);return b
    def pt(s,k,x,y,r=0,z=1): pt(k,s.x+x,s.y+y,r,z)
    def poi(s,i,n,x,y,d='',lv=1): poi(i,n,s.x+x,s.y+y,d,lv)
    def gate(s,k,x,y): s.gates[k]=(s.x+x,s.y+y)
    def line(s,k,p,sm=False,**kw): lines.append(dict(k=k,l=LineString(smooth(s.w(p),6) if sm else s.w(p)),**kw))
    def label(s,t,x,y,c='dist',**k): labels.append(dict(t=t,x=s.x+x,y=s.y+y,c=c,**k))
def hub2(P,name,x,y,a,L,side,d,look,tr=3):
    """a station where lines meet: the through line, more tracks and island platforms away from the hall; each hall has a look of its own"""
    X,Y=P.x+x,P.y+y;f=lambda u,v:off(X,Y,a,u,v*-side)
    col,rf,roofp=dict(wood=('#7a5b42','gable','#8a6a48'),sea=('#5f93ab','hip','#e9efe9'),old=('#a86a55','hip','#8fa1aa'),des=('#d8bd8a','flat','#c9774f'))[look]
    for v in(12.4,17.0,29.4)[:tr]: rails.append(dict(l=LineString(smooth([f(-L/2-145,0),f(-L/2-92,v*.25),f(-L/2-40,v*.86),f(-L/2-12,v),f(-L/4,v),f(0,v),f(L/4,v),f(L/2+12,v),f(L/2+40,v*.86),f(L/2+92,v*.25),f(L/2+145,0)],6)),w=3.4,n=None,sd=1,br=[],tn=[],hub=name))
    pf=((-5.6,5.4),(6.2,8.2),(23.2,8.2))[:3 if tr>2 else 2]
    for v,w in pf:
        q=rect(*f(0,v),L,w,a);area('platform',q,a=a);OCC.add(q);[pt('lamp',*f(u,v)) for u in np.arange(-L/2+10,L/2-6,16)];[pt('bench',*f(u,v+1.1),a) for u in np.arange(-L/2+20,L/2-10,34)]
    top=max(v for v,_ in pf);bld([(*f(L*.34,top/2-1),4.2,top+12,a,'gable' if look!='des' else 'flat',col)],'footbridge',None,None,2)
    if look=='old':                                   # one arched glass roof over all tracks, a long stone front with two pavilions and a clock
        bld([(*f(-12,8.5),L*.52,38,a,'glass','#bcd3d4')],'station',None,None,3,add=False);bld([(*f(0,-15),62,11,a,rf,col),(*f(-30,-16),13,16,a,'hip',col),(*f(30,-16),13,16,a,'hip',col),(*f(0,-16.5),13,15,a,'dome','#6f8a86')],'station',name,None,3);pt('clockf',*f(0,-25),a);[pt('planter',*f(u,-28),a) for u in(-20,-10,10,20)]
    elif look=='wood':                                # log halls set side by side under one long porch
        for u,l_ in((-L*.24,L*.34),(L*.12,L*.3)): bld([(*f(u,6.2),l_,6.6,a,'gable',roofp)],'canopy')
        bld([(*f(-18,-14.5),24,10,a,'gable',col),(*f(3,-15.5),15,14,a,'gable','#8c6b4b'),(*f(19,-14),17,9,a,'gable',col),(*f(28,-17),7,7,a,'cone','#5f7f55')],'station',name,None,2);[pt('logs',*f(u,-26),a,.7) for u in(-24,-19)];pt('pottedtree',*f(-6,-25));pt('pottedtree',*f(12,-25));pt('fire',*f(24,-27))
    elif look=='sea':                                 # low and white, open on the sea side, a tower to look for the ferry from
        for v,w in pf[1:]: bld([(*f(-6,v),L*.5,w-1.6,a,'flat',roofp)],'canopy')
        bld([(*f(-4,-14.5),34,9.5,a,rf,col),(*f(15,-15.5),9,12,a,'flat','#efe9da'),(*f(24,-14),6.4,6.4,a,'cone','#c96f4f')],'station',name,None,2);[pt('umbrella',*f(u,-25),0,.8) for u in(-16,-10,-4)];[pt('bike',*f(8+i*1.5,-24),a) for i in range(7)];pt('flag',*f(24,-21))
    else:                                             # an arcade round a small court with a well; sails of cloth over the platforms
        for u in np.arange(-L*.36,L*.24,15): bld([(*f(u,6.2),12,7,a,'flat',('#c9774f','#e0b45a','#d9cfae')[int(u*7)%3])],'canopy')
        bld([(*f(-17,-15),16,12,a,'flat',col),(*f(17,-15),16,12,a,'flat',col),(*f(0,-12),20,7,a,'flat','#cbab77'),(*f(-17,-15),7,7,a,'dome','#3f8a92'),(*f(17,-15),5,5,a,'dome','#c9774f')],'station',name,None,2);pt('well',*f(0,-20));pt('palm',*f(-7,-22));pt('palm',*f(8,-22));pt('taps',*f(0,-27),a);pt('camel',*f(28,-26),a)
    yard=rect(*f(0,-30),L*.52+8,14,a);area('plaza' if look!='des' else 'plaza_d',yard,a=a);RES.append(yard.buffer(1));RES.append(rect(*f(0,top/2),L+26,top+18,a));[pt('car' if i%2 else 'car2',*f(-L*.2+i*3.2,-33),a+1.57,1) for i in range(3)]
    poi('train',name,*f(0,-15),d,2)
def station(P,name,x,y,a,L=110,side=1,roof='gable',col='#b5533f',plat=2,d='',w=26):
    """rail runs along angle a through (x,y); building on `side`"""
    X,Y=P.x+x,P.y+y
    for i in range(plat):
        v=side*(5.2) if i==0 else -side*(5.4)
        q=rect(*off(X,Y,a,0,v),L,5,a);area('platform',q,a=a);OCC.add(q)
        for u in np.arange(-L/2+8,L/2-4,14): pt('lamp',*off(X,Y,a,u,v+side*1.6))
        for u in (-L/4,0,L/4): pt('bench',*off(X,Y,a,u,v-side*.8),a)
    bld([(*off(X,Y,a,0,side*13.5),w,10,a,roof,col),(*off(X,Y,a,0,side*13.5),8,13,a,'hip',col)],'station',name)
    bld([(*off(X,Y,a,-L*.18,side*5.4),L*.4,3.4,a,'flat','#8fa1aa')],'canopy')
    if plat>1: bld([(*off(X,Y,a,-L*.18,-side*5.6),L*.4,3.4,a,'flat','#8fa1aa')],'canopy');bld([(*off(X,Y,a,L*.36,0),3.6,14.5,a,'gable','#7d8b94')],'footbridge',None,None,2)
    yard=rect(*off(X,Y,a,0,side*27),w+26,15,a);area('plaza',yard,a=a);RES.append(yard)
    RES.append(rect(X,Y,L+10,24,a))
    poi('train',name,*off(X,Y,a,0,side*14),d,2)
