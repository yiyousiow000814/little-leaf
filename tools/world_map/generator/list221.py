# nothing lies under a lorry or a parked car
_v=json.load(open('/tmp/bt/veh221.json'));_D={'sacks','crates','logs','crow','cone','crate','stone','rock','rebar','palletrow','blooms'};_M={'paypost','psign','bin'};n=[0,0]
_KA=STRtree([u for v in S['m'].values() for u in v]);out=[]
_VV=[Point(t[1],t[2]) for t in PT if t[0][:3]=='car' or t[0] in('van','lorry')];_VT=STRtree(_VV)
Q={}
for k,L in _v.items():
    if k.split('|')[0] in('crane','forklift'): continue
    b=k.split('|')[1]
    if b in _D|_M: Q.setdefault(b,set()).update(map(tuple,L))
for t in PT:
    if t[0] in Q and (round(t[1]),round(t[2])) in Q[t[0]]:
        if t[0] in _D: n[0]+=1;continue
        for d in(1.6,2.2,2.8,3.4,4):
            c=[(t[1]+d*math.cos(i*math.pi/4),t[2]+d*math.sin(i*math.pi/4)) for i in range(8)];c=[q for q in c if not len(_VT.query(Point(q),predicate='dwithin',distance=2.6)) and not len(_KA.query(Point(q),predicate='dwithin',distance=.5))]
            if c: t=(t[0],round(c[0][0],2),round(c[0][1],2),*t[3:]);n[1]+=1;break
    out.append(t)
PT[:]=out;print('under cars: gone, moved',n)
