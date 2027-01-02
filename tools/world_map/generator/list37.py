# things in the yards do not lie on each other
_Q37=_c28.Counter()
def _pairs37():
    KS={'cloth','cloth_w','bench','table','flowerbed','greens','bike','vending','car','car2','car_r','car_w','car_y','car_g','car_v','sandpit','swing','slide','well','hay','cart','tableset','watertank','pottedtree','boat','blooms','bin'}
    I=[i for i,p in enumerate(PT) if p[0] in KS];T=STRtree([Point(PT[i][1:3]) for i in I]);out=set()
    # (what goes, on what, how near)
    RULE=[('bench',{'cloth','cloth_w'},1.9),('flowerbed',{'table','tableset'},1.75),('bike',{'flowerbed','greens'},1.5),('vending',{'car','car2','car_r','car_w','car_y','car_g','car_v'},2.4),('greens',{'boat'},2.8),('flowerbed',{'boat'},2.8),('blooms',{'boat'},2.2),('well',{'sandpit','cloth','swing'},2.),('swing',{'slide'},2.),('pottedtree',{'watertank','car','car2'},1.7),('bench',{'bin'},.7),('bench',{'swing','tableset'},1.6),('blooms',{'table','bike'},.8)]
    for go,on,d in RULE:
        for i in I:
            if i in out or PT[i][0]!=go: continue
            if any(I[int(b)]!=i and I[int(b)] not in out and PT[I[int(b)]][0] in on for b in T.query(Point(PT[i][1:3]),predicate='dwithin',distance=d)): out.add(i);_Q37[go+' off '+sorted(on)[0]]+=1
    for i in I:                                               # two washing lines never cross
        if i in out or PT[i][0] not in('cloth','cloth_w'): continue
        for b in T.query(Point(PT[i][1:3]),predicate='dwithin',distance=4.6):
            j=I[int(b)]
            if j<=i or j in out or PT[j][0] not in('cloth','cloth_w'): continue
            a=lambda p:LineString([(p[1]-math.cos(p[3])*4,p[2]-math.sin(p[3])*4),(p[1]+math.cos(p[3])*4,p[2]+math.sin(p[3])*4)])
            if abs(math.sin(PT[i][3]-PT[j][3]))>.25 and a(PT[i]).distance(a(PT[j]))<.6: out.add(j);_Q37['crossed washing line']+=1
    PT[:]=[p for i,p in enumerate(PT) if i not in out]
try: _pairs37()
except Exception as _e: import traceback;print('list37 failed',traceback.format_exc()[-600:])
print('list37',dict(_Q37))
def _onroad37():
    MT=STRtree([g for v in S['m'].values() for g in v]);n=len(PT);PT[:]=[p for p in PT if not(p[0] in('rocks','stone','rock','stump','logs','bush','shrub','fern') and len(MT.query(Point(p[1:3]),predicate='within')))];_Q37['stone on the road']+=n-len(PT)
_onroad37();print('list37',dict(_Q37))
