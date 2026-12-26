# the quays of the two cargo ports: a wall and a coping only on the water side, so that trucks and containers get from the quay to the yard
for a in AR:
    if a['k']=='quay' and not a.get('wl') and a['g'].area>4000:
        y=[b['g'] for b in AR if b['k']=='asphalt' and b['g'].intersection(a['g']).area>1000]
        if y:
            w=a['g'].exterior.difference(unary_union(y).buffer(1.5));w=__import__('shapely.ops',fromlist=['s']).linemerge(w) if w.geom_type!='LineString' else w;a['wl']=[[(round(p[0],1),round(p[1],1)) for p in l.coords] for l in _ls48(w) if l.length>3];print('port quay open to the yard',round(a['g'].exterior.length),[len(z) for z in a['wl']],round(w.length))
