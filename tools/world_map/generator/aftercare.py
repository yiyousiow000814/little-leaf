"""Last touches on world.pkl after limits.py: ground by the town gates and petrol stations, and the large shared gardens laid out as real allotments."""
import pickle,sys,math,collections,shapely
from shapely.geometry import *
from shapely import affinity
from shapely.ops import unary_union
from shapely.strtree import STRtree
F0=sys.argv[1] if len(sys.argv)>1 else '/tmp/h/world.pkl';W=pickle.load(open(F0,'rb'));S=W['surf'];AR,PT,LN,BL,RD=W['areas'],W['pts'],W['lines'],W['blds'],W['roads'];C=collections.Counter()
poly=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and not u.is_empty]
line=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString' and u.length>.6]
def frame(m,y0,y1,x0,x1):
    c,s,f=math.cos(m['a']),math.sin(m['a']),m['f'];return Polygon([(m['x']+c*u-s*f*v,m['y']+s*u+c*f*v) for u,v in((x0,y0),(x1,y0),(x1,y1),(x0,y1))])
ROAD=STRtree(S['w']);road=lambda g:unary_union([S['w'][i] for i in ROAD.query(g,predicate='intersects')])
# ---- petrol stations: no kerb across the way in and the way out, the pavement goes on to the forecourt, no stub opposite
for m in W['marks']:
    if m['t']!='fuel': continue
    L=m['r'];mouth=frame(m,-3.4,3,-L/2-1,L/2+1);out=[]
    for l in S['mo']:
        if l.intersects(mouth): out+=line(l.difference(mouth));C['kerb across a drive gone']+=1
        else: out.append(l)
    S['mo'][:]=out
# ---- the forecourt lies on its own ground: no field, meadow or hedge runs through it
FIELDK={'veg','green','wheat','farm','orch','paddy','rape','flower','herb','vegbed','tea','date1','date2','date3','pasture','meadow','longgrass','corn','potato','oasis','hay','lavender','barley','oat','clover','fallow','plough'}
for m in W['marks']:
    if m['t']!='fuel': continue
    z=unary_union([a['g'] for a in AR if a.get('st9')==m.get('n')] or [frame(m,-1,m.get('d',30),-m['r']/2,m['r']/2)]).buffer(2.5)
    for a in list(AR):
        if (a['k'] in FIELDK or a.get('fd')) and a['g'].intersects(z):
            g=a['g'].difference(z);C['field drawn back from a station']+=1
            if g.is_empty or g.area<30: AR.remove(a)
            else: a['g']=g if g.geom_type=='Polygon' else max(poly(g),key=lambda u:u.area) if a['k']!='farm' else g
    for l in list(LN):
        if l['k'] in('hedge','furrow','row','balk','ridge') and l['l'].intersects(z):
            q=max(line(l['l'].difference(z)),key=lambda u:u.length,default=None)
            if q is None or q.length<3: LN.remove(l)
            else: l['l']=q
# ---- the wall ends in the middle of the towers of each gate, from whichever side it comes; odd ends of the old wall go
for m in W['marks']:
    if m['t']!='gate': continue
    c,s_,f=math.cos(m['a']),math.sin(m['a']),m['f'];tx,ty=m['hw']+(4.4 if m['big'] else 2.4),(3.4 if m['big'] else 3.);G_=Point(m['x'],m['y'])
    for l in [l for l in LN if l['k']=='wall' and l['l'].length<30 and l['l'].distance(G_)<24]: LN.remove(l);C['stub of the old wall gone']+=1
    E=[(l,e) for l in LN if l['k']=='wall' for e in(0,-1) if Point(l['l'].coords[e]).distance(G_)<24]
    T_=[(m['x']+c*u-s_*f*ty,m['y']+s_*u+c*f*ty) for u in(tx,-tx)];far=lambda l,e:l['l'].interpolate(min(26,l['l'].length*.6) if e==0 else max(l['l'].length-26,l['l'].length*.4)).coords[0]
    E.sort(key=lambda q:Point(q[0]['l'].coords[q[1]]).distance(G_))
    if len(E)<2: print('gate',m['n'],'has wall ends',len(E));continue
    E=E[:2];p,q=far(*E[0]),far(*E[1]);o=(0,1) if math.dist(p,T_[0])+math.dist(q,T_[1])<math.dist(p,T_[1])+math.dist(q,T_[0]) else (1,0)
    for (l,e),k_ in zip(E,o):
        t=T_[k_];x=l['l'] if e else LineString(list(l['l'].coords)[::-1]);k=max(2,min(x.length-7,x.project(Point(t))-7));x=__import__('shapely.ops',fromlist=['substring']).substring(x,0,k);b=x.coords[-1]
        n=LineString(list(x.coords)+[((b[0]+t[0])/2,(b[1]+t[1])/2),t]);l['l']=n if e else LineString(list(n.coords)[::-1]);C['wall led into a tower']+=1
