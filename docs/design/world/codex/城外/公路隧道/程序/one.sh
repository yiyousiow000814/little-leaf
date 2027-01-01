# bash one.sh 名字 机位…：算模型、环境、走一遍、拍照
export TUN=$1; shift; mkdir -p ../t/$TUN/gd/公路隧道/$TUN; L=../log/$TUN.log
python3 mod.py > $L 2>&1 && python3 env.py >> $L 2>&1; python3 site_.py >> $L 2>&1
grep "互相\|陷进\|叠在\|挡路\|Error" $L | sed "s/^/$TUN /"
bash go.sh "$@" 2>&1 | grep -A3 "SCRIPT\|SHADER"; python3 walk.py
(cd ../t/$TUN/gd; timeout 60 /opt/gd/Godot_v4.6.3-stable_linux.x86_64 --headless --path . -s res://环境/走.gd 2>&1 | grep "走 \|ERROR" | sed "s/^/$TUN /")
