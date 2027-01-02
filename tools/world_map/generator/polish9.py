# last small corrections (exec'd in build2.py before the network): streams go through a culvert under the railway yards, plain icons
_yd9=[a['g'] for a in areas if a['k']=='yard' and a['g'].area>2500 and sum(r['l'].intersects(a['g']) for r in rails)>2];_n9=0
if _yd9:
    _y9=unary_union(_yd9).buffer(1.5);_new=[]
    for l in lines:
        if l['k'] in('brook','stream','ditch') and l['l'].intersects(_y9):
            for g in getattr(l['l'].difference(_y9),'geoms',[l['l'].difference(_y9)]):
                if g.geom_type=='LineString' and g.length>12: _new.append(dict(l,l=g))
            _n9+=1
        else: _new.append(l)
    lines[:]=_new
for p in pois:
    if p['n']=='白鹤城': p['i']='tower'
    elif p['n']=='潮门': p['i']='stone'
print('culverts',_n9)
