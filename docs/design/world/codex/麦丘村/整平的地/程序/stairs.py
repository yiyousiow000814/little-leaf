import sys;sys.path.insert(0,"/tmp/lv");import safe
# stairs.py 地方 ：在 edge.py 之后。挖进院子的石阶两边做成跟院墙一样的挡土墙，靠草地的边加栏杆；院子的草碰到人行道又没有墙的地方加路缘石
import json,sys,numpy as np,shapely as s
p=sys.argv[1];F=f'data/{p}/整平.json';J=json.load(open(F));H=json.load(open(f'data/{p}/房子轮廓.json'))
if J.get('台阶侧墙做过'):sys.exit()
U=np.array;pol=lambda c:s.Polygon(c['外圈'],c.get('洞') or None) if isinstance(c,dict) else s.Polygon(c)
hs=[s.Polygon(c).buffer(0) for v in H.values() for c in v];ht=s.STRtree(hs)
WP=[s.union_all([s.make_valid(pol(c)) for c in o['轮廓']]) if o['轮廓'] else s.Polygon() for o in J['墙']]
def ring(q):return [[round(float(x),3),round(float(y),3)] for x,y in s.get_coordinates(q.exterior)[:-1]]
def out(g):return [dict(外圈=ring(q),**({'洞':[[[round(float(x),3),round(float(y),3)] for x,y in h.coords[:-1]] for h in q.interiors]} if len(q.interiors) else {})) for q in s.get_parts(g) if q.geom_type=='Polygon' and q.area>.01]
gp=[s.Point(q).buffer(.24) for w in J['大门'] for q in w['柱子']];nW=nR=0
def near(t,lst,d):return [i for i in range(len(lst)) if lst[i].distance(t)<d]
for w in J['台阶和小路']:
    zb,zy,L=w['车位高'],w['院子高'],w['长']
    if zy-zb<.35 or w['级数']<2 or L<.3:continue
    P=U(w['起点'],float);n=U(w['朝院子'],float);n/=np.hypot(*n);u=U([-n[1],n[0]]);T=.36;c=.63+T/2;w['侧墙']=True
    cor=s.Polygon([P-n*.5-u*c,P+n*L-u*c,P+n*L+u*c,P-n*.5+u*c]);inn=s.Polygon([P-n*.5-u*.63,P+n*(L+.3)-u*.63,P+n*(L+.3)+u*.63,P-n*.5+u*.63])
    if len(w['小路'])>1 and w['类型']=='车位':      # 门在石阶旁边：石板路从最上一级绕过来，沿着屋子走，不压在侧墙上
        d=U(w['小路'][-1],float);q=float((d-P)@u);t=float((d-P)@n);o_=abs(q)
        if t<L+.3 and o_>1.6 and s.LineString(w['小路'][1:]).distance(cor)<.55:
            q=np.sign(q)*max(1.62,o_-.75);w['小路']=[[round(float(v),2) for v in x] for x in (P+n*L,P+n*(L+.65),P+n*(L+.65)+u*q,P+n*t+u*q,d)]
    # 原来车位边上的栏杆：退到台阶侧墙的中线上
    R=[]
    for r in J['护栏横杆']:
        l=s.LineString(r['两头'])
        if l.distance(cor)>.01 or abs(r['脚']-zy)>.5:R.append(r);continue
        for q in s.get_parts(l.difference(cor.buffer(.001))):
            if q.length>.25:R.append(dict(r,两头=[[round(float(a),2),round(float(b),2)] for a,b in s.get_coordinates(q)[[0,-1]]]))
    ci_=cor.buffer(-.03);J['护栏横杆']=R;J['护栏柱子']=[q for q in J['护栏柱子'] if abs(q[0]-P[0])+abs(q[1]-P[1])>2*L+6 or not(abs(q[2]-zy)<.5 and ci_.contains(s.Point(q[:2])))]
    for i in near(inn,WP,.001):      # 车位的墙退到跟侧墙里面一条线
        if J['墙'][i]['顶']<zb+.3 or '台阶侧墙' in J['墙'][i]['种类']:continue
        g=WP[i].difference(inn);g=s.union_all([q for q in s.get_parts(g) if q.geom_type=='Polygon' and q.area>.02])
        if g.is_empty:continue
        ml=[]
        for l in J['墙'][i]['中线']:
            for q in s.get_parts(s.LineString(l).difference(inn)):
                if q.geom_type=='LineString' and q.length>.05:ml.append([[round(float(x),2),round(float(y),2)] for x,y in s.get_coordinates(q)])
        WP[i]=g;J['墙'][i]['轮廓']=out(g);J['墙'][i]['中线']=ml
    for sg in(1,-1):
        a=P+u*sg*c;b=a+n*(L+.05);ln=s.LineString([a-n*.22,b]);g=ln.buffer(T/2,cap_style='flat');k=near(g,WP,.01)
        near_top=[J['墙'][i]['顶'] for i in k if '挡墙' in str(J['墙'][i]['种类']) and abs(J['墙'][i]['顶']-zy)<.35];top=round(min(near_top,key=lambda t:abs(t-zy)) if near_top else zy+.04,3)
        cut=[WP[i] for i in k if J['墙'][i]['顶']>=top-.25]+[hs[i] for i in ht.query(g,'intersects')]+[q for q in gp if q.intersects(g)];g=g.difference(s.union_all(cut).buffer(.002)) if cut else g
        g=s.union_all([q for q in s.get_parts(g) if q.geom_type=='Polygon' and q.area>.03])
        if not g.is_empty:
            m=ln.intersection(g.buffer(.01));q=max(s.get_parts(m),key=lambda t:t.length) if not m.is_empty else None
            if q is not None and q.geom_type=='LineString' and q.length>.2:
                cl=[[round(float(x),2),round(float(y),2)] for x,y in s.get_coordinates(q)[[0,-1]]];J['墙'].append(dict(轮廓=out(g),中线=[cl],顶=top,脚=round(zb-.3,2),厚=T,种类=['挡墙','台阶侧墙']));WP.append(g);nW+=1
        # 栏杆：从车位边到最上一级，已经有墙、树篱或者房子挡着的不加
        if zy-zb<.55:continue
        rl=s.LineString([a,b]);blk=[s.LineString(h['两头']).buffer(.55) for h in J['树篱'] if s.LineString(h['两头']).distance(rl)<.55]+[WP[i].buffer(.35) for i in near(rl,WP,.35) if J['墙'][i]['顶']>zy+.75]+[hs[i].buffer(.4) for i in ht.query(rl,'dwithin',.4)]+[s.LineString(r['两头']).buffer(.3) for r in J['护栏横杆'] if abs(r['脚']-zy)<.4 and s.LineString(r['两头']).distance(rl)<.3]
        if blk and rl.intersection(s.union_all(blk)).length>.65*rl.length:continue
        J['护栏横杆'].append(dict(两头=[[round(float(x),2) for x in a],[round(float(x),2) for x in b]],脚=round(zy,2),高=1.0));nR+=1
        for q in [a+(b-a)*t for t in np.linspace(0,1,max(1,int(np.ceil(L/1.5)))+1)]:
            if all(np.hypot(q[0]-v[0],q[1]-v[1])>.2 or abs(v[2]-zy)>.5 for v in J['护栏柱子']):J['护栏柱子'].append([round(float(q[0]),2),round(float(q[1]),2),round(zy,2)])
        # 车位边上的栏杆伸过来接上
        for r in J['护栏横杆'][:-1]:
            for e in(0,1):
                q=U(r['两头'][e],float)
                if abs(r['脚']-zy)<.3 and .02<np.hypot(*(q-a))<.45:r['两头'][e]=[round(float(x),2) for x in a]
