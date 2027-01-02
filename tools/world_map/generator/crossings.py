# the crossings: crossings_new.py. If it stops, the checkpoint of joints.py waits for the program to be mended
for _r in RD:                                               # every road is one plain line; a cut can leave a point beside it
    if _r['l'].geom_type!='LineString' or _r['l'].is_empty:
        _p=sorted((u for u in getattr(_r['l'],'geoms',[_r['l']]) if u.geom_type=='LineString' and u.length>1),key=lambda u:-u.length);print('road was not one line',_r['c'],_r.get('n'),_r['l'].geom_type,[round(u.length) for u in _p],[round(v) for v in _r['l'].bounds],flush=True)
        if _p: _r['l']=_p[0]
        else: _r['bad']=1
RD[:]=[_r for _r in RD if not _r.pop('bad',0)]
exec(open('/tmp/h/crossings_new.py').read())
