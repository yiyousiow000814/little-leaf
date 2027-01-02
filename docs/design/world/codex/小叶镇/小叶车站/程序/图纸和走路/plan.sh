# 图纸底图四份同时画：bash plan.sh 站id
cd /tmp/t/gds; for i in 0 1 2 3; do timeout 115 xvfb-run -a /opt/gd/Godot_v4.6.3-stable_linux.x86_64 --fixed-fps 60 --rendering-driver opengl3 -s plan.gd -- $1 $i 4 > p_$i.log 2>&1 & done; wait; grep -h "SCRIPT ERR\|ERROR: Cond" p_?.log | head -3; ls 图_$1_*.png | wc -l
