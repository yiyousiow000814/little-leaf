# the table of crossings follows the map: walkers' crossings on the flat, over or under where the line is deep or high
import json,math
f='/tmp/h/levels.json';L=json.load(open(f));K=next(k for k,v in L.items() if isinstance(v,list) and v and isinstance(v[0],dict) and '方式' in v[0] and '路面高' in v[0]);n=0
for t in L[K]:
    if '地面高' not in t: continue
    for x,y,m in((4055,10199,'over'),(8512,5571,'over'),(10869,9148,'flat'),(20185,7669,'over'),(20181,7664,'over'),(6658,7741,'under'),(24749,7218,'tn'),(24749,7223,'tn'),(24749,7235,'tn')):
        if math.dist((t['x'],t['y']),(x,y))<4:
            a=(t['方式'],t['路面高'],t['净空']);g=t['地面高'];z=t['轨面高']
            if m=='flat': t.update(方式='平交道，只有铃和告示牌',净空=None,路面高=z)
            if m=='over': t.update(方式='人行桥在上，铁轨在下',净空=round(max(g,z+5.6)-z-.6,1),路面高=round(max(g,z+5.6),1))
            if m=='under': t.update(方式='铁轨在上，路从下面过',净空=round(max(z-g,2.6)-.9,1),路面高=round(min(g,z-2.6),1))
            if m=='tn': t.update(方式='铁路隧道在下',净空=None,路面高=g)
            print(t.get('公路'),x,y,'rail',z,'ground',g,a,'->',t['方式'],t['路面高']);n+=1
json.dump(L,open(f,'w'),ensure_ascii=False);print(K,n,len(L[K]))
