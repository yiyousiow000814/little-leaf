# leftovers of list 44
_Q45=_c28.Counter()
def _notch45():
    q=Point(10267,8747);a=min((a for a in AR if a['k']=='green' and a['g'].area>2000),key=lambda a:a['g'].distance(q));Z=LineString([(10258,8733),(10269,8750)]).buffer(6)
    o=unary_union([r['l'].buffer(r['w']/2+3) for r in RD if r['l'].distance(q)<40]);g0=a['g'].area;n=a['g'].union(a['g'].buffer(7).buffer(-7).intersection(Z).difference(o)).buffer(.01);a['g']=max(_pg(n),key=lambda z:z.area);_Q45['notch m2']=round(a['g'].area-g0)
def _xing45():
    X=[p[1:3] for p in PT if p[0]=='xing'];bad=[tuple(p[1:3]) for p in PT if p[0][:3]=='zeb' and p[0][3:].isdigit() and any(math.dist(p[1:3],x)<9 for x in X)]
    PT[:]=[p for p in PT if not ((p[0][:3]=='zeb' and tuple(p[1:3]) in bad) or (p[0]=='tactile' and any(math.dist(p[1:3],b)<6.6 for b in bad)))];_Q45['zebra at a level crossing']=len(bad)
def _pylon45():                                               # no high mast on a house: it steps aside to the nearest free ground
    T=STRtree([b['g'] for b in BL]);RT=STRtree([r['l'] for r in RD]);LT=STRtree([r['l'] for r in W['rails']]);mv={}
    big=[p for p in PT if p[0] in('transformer','busbar')];BT_=STRtree([Point(p[1:3]) for p in big])
    def ok(q): return not len(T.query(q,predicate='dwithin',distance=5.7)) and not len(BT_.query(q,predicate='dwithin',distance=5.5)) and not len(RT.query(q,predicate='dwithin',distance=6.5)) and not len(LT.query(q,predicate='dwithin',distance=6.5))
    for l in LN:
        if l['k']!='hv': continue
        c=[tuple(z[:2]) for z in l['l'].coords]
        for i,z in enumerate(c):
            q=Point(z)
            if z in mv: c[i]=mv[z];continue
            if not len(T.query(q,predicate='dwithin',distance=3.6)): continue
            for R in(3,5,7,9,11,14,18,23):
                n=next((Point(z[0]+R*math.cos(t*.2618),z[1]+R*math.sin(t*.2618)) for t in range(24) if ok(Point(z[0]+R*math.cos(t*.2618),z[1]+R*math.sin(t*.2618)))),None)
                if n is not None: break
            if n is None: _Q45['mast stays']+=1;print('mast',z);continue
            mv[z]=(round(n.x,1),round(n.y,1));c[i]=mv[z];_Q45['mast beside the house']+=1
        l['l']=LineString(c)
    print(mv)
for _f in(_notch45,_xing45,_pylon45):
    try: _f()
    except Exception as _e: import traceback;print('list45',_f.__name__,'failed',traceback.format_exc()[-700:])
print('list45',dict(_Q45))
