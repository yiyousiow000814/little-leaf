# 绿洲：拷模型、写镜头、拼场景。bash cp_oas.sh
cd /tmp/t/oasout; cp m/*.glb ../gdc/src_oasis/; cp 动/*.glb ../gdc/src_oasis/lift/; cp 碰撞.glb pack.json keep.json lift_move.json ../gdc/src_oasis/; cd ../gdc; python3 mkshot_oas.py; bash b_oas.sh
