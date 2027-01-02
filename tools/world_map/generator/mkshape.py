import json,math
from shapely.geometry import Point,Polygon
from shapely import affinity
from shapely.ops import unary_union
S6='/mnt/project-files/story/贝壳岛新设计/第六版_贝壳彩窗/新平面.json';J=json.load(open(S6));json.dump(J,open('/tmp/h/plan_贝壳岛_贝壳屋.json','w'),ensure_ascii=False);PJ={str(h['旧编号']):h['边'] for h in J['改房子']}
D='/mnt/project-files/story/贝壳岛新设计/制作程序/';R=json.load(open(D+'real.json'));T=math.tau;C,P,Q=2.85,2.75,.46;O=(5850,15900)
src=open(D+'fit.py').read();ns={'math':math,'T':T,'C':C,'P':P,'Q':Q,'Polygon':Polygon,'unary_union':unary_union,'affinity':affinity};exec(src[src.index('def snail'):src.index("b0=SN")],ns);SN=ns['SN']
ell=lambda w,d:affinity.scale(Point(0,0).buffer(1,quad_segs=12),w/2,d/2)
out={}
for b in R['b']:
    i=b['id'];f=R['fit'].get(str(i))
    if not f: continue
    fx,fz=math.cos(b['ang']),math.sin(b['ang']);L=[]
    if f[0]['k']=='hall': f0=f[0];rows=[(f0,f0,ell(f0['w']*1.03,f0['d']*1.03),0,0)]
    else: rows=[(r,q,(affinity.scale(SN[r['rt']],r['s'],r['s'],origin=(0,0)) if r['k'] in'st' else ell((r.get('w') or 5)*1.03,(r.get('d') or 5)*1.03)),r.get('ax',0),r.get('az',0)) for r,q in zip(f,sorted(b['parts'],key=lambda q:-q['w']*q['d']))]
    for r,q,g,ax,az in rows:
        cx,cy=q['x']+O[0],q['y']+O[1];g=affinity.affine_transform(affinity.translate(g,ax,az),[fz,fx,-fx,fz,cx,cy]).simplify(.06)
        L.append(dict(种=r['k'],x=round(cx+fz*ax+fx*az,2),y=round(cy-fx*ax+fz*az,2),角=round(b['ang'],4),w=round(r.get('w') or 5*r.get('s',1),2),d=round(r.get('d') or 5*r.get('s',1),2),s=r.get('s',1),边=[[round(x,2),round(y,2)] for x,y in g.exterior.coords],**({'右':1} if r.get('rt') else {})))
    u=unary_union([Polygon(l['边']).buffer(0) for l in L]);dd=u.symmetric_difference(Polygon(PJ[str(i)]).buffer(0)).area
    if dd>1.2: print('differs',i,round(dd,2),u.geom_type,[(l['种'],l['w'],l['d']) for l in L])
    out[str(i)]=L
print(len(out),[h['贝壳'] for h in J['改房子'] if h['旧编号'] in(12105,2485)]);json.dump(out,open('/tmp/h/plan_贝壳岛_贝壳形状.json','w'),ensure_ascii=False)
