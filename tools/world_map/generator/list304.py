# homes without a bay (user, 2026-12-27: "把83户解决了"): a car park in the hillside behind 上环 for 云端城市, own places for the others where the yard has room
import math,json,re
from shapely.geometry import LineString,Point,Polygon,box
from shapely.ops import unary_union
# 1. 云端城市: way in between the houses 99 and 101 (their two bays give way), the ramp behind the row, the hall under the slope
_h=math.radians(189);_n=(math.cos(_h),math.sin(_h));_t=(-_n[1],_n[0]);_p=(13945.6,3044.0);_pt=lambda u,v:(_p[0]+_t[0]*u+_n[0]*v,_p[1]+_t[1]*u+_n[1]*v)
_g0=21;_c=_pt(0,_g0+12.5);_R=lambda a,b,c,d:Polygon([_pt(a,b),_pt(c,b),_pt(c,d),_pt(a,d)])
_car=unary_union([u for v in S['m'].values() for u in v if u.distance(Point(_p))<40]);_ob=unary_union([b['g'].buffer(.5) for b in BL if b['g'].distance(Point(_c))<60])
_dv=_R(-2.9,-3,2.9,_g0+.3).difference(_car).difference(_ob);_dv=max(getattr(_dv,'geoms',[_dv]),key=lambda q:q.area);_sq=_R(-5.5,_g0,5.5,_g0+25)
_all=unary_union([_dv,_sq]);_gone=[a for a in AR if a['k'][:2]=='dv' and a['g'].intersection(_dv).area>1];print('bays giving way',len(_gone),[round(a['g'].area) for a in _gone],'hall over a house',_sq.intersection(_ob).area)
AR[:]=[a for a in AR if not any(a is q for q in _gone)]
AR.append(dict(k='parking',g=_dv,pri=1.7));AR.append(dict(k='court',g=_sq,pri=1.69))
_nm='云端城市地下停车场';_hl=_pt(0,_g0+25+18)
W['marks'].append(dict(t='pug',n=_nm,x=round(_c[0],2),y=round(_c[1],2),a=round(math.atan2(_t[1],_t[0]),4),f=1 if _t[0]*_n[1]-_t[1]*_n[0]>0 else -1,w=11,d=25,lev=2,st='snow',sd=int(_c[0]*7+_c[1])%997,r=26,cap=80,hx=round(_hl[0],1),hy=round(_hl[1],1)))
W['labels'].append(dict(t='地下停车场 80 位',x=round(_c[0]),y=round(_c[1]),c='bay'))
_z=_all.buffer(1.2);PT[:]=[t for t in PT if not(abs(t[1]-_c[0])<45 and abs(t[2]-_c[1])<45 and _z.contains(Point(t[1:3])) and t[0] not in('grate','lid'))]
for l in list(LN):
    if l['l'].distance(Point(_c))<40 and l['l'].intersects(_all) and l['k'] in('fence','hedge','lowwall','whitewall','picket','snowwall','wall'):
        e=[q for q in getattr(l['l'].difference(_all.buffer(.2)),'geoms',[l['l'].difference(_all.buffer(.2))]) if q.length>.6];l['l']=e[0] if e else LineString([(1,1),(1,1.01)]);LN.extend(dict(l,l=q) for q in e[1:])
_w=[g for g in S['w'] if g.distance(Point(_pt(0,1.2)))<.3];_d=_pt(0,1.5)
if _w: PT.append(('dropw',round(_d[0],2),round(_d[1],2),round(_h,3),1))
json.dump(dict(名=_nm,x=round(_c[0],1),y=round(_c[1],1),宽=11,深=25,层=2,形式='地下停车场',车位=80,大厅中心=[round(_hl[0],1),round(_hl[1],1)],给谁={}),open('/tmp/bt/newpark304.json','w'),ensure_ascii=False)
# 2. own places
_s=open('/tmp/h/list181.py').read().split('\n');_i=next(i for i,l in enumerate(_s) if l.startswith('HP='))
_s[_i]="CL=[dict(x=x,y=y,n=str((round(x),round(y)))) for x,y in json.load(open('/tmp/bt/need304.json'))];MADE=[];NOR=[];CK=('car_b','car_w','car_r','car_g','car_y')"
exec('\n'.join(_s).replace('/tmp/bt/made181.json','/tmp/bt/made304.json'))
