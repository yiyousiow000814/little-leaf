# a path does not wriggle on open ground: four or more sharp swings within 45 m become one easy curve, unless the slope is steep or a house, water or another road is in the way
def _wig(l):
    n=int(l.length//3)
    if n<8: return None
    p=[l.interpolate(k*3).coords[0] for k in range(n+1)];h=[math.atan2(p[k+1][1]-p[k][1],p[k+1][0]-p[k][0]) for k in range(n)];run=[];s=0
    for k in range(n-1):
        q=(h[k+1]-h[k]+math.pi)%(2*math.pi)-math.pi
        if q*s<0 and abs(q)>.08:
            if abs(s)>.87: run.append(k)
            s=0
        s+=q
    if abs(s)>.87: run.append(n-1)
    g=[a for a in range(len(run)-3) if (run[a+3]-run[a])*3<45]
    return (max(0,run[g[0]]*3-22),min(l.length,run[g[-1]+3]*3+16)) if g else None
_wt=STRtree([b['g'] for b in BL]);_wa=[a['g'] for a in AR if a['k'] in('water','paddyw','field','yard','court')];_wat=STRtree(_wa);_wr=STRtree([r['l'] for r in RD]);_sn=0
for r in RD:
    if r['c'] in('ghost','hw','main','ramp') or r.get('tn') or r.get('br'): continue
    w=_wig(r['l'])
    if not w: continue
    a,b=w;l=r['l'];A,B=l.interpolate(a),l.interpolate(b);d=A.distance(B)
    if d<8 or abs(_gz(A.x,A.y)-_gz(B.x,B.y))/d>.24: continue
    A0,B0=l.interpolate(max(0,a-6)),l.interpolate(min(l.length,b+6));u=lambda P,Q:((Q.x-P.x)/max(.1,P.distance(Q)),(Q.y-P.y)/max(.1,P.distance(Q)));ta=u(A0,A) if a>1 else u(A,B);tb=u(B,B0) if b<l.length-1 else u(A,B);k=d*.36
    P=[(A.x,A.y),(A.x+ta[0]*k,A.y+ta[1]*k),(B.x-tb[0]*k,B.y-tb[1]*k),(B.x,B.y)];m=[tuple(sum(c*q[j] for c,q in zip(((1-t)**3,3*(1-t)**2*t,3*(1-t)*t*t,t**3),P)) for j in(0,1)) for t in [i/16 for i in range(17)]];z=LineString(m).buffer(r['w']/2+1)
    if len(_wt.query(z,predicate='intersects')) or len(_wat.query(z,predicate='intersects')): continue
    old=substring(l,a,b)
    if any(RD[i] is not r and RD[i]['l'].distance(old)<2 and RD[i]['l'].distance(A)>3 and RD[i]['l'].distance(B)>3 for i in _wr.query(old.buffer(2))): continue
    pre=list(substring(l,0,a).coords) if a>.5 else [];post=list(substring(l,b,l.length).coords) if b<l.length-.5 else [];r['l']=LineString(pre[:-1]+m+post[1:]);_sn+=1;print('straightened',r['c'],round(A.x),round(A.y),round(l.length-r['l'].length))
print('wriggles taken out',_sn)
