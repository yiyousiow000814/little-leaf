# bash one.sh 名字 机位…：算模型、环境、走一遍、拍照
export TUN=$1; shift; mkdir -p ../t/$TUN/gd/公路隧道/$TUN; L=../log/$TUN.log
python3 mod.py > $L 2>&1 && flock /tmp/lib.lock python3 lib.py >> $L 2>&1 && python3 env.py >> $L 2>&1; python3 site_.py >> $L 2>&1; python3 leak.py >> $L 2>&1; python3 near.py >> $L 2>&1; python3 seg.py >> $L 2>&1
grep "漏光\|有洞\|洞里 \|最近\|米 右\|洞身_\|互相\|陷进\|叠在\|挡路\|Error" $L | sed "s/^/$TUN /"
touch /tmp/t_$TUN; bash go.sh "$@" 2>&1 | grep -A3 "SCRIPT\|SHADER\|KeyError\|Traceback"; for a in "$@"; do [ ../t/$TUN/gd/图_$a.png -nt /tmp/t_$TUN ] || echo "$TUN 照片没有更新 $a"; done; python3 walk.py
(cd ../t/$TUN/gd; timeout 60 /opt/gd/Godot_v4.6.3-stable_linux.x86_64 --headless --path . -s res://环境/走.gd 2>&1 | grep "走 \|ERROR" | sed "s/^/$TUN /")
