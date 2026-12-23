# 东望公路 goes down the east face in bends that follow the slope; 东岬公路 leaves it at the foot (exec'd at the start of weave.py)
_zg=[(15220, 6980), (15250, 7020), (15290, 7030), (15340, 7020), (15390, 7010), (15420, 7050), (15450, 7070), (15490, 7080), (15510, 7110), (15500, 7160), (15470, 7200), (15490, 7230), (15530, 7220), (15540, 7170), (15550, 7120), (15540, 7070), (15520, 7040), (15490, 7000), (15460, 6960), (15450, 6910), (15490, 6880), (15510, 6850), (15520, 6800), (15510, 6750), (15540, 6710), (15530, 6670), (15560, 6630), (15540, 6600), (15520, 6570), (15530, 6520), (15510, 6490), (15520, 6440), (15530, 6400), (15560, 6380), (15600, 6410), (15650, 6400)]
_wd=next(r for r in roads if r['n']=='东望公路');_dj=next(r for r in roads if r['n']=='东岬公路')
_l=_wd['l'];_a=_l.project(Point(15165,6928));_b=_l.project(Point(15786,6359))
_old=substring(_l,_a,_b).buffer(3)
def _cc(c,n=3):
    for _ in range(n): c=[c[0]]+[q for p,r in zip(c,c[1:]) for q in((p[0]*.75+r[0]*.25,p[1]*.75+r[1]*.25),(p[0]*.25+r[0]*.75,p[1]*.25+r[1]*.75))]+[c[-1]]
    return c
_h=list(substring(_l,0,_a).coords);_t=list(substring(_l,_b,_l.length).coords)
_wd['l']=LineString(_h[:-1]+_cc([_h[-1]]+_zg+[(15715,6388),_t[0]])+_t[1:]).simplify(.15)
_d=_dj['l'];_s=_d.project(Point(15815,6910));_f=_wd['l'].interpolate(_wd['l'].project(Point(15700,6392)))
_e=list(substring(_d,_s,_d.length).coords);_dj['l']=LineString(_cc([(_f.x,_f.y),(15706,6440),(15722,6540),(15716,6660),(15722,6780),(15755,6865),_e[0]])+_e[1:]).simplify(.15)
for _r in(_wd,_dj):
    _r.pop('tp',None)
    for _k in('br','tn'):
        if _r.get(_k): _r[_k]=[u for u in _r[_k] if _r['l'].buffer(2).covers(u)]
_new=unary_union([_wd['l'].intersection(box(15100,6300,15900,7300)),_dj['l'].intersection(box(15600,6300,15900,7000))]).buffer(8)
_n0=len(pts);pts[:]=[p for p in pts if not(15100<p[1]<15900 and 6300<p[2]<7300 and _new.contains(Point(p[1],p[2])))]
print('zigzag',round(_l.length),'->',round(_wd['l'].length),'cleared',_n0-len(pts),'houses on it',sum(b['g'].intersects(_new) for b in blds))
