# 森林小镇, first the trees, then the houses, approved by the user (2026-12-28 11:09): old trees close to the eaves, lanes of earth and needles, the mill wheel at the wall of the saw mill, a stone race in steps
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_m2=Counter();_D=json.load(open('/tmp/h/plan_森林小镇.json'));_A=['小方石',.36,.3,['#a2a695','#93988a','#aeb1a1'],'#7a7f70'];_E=['夯土',0,0,['#a08362','#93765a','#ad9070'],'#83694d']
streets(W,_D,{r['名字']:_E for r in _D['改路'] if '石头' not in r['路面']},wipe=('榫头巷','刨花巷','苔石巷','蜂房巷','松果巷','炭窑巷'),n=_m2)
for r in RD:                                             # the three streets have their greenish setts already
    if r.get('n') in('年轮大街','蜂蜜街','木匠街') and not r.get('gone'): r['pave']='旧石头路'
_p=['#776650','#83705a','#6d5f4c','#7c6a55','#61703f','#80694f','#74634f'];roofs(BL,IDS4['森林小镇'],[mixc(c,'#dcc6a4',.1) for c in _p],skip={2401},n=_m2)
_w=(3718.2,7585.1,-.58);PT[:]=[p for p in PT if not(p[0]=='waterwheel' and math.dist(p[1:3],(3722.6,7591))<2)];b=BL[44];b['parts']=[(_w[0],_w[1],1.3,6,_w[2],'flat','#6b4f35')];b['g']=affinity.rotate(box(_w[0]-.65,_w[1]-3,_w[0]+.65,_w[1]+3),_w[2],origin=_w[:2],use_radians=True);b['plain']=1;PT.append(('waterwheel',_w[0],_w[1],_w[2],.92))
_bt=STRtree([b['g'] for b in BL])
for t in _D['街上的造型']:
    if t['名字']=='老树桩': continue                       # the stump stands there already, the same size
    P=Polygon(ring(t['边']));put(BL,P,t,t['颜色'],_bt);_m2[t['名字']]+=1
    PT[:]=[p for p in PT if not(p[0] in LOOSE|{'olive'} and P.distance(Point(p[1],p[2]))<1)]
_wa=min((a for a in AR if a['k']=='water' and a['g'].area<400 and a['g'].distance(Point(3722,7591))<5),key=lambda a:a['g'].distance(Point(3722,7591)));_ln=min((l for l in LN if l['k']=='brook' and l['l'].distance(Point(3713,7579))<6),key=lambda l:l['l'].distance(Point(3713,7579)))['l']
_q=0
for d in range(12,int(_ln.length)-6,9):                   # the sills of the stone race, one every nine metres
    a,c=_ln.interpolate(d-.4).coords[0],_ln.interpolate(d+.4).coords[0];x,y=(a[0]+c[0])/2,(a[1]+c[1])/2;an=math.atan2(c[1]-a[1],c[0]-a[0]);r=affinity.rotate(box(x-.28,y-5,x+.28,y+5),an,origin=(x,y),use_radians=True).intersection(_wa['g'].buffer(.35));r=max(getattr(r,'geoms',[r]),key=lambda u:u.area)
    if r.is_empty or r.area<.8 or r.area>5 or r.distance(BL[44]['g'])<2: continue
    BL[43].setdefault('deco',[]).append(['p',ring(list(r.minimum_rotated_rectangle.exterior.coords)),'石渠的坎',.3,'#8f8d80']);_q+=1;_D['街上的造型'].append({'街':'','名字':'石渠的坎','种类':'站','边':ring(list(r.minimum_rotated_rectangle.exterior.coords)),'底':0,'顶':.3,'颜色':'#8f8d80','说明':'石渠一级一级，每过一道坎水面低一级，两道坎之间水面是平的'})
_m2['sills']=_q
BL[43].setdefault('deco',[]).append(['p',r2(_wa['g'].simplify(.15).exterior.coords)[:-1],'石渠的石边',.2,'#a09d8e'])
_N=Near(W,box(2800,7100,4100,8300))
for t in _D['加东西']:
    q=_N.place(Point(t['x'],t['y']),far=3.5,r=.35,house=1.1,mine=3.2)
    if not q: _m2['tree left out']+=1;t['拿掉']=1;continue
    if math.hypot(*q)>0: _m2['tree moved']+=1
    t['x'],t['y']=round(t['x']+q[0],2),round(t['y']+q[1],2);PT.append((t['种类'],t['x'],t['y'],0,round(t['大小']*(.8 if t['种类']=='pine' else .84)*(.92+.02*((t['x']*7)%9)),2)));_m2[t['种类']]+=1
_D['加东西']=[t for t in _D['加东西'] if not t.get('拿掉')];json.dump(_D,open('/tmp/h/plan_森林小镇_放好.json','w'),ensure_ascii=False,indent=0);print('340',dict(_m2))
