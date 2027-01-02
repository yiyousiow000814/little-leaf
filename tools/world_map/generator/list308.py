# 308: the map follows the shop designs. 24 sample shops (roof, height, door, what is seen from the air), then the same faults in every region:
# tall shop houses of 星川 with tiled roofs, painted straw in the tropics, roofs without snow in the snow village, coloured awnings where the region has none
import json as _js,random as _rn
_R=_rn.Random(308);_S=_js.load(open('/tmp/h/shops308.json'));_ds=_S['店'];_N,_q=_js.load(open('/tmp/h/place308.json'));_pl=[_N[k] if k>=0 else None for k in _q]
assert len(_pl)==len(BL)
def _rf(i,roof=None,col=None,n=None):
    BL[i]['parts']=[(*p[:5],roof or p[5],col or p[6]) if n is None or j==n else p for j,p in enumerate(BL[i]['parts'])]
_main=lambda b:max(b['parts'],key=lambda p:p[2]*p[3])
_gone=set();_new=[];_T308=STRtree([Point(p[1:3]) for p in PT]);_done={}
_KEY={12108:'grocery',2324:'grill',2488:'button',17453:'flower',18283:'wear',4669:'lamp',17366:'spice',12:'bread',6699:'loom',7750:'cake',7559:'blow',5415:'kettle',2374:'train',3149:'net',17371:'egg',4873:'paper',8643:'stew',7992:'straw',150:'mend',11062:'wheat'}
_J={int(k):v for k,v in _S['位置'].items()}
for d in _ds:
    i=d['房子id'];b=BL[i];b['plain']=1;m=_J[i]['地图位置'];o=m['门面正中'];r=m['往右一米'];b['design']=dict(店=d['店'],**d['设计'],门宽=d['门']['宽'],门离正中往右=d['门']['离门面正中往右'])
    if i==150: continue
    a=math.atan2(r[1],r[0])
    if i in _KEY: _new.append(('sr_'+_KEY[i],round(o[0],2),round(o[1],2),round(a,3),1))
    for j in _T308.query(b['g'].buffer(4.5),predicate='intersects'):
        p=PT[int(j)];q=b['g'].distance(Point(p[1:3]));u=(p[1]-o[0])*r[0]+(p[2]-o[1])*r[1];v=(p[1]-o[0])*-r[1]+(p[2]-o[1])*r[0]      # v = metres out to the street
        W2=_J[i]['W']/2
        if p[0] in('awning','awning_b','awning_g','gdoor') and q<.5 or p[0] in('awl_3','awl_6') and b['g'].contains(Point(p[1:3])) or p[0]=='dropk' and i in(3149,7992,4544,7559) and abs(u)<W2 and 0<v<3 or i==4669 and p[0]=='crate' or i==8643 and p[0] in('table','fire') and v<5 or i==2374 and p[0] in('roofsun',) or i==18283 and p[0]=='st_cloth': _gone.add(int(j))
_rf(12108,'thatch','#b99a63');_rf(2324,'cone','#6d5238');_rf(2488,'thatch','#c7b48c',0);_rf(2488,'gable','#cfcabe',1);_rf(17366,col='#dcbd8c');_rf(12,col='#f7fafc');_rf(2374,col='#1f463a');_rf(8643,col='#7f8f4f')
for i in(17448,17453,17454): BL[i]['dr']=(BL[i]['dr'][0],3)
BL[6699]['door']=(24606.96,6536.82)
# 补物屋: no little tower, a crown instead of a cone; its door looks at the footpath that comes in from the south-west
_b=BL[150];_b['parts']=[(*_b['parts'][0][:5],'cone','#5f9355')];_x,_y=_b['parts'][0][:2];_b['g']=Point(_x,_y).buffer(5.5,8);_a=math.atan2(3.3,-4.1);_d=(math.cos(_a),math.sin(_a))
_b['door']=(round(_x+_d[0]*5.5,2),round(_y+_d[1]*5.5,2));_b['dr']=(_a,1);_new.append(('sr_mend',*(round(v,2) for v in _b['door']),round(_a-math.pi/2,3),1))
for j,p in enumerate(PT):
    if p[0]=='ladder' and math.hypot(p[1]-_x,p[2]-_y)<12: _gone.add(j)
