# cross368.py : the roads that cross rails get back the height the crossing was planned with (the smoothing of w357 and later had flattened them), and low bridges get room. Writes road368.json, ground368.json
exec(open('/tmp/cw/bridges.py').read())
GR={'hw':.12,'main':.12,'ramp':.12,'street':.13,'lane':.16,'rural':.15,'alley':.18,'path':.19,'trail':.2,'track':.18}
ID={id(q):i for i,q in enumerate(RH)};LN={ID[id(q)]:(q,l) for q,l in RD};K=list(LN);TT=STRtree([LN[k][1].l for k in K])
C=[]                                                            # road, s, height, flat half length
def at(i,x,y,z,f=3.): C.append((i,LN[i][1].l.project(Point(x,y)),z,f))
E=LV['铁路和道路交叉'];seen=[]
for q,l in RR:
    for k in TT.query(l.l):
        i=K[k];r,m=LN[i];x=l.l.intersection(m.l)
        for p in getattr(x,'geoms',[x]):
            if p.is_empty: continue
            p=p.representative_point();e=min(E,key=lambda e:math.dist((e['x'],e['y']),(p.x,p.y)));zr=l.at(l.l.project(p))[2];z=m.at(m.l.project(p))[2]
            if any(j==i and math.dist((p.x,p.y),u)<4 for j,u in seen) or math.dist((e['x'],e['y']),(p.x,p.y))>14 or q['图层']==-1: continue
            seen.append((i,(p.x,p.y)));w=e['方式']
            if '平交' in w: t=zr
            elif '铁轨在上' in w: t=(zr-5.4 if z>zr-5.4 else z) if r['种类'] not in('trail','path') else min(z,zr-3.9)
            elif '公路桥' in w: t=zr+6.3 if z<zr+6. else z
            else: continue
            if abs(t-z)>.12: at(i,p.x,p.y,round(t,2),3 if '平交' in w else 5)
for i,x,y,z in((1393,14271,8229,85.0),(2300,6659,7741,53.6),(1112,24642,12968,9.1),(978,21483,13106,45.3)): at(i,x,y,z,2.5)
# under the motorway
at(2550,10309,8381,85.2,8);at(1974,11729,6126,77.4,8)
C=[c for c in C if c[0] not in(2570,2500)];at(2500,3989,7609,74.0,5);at(2570,8135,8280,53.4,4);at(2570,8103,8306,53.2,6)     # 南线公路 goes under both lines, 42 m apart: up and down between them would be 28 percent
D={}
def dense(i):
    if i not in D: l=LN[i][1];D[i]=l.P[:,2].astype(float).copy()
    return D[i]
for i,s,z,f in C:
    q,l=LN[i];Z=dense(i);g=GR.get(q['种类'],.15);z0=float(np.interp(s,l.s,Z));d=np.maximum(0,abs(l.s-s)-f)
    if abs(z-z0)>2.9: print('big',i,q['名字'] or q['种类'],round(s),[round(float(v)) for v in l.at(s)[:2]],round(z0,1),'->',z)
    if abs(z-z0)<3.2 and i!=2500: Z+=(z-z0)*np.clip(1-d*.06/abs(z-z0),0,1)
    elif z>z0: Z[:]=np.maximum(Z,z-g*d)
    else: Z[:]=np.minimum(Z,z+g*d)
print('roads',len(D),'constraints',len(C))
# roads that join a changed one come along
for rnd in range(3):
    n=0
    for i in list(D):
        q,l=LN[i];dz=D[i]-l.P[:,2]
        if abs(dz).max()<.05: continue
        for k in TT.query(l.l.buffer(q['宽']/2+2.5)):
            j=K[k]
            if j==i: continue
            r,m=LN[j]
            for e,s0 in((0,0.),(-1,m.n)):
                p=Point(m.P[e,:2]);dd=l.l.distance(p)
                if dd>q['宽']/2+q['人行道宽']+1.5: continue
                s=l.l.project(p);z1=float(np.interp(s,l.s,l.P[:,2]))
                if abs(z1-m.P[e,2])>1.2: continue
                t=float(np.interp(s,l.s,dz));Z=dense(j);h=Z[e]-m.P[e,2]
                if abs(t-h)<.05: continue
                a=t-h;T=max(8,abs(a)/.07);Z+=a*np.clip(1-abs(m.s-s0)/T,0,1);n+=1
    # both ends of a changed road on an unchanged one: the through road keeps, the end returns
    print('joined',n)
    if not n: break
