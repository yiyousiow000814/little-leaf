# the pavement goes on over water: where it stopped before a bridge or a stream cut a corner out of it, the strip is closed from one side to the other
import pickle as _pk80
_wa80=_pk80.load(open('/tmp/bt/water51.pkl','rb'));_wa80=[g.buffer(0) for g in getattr(_wa80,'geoms',[_wa80])];_wt80=_T48(_wa80)
_P80=list(S['w'])+list(S['pa'])+[g for g in S['bo'] if hasattr(g,'area')];_pt80=_T48(_P80);_M80=[g for v in S['m'].values() for g in v];_mt80=_T48(_M80)
_in80=lambda t,x,y:len(t.query(Point(x,y),predicate='intersects'))>0
_n80=[]
for r in RD:
    if r['c'] not in('main','street','lane','rural') or r.get('tn') or r['l'].length<8: continue
    l=r['l'];h=r['w']/2
    if not len(_wt80.query(l,predicate='dwithin',distance=h+4)): continue
    L=l.length;N=int(L/.5)
    for e in(1,-1):
        st=[]
        for k in range(N+1):
            s=k*.5;a,b=l.interpolate(max(0,s-.7)),l.interpolate(min(L,s+.7));d=math.dist((a.x,a.y),(b.x,b.y)) or 1;c=l.interpolate(s);n=(-(b.y-a.y)/d*e,(b.x-a.x)/d*e)
            f=lambda v:(c.x+n[0]*v,c.y+n[1]*v);v=h-.6
            while v<h+3 and _in80(_mt80,*f(v)): v+=.2
            if v>=h+3: st.append(('m',c,n,v));continue
            st.append(('p' if _in80(_pt80,*f(v+.8)) else 'w' if _in80(_wt80,*f(v+.8)) else 'o',c,n,v))
        k=0
        while k<=N:
            if st[k][0]=='p' or st[k][0]=='m': k+=1;continue
            j=k
            while j<=N and st[j][0] in 'wo': j+=1
            z=st[k:j]
            if k>0 and j<=N and st[k-1][0]=='p' and st[j][0]=='p' and any(q[0]=='w' for q in z) and (j-k)*.5<90:
                w=[]
                for q in(st[max(0,k-6)],st[min(N,j+5)]):
                    v=q[3]
                    while v<q[3]+4 and _in80(_pt80,q[1].x+q[2][0]*(v+.3),q[1].y+q[2][1]*(v+.3)): v+=.2
                    w.append(min(3.2,max(1.2,v-q[3])))
                Z=st[max(0,k-2):j+2];m=len(Z)-1;wd=lambda i:w[0]+(w[1]-w[0])*i/m
                g=Polygon([(q[1].x+q[2][0]*(q[3]-.25),q[1].y+q[2][1]*(q[3]-.25)) for q in Z]+[(q[1].x+q[2][0]*(q[3]+wd(i)),q[1].y+q[2][1]*(q[3]+wd(i))) for i,q in reversed(list(enumerate(Z)))]).buffer(0)
                g=g.difference(unary_union([_M80[int(i)] for i in _mt80.query(g,predicate='intersects')]))
                for q in getattr(g,'geoms',[g]):
                    if q.geom_type=='Polygon' and q.area>.3: S['w'].append(q);_n80.append((round(q.centroid.x),round(q.centroid.y),round(q.area),r['c']))
            k=j
print('pavement goes on over the water',len(_n80),_n80)
_t80=Polygon([(5863.5,10925.4),(5876,10918.2),(5877.5,10921.9),(5866,10925.6)])
a=min((a for a in AR if a['k']=='walk'),key=lambda a:a['g'].distance(Point(5870,10922)));g=a['g'].union(_t80.buffer(.3).difference(unary_union([_M80[int(i)] for i in _mt80.query(_t80.buffer(2),predicate='intersects')])));a['g']=max(getattr(g,'geoms',[g]),key=lambda z:z.area);print('promenade closed',round(a['g'].area))
