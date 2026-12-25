# parapets run straight along the pavement: no wobble, no hook at the end
_n93=collections.Counter() if 'collections' in globals() else __import__('collections').Counter()
_new93=[];_big93=[]
for g in S['pa']:
    if g.geom_type!='LineString' or g.length<3:_new93.append(g);continue
    c=list(g.simplify(.32).coords)
    def _t(a,b,d):
        x=abs(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])-math.atan2(d[1]-b[1],d[0]-b[0])))%360;return min(x,360-x)
    while len(c)>2 and math.dist(c[0],c[1])<2.2 and _t(c[0],c[1],c[2])>40:c.pop(0);_n93['hook']+=1
    while len(c)>2 and math.dist(c[-1],c[-2])<2.2 and _t(c[-3],c[-2],c[-1])>40:c.pop();_n93['hook']+=1
    u=LineString(c);h=max((g.distance(Point(p)) for p in c),default=0);w=max(u.distance(Point(p)) for p in g.coords)
    k=sum(_t(*g.coords[i-1:i+2])>25 for i in range(1,len(g.coords)-1))
    if k>=2 or u.length<g.length-.6:_n93['changed']+=1;_big93.append((round(g.centroid.x),round(g.centroid.y),k,round(g.length,1),round(u.length,1)));_new93.append(u)
    else:_new93.append(g)
S['pa'][:]=_new93;print(dict(_n93),_big93[:40])
def _fix93(line,inner):
    L=LineString(line);i=min(range(len(S['pa'])),key=lambda i:S['pa'][i].distance(L)+S['pa'][i].centroid.distance(L.centroid));S['pa'][i]=L
    j=min(range(len(S['w'])),key=lambda j:S['w'][j].centroid.distance(L.centroid));print('pavement',round(S['w'][j].area));S['w'][j]=Polygon(line+inner[::-1])
_fix93([(20196.75,12755.8),(20196.78,12758.5),(20196.75,12761.5),(20196.55,12765.4)],[(20194.4,12755.6),(20194.42,12758.5),(20194.4,12761),(20193.95,12766)])
_fix93([(24606,6042.3),(24607.05,6032.7),(24608.05,6023.1)],[(24603.7,6041),(24604.75,6032.7),(24605.8,6023)])
