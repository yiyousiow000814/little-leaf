cd /tmp/t/gds; I=$1;shift;G=/opt/gd/Godot_v4.6.3-stable_linux.x86_64
for r in "$@";do (timeout 50 $G --headless --fixed-fps 60 -s walk.gd -- $I $r > w_$r.log 2>&1)& done; wait; for r in "$@";do grep -v "leaked\|Leaked\|   at:\|Pages\|Godot\|^$" w_$r.log|cut -c1-200|grep "通\|挡\|漏\|停\|碰"|tail -40;done
