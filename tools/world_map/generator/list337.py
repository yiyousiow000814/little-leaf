# 热带岛屿, houses that are never shut, approved by the user (2026-12-28 10:34): trodden sand instead of paving, big trees at the road, a wide rain tree with the neighbours' tables, roofs of silver-grey shingles
import sys;sys.path.insert(0,'/tmp/h');from three336 import *
_n7=Counter();_D7=json.load(open('/tmp/h/plan_热带岛屿.json'));_B7=box(5900,14300,7700,15700);S=W['surf']
_SAND=['细沙',0,0,['#dcc398','#d2b688','#e4cda6'],'#c6a978']
for r in _D7['改路']:
    L=[q for q in RD if q.get('n')==r['名字'] and not q.get('gone')];assert L,r
    for q in L: q['pave']=r['路面']
    a,g=own(W,r['名字'],L,_SAND);_n7['sand m2']+=a
    if r['名字']=='椰风路':                              # no painted line on sand
        k=len(S['mk']);S['mk'][:]=[m for m in S['mk'] if not(m[0] in('m','h') and m[1].intersection(g).length>.6*m[1].length)];_n7['lines wiped']+=k-len(S['mk'])
for i in IDS['热带岛屿']:
    b=BL[i];o=[]
    for q in b['parts']:
        if q[5] in('thatch','gable','hip') and (not b.get('n') or i in(117,118,119,120,3633,9753,9788,2306)): o.append((*q[:5],'hip' if q[5]=='thatch' else q[5],tone(i,_D7['配色']['屋顶']),*q[7:]));_n7['shingles']+=1
        else: o.append(q)
    b['parts']=o;b['plain']=1;q=b['parts'][0]
    if q[5]=='hip' and q[2]*q[3]>(95 if i!=119 else 0) and ((i*31)%3 or i==119):       # a second small roof lets the heat out
        g=affinity.rotate(box(q[0]-q[2]*.29,q[1]-q[3]*.29,q[0]+q[2]*.29,q[1]+q[3]*.29),q[4],origin=(q[0],q[1]),use_radians=True);b.setdefault('deco',[]).append(['p',r2(g.exterior.coords[:4]),'透气的上层屋顶',6,q[6]]);_n7['second roof']+=1
_z=(6788,15220);k=len(PT);PT[:]=[p for p in PT if not(p[0] in('round','palm','bush','orange_t') and math.dist(p[1:3],_z)<13)];_n7['trees taken for the rain tree']=k-len(PT)
for a in _D7['街上的造型']: a['边']=ring(a['边'])
_tb=[t for t in _D7['街上的造型'] if '桌子' in t['名字']];_tz=unary_union([Polygon(t['边']).buffer(.7) for t in _tb]);k=len(PT);PT[:]=[p for p in PT if not _tz.contains(Point(p[1],p[2])) or p[0] in('dropk','tactile')];_n7['cleared for the tables']=k-len(PT)
_N=Near(W,_B7);_bt=STRtree([b['g'] for b in BL])
for t in _D7['加东西']:
    r=.3;q=_N.place(Point(t['x'],t['y']),far=3.5,r=r,house=1.6,mine=3.2)
    if not q: _n7['tree left out']+=1;t['拿掉']=1;continue
    if math.hypot(*q)>0: _n7['tree moved']+=1
    t['x'],t['y']=round(t['x']+q[0],2),round(t['y']+q[1],2);PT.append((t['种类'],t['x'],t['y'],0,round(t['大小']*(.92+.02*((t['x']*7)%9)),2) if t['种类']=='round' else .85));_n7[t.get('备注','')]+=1
_D7['加东西']=[t for t in _D7['加东西'] if not t.get('拿掉')]
PT.append(('raintree',*_z,0,1))
for t in _D7['街上的造型']:
    P=Polygon(t['边'])
    if '树干' in t['名字']: continue
    if '桌子' not in t['名字']:
        q=_N.place(P,far=3,house=.7,door=1.0,line=.1,pts=.6,mine=.4)
        if not q: _n7['left out '+t['名字']]+=1;t['拿掉']=1;continue
        if math.hypot(*q)>0: _n7['rack moved']+=1
        P=affinity.translate(P,*q);t['边']=ring(list(P.exterior.coords))
    BL[int(_bt.nearest(P.centroid))].setdefault('deco',[]).append(['p',t['边'],t['名字'],t['顶'],'#a9814f']);_n7[t['名字']]+=1
_D7['街上的造型']=[t for t in _D7['街上的造型'] if not t.get('拿掉')]
json.dump(_D7,open('/tmp/h/plan_热带岛屿_放好.json','w'),ensure_ascii=False,indent=0);print('337',dict(_n7))
