# five spots the check found: timber on a path, a path short of a deck, a bench on a path, two paths to one jetty, a lone lamp among lorries
_d=[('logs',2938.416,7256.658),('bench',11416.728,2733.329),('lamp',24341.754,12845.71)]
n0=len(PT);PT[:]=[t for t in PT if not any(t[0]==k and abs(t[1]-x)<.3 and abs(t[2]-y)<.3 for k,x,y in _d)]
n1=len(AR);AR[:]=[a for a in AR if not(a['k']=='dvf' and a['g'].distance(Point(6277,11684))<3 and a['g'].area<30)]
r=min((r for r in RD if not r.get('gone') and r['c']=='trail'),key=lambda r:r['l'].distance(Point(4541,12074)));r['l']=LineString(list(r['l'].coords)+[(4539.9,12078.7)])
print('five spots',n0-len(PT),n1-len(AR),round(r['l'].length))
