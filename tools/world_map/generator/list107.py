# 红岩峡谷: rope bridge, big road bridge, a lane of houses along the rim, a car park and a lookout on the other side
import pickle as _pk7,random as _r7
from shapely import affinity
_C7=_pk7.load(open('/tmp/h/cany.pkl','rb'));_G7=_C7['layers'][0];_R7=_r7.Random(107)
_road=lambda c,pts,w,**k:RD.append({**dict(c=c,l=LineString(pts),w=w,n=None,br=[],bt=[],tn=[],ov=[],oa=[],un=[],cany=1),**k})
_cc=lambda d,n=3:[d:=[d[0]]+[z for a,b in zip(d,d[1:]) for z in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[d[-1]] for _ in range(n)][-1]
# 1 the road over the gorge
_h7=[r for r in RD if r.get('n')=='云端公路' and r['l'].intersects(_G7)];print('road crosses',len(_h7))
for r in _h7:
    x=r['l'].intersection(_G7.buffer(3.5))
    for u in getattr(x,'geoms',[x]):
        if u.length>40: r['br']=list(r.get('br') or [])+[u];r['bt']=(list(r.get('bt') or [])+[0]*9)[:len(r['br'])-1]+[0];print('big bridge',round(u.length),[tuple(map(round,q)) for q in(u.coords[0],u.coords[-1])])
# the pylon stands well back from the edge
for l in LN:
    if l['k']=='hv': l['l']=LineString([(14866,6722) if math.dist(q[:2],(14868,6696))<6 else q for q in l['l'].coords])
# 2 the rope bridge
_bx=15167.;_c=LineString([(_bx,6900),(_bx+4,6640)]).intersection(_G7);_a,_b=max(_c.coords,key=lambda q:q[1]),min(_c.coords,key=lambda q:q[1])
_u=((_b[0]-_a[0])/_c.length,(_b[1]-_a[1])/_c.length);A7=(_a[0]-_u[0]*1.6,_a[1]-_u[1]*1.6);B7=(_b[0]+_u[0]*1.6,_b[1]+_u[1]*1.6);print('rope bridge',round(_c.length),A7,B7)
W['rope']=dict(a=[round(v,2) for v in A7],b=[round(v,2) for v in B7],w=2.4,name='红岩吊桥')
LANE=_cc([(15036.5,6806),(15052,6812),(15073,6826),(15088,6856),(15128,6866),(15158,6853),(15186,6840),(15228,6836),(15262,6825),(15290,6810)])
_road('trail',_cc([(15160,6852.5),(15165,6836),(15166,6818),A7]),2.6)
_road('trail',[A7,B7],2.4,br=[LineString([A7,B7])],bt=[6])
_N=[B7,(B7[0]-1,B7[1]-9)]
for x in range(15140,15020,-15):
    ys=_G7.intersection(LineString([(x,6500),(x,6790)]));_N.append((x,ys.bounds[1]-15-3*math.sin(x/19)))
_N+=[(15031,6618),(15020,6604)];NT=_cc(_N);_road('trail',NT,2.6)

# 3 the lane 崖边巷: one surface with the yard's road, a turning place at its end
LL=LineString(LANE);_road('lane',LANE,4.6,n='崖边巷');_end=Point(LANE[-1]);_new=unary_union([LL.buffer(2.3,quad_segs=16),_end.buffer(7.2,quad_segs=32)])
for k,v in S['m'].items():
    for i,g in enumerate(v):
        if g.distance(Point(15036,6806))<2 and g.area<900:
            U=unary_union([g,_new]).buffer(3.2,quad_segs=16).buffer(-3.2,quad_segs=16).buffer(-.02).buffer(.02);v[i]=U;_kl=k;OLD=g;print('lane joined',k,round(g.area),round(U.area))
_z7=U.buffer(.3).difference(OLD.buffer(.35))
for q in('ed',):
    n=[]
    for l in S[q]:
        if l.distance(_z7)>.05: n.append(l);continue
        d=l.difference(U.buffer(-.05));n+=[u for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>.3]
    e=U.boundary.intersection(_z7);S[q]=n+[u for u in getattr(e,'geoms',[e]) if u.geom_type=='LineString' and u.length>.3]
# 4 houses on both sides, doors to the lane; those in the north stand between the lane and the edge
_T=[b for b in BL if b.get('a') and b['a'][0]=='红岩村' and b['k']=='adobe' and not b.get('n') and not b.get('who') and b.get('door') and b['g'].area<190];print('patterns',len(_T))
_COL=['#ead9b8','#c9805c','#f0e2c2','#b9694a','#e6d2a8','#d49a72'];_occ=[b['g'].buffer(2) for b in BL if b['g'].distance(LL)<60]+[a['g'].buffer(1) for a in AR if a.get('g') is not None and a['k'] in('court','court_d','sandp','parking') and a['g'].distance(LL)<60]+[LineString(r['l'].coords).buffer(r['w']/2+1.5) for r in RD if r.get('cany') and r.get('n')!='崖边巷']+[_G7.buffer(6.5),U.buffer(.4)]
_num={1:1,-1:2};made=[]
def _house7(s,side,tn):
    p=LL.interpolate(s);q=LL.interpolate(min(LL.length,s+1));t=(q.x-p.x,q.y-p.y);h=math.hypot(*t);t=(t[0]/h,t[1]/h);n=(t[1]*side,-t[0]*side)     # n points away from the lane; side 1 = north
    b0=_T[tn%len(_T)];c0=b0['g'].centroid;d0=b0['door'];rot=math.atan2(-n[1],-n[0])-math.atan2(d0[1]-c0.y,d0[0]-c0.x)
    # square the turn to the walls
    pa=b0['parts'][0][4];ta=math.atan2(t[1],t[0]);rot=min((ta-pa+j*math.pi/2 for j in range(-4,5)),key=lambda v:abs(math.atan2(math.sin(v-rot),math.cos(v-rot))))
    Rf=lambda x,y:(math.cos(rot)*(x-c0.x)-math.sin(rot)*(y-c0.y),math.sin(rot)*(x-c0.x)+math.cos(rot)*(y-c0.y))
    P=[(*Rf(u[0],u[1]),u[2],u[3],u[4]+rot,u[5],None) for u in b0['parts']];from shapely.geometry import box as bx
    gs=unary_union([affinity.rotate(bx(x-w/2,y-d/2,x+w/2,y+d/2),a,origin=(x,y),use_radians=True) for x,y,w,d,a,_,_ in P]);fr=min(u*-n[0]*-1+v*-n[1]*-1 for u,v in gs.convex_hull.exterior.coords)
    al=[u*t[0]+v*t[1] for u,v in gs.convex_hull.exterior.coords];off=2.3+3.4-fr;ox=p.x+n[0]*off-t[0]*(min(al)+max(al))/2+t[0]*1.9;oy=p.y+n[1]*off-t[1]*(min(al)+max(al))/2+t[1]*1.9;g=affinity.translate(gs,ox,oy)
    hw=(max(al)-min(al))/2;dep=max(u*n[0]+v*n[1] for u,v in gs.convex_hull.exterior.coords)-fr
    F=lambda a_,b_:(p.x+t[0]*a_+n[0]*b_,p.y+t[1]*a_+n[1]*b_)
    yd=Polygon([F(-hw-2.9,2.5),F(hw+3.0,2.5),F(hw+3.0,2.5+3.2+dep+5.5),F(-hw-2.9,2.5+3.2+dep+5.5)]).difference(U.buffer(.25)).difference(_G7.buffer(5.5))
    if any(yd.intersection(o).area>3 for o in _occ) or any(g.distance(o)<.4 for o in _occ): return False
    col=_COL[len(made)*5%6];no=_num[side];_num[side]+=2
    c1=g.centroid;dl=Rf(*d0);door=(dl[0]+ox,dl[1]+oy)
    BL.append({**{k:v for k,v in b0.items() if k not in('g','parts','door','a','who')},'parts':[(x+ox,y+oy,w,d,a,r_,col if i==0 else ('#e2c79a' if col!='#e2c79a' else '#d8bd8a')) for i,(x,y,w,d,a,r_,_) in enumerate(P)],'g':g,'door':door,'a':('崖边巷',no),'n':None,'use':None})
    ang=math.atan2(t[1],t[0]);AR.append(dict(k='court_d',g=yd.buffer(-.02),a=ang,t=f'崖边巷 {no} 号的院子',d=_R7.choice(['晾着一排刚做好的碗。','墙角堆着劈好的柴。','矮墙上摆着没卖掉的杯子。','种着几棵耐旱的花。','地上晒着红土。']),yd=1))
    e=yd.exterior;ring=LineString([F(-hw-2.9,3.0),F(-hw-2.9,2.5+3.2+dep+5.5),F(hw+3.0,2.5+3.2+dep+5.5),F(hw+3.0,3.0)]);w_=ring.difference(_G7.buffer(5.5)).difference(U.buffer(.5));LN.extend(dict(k='mudwall',l=u) for u in getattr(w_,'geoms',[w_]) if u.length>1.5)
    a0=math.atan2(-n[1],-n[0]);x,y=F(-hw-.9,2.5+3.3);PT.append(('cpadc',x,y,a0+math.pi,1))
    if _R7.random()<.7: PT.append((_R7.choice(['car_g','car_y','car_r','car_w']),x,y,a0,1))
    H7.append((round(c1.x,1),round(c1.y,1)))
    PT.append(('gdoor',door[0],door[1],a0,1))
    bk=lambda u,v:F(u,2.5+3.2+dep+v);R=_R7
    for nm,u,v,sc in((R.choice(['palm','acacia','acacia']),R.uniform(-hw,hw),3.2,.5),('pot',R.uniform(-hw,0),1.5,1),('pot',R.uniform(0,hw),1.2,1.05),(R.choice(['bench','barrel','crate','pottedtree']),R.uniform(-hw+1,hw-1),1.6,.8)):
        X=bk(u,v)
        if yd.buffer(-.6).contains(Point(X)): PT.append((nm,*X,ang,sc))
    if len(made)%2==0: PT.append((R.choice(['awning','awning_g','awning_b']),*F(1.9-(max(al)-min(al))*.18,2.5+3.0-.7),ang,.55))
    made.append(yd);_occ.append(yd.buffer(.5));return True
H7=[];_i=0
for side in(1,-1):
    s=LL.project(Point(15168,6849))+(12 if side==1 else 4)
    while s<LL.length-9:
        if _house7(s,side,_i): s+=18.4;_i+=1
        else: s+=1.5
print('houses',len(made),_num)
# 5 the keeper's hut beside the bridge, posts, anchor stones, blanket and the dish of salt on the far side
_hx,_hy=A7[0]-8.5,A7[1]+7.5;_hg=affinity.rotate(box(_hx-2.6,_hy-2.1,_hx+2.6,_hy+2.1),12)
if _hg.distance(_G7)>3: BL.append(dict(parts=[(_hx,_hy,5.2,4.2,math.radians(12),'flat','#c9805c')],k='adobe',n='看桥小屋',a=None,h=1,g=_hg,use='砾伯白天坐在这里，记得每一个走到一半又回头的人。',public=1));PT.append(('bench',_hx+4.2,_hy-.5,math.radians(100),.8));print('hut ok')
PT.append(('kilnd',A7[0]+7.5,A7[1]+6.5,0,1))
W['pois'].append(dict(i='spot',n='红岩吊桥',x=(A7[0]+B7[0])/2,y=(A7[1]+B7[1])/2,d='只给人走的木板吊桥，绳子上挂着小铃铛。风大的时候要扶着绳子慢慢走。',lv=1))
# 6 the other side: car park west of 云端公路, a lookout over the wide valley
_wr=min(_h7,key=lambda r:r['l'].distance(Point(15000,6590)))['l'];_s=_wr.project(Point(15010,6585));_p=_wr.interpolate(_s);_p2=_wr.interpolate(_s+1);_t=(_p2.x-_p.x,_p2.y-_p.y);_n=(-_t[1],_t[0]);_n=_n if _n[0]<0 else(-_n[0],-_n[1])
print('road at',_p,_t,_n)
_f=lambda a,b:(_p.x+_t[0]*a+_n[0]*b,_p.y+_t[1]*a+_n[1]*b);_ta=math.atan2(_t[1],_t[0])
_pk=Polygon([_f(-15,12),_f(15,12),_f(15,30),_f(-15,30)]).buffer(2,join_style=1);_dr=Polygon([_f(-3,5.8),_f(3,5.8),_f(3,13),_f(-3,13)])
print('car park off the edge',round(_pk.distance(_G7),1),'veg',[b['k'] for b in BL if b['g'].distance(_pk)<3])
_pa=unary_union([_pk,_dr]).buffer(1.6).buffer(-1.6);AR.append(dict(k='sandp',g=_pa,pri=1.7,t='红岩观景台停车场',d='13 个位。看峡谷的人把车停在这里，再走过去。'))
for i in range(9):
    x,y=_f(-12+i*3,25.6);PT.append(('bayg',x,y,_ta,1))
    if i in(0,2,3,6,7): PT.append((_R7.choice(['car','car2','car_w','car_v','car_r']),x,y,_ta+math.pi/2*_R7.choice([1,-1]),1))
for i in(-4,-3,3,4):
    x,y=_f(i*3,15);PT.append(('bayg',x,y,_ta,1))
    if i in(-3,4): PT.append(('car_g',x,y,_ta+math.pi/2,1))
PT.append(('giveway',*_f(1.5,7.4),math.atan2(-_n[1],-_n[0]),1));PT.append(('psign',*_f(4.4,8.5),0,1))
# lookout: a deck of planks on the edge, straight west of the car park
_ln=LineString([_f(0,30),_f(0,140)]).intersection(_G7);_e=min((Point(q) for u in getattr(_ln,'geoms',[_ln]) for q in u.coords),key=lambda q:q.distance(Point(_f(0,30))));_L=_e.distance(Point(_f(0,0)));V=_f(0,_L-3.2);print('lookout',V,round(_L))
AR.append(dict(k='deck',g=affinity.rotate(box(V[0]-4,V[1]-9,V[0]+4,V[1]+9),math.degrees(_ta)-90,origin=V)))
_vt=_cc([_f(-6,31.5),_f(-6,38),_f(1,(_L+38)/2-2),_f(0,_L-7.4)]);_road('trail',_vt,2.6)
for o in(-5,0,5): PT.append(('bench',*_f(o,_L-5.6),_ta,.8))
for o in(-6.5,6.5): PT.append(('telescope',*_f(o,_L-1.2),math.atan2(_n[1],_n[0]),1))
PT.append(('acacia',*_f(13,_L-9),0,1.1));PT.append(('acacia',*_f(-15,_L-12),1,.9))
for p in W['pois']:
    if p['n']=='红岩观景台': W['pois'].append(dict(p));p.update(x=V[0],y=V[1],d='站在崖边往西看，谷里的石柱一根一根排过去。傍晚的时候整个峡谷都是红的。');q=W['pois'][-1];q.update(n='麦浪坡观景台',d='下面是一层层的麦田，天气好的时候看得到小叶镇的屋顶。');break
# the crossing from the car park to the path to the bridge
_zs=_s+22;_zp=_wr.interpolate(_zs);PT.append(('zeb12',_zp.x,_zp.y,_ta,1))
for l in W['labels']:
    if l['t']=='红岩峡谷': l.update(x=14640,y=6515,rot=-6,z=30)
# trees and stones on both edges: wide flat crowns, never on a path, a yard or a road
_no=unary_union([o for o in _occ]+[_pa.buffer(3),affinity.rotate(box(V[0]-6,V[1]-11,V[0]+6,V[1]+11),0)]+[r['l'].buffer(r['w']/2+4) for r in RD if r['l'].distance(_G7)<80]+[Point(B7).buffer(9),Point(A7).buffer(9)]);_edge=_G7.geoms[0].exterior;k=0;_put=[]
for i in range(900):
    p=_edge.interpolate(_R7.uniform(0,_edge.length));x,y=p.x+_R7.gauss(0,16),p.y+_R7.gauss(0,16);q=Point(x,y);d=q.distance(_G7)
    if not 4<d<30 or not 14330<x<15440 or q.within(_no) or q.distance(_no)<3: continue
    r=_R7.random();sc=_R7.uniform(.7,1.25);m=8 if r<.45 else 4
    if any(math.dist((x,y),z[:2])<m+z[2]*.4 for z in _put): continue
    _put.append((x,y,m));PT.append(('acacia',x,y,_R7.random()*6,sc) if r<.45 else (('redrock',x,y,_R7.random()*6,_R7.uniform(.8,1.8)) if r<.8 else ('shrub',x,y,0,_R7.uniform(.8,1.3))))
print('trees and stones',len(_put))
for q,nm in((A7,1),(B7,-1)):
    pass
pickle.dump(dict(LANE=LANE,NT=NT,A=A7,B=B7,V=V,H=H7),open('/tmp/x/c7.pkl','wb'))
