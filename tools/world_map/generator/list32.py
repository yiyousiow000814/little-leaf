# springs that lay under a road or a railway, bridges of farm tracks drawn on a road
_Q32=_c28.Counter()
def _springs32():
    R=[r['l'].buffer(2.6) for r in W['rails'] if 1]+[r['l'].buffer(r['w']/2+1) for r in RD if r['c'] in('hw','main','street','rural','lane','path','trail','alley','track')];T=STRtree(R)
    for h in((8341,8264),(17309,8086),(21896,6984)):
        L=next((l for l in LN if l['k']=='brook' and min(Point(l['l'].coords[e][:2]).distance(Point(h)) for e in(0,-1))<3),None);A=next((a for a in AR if a['k']=='water' and a['g'].distance(Point(h))<2 and a['g'].area>300),None)
        if L is None or A is None: _Q32['not found']+=1;continue
        l=L['l'];c=list(l.coords);l=l if Point(c[0][:2]).distance(Point(h))<3 else LineString(c[::-1]);s=0
        while s<90 and len(T.query(l.interpolate(s),predicate='dwithin',distance=6.5)): s+=1
        while s>=90 or s>=l.length-20: break
        n=l.interpolate(s);old=substring(l,0,s);z=old.buffer(5.5,cap_style=1).difference(n.buffer(1.)).difference(substring(l,s,l.length).buffer(3));pool=n.buffer(2.7).union(l.interpolate(s+1.6).buffer(2.2));g=A['g'].difference(z).union(pool.buffer(.6).buffer(-.6)).buffer(.8).buffer(-.8);g=max(_pg(g),key=lambda u:u.area);A['g']=g;L['l']=substring(l,s,l.length)
        d=(n.x-h[0],n.y-h[1]);near=[i for i,p in enumerate(PT) if math.dist(p[1:3],h)<10 and p[0] in('rocks','rock','stone','fern','reeds','reed','moss')];t=l.interpolate(s+4);a0=math.atan2(n.y-t.y,n.x-t.x)
        for j,i in enumerate(near): a=a0-1.9+3.8*(j+.5)/len(near);p=PT[i];q=(n.x+math.cos(a)*(3.6+.7*(j%2)),n.y+math.sin(a)*(3.6+.7*(j%2)));PT[i]=(p[0],*q,*p[3:])
        for r in list(W['rails'])+RD:
            if r.get('br'):
                bt=(list(r.get('bt') or [])+[0]*99)[:len(r['br'])];k=[(b,t) for b,t in zip(r['br'],bt) if not(b.distance(Point(h))<9 and b.length<30 and b.distance(g)>2)]
                if len(k)<len(r['br']): r['br']=[b for b,_ in k];r['bt']=[t for _,t in k] if r.get('bt') else r.get('bt');_Q32['bridge over nothing']+=1
        PT[:]=[p for p in PT if not(p[0]=='culvert' and math.dist(p[1:3],h)<12)]
        for a in AR:
            if a['k'] in('mossbed','spring') and a['g'].distance(Point(h))<3: from_=a['g'];a['g']=n.buffer(6)
        _Q32['spring moved clear']+=1;print('spring',h,'->',round(n.x),round(n.y),s)
def _trackbridges32():
    M=[g for v in S['m'].values() for g in v];MT=STRtree(M);WT=STRtree(_wet28())
    for r in RD:
        if r['c'] not in('track','path','trail','alley','steps') or not r.get('br'): continue
        bt=(list(r.get('bt') or [])+[0]*99)[:len(r['br'])];nb=[];nt=[];ch=0
        for b,t in zip(r['br'],bt):
            j=MT.query(b,predicate='intersects')
            if b.length<34 and len(j):
                z=unary_union([M[int(i)] for i in j]).buffer(1.6)
                if b.intersection(z).length>1.: ch=1;q=[u for u in _ln(b.difference(z),1.5) if len(WT.query(u,predicate='dwithin',distance=.3))];nb+=q;nt+=[t]*len(q);print('track bridge on a road',r['c'],[round(v) for v in b.centroid.coords[0]]);_Q32['bridge off the road']+=1;continue
            nb.append(b);nt.append(t)
        if ch: r['br']=nb;r['bt']=nt
for _f in(_springs32,_trackbridges32):
    try: _f()
    except Exception as _e: import traceback;print('list32 failed',_f.__name__,traceback.format_exc()[-500:])
print('list32',dict(_Q32))
