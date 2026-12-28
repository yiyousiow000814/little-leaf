# 枫林城, a paper window along the ridge, approved by the user (2026-12-28 12:03): maples on both banks of 枫川 and round the pond of 染秋庭, stone paving on eight streets, blue-grey tiles, eight piles of the old bridge
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_m5=Counter();_D=json.load(open('/tmp/h/plan_枫林城.json'));_F=['错缝石板',1.2,.6,['#cfc3b2','#c4b8a8','#d8cdbd'],'#9c9184']
streets(W,_D,{r['名字']:_F for r in _D['改路']},n=_m5)
_B=box(24100,5950,25650,7300);_sk={151,152,153,154,155,156,157}|{min((b for b in range(len(BL)) if BL[b]['g'].distance(Point(p['p'] if 'p' in p else (p['x'],p['y'])))<30),key=lambda b:BL[b]['g'].distance(Point(p['p'] if 'p' in p else (p['x'],p['y'])))) for p in W['pois'] if isinstance(p,dict) and p.get('n')=='慢梭织布坊'}
roofs(BL,[i for i,b in enumerate(BL) if b['k']=='machiya' and _B.contains(b['g'].centroid) and not b.get('deco')],_D['配色']['屋顶'],skip=_sk,n=_m5)
_bt=STRtree([b['g'] for b in BL])
for t in _D['街上的造型']: put(BL,Polygon(ring(t['边'])),t,t['颜色'],_bt);_m5[t['名字']]+=1
b=BL[10002];x,y,w,d,a=b['parts'][0][:5];R=lambda u,v:(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a))
b.setdefault('deco',[]).append(['p',r2([R(u*w/2,v*d/2) for u,v in((.25,-.7),(.8,-.7),(.8,-.3),(.6,-.3),(.6,-.12),(.25,-.12))]),'新补的瓦',.1,'#93a3bd'])
_N=Near(W,box(24450,5950,25250,7300))
for t in _D['加东西']:
    q=_N.place(Point(t['x'],t['y']),far=3.5,r=.35,house=1.1,mine=3.2)
    if not q: _m5['tree left out']+=1;t['拿掉']=1;continue
    if math.hypot(*q)>0: _m5['tree moved']+=1
    t['x'],t['y']=round(t['x']+q[0],2),round(t['y']+q[1],2);PT.append((t['种类'],t['x'],t['y'],0,round(t['大小']*(.92+.02*((t['x']*7)%9)),2)));_m5[t['种类']]+=1
_D['加东西']=[t for t in _D['加东西'] if not t.get('拿掉')];json.dump(_D,open('/tmp/h/plan_枫林城_放好.json','w'),ensure_ascii=False,indent=0);print('343',dict(_m5))
