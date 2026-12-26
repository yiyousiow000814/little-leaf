# ways that meet on a small gravel place run out into its ground, also where two of them meet
import sys
f=sys.argv[1]+'/world.js';p=open(f).read()
if "a.k !== 'gravelc' && iF" not in p:
    a="if (iF.query(x - 2, y - 2, x + 2, y + 2)";assert p.count(a)==1
    p=p.replace(a,"if (a.k !== 'gravelc' && iF.query(x - 2, y - 2, x + 2, y + 2)")
    a="if (!out || s < 1) continue;";assert p.count(a)==1
    p=p.replace(a,"if (!out || s < (a.k === 'gravelc' ? .3 : 1)) continue;");open(f,'w').write(p)
print('js167')
