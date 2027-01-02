# lanes for speeding up and slowing down beside the motorway (exec'd in highway.py once its tunnels are known). The road is shown as 70 to 80 km/h: 130 m side by side, more than the 4 s
# of the Queensland manual, then 90 m to narrow, less than 0.6 m sideways in a second. A way on that is soon followed by a way off keeps its lane all the way: one lane for both.
def _relane():
    _RUN,_TAP=130,90;_lanes=[]
    def _lane0(P,H):                                          # the points beside the motorway at the start of a ramp: index of the last one, its place on the line and the side
        k=-1;sd=0
        for i,(p,h) in enumerate(zip(P,H)):
            s=HL.project(Point(p));q=_hp(s);t=_hd(s);o=-(p[0]-q.x)*math.sin(t)+(p[1]-q.y)*math.cos(t)
            if h>2.13 or abs(abs(o)-_EDG-h)>.12: break
            k=i;sd=1 if o>0 else -1
        return k,sd
    for r in RAMP:
        if r['h'] is None: continue
        for rev in((0,1) if r.get('n2') else (0,)):
            P=list(r['l'].coords);H=list(r['h'])
            if rev: P=P[::-1];H=H[::-1]
            k,sd=_lane0(P,H)
            if k<3: print('no lane found',r['n'],k,rev);continue
            k=max(i for i in range(k+1) if H[i]>=2.05);a,b=HL.project(Point(P[0])),HL.project(Point(P[k]));ns=(len(P)-1-r['n2']) if rev else r['ns'];_lanes.append(dict(r=r,rev=rev,k=k,sd=sd,s=b,d=1 if a>b else -1,nose=HL.project(Point(P[min(ns,len(P)-1)]))))
    _log=collections.Counter()
    for q in _lanes:
        ah=[z for z in _lanes if z is not q and z['sd']==q['sd'] and (z['s']-q['s'])*q['d']>0];z=min(ah,key=lambda z:(z['s']-q['s'])*q['d'],default=None);room=(HL.length-4-q['s']) if q['d']>0 else q['s']-4
        for a,b,t in SEG:
            if t=='t':
                e=(a if q['d']>0 else b);x=(e-q['s'])*q['d']
                if x>0: room=min(room,x-12)
        run,tap,how=_RUN,_TAP,'full'
        if z is not None:
            g=(z['s']-q['s'])*q['d']
            if z['d']!=q['d']:
                if g<2*(_RUN+_TAP)+40 and g/2<=room: run,tap,how=g/2+3,0,'one lane for on and off'
            else:
                g2=(z['nose']-q['s'])*q['d']-10
                if g2<_RUN+_TAP: room=min(room,g2);how='before the next ramp'
        if tap and run+tap>room: f=max(room,40)/(run+tap);run,tap=run*f,tap*f;how+=' short' if how=='full' else ''
        q.update(run=run,tap=tap,how=how);_log[how]+=1
    for q in _lanes:
        r=q['r'];P=list(r['l'].coords);H=list(r['h'])
        if q['rev']: P=P[::-1];H=H[::-1]
        A=[];B=[];n=int((q['run']+q['tap'])//4)
        for i in range(n,0,-1):
            u=i*4.;h=2.1*(1-_sm((u-q['run'])/q['tap'])) if q['tap'] and u>q['run'] else 2.1;A.append(_off(q['s']+q['d']*u,q['sd']*(_EDG+h)));B.append(h)
        if not q['tap']: A=[_off(q['s']+q['d']*q['run'],q['sd']*(_EDG+2.1))]+A if q['run']-n*4>1 else A;B=[2.1]*len(A)
        m=len(A)-q['k'];P=A+P[q['k']:];H=B+H[q['k']:]
        if q['rev']: P=P[::-1];H=H[::-1]
        else:
            r['ns']+=m
            if r.get('n2'): r['n2']+=m
        _d=LineString(P).length-r['l'].length;r['l']=LineString(P);r['h']=H
        if r.get('cutm'): r['cutm']+=_d                     # the lane grows at the motorway end; the place where the old road takes over stays where it is
    MOUTH.clear()
    for q in _lanes:
        r=q['r'];P=list(r['l'].coords);P=P[r['n2']:] if q['rev'] else P[:r['ns']+1];ss=[HL.project(Point(p)) for p in P];MOUTH.append((min(ss)-1,max(ss)+1,q['sd']))
    print('lanes beside the motorway',dict(_log),sorted((r['n'],round(q['run']),round(q['tap']),q['how']) for q in _lanes for r in(q['r'],) if q['how']!='full'))

_relane()
__import__('pickle').dump(dict(ramps=RAMP,rings=NEWRB,log=EXLOG,HL=HL,ex=EXO,roads=RD,rails=W['rails'],blds=BL),open('/tmp/bt/ex2.pkl','wb'))
