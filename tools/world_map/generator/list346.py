# 樱花小镇, round copper roofs for the petals to slide off, 250 cherry trees, pale stone on 花见大道; 灯河港, lamp windows of one colour per slope, slate roofs, the clock tower of the old customs house; both approved by the user (2026-12-28 12:53: 可以)
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_m8=Counter();_I6=json.load(open('/tmp/h/places346.json'));_D=json.load(open('/tmp/h/plan_樱花小镇.json'));_E=json.load(open('/tmp/h/plan_灯河港.json'))
streets(W,_D,{'花见大道':['错缝石板',1.2,.6,['#d9d3cc','#cfc9c2','#e2ddd6'],'#aaa49c']},n=_m8)
_c=_D['配色']['屋顶'];_big={2264,37,38,39,2225,2226}
for i in _I6['樱花小镇']:
    b=BL[i]
    if b['k'] in('shed','canopy','pdeck','footbridge') or i in(4870,31): continue
    c='#cfa58c' if (i*7919)%13==0 and i not in _big else None
    b['parts']=[(*q[:6],c or tone(i,_c),*q[7:]) if q[5] in('gable','hip') else q for q in b['parts']];_m8['copper roofs']+=1
for i in _big:                                           # the big round roofs: long smooth bands, the hot steam of 花汤 leaves by small lights on the ridge
    b=BL[i];b['plain']=1;p=max(b['parts'],key=lambda q:q[2]*q[3])
    for p in sorted(b['parts'],key=lambda q:q[2]*q[3]):
        if p[5] not in('gable','hip'): continue
        x,y,w,d,a=p[:5];b.setdefault('deco',[]).append(['p',r2([(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)) for u,v in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]),'圆滑的铜顶，带小气窗' if i==2264 else '圆滑的铜顶',.6,'#a3c9bd']);_m8['big round roofs']+=1
_B=box(20900,12200,22400,13500);_bl=STRtree([b['g'] for b in BL]);_dr=STRtree([Point(b['door'][:2]) for b in BL if b.get('door')]);_dv=STRtree([a['g'] for a in AR if (a['k'][:2]=='dv' or a['k'] in('parking','bay','water','tact','lbay','kbay')) and a['g'].intersects(_B)]);_rl=[r for r in RD if not r.get('gone') and r['c'] in('hw','main','street','lane','alley','ramp') and r['l'].intersects(_B)];_rt=STRtree([r['l'] for r in _rl]);_hd=[p for p in PT if p[0] not in LOOSE and _B.contains(Point(p[1],p[2]))];_ht=STRtree([Point(p[1],p[2]) for p in _hd]);_new=[]
def _bad(g):
    d=lambda t,m:len(t.query(g,'dwithin',distance=m))>0
    return d(_bl,.9) or d(_dr,1.5) or d(_dv,.3) or d(_ht,1.1) or any(_rl[i]['l'].distance(g)<_rl[i]['w']/2+.35 for i in _rt.query(g,'dwithin',distance=9)) or any(q.distance(g)<3 for q in _new)
for t in _D['加东西']:
    g=None
    for s in range(0,15):
        for e in range(16 if s else 1):
            q=Point(t['x']+math.cos(e*.3927)*s*.25,t['y']+math.sin(e*.3927)*s*.25)
            if not _bad(q): g=q;break
        if g: break
    if not g: _m8['tree left out']+=1;t['拿掉']=1;continue
    if s: _m8['tree moved']+=1
    t['x'],t['y']=round(g.x,2),round(g.y,2);_new.append(g);PT.append(('sakura',t['x'],t['y'],0,round(t['大小']*(.92+.02*((t['x']*7)%9)),2)));_m8['sakura']+=1
_D['加东西']=[t for t in _D['加东西'] if not t.get('拿掉')];json.dump(_D,open('/tmp/h/plan_樱花小镇_放好.json','w'),ensure_ascii=False,indent=0)
for i in _I6['灯河港']:
    b=BL[i]
    if b['k'] in('shed','canopy','pdeck') or i in(7556,200): continue
    b['parts']=[(*q[:6],tone(i,_E['配色']['屋顶']),*q[7:]) if q[5] in('gable','hip') else q for q in b['parts']];_m8['slate roofs']+=1
b=BL[199];b['h']=2;b['plain']=1;b=BL[200];x,y,w,d,a=b['parts'][0][:5];b['parts'][0]=(x,y,w,d,a,'flat','#bb6e5e');b['plain']=1;b['tall']=40;b['use']='旧海关钟楼';b['n']=b['n'] or None
_q=lambda h:r2([(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)) for u,v in((-h,-h),(h,-h),(h,h),(-h,h))])
b.setdefault('deco',[]).extend([['p',_q(4.5),'钟楼的红砖墙头',1.2,'#bb6e5e'],['p',_q(3.9),'钟楼的浅石平台',1.2,'#e6ddcf']]);b['deco'].append(['p',r2([(x+math.cos((e+.5)*.7854+a)*3.3,y+math.sin((e+.5)*.7854+a)*3.3) for e in range(8)]),'八面的尖瓦顶',1.2,'#6fa596'])
json.dump(_E,open('/tmp/h/plan_灯河港_放好.json','w'),ensure_ascii=False,indent=0);print('346',dict(_m8))
