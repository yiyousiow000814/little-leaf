# the whole sheet (28008 x 17604 m), layout "B+C": the main island grows a cape and a peninsula in the east, 眠风 is three islands round an inner sea, the tropics lie in the south-west.
# reads land0.npz / water0.pkl (the first 18000 x 13500 sheet), writes land.npz / water.pkl
import sys;sys.path.insert(0,'/tmp/h')
from lib import *
import numba as nb,pickle,time
from PIL import ImageDraw
t0=time.time()
NW,NH=4668,2934;TX,TY=-8004,3756;SX,SY=10038,396          # tropics and the old cherry-blossom island are moved as they are
Z0=dict(np.load('land0.npz'));W0=pickle.load(open('water0.pkl','rb'));H0=Z0['H']
G=list(W0['land'].geoms);tro=[g for g in G if g.centroid.x>13000 and g.bounds[1]>10500];sak0=max((g for g in G if 9900<g.centroid.x<13100 and g.centroid.y>11300),key=lambda g:g.area)
main0=[g for g in G if g not in tro and g is not sak0 and not (g.centroid.y>11300 and 9800<g.centroid.x<13300)];print('land parts',len(main0),len(tro))
Y,X=np.mgrid[0:NH,0:NW].astype(np.float32)*6+3
def ras(gs,sh=(NH,NW),ox=0,oy=0,k=6.):
    im=Image.new('L',(sh[1],sh[0]),0);d=ImageDraw.Draw(im)
    for g in gs:
        for u in getattr(g,'geoms',[g]):
            d.polygon([((x-ox)/k,(y-oy)/k) for x,y in u.exterior.coords],fill=1)
            for i in u.interiors: d.polygon([((x-ox)/k,(y-oy)/k) for x,y in i.coords],fill=0)
    return np.asarray(im)>0
def wav(n,per,sd):      # periodic noise along the coast
    g=np.random.default_rng(sd).normal(0,1,n);return ndi.gaussian_filter1d(g,per,mode='wrap')*np.sqrt(per*3.5)
def coast(P0,sd,am=1.,calm=(),wild=()):
    """a drawn outline becomes a coast: bays, points and small teeth, quiet in front of harbours, broken on the open side"""
    P=smooth(P0,10,True);l=LineString(P+[P[0]]);n=int(l.length/14);C=np.array([l.interpolate(i/n,normalized=True).coords[0] for i in range(n)])
    T=np.roll(C,-2,0)-np.roll(C,2,0);T/=np.hypot(T[:,0],T[:,1])[:,None];N=np.stack([T[:,1],-T[:,0]],1);amp=(wav(n,30,sd)*66+wav(n,10,sd+1)*46+wav(n,4.2,sd+2)*21+wav(n,1.8,sd+3)*8)*am;f=np.ones(n)
    for x,y,R in calm: f=np.minimum(f,np.clip(np.hypot(C[:,0]-x,C[:,1]-y)/R-.45,.1,1))
    for x,y,R in wild: f=np.maximum(f,1+.7*np.clip(1.3-np.hypot(C[:,0]-x,C[:,1]-y)/R,0,1))
    g=Polygon(C+N*(amp*ndi.gaussian_filter1d(f,6,mode='wrap'))[:,None]).buffer(0);return max(getattr(g,'geoms',[g]),key=lambda g:g.area)