print('150 door',_b['door'],round(math.degrees(_a)))
_smp=set(_J)
# --- 星川: the high houses are flat; what lies on them is told by the colour. Neighbours differ
_TOP=['#e9ecee','#b9c2c9','#7f8a94','#bfe0ea','#8fb07a'];_wt=[30,24,16,14,16];_cen=[_main(b)[:2] for b in BL];_n=collections.Counter() if 'collections' in globals() else {}
from collections import Counter as _C;_n=_C();_city=[i for i,b in enumerate(BL) if _pl[i]=='星川' and i not in _smp and b['k'] in('tower_b','shop_b')]
_ct=STRtree([Point(_cen[i]) for i in _city]);_got={};_glass=[]
for q,i in enumerate(_city):
    b=BL[i];mp=_main(b)
    if mp[5] in('gable','hip'): _n['tiled to flat']+=1
    elif mp[5]!='flat': continue
    if b['h']<3 and b['k']=='shop_b' and mp[5]=='flat' and _R.random()<.5: continue       # some small old houses stay as they are
    near={_got.get(int(j)) for j in _ct.query(Point(_cen[i]).buffer(24),predicate='intersects')};L=[(c,w) for c,w in zip(_TOP,_wt) if c not in near] or list(zip(_TOP,_wt))
    if min(mp[2],mp[3])<6.5: L=[(c,w) for c,w in L if c!=_TOP[3]] or [(_TOP[1],1)]
    c=_R.choices([x for x,_ in L],[w for _,w in L])[0];_got[q]=c;_rf(i,'flat',c);_n[c]+=1
    if c==_TOP[3]: _glass.append(i)
_gear={'roofgear','roofsun','roofgarden','watertank','solarrow'}
for i in _glass:
    for j in _T308.query(BL[i]['g'],predicate='contains'):
        if PT[int(j)][0] in _gear: _gone.add(int(j));_n['gear off glass']+=1
for i in _city:
    if _main(BL[i])[6]==_TOP[4]:
        for j in _T308.query(BL[i]['g'],predicate='contains'):
            if PT[int(j)][0] in('roofgear','roofgarden','roofsun'): _gone.add(int(j));_n['gear off gardens']+=1
print('星川',dict(_n))
# --- tropics: straw is straw
_ST=['#c9a766','#b99a63','#d2ac62','#a98b52','#c7b48c','#b08f58','#9c8256','#d9b56e'];_n=_C();_tr=[i for i,b in enumerate(BL) if i not in _smp and (_main(b)[5]=='thatch' or b['k']=='hut' and _pl[i] in('热带岛屿','贝壳岛','椰影岛') and _main(b)[5] in('hip','gable'))]
_tt=STRtree([Point(_cen[i]) for i in _tr]);_got={}
_warm=lambda c:(lambda r,g,b:r>g>b and r-b>50 and r-g<60)(*[int(c[k:k+2],16) for k in(1,3,5)])
for q,i in enumerate(_tr):
    b=BL[i];mp=_main(b)
    if mp[5]=='thatch' and _pl[i] not in('热带岛屿','贝壳岛','椰影岛') and _warm(mp[6]): _n['kept']+=1;continue
    near={_got.get(int(j)) for j in _tt.query(Point(_cen[i]).buffer(26),predicate='intersects')};c=_R.choice([c for c in _ST if c not in near] or _ST);_got[q]=c
    b['parts']=[(*p[:5],'thatch' if p[5] in('hip','gable','thatch') else p[5],c) for p in b['parts']];_n[mp[5]]+=1
for i,b in enumerate(BL):      # round huts there wear straw too
    if i not in _smp and b['k']=='hut' and _main(b)[5] in('cone','round') and _pl[i] in('热带岛屿','贝壳岛','椰影岛'): _rf(i,None,_R.choice(_ST[:6]));_n['round']+=1
