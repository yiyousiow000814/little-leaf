# the 442 high buildings and the big street pieces of 星川 as the user approved them (2026-12-27 23:18), and the island's mouth corners as Codex laid them
import json,math,shapely
from collections import Counter
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
_n1=Counter();_D1=json.load(open('/tmp/h/towers321.json'));_S1=json.load(open('/tmp/h/street321.json'))
_pp1=lambda g,a=.3:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>a]
import numpy as _np1
def _rect1(poly):                                        # the largest upright rectangle inside a roof: the tank, the pad, the pool stand there
    x0,y0,x1,y1=poly.bounds
    if poly.area/((x1-x0)*(y1-y0))>.95: return None
    I=poly.buffer(-.8);n=26;xs=_np1.linspace(x0,x1,n+1);ys=_np1.linspace(y0,y1,n+1);dx,dy=xs[1]-xs[0],ys[1]-ys[0];M=[[I.contains(box(xs[i],ys[j],xs[i+1],ys[j+1])) for i in range(n)] for j in range(n)];best=(0,);H=[0]*n
    for j in range(n):
        H=[H[i]+1 if M[j][i] else 0 for i in range(n)]
        for i in range(n):
            h=99
            for e in range(i,n):
                h=min(h,H[e])
                if not h: break
                w_,d_=(e-i+1)*dx,h*dy;v=min(w_,d_)**1.4*max(w_,d_)**.6
                if v>best[0]: best=(v,xs[i]+w_/2,ys[j+1]-d_/2,w_,d_)
    return [round(float(q),2) for q in best[1:]] if best[0] else [round(poly.centroid.x,2),round(poly.centroid.y,2),0,0]
