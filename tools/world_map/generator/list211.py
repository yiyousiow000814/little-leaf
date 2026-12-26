# road edges without their kerb line get one
import json,shapely,numpy as np
M_=[v for q in S['m'].values() for v in q];U=unary_union([u.buffer(.03) for u in M_]);_sp=lambda L:[LineString(c[i:i+9]) for c in ([list(u.coords) for u in L]) for i in range(0,len(c)-1,8)];E_=STRtree(_sp(S['ed']+S['mo']+S['bo']));_z=[];_nw=[];tot=0;hit=0
_br=[b if hasattr(b,'geom_type') else None for r in RD for b in (r.get('br') or [])];_br=[b for b in _br if b is not None]
_pg=lambda G:[LineString(c[i:i+9]) for g in G for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' for R in (p.exterior,*p.interiors) for c in [list(R.coords)] for i in range(0,len(c)-1,8)]
_sk=STRtree(_pg([a['g'] for a in AR if a['k'] in('yard','court','court_d','asphalt','parking','quay','pier','gravelc','plaza','plaza_d','platform','deck','sandlot','snowlot','schoolyard') or a['k'][:2]=='dv']+[b['g'] for b in BL]+S['f'])+_sp([l['l'] for l in LN if l['k'] in('swale','bridge','wall','whitewall','lowwall') and l['l'].geom_type=='LineString']+[b for b in _br if b.geom_type=='LineString']))
for g in getattr(U,'geoms',[U]):
    for R_ in (g.exterior,*g.interiors):
        n=max(4,int(R_.length/.6));t=np.linspace(0,R_.length,n);C_=np.asarray(R_.coords)[:,:2];D_=np.r_[0,np.cumsum(np.hypot(*np.diff(C_,axis=0).T))];X_=np.c_[np.interp(t,D_,C_[:,0]),np.interp(t,D_,C_[:,1])];P_=shapely.points(X_);ok=np.zeros(n,bool);ok[E_.query(P_,predicate='dwithin',distance=.45)[0]]=True;tot+=n;hit+=ok.sum()
        sk=np.zeros(n,bool);q_=np.where(~ok)[0]
        if len(q_): sk[q_[_sk.query(P_[q_],predicate='dwithin',distance=.6)[0]]]=True
        b=~ok&~sk;i=0
        while i<n:
            if b[i]:
                j=i
                while j+1<n and b[j+1]: j+=1
                if t[j]-t[i]>2.4: a_,b_=max(0,t[i]-.3),min(D_[-1],t[j]+.3);k0,k1=np.searchsorted(D_,[a_,b_]);_nw.append(LineString([(np.interp(a_,D_,C_[:,0]),np.interp(a_,D_,C_[:,1]))]+[tuple(c) for c in C_[k0:k1]]+[(np.interp(b_,D_,C_[:,0]),np.interp(b_,D_,C_[:,1]))]));m_=(i+j)//2;_z.append((round(float(t[j]-t[i]),1),round(X_[m_,0]),round(X_[m_,1])))
                i=j
            i+=1
S['ed']+=[q for q in _nw if q.geom_type=='LineString'];_z.sort(reverse=True);print('covered',round(hit/tot,3),'new lines',len(_z),round(sum(a[0] for a in _z)),_z[:24]);json.dump([[a[1],a[2],10] for a in _z],open('/tmp/x/z211.json','w'))
