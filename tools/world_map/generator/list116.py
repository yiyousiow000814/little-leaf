# 绿洲停车场: one clean yard, the drivers' house between shed and road; canyon view at the bus stop; give-way marks only where they belong
import numpy as np,math,pickle
from collections import Counter
from shapely.geometry import LineString,Point,Polygon,box
from shapely.affinity import rotate,translate
from shapely.ops import unary_union,substring,linemerge
from shapely.strtree import STRtree
_pg6=lambda g,a=1:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>a]
_ls6=lambda g:[u for u in getattr(linemerge(g) if g.geom_type=='MultiLineString' else g,'geoms',[linemerge(g) if g.geom_type=='MultiLineString' else g]) if u.geom_type=='LineString' and u.length>.3]
B6=box(13200,7190,13500,7640);TK=[LineString([c[:2] for c in r['l'].coords]) for r in W['rails'][67:72]];ML=LineString([c[:2] for c in W['rails'][26]['l'].coords]);TR=unary_union(TK+[ML.intersection(B6)])
shed=next(b for b in BL if b.get('n')=='绿洲停车场检修库');hs=min((b for b in BL if b['k']=='house' and b['g'].distance(Point(13397,7486))<4),key=lambda b:b['g'].area)
rd=next(r for r in RD if r['n']=='东线公路' and r['l'].distance(Point(13380,7400))<60);RL6=LineString([c[:2] for c in rd['l'].coords]);PV=unary_union([g for g in S['w'] if g.intersects(B6)]+[g for v in S['m'].values() for g in v if g.intersects(B6)]).intersection(B6);old=hs['parts'][0]
best=None
for s in np.arange(60,RL6.length-60,4):
    a,b=RL6.interpolate(s-3),RL6.interpolate(s+3);t=math.atan2(b.y-a.y,b.x-a.x);p=RL6.interpolate(s)
    for o in np.arange(12,60,1.5):
        for g in(1,-1):
            c=(p.x-math.sin(t)*o*g,p.y+math.cos(t)*o*g);q=rotate(box(c[0]-12,c[1]-6,c[0]+12,c[1]+6),t,origin=c,use_radians=True)
            if q.distance(TR)>7 and q.distance(shed['g'])>7 and q.distance(PV)>3.2 and q.distance(ML)>q.distance(RL6):
                e=q.distance(shed['g'])+q.distance(Point(13395,7470))*.35
                if best is None or e<best[0]: best=(e,c,t,q)
print('house',None if best is None else [round(best[0]),[round(v) for v in best[1]],round(best[3].distance(TR)),round(best[3].distance(PV))])
_,c,t,q=best;f0,f1=hs['g'],q;hs['parts']=[(c[0],c[1],24,12,t)+tuple(old[5:])];hs['g']=q;[hs.pop(k,None) for k in('dr',)]
if hs.get('door'): del hs['door']
# the yard: one outline
Y=unary_union([k.buffer(6.5) for k in TK]+[shed['g'].buffer(5),q.buffer(5)]);_g6=[u for v in S['m'].values() for u in v if u.distance(Point(13407,7497))<8 and u.area<2000] or [Point(13407,7497).buffer(5)];Y=unary_union([Y,unary_union([shed['g'],q]).convex_hull.buffer(4),LineString([q.centroid.coords[0],(13404,7488)]).buffer(6),Point(13405,7492).buffer(7)]).buffer(16).buffer(-17).buffer(1).difference(PV.buffer(.02))
gate=next((r for r in RD if r['c']=='rural' and r['l'].distance(Point(13419,7497))<3 and r['l'].length<60),None);gl=LineString([c_[:2] for c_ in gate['l'].coords]);print('road in to rails',round(gl.distance(TR),1),'yard to road in',round(Y.distance(gl),1))
Y=max(_pg6(Y),key=lambda g:g.area);Y=Polygon(Y.exterior)
Y=max(_pg6(Y.difference(PV.buffer(.02))),key=lambda g:g.area)
_n=0
for a in AR:
    if a['k']=='yard' and a.get('g') is not None and a['g'].distance(Point(13340,7420))<40 and 7000<a['g'].area<9000: a['g']=Y;_n+=1
AR[:]=[a for a in AR if not(a['k']=='garden' and a.get('g') is not None and a['g'].distance(Point(13398,7476))<2)]
u=lambda dx,dy:(c[0]+dx*math.cos(t)-dy*math.sin(t),c[1]+dx*math.sin(t)+dy*math.cos(t))
LN[:]=[l for l in LN if not(l['k']=='mudwall' and l['l'].distance(Point(13400,7473))<14)]
PT[:]=[p for p in PT if not(p[0] in('table','cpadc','car','bench','bin','dropk','barrel','pot','tableset','umbrella') and math.dist(p[1:3],(13398,7476))<22) and not(p[0] not in('railcar','bufstop') and q.buffer(.8).contains(Point(p[1:3])))]
for k,dx,dy,a,z in(('bench',-5,-7.2,0,1),('bin',-2.8,-7.1,0,1),('tableset',4,-8.2,.3,1),('pottedtree',11,-7,0,1),('pottedtree',-11,-7,0,1),('bikerack',8.6,-7.4,0,1)):
    p=u(dx,dy)
    if Point(p).distance(TR)>4.5 and Y.buffer(2).contains(Point(p)): PT.append((k,p[0],p[1],t+a,z))
