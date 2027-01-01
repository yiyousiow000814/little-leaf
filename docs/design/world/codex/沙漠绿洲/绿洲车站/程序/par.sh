cd /tmp/t/gdp; G=/opt/gd/Godot_v4.6.3-stable_linux.x86_64
for r in "$@";do (timeout 50 $G --headless --fixed-fps 60 -s walk.gd -- $r > w_$r.log 2>&1)& done; wait; for r in "$@";do grep -v "leaked\|Leaked\|   at:\|Pages\|Godot\|^$" w_$r.log|cut -c1-200|head -20;done
