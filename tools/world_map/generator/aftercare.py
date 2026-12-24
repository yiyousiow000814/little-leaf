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
# ---- allotments
AR[:]=[a for a in AR if not a['g'].is_empty];big=[a for a in AR if a.get('t')=='几家人分着种的园子' and a['g'].geom_type=='Polygon' and a['g'].area>700]
bt=STRtree([b['g'] for b in BL]);RL=[r for r in RD if r['c']!='ghost' and not r.get('tn')];rt=STRtree([r['l'] for r in RL]);wlt=STRtree(WL or [LineString([(0,0),(1,0)])]);gone=set();new=[];cut=[]
for a in big:
    g=a['g'];q=g.buffer(7).buffer(-7).buffer(.01)                 # bays where a tower or a shed used to be
    q=q.difference(unary_union([RL[i]['l'].buffer(RL[i]['w']/2+(3.2 if RL[i].get('sw') or RL[i]['c'] in('main','street') else 1.2)) for i in rt.query(q,predicate='dwithin',distance=8)]+[BL[i]['g'].buffer(2) for i in bt.query(q,predicate='dwithin',distance=3)]+[WL[i].buffer(3.4) for i in wlt.query(q,predicate='dwithin',distance=6)] or [Point(0,0)])).union(g);g=max(poly(q),key=lambda u:u.area);a['g']=g;cut.append(g)
CT=STRtree(cut) if cut else None
if big:
    ids={id(a) for a in big};PLOT={'veg','flower','herb','pkwalk'}
    AR[:]=[a for a in AR if id(a) in ids or a['k'] not in PLOT or a['g'].area>2000 or not len(CT.query(a['g'].representative_point(),predicate='intersects'))]
    LN[:]=[l for l in LN if not(l['k'] in('hedge','fence') and l['l'].length<120 and any(cut[i].buffer(-1.2).contains(l['l'].interpolate(.5,normalized=True)) for i in CT.query(l['l'],predicate='intersects')))]
    xy=shapely.points([(p[1],p[2]) for p in PT]);ins=set(CT.query(xy,predicate='intersects')[0].tolist());K2={'round','sakura','redmaple','orange_t','pine','lamp'};PT[:]=[p for i,p in enumerate(PT) if i not in ins or p[0] in('lamp','gaslamp')]
    sh=[b for b in BL if b['k']=='shed' and b['g'].area<14 and len(CT.query(b['g'].centroid,predicate='intersects'))];BL[:]=[b for b in BL if b not in sh]
    TREES={'枫林城':'redmaple','鹿鸣原':'redmaple','樱花小镇':'sakura'};LB=[(l['t'],l['x'],l['y']) for l in W['labels'] if l['c'] in('town','place','ham')]
    B2=STRtree([b['g'] for b in BL])
    for a in big:
        g=a['g'];m=list(g.minimum_rotated_rectangle.exterior.coords);i=0 if math.dist(m[0],m[1])>math.dist(m[1],m[2]) else 1;t=math.atan2(m[i+1][1]-m[i][1],m[i+1][0]-m[i][0]);c=g.minimum_rotated_rectangle.centroid;L=max(math.dist(m[0],m[1]),math.dist(m[1],m[2]))/2;D=min(math.dist(m[0],m[1]),math.dist(m[1],m[2]))/2
        G=lambda x,y:(c.x+math.cos(t)*x-math.sin(t)*y,c.y+math.sin(t)*x+math.cos(t)*y);R=lambda x0,y0,x1,y1:Polygon([G(x0,y0),G(x1,y0),G(x1,y1),G(x0,y1)]);inn=g.buffer(-1.5);tree=TREES.get(min(LB,key=lambda z:math.dist(z[1:],(c.x,c.y)))[0],'orange_t')
        obst=unary_union([RL[i]['l'].buffer(RL[i]['w']/2+1) for i in rt.query(g,predicate='intersects')]+[BL[i]['g'].buffer(1.4) for i in B2.query(g,predicate='intersects')] or [Point(0,0)]);inn=inn.difference(obst)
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
                    if h in(0,1,2,3,4,7): new.append(dict(k="vegbed",g=z,a=w2,pri=2.6))
                    elif h==5: new.append(dict(k='flower',g=z,a=w2,pri=2.6))
                    elif h==6: new.append(dict(k='herb',g=z,a=w2,pri=2.6))
                    elif h in(8,9):                     # half a plot dug, a shed and a barrel on the other half
                        far=G(x0+cw*.5,(Y0 if sd==0 else Y1)+(1.6 if sd==0 else -1.6));q=affinity.rotate(box(far[0]-1.5,far[1]-1.1,far[0]+1.5,far[1]+1.1),t,origin=far,use_radians=True)
                        half=max(poly(z.difference(q.buffer(1))),key=lambda u:u.area)
                        if z.buffer(.4).contains(q): BL.append(dict(parts=[(*far,3.,2.2,t,'gable',('#8b7d68','#7d8a72','#9a7a5a')[(j+r)%3])],k='shed',n=None,a=None,h=1,g=q,use='放锄头和水壶的小棚'));half=max(poly(half.intersection(R(x0,ym-H/2+3.6 if sd==0 else ym,x0+cw,ym if sd==0 else ym+H/2-3.6))) or [half],key=lambda u:u.area);PT.append(('barrel',*G(x0+cw*.5+2.3,(Y0 if sd==0 else Y1)+(1.4 if sd==0 else -1.4)),0,.8))
                        new.append(dict(k="vegbed" if h==8 else "herb",g=half,a=w2,pri=2.6))
                    elif h==10:
                        for e in range(4):
                            p=G(x0+cw*(.3 if e%2 else .72),Y0+(Y1-Y0)*(.27 if e<2 else .75)); z.buffer(-1).contains(Point(p)) and PT.append((tree,*p,e+j,.62))
                    else:
                        PT.append(('table',cc.x,cc.y,t,.9))
                        for e in range(3): p=G(x0+cw*(.25+.25*e),Y1-1.2 if sd else Y0+1.2); z.contains(Point(p)) and PT.append((('blooms','greens','flowerbed')[(e+j)%3],*p,t,.8))
                    C['allotments']+=1
        PT.append(('pumpwell',*G(L*.1,ym if nr==1 else -D+H/2),t,.9)) if g.contains(Point(G(L*.1,ym if nr==1 else -D+H/2))) else None
    AR+=new
pickle.dump(W,open(F0,'wb'));print('aftercare',dict(C),flush=True)