_tb=[b for b in BL if b['k']=='tower_b'];_T1=STRtree([b['g'] for b in _tb]);_used=set();_foots=[];_olds=[];_ref={}
_road=[g for v in S['m'].values() for g in v];_rt=STRtree(_road)
for o in _D1['房子']:
    P=[Polygon(t['poly'],[t['hole']] if t.get('hole') else []).buffer(0) for t in o['tiers']];F=unary_union([p for p,t in zip(P,o['tiers']) if t['z0']<2.5] or P[:1]);A=unary_union(P)
    k=int(max(_T1.query(A),key=lambda i:_tb[int(i)]['g'].intersection(A).area));b=_tb[k];assert k not in _used,o['id'];_used.add(k);_ref[o['id']]=b
    old=b['g'];r=unary_union([_road[int(j)] for j in _rt.query(F,predicate='intersects')]).intersection(F) if len(_rt.query(F,predicate='intersects')) else None
    if r is not None and r.area>.3: _n1['foot over a road']+=1;print('foot over road',o['id'],o['street'],o['number'],round(r.area,1),[round(v) for v in r.centroid.coords[0]])
    F=max(_pp1(Polygon(max(_pp1(F),key=lambda g:g.area).exterior)),key=lambda g:g.area)
    x0,y0,x1,y1=F.bounds
    if old.symmetric_difference(F).area>.3*old.area and o['id'] in(4112,4137): b['parts']=[((x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0,0,'flat',b['parts'][0][6])]
    b['g']=F;b['h']=o['层数'];b['plain']=1;b['parts']=[(*p[:6],o['外墙'] if i==0 else p[6]) for i,p in enumerate(b['parts'])]
    b['tier']=dict(i=o['id'],c=o['外墙'],t=o['顶'],p=[[[[round(c[0],2),round(c[1],2)] for c in t['poly']],round(t['z0'],1),round(t['z1'],1)]+[[[round(c[0],2),round(c[1],2)] for c in t['hole']] if t.get('hole') else 0,(_rect1(Polygon(t['poly']).buffer(0)) or 0) if t['z1']>max(q['z1'] for q in o['tiers'])-.5 and not t.get('hole') else 0] for t in o['tiers']])
    b['design']=dict(形状=o['形状'],高=o['高'],层数=o['层数'],外墙=o['外墙'],画法=o['画法'],顶=o['顶'],资料='星川高楼.json')
    q=Point(o['door']);e=F.exterior;s=e.project(q);c=e.interpolate(s);u,v=e.interpolate((s-.3)%e.length),e.interpolate((s+.3)%e.length);a=math.atan2(v.y-u.y,v.x-u.x)+math.pi/2
    if F.contains(Point(c.x+math.cos(a)*.5,c.y+math.sin(a)*.5)): a+=math.pi
    if q.distance(Point(b['door'] or (0,0)))>.6: _n1['door moved']+=1
    b['door']=(c.x,c.y);b['dr']=(math.atan2(math.sin(a),math.cos(a)),(b.get('dr') or (0,3))[1]);_foots.append(F);_olds.append(old);_n1['towers']+=1
# things on the old roofs; things standing where a new wall is
_RK={'roofgear','roofsun','roofgarden','watertank','solarrow','helipad','roofbox','antenna','acfl','roofpool','skylight','dish'}
_rm=Counter();_ft=STRtree(_foots);_ot=STRtree(_olds);_o=[]
for p in PT:
    q=Point(p[1],p[2])
    if 24800<p[1]<25800 and 9600<p[2]<11200:
        if p[0] in _RK and any(_olds[int(j)].buffer(.3).contains(q) for j in _ot.query(q,'dwithin',distance=.4)): _rm[p[0]]+=1;continue
        if any(_foots[int(j)].buffer(-.4).contains(q) for j in _ft.query(q,predicate='within')) and p[0] not in('elev','lift','psign','dropk'): _rm['inside '+p[0]]+=1;continue
    _o.append(p)
PT[:]=_o
_A1=[];_all=unary_union(_foots)
for old,F in zip(_olds,_foots):
    for u in _pp1(old.difference(_all),.6): _A1.append(dict(k='court',g=u.buffer(.06),pri=2.05));_n1['ground beside a new wall']+=1
AR.extend(_A1)
for l in list(LN):
    if l['k'] in('fence','hedge','lowwall','whitewall','wall2') and l['l'].intersects(_all):
        z=l['l'].difference(_all.buffer(-.1));LN.remove(l);LN.extend([{**l,'l':v} for v in getattr(z,'geoms',[z]) if v.geom_type=='LineString' and v.length>.5]);_n1['fence cut at a wall']+=1
_nfl=[p for p in PT if 24800<p[1]<25800 and 9600<p[2]<11200]
# street pieces: each goes with the tower next to it
_COL={'红幕戏台框的柱子':'#8a4a34','红幕戏台框':'#b4413c','月亮灯':'#f6e9c0','面具墙':'#a9764a','矮戏台':'#b4413c','面具小摊':'#c9a15e','大耳机':'#3c4450','大唱片':'#2f3440','街边钢琴':'#34312f','三只叠起来的大皮箱':'#b5774a','旅馆门廊':'#a33f3c','一排五个挂钟':'#cfa24a','木头指路牌':'#b98e62','大灯泡':'#fbe6a0','大收音机':'#e58a5a','大风扇':'#8fc3cc','小舞台（先空着）':'#e8ddc6','小吃车':'#e9b44c','花车':'#7fae6a'}
_blk=[]
for t in _S1['造型']:
    if t['种类']=='过街': L=LineString([a['点'] for a in t['两头']]);it=['l',[list(c) for c in L.coords],t['名字'],t['最低']];g=L
    else: g=Polygon(t['占地']);it=['p',[[round(c[0],2),round(c[1],2)] for c in t['占地']],t['名字'],t['顶'],_COL[t['名字']]]
    if t['种类']=='站': _blk.append(g.buffer(.5))
    b=min(_tb,key=lambda b:b['g'].distance(g));b.setdefault('deco',[]).append(it);_n1['street pieces']+=1
for t in _S1['杆子']:
    g=Point(t['点']);_blk.append(g.buffer(.5));b=min(_tb,key=lambda b:b['g'].distance(g));b.setdefault('deco',[]).append(['o',[list(t['点'])],'杆',t['高']]);_n1['street pieces']+=1
_br=_D1['天桥'];_ref[4112].setdefault('deco',[]).append(['b',[[round(c[0],2),round(c[1],2)] for c in _br['中线']],'天桥',_br['顶'],_br['宽']])
_bk=unary_union(_blk);_x=len(PT)
_MV={'round','lamp','lamp2','bench','bin','pot','flowerbed','bike','sbike','vending','planter','queue','booth','billboard','neon','goods','aboard'}
_pch=[Polygon(t['占地']).buffer(3.2) for t in _S1['造型'] if t['名字']=='旅馆门廊'];_x9=len(PT);PT[:]=[p for p in PT if not(p[0][:2]=='aw' and any(g.contains(Point(p[1:3])) for g in _pch))];print('old awnings over a porch',_x9-len(PT))
_std=unary_union([Polygon(t['占地']).buffer(.8) for t in _S1['造型'] if t['种类']=='站']);PT[:]=[p for p in PT if not((p[0] in('ladder','acfl','hosereel','hose','cafeset','reel','tap') or p[0][:4]=='neon') and _std.contains(Point(p[1:3])))]
_brg=LineString(_D1['天桥']['中线']).buffer(2.2,cap_style=2);PT[:]=[p for p in PT if not _brg.buffer(3.2 if p[0][:3]=='car' or p[0]=='kbay' else .3 if p[0][:4]=='neon' else 0).contains(Point(p[1:3])) or p[0] in('tactile','signal')]
S['mk'][:]=[(t[0],u,*t[2:]) for t in S['mk'] for u in([t[1]] if not t[1].intersects(_brg) else [v for v in getattr(t[1].difference(_brg),'geoms',[t[1].difference(_brg)]) if v.geom_type=='LineString' and v.length>.2])]
_h=Counter(p[0] for p in PT if _bk.contains(Point(p[1],p[2])));PT[:]=[p for p in PT if not(p[0] in _MV or p[0][:3]=='car' or p[0] in('tree','ginkgo','plane')) or not _bk.contains(Point(p[1],p[2]))]
print('things where a street piece stands',dict(_h),'taken',_x-len(PT))
print('321',dict(_n1),dict(_rm))
