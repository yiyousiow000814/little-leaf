# bare flat roofs get what stands on such roofs: air handlers, a water tank, panels, on houses with people a garden
import random as _r97
_t97=_T48([Point(p[1:3]) for p in PT]);_c97=__import__('collections').Counter();_big97={'helipad':11,'roofgarden':6,'solarrow':10}
_mix97={'factory':['roofgear']*5+['roofsun']*2,'ware':['roofgear']*3+['roofsun']*3,'station':['roofgear']*3+['roofsun'],'market':['roofgear']*2+['roofsun']*2,'hospital':['roofgear']*2+['roofsun','roofgarden'],'school':['roofgear','roofsun','roofsun','roofgarden'],'adobe':['roofsun','watertank'],'tower_b':['roofgear','roofsun','roofgarden','watertank','roofsun']}
_sz97={'roofgear':(3.4,1.7),'roofsun':(2.3,1.1),'roofgarden':(3.6,2.3),'watertank':(1.8,1.8)}
_new97=[]
for b in BL:
    P=b['parts'];F=[p for p in P if p[5]=='flat'];A=sum(p[2]*p[3] for p in F)
    if A<260 or b['k'] in('pdeck','canopy','footbridge','tower','temple') or b.get('n') in('星川中央站','铁路眠风分中心'): continue
    H=[PT[int(i)] for i in _t97.query(b['g'],predicate='contains')];need=min(16,int(A/170))-len(H)
    if need<1: continue
    R=_r97.Random(int(b['g'].centroid.x*7+b['g'].centroid.y*13));K=_mix97.get(b['k'],['roofgear','roofsun','roofgarden']);put=[(p[1],p[2],_big97.get(p[0],4.5)) for p in H]
    c0=b['g'].centroid;wt=0
    if b.get('n'): put.append((c0.x,c0.y,3.5))
    for p in sorted(F,key=lambda p:-p[2]*p[3]):
        x0,y0,w,d,a=[float(v) for v in p[:5]];cs,sn=math.cos(a),math.sin(a);sw=w<d;L,H2=(d,w) if sw else (w,d);j=P.index(p);n=max(1,round(need*w*d/A))
        if min(w,d)<6: continue
        rows=[-.3,.3] if H2>13 else [.22 if R.random()<.5 else -.22];cols=max(1,int(L/9.5));C=[(u,v) for v in rows for u in range(cols)];R.shuffle(C)
        if H2>26: rows=[-.36,-.12,.12,.36];C=[(u,v) for v in rows for u in range(cols)];R.shuffle(C)
        for u,v in C:
            if n<1: break
            k=R.choice(K)
            if k=='watertank' and wt: k='roofgear'
            hx,hy=_sz97[k];U=(u-(cols-1)/2)*9.2;V=v*H2
            if abs(U)+hx+1>L/2 or abs(V)+hy+.9>H2/2: continue
            if b['k']=='ware' and j==0 and (abs(V)<d*.15+hy+.5 if not sw else abs(U)<d*.15+hx+.5): continue
            e,f=(-V,U) if sw else (U,V);x,y=x0+e*cs-f*sn,y0+e*sn+f*cs
            if any(math.dist((x,y),q[:2])<q[2]+hx*.75 for q in put): continue
            box=Polygon([(x+sx*(hx+.6)*math.cos(a+(1.5708 if sw else 0))-sy*(hy+.6)*math.sin(a+(1.5708 if sw else 0)),y+sx*(hx+.6)*math.sin(a+(1.5708 if sw else 0))+sy*(hy+.6)*math.cos(a+(1.5708 if sw else 0))) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))])
            bad=False
            for m,o in enumerate(P):
                if m==j: continue
                cc,ss=math.cos(o[4]),math.sin(o[4]);Q=Polygon([(o[0]+sx*o[2]/2*cc-sy*o[3]/2*ss,o[1]+sx*o[2]/2*ss+sy*o[3]/2*cc) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))])
                if Q.intersects(box): bad=True;break
            if bad or not b['g'].buffer(.1).contains(box): continue
            wt+=k=='watertank';put.append((x,y,hx+1.2));_new97.append((k,round(x,2),round(y,2),round(a+(1.5708 if sw else 0),3),1));_c97[(b['k'],k)]+=1;n-=1
PT.extend(_new97);print('on flat roofs',len(_new97),dict(_c97))
