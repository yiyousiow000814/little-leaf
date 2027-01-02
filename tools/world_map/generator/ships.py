# ships lie in the water, not on the quay
_SZ=json.load(open('/tmp/h/sz.json'));_SH={'coaster','bulker','trawler','cargoship','ferryboat','ferryboat_s','barge','logbarge','fireboat','tug','tanker'};_ld=C9['LAND'];_sw=STRtree(WG);_qy=[a['g'] for a in AR if a['k'] in('pier','quay','mole','deck','boardwalk')];_qyt=STRtree(_qy);_ho=[]
def _hull(n,x,y,a,s): L,B=map(float,_SZ[n][:2]);return affinity.translate(affinity.rotate(box(-L*s/2,-B*s/2,L*s/2,B*s/2),a,origin=(0,0),use_radians=True),x,y)
def _dry(g):
    on=g.intersection(_ld);w=sum(on.intersection(WG[i]).area for i in _sw.query(on,predicate='intersects')) if not on.is_empty else 0;return max(0,on.area-w)/g.area+sum(g.intersection(_qy[i]).area for i in _qyt.query(g,predicate='intersects'))/g.area
_o=[]
for p in PT:
    if p[0] in _SH and p[0] in _SZ:
        g=_hull(*p[:5]);bad=_dry(g)>.12
        if bad:
            ok=None
            for d in np.arange(2,110,3):
                for t in np.arange(0,6.28,.35):
                    for a in(p[3],p[3]+math.pi/2):
                        z=_hull(p[0],p[1]+d*math.cos(t),p[2]+d*math.sin(t),a,p[4])
                        if _dry(z.buffer(.8))<.01 and not any(z.distance(h)<4 for h in _ho): ok=(p[0],p[1]+d*math.cos(t),p[2]+d*math.sin(t),a,*p[4:]);break
                    if ok: break
                if ok: break
            NT['ship back into the water' if ok else 'ship on dry land gone']+=1
            if not ok: continue
            p=ok;g=_hull(*p[:5])
        _ho.append(g)
    _o.append(p)
PT[:]=_o
