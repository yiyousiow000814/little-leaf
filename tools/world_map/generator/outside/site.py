exec(open('/tmp/cw/q372.py').read().split("if __name__")[0])
from shapely.affinity import rotate,translate
from shapely.geometry import mapping
Y=[a for a in W['areas'] if a['k']=='yard' and abs(a['g'].area-352)<3 and a['g'].distance(B[2381]['g'])<1][0]['g']
def at(i,x,y):
    P=np.array(R[i]['线形'],float);l=LineString(P[:,:2]);t=l.project(Point(x,y));p=l.interpolate(t);s=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))];return p,float(np.interp(t,s,P[:,2]))
c=Y.centroid;p,_=at(2543,c.x,c.y);q,z=at(2542,22294.9,7459.8);u=math.atan2(p.y-c.y,p.x-c.x);v=math.atan2(q.y-7459.8,q.x-22294.9);d=Y.distance(LineString([a[:2] for a in R[2543]['线形']]));print('gap',d,'turn',v-u,'z',z)
need=c.distance(p);n=(22294.9-q.x,7459.8-q.y);k=math.hypot(*n);C=(q.x+n[0]/k*need,q.y+n[1]/k*need);t=v-u
g=translate(rotate(Y,t,(c.x,c.y),use_radians=True),C[0]-c.x,C[1]-c.y);l2=LineString([a[:2] for a in R[2542]['线形']]);print('new gap',g.distance(l2),C);print('hits',[i for i,b in enumerate(B) if b['g'].distance(g)<15])
json.dump(dict(yard=mapping(g),z=round(z-.05,2),turn=t,c0=[c.x,c.y],c1=C),open('/tmp/cw/site.json','w'))
