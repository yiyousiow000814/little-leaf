S=W['surf'];print({k:(type(v).__name__,len(v) if hasattr(v,'__len__') else 0) for k,v in S.items()})
print({k:(type(v[0]).__name__,getattr(v[0],'geom_type','')) for k,v in S.items() if isinstance(v,list) and v})
for m in W['marks']:
    if m['t']=='gate':
        g=Point(m['x'],m['y']);print({k:v for k,v in m.items()})
        for l in LN:
            if l['k'] in('wall','wallend') and l['l'].distance(g)<25: print('   ',l['k'],{k:v for k,v in l.items() if k not in('k','l')},round(l['l'].length),[(round(a-m['x'],1),round(b-m['y'],1)) for a,b in l['l'].coords if math.dist((a,b),(m['x'],m['y']))<40])
P=Point(25200,7060)
for i,g in enumerate(S['w']):
    if g.distance(P)<60: print('w',i,round(g.area),[round(v) for v in g.bounds])
for a in AR:
    if a['k'] in('walk','st9') and a['g'].distance(P)<60: print(a['k'],{k:v for k,v in a.items() if k!='g'},round(a['g'].area),[round(v) for v in a['g'].bounds])
for r in RD:
    if r['l'].distance(P)<60: print(r['c'],r['n'],r['w'],r.get('sw'),[(round(a),round(b)) for a,b in r['l'].coords][:6],round(r['l'].length))
