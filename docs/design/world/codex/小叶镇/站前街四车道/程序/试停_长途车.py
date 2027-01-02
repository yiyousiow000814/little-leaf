# 小叶车站门口长途车停位：从北边开进、停、往南开出。kerb=路缘线，c=中线
exec(open('/tmp/x/pk/turn.py').read().split("def lane(")[0].split("print('free'")[0].replace("box(9235,7072,9300,7158)","box(9235,7035,9300,7158)"))
exec('def drive'+open('/tmp/x/pk/turn.py').read().split("def drive")[1].split("MV=[")[0])
rd=unary_union([shape(f['geometry']).buffer(0) for f in load('路面') if '柏油' in f['properties']['material'] and shape(f['geometry']).intersects(box(9255,7035,9300,7170))])
def edge(z):
  q=rd.intersection(shapely.LineString([(9280,z),(9300,z)]));g=[k for k in getattr(q,'geoms',[q]) if k.length>4];return g[0].bounds[2],g[0].bounds[0]
KE=lambda z:float(np.interp(z,E[:,0],E[:,2])) if z>=7073 else edge(z)[0]
W_=lambda z:float(np.interp(z,E[:,0],E[:,1])) if z>=7073 else 2*6*0+KE(z)-12.02
CC=lambda z:W_(z)+6.
print('路缘 x',[(z,round(KE(z),2)) for z in range(7055,7101,5)],'中线',round(CC(7080),2))
Z=np.arange(7045,7135,.5);land=Polygon([(KE(z),z) for z in Z]+[(9310,7134.5),(9310,7045)]);west=Polygon([(CC(z),z) for z in Z]+[(9270,7134.5),(9270,7045)])
sm=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)))
def go(n,zf,gap,Li,Lo,cl=.9):
  k,W,mx=CARS[n];L,fo,ro,_=dims(k);nx=lambda z:CC(z)+min(3.1,(KE(z)-CC(z))-W/2-cl)
  px=lambda z:min(KE(z),KE(7088))-gap-W/2
  def X(z):    # 前轮走线
    zs=zf-fo;a=sm((z-(zs-L-.5-Li))/Li);b=sm((z-zs)/Lo);return nx(z)*(1-a)+px(z)*a if z<zs else px(min(z,7088))*(1-b)+nx(z)*b
  P=[(X(z),z) for z in np.arange(7047,7133,.5)];s,st=drive(k,W,P);r=zf-fo
  return dict(打轮=round(st),压路缘=round(s.intersection(land).area,2),离路缘=round(s.distance(land),2),过中线=round(max([0]+[CC(y)-x for x,y in shapely.get_coordinates(s)]),2)),s,st<=mx
def best(n,z1,z0):
  B=None;L=sum(dims(CARS[n][0])[:3])
  for zf in np.arange(z0+L+.3,z1+.01,1.):
    for gap in(.45,.6):
      for Li in(13,):
        for Lo in(8,9.5,11):
          r,s,ok=go(n,zf,gap,Li,Lo)
          if not ok:continue
          v=(r['压路缘'],max(0,r['过中线']-.0)>.02,-min(r['离路缘'],.3),r['过中线'],-zf)
          if B is None or v<B[0]:B=(v,r,round(zf,1),gap,Li,Lo)
  return B
if __name__=='__main__':
  J=[(zc,n) for zc in(7082.2,7080.2) for n in('长途车 b_pass','最大的巴士 b_xing')]
  with Pool(3) as p:R=p.starmap(best,[(n,zc+6.5,zc-6.5) for zc,n in J])
  for (zc,n),b in zip(J,R):print(zc,'南头离路缘',round(KE(zc+6.5)-9292.7-1.7,2),n,b and (b[1],'车头停在',b[2],'进',b[4],'出',b[5]))
  for z in(7076,7082,7088):print(z,'停着时到中线',round(KE(z)-.4-2.45-CC(z),2),'到对面路边',round(KE(z)-.4-2.45-W_(z),2))