one=lambda g:max(getattr(g,'geoms',[g]),key=lambda g:g.area)
# ------------------------------------------------ the main island grows: 东岬 (cape) and 南伸半岛 (peninsula)
CAPE=coast([(15500,6700),(15950,6480),(16450,6260),(16950,5980),(17500,5900),(18050,6120),(18480,6600),(18820,7150),(19000,7750),(18780,8350),(18350,8800),(17800,8980),(17250,8720),(16850,8330),(16400,8060),(16020,7900),(15500,7700)],401,.85,calm=((18950,7750,300),(17250,8600,350)),wild=((18600,6700,600),(18300,8900,500)))
PEN=coast([(13500,8500),(13250,9000),(13330,9500),(13150,10050),(13420,10650),(13950,10950),(14480,11200),(14830,11700),(14920,12350),(15350,12850),(15800,13420),(16350,13480),(16720,13000),(16820,12350),(17150,11700),(17050,11100),(16600,10650),(16250,10150),(15900,9650),(15420,9330),(15150,8900),(14600,8500)],431,.9,calm=((16700,10800,350),(14100,11000,350)),wild=((16100,13500,600),(17150,11500,500)))
bigm=max(main0,key=lambda g:g.area);keep=unary_union([Point(16440,5480).buffer(560),Point(15700,8430).buffer(420)])             # the harbours of 东望港 and 盐湾 stay open
add=unary_union([CAPE,PEN]).difference(keep.difference(bigm));m1=one(unary_union([bigm,add]).buffer(14).buffer(-28).buffer(14));m1=unary_union([bigm,Polygon(m1.exterior).intersection(add.buffer(60))]).buffer(1).buffer(-1);m1=Polygon(one(m1).exterior).simplify(.8)
main=[m1]+[g for g in main0 if g is not bigm and not g.intersects(m1)]
# ------------------------------------------------ 眠风
saks=affinity.translate(sak0,SX,SY)
A_=coast([(20680,7520),(20760,7000),(21040,6300),(21380,5650),(21920,5080),(22700,4720),(23500,4600),(24300,4740),(25100,5040),(25720,5500),(26160,6100),(26380,6800),(26340,7350),(26060,7760),(25500,7840),(24900,7760),(24300,7640),(23700,7560),(23100,7700),(22500,7780),(22000,8060),(21480,8200),(20980,8020)],12,.95,calm=((20900,7700,420),(26100,7650,300),(24900,7750,400)),wild=((23400,4600,900),(26300,6400,500)))
B_=coast([(25720,8380),(26180,8200),(26880,8420),(27380,9000),(27640,9700),(27600,10450),(27600,11200),(27320,11950),(26960,12600),(26400,13080),(25800,13200),(25380,12960),(25120,12480),(25200,11950),(25080,11480),(24860,11100),(24790,10500),(24850,9950),(25150,9500),(25480,9080),(25560,8700)],52,.95,calm=((24820,10450,620),(25950,8280,300),(25300,12950,300)),wild=((27500,10000,800),(27200,12200,600)))
C_=coast([(20350,12300),(21100,12400),(22200,12500),(22800,12620),(23220,13120),(23600,13010),(24020,12860),(24420,12720),(24760,12860),(24900,13250),(24820,13780),(24520,14320),(24050,14680),(23430,14800),(23000,14790),(22690,14800),(22050,14780),(21450,14480),(20980,13980),(20500,13400)],92,.9,calm=((23900,12900,650),(23050,14800,520),(24800,13050,250)),wild=((22000,14800,400),(24700,14200,400)))
C_=one(unary_union([C_,saks]).buffer(18).buffer(-36).buffer(18));C_=Polygon(C_.exterior).simplify(1.2);C_=unary_union([C_,saks.intersection(box(0,0,22700,13200))]).buffer(.5).buffer(-.5);C_=Polygon(one(C_).exterior)
A_,B_=Polygon(A_.exterior).simplify(1.2),Polygon(B_.exterior).simplify(1.2)
rk=[]                    # islets: the sea bridges step from one to the next, the rest are for the boats
ISL=[(19680,7780,250,120,.1),(20230,7640,120,80,-.4),(20800,8930,190,110,1.3),(20560,10000,270,150,1.5),(20420,11150,150,230,.1),(23300,9850,240,190,.3),(24000,10700,110,80,.2),(23650,9200,60,44,0),(26230,7990,46,60,0),
     (19350,10100,150,100,.7),(18600,12300,200,120,.5),(19000,13700,90,130,.2),(18000,10350,80,60,0),(12600,12700,170,110,-.3),(12850,13050,60,40,0),(10900,13300,130,80,.4),(9500,12900,70,50,0),(19300,5600,90,60,.3),(27750,8300,60,90,.2),(27800,12300,50,80,0),(22500,15500,150,70,.1),(22820,15620,50,36,0),(24900,15000,60,44,0),(20050,14800,90,60,.4),(17500,13900,60,90,.3),(20350,5200,70,50,0),(5200,14900,80,60,.2),(10300,15800,110,70,.5)]