# ---- the town wall stands free: nobody's garden, tree or sandpit on it; the ground closes where a tower stood
WL=[l['l'] for l in LN if l['k']=='wall'];wz=unary_union([l.buffer(3.3) for l in WL]+[frame(m,-5.5,8,-m['hw']-9,m['hw']+9) if m['big'] else frame(m,-4.2,5.5,-m['hw']-4.6,m['hw']+4.6) for m in W['marks'] if m['t']=='gate']);shapely.prepare(wz);keep={'lamp','gaslamp','tactile','stopline','drain'}
n=len(PT);big={'round','pine','redmaple','sakura','orange_t','palm','sandpit','cloth','ginkgo','table','swing'};wz2=wz.buffer(2.2);shapely.prepare(wz2)
PT[:]=[p for p in PT if p[0] in keep or p[0].startswith('zeb') or not(wz2 if p[0] in big else wz).contains(Point(p[1],p[2]))];C['things on the wall gone']+=n-len(PT)
for b in [b for b in BL if b['g'].intersects(wz) and (b['g'].area<30 or b['g'].intersection(wz).area>1.5) and not any(p[5]=='cone' for p in b['parts']) and b['k'] not in('gate','tower')]: BL.remove(b);C['house on the wall gone']+=1
SOFTA={'garden','jgarden','park','veg','flower','herb','court','yard','pkwalk','lawn','grass_p','snowlot','gravelc'}
for a in list(AR):
    if a['k'] in SOFTA and a['g'].area<30000 and a['g'].intersects(wz):
        g=max(poly(a['g'].difference(wz)),key=lambda u:u.area,default=None)
        if g is None or g.area<12: AR.remove(a)
        else: a['g']=g.buffer(-.6).buffer(.6) if g.area>60 else g
        C['garden cut at the wall']+=1
for l in list(LN):
    if l['k'] in('hedge','fence','lowwall','whitewall','stonewall') and l['l'].intersects(wz):
        q=max(line(l['l'].difference(wz)),key=lambda u:u.length,default=None)
        if q is None or q.length<2.5: LN.remove(l)
        else: l['l']=q
FW_=STRtree([a['g'] for a in AR if a['k'] in('water','canalw','lake','pond') and not a['g'].is_empty]);RV_=STRtree([u for g in pickle.load(open('/tmp/h/coast9.pkl','rb'))['RIVS'] for u in poly(g)]);LD_=pickle.load(open('/tmp/h/coast9.pkl','rb'))['LAND'];shapely.prepare(LD_)
for a in [a for a in AR if a['k']=='floe' and LD_.contains(a['g'].centroid) and not len(FW_.query(a['g'].buffer(3),predicate='intersects')) and not len(RV_.query(a['g'].buffer(3),predicate='intersects'))]: AR.remove(a);C['ice on dry snow gone']+=1
# ---- a lane is never blocked by a house, a flower bed never lies across a lane; streams that lead nowhere; the water of the old pools
LA=[r for r in RD if r['c'] in('lane','alley','street','main','path') and r.get('n') and not r.get('tn')];LAT=STRtree([r['l'] for r in LA]);NOM={'gate','tower','arcade','footbridge','canopy'}
for b in list(BL):
    if b['k'] in NOM or b.get('n') or b['g'].area>260 or b.get('who') or any(p[5]=='cone' for p in b['parts']): continue
    e=b['g'].buffer(-.8)
    if not e.is_empty and any(LA[i]['l'].intersection(e).length>1.2 for i in LAT.query(e,predicate='intersects')): BL.remove(b);C['house on a lane gone']+=1;print('  house off',b['k'],b.get('a'),[round(v) for v in b['g'].centroid.coords[0]])
for a in list(AR):
    if a['k'] in('flower','veg','herb') and a['g'].area<900 and not a.get('fd') and any(LA[i]['l'].intersection(a['g']).length>4 for i in LAT.query(a['g'],predicate='intersects')): AR.remove(a);C['bed across a lane gone']+=1