R=[];A=json.load(open('/tmp/h/add363.json'))
add={}
for a,k,x,y,z in A: add.setdefault(a,[]).append((x,y))
hou=[];G0=np.asarray(Image.open(G+'高度图_16位.png')).astype(int);G1=HM.copy();best=np.full(HM.shape,1e9);BC=[b.centroid for b in BL]
rep=[]
for i,Z in D.items():
    q,l=LN[i];dz=Z-l.P[:,2]
    if abs(dz).max()<.05: continue
    # index in the list before the points of add363 were put in
    k0=0
    for k in range(len(l.P)):
        x,y=l.P[k,:2];ins=any(math.dist((x,y),u)<.06 for u in add.get(i,[]))
        if not ins:
            if abs(dz[k])>=.05: R.append([i,k0,round(float(x),1),round(float(y),1),round(float(l.P[k,2]),2),round(float(Z[k]),2)])
            k0+=1
        elif abs(dz[k])>.05: rep.append(('added point moves',i,k,round(dz[k],2)))
    ch=[k for k in range(len(l.s)) if abs(dz[k])>.05];a,b=l.s[max(0,ch[0]-1)],l.s[min(len(l.s)-1,ch[-1]+1)];sl=max(abs(np.diff(Z)/np.maximum(np.diff(l.s),1)))
    rep.append((i,q['名字'] or q['种类'],'from',round(a),'to',round(b),'dz',round(dz.min(),1),round(dz.max(),1),'steepest',round(sl*100),'was',round(max(abs(np.diff(l.P[:,2])/np.maximum(np.diff(l.s),1)))*100)))
    w=q['宽']/2+q['人行道宽'];br=[g for g in q['分段'] if g['位置']!='地面'];sb=substring(l.l,a,b)
    for t in BT.query(sb.buffer(w+7)):
        if BL[t].distance(sb)<w+7:
            s=l.l.project(BC[t]);v=float(np.interp(s,l.s,dz))
            if abs(v)>.35: hou.append((i,round(BC[t].x),round(BC[t].y),round(v,2)))
    for t in np.arange(a,b+.1,2.):
        if any(g['起']-1<t<g['止']+1 for g in br) and i!=2570: continue
        x,y,_,h=l.at(t);z=float(np.interp(t,l.s,Z));zo=float(np.interp(t,l.s,l.P[:,2]))
        if abs(z-zo)<.05: continue
        R0=w+3+abs(z-zo)*2+4
        for r in range(max(0,int((y-R0)//6)),min(HM.shape[0],int((y+R0)//6)+1)):
            for c in range(max(0,int((x-R0)//6)),min(HM.shape[1],int((x+R0)//6)+1)):
                d=math.hypot(c*6+3-x,r*6+3-y)
                if d<best[r,c] and d<R0:
                    best[r,c]=d;o=HM[r,c];e=max(0,d-w-3)
                    if z>zo: G1[r,c]=max(o,z-.05-e/2) if o<z else (o if e>0 or o-z>4 else z-.05)
                    else: G1[r,c]=min(o,z-.05+e/2) if o>z-.05 else o
H=[[int(r),int(c),int(G0[r,c]),int(round((G1[r,c]+200)*50))] for r,c in zip(*np.where(abs(G1-HM)>.03))]
# rails keep their own ground: cells under a track on the ground never rise above it nor fall under 0.7 m below it
ok=[]
for r,c,a,b in H:
    p=Point(c*6+3,r*6+3);hit=False
    for k in RT.query(p.buffer(5)):
        q,m=RR[k]
        if q['图层']==0 and m.l.distance(p)<5:
            zr=m.at(m.l.project(p))[2]
            if not any(cc[0]==2570 for cc in C if math.dist((LN[cc[0]][1].at(cc[1])[0],LN[cc[0]][1].at(cc[1])[1]),(p.x,p.y))<16): hit=True
            b=min(b,int((zr-.35+200)*50)) if not hit else b
    if not hit: ok.append([r,c,a,b])
json.dump(R,open('/tmp/h/road368.json','w'));json.dump(ok,open('/tmp/cw/ground368a.json','w'))
print('road points',len(R),'ground cells',len(H),'kept',len(ok),'most',max(abs(b-a) for r,c,a,b in ok)/50)
for q in rep: print(q)
print('houses',len(hou),sorted(set(hou),key=lambda q:-abs(q[3]))[:40])
np.save('/tmp/cw/dz.npy',np.array(0));import pickle;pickle.dump({i:Z for i,Z in D.items()},open('/tmp/cw/D.pkl','wb'))
