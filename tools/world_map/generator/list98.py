# the camping ground of 小叶镇: grass with pitches, a fire ring, tables, a tap, a path that joins them
from shapely import affinity
_c98=min((a for a in AR if a['k']=='camp'),key=lambda a:a['g'].distance(Point(8170,6768)));_g98=_c98['g'];_c98['k']='clar_g' if False else 'glade'
_keep98=unary_union([b['g'].buffer(1.2) for b in BL if b['g'].distance(_g98)<3]+[r['l'].buffer(r['w']/2+.5) for r in RD if r['l'].distance(_g98)<3]+[Point(p[1:3]).buffer(3.6) for p in PT if p[0] in('cpada','round') and _g98.buffer(4).contains(Point(p[1:3]))])
_T98=[('tent_g',8186.2,6757.0,2.6),('tent_o',8191.6,6764.6,2.9),('tent',8190.8,6773.0,3.4),('tent_b',8184.5,6781.6,4.0),('tent_o',8176.5,6786.0,4.6),('tent_b',8150.5,6773.5,.1),('tent_g',8152.6,6782.4,-.5),('tent',8168.6,6749.6,1.4)]
_P98=[]
for k,x,y,a in _T98:
    if Point(x,y).buffer(2.6).distance(_keep98)<.2 or not _g98.contains(Point(x,y).buffer(2.6)): print('no room for',k,x,y);continue
    c=affinity.rotate(affinity.scale(Point(x,y).buffer(1),4.1,3.1),math.degrees(a),origin=(x,y)).intersection(_g98.buffer(-.4)).difference(_keep98);AR.append(dict(k='sandp',pri=1.3,g=max(getattr(c,'geoms',[c]),key=lambda q:q.area)));_P98.append((k,x,y,a,1))
f=(8182.2,6769.4)
AR.append(dict(k='sandp',pri=1.35,g=Point(f).buffer(4)));_P98.append(('fire',*f,0,1.1))
for j in range(5):
    t=j*1.2566+.35;_P98.append(('bench',round(f[0]+3*math.cos(t),2),round(f[1]+3*math.sin(t),2),round(t+1.5708,3),1))
_P98+= [('tableset',8186.8,6777.0,.4,1),('tableset',8162.2,6785.6,.9,1),('taps',8172.6,6773.6,.4,.8),('board',8172.8,6788.3,0,1),('bin',8175.2,6788.6,0,1),('lantern',8178.4,6775.4,0,1),('lantern',8186.8,6765.6,0,1),('lantern',8156.2,6780.0,0,1),('bikerack',8159.6,6788.4,.1,.8)]
_ok98=[p for p in _P98 if p[0] in('fire','bench') or not any(b['g'].buffer(.8).contains(Point(p[1:3])) for b in BL if b['g'].distance(_g98)<3)]
PT.extend(_ok98)
# the loop: from the drive at the south, round the fire, to the huts
_q98=[[(8167.2,6785.2),(8171.2,6784.6),(8177.0,6778.8),(8180.4,6772.8)],[(8180.6,6765.9),(8178.9,6763.4)],[(8167.0,6784.6),(8161.5,6780.2),(8156.6,6779.4),(8154.4,6776.2)],[(8161.5,6780.2),(8161.8,6772),(8160.8,6766.8)]]
for q in _q98: RD.append(dict(c='path',w=1.4,l=LineString(q),n=None,br=[],tn=[],ov=[],oa=[],un=[]))
_u98=unary_union([LineString(q).buffer(.7).buffer(1.2).buffer(-1.2) for q in _q98]).difference(unary_union([b['g'] for b in BL if b['g'].distance(_g98)<3]+[Point(f).buffer(3.6)]))
S['f'].extend(g for g in getattr(_u98,'geoms',[_u98]) if g.area>1)
print('camp',len(_ok98))
# the words stand where the herd stands; two empty meadows get their animals
_an98=[p for p in PT if p[0] in('cow','horse','sheep','camel')];_ta98=_T48([Point(p[1:3]) for p in _an98]);_m98=0
for l in W['labels']:
    if '奶牛' in l['t'] or '挤奶的牛' in l['t']:
        a=min((a for a in AR if a['k'] in('graze','pasture','longgrass')),key=lambda a:a['g'].distance(Point(l['x'],l['y'])));H=[_an98[int(i)] for i in _ta98.query(a['g'],predicate='contains')]
        if len(H)>3:
            b=min(H,key=lambda p:sum(math.dist(p[1:3],q[1:3]) for q in H));l['x'],l['y']=b[1],b[2]-5;_m98+=1
