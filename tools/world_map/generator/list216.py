# yard things (washing lines, beds, benches, bikes ...) never stand in a fence, a wall, a trunk or in each other
import numpy as np, collections as _co
_Z=json.load(open('/tmp/h/sz.json'));_MV=['well','vending','bikerack','sandpit','swing','table','cloth','cloth_w','greens','flowerbed','cart','barrow','bench','bike','pottedtree','crate','barrel','blooms','hay','rug_b']
_KEEP={'well','vending','bikerack','cart'};_TR={'orange_t','round','bamboo_t','palm','pine','redmaple','sakura','jpine','ginkgo','birch','olive','cloudtree','banana','acacia','maple','lamp','gaslamp','lantern','toro'}
_CAR={'car','car2','car_r','car_g','car_y','car_w','car_v','car_b','van','lorry','bus'}
def _rc(k,x,y,r,s,sh=.1):
    a,b=(max(.1,float(v)*s/2-sh) for v in _Z[k]);c,q=math.cos(r),math.sin(r);return shapely.Polygon([(x+u*c-v*q,y+u*q+v*c) for u,v in((-a,-b),(a,-b),(a,b),(-a,b))])
import shapely
_RF=STRtree([b['g'] for b in BL])
IT=[i for i,t in enumerate(PT) if t[0] in _MV];G={i:_rc(*PT[i][:5]) for i in IT}
def _onroof(i): t=PT[i];return t[0] in('pottedtree','bench','table','greens','flowerbed','crate','barrel','blooms') and any(_RF.geometries[int(j)].buffer(.3 if t[0]=='pottedtree' else -.5).contains(Point(t[1],t[2])) for j in _RF.query(Point(t[1],t[2]),predicate='intersects'))
roof={i for i in IT if _onroof(i)}
_FL=[l['l'].buffer(.12 if l['k']=='fence' else .28) for l in LN if l['k'] in('fence','lowwall','whitewall','mudwall','stonewall','hedge','adobewall','wall')];_FT=STRtree(_FL)
_FX=[t for t in PT if t[0] in _TR];_FG=[Point(t[1],t[2]).buffer(.35) for t in _FX];_CG=[_rc(*t[:5]) for t in PT if t[0] in _CAR and isinstance(_Z.get(t[0]),list)]
_HG=[Point(t[1],t[2]).buffer(.45) for t in PT if t[0]=='hedge']
_FT2=STRtree(_FG+_CG+_HG);_BB=[b['g'] for b in BL];_SF=[u for v in S['m'].values() for u in v]+S['w']+S['f']+[a['g'] for a in AR if a['k'] in('water','pond','pool','lake','asphalt','parking','track_o','pitch','court_t','dv','dva','dvb','dvc','dvd','dve','dvf','dvg','drive','cway')]
_CW=[u for v in S['m'].values() for u in v];_CT=STRtree(_CW);_ST=STRtree(_SF);cur=dict(G);IL=list(IT);PTn=list(PT);pr={k:i for i,k in enumerate(_MV)}
_T0=STRtree([G[i] for i in IL]);bad=set();why=_co.Counter();_PF=STRtree(S['f']+[r['l'].buffer(r.get('w',2)/2) for r in RD if not r.get('gone') and r['c'] in('path','track')])
a,b=_PF.query([G[i] for i in IL],predicate='intersects')
for i,j in zip(a.tolist(),b.tolist()):
    if IL[i] not in roof and PT[IL[i]][0] in('hay','greens','flowerbed','blooms','cloth','sandpit','swing','barrow','cart','table') and G[IL[i]].intersection(_PF.geometries[j]).area>.15*G[IL[i]].area and IL[i] not in bad: bad.add(IL[i]);why['path '+PT[IL[i]][0]]+=1
a,b=_FT.query([G[i] for i in IL],predicate='intersects')
for i in a.tolist(): 
    if IL[i] not in roof: bad.add(IL[i]);why['fence']+=1
a,b=_FT2.query([G[i] for i in IL],predicate='intersects')
for i,j in zip(a.tolist(),b.tolist()):
    if IL[i] not in roof and PT[IL[i]][0] not in('blooms','flowerbed','bikerack','vending') : bad.add(IL[i]);why['trunk']+=1
