k=$1;TUN=$k python3 walk.py;cp ../gd/环境/走.gd ../t/$k/gd/环境/;(cd ../t/$k/gd; timeout 100 /opt/gd/Godot_v4.6.3-stable_linux.x86_64 --headless --path . -s res://环境/走.gd 2>&1 | grep "走 \|ERR" > /tmp/w_$k)
TUN=$k python3 -c "
import re
from lay import *
for l in open('/tmp/w_$k'):
    i=l.find('高');print('$k',l[:i+8].strip())
    if ' 碰到 0' in l:continue
    for m in re.findall(r'\[([-\d., ]+)\]',l)[:12]:
        v=[float(x) for x in m.split(',')];a=sx(np.array([v[0]+OX]),np.array([v[2]+OZ]));print('  碰点 s,x,高',[round(float(a[0][0]),2),round(float(a[1][0]),2),round(v[1]-float(a[2][0]),2)])
"
