# two car parks in the fields: the way in goes on through the edge of the field to the track
for (sx,sy) in((6225,7264),(27182,8856)):
    s=min(_S76,key=lambda s:math.dist((s['x']-s['n'][0]*(s['size'][1]/2+2),s['y']-s['n'][1]*(s['size'][1]/2+2)),(sx,sy)));h=s['size'][1]/2
    r=min((r for r in RD if r['c'] in('track','lane','rural')),key=lambda r:r['l'].distance(Point(sx,sy)));d=r['l'].distance(Point(s['x'],s['y']))
    q=Polygon([(s['x']+s['t'][0]*u-s['n'][0]*v,s['y']+s['t'][1]*u-s['n'][1]*v) for u,v in((-2.8,h-.6),(2.8,h-.6),(3.6,d+.2),(-3.6,d+.2))]).difference(r['l'].buffer(r['w']/2-.15))
    q=max(getattr(q,'geoms',[q]),key=lambda z:z.area)
    for a in AR:
        if a['k'][:3] in('fr_','whe','far') and a['g'].intersects(q):
            g=a['g'].difference(q.buffer(.3,join_style=2));a['g']=max(getattr(g,'geoms',[g]),key=lambda z:z.area) if a['k']!='farm' or g.geom_type=='Polygon' else a['g']
    AR.append({'k':'asphalt','g':q,'pri':2.95});print('way in',round(q.area),r['c'],round(d,1))