a,b=_RF.query([G[i] for i in IL],predicate='intersects')
for i,j in zip(a.tolist(),b.tolist()):
    g=G[IL[i]]
    if IL[i] not in roof and PT[IL[i]][0] not in('bikerack','vending','cart','well','hay') and g.intersection(_BB[j]).area>(.3 if PT[IL[i]][0]=='pottedtree' else .12)*g.area: bad.add(IL[i]);why['wall']+=1
a,b=_T0.query([G[i] for i in IL],predicate='intersects')
for i,j in zip(a.tolist(),b.tolist()):
    i,j=IL[i],IL[j]
    if i<j and i not in roof and j not in roof:
        th=.5 if PT[i][0]==PT[j][0] and PT[i][0] in('blooms','greens') else .2
        if G[i].intersection(G[j]).area>th*min(G[i].area,G[j].area):
            k=max((i,j),key=lambda q:(pr[PT[q][0]],q));bad.add(k);why['+'.join(sorted((PT[i][0],PT[j][0])))]+=1
print('things',len(IL),'bad',len(bad),dict(why));res=_co.Counter();rm=set();ch=[]
KD=STRtree([Point(PT[i][1],PT[i][2]) for i in IL])
for i in sorted(bad,key=lambda q:(pr[PT[q][0]],q)):
    k,x,y,r,s=PT[i][:5];p=Point(x,y);H=p.buffer(6.5+3)
    obs=[_FL[int(j)].buffer(.12) for j in _FT.query(H,predicate='intersects')];bar=[_FL[int(j)] for j in _FT.query(H,predicate='intersects')]+[_BB[int(j)] for j in _RF.query(H,predicate='intersects')]
    obs+=[_BB[int(j)].buffer(.15) for j in _RF.query(H,predicate='intersects')]+[_FT2.geometries[int(j)].buffer(.05) for j in _FT2.query(H,predicate='intersects')]+([_SF[int(j)] for j in _ST.query(H,predicate='intersects')] if k!='pottedtree' else [_CW[int(j)].buffer(.4) for j in _CT.query(H,predicate='intersects')])
    obs+=[cur[IL[int(j)]] for j in KD.query(H,predicate='intersects') if IL[int(j)]!=i and IL[int(j)] not in rm and IL[int(j)] in cur and not(IL[int(j)] in bad and pr[PT[IL[int(j)]][0]]>=pr[k] and IL[int(j)]>i)]
    O=shapely.unary_union(obs);B=shapely.unary_union(bar) if bar else None;hit=None
    if B is not None and B.contains(p): B=None
    shapely.prepare(O)
    for sc in((1,.85,.72) if k in('cloth','cloth_w','greens','flowerbed','blooms','sandpit','swing','table') else (1,)):
        for rot in(0,math.pi/2):
            C=[(x+d*math.cos(q*math.pi/8),y+d*math.sin(q*math.pi/8)) for d in(0,.2,.4,.6,.8,1.2,1.7,2.3,3,3.8,4.7,5.6,6.5) for q in range(16 if d else 1)]
            R=np.array([_rc(k,cx,cy,r+rot,s*sc,.02) for cx,cy in C]);ok=~shapely.intersects(O,R)
            if B is not None: ok&=~shapely.intersects(B,shapely.linestrings([[(x,y),(cx+.01,cy)] for cx,cy in C]))
            w=np.flatnonzero(ok)
            if len(w): c=C[w[0]];cand=(math.hypot(c[0]-x,c[1]-y)+(.6 if rot else 0)+(1-sc)*6,c,r+rot,s*sc);hit=cand if hit is None or cand[0]<hit[0] else hit
        if hit and hit[0]<3: break
    if hit: PTn[i]=(k,round(hit[1][0],2),round(hit[1][1],2),hit[2],round(hit[3],3),*PT[i][5:]);cur[i]=_rc(*PTn[i][:5]);res['moved']+=1
    elif k in _KEEP: res['left '+k]+=1
    else: rm.add(i);cur.pop(i,None);res['gone '+k]+=1
    ch.append((k,round(x),round(y),bool(hit)))
PT[:]=[t for i,t in enumerate(PTn) if i not in rm];json.dump(ch,open('/tmp/bt/z216.json','w'));print(dict(res))
