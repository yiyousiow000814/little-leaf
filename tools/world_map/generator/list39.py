# a path does not curl up at its end
_Q39=_c28.Counter()
def _hooks39():
    R=[r for r in RD if r['c'] in('path','alley','track','trail') and r['l'].length>9];AL=[r for r in RD if r['c'] not in('ghost',) and r['l'].length>1];T=STRtree([r['l'] for r in AL]);n=0
    A=lambda a,b:math.atan2(b[1]-a[1],b[0]-a[0]);W2=lambda t:(t+math.pi)%(2*math.pi)-math.pi
    for r in R:
        for e in(0,1):
            C=[c[:2] for c in r['l'].coords];C=C if e==0 else C[::-1]
            if len(C)<3: continue
            s=0;cut=None
            for i in range(1,len(C)-1):
                s+=math.dist(C[i-1],C[i])
                if s>7: break
                j=i+1
                if abs(W2(A(C[i],C[j])-A(C[i-1],C[i])))>1.35 and math.dist(C[i-1],C[i])>.2: cut=i
                elif i+2<len(C) and math.dist(C[i],C[j])<2 and abs(W2(A(C[j],C[j+1])-A(C[i-1],C[i])))>1.9: cut=j
            if cut is None or len(C)-cut<2: continue
            P=Point(C[cut]);o=[AL[int(k)] for k in T.query(P,predicate='dwithin',distance=8) if AL[int(k)] is not r]
            # cut back to the first point that still meets another way
            m=None
            for k in range(cut,min(cut+4,len(C)-1)):
                if any(z['l'].distance(Point(C[k]))<z['w']/2+.4 for z in o): m=k;break
            if m is None: continue
            if m<1 or sum(math.dist(C[k],C[k+1]) for k in range(m))>8 or math.dist(C[0],C[m])>4.5: continue
            old=LineString(C[:m+1]);new=C[m:];new=new if e==0 else new[::-1];r['l']=LineString(new);n+=1
            keep=unary_union([z['l'].buffer(z['w']/2+.05) for z in o]+[r['l'].buffer(r['w']/2+.05)]);z=old.buffer(r['w']/2+.5).difference(keep)
            if r['c'] in('path','alley'): _clip28(z.buffer(.01),('f','pa','ed'))
            if n<40: print('hook',r['c'],[round(v) for v in C[0]],round(old.length,1))
    _Q39['curled end']+=n
try: _hooks39()
except Exception as _e: import traceback;print('list39 failed',traceback.format_exc()[-600:])
print('list39',dict(_Q39))