S['ed'][:]=[e for e in S['ed']]
# the road in runs into the yard through a gate, over a dropped kerb
_o6=box(13397.2,7484.5,13403.6,7498.5);_c6=lambda g:_pg6(g.difference(_o6),.6) if g.intersects(_o6) else [g]
S['w'][:]=[u_ for g in S['w'] for u_ in _c6(g)];AR[:]=[x_ for a in AR for x_ in ([{**a,'g':u_} for u_ in _c6(a['g'])] if a['k']=='walk' and a.get('g') is not None and a['g'].intersects(_o6) else [a])];S['ed'][:]=[u_ for e in S['ed'] for u_ in(_ls6(e.difference(_o6)) if e.intersects(_o6) else [e])]
_nr=Point(13405,7497).buffer(9)
for k_,v_ in S['m'].items():
    for i_,g_ in enumerate(v_):
        if g_.distance(Point(13404,7499))<.5 and g_.area>30:
            n_=g_.union(_o6.difference(TR.buffer(3)));n_=n_.union(n_.buffer(2.2).buffer(-2.2).intersection(_nr)).difference(TR.buffer(3));n_=n_.difference(box(13390,7480,13412,7486.6));v_[i_]=max(_pg6(n_.buffer(-.8).buffer(.8).union(g_)),key=lambda x:x.area);_nm=v_[i_];break
S['w'][:]=[u_ for g in S['w'] for u_ in (_pg6(g.difference(_nm),.6) if g.intersects(_nr) else [g])];AR[:]=[x_ for a in AR for x_ in ([{**a,'g':u_} for u_ in _pg6(a['g'].difference(_nm),.6)] if a['k']=='walk' and a.get('g') is not None and a['g'].intersects(_nr) else [a])]
z=gl.interpolate(gl.length/2);print('yard',_n,round(Y.area),'yard touches road in',Y.distance(unary_union([g for v in S['m'].values() for g in v if g.distance(z)<8])))
# ---- a short walk from the bus stop to the rim of the canyon
C6=pickle.load(open('/tmp/h/cany.pkl','rb'));RIM=C6['layers'][0];ps=Point(14490,6737);pd=min((g for g in S['w'] if g.distance(ps)<20),key=lambda g:g.distance(RIM));import shapely
a,b=shapely.ops.nearest_points(pd,RIM);d=math.dist((a.x,a.y),(b.x,b.y));n6=((b.x-a.x)/d,(b.y-a.y)/d);print('stop to rim',round(d),(round(a.x),round(a.y)),(round(b.x),round(b.y)))
e=(b.x-n6[0]*8.5,b.y-n6[1]*8.5);L6=max(2,d-8.5);side=(-n6[1],n6[0]);w=[(a.x-n6[0]*.6,a.y-n6[1]*.6),(a.x+n6[0]*L6*.35+side[0]*2.2,a.y+n6[1]*L6*.35+side[1]*2.2),(a.x+n6[0]*L6*.7-side[0]*1.2,a.y+n6[1]*L6*.7-side[1]*1.2),e]
qq=np.linspace(0,1,24);pth=LineString([tuple(sum(np.array(w[i])*cf for i,cf in enumerate(((1-v)**3,3*v*(1-v)**2,3*v*v*(1-v),v**3)))) for v in qq]);RIMb=RIM.buffer(3.2);pl=Point(e).buffer(6.5).union(pth.buffer(1.3)).buffer(2).buffer(-2).difference(RIMb).difference(unary_union([g for g in S['w'] if g.distance(ps)<40]));pl=max(_pg6(pl),key=lambda g:g.area)
fp=next(a_ for a_ in AR if a_['k']=='walk');S['f'].append(pl);AR.append({**{k:v for k,v in fp.items() if k!='g'},'g':pl});S['ed'].extend(_ls6(LineString(pl.exterior.coords).difference(Point(w[0]).buffer(1.6))))
rail=_ls6(LineString(pl.exterior.coords).intersection(RIM.buffer(9.5)));fk=next((l for l in LN if l['k']=='fence'),None);[LN.append({**{k:v for k,v in fk.items() if k!='l'},'l':r_.buffer(0) if False else r_}) for r_ in rail]
ang=math.atan2(n6[1],n6[0]);
for k,dx,dy,r_ in(('telescope',4.2,0,0),('mapboard',-3.2,4.4,math.pi/2),('bench',.5,-4.6,math.pi/2),('bench',.5,4.6,math.pi/2)): p=(e[0]+n6[0]*dx+side[0]*dy,e[1]+n6[1]*dx+side[1]*dy);PT.append((k,p[0],p[1],ang+r_,1))
_gr={'redrock','rock','rocks','acacia','bush','shrub','tuft','oak','olive','tree'};PT[:]=[p for p in PT if not(p[0] in _gr and pl.distance(Point(p[1:3]))<1.5)]
W['pois'].append({**next(p for p in W['pois'] if p.get('n')=='红岩观景台'),'n':'南缘观景台','x':e[0],'y':e[1],'d':'下了巴士走半分钟，整座峡谷都在脚下。'})
# ---- give-way marks
import re
exec(open('/tmp/h/pavespec.py').read(),(_v6:={}));RG=[(k,v['中心'],v['半径'],v['面']) for k,v in _v6['R'].items() if v['中心'] and v['半径']]
def stony(x,y,rc,w):
    b=min(((math.dist(c_,(x,y))/r_,f) for _,c_,r_,f in RG),key=lambda z:z[0]);K_='街道' if rc in('street','main') else '巷子';return b[0]<1.05 and b[1][K_]['铺法']!='柏油'