import random as _r98
for X,Y,k,n in((8329,8695,'sheep',7),(12447,5643,'horse',8)):
    a=min((a for a in AR if a['k'] in('graze','pasture')),key=lambda a:a['g'].distance(Point(X,Y)))['g'];c=a.representative_point();R=_r98.Random(X);m=[]
    for _ in range(400):
        if len(m)>=n: break
        q=(c.x+R.gauss(0,8 if k=='sheep' else 16),c.y+R.gauss(0,6 if k=='sheep' else 13))
        if a.buffer(-2.5).contains(Point(q)) and all(math.dist(q,o)>(2.2 if k=='sheep' else 4) for o in m): m.append(q)
    PT.extend((k,round(x,1),round(y,1),round(R.uniform(0,6.28),2),1) for x,y in m);print(k,len(m))
print('words at the herd',_m98)
# the boat yard is where the boats stand
_s98=min((b for b in BL if b['k']=='ware'),key=lambda b:b['g'].distance(Point(3476,10434)));_h98=min((b for b in BL if b.get('n')=='船坞'),key=lambda b:b['g'].distance(Point(3500,10504)))
_s98['n']='船坞';_s98['use']='修船的船坞';_h98['n']=None;_h98['use']='放船帆和绳子的仓库'
for p in W['pois']:
    if p['n']=='船坞': p['x'],p['y']=_s98['parts'][0][0],_s98['parts'][0][1];print('boat yard',round(p['x']),round(p['y']))
# the reed pond of 枫林城 lies beside the path and the lake, not under them
_r=min((a for a in AR if a['k']=='reedbed'),key=lambda a:a['g'].distance(Point(25340,7058)));_o=unary_union([a['g'] for a in AR if a['k'] in('water','pkwalk') and a['g'].distance(_r['g'])<2 and a['g'].area<900]+[r['l'].buffer(r['w']/2) for r in RD if r['l'].distance(_r['g'])<2])
g=_r['g'].difference(_o.buffer(2.2)).buffer(-3).buffer(3);_r['g']=max(getattr(g,'geoms',[g]),key=lambda q:q.area);print('reed pond',round(_r['g'].area))
PT[:]=[p for p in PT if not(p[0] in('reed','reeds','cattail','bulrush') and Point(p[1:3]).distance(Point(25343,7060))<26 and not _r['g'].contains(Point(p[1:3])))]
# the lookout over 雪笠村 gets a rail, seats and a telescope
_dk=min((a for a in AR if a['k']=='deck'),key=lambda a:a['g'].centroid.distance(Point(21690,6120)))['g'];_wy=unary_union([r['l'].buffer(r['w']/2+.3) for r in RD if r['l'].distance(_dk)<2]);d=LineString(_dk.buffer(-.35,join_style=2).exterior.coords).difference(_wy.buffer(.6))
LN.extend(dict(k='fence',l=u) for u in getattr(d,'geoms',[d]) if u.length>1)
_a=math.atan2(11.29,16.5);_f=lambda u,v:(round(21690+u*math.cos(_a)-v*math.sin(_a),2),round(6120+u*math.sin(_a)+v*math.cos(_a),2))
PT.extend([('telescope',*_f(-7,-4.6),round(_a-1.57,2),1.2),('telescope',*_f(4,-4.6),round(_a-1.57,2),1.2),('bench',*_f(-3.5,-1.6),round(_a,2),1),('bench',*_f(1,-1.6),round(_a,2),1),('bench',*_f(-7.6,2.2),round(_a+1.57,2),1),('board',*_f(6.6,3.6),round(_a,2),1),('lantern',*_f(-9,-5),0,1),('lantern',*_f(9,-5),0,1),('lantern',*_f(-9,5),0,1),('tableset',*_f(-2.5,2.6),round(_a,2),.8)])