for x,y,a,b,t in ISL:
    rr=random.Random(int(x+y));g=Polygon(smooth([(a*rr.uniform(.72,1.2)*math.cos(q),b*rr.uniform(.72,1.2)*math.sin(q)) for q in np.linspace(0,6.283,13)[:-1]],6,True)).buffer(0);rk.append(affinity.translate(affinity.rotate(g,t,origin=(0,0),use_radians=True),x,y))
JPI=[A_,B_,C_];jpr=[g for g in rk if g.centroid.x>19900 and 7000<g.centroid.y<15900 and g.centroid.x<27900];base=unary_union(JPI)
for g in list(rk):
    if g.distance(base)<25 or any(g.distance(q)<40 for q in main): print('islet too near',[round(v) for v in g.centroid.coords[0]],round(g.distance(base)))
print('A %.1f B %.1f C %.1f main %.1f (was %.1f) km2'%tuple(g.area/1e6 for g in(A_,B_,C_,m1,bigm)),'islands bounds',[round(v) for v in base.bounds],'gap',round(base.distance(m1)))
# ------------------------------------------------ distances to the shore
trn=[affinity.translate(g,TX,TY) for g in tro];LAND=MultiPolygon(main+JPI+rk+trn);mi=ras(JPI+jpr);mI=ras(JPI);D=ndi.distance_transform_edt(mi).astype(np.float32)*6
ml=ras(main+JPI+rk+trn);sdn=(ndi.distance_transform_edt(~ml)-ndi.distance_transform_edt(ml)).astype(np.float32)*6
mm=ras(main);m0=ras(main0);dmain=ndi.distance_transform_edt(~mm).astype(np.float32)*6;doth=ndi.distance_transform_edt(~(ml&~mm)).astype(np.float32)*6
sd=sdn.copy();same=ndi.distance_transform_edt(~(mm^m0)).astype(np.float32)*6;w=(np.clip(1.6-dmain/250,0,1)*(doth>dmain)*np.clip(same/200-1,0,1))[:2250,:3000];sd[:2250,:3000]=sdn[:2250,:3000]*(1-w)+Z0['sd']*w
s_=lambda x,a,b:sst(x,a,b).astype(np.float32)
exec(open('terrain.py').read().split("t0=time.time()\n",1)[1].split("K=1000/6.",1)[0].replace("cache=True",""))       # erode()
H=np.full((NH,NW),1.2,np.float32);H[:2250,:3000]=np.where(m0[:2250,:3000]|(dmain[:2250,:3000]<200),H0,1.2)
# ------------------------------------------------ ground of the new land on the main island
q0,q1,r0,r1=int(5200/6),int(13900/6),int(12600/6),int(19300/6);Q=(slice(q0,q1),slice(r0,r1));XX,YY=X[Q],Y[Q];sh=XX.shape;DD=np.maximum(-sdn[Q],0);gq=lambda x,y,rx,ry:np.exp(-(((XX-x)/rx)**2+((YY-y)/ry)**2)).astype(np.float32)
n1=fbm(sh,230,5,611);n2=fbm(sh,90,5,612);n3=fbm(sh,120,5,613,ridged=True)
h=6+30*(1-np.exp(-DD/600))+22*np.clip(n1,-.4,1)*s_(DD,60,600)+10*n2*s_(DD,60,400)
h+=(gq(17750,6750,700,360)*120+gq(18150,8250,420,380)*75+gq(16500,7050,520,360)*70)*(1+.55*n3+.35*n2)                                    # the back of the cape
h+=(gq(14250,9950,620,520)*150+gq(15200,10700,520,460)*105+gq(15900,11900,430,700)*130+gq(14150,9150,500,300)*55)*(1+.6*n3+.35*n2)         # the ridge of the peninsula
h=np.where(DD<130,5+(h-5)*s_(DD,-10,130),h)
PADM=[(16950,8000,420,300,14),(18450,7500,330,250,16),(13950,10560,300,230,15),(16350,10900,330,260,14),(15950,12950,260,220,22),(14950,9750,360,260,38)];pad=np.zeros(sh,np.float32)
for x,y,rx,ry,z in PADM:
    q=np.clip(1.75-np.hypot((XX-x)/rx,(YY-y)/ry)+n2*.2+n1*.35,0,1);q=q*q*(3-2*q)*np.clip(DD/70,0,1);h=h*(1-q*.92)+(z+5*n2)*q*.92;pad=np.maximum(pad,q)