MD6=[g for v in S['m'].values() for g in v];M6=STRtree(MD6);RR=[r for r in RD if not r.get('gone') and r['c'] in('lane','street','main','rural','hw','ramp','alley','track')];RT6=STRtree([r['l'] for r in RR]);cn=Counter();o=[];BT6=STRtree([b['g'] for b in BL]);WD6=STRtree(S['w'])
for p in PT:
    if p[0]!='yield': o.append(p);continue
    x,y,a,z=p[1:5];X=Point(x,y);ux,uy=math.cos(a),math.sin(a)
    c=sorted((abs(math.cos(math.atan2(*(lambda A,B:(B.y-A.y,B.x-A.x))(l.interpolate(max(0,l.project(X)-1.5)),l.interpolate(l.project(X)+1.5)))-a)),float(X.distance(l)),i) for i,l in((int(i),RR[int(i)]['l']) for i in RT6.query(X.buffer(7),predicate='intersects')))
    c=[q_ for q_ in c if q_[1]<RR[q_[2]]['w']/2+1.2 and q_[0]<.5]
    if not c: cn['on no side road']+=1;continue
    r=RR[c[0][2]];l=r['l'];s=l.project(X);A,B=l.interpolate(max(0,s-1.2)),l.interpolate(min(l.length,s+1.2));t0=math.atan2(B.y-A.y,B.x-A.x);nx,ny=-math.sin(a),math.cos(a)
    if stony(x,y,r['c'],r['w']) and r['w']<7: cn['cobbled lane, no paint']+=1;continue
    # the triangles must lie on the road, square to it, in the half that drives out (left)
    hd=t0 if math.cos(t0-(a-math.pi/2))>=0 else t0+math.pi     # p points: local -y looks to the junction
    fw=(math.sin(a),-math.cos(a));hd=math.atan2(fw[1],fw[0]);hd=t0 if math.cos(t0-hd)>0 else t0+math.pi;a2=hd+math.pi/2;P=l.interpolate(s);w=r['w'];half=w/2-.45
    if w<4.6: cx,cy,sc=P.x,P.y,min(1.12,(w-.9)/3.4)
    else: ln=(math.sin(hd),-math.cos(hd));m=.2+half/2;cx,cy,sc=P.x+ln[0]*m,P.y+ln[1]*m,min(1.12,(half-.25)/3.4)
    best=None
    for back in np.arange(0,5.6,.4):
        qx,qy=cx-math.cos(hd)*back,cy-math.sin(hd)*back;g=rotate(box(qx-1.72*sc,qy-1.1*sc,qx+1.72*sc,qy+1.15*sc),a2,origin=(qx,qy),use_radians=True)
        if any(g.within(MD6[int(i)].buffer(.03)) for i in M6.query(g,predicate='intersects')) and not len(BT6.query(g,predicate='intersects')) and not len(WD6.query(g.buffer(-.05),predicate='intersects')): best=(qx,qy);break
    if best is None: cn['no room']+=1;continue
    cn['kept']+=1;o.append(('yield',best[0],best[1],a2,sc))
PT[:]=o;print('give-way marks',dict(cn))
# ---- the hill road: the loose strip of sand and the dark half circle at its end
for g in list(S['bo']):
    if g.distance(Point(11338,3372))<3 if hasattr(g,'distance') else False: print('edge strip',round(g.length));S['bo'].remove(g)
for a_ in AR:
    if a_.get('g') is not None and a_['k'] in('boardwalk','deck','pier','plank','jetty') and a_['g'].distance(Point(6821,15087))<40: _d6=a_['g'];_m=len(PT);PT[:]=[p for p in PT if not(p[0]=='banana' and _d6.distance(Point(p[1:3]))<1.4)];print('bananas',a_['k'],_m-len(PT))
