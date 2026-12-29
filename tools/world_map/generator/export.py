# world.pkl + land.npz -> site/ (height.png, land.jpg, sea.jpg, veg.png, world.json)
from wl import *
from shapely.strtree import STRtree as STRtree9;from shapely.geometry import box
import wl;_two=wl._two;_jp=Z['jp']
from PIL import ImageDraw
from skimage import measure
import os
os.makedirs('site',exist_ok=True)
os.system('python3 terrain.py > t.log 2>&1; tail -1 t.log');HF=np.load('hf.npy')
W=pickle.load(open('world.pkl','rb'));W['roads'][:]=[r for r in W['roads'] if r['c']!='ghost' or '没有这条街' in str(r.get('n'))]                      # roads that were taken out leave nothing
roads,rails,blds,areas,pts_,lines,pois,labels=[W[k] for k in('roads','rails','blds','areas','pts','lines','pois','labels')]
exec(open('/tmp/h/relief.py').read());H=np.maximum(HF,0).astype(np.float32);SHP=H.shape;des,sak,M,elf,west,midf,gh=[Z[k] for k in('des','sak','M','elf','west','midf','gh')];lk=Z['lk']
Yg,Xg=np.mgrid[0:SHP[0],0:SHP[1]].astype(np.float32)*6
gh=np.exp(-((((Xg-11680)*.8+(Yg-11740)*.6)/330)**2+((-(Xg-11680)*.6+(Yg-11740)*.8)/170)**2)).astype(np.float32)*np.clip(.75+fbm(SHP,30,4,97)*.9,0,1)
sak=sak*((Xg>19700)&(Yg>11600)&(Xg<23400))
ga=lambda x,y,rx,ry:np.exp(-(((Xg-x)/rx)**2+((Yg-y)/ry)**2))
# ---------------- height: 16 bit, 0.05 m steps, 12 m grid
_vy,_vx=np.mgrid[0:H.shape[0],0:H.shape[1]];_vx=_vx*6.+3-8300;_vy=_vy*6.+3-2500;_vr=np.hypot(_vx/262,_vy/192);_t=np.clip((_vr-1.42)/.75,0,1);_t=_t*_t*(3-2*_t);_u=np.clip((_vr-1)/.42,0,1);_wall=440+_vr.clip(0,1)*8+68*_u*_u*(3-2*_u)   # the hidden valley: a round floor at 440 to 448 m, walls about 65 m
_m=_vr<2.2;H=np.where(_m,_wall*(1-_t)+H*_t,H)
_l9,_n9=ndi.label(SD>=0);_s9=ndi.sum(SD>=0,_l9,range(1,_n9+1))*36;_SD0=SD;SD=np.where(np.isin(_l9,[i+1 for i in range(_n9) if _s9[i]<1e4]),-1,SD)      # pools of a few cells are not sea
h12=ndi.gaussian_filter(H,.8)[::2,::2];_dq=np.clip(np.round(np.maximum(0,-ndi.gaussian_filter(np.where(SD<0,0,HF),.8))[::2,::2]*2),0,255);_dq=np.where((SD[::2,::2]>=0)&(_dq<1),1,np.where(SD[::2,::2]<0,0,_dq));_w9,_m9=ndi.label(_dq>0,np.ones((3,3)));_dq=np.where(np.isin(_w9,1+np.flatnonzero(np.bincount(_w9.ravel(),minlength=_m9+1)[1:]<70)),0,_dq);q=np.clip(np.round(h12*20),0,65535).astype(np.uint16);Image.fromarray(np.dstack([(q>>8).astype(np.uint8),(q&255).astype(np.uint8),_dq.astype(np.uint8)])).save('site/height.png');SD=_SD0
# ---------------- ground colour without shading
h=H/1000;c=ramp(h,[(0,'#c3cf98'),(.03,'#bcd08f'),(.12,'#abc683'),(.26,'#95b374'),(.38,'#93a07a'),(.5,'#a5a18f'),(.64,'#b2aca0'),(1.1,'#c2bcb2')])
n1=fbm(SHP,255,6,41);n2=fbm(SHP,40,4,43);c=mix(c,np.broadcast_to(hexc('#d5cf97'),c.shape),sst(n1,-.1,.5)*sst(.3-h,0,.15)*.55);c=mix(c,np.broadcast_to(hexc('#8fb573'),c.shape),sst(n2,.05,.5)*sst(.3-h,0,.2)*.35)
c=mix(c,ramp(h+n2*.03,[(0,'#ecd6a2'),(.1,'#e8c98d'),(.18,'#daae7c'),(.3,'#c28a5e'),(.45,'#a47a5f')]),des)
rock=sst(ndi.gaussian_filter(SLOPE,1),.55,1.0)*(1-des*.6);c=mix(c,np.broadcast_to(hexc('#b3ac9c'),c.shape),rock*.75);_rk=sst(h,.3,.42)*(1-des);c=mix(c,np.broadcast_to(hexc('#a9b184'),c.shape),_rk*sst(n2,.02,.35)*(1-sst(SLOPE,.8,1.15))*.7);c=mix(c,np.broadcast_to(hexc('#c9c2b1'),c.shape),_rk*sst(-n2,.05,.4)*.5)      # bare mountain: scree, rock and thin grass in patches, not one grey sheet
sv=ga(1240*9+290,335*9+30,560,720)+ga(1200*9,262*9,900,500)*.8+ga(1575*9+60,345*9,900,700)*.55+ga(1130*9,108*9,700,500)*.5+ga(900*9,162*9,600,500)*.6+ga(1390*9,262*9,900,600)*.7
snow=np.clip(sst(h+fbm(SHP,40,4,51)*.07-(SLOPE-.55).clip(0)*.35,.46,.56)*(1-des)+sst(sv+n2*.12,.38,.62)*(1-sst(SLOPE,.9,1.3)*.8),0,1);c=mix(c,np.broadcast_to(hexc('#f6f9fb'),c.shape),snow*.96)
# no sand between houses: grass reaches 12 m round them and round the streets of a town
_im=Image.new('L',(SHP[1]//1,SHP[0]//1));_dr=__import__('PIL.ImageDraw',fromlist=['x']).Draw(_im)
for b in blds:
    if b['k'] not in('funaya','lighthouse','stilt','tent'):
        for u in getattr(b['g'],'geoms',[b['g']]): _dr.polygon([(x/6,y/6) for x,y in u.exterior.coords],fill=1,outline=1)

for a in areas:                                            # no beach on the land side of a sea wall
    if a.get('shore'):
        for u in getattr(a['g'].buffer(9),'geoms',[a['g'].buffer(9)]): _dr.polygon([(x/6,y/6) for x,y in u.exterior.coords],fill=1,outline=1)
_hm=np.asarray(_im)>0;_hd=ndi.distance_transform_edt(~_hm).astype(np.float32)*6;_ns=ndi.gaussian_filter(1-sst(_hd,8,22),1.2)
_rg9=((SD<0)&(HF>=0)).astype(np.float32);_ch9=ndi.gaussian_filter(np.maximum(HF,0)*_rg9*(SD>-60),6)/np.maximum(ndi.gaussian_filter(_rg9*(SD>-60),6),.01);_cl9=1-sst(_ch9,12,20)          # no sand on top of a sea cliff
c=mix(c,np.broadcast_to(hexc('#ecdcae'),c.shape),_cl9*sst(SD,-60,-14)*(1-sst(h,.02,.06))*(1-snow)*(1-_ns));c=mix(c,np.broadcast_to(hexc('#dccbb0'),c.shape),sak*.3)
c=mix(c,np.broadcast_to(hexc('#7fa368'),c.shape),np.clip(elf*1.3-.25,0,.6))
exec(open('zones.py').read());_zn=fbm(SHP,46,4,77);ZT=dict(gold='#dcc573',marsh='#93b489',heath='#b3b17c',clover='#a6cf78',maple='#cfae72',birch='#c2d093',bloom='#d3d48f',wood='#8fb274',bamboo='#8db866');ZM={}
_bt=W['bt'];_ur=Image.new('L',(SHP[1],SHP[0]),0)
for a in areas:
    if a['k']=='urban':
        for u in getattr(a['g'],'geoms',[a['g']]): ImageDraw.Draw(_ur).polygon([(x/6,y/6) for x,y in u.exterior.coords],fill=1)
_ur=ndi.gaussian_filter(np.asarray(_ur).astype(np.float32),3);_zk=(1-sst(_ur,.2,.7))*(1-sst(des,.15,.4))*(1-sst(snow,.2,.5))*(h<.46)*(SD<-24)*(1-sst(elf,.35,.6))
for z in ZN:
    m=(zmask(z,Xg,Yg,_zn)*_zk*(1-sst(SLOPE,.16,.26) if z[0]=='marsh' else 1)).astype(np.float32);ZM[z[0]]=np.maximum(ZM.get(z[0],0),m)
v0_=fbm(SHP,14,3,88)*.6
for k_,m in ZM.items(): c=mix(c,np.broadcast_to(hexc(ZT[k_]),c.shape),m*(.62 if k_ not in('wood','clover') else .45)*(.82+.3*n2.clip(-.6,.6)))
_hp=ZM['heath'];c=mix(c,np.broadcast_to(hexc('#a888a0'),c.shape),_hp*sst(n2+v0_,-.05,.4)*.42);c=mix(c,np.broadcast_to(hexc('#8f8a58'),c.shape),_hp*sst(-n2-v0_,.0,.45)*.35)
_lc9=np.clip(ndi.gaussian_filter(c,(.7,.7,0)),0,255);Image.fromarray(_lc9.astype(np.uint8)).save('site/land.jpg',quality=88)
_ll,_ln=ndi.label(SD<0);_la=ndi.sum(SD<0,_ll,range(1,_ln+1))*36;_bg=np.isin(_ll,[i+1 for i in range(_ln) if _la[i]>4e5]);_sb=ndi.distance_transform_edt(~_bg)*6/9;_ss=ndi.distance_transform_edt(~((SD<0)&~_bg)|_bg)*6/9
dp=ndi.gaussian_filter((np.where(_bg,SD/9,_sb)*np.where(SD<0,1,1-.93*np.exp(-(_ss/24)**1.3))).astype(np.float32),4)+fbm(SHP,180,5,61)*14;np.save('dp.npy',dp);s_=ramp(dp[::2,::2],[(0,'#aee0d9'),(10,'#8ed0d3'),(32,'#6cbacb'),(80,'#519fbb'),(170,'#3e87a9'),(330,'#307095')]);s_=mix(s_,np.broadcast_to(hexc('#7cc3cb'),s_.shape),gh[::2,::2]*.7);_h,_w=s_.shape[:2];_e=np.minimum.outer(np.minimum(np.arange(_h),np.arange(_h)[::-1]),np.full(_w,1e9));_e=np.minimum(_e,np.minimum(np.arange(_w),np.arange(_w)[::-1])[None]);_e=np.clip(_e*12/1000,0,1)[...,None];_e=_e*_e*(3-2*_e);_ed9=np.minimum.outer(np.minimum(np.arange(_h),np.arange(_h)[::-1]),np.full(_w,1e9));_ed9=np.minimum(_ed9,np.minimum(np.arange(_w),np.arange(_w)[::-1])[None])*12.;_cd9=np.maximum(np.where(_bg,SD,0),0)[::2,::2];_e=1-(1-_e)*(_cd9/(_cd9+_ed9+1))[...,None];s_=s_*_e+np.array([0x30,0x70,0x95])*(1-_e);
for m in MOUTHS:                              # river water spreading out and thinning into the sea
    x,y=m['g1'];x0,y0=m['g0'];d=math.dist((x,y),(x0,y0));ux,uy=(x-x0)/d,(y-y0)/d;dx,dy=Xg[::2,::2]-x,Yg[::2,::2]-y;a=dx*ux+dy*uy;b=-dx*uy+dy*ux;R=m['w']*3.2+30;pl=np.exp(-(np.where(a>0,a/(R*1.5),a/(R*2)))**2-(b/(R*.8+np.maximum(a,0)*.45))**2);s_=mix(s_,np.broadcast_to(hexc('#7fc4d0'),s_.shape),pl.astype(np.float32)*.8)
Image.fromarray(np.clip(s_,0,255).astype(np.uint8)).save('site/sea.jpg',quality=96,subsampling=0)
exec(open('mouthfix.py').read())
_GR=pickle.load(open('/tmp/h/grown.pkl','rb')) if os.path.exists('/tmp/h/grown.pkl') else None        # new land beside streets and houses at a wide river mouth (headland.py)
if _GR is not None:
    RIVS=[g.difference(_GR) if g.intersects(_GR) else g for g in RIVS];_RK={i:[g.difference(_GR) if g.intersects(_GR) else g for g in v] for i,v in _RK.items()}
    for s_ in SEAM: s_['g']=s_['g'].difference(_GR) if s_['g'].intersects(_GR) else s_['g']
_LO=LAND;LAND=pickle.load(open('/tmp/h/coastN.pkl','rb')) if os.path.exists('/tmp/h/coastN.pkl') else LAND        # shores with a natural line (coastnat.py)
if CUTS:                                                 # the natural shore was drawn before the brooks found their way: it opens for every one of them, with round corners
    _cu=unary_union(CUTS);_cz=unary_union([c.buffer(14) for c in CUTS]);_nl=LAND.difference(_cu);_ne=_nl.intersection(_cz);_ne=_ne.difference(_ne.buffer(-2.4,quad_segs=8).buffer(2.42,quad_segs=8)).intersection(_cu.buffer(5)).buffer(0);LAND=make_valid(_nl.difference(_ne));LAND=unary_union([g for g in getattr(LAND,'geoms',[LAND]) if g.geom_type=='Polygon' and g.area>40])
exec(open('notch.py').read())
_smr=0
for _i,_g in enumerate(RIVS):                            # a wide river has no steps in its banks where two stretches of it meet
    if _g.is_empty or _g.area<15000: continue
    _c=_g.buffer(-4).buffer(4.1).intersection(_g);_d=_c.buffer(5,quad_segs=8).buffer(-5,quad_segs=8).difference(_g);_ad=[u for u in getattr(_d,'geoms',[_d]) if u.geom_type=='Polygon' and .3<u.area<70]
    if _ad: _u=unary_union([_g.buffer(.02)]+[u.buffer(.05) for u in _ad]);RIVS[_i]=_u;_smr+=len(_ad)
print('steps in river banks smoothed',_smr)
def _needles(L):                                         # no needle of land and no crack of water on a natural shore; walls, piers, houses, streets and the mouths of streams stay as built
    L=L.buffer(0);P_=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>6];keep=STRtree([a['g'] for a in areas if a['k'] in('quay','pier','mole','dam','asphalt','deck','plaza')]+[b['g'] for b in blds]+[r['l'] for r in roads if r['c']!='ghost']+[l['l'] for l in lines if l['k'] in('brook','canal','drain','ditch','lowwall','stonewall')]+[g for g in RIVS]);n=[0,0]
    sp=[u for u in P_(L.difference(L.buffer(-3,quad_segs=6).buffer(3.05,quad_segs=6))) if not len(keep.query(u,predicate='dwithin',distance=7))];cr=[u for u in P_(L.buffer(3,quad_segs=6).buffer(-3.05,quad_segs=6).difference(L)) if not len(keep.query(u,predicate='dwithin',distance=7))]
    if sp: L=L.difference(unary_union([u.buffer(.06) for u in sp]))
    if cr: L=unary_union([L]+[u.buffer(.06) for u in cr])
    print('needles',len(sp),'cracks',len(cr));return MultiPolygon([u for u in getattr(L.buffer(0),'geoms',[L]) if u.geom_type=='Polygon' and u.area>30])
from shapely.strtree import STRtree
LAND=_needles(LAND);_cb=box(25828,10922,25853,10947);_cp9=LAND.intersection(_cb);_cq=_cp9.difference(_cp9.buffer(-3.5).buffer(3.6)).intersection(_cb.buffer(-4));LAND=LAND.difference(_cq.buffer(.05));LAND=LAND.difference(LineString([(16366,5566),(16378,5576),(16385,5589),(16397,5597),(16408,5614)]).buffer(1).buffer(4.2));LAND=unary_union([Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>1500]) for p in getattr(LAND,'geoms',[LAND])]);LAND=LAND if LAND.geom_type=='MultiPolygon' else MultiPolygon([LAND]);_pl=prep(LAND) if 'prep' in globals() else __import__('shapely.prepared',fromlist=['p']).prep(LAND);pts_[:]=[p for p in pts_ if p[0]!='palm' or _pl.contains(Point(p[1],p[2]))]
exec(open('splint.py').read())
# ---------------- vegetation: value = type*4 + density(1..3)
from shapely.strtree import STRtree
_G19=dict(globals());exec(open('/tmp/h/falls.py').read(),_G19);FALL=_G19['FALL'];_nof=[a['g'] for a in areas if a['k']=='_nofall'];areas[:]=[a for a in areas if a['k']!='_nofall']
mk=Image.new('L',(SHP[1],SHP[0]),0);d=ImageDraw.Draw(mk)
for _g in _nof:
    for u in getattr(_g,'geoms',[_g]): d.polygon([(x/6,y/6) for x,y in u.exterior.coords],fill=255,outline=255)
