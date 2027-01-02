# five places of 眠风岛, approved by the user (2026-12-28 14:01: 其他没问题): 长桥镇 (the old bridge as station hall), 鹿鸣原 (turf roofs), 千层湾 (straw roofs, stacks), 雪笠村 (pointed roofs), 雾泉乡 (white pools, copper troughs)
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_m9=Counter();_I7=json.load(open('/tmp/h/places347.json'));_P7={c:json.load(open(f'/tmp/h/plan_{c}.json')) for c in _I7}
def _st7(c,rule,wipe=False,tag=None):
    """own paving for the roads of ONE place (names such as 站前路 exist in several)"""
    A=unary_union([BL[i]['g'] for i in _I7[c]]).convex_hull.buffer(260);S=W['surf']
    for r in _P7[c]['改路']:
        L=[q for q in RD if q.get('n')==r['名字'] and not q.get('gone') and q['c'] not in('steps','ped','path') and q['l'].intersects(A)]
        if not L: _m9['no carriageway: '+r['名字']]+=1;continue
        for q in L: q['pave']=tag or r['路面']
        a,g=own(W,r['名字'],L,rule);_m9['m2 '+c]+=a
        if not wipe: continue
        o=[]
        for m in S['mk']:
            if m[0] in('m','h','e') and m[1].intersects(g):
                for u in getattr(m[1].difference(g),'geoms',[m[1].difference(g)]):
                    if u.geom_type=='LineString' and u.length>2: o.append((m[0],u,*m[2:]))
                _m9['lines wiped']+=1
            else: o.append(m)
        S['mk'][:]=o
def _rect(p,k=1.): x,y,w,d,a=p[:5];return r2([(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)) for u,v in((-w/2*k,-d/2*k),(w/2*k,-d/2*k),(w/2*k,d/2*k),(-w/2*k,d/2*k))])
def _oval(x,y,a,b,n=40): return r2([(x+a*math.cos(e*2*math.pi/n),y+b*math.sin(e*2*math.pi/n)) for e in range(n)])
# ---- 长桥镇
c='长桥镇';roofs(BL,_I7[c],_P7[c]['配色']['屋顶'],skip={2371,409,2407,13332},n=_m9);b=BL[409]
b['parts']=[(*b['parts'][0][:5],'flat','#cf6a54')];b['plain']=1;b['tall']=22;b['use']='旧跨海桥换下来的主跨，横在铁轨上面，中间装了玻璃';b.setdefault('deco',[]).append(['p',_rect(b['parts'][0]),'旧桥的弯背桁架',22,'#cf6a54']);PT[:]=[p for p in PT if not(p[0]=='roofsun' and b['g'].contains(Point(p[1],p[2])))]
for i in(2407,13332):
    b=BL[i];b['plain']=1;b['parts']=[(*q[:5],'flat','#cf6a54') for q in b['parts']]
    for q in b['parts']: b.setdefault('deco',[]).append(['p',_rect(q),'一格一格的斜屋顶',.6,'#cf6a54'])
    PT[:]=[p for p in PT if not(p[0]=='roofsun' and b['g'].contains(Point(p[1],p[2])))]
# ---- 鹿鸣原
c='鹿鸣原';_st7(c,['细沙',0,0,['#d9ceb8','#d1c5ad','#e2d8c5'],'#b9ab90'],wipe=True);roofs(BL,_I7[c],['#93b85c','#a3c272','#8fae5a'],skip={4541,335,336},n=_m9)
PT[:]=[p for p in PT if not(p[0]=='roofcrown' and BL[335]['g'].contains(Point(p[1],p[2]))) and not(p[0]=='pagoda' and BL[336]['g'].contains(Point(p[1],p[2])))]
b=BL[335];x,y=b['parts'][0][:2];b['parts']=[(x,y,58,48,0,'flat','#e6dcc6')];b['h']=3;b['plain']=1;b['tall']=26;b['use']='大殿，四面都开着，没有门槛，鹿从中间走过去';b['deco']=[['p',_oval(x,y,29*k_,24*k_),'大殿的草屋顶',h_,'#93b85c'] for k_,h_ in((1,7),(.76,13),(.53,18))]+[['p',_oval(x,y,10.5,9.2),'大殿中间的老树',26,'#6f9f4c']]
b=BL[336];x,y=b['parts'][0][:2];b['parts']=[(x,y,12,12,0,'flat','#b98d63')];b['plain']=1;b['tall']=43;b['use']='木塔，一条缓坡绕着往上六圈，鹿也走得上去';b['deco']=[['p',_oval(x,y,6,6,28),'绕着往上的木坡',43,'#b98d63']]
_B=box(26300,8900,27300,9700);_nr=Near(W,_B);_o=[]
for t in _P7[c]['加东西']:
    g=None
    for s in range(0,9):
        for e in range(16 if s else 1):
            q=Point(t['x']+math.cos(e*.3927)*s*.25,t['y']+math.sin(e*.3927)*s*.25)
            if not _nr.bad(q,r=.15,house=.7,door=1.6,mine=3,pts=.9,line=.35): g=q;break
        if g: break
    if not g: _m9['low lamp left out']+=1;continue
    if s: _m9['low lamp moved']+=1
    _nr.new.append(g);t['x'],t['y']=round(g.x,2),round(g.y,2);_o.append(t);PT.append(('lowlamp',t['x'],t['y'],0,1));_m9['low lamps']+=1