# 路缘石
# 院子比街面高、又漏了挡土墙的短边：补上
sys.path.insert(0,'.');from q_mw import run
nM=0;json.dump(J,open('/tmp/_st_%s.json'%p,'w'))
for h,dz,l,(a,b),z,zs in run(p,'/tmp/_st_%s.json'%p):
    a=U(a,float);b=U(b,float);v=(b-a)/max(np.hypot(*(b-a)),1e-6);nn=U([-v[1],v[0]]);m=(a+b)/2;yd=s.union_all([pol(o) for o in J['平台'] if o['家']==h])
    if yd.distance(s.Point(m+nn*.2))>yd.distance(s.Point(m-nn*.2)):nn=-nn
    ln=s.LineString([a-v*.25-nn*.12,b+v*.25-nn*.12]);g=ln.buffer(.18,cap_style='flat');cut=[WP[i] for i in near(g,WP,.01)]+[hs[i] for i in ht.query(g,'intersects')]+[q for q in gp if q.intersects(g)];g=g.difference(s.union_all(cut).buffer(.002)) if cut else g
    g=s.union_all([q for q in s.get_parts(g) if q.geom_type=='Polygon' and q.area>.03])
    if g.is_empty:continue
    for q in s.get_parts(ln.intersection(g.buffer(.01))):
        if q.length>.15:
            tp=[J['墙'][i]['顶'] for i in near(g,WP,.3) if '挡墙' in str(J['墙'][i]['种类']) and abs(J['墙'][i]['顶']-z-.1)<.25]
            J['墙'].append(dict(轮廓=out(g.intersection(q.buffer(.19,cap_style='flat'))),中线=[[[round(float(x),2),round(float(y),2)] for x,y in s.get_coordinates(q)[[0,-1]]]],顶=tp[0] if tp else round(z+.1,3),脚=round(zs-.3,2),厚=.36,种类=['挡墙']));nM+=1;WP.append(g.intersection(q.buffer(.19,cap_style='flat')))