_em9=[a for a in areas if a['g'].is_empty or a['g'].area<.05];areas[:]=[a for a in areas if not(a['g'].is_empty or a['g'].area<.05)];print('areas cut away to nothing',len(_em9),sorted({a['k'] for a in _em9}))
def fill(g):
    for u in getattr(g,'geoms',[g]):
        if u.geom_type=='Polygon': d.polygon([(x/6,y/6) for x,y in u.exterior.coords],fill=255,outline=255)
for _u in getattr(_LO.difference(LAND),'geoms',[]): fill(_u)
def ln(l,w):
    if l.geom_type=='LineString': d.line([(x/6,y/6) for x,y in l.coords],fill=255,width=max(1,int(round(w/6))),joint='curve')
for r in roads:
    if not (r.get('tn') and sum(u.length for u in r['tn'])>.9*r['l'].length): ln(r['l'],max(17,r['w']+(10 if r['c'] not in('trail','path') else 7)))      # three cells at least: no trunk in a path
for r in rails:
    g=r['l'].difference(unary_union(r['tn']).buffer(1)) if r.get('tn') else r['l']
    for u in getattr(g,'geoms',[g]): ln(u,18)
for b in blds: fill(b['g'].buffer(5))
_ovp=[u for r in roads if r['c']=='path' for u in (r.get('ov') or [])]      # one bridge where a trail and a path share it
for r in roads:
    if r['c']=='trail' and r.get('ov') and any(u.distance(v)<4 for u in r['ov'] for v in _ovp): r['ov']=[];r['oa']=[]
    for u in list(r.get('oa') or [])+list(r.get('ov') or []): fill(u.buffer(r['w']/2+7))      # no trees on the ramps of a bridge
