lift=[v for v in json.load(open('/tmp/h/lift372.json')) if v[0] not in(2542,2543,17313,259,260,11341,11342,11343,2381)]
F=json.load(open(G+'房子高度.json'))['房子']
def L_(i,z): lift.append([i,F[i][1],z])
L_(2542,217.36);L_(2543,220.76);L_(17313,269.4);print('garage',level(BD[17313]['g'],269.35,1,2.2,16))
for i,z in((259,68.6),(260,68.6)): L_(i,z)
YS=[a['g'] for a in W['areas'] if a['g'].contains(BD[259]['g'].centroid) and a['g'].area<3000];Y=min(YS,key=lambda g:g.area);print('school yard',round(Y.area),[round(v) for v in Y.bounds],level(Y,68.5,.5,.9,14))
for i,z in((11341,95.2),(11342,94.4),(11343,94.8)):
    L_(i,z);print(i,level(BD[i]['g'].buffer(3.5,join_style=2),z-.05,.5,.9,12))
for i,z in((1931,0),): pass
# the motorway's last 380 m come down to the country road it ends in
hw=W['hwy']['l'];zz=[33.1,36.2,39.2,42.3];m=0
sp=[np.interp(t,[39880,39980,40080,40180,40279],[32.5,33.1,36.2,39.2,42.3]) for t in(39880,)]
for r,c,p in cells(LineString([hw.interpolate(s).coords[0] for s in range(39900,40279,10)]+[hw.coords[-1]]),44):
    t=hw.project(p);d=hw.distance(p)
    if t<39900 or t>40278 or d>44: continue
    z=float(np.interp(t,[39900,39979,40079,40179,40279],[31.2,33.1,36.2,39.2,42.3]))-.1;o=G1[r,c]
    v=z if d<16 else min(max(o,z-(d-16)*.5),z+(d-16)*.5)
    if abs(v-o)>.05: G1[r,c]=v;m+=1
print('motorway cells',m)
# the rubbish station of 雾泉乡 to the side of 眠风环路 where the road lies open
z=float(F[2381][1]);SITE=json.load(open('/tmp/cw/site.json'));L_(2381,SITE['z']+.05);from shapely.geometry import shape as _s
print('rubbish',level(_s(SITE['yard']),SITE['z'],1.5,.8,16))