_P7[c]['加东西']=_o
# ---- 千层湾
c='千层湾';_st7(c,['错缝石板',.9,.62,['#c9c1b0','#bdb4a2','#d5cdbd'],'#9b927f'])
roofs(BL,_I7[c],['#dab466','#f6cf66','#c7a268'],skip={7989},to={'gable':'thatch','hip':'thatch'},n=_m9);_f=[a for a in AR if a['k']=='paddyg'];_ft=STRtree([a['g'] for a in _f]);_w7=STRtree([a['g'] for a in AR if a['k'] in('paddy','paddyw','water')])
for t in _P7[c]['街上的造型']:
    q=Polygon(t['边']).centroid
    for s in range(0,24):
        ok=[z for e in range(16) for z in[Point(q.x+math.cos(e*.3927)*s*.4,q.y+math.sin(e*.3927)*s*.4)] if not len(_w7.query(z,'dwithin',distance=1.7))]
        if ok: break
    if s: _m9['stack moved']+=1
    q=ok[0];r=math.dist(t['边'][0],(Polygon(t['边']).centroid.x,Polygon(t['边']).centroid.y));PT.append(('strawstack',round(q.x,2),round(q.y,2),0,round(r/1.5,2)));t['边']=_oval(q.x,q.y,r,r,16);_m9['stacks']+=1
    for i in _ft.query(q,'dwithin',distance=1.2):
        if _f[i].get('n')!='收过的稻田': _f[i]['n']='收过的稻田';_m9['fields cut']+=1
# ---- 雪笠村
c='雪笠村';_st7(c,['错缝石板',1.0,.7,['#d8d4cd','#cbc7c1','#e3e0da'],'#a8a49d'],wipe=True,tag='浅色石板，冬天是踩实的雪');_c=_P7[c]['配色']['屋顶']
for t in _P7[c]['改房子']:
    i=t['旧编号'];b=BL[i]
    if i==13557: roofs(BL,[i],_c,to={'hip':'thatch'},n=_m9);continue
    assert i!=269;ps=[];b['plain']=1;m=0;b.setdefault('deco',[])
    for j,q in enumerate(b['parts']):
        w,d=q[2:4];col=tone(i*3+j,_c)
        if max(w,d)/min(w,d)>1.8: ps.append((*q[:5],'gable',col,*q[7:]));continue
        ps.append((*q[:5],'cone',col,*q[7:]));m=max(m,min(w,d));b['deco'].append(['p',_rect(q),'尖顶草屋',min(15,3+.9*min(w,d)),col]);_m9['pointed roofs']+=1
    b['parts']=ps
    if m: b['tall']=round(min(15,3+.9*m),1)
# ---- 雾泉乡
c='雾泉乡';_st7(c,['错缝石板',.7,.5,['#aba1a2','#9d9396','#b9b0b0'],'#857b80'])
roofs(BL,_I7[c],_P7[c]['配色']['屋顶'],skip={17364,13421},n=_m9)
_B=box(22300,6500,24000,7300);_rd=STRtree([g for v in W['surf']['m'].values() for g in v if g.intersects(_B)]);_dv=STRtree([a['g'] for a in AR if (a['k'][:2]=='dv' or a['k'] in('parking','bay','tact','lbay','kbay','walk','steps')) and a['g'].intersects(_B)]);_bt=STRtree([b['g'] for b in BL]);_hd=[p for p in PT if _B.contains(Point(p[1],p[2])) and p[0] not in LOOSE|{'steam','rail'}];_ht=STRtree([Point(p[1],p[2]) for p in _hd]);_dr=STRtree([Point(b['door'][:2]) for b in BL if b.get('door')]);_rl=[r for r in RD if not r.get('gone') and r['l'].intersects(_B) and r['c']!='ghost'];_rt=STRtree([r['l'] for r in _rl]);_ln=STRtree([l['l'] for l in LN if l['l'].intersects(_B) and l['k'] in('fence','hedge','lowwall','whitewall','stonewall','railing','handrail','stairs')] or [Point(0,0)])
def _no(g,m=.2):
    """what a pool or a trough must leave free: pavements, roads, paths, drives, houses, doors"""
    Z=[t.geometries[i].buffer(m) for t in(_rd,_dv) for i in t.query(g,'dwithin',distance=m)]+[_bt.geometries[i].buffer(.6) for i in _bt.query(g,'dwithin',distance=.6)]+[_dr.geometries[i].buffer(1.6) for i in _dr.query(g,'dwithin',distance=1.6)]
    Z+=[_rl[i]['l'].buffer(_rl[i]['w']/2+m) for i in _rt.query(g,'dwithin',distance=8)]+[_ln.geometries[i].buffer(.3) for i in _ln.query(g,'dwithin',distance=.3)]
    return unary_union(Z) if Z else Polygon()
