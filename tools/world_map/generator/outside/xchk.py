exec(open('/tmp/cw/bridges.py').read())
W2=[(q,l) for q,l in RD];seen=[]
for i,(q,l) in enumerate(RR):                      # road with rail
    for k in DT.query(l.l):
        r,m=RD[k];x=l.l.intersection(m.l)
        for p in getattr(x,'geoms',[x]):
            if p.is_empty: continue
            p=p.representative_point()
            s=m.l.project(p);zr=l.at(l.l.project(p))[2];z=m.at(s)[2];d=z-zr;g=next((u['位置'] for u in r['分段'] if u['起']<=s<=u['止']),'?')
            ok=abs(d)<.35 or d>=6.2 or d<=-5.4 or q['图层']==-1 and d>5 or g not in('地面','桥上') and d<-5
            if not ok and not any(math.dist(u,(p.x,p.y))<6 for u in seen):
                seen.append((p.x,p.y));e=min(LV['铁路和道路交叉'],key=lambda e:math.dist((e['x'],e['y']),(p.x,p.y)));dd=math.dist((e['x'],e['y']),(p.x,p.y))
                print(RH.index(r),r['名字'],r['种类'],round(s),'of',round(m.n),(round(p.x),round(p.y)),'road',round(z,1),'rail',round(zr,1),q['线'],q['类型'],'d',round(d,1),g,e['方式'] if dd<25 else '-', (e['轨面高'],e['路面高']) if dd<25 else '')
print('road over road')
for i,(q,l) in enumerate(RD):
    for k in DT.query(l.l):
        if k<=i: continue
        r,m=RD[k];x=l.l.intersection(m.l)
        for p in getattr(x,'geoms',[x]):
            if p.is_empty: continue
            p=p.representative_point();a,b=l.at(l.l.project(p))[2],m.at(m.l.project(p))[2];d=abs(a-b)
            if .6<d<4.6: print(RH.index(q),q['名字'],q['种类'],RH.index(r),r['名字'],r['种类'],(round(p.x),round(p.y)),round(a,1),round(b,1))
