# ---- loose bits of ground between a yard and the street join the yard; its wall moves out to the new edge
kY=[i for i,a in enumerate(AR) if a['k'] in('garden','jgarden','court','court_d','yard','sandlot','snowlot') and a.get('yd')];pos={i:n for n,i in enumerate(YI)}
aK=[i for i,a in enumerate(AR) if a['k'] not in('urban','glade','meadow','graze','longgrass','swath','shoal','mist','walk','cloud','fern','herb') and not a['g'].is_empty];AG=[AR[i]['g'] for i in aK];AGt=STRtree(AG)
trk=[r['l'].buffer(r['w']/2) for r in RD if not r.get('gone') and r['c'] in('track','trail','path','steps','ped','alley') and r['l'].length>1];TRt=STRtree(trk);rl=[r['l'].buffer(3) for r in W['rails'] if not r.get('gone')];RLt=STRtree(rl);dG=[d['g2'] for d in AD];DGt=STRtree(dG);wl=[l['l'].buffer(1) for l in LN if l['k'] in('swale','brook','ditch','canal','drain')];WLt=STRtree(wl)
try: _wa=pickle.load(open('/tmp/bt/water152.pkl','rb'))
except Exception: _wa=[]
WAt=STRtree(_wa);seen={};ext=collections.defaultdict(list)
for i in kY:
    Y=AR[i]['g']
    if Y.area>1500: continue
    z=box(*Y.buffer(11).bounds);occ=uu([near(MT,HARD,z),near(WT,S['w'],z),near(FT,S['f'],z),near(BT,bg,z),near(AGt,AG,z),near(TRt,trk,z),near(RLt,rl,z),near(DGt,dG,z),near(WLt,wl,z),near(WAt,_wa,z)])
    for u in _p(z.difference(occ.buffer(.25,join_style=2).buffer(-.25,join_style=2))):
        if u.area<.6 or u.area>230 or u.intersects(z.exterior): continue
        k=(round(u.centroid.x,1),round(u.centroid.y,1))
        s=u.buffer(.35).intersection(Y.boundary).length
        if s>1.2 and (k not in seen or s>seen[k][0]): seen[k]=(s,i,u)
for s,i,u in seen.values(): ext[i].append(u)
_c['loose bits of ground']=len(seen);print('loose',len(seen),round(sum(v[2].area for v in seen.values())),round(time.time()-t9),flush=True)
NEW={}
for i in set(ext)|{YI[j] for j in list(addY)+list(cutY)}:
    a=AR[i];Y=a['g'];j=pos[i];g=uu([Y]+[u.buffer(.32,join_style=2) for u in ext.get(i,[])]+[d.buffer(.05) for d in addY.get(j,[])])
    if ext.get(i): z=box(*g.bounds).buffer(2);g=g.buffer(.3,join_style=2).buffer(-.3,join_style=2).difference(uu([near(BT,bg,z),near(WT,S['w'],z),near(MT,HARD,z),near(FT,S['f'],z)]+[AG[int(q)] for q in AGt.query(z,predicate='intersects') if aK[int(q)]!=i and AR[aK[int(q)]]['k'] in YK]))
    if cutY.get(j): g=g.difference(uu([d.buffer(.02) for d in cutY[j]]))
    P=[u for u in _p(g.buffer(-.3).buffer(.3,join_style=2).intersection(g)) if u.area>1.5];NEW[i]=P
new9=[]
for i,P in NEW.items():
    a=AR[i];Y0=a['g']
    if not P: a['g']=Polygon();_c['yards used up']+=1;continue
    P.sort(key=lambda u:-u.area);a['g']=P[0];new9+=[dict(a,g=u) for u in P[1:]]
    if ext.get(i):
        out=uu([u.buffer(.5) for u in ext[i]]);U=uu(P);inn=U.buffer(-.75);K=collections.Counter()
        for j in LT.query(out,predicate='intersects'):
            l=LN[wi[int(j)]]
            q=l['l'].intersection(out.intersection(inn))
            if q.length>.8: wc[wi[int(j)]].append(out.intersection(inn).buffer(.05));K[l['k']]+=q.length
        if K and K.most_common(1)[0][1]>2.5:
            kk=K.most_common(1)[0][0];z=U.buffer(3);ring=uu(_p(U.buffer(-.42,join_style=2)));e=(ring.boundary if not ring.is_empty else LineString()).intersection(uu(ext[i]).buffer(.2)).difference(uu([near(BT,bg,z).buffer(.7)]+[d['g2'].buffer(.45,join_style=2) for d in [AD[int(q)] for q in DGt.query(z,predicate='intersects')]]+[q['g'].buffer(.3,join_style=2) for q in doorP if q['g'].intersects(U)]+[LN[wi[int(q)]]['l'].buffer(1.3) for q in LT.query(z,predicate='intersects')]))
            e=linemerge(e) if e.geom_type=='MultiLineString' else e
            for q in _l(e):
                if q.length>1.6: LN.append(dict(k=kk,l=q.simplify(.05)));_c['walls moved out']+=1