_mid=unary_union([LineString([p[:2] for p in r]) for r in W['rivers'] if LineString([p[:2] for p in r]).intersects(_B)]).buffer(3.2);_ter=[];_o=[];_gone=set()   # the middle of the river stays open
for t in _P7[c]['街上的造型']:
    P=Polygon(t['边']).buffer(0)
    if t['名字']=='铜水槽':
        E=ring(t['边']);E=E if math.dist(E[0],E[1])>=math.dist(E[1],E[2]) else E[1:]+E[:1];l=LineString([((E[0][e]+E[3][e])/2 if 0 else (E[0][0]+E[3][0])/2 if e==0 else (E[0][1]+E[3][1])/2) for e in(0,1)] and [((E[0][0]+E[3][0])/2,(E[0][1]+E[3][1])/2),((E[1][0]+E[2][0])/2,(E[1][1]+E[2][1])/2)])
        z=l.difference(_no(P,.05).buffer(.3));k7=[u for u in getattr(z,'geoms',[z]) if u.geom_type=='LineString' and u.length>1.2]
        if not k7: _m9['trough left out']+=1;continue
        for u in k7: LN.append(dict(k='coppergut',l=u,n='铜水槽'));_m9['trough']+=1;_m9['trough metres']+=round(u.length);_o.append({**t,'边':r2(list(u.buffer(.3,cap_style=2).exterior.coords)[:-1])})
        _gone|={tuple(_hd[i][:3]) for i in _ht.query(l,'dwithin',distance=.5) if _hd[i][0] in('stone','bush','shrub','tuft')}
    elif t['街']=='河岸':
        z=P.difference(_no(P,.4)).difference(_mid).buffer(-.5).buffer(.5)
        for u in getattr(z,'geoms',[z]):
            if u.geom_type=='Polygon' and u.area>8: _ter.append(u);AR.append(dict(k='travert',g=u,n='白石池',pri=99));_m9['white terraces']+=1;_m9['terrace m2']+=round(u.area);_o.append({**t,'边':ring(u.exterior.coords)})
    else:
        if P.intersects(_no(P,.15)): _m9['spring pool left out']+=1;_why7=_no(P,.15);_w9=[n_ for n_,t_ in(('pave',_rd),('dv',_dv),('house',_bt),('door',_dr),('road',_rt),('line',_ln)) if len(t_.query(P,'intersects'))];_m9['why '+','.join(_w9)]+=1;continue
        q=P.centroid;PT.append(('springpool',round(q.x,2),round(q.y,2),0,round(math.dist(t['边'][0],(q.x,q.y)),2)));_o.append(t);_m9['spring pools']+=1
_tt=STRtree(_ter);_pp=[]
for x,y,r in sorted(json.load(open('/tmp/h/plan_雾泉乡_白石池.json'))['池'],key=lambda q:q[1]):
    q=Point(x,y)
    if any(_ter[i].buffer(.05).contains(q.buffer(r*.8)) for i in _tt.query(q)): PT.append(('springpool',x,y,0,r));_pp.append([x,y,r]);_m9['bank pools']+=1
    else: _m9['bank pool left out']+=1
json.dump({'说明':'每个白石小池的中间和半径，世界坐标，米。压到路和小径的已经拿掉','池':_pp},open('/tmp/h/plan_雾泉乡_白石池_放好.json','w'),ensure_ascii=False)
_gone|={tuple(_hd[i][:3]) for u in _ter for i in _ht.query(u,'intersects') if _hd[i][0] not in('lamp','springpool')};_m9['cleared from the pools']=dict(Counter(k[0] for k in _gone));PT[:]=[p for p in PT if tuple(p[:3]) not in _gone];_P7[c]['街上的造型']=_o
for c in _P7: json.dump(_P7[c],open(f'/tmp/h/plan_{c}_放好.json','w'),ensure_ascii=False,indent=0)
print('347',dict(_m9))
