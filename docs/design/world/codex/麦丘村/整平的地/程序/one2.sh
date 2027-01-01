# one2.sh 地方 ：从 exp 的数据做到模型
cd /tmp/lv; p=$1; [ "$(tail -1 rl/$p.log)" = 0 ] || exit 1
cp data/$p/整平.json sv/$p.json
(timeout 900 python3 edge.py $p && timeout 900 python3 stairs.py $p && python3 ponds.py $p && python3 guard.py $p && timeout 1500 python3 mesh.py $p) > rb/$p.log 2>&1; echo $? >> rb/$p.log