m=(.25+np.clip(h/200,0,.6))*(1-pad)*np.clip(DD/160-.35,0,1);z=erode((np.maximum(h,1.5)/6).astype(np.float64),np.clip(m,0,1).astype(np.float64),420000,9);h=np.maximum((z*6).astype(np.float32),1.4)
seam=bigm.exterior.intersection(m1.buffer(-25));ls=[g for g in getattr(seam,'geoms',[seam]) if g.geom_type=='LineString' and g.length>4];im=Image.new('L',(NW,NH),0);dd=ImageDraw.Draw(im)
for g in ls: dd.line([(x/6,y/6) for x,y in g.coords],fill=1,width=2)
ds=ndi.distance_transform_edt(np.asarray(im)==0).astype(np.float32)[Q]*6;ins=ras([bigm])[Q];stay=np.ones(sh,np.float32)
for x,y,R in((15650,8430,480),(16350,5480,560)): stay*=1-np.clip(1.5-np.hypot(XX-x,YY-y)/R,0,1)
kw=np.where(ins,np.maximum(s_(ds,40,560),1-stay),0);old=np.zeros(sh,np.float32);_o=H0[q0:min(q1,2250),r0:min(r1,3000)];old[:_o.shape[0],:_o.shape[1]]=_o
H[Q]=np.where(mm[Q],np.maximum(h*(1-kw)+old*kw,1.2),H[Q]);print('new coast',round(time.time()-t0))
# ------------------------------------------------ ground of 眠风
y0,y1,x0,x1=int(4400/6),int(15300/6),int(19900/6),int(27990/6);Q=(slice(y0,y1),slice(x0,x1));XX,YY,DD=X[Q],Y[Q],D[Q];sh=XX.shape
n1=fbm(sh,230,5,301);n2=fbm(sh,90,5,302);n3=fbm(sh,120,5,303,ridged=True)
MT=(23150,5780);R=np.hypot((XX-MT[0])*.94,(YY-MT[1])*1.06);R=R*(1+.07*n1*s_(R,200,1500)+.03*n2*s_(R,150,900));an=np.arctan2(YY-MT[1],XX-MT[0])
cone=690*np.clip(1-R/2250,0,1)**1.75;fur=np.abs(np.sin(an*13+n1*3+R/700))**.7*np.abs(np.sin(an*23+n2*2));cone*=1-.07*fur*s_(R,260,900)*s_(1900-R,0,700)*(.5+.8*np.clip(n1+.3,0,1));cone-=34*np.exp(-(R/80)**2)
h=5+32*(1-np.exp(-DD/600))+24*np.clip(n1,-.4,1)*s_(DD,80,700)+11*n2*s_(DD,60,400)
h=h+cone
up=gq(24500,5450,650,420)*150+gq(21850,5750,420,520)*75                                                # shoulders of the mountain
h+=up*(1+.6*n3+.35*n2)
h+=(gq(25900,5950,360,420)*120+gq(24150,6900,260,260)*70)*(1+.6*n3+.35*n2)                                 # maple hills round 枫林城
h+=(gq(26900,11500,430,700)*170+gq(26950,12350,360,360)*90+gq(26900,9900,380,330)*85+gq(25150,9720,260,200)*45)*(1+.55*n3+.4*n2)         # cedar ridge of the city island
h+=(gq(22350,13950,560,360)*120+gq(23250,14000,480,300)*105+gq(24500,13950,260,300)*60)*(1+.55*n3+.4*n2)     # the hills behind the terraces
h=np.where(DD<130,6+(h-6)*s_(DD,-10,130),h)
PAD=[(24800,6700,840,640,22),(25330,10440,560,820,10),(23880,13260,560,400,8),(25760,11930,640,540,17),(21900,6330,330,290,205),(26450,9250,480,400,32),(23050,6950,440,200,74),(26320,10900,330,420,24),(21350,7600,420,300,15),(24350,14330,240,200,30)]
pad=np.zeros(sh,np.float32)
for x,y,rx,ry,z in PAD:
    q=np.clip(1.75-np.hypot((XX-x)/rx,(YY-y)/ry)+n2*.34+n1*.75,0,1);q=q*q*(3-2*q)*np.clip(DD/70,0,1);tilt=z+(5 if z<40 else 9)*n2;h=h*(1-q*.94)+tilt*q*.94;pad=np.maximum(pad,q)
