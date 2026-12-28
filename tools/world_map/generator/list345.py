# 枫林城, second part (palace, bell tower, fourteen drying frames of the dyers), and 白鹤城, a door high in the gable; both approved by the user (2026-12-28 12:27: 都可以)
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_m7=Counter();_I5=json.load(open('/tmp/h/places345.json'));_D=json.load(open('/tmp/h/plan_枫林城.json'));_E=json.load(open('/tmp/h/plan_白鹤城.json'))
def _loc(b,j=0):
    x,y,w,d,a=b['parts'][j][:5];return x,y,w,d,lambda u,v:(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a))
def _deco(b,P,n,top,c): b.setdefault('deco',[]).append(['p',r2(P),n,top,c])
b=BL[151];x,y,w,d,R=_loc(b);b['parts'][0]=(*b['parts'][0][:5],'flat','#d8cdb8');b['plain']=1;b['tall']=30;_u=[0,.17,.36,.64,.83,1]
for i,h in enumerate((13.5,20,30,20,13.5)): u0,u1=(_u[i]-.5)*w,(_u[i+1]-.5)*w;_deco(b,[R(u0+.15,-d/2+(3-abs(i-2))*0),R(u1-.15,-d/2),R(u1-.15,d/2+1.2),R(u0+.15,d/2+1.2)],'并排的山墙屋顶',.5+h/60,['#7383a2','#66789a','#5f7194','#66789a','#7383a2'][i]);_m7['palace ridges']+=1
for i in(152,153,154,155,156,158,159): BL[i]['parts']=[(*q[:6],'#5f7194',*q[7:]) for q in BL[i]['parts']]
b=BL[157];x,y,w,d,R=_loc(b);b['parts'][0]=(*b['parts'][0][:5],'flat','#cfc3b2');b['plain']=1;b['tall']=47
_deco(b,[(x+math.cos((e+.5)*.7854)*6.7,y+math.sin((e+.5)*.7854)*6.7) for e in range(8)],'八面的尖瓦顶',1.2,'#66789a')
_n=json.load(open('/tmp/h/plan_枫林城_放好.json'));_n['街上的造型']=[t for t in _n['街上的造型'] if t['名字']!='晾布的高架']
for t in _D['街上的造型']:
    if t['名字']!='晾布的高架': continue
    b=BL[t['旧编号']];P=Polygon(ring(t['边']));o=b['g'].distance(P);_deco(b,ring(t['边']),'晾布的高架',.9,t['颜色']);_n['街上的造型'].append(t);_m7['frames']+=1
    if o>.1: print('  frame off its house',t['旧编号'],round(o,1))
_D={**_D,'加东西':_n['加东西'],'街上的造型':_n['街上的造型']};json.dump(_D,open('/tmp/h/plan_枫林城_放好.json','w'),ensure_ascii=False,indent=0)
PT[:]=[p for p in PT if not(p[0]=='pagoda' and math.dist(p[1:3],(24274,7006))<2 or p[0]=='keep' and math.dist(p[1:3],(25580,11798))<2)]          # the old drawings of the pagoda and of the keep
_G=['错缝石板',1.4,.8,['#d6d5d0','#cfccc6','#dedcd7'],'#aeaba5'];streets(W,_E,{r['名字']:_G for r in _E['改路']},n=_m7)
roofs(BL,[i for i in _I5['白鹤城'] if BL[i]['k']=='machiya'],_E['配色']['屋顶'],skip={7747},n=_m7)
for i in _I5['白鹤城']:
    if BL[i]['k']=='temple' and i not in(205,209,210,211,212): BL[i]['parts']=[(*q[:6],tone(i,_E['配色']['屋顶']),*q[7:]) if q[5] in('hip','gable') else q for q in BL[i]['parts']]
def _disc(x,y,r): return [(x+math.cos(e*.3927)*r,y+math.sin(e*.3927)*r) for e in range(16)]
def _long(b,x,y,L,B,a,top,c): _deco(b,[(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)) for u,v in((-L/2,-B/2),(L/2,-B/2),(L/2,B/2),(-L/2,B/2))],'两头扬起的长屋顶',top,c)
b=BL[205];x,y,w,d,R=_loc(b);b['parts'][0]=(*b['parts'][0][:5],'hip','#5a678a');b['plain']=1;b['tall']=80;_deco(b,_disc(x,y,6.4),'白塔的落脚台',1.0,'#d6d5d0');_deco(b,_disc(x,y,5),'白塔的落脚台',1.2,'#fbfaf6');_long(b,x,y,15,5.6,.36,1.5,'#4f5c80')
for i,z,a in((209,27,1.2),(210,36,-.5),(211,31,.75),(212,43,2.4)):
    b=BL[i];x,y,w,d,R=_loc(b);b['parts'][0]=(*b['parts'][0][:5],'flat','#cfccc6');b['plain']=1;b['tall']=z;_deco(b,_disc(x,y,3.7),'白塔的落脚台',.9,'#fbfaf6');_long(b,x,y,8.6,3.4,a,1.2,'#5a678a');_m7['thin towers']+=1
b=BL[216];b['parts'][0]=(*b['parts'][0][:5],'gable','#4f5c80')
_O=[o for o in W['surf']['own'] if o[0]=='城前大街'][-1];_mo=unary_union(_O[2])                                     # the mouth of 弓坊 belongs to the big street: no patch of asphalt between two pavings
for g in W['surf']['m'][4]:
    if g.intersects(_mo):
        q=g.difference(unary_union([p for o in W['surf']['own'] for p in o[2] if p.distance(_mo)<40]).buffer(.03))
        for u in getattr(q,'geoms',[q]):
            if 20<u.area<60 and u.boundary.intersection(_mo.buffer(.1)).length>.4*u.length: _O[2].append(u.buffer(.03));_m7['mouth paved']+=1
json.dump(_E,open('/tmp/h/plan_白鹤城_放好.json','w'),ensure_ascii=False,indent=0);print('345',dict(_m7))