print(p,'补上漏了的挡土墙',nM)
K=[];gl=[s.LineString(w['柱子']).buffer(.35,cap_style='flat') for w in J['大门']]+[s.LineString([w['起点'],list(U(w['起点'])+U(w['朝院子'])*.6)]).buffer(.66) for w in J['台阶和小路']]+[s.LineString(w['小路']).buffer(.62) for w in J['台阶和小路'] if len(w['小路'])>1]+[pol(o).buffer(.05) for o in J['车位']]+[w.buffer(.12) for w in WP if not w.is_empty]
for w in J['门前台阶']:
    if '第一级' in w:
        d=U(w['门'],float);a=U(w['第一级'],float);gl.append(s.LineString([d,a,a+U(w['朝下走'],float)*.3*w['级数']]).buffer(.8))
gt=s.STRtree(gl) if gl else None
for h,x0,y0,x1,y1,z,zs in J.get('贴路的边',[]):
    if not -.12<z-zs<.45:continue
    l=s.LineString([(x0,y0),(x1,y1)]);k=gt.query(l,'intersects') if gt else []
    if len(k):l=l.difference(s.union_all([gl[i] for i in k]))
    for q in s.get_parts(l):
        if q.geom_type=='LineString' and q.length>.35:
            c=s.get_coordinates(q);K.append(dict(家=h,两头=[[round(float(v),2) for v in c[0]],[round(float(v),2) for v in c[-1]]],高=round(max(z,zs)+.05,2),脚=round(min(z,zs)-.2,2)))
J['路缘石']=K;J['台阶侧墙做过']=True
json.dump(J,open(F,'w'),ensure_ascii=False,separators=(',',':'));print(p,'石阶侧墙',nW,'石阶边的栏杆',nR,'路缘石',len(K),'段',round(sum(np.hypot(*np.subtract(*q['两头'])) for q in K)),'米')