for x,y in((23060,6830),(5822,8180),(2320,8480)):
    for l in [l for l in LN if l['k']=='brook' and l['l'].distance(Point(x,y))<25]:
        z=l['l'].buffer(9)
        if l['l'].length<1100: LN.remove(l);AR[:]=[a for a in AR if not(a.get('brook') and (a['g'].within(z) or (a['g'].intersects(z) and a['g'].area<60)))];C['stream from nowhere gone']+=1
        for r in RD:
            if r.get('br') and r['l'].distance(l['l'])<1: r['br']=[b for b in r['br'] if b.distance(l['l'])>3]
for l in [l for l in LN if l['k']=='leachditch' and l['l'].distance(Point(13800,6815))<30]:
    c_=[Point(p) for p in l['l'].coords];cut_=l['l'].difference(Polygon([(13700,6712),(13900,6790),(13900,6990),(13640,6990),(13640,6740)]));q=max(line(cut_),key=lambda u:u.length,default=None)
    if q is None: LN.remove(l)
    else: l['l']=q
    C['black ditch stops at the pond']+=1
for l in LN:                                                # the warm water of the old pools runs straight down to the river, not round the huts
    if l['k']=='brook' and l['l'].distance(Point(8370,7463))<4 and l['l'].length>90:
        c_=list(l['l'].coords);i_=min(range(len(c_)),key=lambda i:math.dist(c_[i],(8369,7461)));l['l']=LineString(c_[i_:] if c_[-1][1]>c_[0][1] or c_[-1][0]>c_[0][0] else c_[:i_+1])
WTB=[a['g'] for a in AR if a['k']=='water' and not a['g'].is_empty];wtb=STRtree(WTB)
for l in LN:
    if l['k']=='brook' and l['l'].length>12:
        u=unary_union([WTB[i] for i in wtb.query(l['l'],predicate='intersects')]);z=l['l'].difference(u.buffer(1)) if not u.is_empty else l['l']
        if z.length>.7*l['l'].length:
            g=l['l'].buffer(1.1);AR.append(dict(k='water',brook=1,g=g));C['stream given its water']+=1;print('  stream drawn',[round(v) for v in l['l'].bounds])
            for r in RD:
                if r['c']!='ghost' and r['l'].distance(l['l'])<.05 and not any(b.distance(l['l'])<2 for b in r.get('br') or []):
                    p=r['l'].intersection(l['l']).centroid;t=r['l'].project(p);r['br']=list(r.get('br') or [])+[__import__('shapely.ops',fromlist=['substring']).substring(r['l'],max(0,t-3.4),min(r['l'].length,t+3.4))]
WTB=[a['g'] for a in AR if a['k'] in('water','canalw','moat','pond','lake') and not a['g'].is_empty]+[u for g in pickle.load(open('/tmp/h/coast9.pkl','rb'))['RIVS'] for u in poly(g)];wtb=STRtree(WTB);LND=pickle.load(open('/tmp/h/coast9.pkl','rb'))['LAND'];OTH=[l['l'] for l in LN if l['k'] in('brook','canal','ditch','leachditch')]+[r['l'] for r in W['rails']]+[r['l'] for r in RD if r['c'] in('hw','main','street','rural','lane','ramp')];oth=STRtree(OTH);shapely.prepare(LND)
for r in RD:
    if r['c'] in('path','trail') and r.get('br'):
        k=[b for b in r['br'] if b.length>18 or len(wtb.query(b.buffer(2),predicate='intersects')) or not LND.contains(b) or len([1 for i in oth.query(b.buffer(1),predicate='intersects') if OTH[i] is not r['l']])]
        if len(k)<len(r['br']): C['footbridge over nothing gone']+=len(r['br'])-len(k);r['br']=k
RD[:]=[r for r in RD if not(r['c']=='path' and 33<r['l'].length<41 and not r.get('n') and [round(v) for v in r['l'].bounds]==[8636,7214,8647,7240])]
for a in list(AR):                                            # slivers of flower and vegetable beds that a road or a wall has cut to shreds
    if a['k'] in('flower','veg','herb','vegbed') and a['g'].area<260 and not a.get('fd'):
        g=a['g'].buffer(-1.1).buffer(1.1);u=max(poly(g),key=lambda u:u.area,default=None)
        if u is None or u.area<14 or u.area<.62*a['g'].area or u.area/u.minimum_rotated_rectangle.area<.58: AR.remove(a);C['shred of a bed gone']+=1
        elif u.area<.8*a['g'].area: a['g']=u;C['bed tidied']+=1