h+=gq(25570,11790,120,105)*27*np.clip(1.3-np.hypot((XX-25570)/150,(YY-11790)/130),0,1)**.5              # the castle mound of 白鹤城
h=np.where(ras(jpr)[Q],4+22*(1-np.exp(-DD/60))*(1+.5*n2),h)
m=(np.clip(cone/500,0,.5)*(.35+.9*np.clip(n1+.35,0,1))+np.clip(up/300,0,1)+.3)*(1-pad)*np.clip(DD/160-.35,0,1);z=erode((np.maximum(h,1.5)/6).astype(np.float64),np.clip(m,0,1).astype(np.float64),1000000,5);he=(z*6).astype(np.float32);bl=.6*s_(1900-R,0,700);h=he*(1-bl)+np.maximum(h,1.5)*bl;h=np.maximum(h,1.4);print('eroded',round(time.time()-t0))
seam=saks.exterior.intersection(C_.buffer(-70));ls=[g for g in getattr(seam,'geoms',[seam]) if g.length>4];im=Image.new('L',(NW,NH),0);dd=ImageDraw.Draw(im)                # the old island stays as it is and runs out into the new land
for g in ls: dd.line([(x/6,y/6) for x,y in g.coords],fill=1,width=2)
ds=ndi.distance_transform_edt(np.asarray(im)==0).astype(np.float32)[Q]*6;ins=ras([saks])[Q];kw=s_(ds,70,520)*ins
OLD=np.zeros((NH,NW),np.float32);a0,b0,a1,b1=9900//6,11340//6,13110//6,13470//6;OLD[b0+SY//6:b1+SY//6,a0+SX//6:a1+SX//6]=H0[b0:b1,a0:a1];h=h*(1-kw)+OLD[Q]*kw
H[Q]=np.where(mi[Q],np.maximum(h,1.2),H[Q])
bt=[min(g.bounds[0] for g in tro)-300,min(g.bounds[1] for g in tro)-200,max(g.bounds[2] for g in tro)+300,max(g.bounds[3] for g in tro)+200];ta,tb,tc,td=int(bt[0]/6),int(bt[1]/6),min(3000,int(bt[2]/6)),min(2250,int(bt[3]/6));ix,iy=TX//6,TY//6
msk=ras(tro)[tb:td,ta:tc];cut=H0[tb:td,ta:tc];q=(slice(tb+iy,td+iy),slice(ta+ix,tc+ix));H[q]=np.where(msk,cut,H[q]);print('tropics at',[round(v+(TX,TY)[i%2]) for i,v in enumerate(bt)])
oth=ras([g for g in rk if g not in jpr]);H=np.where(oth,4+20*(1-np.exp(np.minimum(sdn,0)/60))*(1+.5*fbm((NH,NW),30,3,77)),H)
# ------------------------------------------------ rivers and the lake
LK=affinity.translate(Polygon(smooth([(26520,10160),(26600,10020),(26760,9960),(26900,10010),(27020,9980),(27130,10080),(27160,10230),(27070,10350),(26950,10400),(26830,10380),(26700,10440),(26560,10350)],8,True)).buffer(0),-120,0)
ISR=[('枫川',[(23900,5950),(24180,6010),(24420,5960),(24580,6020),(24690,6120),(24700,6300),(24740,6480),(24830,6650),(24910,6800),(24960,6980),(25000,7170),(25080,7360),(25060,7560),(25120,7900)],8,30),
('湖川',[(27000,10280),(27130,10380),(27220,10540),(27360,10640),(27480,10610),(27800,10660)],12,20),
('雾川',[(23800,6420),(23640,6620),(23420,6850),(23180,6900),(22970,6940),(22760,7030),(22540,7030),(22360,7130),(22250,7300),(22190,7520),(22060,7680),(22000,7900),(21950,8250)],7,24),
('雪川',[(22550,5560),(22330,5700),(22240,5940),(22270,6180),(22180,6440),(22020,6640),(21740,6720),(21560,6600),(21330,6620),(21150,6560),(20950,6480),(20700,6400)],7,18),
('星川',[(26760,11120),(26560,11200),(26330,11130),(26140,11060),(25960,10990),(25760,10900),(25590,10820),(25400,10830),(25200,10810),(25000,10840),(24600,10860)],7,26)]
rl=[(p,w) for p,w in W0['rl'][:7]];rp=list(W0['rivers'][:7]);_i=[k for k,(p,w) in enumerate(W0['rl']) if p[0][0]>12100 and p[0][1]>11900];print('old sakura stream',_i)
rl=[];rp=[]
for k,(p,w) in enumerate(W0['rl']):
    if k in _i: rl.append(([(x+SX,y+SY) for x,y in p],w));rp.append(affinity.translate(W0['rivers'][k],SX,SY))
    else: rl.append((p,w));rp.append(W0['rivers'][k])
