# what is left in 小叶镇 from long before the town (drawn by site/marks.js). exec'd at the end of sitefix9.py. Nobody in the town knows what these places were; the texts must not tell.
def _free9(g,skip=('park','lawn','meadow','urban','green','longgrass','pasture','glade')):
    return not any(b['g'].intersects(g) for b in BL) and not any(r['l'].distance(g)<r['w']/2+2.5 for r in RD if r['c']!='ghost') and not any(a['g'].intersects(g) for a in AR if a['k'] not in skip and a['g'].area<60000) and C9['LAND'].contains(g) and not any(u.intersects(g) for u in C9['RIVS']) and not any(q['l'].distance(g)<9 for q in W['rails'])
def _site9(x0,y0,R,shape,angles,step=4):
    best=None
    for dx in np.arange(-R,R+.1,step):
        for dy in np.arange(-R,R+.1,step):
            if best and math.hypot(dx,dy)>=best[0]: continue
            for a in angles:
                g=affinity.translate(affinity.rotate(shape,a,origin=(0,0),use_radians=True),x0+dx,y0+dy)
                if _free9(g): best=(math.hypot(dx,dy),x0+dx,y0+dy,a,g);break
    return best
def _clear9(g):
    PT[:]=[p for p in PT if not g.contains(Point(p[1],p[2]))]
    for l in list(LN):
        if l['k'] in('hedge','fence','drain','ditch','swale') and l['l'].intersects(g): LN.remove(l)
@fix(6001)
def _():                                                  # the great hall: in the middle of the leaf, on the lawn north of the lake
    b=_site9(8664,7200,26,Polygon([(-27,-10),(-14,-17),(4,-17),(20,-10),(28,0),(20,10),(12,22),(2,20),(-14,17),(-27,10)]),(-.12,-.3,.1,-.5,.3));assert b;_,x,y,a,g=b;F=_loc((x,y),a,1);_clear9(g.buffer(1))
    W['marks'].append(dict(t='hall',n='老石厅',x=round(x,1),y=round(y,1),a=round(a,3),f=1,r=46));poi('eye','老石厅',*F(-7,0),'比镇上最老的房子还老，谁也说不出是谁盖的。中间围着一圈石头座位，每一个的大小都不一样。小朋友喜欢挑一个刚好合适的坐。',2)
    W['pois'][-1]['x'],W['pois'][-1]['y']=[round(v,1) for v in F(-7,-1)]
    P=[r for r in RD if r['c'] in('path','walk') and r['l'].distance(g)<45 and r['l'].length>30]
    for q in((-26,0),(4,14)):                             # from both openings a trodden way to the park's paths
        s=Point(F(*q));r=min(P,key=lambda r:r['l'].distance(s));e=r['l'].interpolate(r['l'].project(s))
        if s.distance(e)<60: rd('path',[(s.x,s.y),(e.x,e.y)],None,2.6)
    pt('bench',*F(-20,21),a,.9);pt('board',*F(-29,3),a,.9);print('  hall',round(x),round(y),round(a,2))
@fix(6002)
def _():                                                  # the healing place: quiet, by the river, below the town
    b=_site9(8345,7450,60,box(-27,-11,28,24),(.12,.2,.02,.3,-.1),6);assert b;_,x,y,a,g=b;F=_loc((x,y),a,1);_clear9(g.buffer(1))
    W['marks'].append(dict(t='camp',n='三口老池子',x=round(x,1),y=round(y,1),a=round(a,3),f=1,r=46));poi('eye','三口老池子',*F(1.5,-.6),'池水一年四季都是温的，池底没有泉眼。三间长草的圆石屋一直没人住，里面却从来不脏。镇上的人扭了脚，会来这里泡一泡。',2)
    s=Point(F(-26,9.6));r=min((r for r in RD if r['c'] in CAR and r['l'].distance(s)<240),key=lambda r:min(Point(r['l'].coords[0]).distance(s),Point(r['l'].coords[-1]).distance(s)));e=min((Point(r['l'].coords[i]) for i in(0,-1)),key=lambda q:q.distance(s));m=((s.x+e.x)/2,(s.y+e.y)/2+8);rd('path',LineString([(e.x,e.y),m,(s.x,s.y)]),None,3.)
    s2=Point(F(18,9.8));st=[r for r in RD if r['c'] in CAR and r is not r0] if 0 else [o for o in RD if o['c'] in('main','street','lane') and o is not r and o['l'].distance(s2)<220 and o['l'].length>60]
    for o in sorted(st,key=lambda o:o['l'].distance(s2)):  # and another up to the ring road, between two houses
        done=False
        for t in np.arange(max(0,o['l'].project(s2)-120),min(o['l'].length,o['l'].project(s2)+120),4):
            q=o['l'].interpolate(t);l=LineString([(s2.x,s2.y),(q.x,q.y)])
            if not any(b['g'].distance(l)<2.6 for b in BL if b['g'].distance(l)<4): rd('path',l,None,2.6);done=True;break
        if done: break
    w=Point(F(26,7));R=min(C9['RIVS'],key=lambda u:u.distance(w));q=shapely.shortest_line(w,R.buffer(-3)).coords[1];LN.append(dict(k='brook',l=LineString([(w.x,w.y),((w.x+q[0])/2+5,(w.y+q[1])/2),q])))
    for u,v in((-24,18),(-11,22),(26,-8),(12,-9)): pt('round',*F(u,v),u,.8)
    print('  pools',round(x),round(y),round(a,2))
@fix(6003)
def _():                                                  # three columns far too large for any house, in the wood by the nursery
    b=_site9(8235,6612,70,Polygon([(-15,-6),(-5,-13),(7,-13),(15,-4),(29,9),(27,17),(14,10),(-2,14),(-15,6)]),(.2,.5,-.2,.9,1.6,2.4),6);assert b;_,x,y,a,g=b;F=_loc((x,y),a,1);_clear9(g.buffer(1.5))
    W['marks'].append(dict(t='pillars',n='歪柱子',x=round(x,1),y=round(y,1),a=round(a,3),f=1,r=44));poi('eye','歪柱子',*F(0,-1),'三根柱子，一根站着，一根歪着，一根躺着。要六个大人才抱得过来。没有人找到过它们撑着的那个屋顶。',2)
    s=Point(F(0,6));r=min((r for r in RD if r['c'] in CAR),key=lambda r:r['l'].distance(s))
    for t in sorted(np.arange(0,r['l'].length,4),key=lambda t:r['l'].interpolate(t).distance(s)):
        q=r['l'].interpolate(t);l=LineString([(q.x,q.y),((q.x+s.x)/2+3,(q.y+s.y)/2+2),(s.x,s.y)])
        if not any(b['g'].distance(l)<2.4 for b in BL if b['g'].distance(l)<4) : rd('path',l,None,2.6);break
    print('  columns',round(x),round(y),round(a,2))
exec(open('/tmp/h/sitefix10.py').read())