AR+=new9;print('yards',len(NEW),dict(_c),round(time.time()-t9),flush=True)
_nw=[n for n in range(len(LN)-_c['walls moved out'],len(LN))]
# ---- walls: they end at the drive, and where the wall of a house is the border no second wall stands against it
bw=0
for n,j in enumerate(wi):
    l=LN[j]['l']
    if l.length<.1: continue
    o=l
    if j in wc: o=o.difference(uu(wc[j]))
    if LN[j]['k']!='hedge' or True:
        h=near(BT,bg,l.buffer(1.2))
        if not h.is_empty:
            q=o.intersection(h.buffer(.8,join_style=2))
            rem=[u for u in _l(linemerge(q) if q.geom_type=='MultiLineString' else q) if u.length>2.4]
            if rem: o=o.difference(uu([u.buffer(.03,cap_style=2) for u in rem]));bw+=1
    if o is l: continue
    o=linemerge(o) if o.geom_type=='MultiLineString' else o;q=[u for u in _l(o) if u.length>1.7 or u.length>=l.length-.1]
    LN[j]['l']=q[0] if q else LineString([(0,0),(0,.01)]);LN+=[dict(LN[j],l=u) for u in q[1:]]
_c['walls that stood against a house']=bw
# ---- what is drawn
for n,d in enumerate(AD):
    if 'yard' in d: continue
    a=d['p'][3]%(2*math.pi);k=d['k'];mat=d['mat'];g=d['g2']
    if mat=='dvw' and (d['g'] if 'g' in d else g).area>12 and 'h' in d and g.area<d['g'].area*1.25:
        F=d['F'];xs,e=d['xs'],d['e'];ap=Polygon([F(xs-.9,-2.2),F(xs+1.0,-2.2),F(xs+1.0,2.2),F(xs-.9,2.2)]).intersection(g);S_=[Polygon([F(xs+.9,y-.34),F(e-.2,y-.34),F(e-.2,y+.34),F(xs+.9,y+.34)]).intersection(g) for y in(-.82,.82)]
        AR.append(dict(k='dvl',g=g,a=a,pri=3.3));AR+=[dict(k='dvc' if k!='c' else 'dvf',g=u,a=a,pri=3.31) for u in _p(uu([ap]+S_))]
    else: AR.append(dict(k='dvf' if mat=='dvw' else mat,g=g,a=a,pri=3.3))
for q in doorP:
    q['g']=q['g'];AR.append(dict(k={'a':'dvf','b':'dvc','c':'dvf','d':'dvs','e':'dvp'}[q['k']],g=q['g'],a=0,pri=3.32))
# a roof over some of the places
for d in D:
    r=d['r']
    if d['e']>2.9 and r.random()<.13:
        x,y=d['F'](.05,0);z=Polygon([d['F'](a_,b_) for a_,b_ in((-3,-1.75),(3,-1.75),(3,1.75),(-3,1.75))])
        if near(BT,bg,z).intersection(z).area<.3 and not any(PT[int(j)][0] in('round','sakura','pine','lamp') for j in PTt.query(z.buffer(1),predicate='contains')): newP.append(({'b':'cport_g','e':'cport_g'}.get(d['k'],('cport_w','cport_v')[r.random()<.35]),round(x,2),round(y,2),d['p'][3],1));_c['roofs over a place']+=1
ob=STRtree([d['g2'] for d in AD]+[q['g'] for q in doorP]);SOFT={'bench','flowerbed','greens','round','bush','swing','sandpit','table','tableset','hedge','pottedtree','blooms','stone','tuft','rock','woodpost','well','cloth','hive','barrow','barrel','crate','bike','orange_t','pine','sakura','palm','birch','redmaple','jpine','bamboo_t','reeds','fern','watertank','toro','rack','logs','rocks','flowers','shrub','maple','olive','cloudtree','ginkgo','planter','roundbed','pot','basket','lantern','stump'}
for i,p in enumerate(PT):
    if p[0] in SOFT and i not in drop and len(ob.query(pts[i].buffer(.35),predicate='intersects')): drop.add(i);_c['things off the drives']+=1
for j,q in mv.items(): PT[j]=(PT[j][0],round(q[0],2),round(q[1],2),*PT[j][3:])
PT[:]=[p for i,p in enumerate(PT) if i not in drop]+[(p[0],round(p[1],2),round(p[2],2),p[3],p[4]) for p in newP]
json.dump(GONEPADS,open('/tmp/bt/gonepads.json','w'));AR[:]=[a for a in AR if not a['g'].is_empty]
print(dict(_c),collections.Counter(d['mat'] for d in AD),round(time.time()-t9),flush=True)