W['pois'][:]=[p for p in W['pois'] if p.get('n') not in('分种菜园','出租菜园')]
# ---- allotments
AR[:]=[a for a in AR if not a['g'].is_empty];big=[a for a in AR if a.get('t') in('几家人分着种的园子','出租菜园') and a['g'].geom_type=='Polygon' and a['g'].area>120]
bt=STRtree([b['g'] for b in BL]);RL=[r for r in RD if r['c']!='ghost' and not r.get('tn')];rt=STRtree([r['l'] for r in RL]);wlt=STRtree(WL or [LineString([(0,0),(1,0)])]);gone=set();new=[];cut=[]
for a in big:
    g=a['g'];q=g.buffer(7).buffer(-7).buffer(.01)                 # bays where a tower or a shed used to be
    q=q.difference(unary_union([RL[i]['l'].buffer(RL[i]['w']/2+(3.2 if RL[i].get('sw') or RL[i]['c'] in('main','street') else 1.2)) for i in rt.query(q,predicate='dwithin',distance=8)]+[BL[i]['g'].buffer(2) for i in bt.query(q,predicate='dwithin',distance=3)]+[WL[i].buffer(3.4) for i in wlt.query(q,predicate='dwithin',distance=6)] or [Point(0,0)])).union(g);g=max(poly(q),key=lambda u:u.area);a['g']=g;cut.append(g)
