# bus stops that stand face to face: with both buses in, nobody gets by.  The two boxes are set tail to tail, one bus length apart (London, Edinburgh); shelter and sign go along
import math,collections
_RS61=[r for r in RD if r['c'] in('main','street','lane','rural','hw') and not r.get('tn') and r['l'].length>5];_RT61=_T48([r['l'] for r in _RS61]);_Q61=collections.Counter()
_dl61=lambda r:(lambda q:(lambda a,b,h:((b.x-a.x)/h,(b.y-a.y)/h))(*(lambda a,b:(a,b,math.dist((a.x,a.y),(b.x,b.y)) or 1))(r['l'].interpolate(max(0,q-1.5)),r['l'].interpolate(min(r['l'].length,q+1.5)))))
_BX61=[i for i,p in enumerate(PT) if p[0]=='busbox'];_M61=[g for v in S['m'].values() for g in v];_mt61=_T48(_M61);_wt61=_T48(list(S['w']));_bt61=_T48([b['g'] for b in BL])
_ND61=[Point(r['l'].coords[k]) for r in _RS61 for k in(0,-1) if len(_RT61.query(Point(r['l'].coords[k]),predicate='dwithin',distance=1.5))>1];_nt61=_T48(_ND61)
_OB61=[(p[0],Point(p[1:3])) for p in PT if p[0][:3]=='zeb' and p[0][3:].isdigit() or p[0] in('xing','stopline','signal','dropk')];_ot61=_T48([q for _,q in _OB61]);_done61=set();_left61=[]
def _slide61(i,dr):                                         # the box i with its shelter goes dr metres along its road, the same distance from the kerb
    p=PT[i];q=Point(p[1:3]);r=_RS61[int(_RT61.nearest(q))];l=r['l'];s=l.project(q);t=_dl61(r)(s);c=l.interpolate(s);n=(-t[1],t[0]);o=(q.x-c.x)*n[0]+(q.y-c.y)*n[1];s2=s+dr*(1 if o<0 else -1)     # left hand traffic: a box on the left of the line goes with it
    if not 20<s2<l.length-20: return None
    f=lambda u,v:(lambda c,t:(c.x-t[1]*v+t[0]*u,c.y+t[0]*v+t[1]*u))(l.interpolate(s2),_dl61(r)(s2))
    if abs(math.atan2(_dl61(r)(s2-7)[0]*_dl61(r)(s2+7)[1]-_dl61(r)(s2-7)[1]*_dl61(r)(s2+7)[0],1))>.1: return None
    e=1 if o>0 else -1;w=r['w']/2
    for u in(-6.6,0,6.6):
        if not len(_mt61.query(Point(f(u,o+e*.9)),predicate='intersects')) or not len(_mt61.query(Point(f(u,0)),predicate='intersects')): return None
    k=Point(f(0,e*w))
    if len(_nt61.query(k,predicate='dwithin',distance=19)) : return None
    if any(_OB61[int(j)][1].distance(k)<(8.6 if _OB61[int(j)][0]=='dropk' else 14 if _OB61[int(j)][0]!='stopline' else 11) for j in _ot61.query(k,predicate='dwithin',distance=14.5)): return None
    mv=[(i,f(0,o))];t2=_dl61(r)(s2);da=math.atan2(t2[1],t2[0])-math.atan2(t[1],t[0])
    for j,z in enumerate(PT):
        if j!=i and (z[0].startswith('bs_') or z[0] in('bin','tactile','bench') and 0) and abs(z[1]-p[1])<9 and abs(z[2]-p[2])<9:
            u=(z[1]-c.x)*t[0]+(z[2]-c.y)*t[1];v=(z[1]-c.x)*n[0]+(z[2]-c.y)*n[1]
            if v*e>0 and math.dist(z[1:3],p[1:3])<8.5:
                g=f(u,v);a=Polygon([f(u+a_,v+b_) for a_,b_ in((-3.2,-.8),(3.2,-.8),(3.2,.8),(-3.2,.8))])
                if len(_bt61.query(a,predicate='intersects')): return None
                mv.append((j,g))
    if len(mv)<2: return None
    return mv,da
for a in _BX61:
    if a in _done61: continue
    for b in _BX61:
        if b<=a or b in _done61 or abs(PT[a][1]-PT[b][1])>16 or abs(PT[a][2]-PT[b][2])>16: continue
        p,q=PT[a],PT[b];r=_RS61[int(_RT61.nearest(Point((p[1]+q[1])/2,(p[2]+q[2])/2)))];l=r['l'];m=l.project(Point((p[1]+q[1])/2,(p[2]+q[2])/2));t=_dl61(r)(m);d=(q[1]-p[1])*t[0]+(q[2]-p[2])*t[1];o=(q[1]-p[1])*-t[1]+(q[2]-p[2])*t[0]
        if abs(o)<2 or abs(o)>7.5 or abs(d)>14.5: continue
        # how far b is ahead of a, seen along the way a drives
        sa=1 if ((p[1]-l.interpolate(m).x)*-t[1]+(p[2]-l.interpolate(m).y)*t[0])<0 else -1;d*=sa;hit=None      # d>0: b lies ahead of a
        for g in(16,18,21,25,30,36,44,52):
            for i,(w_) in((a,g+d),(b,g+d),(a,d-g),(b,d-g)):      # each drives on until the tails are clear; else back until the heads are clear
                x=_slide61(i,w_)
                if x: hit=(i,x,w_);break
            if hit: break
        if hit:
            for j,g in hit[1][0]: z=PT[j];PT[j]=(z[0],round(g[0],2),round(g[1],2),round(z[3]+hit[1][1],4),*z[4:])
            _done61|={a,b};_Q61['set apart']+=1
        else: _Q61['no room']+=1;_left61.append((round(p[1]),round(p[2]),r['w'],r['c'],r.get('n')))
        break
print('bus stops face to face',dict(_Q61),_left61[:60])
