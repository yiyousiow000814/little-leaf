# no tree islands where containers, cranes and lorries move; no car parked on a street tree
FQ=[Point(t[1],t[2]) for t in PT if t[0] in('gantry','stscrane','portcrane','reach','cont_b','cont_b2','lorry','forklift')]+[r['l'] for r in W['rails'] if not r.get('gone')];fq=STRtree(FQ)
BG=STRtree([a['g'] for a in AR if a['k'] in('asphalt','quay')]);out=[];keep=[]
for a in AR:
    c=a['g'].representative_point()
    if a['k']=='pkisle' and len(BG.query(c,predicate='intersects')) and sum(1 for j in fq.query(c,predicate='dwithin',distance=32))>=3: out.append(a)
_ot=STRtree([a['g'] for a in out]);_id={id(a) for a in out};AR[:]=[a for a in AR if id(a) not in _id]
TK={'round','pine','sakura','palm','birch','redmaple','ginkgo','orange_t','bamboo_t','cedar','jpine','maple','olive','tree','acacia','shrub','bush'};n0=len(PT)
PT[:]=[t for t in PT if not(t[0] in TK and len(_ot.query(Point(t[1],t[2]),predicate='dwithin',distance=.5))) and not(t[0]=='car_w' and abs(t[1]-24476)<1.5 and abs(t[2]-6607)<1.5)]
print('islands out',len(out),'things out',n0-len(PT));json.dump([[round(a['g'].centroid.x),round(a['g'].centroid.y),7] for a in out],open('/tmp/bt/z229.json','w'))