CT=STRtree(cut) if cut else None
if big:
    ids={id(a) for a in big};PLOT={'veg','flower','herb','pkwalk','vegbed'};import numpy as np;exec(open('/tmp/h/greens.py').read(),globals())
    AR[:]=[a for a in AR if id(a) in ids or a['k'] not in PLOT or a['g'].area>2000 or not len(CT.query(a['g'].representative_point(),predicate='intersects'))]
    LN[:]=[l for l in LN if not(l['k'] in('hedge','fence') and l['l'].length<120 and any(cut[i].buffer(-1.2).contains(l['l'].interpolate(.5,normalized=True)) for i in CT.query(l['l'],predicate='intersects')))]
    xy=shapely.points([(p[1],p[2]) for p in PT]);ins=set(CT.query(xy,predicate='intersects')[0].tolist());K2={'round','sakura','redmaple','orange_t','pine','lamp'};PT[:]=[p for i,p in enumerate(PT) if i not in ins or p[0] in('lamp','gaslamp')]
    sh=[b for b in BL if b['k']=='shed' and b['g'].area<14 and len(CT.query(b['g'].centroid,predicate='intersects'))];BL[:]=[b for b in BL if b not in sh]
    TREES={'枫林城':'redmaple','鹿鸣原':'redmaple','樱花小镇':'sakura'};LB=[(l['t'],l['x'],l['y']) for l in W['labels'] if l['c'] in('town','place','ham')]
    B2=STRtree([b['g'] for b in BL])
    KEEP=set()                                            # vegetables are grown on land that is let: at most one such garden in a town, the rest is for everybody
    for n_,lo,hi in(('森林小镇',4000,4500),('白鹤城',1300,1600),('长桥镇',1500,1800),('海边小镇',1500,1700),('麦丘',1200,1500),('落羽村',1150,1300)):
        k_=[a for a in big if min(LB,key=lambda z:math.dist(z[1:],a['g'].centroid.coords[0]))[0]==n_ and lo<a['g'].area<hi]
        if k_: KEEP.add(id(max(k_,key=lambda a:a['g'].area)))
    for a in big:
        g=a['g'];m=list(g.minimum_rotated_rectangle.exterior.coords);i=0 if math.dist(m[0],m[1])>math.dist(m[1],m[2]) else 1;t=math.atan2(m[i+1][1]-m[i][1],m[i+1][0]-m[i][0]);c=g.minimum_rotated_rectangle.centroid;L=max(math.dist(m[0],m[1]),math.dist(m[1],m[2]))/2;D=min(math.dist(m[0],m[1]),math.dist(m[1],m[2]))/2
        G=lambda x,y:(c.x+math.cos(t)*x-math.sin(t)*y,c.y+math.sin(t)*x+math.cos(t)*y);R=lambda x0,y0,x1,y1:Polygon([G(x0,y0),G(x1,y0),G(x1,y1),G(x0,y1)]);inn=g.buffer(-1.5);tree=TREES.get(min(LB,key=lambda z:math.dist(z[1:],(c.x,c.y)))[0],'orange_t')
        obst=unary_union([RL[i]['l'].buffer(RL[i]['w']/2+1) for i in rt.query(g,predicate='intersects')]+[BL[i]['g'].buffer(1.4) for i in B2.query(g,predicate='intersects')] or [Point(0,0)]);inn=inn.difference(obst)
        town=min(LB,key=lambda z:math.dist(z[1:],(c.x,c.y)))[0]
        if g.geom_type!='Polygon': g=max(poly(g),key=lambda u:u.area,default=None)
        if g is None or g.area<30: a['g']=g if g is not None else Point(0,0).buffer(.01);continue
        a['g']=g
        if id(a) not in KEEP: green(a,g,G,L,D,t,c,tree,obst,town);continue
        fenced(a,g,G,L,D,t,c)
        pw,pd=10.5,9.;nr=max(1,round(2*D/(2*pd+2.4)));H=2*D/nr;nc=max(1,round(2*L/pw));cw=2*L/nc;s0=int(abs(c.x)*3+abs(c.y)*7)
        for r in range(nr):
            y0=-D+r*H;ym=y0+H/2
            for u in poly(R(-L,ym-1.1,L,ym+1.1).intersection(g.buffer(-.2)).difference(obst)): new.append(dict(k='pkwalk',g=u,pri=2.3))
            for j in range(nc):
                x0=-L+j*cw
                if j%6==5 and nr>1:
                    for u in poly(R(x0-.9,y0,x0+.9,y0+H).intersection(g.buffer(-.2)).difference(obst)): new.append(dict(k='pkwalk',g=u,pri=2.3))
                for sd in(0,1):
                    Y0,Y1=(y0+.8,ym-1.7) if sd==0 else (ym+1.7,y0+H-.8);z=max(poly(R(x0+1.3,Y0,x0+cw-.7,Y1).intersection(inn)),key=lambda u:u.area,default=None)
                    if z is None or z.area<14 or z.area/z.minimum_rotated_rectangle.area<.6: continue
                    h=(s0+j*5+r*11+sd*3+(j*j)%7)%12;cc=z.centroid;w2=t+(math.pi/2 if (j+sd+r)%2 else 0)
                    PT.append(('woodpost',*G(x0+1.1,(ym-1.4) if sd==0 else (ym+1.4)),t,.7))
                    ln,wd=x0+cw-.7-(x0+1.3),Y1-Y0;nearp=(ym-1.7) if sd==0 else (ym+1.7);sg=-1 if sd==0 else 1    # the shed, tree or bench stands by the path, the beds behind it
                    if h<6 or z.area<45: new.append(dict(k='vegbed',g=z,a=t+math.pi/2,pri=2.6));C['allotments']+=1;continue
                    cut_=R(x0,nearp-.1 if sg>0 else nearp-3.1,x0+cw,nearp+3.1 if sg>0 else nearp+.1);half=max(poly(z.difference(cut_)),key=lambda u:u.area,default=z);new.append(dict(k='vegbed',g=half,a=t+math.pi/2,pri=2.6));mid=nearp+sg*1.45;far=G(x0+cw*.32,mid)
                    if h in(6,7,8,9):
                        q=affinity.rotate(box(far[0]-1.4,far[1]-1.05,far[0]+1.4,far[1]+1.05),t,origin=far,use_radians=True)
                        if z.buffer(.3).contains(q): BL.append(dict(parts=[(*far,2.8,2.1,t,'gable',('#8b7d68','#7d8a72','#9a7a5a')[(j+r)%3])],k='shed',n=None,a=None,h=1,g=q,use='放锄头和水壶的小棚'))
                        PT.append(('flowerbed' if h<8 else 'greens',*G(x0+cw*.72,mid),t,.75))
                    elif h==10: PT.append((tree,*G(x0+cw*.5,mid),j,.6))
                    else: PT.append(('table',*G(x0+cw*.35,mid),t,.8));PT.append(('blooms',*G(x0+cw*.72,mid),t,.75))
                    C['allotments']+=1
        if g.area>900 and not any(p.get('n')=='出租菜园' and math.dist((p['x'],p['y']),(c.x,c.y))<3 for p in W['pois']): W['pois'].append(dict(i='flower',n='出租菜园',x=round(c.x,1),y=round(c.y,1),d='镇上把地分成小块租给没有院子的人家。每块地有一根写号码的木桩，种什么由租的人决定。',lv=1,set=1));C['garden named']+=1
        PT.append(('pumpwell',*G(L*.1,ym if nr==1 else -D+H/2),t,.9)) if g.contains(Point(G(L*.1,ym if nr==1 else -D+H/2))) else None
    AR+=new;after_open()
try: exec(open('/tmp/h/pavejoin.py').read())
except Exception: import traceback;print('pavejoin failed',traceback.format_exc()[-700:],flush=True)
pickle.dump(W,open(F0,'wb'));print('aftercare',dict(C),flush=True)
