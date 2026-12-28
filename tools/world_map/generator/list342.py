# 雪山村庄, under the snow eaves, approved by the user (2026-12-28 11:09): covered walks before the houses, lanes of trodden snow, level ice (rink.py)
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_m4=Counter();_D=json.load(open('/tmp/h/plan_雪山村庄.json'));_W=['细沙',0,0,['#eceff1','#e2e7eb','#f4f6f7'],'#ccd5db'];_K=['细沙',0,0,['#dcdfe1','#d0d5d8','#e6e8e9'],'#bcc4c9']
streets(W,_D,{r['名字']:_K if r['名字']=='炉火街' else _W for r in _D['改路']},wipe=[r['名字'] for r in _D['改路']],n=_m4)
_bt=STRtree([b['g'] for b in BL]);_B=box(11200,2700,11800,4000);_rd=STRtree([g for v in W['surf']['m'].values() for g in v if g.intersects(_B)]);_dv=[a['g'] for a in AR if (a['k'] in('dvf','dvg','dvs','parking','bay','lbay','kbay','tact','water','ice') ) and a['g'].intersects(_B)];_dt=STRtree(_dv);_C={'dropk','tactile'};_hard=[p for p in PT if _B.contains(Point(p[1],p[2])) and p[0] not in LOOSE|_C];_ht=STRtree([Point(p[1],p[2]) for p in _hard]);_why=Counter();_gone=set()
_UN={'bench','bin','potrow','pot','barrel','crates','woodpile','snowheap','sled','rack','logs','basket','blooms','flowers','planter','awl_6','chime','seat_b','table','tableset','board','bgate','birdt'};_rad=lambda k:1.75 if k=='gdoor' else 2.1 if k[:5]=='cgate' else 1.6 if k[:3]=='sr_' else .9 if k in('round','pine') else .45;_new=[]
for t in _D['街上的造型']:
    P=Polygon(ring(t['边'])).buffer(0);E=ring(t['边']);E=E if math.dist(E[0],E[1])>=math.dist(E[1],E[2]) else E[1:]+E[:1];L_=math.dist(E[0],E[1])
    Z=[_rd.geometries[i] for i in _rd.query(P,'intersects')]+[_dt.geometries[i] for i in _dt.query(P,'intersects')]
    for i in _ht.query(P.buffer(2.2),'intersects'):
        k=_hard[i][0]
        if k in _UN or k[:3] in('awn','awl','ski'): continue                       # belongs under the eaves, or people walk through it
        z=Point(_hard[i][1:3]).buffer(_rad(k))
        if z.intersects(P): Z.append(z);_why[k]+=1
    Z=unary_union([z.buffer(.1) for z in Z]).buffer(0) if Z else Polygon();at=lambda u,v:tuple(E[0][e]+(E[1][e]-E[0][e])*u+(E[3][e]-E[0][e])*v for e in(0,1));m=max(1,int(L_/.3));run=[];ps=[]
    for j in range(m+1):
        ok=j<m and not Polygon([at(j/m,.06),at((j+1)/m,.06),at((j+1)/m,.94),at(j/m,.94)]).intersects(Z)
        if ok: run.append(j)
        elif run:
            if (run[-1]+1-run[0])*L_/m>=min(2.6,L_*.9): ps.append((run[0]/m,(run[-1]+1)/m))
            run=[]
    if not ps: _m4['left out '+t['名字']]+=1;continue
    if len(ps)>1 or ps[0]!=(0,1): _m4['shortened for a drive or a garage']+=1
    for u,v in ps:
        q={**t,'边':r2([at(u,0),at(v,0),at(v,1),at(u,1)])};Q=Polygon(q['边']);_new.append(q);put(BL,Q,q,'#eef2f5',_bt);_m4[t['名字']]+=1;_m4['metres']+=round((v-u)*L_);_gone|={('p',tuple(p[:3])) for p in PT if p[0] in('snowheap','bush','shrub','tuft','stone') and abs(p[1]-Q.centroid.x)<15 and Q.distance(Point(p[1],p[2]))<.4}
_D['街上的造型']=_new
PT[:]=[p for p in PT if ('p',tuple(p[:3])) not in _gone]
_U=unary_union([Polygon(ring(t['边'])).buffer(.05) for t in _D['街上的造型'] if not t.get('拿掉')]);o=[]
for l in LN:                                            # a fence ends at the walk, it does not run through it
    if l['k'] in('fence','picket','hedge','lowwall','mudwall','railf','woodf','ranch','stonewall') and l['l'].intersects(_U):
        z=l['l'].difference(_U);_m4['fence cut']+=1
        for u in getattr(z,'geoms',[z]):
            if u.geom_type=='LineString' and u.length>.6: o.append({**l,'l':u})
    else: o.append(l)
LN[:]=o
_D['街上的造型']=[t for t in _D['街上的造型'] if not t.get('拿掉')];json.dump(_D,open('/tmp/h/plan_雪山村庄_放好.json','w'),ensure_ascii=False,indent=0);print('342',dict(_m4),'left out',dict(_why))
