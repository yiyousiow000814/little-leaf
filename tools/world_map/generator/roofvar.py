# no two neighbours alike: plain rectangular houses become L and T plans, get an annex, a cross gable or another roof, all inside the ground they already stand on
import pickle,math,random,collections
from shapely.geometry import *
from shapely.ops import unary_union
from shapely import affinity
from shapely.strtree import STRtree
W=pickle.load(open('/tmp/h/world.pkl','rb'));BL=W['blds'];C=collections.Counter()
KIND={'house':1,'stone':1,'cabin':.8,'chalet':.55,'adobe':.8,'shop_b':.5,'cloud':.5,'machiya':.3,'hut':.35}
def shade(c,f): v=[max(0,min(255,round(int(c[i:i+2],16)*f))) for i in(1,3,5)];return '#%02x%02x%02x'%tuple(v)
B=[b for b in BL if len(b['parts'])==1 and b['k'] in KIND and b['parts'][0][5] in('gable','hip','flat','thatch') and min(b['parts'][0][2:4])>=6.4 and b['parts'][0][2]*b['parts'][0][3]>=60 and b['g'].geom_type=='Polygon' and not b.get('sea')]
T=STRtree([Point(b['parts'][0][:2]) for b in B]);done={}
for i,b in enumerate(B):
    x,y,w,d,a,rf,col=b['parts'][0];h=(int(x*7)*73856093)^(int(y*7)*19349663);R=random.Random(h)
    if R.random()>KIND[b['k']] or b.get('door') and b['g'].exterior.distance(Point(b['door'][:2]))>1.5: continue
    near={done[j] for j in T.query(Point(x,y).buffer(26)) if j in done};c,s=math.cos(a),math.sin(a)
    def P(u,v,pw,pd,rr=None,f=1.): return (x+u*c-v*s,y+u*s+v*c,pw,pd,a,rr or rf,shade(col,f) if f!=1 else col)
    def foot(ps): return unary_union([affinity.translate(affinity.rotate(box(-p[2]/2,-p[3]/2,p[2]/2,p[3]/2),p[4],origin=(0,0),use_radians=True),p[0],p[1]) for p in ps])
    ends=[e for e in range(4)];opts=[]
    for sx in(1,-1):
        for sy in(1,-1):
            k=R.uniform(.56,.68);m=R.uniform(.42,.54)
            opts+=[(f'L',[P(0,sy*d*(1-k)/2,w,d*k),P(sx*w*(1-m)/2,0,w*m,d)]),
                   (f'annex',[P(-sx*w*.14,0,w*.72,d),P(sx*w*.33,sy*d*R.uniform(.05,.17),w*.34,d*.6,None if rf!='thatch' else rf,.93)]),
                   (f'step',[P(-sx*w*.22,0,w*.56,d),P(sx*w*.24,sy*d*.1,w*.52,d*.78)])]
        z=R.uniform(-.12,.12);opts+=[('T',[P(0,sx*d*.16,w,d*.68),P(w*z,0,w*.4,d,'gable' if rf!='flat' and rf!='thatch' else rf)]),('corner',[P(0,sx*d*.16,w,d*.68),P(w*z+w*.2,-sx*d*.05,w*.36,d*.9,'hip' if rf not in('flat','thatch') else rf)])]
    R.shuffle(opts);opts.sort(key=lambda o:o[0] in near);pick=None
    for n,ps in opts:
        if min(min(p[2:4]) for p in ps)<2.3: continue
        g=foot(ps).buffer(.001)
        if not b['g'].buffer(.25).contains(g): continue
        if b.get('door') and g.exterior.distance(Point(b['door'][:2]))>.7: continue
        pick=(n,ps,g);break
    if R.random()<.22 or pick is None:                   # some stay plain, with the other kind of roof
        if rf in('gable','hip') and b['k']!='machiya' and R.random()<.5: b['parts']=[(x,y,w,d,a,'hip' if rf=='gable' else 'gable',col)];C['other roof']+=1
        done[i]='plain';C['plain']+=1;continue
    n,ps,g=pick;ps.sort(key=lambda p:-p[2]*p[3])
    if b.get('door'): dr=Point(b['door'][:2]);ps.sort(key=lambda p:foot([p]).exterior.distance(dr)>.8)
    b['parts']=ps;b['g']=g.simplify(.02);done[i]=n;C[n]+=1
PT=W['pts'];TB=STRtree([b['g'] for b in BL]);n0=len(PT);keep=[]
for p in PT:                                             # panels that stood on the old roofs: sloping roofs draw their own
    if p[0]=='roofsun':
        j=[BL[i] for i in TB.query(Point(p[1],p[2]).buffer(1.5),predicate='intersects') if BL[i]['k'] in KIND]
        if j and (j[0]['parts'][0][5]!='flat' or not j[0]['g'].buffer(-1.6).contains(Point(p[1],p[2]))): continue
    keep.append(p)
PT[:]=keep;C['old panels gone']=n0-len(PT);print(dict(C),'of',len(B));pickle.dump(W,open('/tmp/h/world.pkl','wb'))
