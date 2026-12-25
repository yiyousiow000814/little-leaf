# last stops before fire gates, with closer but still allowed distances (11 m to a zebra); the street at 星川中央站 runs through the square
_s66=open('/tmp/h/list61.py').read();_s66=_s66[_s66.index('def _slide61'):_s66.index('for a in _BX61:')].replace('_slide61','_slide66').replace('distance=19)','distance=13)').replace('8.6 if','7 if').replace('else 14 if','else 11 if').replace('20<s2<l.length-20','13<s2<l.length-13').replace('>.1:','>.2:');exec(_s66)
_H66=lambda x,y:any(math.dist((x,y),h)<13.5 for h in _H65);_l66=[]
for i,p in enumerate(PT):
    if p[0]=='ambulance' and math.dist(p[1:3],(25485,10515))<12: PT[i]=(p[0],p[1],10510. if p[2]<10515 else 10514.,*p[3:])
def _go66(at,test,only=None):
    i=min((i for i,p in enumerate(PT) if p[0]=='busbox'),key=lambda i:math.dist(PT[i][1:3],at))
    for w_ in sorted([k*g for k in range(1,60) for g in(1,-1)],key=abs):
        x=_slide66(i,w_)
        if x and test(*x[0][0][1]):
            for j,g in x[0]: z=PT[j];PT[j]=(z[0],round(g[0],2),round(g[1],2),round(z[3]+x[1],4),*z[4:])
            _l66.append((at,'to',[round(v,1) for v in PT[i][1:3]]));return i
    _l66.append((at,'no room'))
_oth=lambda at:[p[1:3] for p in PT if p[0]=='busbox' and 0<math.dist(p[1:3],at)<80 and math.dist(p[1:3],at)>1]
_go66((25507,10512),lambda x,y:abs(y-10524.5)<1.1)
for at in((20529,13394),): _go66(at,lambda x,y,o=_oth(at):not _H66(x,y) and all(math.dist((x,y),q)>14.5 for q in o))
i=min((i for i,p in enumerate(PT) if p[0]=='busbox'),key=lambda i:math.dist(PT[i][1:3],(15917,12912)))
# 南灯村: a short lane; one marked stop, buses the other way stop at the sign
j=min((j for j,p in enumerate(PT) if p[0]=='busbox' and j!=i),key=lambda j:math.dist(PT[j][1:3],(15913,12902)));q=PT[j]
s=min((s for s,p in enumerate(PT) if p[0][:3]=='bs_' and (i is None or math.dist(p[1:3],PT[i][1:3])>4.5)),key=lambda s:math.dist(PT[s][1:3],q[1:3]))
_l66.append(('one stop',q[:3],PT[s][:3]));PT[s]=('bs_pole',*PT[s][1:]);PT.pop(j)
for i,p in enumerate(PT):
    if p[0]=='busbox' and math.dist(p[1:3],(25697.2,10295.9))<2: PT[i]=(p[0],p[1],10311.9,*p[3:])
    if p[0]=='bs_neo' and math.dist(p[1:3],(25693.7,10294.4))<2: PT[i]=(p[0],p[1],10310.4,*p[3:])
PT[:]=[p for p in PT if not(p[0]=='busbox' and math.dist(p[1:3],(25702.75,10311.9))<1)]
for a in AR:
    if a['k']=='plaza' and a['g'].distance(Point(25710,10290))<1 and a['g'].area>3000:
        g=a['g'].difference(box(25690,10270,25704.4,10430));a['g']=max(getattr(g,'geoms',[g]),key=lambda z:z.area)
def _put66(at,want,pole):                                    # by hand: the stop goes to the place seen on the picture
    i=min((i for i,p in enumerate(PT) if p[0]=='busbox'),key=lambda i:math.dist(PT[i][1:3],at));p=PT[i];r=_RS61[int(_RT61.nearest(Point(p[1:3])))];l=r['l'];a,b=l.project(Point(p[1:3])),l.project(Point(want))
    def fr(s,x,y): t=_dl61(r)(s);c=l.interpolate(s);return (x-c.x)*t[0]+(y-c.y)*t[1],-(x-c.x)*t[1]+(y-c.y)*t[0]
    def to(s,u,v): t=_dl61(r)(s);c=l.interpolate(s);return round(c.x+t[0]*u-t[1]*v,2),round(c.y+t[1]*u+t[0]*v,2)
    da=math.atan2(*_dl61(r)(b)[::-1])-math.atan2(*_dl61(r)(a)[::-1]);sd=fr(a,*p[1:3])[1]
    for j in [j for j,z in enumerate(PT) if j==i or z[0][:3]=='bs_' and math.dist(z[1:3],p[1:3])<8.5 and fr(a,*z[1:3])[1]*sd>0]:
        z=PT[j];PT[j]=('bs_pole' if pole and j!=i else z[0],*to(b,*fr(a,*z[1:3])),round(z[3]+da,4),*z[4:]);_l66.append(('by hand',PT[j]))
_put66((25779,6594),(25781,6625.5),1);_put66((15917,12912),(15917,12897),0)
for i,p in enumerate(PT):                                         # set the painted place to the kerb again
    if p[0]=='busbox' and math.dist(p[1:3],(25776.17,6625.02))<2: PT[i]=(p[0],25779.35,6625.,*p[3:])
    if p[0]=='bs_pole' and math.dist(p[1:3],(25772.89,6622.58))<2: PT[i]=(p[0],25777.1,6622.4,*p[3:])
    if p[0]=='busbox' and math.dist(p[1:3],(15914.58,12896.75))<2:
        X=max(v for g in _M61 if g.distance(Point(p[1:3]))<1 for v in g.intersection(LineString([(p[1]-6,p[2]),(p[1]+6,p[2])])).bounds[2::4]);PT[i]=(p[0],round(X-1.6,2),*p[2:]);_l66.append(PT[i])
print('gates, second round',_l66)
_t66=open('/tmp/h/list65.py').read();_t66=_t66[_t66.index("for i,p in enumerate(PT):\n    if p[0][:3]!='bs_'"):_t66.index('_wd65=')];_n65.clear();_l65.clear();exec(_t66);print('path mouths again',dict(_n65),_l65)
