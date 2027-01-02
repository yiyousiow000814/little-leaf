# 樱花车站: the trodden way over the rails beside the footbridge goes; one crosses by the bridge
_p=Point(21478,13104);n=0
for r in RD:
    if not r.get('gone') and r['c']=='path' and r['l'].length<40 and r['l'].distance(Point(21461.2,13097.5))<.5: r['gone']=1;n+=1
_n=(len(S['f']),len(AR),len(LN));S['f'][:]=[g for g in S['f'] if not(abs(g.area-168.6)<1 and g.distance(_p)<9)];AR[:]=[a for a in AR if not(a['k']=='pkwalk' and a['g'].area<40 and a['g'].distance(Point(21487,13114))<4)];LN[:]=[l for l in LN if not(l['k']=='xbd' and l['l'].distance(_p)<9)]
print('station path out',n,_n,(len(S['f']),len(AR),len(LN)))