def bed(p,w0,w1,am=1.):
    P=smooth(p,8);l=LineString(P);n=int(l.length/26);pt=[]
    for i in range(n+1):
        s=i/n*l.length;a=l.interpolate(s);b=l.interpolate(s+4);t=math.atan2(b.y-a.y,b.x-a.x);o=am*min(1,min(i,n-i)/6)*(9*math.sin(s/95+p[0][0])+5*math.sin(s/41+p[0][1]));pt.append((a.x-math.sin(t)*o,a.y+math.cos(t)*o))
    p=np.array(pt);return p,w0+(w1-w0)*np.linspace(0,1,len(p))
def carve9(p,w,Q,land):
    pc=ndi.percentile_filter(H[::3,::3],25,13);zz=pc[np.clip((p[:,1]/18).astype(int),0,pc.shape[0]-1),np.clip((p[:,0]/18).astype(int),0,pc.shape[1]-1)]
    b=np.maximum(np.minimum.accumulate(zz)-3,.5);b=ndi.gaussian_filter1d(b,3);im=Image.new('I',(NW,NH),0);dd=ImageDraw.Draw(im)
    for i in range(len(p)-1): dd.line([tuple(p[i]/6),tuple(p[i+1]/6)],fill=i+1,width=1)
    a=np.asarray(im)[Q];dq,ii=ndi.distance_transform_edt(a==0,return_indices=True);k=a[ii[0],ii[1]]-1;bb=b[k];ww=w[k]/2;dq=dq*6;wall=20+ww*.9;hh=H[Q];t=np.clip((dq-ww-3)/(wall+np.abs(hh-bb)*1.3),0,1);t=t*t*(3-2*t);H[Q]=np.where((dq<700)&land[Q],bb+(hh-bb)*t,hh)
