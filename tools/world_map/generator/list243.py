# a field track ends in a small turning place of trodden earth at the edge of the field, and a mill track runs right up to its mill
import shapely, math, random, os
_e=json.load(open('/tmp/x/a6.json'));json.dump(_e,open('/tmp/bt/ends243.json','w')) if not os.path.exists('/tmp/bt/ends243.json') else None
_e=json.load(open('/tmp/bt/ends243.json'));LV=[r for r in RD if not r.get('gone') and r['c'] in('track','trail')]
ML=[t for t in PT if 'mill' in t[0] and 12600<t[1]<13100 and 7350<t[2]<7600];print('mills',len(ML),{t[0] for t in ML})
CR=[a['g'] for a in AR if a['k'] not in('farm','zone','land','knoll','meadow','pasture','grass','heath','swath','forest','hill') and a['g'].area<200000];CT=STRtree(CR);BT_=STRtree([b['g'] for b in BL]);RT=STRtree([r['l'].buffer((r.get('w') or 2)/2) for r in LV])
WL=[l['l'] for l in LN if l['k'] in('fence','wall','hedge','rail','woodfence','brook')];WT=STRtree(WL);nb=0;nm=0;pl=[]
def ends(r,x,y):
    c=r['l'].coords;a=math.dist(c[0][:2],(x,y));b=math.dist(c[-1][:2],(x,y));return (0,a) if a<b else (-1,b)
for x,y,k in _e[3:39]:
    r=min(LV,key=lambda r:ends(r,x,y)[1]);i,d=ends(r,x,y)
    if d>2 : print('gone?',x,y,d);continue
    c=[q[:2] for q in r['l'].coords]
    if i==0: c=c[::-1]
    p=c[-1];u=(p[0]-c[-2][0],p[1]-c[-2][1]);L=math.hypot(*u) or 1;u=(u[0]/L,u[1]/L)
    m=min(ML,key=lambda t:math.dist(t[1:3],p),default=None)
    if m and math.dist(m[1:3],p)<14:
        c.append((m[1],m[2]));r['l']=LineString(c if i else c[::-1]);nm+=1;continue
    if r['c']!='track': continue
    if (x,y)==(23640,12829): c.append((p[0]+u[0]*1.8,p[1]+u[1]*1.8));r['l']=LineString(c if i else c[::-1]);continue
    rn=random.Random(int(x*7+y));cx,cy=p[0]+u[0]*1.2,p[1]+u[1]*1.2;R=4.6 if r['w']>=3 else 4
    g=Polygon([(cx+R*(1+rn.uniform(-.12,.12))*math.cos(t*math.tau/14),cy+R*(1+rn.uniform(-.12,.12))*math.sin(t*math.tau/14)) for t in range(14)]).buffer(1.2).buffer(-1.2).buffer(-.8).buffer(.8,quad_segs=8)
    ob=[CR[int(j)].buffer(.35) for j in CT.query(g,predicate='intersects')]+[WL[int(j)].buffer(2.6 if WL[int(j)].length>400 else .5) for j in WT.query(g.buffer(3),predicate='intersects')]+[BL[int(j)]['g'].buffer(.8) for j in BT_.query(g,predicate='intersects')]
    g=g.difference(unary_union(ob)) if ob else g;g=g.buffer(-.5).buffer(.5,quad_segs=6)
    if g.geom_type!='Polygon': g=min(g.geoms,key=lambda q:q.distance(Point(p))) if not g.is_empty else g
    if g.is_empty or g.area<16 or g.distance(Point(p))>1.5: 
        print('no room',x,y,round(g.area));l_=LineString(c);F_=[CR[int(j)] for j in CT.query(Point(p),predicate='intersects')]
        if F_:
            d_=l_.difference(unary_union(F_).buffer(-.6));d_=max(getattr(d_,'geoms',[d_]),key=lambda q:q.length)
            if 3<d_.length<l_.length and l_.length-d_.length<9: r['l']=d_ if i else LineString(list(d_.coords)[::-1])
        continue
    AR.append(dict(k='yard',g=g,a=0,pri=3.2));z=g.buffer(.3);n0=len(PT);PT[:]=[t for t in PT if not(abs(t[1]-cx)<9 and abs(t[2]-cy)<9 and z.contains(Point(t[1],t[2])))]
    q=[g.exterior.interpolate(f,normalized=True) for f in(.15,.3,.45,.6,.75,.9)];q=max(q,key=lambda v:LineString(c).distance(v));w=(cx-q.x,cy-q.y);l=math.hypot(*w) or 1
    if LineString(c).distance(q)>3 and g.buffer(-.9).contains(Point(q.x+w[0]/l*1.5,q.y+w[1]/l*1.5)): PT.append((rn.choice(['hay','trough','crate','hay']),round(q.x+w[0]/l*1.5,2),round(q.y+w[1]/l*1.5,2),round(math.atan2(w[1],w[0])+math.pi/2,2),1))
    zc=g.representative_point() if not g.contains(g.centroid) else g.centroid
    if Point(p).distance(zc)>.4 and (not g.buffer(-1.2).contains(Point(p))):
        h_=max((-1,0),key=lambda v:0);dz=(zc.x-p[0],zc.y-p[1]);ca=(dz[0]*u[0]+dz[1]*u[1])/math.hypot(*dz)
        if ca>0: c.append((zc.x,zc.y))
        else:                                                            # the end lies past the middle of the place: it stops at the middle
            l_=LineString(c);k_=l_.project(zc);c=[q[:2] for q in shapely.ops.substring(l_,0,max(2,k_)).coords]
        r['l']=LineString(c if i else c[::-1])
    nb+=1;pl.append([x,y,12])
# a trail that ran on under a flight of steps ends at the steps; one stops at the car park, not before it
for r in LV:
    for x,y,cut in((5973,2115,-2.6),(14981,6600,1.6)):
        i,d=ends(r,x,y)
        if d<1.5:
            c=[q[:2] for q in r['l'].coords];c=c if i else c[::-1]
            if cut<0: c=[q[:2] for q in shapely.ops.substring(LineString(c),0,LineString(c).length+cut).coords]
            else: (ax,ay),(bx,by)=c[-2:];l=math.dist((ax,ay),(bx,by));c.append((bx+(bx-ax)/l*cut,by+(by-ay)/l*cut))
            r['l']=LineString(c if i else c[::-1])
# the sand path of the little lighthouse reaches its door
r=min((r for r in RD if not r.get('gone') and r['c']=='track' and r['l'].distance(Point(6277,11684))<6),key=lambda r:r['l'].distance(Point(6270,11680)));_c=[q[:2] for q in r['l'].coords];_n=[(6278.5,11684.2),(6276.6,11684.2),(6274.5,11683.4),(6272.6,11681.9),(6271.2,11680.6)];print('lighthouse',len(_c))
RD.append(dict(r,l=LineString(_n),br=[],tn=[],n=None))
# door paths are free
import pickle as _p
_o=[x[4] for x in _p.load(open('/tmp/bt/onpath.pkl','rb')) if not x[0].startswith(('car','awning','amb','van','bs_','logs')) and x[3]>.2];_o=[t[:3] for t in _o];n0=len(PT);PT[:]=[t for t in PT if t[:3] not in _o]
print('turning places',nb,'mill tracks',nm,'off the paths',n0-len(PT));json.dump(pl,open('/tmp/bt/z243.json','w'))
