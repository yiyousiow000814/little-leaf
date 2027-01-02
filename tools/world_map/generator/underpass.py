"""Main roads that crossed the railway on the level go under it: a dip with retaining walls, the tracks on a short bridge. World.pkl and levels.json, after mend15.py. In towns where houses or corners stand right beside the track the gates stay."""
import pickle,json,math,sys,collections
from shapely.geometry import Point,LineString
from shapely.ops import substring as sub
from shapely.strtree import STRtree
P_=sys.argv[1] if len(sys.argv)>1 else '/tmp/h/world.pkl';W=pickle.load(open(P_,'rb'));RD,PT,LN=W['roads'],W['pts'],W['lines'];LJ=json.load(open('/tmp/h/levels.json'));NT=collections.Counter()
SPOT=[(24360,7200,66),(26000,9455,62),(11714,9912,74),(9966,9807,62)]
for X,Y,ramp in SPOT:
    p=Point(X,Y);r=min((r for r in RD if r['c'] in('hw','main','rural','street') and not r.get('hwy')),key=lambda r:r['l'].distance(p));l=r['l'];s0=l.project(p);hits=[]
    for t in W['rails']:
        for q in getattr(t['l'].intersection(l),'geoms',[t['l'].intersection(l)]):
            if q.is_empty: continue
            q=q.centroid if q.geom_type!='Point' else q;s=l.project(q)
            if abs(s-s0)<70: hits.append((s,t,q))
    if not hits: print('no crossing at',X,Y);continue
    a,b=min(h[0] for h in hits),max(h[0] for h in hits);sw=(r.get('sw') or 0);w=r['w']+2*sw+(1.2 if not sw else .6);u=min(ramp,a-2);v=min(ramp,l.length-b-2)
    r['un']=[(sub(l,a-u,b+v),w,round(u/(b-a+u+v),3),round(v/(b-a+u+v),3))];zb=sub(l,max(0,a-u),b+v).buffer(w/2+.5,cap_style=2)
    for s,t,q in hits:
        T=t['l'];c=T.project(q);m,n=T.interpolate(max(0,c-3)),T.interpolate(min(T.length,c+3));k,j=l.interpolate(max(0,s-3)),l.interpolate(min(l.length,s+3));sn=max(.4,abs(math.sin(math.atan2(n.y-m.y,n.x-m.x)-math.atan2(j.y-k.y,j.x-k.x))));h=(w/2+2.4)/sn;d=sub(T,max(0,c-h),min(T.length,c+h));t['br']=list(t.get('br') or [])+[d]
        for f in('bk','cu'):
            o=[]
            for g in t.get(f) or []:
                z=g.difference(d.buffer(.5));o+=[e for e in getattr(z,'geoms',[z]) if e.geom_type=='LineString' and e.length>3]
            t[f]=o
        near=[e for e in LJ['铁路和道路交叉'] if math.dist((e['x'],e['y']),(q.x,q.y))<14]
        for e in near: e.update(方式='铁轨在上，路从下面过',净空=4.6,路面高=round(e['轨面高']-5.9,1));NT['levels']+=1
        if not near:
            g=next((e for e in LJ['铁路和道路交叉'] if math.dist((e['x'],e['y']),(X,Y))<60),None)
            if g: LJ['铁路和道路交叉'].append(dict(g,x=round(q.x,1),y=round(q.y,1),铁路=t.get('n') or '站内线'));NT['levels new']+=1
        k0=len(PT);PT[:]=[e for e in PT if not(e[0] in('xing','barrier','stopline','signal') and math.dist(e[1:3],(q.x,q.y))<16)];NT['gates taken away']+=k0-len(PT)
    k0=len(PT);PT[:]=[e for e in PT if not((e[0].startswith('zeb') or e[0].startswith('bs_') or e[0] in('grate','tactile','bench','pottedtree','flowerbed','psign')) and zb.contains(Point(e[1],e[2])))];NT['things taken out of the dip']+=k0-len(PT);print('underpass',r.get('n'),round(b-a+u+v),'m wide',round(w,1),'tracks',len(hits))
json.dump(LJ,open('/tmp/h/levels.json','w') if P_=='/tmp/h/world.pkl' else open('/tmp/bt/lv.json','w'),ensure_ascii=False);pickle.dump(W,open(P_,'wb'));print(dict(NT))
