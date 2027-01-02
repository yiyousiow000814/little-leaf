# two farm lanes back to the road, as in w177
import pickle,shapely
V_=pickle.load(open('/tmp/bt/w177.pkl','rb'))
for P,R_ in((Point(15162,9266),13),(Point(14583,10303),12)):
    D=P.buffer(R_)
    for r in V_['roads']:
        if not r.get('gone') and r['c']=='alley' and D.contains(r['l']):
            k=[i for i,q in enumerate(RD) if q.get('gone') and q['c']=='alley' and q.get('n')==r.get('n') and q.get('w')==r.get('w')]
            RD.append(dict(r));print('back',r['c'],r['l'].length)
    F=[z for g in S['f'] for z in (getattr(g.difference(D),'geoms',[g.difference(D)]) if g.intersects(D) else [g]) if z.geom_type=='Polygon' and z.area>.05]
    n=[z for g in V_['surf']['f'] if g.intersects(D) for z in getattr(g.intersection(D),'geoms',[g.intersection(D)]) if z.geom_type=='Polygon']
    for z in n:
        t=[i for i,g in enumerate(F) if g.distance(z)<.05];u=unary_union([z.buffer(.03)]+[F[i].buffer(.03) for i in t]).buffer(-.03);F=[g for i,g in enumerate(F) if i not in t]+list(getattr(u,'geoms',[u]))
    S['f'][:]=F;print(len(n))
