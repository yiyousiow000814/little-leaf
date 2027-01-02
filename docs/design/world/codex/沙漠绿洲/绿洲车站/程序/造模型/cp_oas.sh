# 绿洲：拷模型、写镜头、拼场景。bash cp_oas.sh
cd /tmp/t/oasout; cp m/*.glb ../gdc/src_oasis/; cp 动/*.glb ../gdc/src_oasis/lift/; cp 碰撞.glb pack.json keep.json lift_move.json ../gdc/src_oasis/; cd /tmp/t; python3 far_glb.py gdc/src_oasis .35 月台_一 月台_二 月台_三 宽台阶和坡道 院子和广场的地面 铁轨; python3 far_glb.py gdc/src_oasis .25 土墙 土桥楼梯和电梯塔 木柱和木梁 布棚 土桥的木格和门; cd gdc; python3 mkshot_oas.py; bash b_oas.sh
