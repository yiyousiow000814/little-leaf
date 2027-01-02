# TUN=名字 bash go.sh 机位…
set -e; G=/opt/gd/Godot_v4.6.3-stable_linux.x86_64; TUN=${TUN:-环林公路_2739}; export TUN; O=/home/user/tn/t/$TUN/out; W=/home/user/tn/t/$TUN/gd
mkdir -p $W/公路隧道/$TUN/模型 $W/环境; cp -ru /home/user/tn/gd/公路隧道/共用 $W/公路隧道/; cp -ru /home/user/tn/gd/{house_11082,zhima,project.godot} $W/; cp -u /home/user/tn/gd/环境/* $W/环境/
for f in $O/*.glb; do n=$(basename $f); [ $n = 环境.glb ] && { cmp -s $f $W/环境/$n || cp $f $W/环境/; continue; }; cmp -s $f $W/公路隧道/$TUN/模型/$n || cp $f $W/公路隧道/$TUN/模型/; done
cp $O/{零件.bin,零件.json,碰撞.bin,草.bin,灯.json,尺寸和位置.json} $W/公路隧道/$TUN/; cmp -s $O/牌子.png $W/公路隧道/$TUN/牌子.png || cp $O/牌子.png $W/公路隧道/$TUN/; cp $O/树.bin $W/环境/
python3 /home/user/tn/mk/cams.py "$@"; cd $W
timeout 110 $G --headless --path . --import > imp.log 2>&1 || true; grep -E "Parse Error|SHADER ERROR|ERROR" -A2 imp.log | head -20 || true
timeout ${TO:-100} xvfb-run -a -s "-screen 0 ${SZ:-1600x900}x24" $G --path . --resolution ${SZ:-1600x900} --rendering-driver opengl3 res://环境/测试.tscn > run.log 2>&1 || true; grep -E "ERROR" -A3 run.log | grep -v -i "alsa\|status < 0" | head -20 || true
