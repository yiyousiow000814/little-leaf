# walk357.py : streets, crossings and front doors that can be walked (user, 2026-12-28 18:36, card: 可以,放进地图).
# The numbers come from walkfix.py, run on the exported files; each is set only where the old number is still what walkfix saw.
import json,os,math,numpy as np
_D=os.path.dirname(os.path.abspath(__file__))+'/';_W=json.load(open(_D+'walk357.json'))   # road: [road, point, x, y, before, after]; floor: [id, before, after]; ground: [row, column, before, after]
def terrain(RS,RZ,BZ,G,WT=None,RTN=None):                    # before the heights are saved: the map and the height map
    ix=[i for i,r in enumerate(RS) if r];n=[0,0,0,0]
    for i in ix:RZ[i]=np.array(RZ[i],float)
    for a,k,x,y,b,c in _W['road']:
        r=RS[ix[a]]
        if k<len(r['s']) and math.dist(r['P'][k],(x,y))<.3 and abs(RZ[ix[a]][k]-b)<.12:
            RZ[ix[a]][k]=c;n[0]+=1
        else:n[3]+=1
    for i,b,c in _W['floor']:
        BZ[i]=c;n[1]+=1
    for r,c,a,b in _W['ground']:
        if abs((G[r,c]+200)*50-a)<4:G[r,c]=b/50-200;n[2]+=1
        else:n[3]+=1
    if os.path.exists(_D+'ground358.json'):          # the ground under the houses raised to their street (lift358.json)
        m=0
        for r,c,a,b in json.load(open(_D+'ground358.json')):
            if abs((G[r,c]+200)*50-a)<4:G[r,c]=b/50-200;m+=1
        print('ground raised under houses',m)
    for f in('359','360','361','362','363','364','365','366','367','368','369','370','371','372','373'):                                # later states: trails without spikes (trailfix.py), more floors
        if not os.path.exists(_D+f'ground{f}.json'):continue
        m=k_=0
        for a,k,x,y,b,c in json.load(open(_D+f'road{f}.json')):
            r=RS[ix[a]]
            if k<len(r['s']) and math.dist(r['P'][k],(x,y))<.3 and (abs(RZ[ix[a]][k]-b)<.12 or f=='368' and a==2570):RZ[ix[a]][k]=c;m+=1
            else:k_+=1
        g=0
        for r,c,a,b in json.load(open(_D+f'ground{f}.json')):
            if abs((G[r,c]+200)*50-a)<4 or f in('364','372','373') or f=='369' and min(math.dist((c*6+3,r*6+3),q) for q in((11442,3684),(6972,1262)))<48 or f=='368' and math.dist((c*6+3,r*6+3),(8118,8294))<120:G[r,c]=b/50-200;g+=1
            else:k_+=1
        print('state',f,'trail points',m,'ground',g,'left alone',k_)
    if os.path.exists(_D+'open364.json'):            # 炉火街 is an open street, the program had made 251 m of it a tunnel
        for a in json.load(open(_D+'open364.json')):RS[ix[a]]['b']=np.where(RS[ix[a]]['b']==2,0,RS[ix[a]]['b']);RTN is not None and RTN.pop(ix[a],None)
    if WT is not None:                              # the walls round the floors that moved
        moved={i for i,*_ in _W['floor']}
        for i in moved&set(WT):WT[i]=min(WT[i],4.9)
    print('walkable: road points',n[0],'floors',n[1],'ground',n[2],'left alone',n[3])
def files(roads,rows):                              # the exported numbers, to the centimetre
    n=[0,0,0]
    for a,k,x,y,b,c in _W['road']:
        p=roads[a]['线形'][k]
        if math.dist(p[:2],(x,y))<.3 and min(abs(p[2]-b),abs(p[2]-c))<.12:p[2]=c;n[0]+=1
        else:n[2]+=1
    for i,b,c in _W['floor']:
        r=rows[i]
        if min(abs(r[1]-b),abs(r[1]-c))<.21:r[1]=c;r[5]=round(c+r[4],1);n[1]+=1
        else:n[2]+=1
    print('walkable files: road points',n[0],'floors',n[1],'left alone',n[2])
    p=_D+'lift358.json'                             # houses of four villages stand on a stone base or on posts: [id, floor before, floor]; their front steps are designed, a later walkfix must not pull them down
    if os.path.exists(p):
        m=0
        for i,b,c in json.load(open(p)):
            if abs(rows[i][1]-b)<.21:rows[i][1]=c;rows[i][5]=round(c+rows[i][4],1);m+=1
        print('raised on a base or posts',m)
    for f in('359','360','361','362','363','364','365','366','367','368','369','370','371','372','373'):
        if not os.path.exists(_D+f'lift{f}.json'):continue
        m=t=0
        for a,k,x,y,b,c in json.load(open(_D+f'road{f}.json')):
            q=roads[a]['线形'][k]
            if math.dist(q[:2],(x,y))<.3 and (min(abs(q[2]-b),abs(q[2]-c))<.12 or f=='368' and a==2570):q[2]=c;t+=1
        for i,b,c in json.load(open(_D+f'lift{f}.json')):
            if abs(rows[i][1]-b)<.21 or f in('372','373') or f=='370' and i>=20057:rows[i][1]=c;rows[i][5]=round(c+rows[i][4],1);m+=1
        print('state',f,'files: trail points',t,'floors',m)
    p=_D+'add363.json'                              # where a narrow way leaves the pavement: a new point [road, place in the new line, x, y, height]; always last, every other table counts the points before these are put in
    if os.path.exists(p):
        A=json.load(open(p));m=0
        for a,k,x,y,z in A:
            q=roads[a]['线形']
            if 0<k<len(q) and math.dist(q[k-1][:2],(x,y))+math.dist((x,y),q[k][:2])<math.dist(q[k-1][:2],q[k][:2])+1.5:q.insert(k,[x,y,z]);m+=1
        for a in {q[0] for q in A}:
            l=np.array(roads[a]['线形'],float);roads[a]['最陡百分比']=round(float((abs(np.diff(l[:,2]))/np.maximum(1,np.hypot(*np.diff(l[:,:2],axis=0).T))).max()*100))
        print('points put in',m,'of',len(A))
    p=_D+'ends366.json'                             # ways that ended metres above their street: a new end, on foot of new steps
    if os.path.exists(p):
        for q in json.load(open(p)):
            r=roads[q['路']];l=r['线形'];assert math.dist(l[-1][:2],q['原终点'])<.3,(q,l[-1])
            r['线形']=l[:q['留到']]+q['接上'];r['台阶']=q['台阶'];s=np.array(r['线形'],float);r['分段'][-1]['止']=int(round(np.hypot(*np.diff(s[:,:2],axis=0).T).sum()))
    p=_D+'steps367.json'                            # steps on paths steeper than 20 percent: [road, start, end, steps]
    if os.path.exists(p):
        S=json.load(open(p))
        for a,b,c,t in S:
            l=roads[a]['线形'];assert math.dist(l[0][:2],b)<.3 and math.dist(l[-1][:2],c)<.3,(a,l[0],l[-1]);roads[a]['台阶']=t
        print('paths with steps',len(S))
