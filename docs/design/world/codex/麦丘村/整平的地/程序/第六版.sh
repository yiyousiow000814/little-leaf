set -e; export PYTHONPATH=/tmp/gx/pylib; PY=/tmp/gt/v/bin/python
R=/home/user/little-leaf/docs/design/world/codex/麦丘村; D=$R/整平的地/Godot/整平/麦丘村
cp /tmp/w/v5.json $D/整平.json; python3 /tmp/w/prepmq.py; cd /tmp/lv; python3 mesh_mq.py 麦丘村 2>&1 | tail -2
cp data/麦丘村/整平.glb data/麦丘村/重复件.bin data/mqnew/; $PY /tmp/w/merge6.py /tmp/w/v6.glb | tail -1
$PY /tmp/w/patch6.py /tmp/w/v6.glb /tmp/lv/data/麦丘村/整平.json; cp /tmp/w/v6.glb $D/整平.glb; cp data/mqnew/重复件.bin $D/重复件.bin
cd $R; python3 - <<'P'
import json
n=json.load(open('/tmp/lv/data/麦丘村/整平.json'));g=n['大门'][49];g['不做']=g.pop('拿掉')
n['不装门扇的大门']=[{'号':i,'中':p} for i,p in zip([7,12,22,25,50,52,55],[[7472.58,8562.06]]+n['不装门扇的大门'])]
import math
for q in n['不装门扇的大门']:
    G=n['大门'][q['号']];f=G['朝街'];b=[c for c in n['车位'] if math.dist(c['中心'],q['中'])<5 and abs(c['高']-G['地高'])<1]
    q['门线到车位底']=round(max([max(-((x-q['中'][0])*f[0]+(y-q['中'][1])*f[1]) for x,y in c['外圈']) for c in b] or [0]),2);print(q)
json.dump(n,open('整平的地/Godot/整平/麦丘村/整平.json','w'),ensure_ascii=False,separators=(',',':'))
P
$PY /tmp/x/gates4.py > /tmp/w/g4.txt 2>&1 & $PY /tmp/x/gates2.py > /tmp/w/g2.txt 2>&1; $PY 整平的地/程序/院门表.py | cut -c1-200; wait; tail -2 /tmp/w/g4.txt
