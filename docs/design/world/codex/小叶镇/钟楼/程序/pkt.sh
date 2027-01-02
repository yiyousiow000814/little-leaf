# 空的项目：bash pkt.sh walk | bash pkt.sh shots <json>
J=$(realpath -m "${2:-x}")
export HOME=/tmp/pkhome; cd /tmp/pk; G=/tmp/gd/Godot_v4.6.3-stable_linux.x86_64
if [ "$1" = walk ]; then timeout 110 $G --headless --path . --fixed-fps 60 --script test.gd -- walk 2>&1 | grep -v "^$\|^Godot Engine"|head -40
else timeout 170 xvfb-run -a -s "-screen 0 2400x1800x24" $G --path . --audio-driver Dummy --rendering-driver opengl3 --script test.gd -- shots $J 2>&1 | grep -iE "error|拍好|at:"|sort|uniq -c|head -12; fi
