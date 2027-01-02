# TUN=名字 bash go.sh 角度…：把模型放进测试项目，拍照。只印出错的和没更新的照片
set -e; cd "$(dirname "$0")"; G=${GODOT:-/opt/gd/Godot_v4.6.3-stable_linux.x86_64}; export TUN=${TUN:-高速_6330} GD=${GD:-工作目录/高速/gd}; O=${TNOUT:-工作目录/高速/out/}$TUN; W=$GD; S=$W/高速隧道/$TUN
mkdir -p $S/模型; for f in $O/*.glb; do n=$(basename $f); t=$S/模型/$n; [ $n = 环境.glb ] && t=$W/环境/$n; cmp -s $f $t || cp $f $t; done
for n in 碰撞.bin 草.bin 植物.bin 灯.json 尺寸和位置.json 牌子.png; do cmp -s $O/$n $S/$n || cp $O/$n $S/; done; for n in 树.bin 环境植物.bin 环境草.bin 环境路灯.json; do [ -f $O/$n ] && cp $O/$n $W/环境/; done
python3 cams.py "$@"; cd $W; touch /tmp/t0_$TUN
timeout 110 $G --headless --path . --import > /tmp/imp.log 2>&1 || true; grep -E "Parse Error|SHADER ERROR|SCRIPT ERROR" -A2 /tmp/imp.log | head -20 || true
timeout ${TO:-110} xvfb-run -a -s "-screen 0 ${SZ:-1600x900}x24" $G --path . --resolution ${SZ:-1600x900} --rendering-driver opengl3 res://环境/测试.tscn > /tmp/run.log 2>&1 || true; grep -E "ERROR" -A3 /tmp/run.log | grep -v -i "alsa\|status < 0" | head -20 || true
for a in "$@"; do [ 图_$a.png -nt /tmp/t0_$TUN ] || echo "照片没有更新 $a"; done