print('straw',dict(_n))
# --- snow lies on every roof of the snow village
_SN=['#f7f9fa','#dfe8ee','#f1f5f7','#e6edf1'];_n=_C()
for i,b in enumerate(BL):
    if _pl[i]!='雪山村庄' or i in _smp or b['k']=='pdeck': continue
    P=[]
    for p in b['parts']:
        if p[5] in('gable','hip','cone') and p[6] not in(*_SN,'#ecdfd6'): p=(*p[:6],_SN[(i+len(P))%4]);_n[b['k']]+=1
        elif p[5]=='flat' and b['k'] in('canopy','shed','public') and p[6]!='#eef3f6': p=(*p[:6],'#eef3f6');_n['flat']+=1
        elif p[6]=='#ecdfd6': p=(*p[:6],'#e6edf1');_n['pink']+=1
        P.append(p)
    b['parts']=P
print('snow',dict(_n))
# --- 极光湾 lies on green meadows by the sea: wood, slate and moss instead of white
_AU=['#6b5a4a','#5f7a68','#8a5a48','#5b6f7d','#8f8a80','#7a5b42'];_n=_C();_g=[i for i in range(len(BL)) if _pl[i]=='极光湾' and BL[i]['parts'][0][6] in(*_SN,'#ecdfd6')];_gt=STRtree([Point(_cen[i]) for i in _g]);_got={}
for q,i in enumerate(_g):
    near={_got.get(int(j)) for j in _gt.query(Point(_cen[i]).buffer(28),predicate='intersects')};c=_R.choice([c for c in _AU if c not in near] or _AU);_got[q]=c;_rf(i,None,c);_n[c]+=1
print('极光湾',dict(_n))
# --- tree houses: leaves, bark and moss, no violet
_EL=['#6f8f5a','#5f8a6a','#7f9d5a','#8a8a56','#577d58','#94874f']
for k,i in enumerate([i for i,b in enumerate(BL) if b['k']=='tree_house' and i!=150]): BL[i]['parts']=[(*p[:6],_EL[(k+j*2)%6]) for j,p in enumerate(BL[i]['parts'])]
# --- 鹿鸣原: grass grows on some of the low houses
_g=[i for i,b in enumerate(BL) if _pl[i]=='鹿鸣原' and b['k']=='machiya' and b['h']==1 and _main(b)[5]=='gable' and i not in _smp];_gt=STRtree([Point(_cen[i]) for i in _g]);_got=set()
for q,i in enumerate(_g):
    if any(int(j) in _got for j in _gt.query(Point(_cen[i]).buffer(9.5),predicate='intersects')) or _R.random()<.35: continue
    _got.add(q);_rf(i,None,['#8fa35f','#9aad66','#869a58'][q%3])
print('turf',len(_got),'of',len(_g))
# --- desert has no pitched roofs, the old stone town no flat ones; the four-storey old block of 小叶镇 is no cottage
for i in(13512,13513,16614): _rf(i,'flat','#d8bd8a')
_rf(13506,'gable','#8f8a80');_rf(429,'flat','#a497a6');_p=_main(BL[429]);_c,_s=math.cos(_p[4]),math.sin(_p[4])
for k,u,v,t in(('roofgear',7,-6,0),('watertank',-9,7,0),('roofgarden',-7,-5,0),('roofsun',6,5,0)): _new.append((k,round(_p[0]+u*_c-v*_s,2),round(_p[1]+u*_s+v*_c,2),round(_p[4],3),1))
# --- 枫林城: a deep town house has a small court in its middle
_g=[i for i,b in enumerate(BL) if _pl[i]=='枫林城' and b['k']=='machiya' and len(b['parts'])==1 and b['h']<=2 and _main(b)[5]=='gable' and max(_main(b)[2:4])>=13.5 and 6.4<=min(_main(b)[2:4])<=9.5 and i not in _smp];_k=0;_gt=STRtree([Point(_cen[i]) for i in _g]);_got=set()
for q,i in enumerate(_g):
    if len([j for j in _T308.query(BL[i]['g'],predicate='contains')]) or any(int(j) in _got for j in _gt.query(Point(_cen[i]).buffer(18),predicate='intersects')): continue
    p=_main(BL[i]);t=p[4]+(math.pi/2 if p[2]>=p[3] else 0);w=min(p[2:4]);_got.add(q);BL[i]['plain']=1;BL[i]['court']=1;s=round(min(1.25,(w-1.1)/5.6),2);_new.append((('sr_court','sr_courtr')[q%2],round(p[0],2),round(p[1],2),round(t,3),s))
