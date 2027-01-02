# as list94, but a parapet does not count as pavement: where it stopped before a bridge or a stream cut a corner out of it, the strip is closed from one side to the other
import pickle as _pk94
_wa94=_pk94.load(open('/tmp/bt/water51.pkl','rb'));_wa94=[g.buffer(0) for g in getattr(_wa94,'geoms',[_wa94])];_wt94=_T48(_wa94)
_P94=list(S['w'])+[g for g in S['bo'] if hasattr(g,'area')];_pt94=_T48(_P94);_M94=[g for v in S['m'].values() for g in v];_mt94=_T48(_M94)
_in94=lambda t,x,y:len(t.query(Point(x,y),predicate='intersects'))>0
_n94=[];_o94=[];_pat94=_T48(list(S['pa']))
for r in RD:
    if r['c'] not in('main','street','lane','rural') or r.get('tn') or r['l'].length<8: continue
    l=r['l'];h=r['w']/2
    if not len(_pat94.query(l,predicate='dwithin',distance=h+4)): continue
    L=l.length;N=int(L/.5)
    for e in(1,-1):
        st=[]
        for k in range(N+1):
            s=k*.5;a,b=l.interpolate(max(0,s-.7)),l.interpolate(min(L,s+.7));d=math.dist((a.x,a.y),(b.x,b.y)) or 1;c=l.interpolate(s);n=(-(b.y-a.y)/d*e,(b.x-a.x)/d*e)
            if not len(_pat94.query(c,predicate='dwithin',distance=h+13)): st.append(('m',c,n,h));continue
            f=lambda v:(c.x+n[0]*v,c.y+n[1]*v);v=h-.6
            while v<h+3 and _in94(_mt94,*f(v)): v+=.2
            if v>=h+3: st.append(('m',c,n,v));continue
            st.append(('p' if _in94(_pt94,*f(v+.8)) else 'w' if _in94(_wt94,*f(v+.8)) else 'o',c,n,v))
        k=0
        while k<=N:
            if st[k][0]=='p' or st[k][0]=='m': k+=1;continue
            j=k
            while j<=N and st[j][0] in 'wo': j+=1
            z=st[k:j]
            if k>0 and j<=N and st[k-1][0]=='p' and st[j][0]=='p' and (j-k)*.5<30:
                Q=z[len(z)//2];Q=Point(Q[1].x+Q[2][0]*Q[3],Q[1].y+Q[2][1]*Q[3])
                if not(any(q[0]=='w' for q in z) or len(_pat94.query(Q,predicate='dwithin',distance=3.5))):
                    _o94.append((round(Q.x),round(Q.y),(j-k)*.5));k=j;continue
                w=[]
                for q in(st[max(0,k-6)],st[min(N,j+5)]):
                    v=q[3]
                    while v<q[3]+4 and _in94(_pt94,q[1].x+q[2][0]*(v+.3),q[1].y+q[2][1]*(v+.3)): v+=.2
                    w.append(min(3.2,max(1.2,v-q[3])))
                Z=st[max(0,k-2):j+2];m=len(Z)-1;wd=lambda i:w[0]+(w[1]-w[0])*i/m
                g=Polygon([(q[1].x+q[2][0]*(q[3]-.25),q[1].y+q[2][1]*(q[3]-.25)) for q in Z]+[(q[1].x+q[2][0]*(q[3]+wd(i)),q[1].y+q[2][1]*(q[3]+wd(i))) for i,q in reversed(list(enumerate(Z)))]).buffer(0)
                g=g.difference(unary_union([_M94[int(i)] for i in _mt94.query(g,predicate='intersects')]))
                for q in getattr(g,'geoms',[g]):
                    if q.geom_type=='Polygon' and q.area>.3: S['w'].append(q);_n94.append((round(q.centroid.x),round(q.centroid.y),round(q.area),r['c']))
            k=j
print('pavement goes on over the water',len(_n94),_n94)
print('other gaps',len(_o94),_o94[:60])