QB={'枫川':(23500,5500,25900,8300),'湖川':(26700,9700,27990,11200),'雾川':(21400,5900,24500,8600),'雪川':(20200,5000,23100,7300),'星川':(24000,10100,27400,11700)}
for n,p,w0_,w1_ in ISR:
    p,w=bed(p,w0_,w1_);u=QB[n];carve9(p,w,(slice(u[1]//6,u[3]//6),slice(u[0]//6,u[2]//6)),mi);sea=[i for i in range(8,len(p)) if sd[min(NH-1,int(p[i][1]/6)),min(NW-1,int(p[i][0]/6))]>4]
    if sea: p=p[:sea[0]+3];w=w[:sea[0]+3]
    rl.append(([tuple(v) for v in p],list(w)));rp.append(unary_union([LineString(p[i:i+2]).buffer((w[i]+w[i+1])/4) for i in range(len(p)-1)]).simplify(.3))
lm=ras([LK]);b=ndi.binary_dilation(lm,iterations=3)&~lm;zl=float(np.percentile(H[b],20));dl=ndi.distance_transform_edt(~lm).astype(np.float32)*6;t=np.clip(dl/110,0,1);t=t*t*(3-2*t);H=np.where(dl<110,zl+(H-zl)*t,H);print('lake at',round(zl))
H=np.where(ras(JPI+rk+trn),np.maximum(H,1.2),H);g_=ndi.gaussian_filter(H,.7);H[:]=np.where((mm|(dmain<150))&(same>30),H,g_)
# ------------------------------------------------ masks
out={}
for k in('des','sak','M','elf','pads','gh','west','midf'):
    a=np.zeros((NH,NW),np.float32);v=Z0[k];a[:2250,:3000]=np.where(m0[:2250,:3000]|(dmain[:2250,:3000]<doth[:2250,:3000]),v,0)
    if k=='sak': a[:]=0;a[b0+SY//6:b1+SY//6,a0+SX//6:a1+SX//6]=v[b0:b1,a0:a1]
    if k in('midf','gh','M'): a[q]=np.maximum(a[q],v[tb:td,ta:tc])
    out[k]=a
# the desert thins out towards the sea on the cape; the peninsula in the south is green
dc=np.where(mm,Z0['des'].max()*0,0).astype(np.float32);_d=out['des'].copy();_f=ndi.gaussian_filter(np.where(m0,_d,0),60)/np.maximum(ndi.gaussian_filter(m0.astype(np.float32),60),.02);new=mm&~m0;out['des']=np.where(new,np.clip(_f*np.clip(1.25-(X-15800)/1500,0,1)*np.clip(1.2-(Y-8700)/600,0,1),0,1),_d);out['des']=np.where(mm&(same<500),ndi.gaussian_filter(out['des'],8),out['des'])
_kw=np.zeros((NH,NW),np.float32);_kw[Q]=kw;out['sak']=np.where(mi,out['sak']*np.clip(_kw*1.2+.1,0,1),0).astype(np.float32)
sakn=np.exp(-(((X-22700)/900)**2+((Y-13500)/900)**2));out['sak']=np.maximum(out['sak'],(mI&ras([C_]))*sakn*.5).astype(np.float32)
out['M'][Q]=np.where(mi[Q],np.maximum(out['M'][Q],s_(H[Q],110,420)*.9),out['M'][Q]);out['pads'][Q]=np.maximum(out['pads'][Q],pad*mi[Q])
out['jp']=(mi*1).astype(np.float32);out['own']=np.where(m0|((dmain<doth*.8)&(same>200)),1,0).astype(np.float32);out['new']=new.astype(np.float32)
lk=np.full((NH,NW),8000,np.float32);lk[:2250,:3000]=Z0['lk'];lk=np.minimum(lk,ndi.distance_transform_edt(~lm).astype(np.float32)*6-ndi.distance_transform_edt(lm).astype(np.float32)*6)
np.savez('land.npz',H=H.astype(np.float32),sd=sd.astype(np.float32),lk=lk,**out);LAND=unary_union([g.buffer(0) for g in LAND.geoms]);pickle.dump(dict(land=LAND,lakes=MultiPolygon(list(W0['lakes'].geoms)+[LK]),rivers=rp,rl=rl,jriv=dict(zip([n for n,*_ in ISR],range(len(rl)-len(ISR),len(rl)))),JPI=JPI,isle=C_,trn=trn,m1=m1,islets=rk),open('water.pkl','wb'))
L=shade(H/6,1.);c=ramp(H,[(0,'#c9d7a0'),(60,'#a9c583'),(250,'#8fae74'),(420,'#a59f94'),(520,'#f2f5f7'),(1200,'#ffffff')]);c=c*(1-out['des'][...,None]*.6)+np.array([226,196,146])*out['des'][...,None]*.6;c=c*np.clip(L,.45,1.25)[...,None];c[sd>0]=(110,180,200);im=Image.fromarray(np.clip(c,0,255).astype(np.uint8));d=ImageDraw.Draw(im)
for g in rp+list(W0['lakes'].geoms)+[LK]:
    for u in getattr(g,'geoms',[g]): d.polygon([(x/6,y/6) for x,y in u.exterior.coords],fill=(80,150,190))
im.save('/tmp/nt.png');im.resize((1868,1174)).save('/tmp/nt_s.png');im.crop((3280,720,4668,2560)).save('/tmp/nt_i.png');im.crop((2050,850,3300,2330)).save('/tmp/nt_e.png');print('done',round(time.time()-t0),H.max())
