# drying grounds, wood yards and boat yards of one kind never stand in the same pattern twice: another number of rows, a gap where people work, tools and baskets. exec'd in joints.py after sitefix11.py
_KS={'rack':('basket','table','barrow'),'mats':('basket','sacks','barrow'),'kelprack':('basket','rowboat','crate'),'logs':('sawhorse','stump','cart'),'netrack':('fishbox','ropecoil','bench'),'cloth':('basket','woodpost','jars'),'tray':('basket','table','sacks'),'sandpit':('barrow','stone'),'fishtable':('fishbox','barrel','basket'),'saltheap':('barrow','sacks','cart'),'cart':('barrel','hay','trough'),'netpole':('basket',),'lumber':('sawhorse','stump','barrow'),'reedstack':('cart','basket','woodpost'),'hive':('bench','flowerbed'),'boat':('sawhorse','paintpots','ropecoil')}
def _sitevary():
    S=[a for a in AR if 260<a['g'].area<6000 and a['k'] in('yard','court','shingle','gravel','park','sandlot','court_d','site','meadow','green','gravelc','pasture','plaza','platform','sandp','lawn','copra')];T=STRtree([a['g'] for a in S]);G=collections.defaultdict(list)
    for i,p in enumerate(PT):
        if p[0] in _KS:
            q=T.query(Point(p[1],p[2]),predicate='within')
            if len(q): j=min(q,key=lambda j:S[j]['g'].area);G[(int(j),p[0])].append(i)
    n=0;out=set();add=[];seen=collections.defaultdict(list)
    for (j,k),I in G.items():
        if len(I)>=6: seen[k].append((j,I))
    for k,L in seen.items():
        if len(L)<2: continue
        for q,(j,I) in enumerate(sorted(L,key=lambda t:t[0])):
            g=S[j]['g'];R=_r3.Random(j*7+q);P=[PT[i] for i in I];cx=sum(p[1] for p in P)/len(P);cy=sum(p[2] for p in P)/len(P);t=P[0][3] if len(P[0])>3 else 0;ux,uy=math.cos(t),math.sin(t);U=[((p[1]-cx)*ux+(p[2]-cy)*uy,-(p[1]-cx)*uy+(p[2]-cy)*ux) for p in P];m=q%5;ul,ur=min(u for u,v in U),max(u for u,v in U);vl,vr=min(v for u,v in U),max(v for u,v in U);W_=max(1,ur-ul);V_=max(1,vr-vl)
            hole=(cx,cy)
            for i,p,(u,v) in zip(I,P,U):
                a,b=(u-ul)/W_,(v-vl)/V_
                gone=(m==0 and a>.7 and b>.55) or (m==1 and .38<b<.62) or (m==2 and a<.3 and b<.45) or (m==3 and .4<a<.62 and b<.6) or (m==4 and a+b>1.55)
                if gone and len(I)>7: out.add(i);continue
                du,dv,dr=(0,0,0)
                if m==1: du=2.2*(1 if b>.5 else -1)*.5
                if m==2: dv=(a-.5)*.12*V_
                if m==3: dr=.16;
                if m==4: du=1.3*math.sin(b*6)
                du+=R.uniform(-.35,.35);dv+=R.uniform(-.25,.25);x,y=cx+(u+du)*ux-(v+dv)*uy,cy+(u+du)*uy+(v+dv)*ux
                if m==3: x,y=cx+(x-cx)*math.cos(dr)-(y-cy)*math.sin(dr),cy+(x-cx)*math.sin(dr)+(y-cy)*math.cos(dr)
                if g.buffer(-1.2).contains(Point(x,y)): PT[i]=(p[0],x,y,(p[3] if len(p)>3 else 0)+dr+R.uniform(-.03,.03),(p[4] if len(p)>4 else 1)*R.uniform(.92,1.07),*p[5:])
            hp={0:(ul+.86*W_,vl+.8*V_),1:(ul+.5*W_,vl+.5*V_),2:(ul+.13*W_,vl+.2*V_),3:(ul+.5*W_,vl+.28*V_),4:(ul+.86*W_,vl+.88*V_)}[m]
            for z,o in enumerate(_KS[k][:2+R.randrange(2)]):
                a=hp[0]+(z-1)*2.6+R.uniform(-.4,.4);b=hp[1]+R.uniform(-1.4,1.4);x,y=cx+a*ux-b*uy,cy+a*uy+b*ux
                if g.buffer(-1).contains(Point(x,y)): add.append((o,x,y,t+R.uniform(-.5,.5),.95))
            n+=1
    PT[:]=[p for i,p in enumerate(PT) if i not in out]+add;print('sites given their own pattern',n,{k:len(v) for k,v in seen.items()},'taken away',len(out),'put there',len(add))
_sitevary()
