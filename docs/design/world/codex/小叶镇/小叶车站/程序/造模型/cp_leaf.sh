# 小叶：拷模型、写镜头、拼场景。bash cp_leaf.sh
cd /tmp/t/leafout; cp m/*.glb ../gdc/src_leaf/; cp 动/*.glb ../gdc/src_leaf/lift/ 2>/dev/null; cp pack.json signs.json lift_move.json ../gdc/src_leaf/ 2>/dev/null; cp m3/*.glb ../gdc/src_leaf/ 2>/dev/null; cd ../gdc; [ -f mkshot_leaf.py ] && python3 mkshot_leaf.py; bash b_leaf.sh
