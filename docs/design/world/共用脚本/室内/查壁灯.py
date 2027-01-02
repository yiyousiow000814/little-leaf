# 墙上的现代壁灯和落地灯跟家具、门窗、墙上的东西碰不碰，只印比原来的灯多碰到的。python3 查壁灯.py codex夹
import sys,re,collections;sys.dont_write_bytecode=True
from 房间 import *
# 型号：(新半宽,新前面,新从,新到, 旧半宽,旧前面,旧从,旧到)
W={'墙·铁壁灯@雪':(.087,.199,.038,.275,.065,.205,-.01,.316),'墙·铁皮油灯@笠':(.093,.202,.178,.350,.065,.195,.04,.38),'墙·纸罩壁灯@雾':(.044,.116,.014,.386,.09,.17,.045,.35)}
S={'灯台@雪':(.168,.168,0,1.473,.12,.12,0,1.516)}
RR,miss=找房间(re.compile('^$x'),re.compile('.'));n=0;bad=[];C=collections.Counter()
def near(N,q,z0,z1,me=None):
    o=set()
    for i,(nm,p,h,d,z) in enumerate(N['F']):
        if i!=me and min(z1,z+h)-max(z0,z)>.01 and p.intersection(q).area>2e-4: o.add(('家具',nm,i))
    for i,(nm,p,a,b) in enumerate(N['wl']):
        if min(z1,b)-max(z0,a)>.01 and p.intersection(q).area>2e-4 and not (me is None and nm in('铁壁灯','铁皮油灯','纸罩壁灯')): o.add(('墙上',nm,i))
    for i,(nm,p,h,z) in enumerate(N['items']):
        if min(z1,z+h)-max(z0,z)>.01 and p.intersection(q).area>2e-4: o.add(('摆的',nm,i))
    for i,(k,c,d,w,a,b,_) in enumerate(N['op']):
        if min(z1,b)-max(z0,a)>.01 and LineString([(c[0]-d[0]*w,c[1]-d[1]*w),(c[0]+d[0]*w,c[1]+d[1]*w)]).buffer(.03,cap_style=2).intersection(q).area>2e-4: o.add((k,'',i))
    return o
for x in RR:
    x['ti']=-1;L=[f for f in x['rr'].get('墙上') or [] if f.get('型号') in W];fl=x['rr'].get('家具');fl=fl if fl is not None else [f for f in x['L'].get('家具',[]) if f.get('房间')==x['rr']['名']];T=[(i,f) for i,f in enumerate(fl) if f.get('型号') in S]
    if not L and not T or isinstance(x['o'].get('热气井'),dict) and '宽' not in x['o']['热气井']: continue
    N=norm(x)
    for f in L:
        w=W[f['型号']];n+=1;a=f['朝']+90;z=f['底'];P=[near(N,quad(*f['中'],a,-k[0],-k[1],k[0],-.004),z+k[2],z+k[3]) for k in(w[:4],w[4:])]
        if P[0]-P[1]: bad.append((x['pl'],x['no'],x['rr']['名'],f['型号'],P[0]-P[1]))
    for i,f in T:
        if len(N['F'])<=i: continue
        w=S[f['型号']];n+=1;c=N['F'][i][1].centroid;P=[near(N,quad(c.x,c.y,0,-k[0],-k[1],k[0],k[1]),k[2],k[3],i) for k in(w[:4],w[4:])]
        if P[0]-P[1]: bad.append((x['pl'],x['no'],x['rr']['名'],f['型号'],P[0]-P[1]))
print('灯',n,'多碰到',len(bad),collections.Counter((b[3],k[:2]) for b in bad for k in b[4]).most_common(10));[print(b) for b in bad[:6]]