print('courts',len(_got),'of',len(_g))
# --- no coloured awnings in 白鹤城, none at all in the snow and among the elves
_bt=STRtree([b['g'] for b in BL]);_n=_C()
for j,p in enumerate(PT):
    if j in _gone or not p[0].startswith('aw'): continue
    if not p[0].startswith(('awl_','aws_','awning')): continue
    w=_pl[int(_bt.nearest(Point(p[1:3])))]
    if w=='白鹤城':
        _n['white']+=1
        if p[0].startswith('awning'): PT[j]=('awl_8',*p[1:])
        else: PT[j]=(p[0][:4]+('7' if j%5<2 else '8'),*p[1:])
    elif w in('雪山村庄','雪笠村','精灵森林'): _gone.add(j);_n['off']+=1
print('awnings',dict(_n),'taken out',len(_gone))
# --- machines on flat roofs stand wholly on the roof, clear of each other
from shapely.geometry import box as _bx;from shapely import affinity as _af;_n=_C();_SZ={'roofgear':(3.7,1.6),'watertank':(1.9,1.9),'roofgarden':(3.6,2.3),'roofsun':(3.2,2.2),'solarrow':(8.4,2.2),'helipad':(6.2,6.2)}
for i,b in enumerate(BL):
    if _main(b)[5]!='flat' or b.get('plain') or b['k'] in('ware','factory','canopy','market','pdeck'): continue
    J_=[int(j) for j in _T308.query(b['g'],predicate='contains') if PT[int(j)][0] in _SZ and int(j) not in _gone]
    if not J_: continue
    J_.sort(key=lambda j:-_SZ[PT[j][0]][0]);U=[];inn=b['g'].buffer(-.75,join_style=2);m=_main(b);c,s=math.cos(m[4]),math.sin(m[4])
    for j in J_:
        p=PT[j];w,d=_SZ[p[0]];mk=lambda x,y,a,k:_af.translate(_af.rotate(_bx(-w*k,-d*k,w*k,d*k),a,origin=(0,0),use_radians=True),x,y);ok=lambda q:inn.contains(q) and all(q.distance(u)>.25 for u in U)
        q=mk(p[1],p[2],p[3],p[4])
        if ok(q): U.append(q);continue
        hit=None
        for k in((p[4],) if p[0]=='helipad' else (p[4],p[4]*.8)):
            for a in(p[3],m[4],m[4]+math.pi/2):
                for t in sorted(((u*m[2]/10,v*m[3]/10) for u in range(-4,5) for v in range(-4,5)),key=lambda t:math.hypot(m[0]+t[0]*c-t[1]*s-p[1],m[1]+t[0]*s+t[1]*c-p[2])):
                    x,y=m[0]+t[0]*c-t[1]*s,m[1]+t[0]*s+t[1]*c
                    if ok(mk(x,y,a,k)): hit=(p[0],round(x,2),round(y,2),round(a,3),round(k,2));break
                if hit: break
            if hit: break
        if hit: PT[j]=hit;U.append(mk(*hit[1:]));_n['moved']+=1
        else: _gone.add(j);_n['no room']+=1
print('roof machines',dict(_n))
PT[:]=[p for j,p in enumerate(PT) if j not in _gone]+_new
_js.dump([[round(BL[i]['parts'][0][0],1),round(BL[i]['parts'][0][1],1)] for i in(3149,7992,7559)],open('/tmp/bt/garage308.json','w'))