for l in lines:
    if l['k']=='lift': fill(l['l'].buffer(5))
[fill(u.buffer(5)) for u in _gg];fill(Point(8300,2500).buffer(1).__class__([(8300+385*math.cos(t),2500+285*math.sin(t)) for t in np.arange(0,6.28,.05)]));_hw=W.get('hwy');_=[fill(_hw['l'].interpolate(q*150).buffer(1) if 0 else __import__('shapely.ops',fromlist=['s']).substring(_hw['l'],q*150,q*150+152).buffer(22)) for q in range(int(_hw['l'].length//150)+1)]+[fill(r['l'].buffer(8)) for r in _hw['ramps']] if _hw else 0;FREE=('pasture','knoll','graze','longgrass')
pts_=W['pts']=[p for p in pts_ if p[0] in('boat','net','rack','buoy','duck','egret','torii','dhow','gull','lantern') or not _sunk(p[1],p[2],.6)]
for a in areas:
    if a['k'] not in FREE+('urban',): fill(a['g'].buffer(3))
for l in lines:
    if l['k'] in('wall','adobewall','fence','lift'): ln(l['l'],12)
    if l['k'] in('canal','ditch','drain','rill','stream','rootlet'): ln(l['l'],10)
for p in pts_:
    if p[0] in('windmill','windmill_b','windmill_c','greattree','stele','stone','boat','stall'): d.ellipse([p[1]/6-2.5,p[2]/6-2.5,p[1]/6+2.5,p[2]/6+2.5],fill=255)
for p in pts_:
    if p[0][:4]=='cont' or p[0] in('lorry','reach','forklift','portcrane','busbar','transformer','coop','cart','trash1','trash2','trash3','scrap'): d.ellipse([p[1]/6-1.8,p[2]/6-1.8,p[1]/6+1.8,p[2]/6+1.8],fill=255)
    if p[0][:4]=='cpad': d.ellipse([p[1]/6-1.35,p[2]/6-1.35,p[1]/6+1.35,p[2]/6+1.35],fill=255)      # no crown over a car place
    if p[0] in('crate_rot','well','fountain','stump','hive','fire'): d.ellipse([p[1]/6-1.6,p[2]/6-1.6,p[1]/6+1.6,p[2]/6+1.6],fill=255)
_rn={'math':math,'unary_union':unary_union,'Polygon':__import__('shapely.geometry',fromlist=['Polygon']).Polygon};exec(open('/tmp/h/roots.py').read(),_rn)      # no tree on the great roots
for _i,_q in enumerate(_rn['tree_roots'](2970,3870)):
    if _i not in(16,17,21): _g=_rn['root_poly'](_q);[fill(_u.buffer(3)) for _u in getattr(_g,'geoms',[_g])]
free=(np.asarray(mk)==0)&(SD<-16)&(lk>9)
wm=Image.new('L',(SHP[1],SHP[0]),0);d=ImageDraw.Draw(wm)
for g in RIVS: fill(g.buffer(7))
for r in rails:                                          # the mouth of a tunnel stays free of trees
    for u in r.get('tn') or []:
        for e in(0,-1): fill(Point(u.coords[e][:2]).buffer(9))
for m in W['marks']:                                       # nothing grows inside the ancient places
    if m['t'] in('hall','camp','pillars'): fill(affinity.translate(affinity.rotate({'hall':box(-34,-19,30,24),'camp':box(-30,-12,31,25),'pillars':box(-17,-15,30,18)}[m['t']],m['a'],origin=(0,0),use_radians=True),m['x'],m['y']))
dr=ndi.distance_transform_edt(np.asarray(wm)==0)*6;free&=np.asarray(wm)==0
v1=fbm(SHP,90,5,91);v2=fbm(SHP,22,4,92)
fo=np.clip(elf*1.8,0,1.1)+np.clip(west*1.05,0,1)*.95+midf+np.clip(M*1.25,0,1)*.75*(h<.45)+ga(882*9,735*9,220,330)*.9+ga(7825+330,6360+280,420,420)*.8+np.exp(-((dr-25)/45)**2)*.28*(h<.3)+ga(1240*9+290,335*9,900,900)*.35+sak*.42+ga(12250+SX,12000+SY,420,320)*.75
_n8=fbm(SHP,120,4,808);_n9=fbm(SHP,30,3,809);_jw=(_n8*.42+_n9*.34).astype(np.float32);_jg=lambda *L:(lambda s_:np.clip(s_+_jw*np.sqrt(np.clip(s_,0,1)*4*(1-np.clip(s_,0,.98))),0,1))(np.minimum(1,sum(ga(*q) for q in L)));_cd=_jg((22300,5250,1500,520),(23900,5300,900,420),(26700,12200,520,700),(27200,11300,420,700),(21300,6400,420,420));_mp=_jg((25250,5950,620,420),(24250,6050,420,460),(25500,7050,420,260),(26900,8750,420,320),(24650,7450,520,240),(27250,9950,360,300));_bb=_jg((22000,14600,420,260),(12250+SX,13150+SY,520,240),(24500,14000,340,220),(26900,12750,260,200),(23700,7300,260,170));pass
fo=np.where(_jp>.5,np.where(sak>.1,fo,0)+_jp*(.12+.55*sst(_n8,-.1,.4)+.8*_cd+.62*_mp+.8*_bb*(_n9>-.25)+.5*sst(h,.05,.2)*(1-sst(h,.4,.52)))*(1-np.clip(Z['pads'],0,1)*.75),fo)
TD=dict(gold=-.35,marsh=-.30,heath=-.35,clover=-.55,maple=.46,birch=.42,bloom=-.12,wood=.62,bamboo=.95)
for k_,m in ZM.items(): fo=fo+TD[k_]*m
_md=np.hypot((Xg-6335)/560,(Yg-4300)/400)+v2*.16;fo=fo+np.exp(-(_md/.62)**2)*.75*(ZM['maple']>.3)
pr=np.clip(fo*1.25+v1*.95+v2*.5-.36,0,.97);pr=np.maximum(pr,.035+.05*(v2>.15));pr=pr*free*(h<.56)*(1-des*.97)*(1-sst(SLOPE,.75,1.15)*.85)*(1-sst(snow,.5,1)*.35*(h>.42))
for p in PLX if 'PLX' in globals() else []: pass
rg=_two(SHP,lambda s,e:np.random.default_rng(4+e*500).uniform(0,1,s).astype(np.float32))
ty=np.ones(SHP,np.uint8);ty[(h+v2*.05+(rg-.5)*.08>.24)]=2;ty[(snow>.4)]=2;ty[elf+rg*.35-.17>.42]=4;ty[sak+rg*.4-.2>.35]=3;ty[(sak>.1)&(ga(12250+SX,12000+SY,430,340)+ga(11400+SX,12200+SY,620,400)<.35)&(rg<.7)]=1;ty[(Yg>13000)&(Xg<10000)&(Yg>12900+(Xg>9000)*400)]=5;ty[(ty==1)&(ga(330*9,700*9,2200,2600)+rg*.5>.95)]=6;ty[(ty==1)&(rg>.93)]=2;ty[(ty==1)&(rg<.03)]=7
ty[(ZM['maple']>.35)&(rg<.86)]=np.where(rg<.40,10,np.where(rg<.66,7,1))[(ZM['maple']>.35)&(rg<.86)];_mz=ZM['maple']>.3;_mt=np.where(_md<.5,np.where(rg<.62,11,np.where(rg<.88,10,7)),np.where(_md<.95,np.where(rg<.16,11,np.where(rg<.5,10,np.where(rg<.8,7,12))),np.where(rg<.14,10,np.where(rg<.42,7,np.where(rg<.72,12,1)))));ty[_mz&(rg<.95)]=_mt[_mz&(rg<.95)];ty[(ZM['birch']>.35)&(rg<.8)]=9;ty[(ZM['bamboo']>.4)&(rg<.95)]=8;ty[(ZM['marsh']>.4)&(rg<.6)]=9;ty[(ZM['wood']>.4)&(ty==2)]=1
_jz=(_jp>.5)&(sak+rg*.4-.2<=.35)
_jt=np.where(h>.2,np.where(rg<.62,2,np.where(rg<.8,1,9)),np.where(rg<.5,1,np.where(rg<.72,2,np.where(rg<.8,3,np.where(rg<.9,7,6)))));_jt=np.where(_cd>.33,np.where(rg<.93,2,1),_jt);_jt=np.where((_mp>.33)&(h<.42),np.where(rg<.34,11,np.where(rg<.6,10,np.where(rg<.74,7,np.where(rg<.86,12,np.where(rg<.95,1,2))))),_jt);_jt=np.where((_bb>.4)&(_n9>-.25),8,_jt);_jt=np.where((SD>-190)&(h<.05)&(_cd<.3)&(rg<.7),2,_jt)
ty[_jz]=_jt[_jz];ty[_jz&(snow>.4)]=2
dn=np.where(pr<.03,0,np.where(pr<.12,1,np.where(pr<.5,2,3)));dn[(dn==1)&(rg>.45)]=0
v=np.where(dn>0,ty*4+dn,0).astype(np.uint8);_bt=W['bt'];_cm=Image.new('L',(SHP[1],SHP[0]),0);ImageDraw.Draw(_cm).polygon([(x/6,y/6) for x,y in [(_bt['x']+(a-_bt['x'])*.9,_bt['y']+(b-_bt['y'])*.9) for a,b in _bt['out']]],fill=1);_cm=np.asarray(_cm)
v=np.where((_cm>0)&(rg>.2),0,v).astype(np.uint8);g_=np.ones(SHP,np.uint8);g_[(v2+v1*.6>.32)]=7;g_[sak>.35]=9;g_[(pr>.33)|(elf>.45)]=2;g_[des>.2]=8;g_[des>.45]=3;g_[(SD>-52)&(h<.03)&(snow<.4)]=6;g_[SLOPE>.62]=5;g_[(h>.5)&(snow<.5)]=5;g_[snow>.5]=4;
_gz=np.isin(g_,(1,2,7))
for k_,m in ZM.items(): g_[(m>.5)&_gz]=ZC[k_]
for a in areas:
    if a['k'] in FREE:
        x0,y0,x1,y1=[int(v/6) for v in a['g'].bounds];im=Image.new('L',(x1-x0+2,y1-y0+2),0);ImageDraw.Draw(im).polygon([(x/6-x0,y/6-y0) for x,y in a['g'].exterior.coords],fill=1);b_=np.asarray(im)>0;w_=g_[y0:y0+b_.shape[0],x0:x0+b_.shape[1]];w_[b_]=13;vv=v[y0:y0+b_.shape[0],x0:x0+b_.shape[1]];vv[b_&(rg[y0:y0+b_.shape[0],x0:x0+b_.shape[1]]>.12)]=0
g_[~free]=0
_rdv=Image.new('L',(SHP[1],SHP[0]),0);_rdd=ImageDraw.Draw(_rdv)                   # no tree of the wild woods stands on a road, a pavement or a yard
for _g in [g for q in W['surf']['m'].values() for g in q]+list(W['surf']['w'])+list(W['surf']['f'])+[a['g'] for a in areas if a['k'] in('asphalt','parking','gravelc','plaza','platform','court')]:
    for _u in getattr(_g,'geoms',[_g]):
        if _u.geom_type=='Polygon': _rdd.polygon([(x/6-.5,y/6-.5) for x,y in _u.exterior.coords],fill=1,outline=1)
_hol=Image.new('L',(SHP[1],SHP[0]),0);_hd=ImageDraw.Draw(_hol)                    # ... but the blocks inside a ring of streets keep theirs
for _g in [g for q in W['surf']['m'].values() for g in q]+list(W['surf']['w'])+list(W['surf']['f']):
    for _u in getattr(_g,'geoms',[_g]):
        for _h in getattr(_u,'interiors',[]):
            if _h.length>40: _hd.polygon([(x/6-.5,y/6-.5) for x,y in _h.coords],fill=1,outline=0)
_rm=(np.array(_rdv)>0)&~(np.array(_hol)>0);v=np.where(_rm,0,v).astype(np.uint8);print('wild trees off the roads, cells',int((_rm&(dn>0)).sum()))
_sk=(v>>2)==3;_cl=ndi.binary_opening(ndi.uniform_filter(_sk.astype(np.float32),5)>.55,iterations=2);_sk&=_cl;_dd=ndi.distance_transform_edt(_cl);_rn=np.random.default_rng(7);_nz=ndi.gaussian_filter(_rn.random(v.shape),4);_nz=(_nz-_nz.min())/(_nz.max()-_nz.min());_ed=_dd-_nz*18      # the cherry grove gets thinner toward its edges, in tongues, never cut off along a line
v=np.where(_sk&(_ed<-9),0,np.where(_sk&(_ed<-2),(v&252)|1,np.where(_sk&(_ed<2),(v&252)|np.minimum(v&3,2),v))).astype(v.dtype)
_CY=pickle.load(open('/tmp/h/cany.pkl','rb'));_cm9=np.zeros(SHP,bool);_cm9[np.ix_(_CY['gy'],_CY['gx'])]=_CY['m'];v=np.where(ndi.binary_dilation(_cm9,iterations=2),0,v).astype(np.uint8)
Image.fromarray(np.dstack([v,g_,np.zeros_like(v)])).save('site/veg.png');print('trees ~',int((dn==1).sum()*.10+(dn==2).sum()*.26+(dn==3).sum()*.5))
# ---------------- vectors: coordinates in decimetres, delta coded
def enc(co,q=10):
    o=[];px=py=0
    for x,y in co:
        X,Y=int(round(x*q)),int(round(y*q))
        if o and X==px and Y==py: continue
        o+=[X-px,Y-py];px,py=X,Y
    return o
def penc(g):
    r=[]
    for u in getattr(g,'geoms',[g]):
        if u.geom_type=='Polygon' and not u.is_empty: r.append([enc(u.exterior.coords[:-1])]+[enc(i.coords[:-1]) for i in u.interiors if Polygon(i).area>4])
    return r
_pl=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon']
def lenc(g): return [enc(u.coords) for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString']
cols=[];ci={}
def col(c_):
    if c_ not in ci: ci[c_]=len(cols);cols.append(c_)
    return ci[c_]
rd=['gable','hip','flat','dome','cone','thatch','glass','round','gassho','rafters','grassroof']
kinds=sorted({b['k'] for b in blds});J={}
strs=sorted({b['a'][0] for b in blds if b['a']})
uses=sorted({b['use'] for b in blds if b.get('use')});J['uses']=uses;J['kinds']=kinds;J['streets']=strs
bo=[]
for b in sorted(blds,key=lambda b:b['g'].centroid.y):
    f=[];
    for x,y,w,d_,a,rf,c_ in b['parts']: f+=[int(round(x*10)),int(round(y*10)),int(round(w*10)),int(round(d_*10)),int(round((a%(2*math.pi))*1000)),rd.index(rf if rf in rd else 'gable'),col(c_)]
    r=[f,kinds.index(b['k']),b['h'],[strs.index(b['a'][0]),b['a'][1]] if b['a'] else 0,b['n'] or 0,b.get('who') or 0]
    if b.get('use') or b.get('door'): r.append([int(round(b['door'][0]*10)),int(round(b['door'][1]*10))]+([int(round(math.degrees(b['dr'][0]))),b['dr'][1]] if b.get('dr') else []) if b.get('door') else 0);r.append(uses.index(b['use'])+1 if b.get('use') else 0)
    elif b.get('door'): r.append([int(round(b['door'][0]*10)),int(round(b['door'][1]*10))]+([int(round(math.degrees(b['dr'][0]))),b['dr'][1]] if b.get('dr') else []))
    else:
        while r and r[-1]==0 and len(r)>3: r.pop()
    bo.append(r)
_gp=[Point(p[1:3]) for p in W['pts'] if p[0] in('roofgear','roofsun','roofgarden','watertank','solarrow','helipad')];from shapely.strtree import STRtree as _ST0
_gt=_ST0(_gp);J['gear']=[i for i,b in enumerate(sorted(blds,key=lambda b:b['g'].centroid.y)) if len(_gt.query(b['g'],predicate='contains'))]      # roofs with real equipment get no painted hatch
J['plain']=[i for i,b in enumerate(sorted(blds,key=lambda b:b['g'].centroid.y)) if b.get('plain')];J['big']=[[i,b['big']] for i,b in enumerate(sorted(blds,key=lambda b:b['g'].centroid.y)) if b.get('big')];J['tier']=[[i,b.get('tier') or 0]+([b['deco']] if b.get('deco') else []) for i,b in enumerate(sorted(blds,key=lambda b:b['g'].centroid.y)) if b.get('tier') or b.get('deco')];J['blds']=bo;J['cols']=cols;J['roofs']=rd
_tr=pickle.load(open('terr.pkl','rb'))
_nw27=len([g for r in RIVS for g in getattr(r,'geoms',[r])]+[a for a in areas if a['k'] in('water','canalw')]);_ov27=STRtree([g for r in RIVS for g in getattr(r,'geoms',[r])]+[a['g'] for a in areas if a['k'] in('water','canalw')]+[r['l'].buffer(1) for r in rails]);_rt27=STRtree([r['l'] for r in roads])
def _via27(i,l):                                         # a bridge crosses something. A small road that only runs above a hollow lies on a bank
    r=roads[i]
    if r.get('ovd') and l.length<90 and any(l.distance(v)<3 for v in r['ov']) and not any(_ov27.geometries[int(j)].area>0 and int(j)<_nw27 for j in _ov27.query(l,predicate='intersects')): return False      # that bridge is the one over the railway already
    if len(_ov27.query(l,predicate='intersects')): return True
    if r['c']=='hw' and l.length>40:                         # or a hollow in the ground, measured
        n=max(6,int(l.length/8));z=[float(HF[min(HF.shape[0]-1,int(q.y/6)),min(HF.shape[1]-1,int(q.x/6))]) for q in(l.interpolate(i/n,normalized=True) for i in range(n+1))]
        if max(min(max(z[:i+1]),max(z[i:]))-z[i] for i in range(n+1))>4.5: return True          # a dip between two higher sides, not a road that only climbs
    return any(int(j)!=i and roads[int(j)]['c'] not in('ghost',) and roads[int(j)]['l'].intersection(l).distance(l.boundary)>4 for j in _rt27.query(l,predicate='crosses'))
_n27=0
for _i,_v in list(_tr['rbr'].items()):
    _k27=[j for j,l in enumerate(_v) if _via27(_i,l)]
    if len(_k27)<len(_v): _n27+=len(_v)-len(_k27);_s27=_tr['rsb'].get(_i,());_tr['rbr'][_i]=[_v[j] for j in _k27];_tr['rsb'][_i]=[n for n,j in enumerate(_k27) if j in _s27]
print('viaducts over nothing taken out',_n27)
for _k,_f in(('rtn','tn'),('rbr','br')):
    for _i,_v in _tr[_k].items():
        if _f=='br': roads[_i]['pr']=[0]*len(roads[_i].get('br') or [])+[2 if j in _tr['rsb'].get(_i,()) else 1 for j in range(len(_v))]
        roads[_i][_f]=list(roads[_i].get(_f) or [])+_v;roads[_i]['bt']=(list(roads[_i].get('bt') or [])+[0]*99)[:len(roads[_i][_f])] if _f=='br' else roads[_i].get('bt')
from shapely.ops import substring as _sst
_stp={}                                                  # steps that nearly touch become one flight; a lone short flight in a path is only a slope
for _i,_a,_b in sorted(_tr['steep']):
    q=_stp.setdefault(_i,[])
    if q and _a-q[-1][1]<10: q[-1][1]=max(q[-1][1],_b)
    else: q.append([_a,_b])
for _i,_a,_b in [(i,*q) for i,v in _stp.items() for q in v if q[1]-q[0]>=12 or (q[1]-q[0]>roads[i]['l'].length*.7 and q[1]-q[0]>7)]: roads[_i].__setitem__('st',(roads[_i].get('st') or [])+[_sst(roads[_i]['l'],_a,_b)])
exec(open('/tmp/h/landings.py').read(),dict(globals()))
_cr4=[r for r in roads if r['c'] in('lane','street','main','rural','ramp','hw') and r['l'].length>2 and not r.get('gone')];_ct4=STRtree([r['l'] for r in _cr4]);_n4=0;_ya4=[a['g'] for a in areas if a['k'] in('yard','court','court_d','sandlot','plaza','snowlot','parking','asphalt','gravelc','quay','platform')];_yt4=STRtree(_ya4)    # no flight of steps lies on a carriageway it crosses
for r in roads:
    if not r.get('st'): continue
    o=[]
    for u in r['st']:
        z=[]
        for j in _ct4.query(u,predicate='dwithin',distance=8):
            c=_cr4[int(j)]
            if c is r or r['c'] in('lane','street','main','rural') and c['w']<r['w']: continue
            q=c['l'].buffer(c['w']/2+(2 if c['c'] in('street','main') else .4),cap_style=2)
            for b in(c.get('br') or [])+(c.get('tn') or []): q=q.difference(b.buffer(c['w']/2+2.2,cap_style=2))
            z.append(q)
        for q in z:
            if u.intersects(q): u=u.difference(q);_n4+=1
        o+=[v for v in getattr(u,'geoms',[u]) if v.length>1.2]
    if r['c'] in('path','trail','lane','alley'):      # the ground of a yard is even: a flight ends at its edge
        for j in {int(j) for u in o for j in _yt4.query(u,predicate='intersects')}: o=[v for u in o for v in getattr(u.difference(_ya4[j]),'geoms',[u.difference(_ya4[j])]) if v.geom_type=='LineString' and v.length>2.4]
    r['st']=o
print('flights cut at a carriageway',_n4)
from surfenc import surfenc;J['sf']=surfenc(W['surf'],0,W['roads']);J['jk']=[]
from trailjoin import trailjoin,seams;J['tj']=trailjoin(W);J['sf']['fs']=seams(J['sf'])
from canyenc import canyenc;J['cany']=canyenc()
_f9=ndi.gaussian_filter(np.where(_cm9,Z['H'],HF).astype(np.float32),.8)[::2,::2];_m9=ndi.binary_dilation(_cm9,iterations=3)[::2,::2];_y9,_x9=np.nonzero(_m9);_a9,_b9,_c9_,_d9=_y9.min(),_y9.max()+1,_x9.min(),_x9.max()+1
J['cany']['fl']=dict(x=int(_c9_),y=int(_a9),w=int(_d9-_c9_),h=int(_b9-_a9),v=[int(round(float(q)*2)) if t else -1 for q,t in zip(_f9[_a9:_b9,_c9_:_d9].ravel(),_m9[_a9:_b9,_c9_:_d9].ravel())])
RO=[]
for r in roads:
    if r.get('n')=='云端公路' and r.get('br'): r['pr']=[3 if _CY['layers'][0].distance(b)<1 and b.length>40 else p for b,p in zip(r['br'],(list(r.get('pr') or [])+[0]*99))]
    e=dict(c=r['c'],p=enc(r['l'].coords),w=round(r['w'],1))
    if r['n']: e['n']=r['n']
    for k in('br','tn','st'):
        if r.get(k): e[k]=[enc(u.coords) for u in r[k]]
    if any(r.get('bt') or []): e['bt']=r['bt']
    if r.get('deck'): e['k']=1
    if r.get('un'): e['un']=[[enc(u[0].coords),round(u[1],1),u[2],u[3]] for u in r['un'] if type(u) is tuple]
    if r.get('pr'): e['pr']=r['pr']
    for k in('ov','oa'):
        if r.get(k): e[k]=[enc(u.coords) for u in r[k]]
    if r.get('ovd'): e['od']=[penc(g) for g in r['ovd']];e['op']=[enc(u.coords) for u in r['ovp']]
    if r.get('tp2'): e['tp']=[[[round(v,1) for c in q for v in c],w,c_] for q,w,c_ in r['tp2']]
    if r.get('cap'): e['e']=[r['cap'].get(0,-1),r['cap'].get(-1,-1)]
    if r.get('sw'): e['sw']=round(r['sw'],1)
    if r.get('bus'): e['b']=1
    if not r.get('gone'): RO.append(e)
def _bh(r):
    o=[]
    for u in r['br']:
        a,b=sorted((r['l'].project(Point(u.coords[0])),r['l'].project(Point(u.coords[-1]))));m=(r['vs']>=a-1)&(r['vs']<=b+1);k=np.asarray(r['vk'])[m];o.append([round(float((r['vz']-r['vg'])[m].max())),2 if (k==5).sum()*2>len(k) else 1 if (k==4).any() else 0] if m.any() else [6,0])
    return o
def _uw(r): return MultiPoint([r['l'].interpolate(s).coords[0] for s,k in zip(r['vs'],r['vk']) if k==7]).buffer(3)
from turnout import shared,points
shared(rails);J['tu']=points(rails,W.get('turnouts',[]))
_gv9=[0]
def _gc9(u):                                             # a bank has the colour of the ground beside it: sand in the desert, white in the snow
    o=[]
    for s_ in np.linspace(0,u.length,max(3,int(u.length/12))):
        a_,b_=u.interpolate(max(0,s_-1)),u.interpolate(min(u.length,s_+1));d_=max(.01,a_.distance(b_));nx,ny=-(b_.y-a_.y)/d_,(b_.x-a_.x)/d_
        for f_ in(-15,15): o.append(_lc9[min(SHP[0]-1,max(0,int((a_.y+ny*f_)/6))),min(SHP[1]-1,max(0,int((a_.x+nx*f_)/6)))])
    o=np.array(o);_gv9[0]+=int(o.std(0).max()>22);return [int(v) for v in np.median(o,0)]
J['falls']=FALL;J['roads']=RO;J['rails']=[{**dict(p=enc(r['l'].coords)),**({'n':r['n']} if r['n'] else {}),**({'s':1} if r.get('sd') else {}),**{k:[enc(u.coords) for u in r[k]] for k in('br','tn','bk','cu','sh') if r.get(k)},**{k2:[_gc9(u) for u in r[k]] for k,k2 in(('bk','bc'),('cu','cc')) if r.get(k)},**({'bh':_bh(r)} if r.get('br') and 'vz' in r else {}),**({'tk':[1 if u.intersects(_uw(r)) else 0 for u in r['tn']]} if r.get('tn') and 'vk' in r and (np.asarray(r['vk'])==7).any() else {})} for r in rails]
from shapely.ops import nearest_points,linemerge
def _gt(a):                                   # where a way comes onto a stone quay the kerb is open
    if '_gt' in a: return a['_gt']
    o=[];e=a['g'].buffer(0).boundary
    for r in W['roads']:
        l=r['l']
        if r.get('gone') or r['c']=='ghost' or l.length<3 or l.distance(e)>1.8 or l.distance(e)>1.8: continue
        for s in(0,1):
            c=[Point(q[:2]) for q in l.coords];c=c if s==0 else c[::-1]
            if c[0].distance(e)>1.8 and not(a['g'].contains(c[0]) and l.crosses(e)): continue
            far=l.interpolate(6 if s==0 else l.length-6) if l.length>6 else c[-1]
            if a['g'].contains(far): continue                                      # the way must come from the land
            q=nearest_points(c[0],e)[1] if not l.crosses(e) else min(getattr(l.intersection(e),'geoms',[l.intersection(e)]),key=lambda u:u.distance(c[0]))
            q=q if q.geom_type=='Point' else q.centroid;d=math.hypot(far.x-q.x,far.y-q.y)
            if d<1: continue
            u=((q.x-far.x)/d,(q.y-far.y)/d);z=LineString([(q.x-u[0]*2.6,q.y-u[1]*2.6),(q.x+u[0]*2.6,q.y+u[1]*2.6)]).buffer(r['w']/2-.1,cap_style=2).intersection(e)
            z=linemerge(z) if z.geom_type=='MultiLineString' else z;z=[v for v in getattr(z,'geoms',[z]) if v.length>1.2]
            if z: o.append([round(v,1) for p in max(z,key=lambda v:v.length).simplify(.05).coords for v in p])
    a['_gt']=o
    if o: print('quay opens to a way',a.get('t'),len(o),[round(LineString(list(zip(v[::2],v[1::2]))).length,1) for v in o],o[0][:2])
    return o
_TI={}
def _tix(t,d): return _TI.setdefault((t,d),len(_TI))+1
_bk=lambda g:(lambda x,y:1 if snow[min(SHP[0]-1,int(y/6)),min(SHP[1]-1,int(x/6))]>.4 else 2 if des[min(SHP[0]-1,int(y/6)),min(SHP[1]-1,int(x/6))]>.45 else 0)(*g.centroid.coords[0])
PRI={'garden':2.05,'green':1.66,'jgarden':1.66,'moss':2.2,'walk':3.4,'site':1.5,'parking':1.7,'grass_p':1.7,'solarfield':1.4,'pit':2.6,'slab':2.7,'clar':3,'clar2':3,'filterbed':3,'glasspan':3,'mist':30,'reedbed':2.4,'glacier':.05,'gravel':.3,'snowbridge':5,'floe':4.5,'urban':0,'shoal':.1,'sandbar':.2,'farm':.5,'oasis':.5,'glade':1,'graze':.6,'hayfield':.6,'longgrass':.6,'swath':.7,'glowpool':1.5,'fern':1,'herb':1,'mossbed':1,'schoolyard':1.6,'lawn':1.6,'asphalt':1.7,'park':1,'court':2,'court_d':2,'yard':2,'water':4};areas.sort(key=lambda a:a.get('pri',PRI.get(a['k'],3)))
_ua9=[]                                                  # the ground of a town has no hard edge: ten nested outlines, each a tenth of the colour
for a in areas:
    if a['k']!='urban': _ua9.append(a);continue
    for _q9 in np.linspace(9,-9,10): _ua9.append(dict(k='urban',g=a['g'].buffer(float(_q9)).simplify(.3)))
areas[:]=_ua9
J['areas']=[{**dict(k=a['k'],g=penc(a['g'] if a['k']!='water' or a.get('sq') else a['g'].simplify(.15))),**({'a':round(a['a'],3)} if 'a' in a else {}),**({'n':a['n']} if a.get('n') else {}),**({'wl':[[v for p in l for v in p] for l in a['wl']],'rp':a['rp']} if a.get('shore') else {}),**({'dk':[a['dk'][0],a['dk'][1],[[round(v,1) for v in q] for q in a['dk'][2]],[round(v,1) for v in a['dk'][4]]]} if a.get('dk') else {}),**({'gt':_gt(a)} if a.get('dk') and _gt(a) else {}),**({'s':_bk(a['g'])} if a['k']=='water' and _bk(a['g']) else {}),**({'m':[round(v,1) for v in a['m']]} if a.get('m') else {}),**({'t':_tix(a['t'],a.get('d',''))} if a.get('t') else {})} for a in areas if not a['g'].is_empty]
J['zones']=[dict(x=z[1]*9,y=z[2]*9,rx=z[3]*9,ry=z[4]*9,n=ZI[i][0],d=ZI[i][1]) for i,z in enumerate(ZN)];J['crops']=[list(k) for k in _TI];pk=sorted({p[0] for p in pts_});J['ptk']=pk;J['pts']=[z for p in pts_ for z in(pk.index(p[0]),int(round(p[1]*10)),int(round(p[2]*10)),int(round((p[3]%6.2832)*100)),int(round(p[4]*100)))]
J['lines']=[{**dict(k=l['k'],p=enc(l['l'].coords)),**({'n':l['n']} if l.get('n') else {})} for l in lines]
J['sea']=[dict(k=s_['k'],n=s_['n'],p=enc(s_['l'].simplify(1).coords),t=s_['t']) for s_ in W.get('seaways',[])]
J['marks']=W.get('marks',[])
from navspan import navspans;J['nav']=navspans(W,LAND);print('navigation openings',len(J['nav']))
if W.get('hwy'):
    from rampcut import cutramp;_h=dict(W['hwy'],ramps=[cutramp(r) for r in W['hwy']['ramps']]);_f1=lambda l:[round(v,2) for c in l.coords for v in c[:2]];_fl=lambda l:[round(v,1) for c in l.simplify(.12).coords for v in c];J['hwy']=dict(name='叶脉高速',l=_fl(_h['l']),seg=[[0,130,'e'],[130,150,'g']]+[[round(a),round(b),t] for a,b,t in _h['seg'] if round(a)>=150],r=[dict(p=[round(v,2) for c in r['l'].coords for v in c[:2]],**({'f':_f1(r['f'].exterior),'fk':[_f1(z) for z in r['fk']],'fs':_f1(r['fs'])} if r.get('f') is not None else {}),n=r['n'],**({'j':r['jn'],'fd':round(r.get('fd',0),1)} if r.get('jn') else {}),**({'dl':_f1(r['dl']),'ol':_f1(r['ol'])} if r.get('dl') is not None else {}),i=int(bool(r.get('inn'))),o=r.get('over',0),**({'h':[round(float(v),2) for v in r['h']],'ns':r.get('ns',0),'n2':r.get('n2',0)} if r.get('h') else {}),**({'z':r['z']} if r.get('z') else {})) for r in _h['ramps']],bay=[[round(a),b] for a,b in _h['bay']],mo=[[round(a),round(b),c] for a,b,c in _h['mouth']],ex=[[e['名'],e['往'],e['s'],e['编号'],e['x'],e['y'],e['接的路']] for e in _h['ex']],br=[dict(n=b['名'],k=b['式'],t=b['t'],a=round(b['a']),b=round(b['b']),L=b['长']) for b in _h['br']],wall=[[round(a),round(b),s] for a,b,s in _h['wall']],z=_h['z'])
J['pois']=[{**p,'x':round(p['x']),'y':round(p['y'])} for p in pois];J['labels']=[{**l,'x':round(l['x']),'y':round(l['y'])} for l in labels]
for _x9,_y9,_r9 in((8912,3468,75),):                      # the mouth of a river into a lake has rounded banks
    _k9=Point(_x9,_y9).buffer(_r9);_a9=unary_union([LAKES]+[g for g in RIVS if g.intersects(_k9)]).intersection(_k9.buffer(40));_v9=_a9.buffer(9).buffer(-18).buffer(9).intersection(_k9);_o9=_a9.intersection(_k9);print('river mouth rounded',round(_v9.symmetric_difference(_o9).area));LAKES=LAKES.difference(_o9.difference(_v9)).union(_v9.difference(_o9).buffer(.05));RIVS=[g.difference(_o9.difference(_v9)) if g.intersects(_k9) else g for g in RIVS]
def _smooth9(G,P,R,r):                                     # one stretch of a shore drawn round again: spikes off, notches closed, joined to the rest without a step
    k=Point(P).buffer(R);a=G.intersection(k.buffer(60));v=a.buffer(-r).buffer(2*r).buffer(-r);v=v.intersection(k);o=a.intersection(k);g=G.difference(o.difference(v)).union(v.difference(o).buffer(.05));return MultiPolygon([q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>1]),v.symmetric_difference(o).area
for _P,_R,_r in(((16790,3920),42,16),((25208,7860),40,14),((8752,11488),75,24),((25840,10937),11,4),((14218,10906),18,6),((4186,12212),26,9),((5617,16150),26,9),((5377,703),9,3),((21192,5937),16,9)): LAND,_d9=_smooth9(LAND,_P,_R,_r);print('shore drawn round',_P,round(_d9))
LAND=LAND.union(Polygon([(15279,1043.5),(15283,1039),(15285.6,1036),(15286.9,1036.6),(15288.9,1039.9),(15284,1042.6)]).buffer(.4)).union(Polygon([(15287.2,1033.2),(15293.2,1038.2),(15289.1,1039.6),(15286.1,1035.9)]).buffer(.3)).union(Polygon([(5377.1,693.1),(5375.2,698.5),(5376.4,702.2),(5377.8,703.1)]).buffer(.25));LAND=MultiPolygon([q for q in getattr(LAND,'geoms',[LAND]) if q.geom_type=='Polygon' and q.area>1])
for _P in((21192,5946),(25588,5284)):                       # the points of land beside a mouth lose their tip, the mouth stays open
    _k9=Point(_P).buffer(24);_a9=LAND.intersection(_k9.buffer(40));_o9=_a9.difference(_a9.buffer(-6).buffer(6)).intersection(_k9);LAND=LAND.difference(_o9);print('tips of land rounded',_P,round(_o9.area))
for _P,_t9,_R9,_r9b in(((10838,10463),3,34,13),((10775,10497),3,34,13),((12637,4078),12,24,10),((4583,3415),12,30,12)):                    # steps in the bank where the mouth of a river begins
    for _i9,_v in _RK.items():
        for _j9,g in enumerate(_v):
            if g.boundary.distance(Point(_P))<_t9 and g.area>1500: _v[_j9],_d9=_smooth9(g,_P,_R9,_r9b);print('bank drawn round',_P,_i9,_j9,round(_d9))
J['bt']=dict(rt=W['bt'].get('rt'),tu=W['bt'].get('tu'),skip=W['bt'].get('skip',[]),x=round(W['bt']['x'],1),y=round(W['bt']['y'],1),out=enc(W['bt']['out']),gaps=[[round(z) for z in q] for q in W['bt']['gaps']],pill=[[round(z,2) for z in q] for q in W['bt']['pill']],lv=[[z,[enc(r) for r in e]] for z,e in W['bt'].get('lv',[])],dam=[enc(d) for d in W['bt'].get('dam',[])]);J['land']=[r for r in penc(LAND)];J['lakes']=penc(LAKES);J['rivers']=[];J['fade']=[];J['cold']=[]
def _mpoly(m,t):
    o=[]
    for c_ in measure.find_contours(np.pad(ndi.gaussian_filter(m[::4,::4].astype(np.float32),1),1),t):
        if len(c_)>8: o.append(Polygon((c_[:,::-1]-1)*24+3).buffer(0))
    o.sort(key=lambda g:-g.area);r=Polygon()
    for g in o: r=r.difference(g) if r.contains(g) else r.union(g)
    return r
_cp=[(1,_mpoly(snow,.4)),(2,_mpoly(des*(snow<.3),.45))]
def _riv(g):                                  # banks of ice, sand or grass: the pieces overlap a little so no edge shows between them
    rest=g
    for t,q in _cp:
        for u in _pl(g.intersection(q)):
            if u.area>60: J['cold']+=[[len(J['rivers']),t]];J['rivers']+=penc(u)
        rest=rest.difference(q.buffer(-4))
    for u in _pl(rest): J['rivers']+=penc(u)

for i,g in enumerate(RIVS):
    if i in _RK: [_riv(u) for u in _RK[i]]
    else: _riv(g)
_cw22=unary_union([a['g'] for a in areas if a['k']=='canalw']).buffer(7);J['fade']=[dict(p=penc(s_['g'].buffer(0)),m=[round(v,1) for v in s_['m']],q=[round(v,1) for v in s_['q']],c=int(s_['k']=='canalw'),**(dict(w=penc(unary_union([u for u in getattr(s_['g'].buffer(0).intersection(_cw22).buffer(0),'geoms',[s_['g'].buffer(0).intersection(_cw22).buffer(0)]) if u.area>350]))) if s_['k']=='canalw' else {})) for s_ in SEAM]
pickle.dump(dict(LAND=LAND,SEAM=SEAM,RIVS=RIVS),open('coast9.pkl','wb'))
sh=ndi.gaussian_filter(H,1.5)[::2,::2];sh=np.where(SD[::2,::2]<-4,sh,np.nan);J['cont']=[];nv=0;J['rv']=[dict(n='小叶河',p=enc(LineString([q for i,q in enumerate(W['rivers'][0]) if i<len(W['rivers'][0])-1 and LineString(W['rivers'][0][:i+2]).length<LineString(W['rivers'][0]).length-430]).simplify(3).coords,1))]
for lv in range(10,1050,10):
    for c_ in measure.find_contours(sh,lv):
        if len(c_)<14: continue
        l=LineString(c_[:,::-1]*12).simplify(1.6)
        if l.length<120: continue
        e=enc(l.coords,1);nv+=len(e)//2;J['cont'].append([lv]+e)
_T=pickle.load(open('terr.pkl','rb'));_ord=sorted(range(len(blds)),key=lambda i:blds[i]['g'].centroid.y);_L9=json.load(open('levels.json'))
def _dl(z): z=[int(round(float(v)*10)) for v in z];return [z[0]]+[b-a for a,b in zip(z,z[1:])]
json.dump(dict(road=[0 if t is None else _dl(t[1]) for t in _T['road']],rail=[[_dl(r['vz']),''.join(str(int(k)) for k in r['vk'])] if 'vz' in r else 0 for r in rails],base=_dl([_T['bz'][i] for i in _ord]),river=[[enc(c,1),_dl(z)] for s_,z,c in _T['river']],lake=[[round(x),round(y),z] for z,(x,y) in _T['lakes']],
 cross=[[round(t['x']),round(t['y']),t['方式'],t['净空'],t['轨面高'],t['路面高'],t['铁路'],t['公路']] for t in _L9['铁路和道路交叉']],water=[[round(t['x']),round(t['y']),t['铁路'],t['种类'],t['桥底离水面']] for t in _L9['铁路过水']],ship=[[round(t['x']),round(t['y']),t['航线'],t['桥'],t['净空'],t['船高']] for t in _L9['船从桥下过']],**json.load(open('problems.json'))),open('site/heights.json','w'),ensure_ascii=False,separators=(',',':'))
from cliff import cliffs;J['cliff']=cliffs(LAND,HF);print('sea cliffs',len(J['cliff']))
json.dump(J,open('site/world.json','w'),ensure_ascii=False,separators=(',',':'))
print('contour verts',nv,{k:len(json.dumps(v,ensure_ascii=False)) for k,v in J.items() if len(json.dumps(v))>50000})
os.system('ls -la site; gzip -c site/world.json | wc -c')
