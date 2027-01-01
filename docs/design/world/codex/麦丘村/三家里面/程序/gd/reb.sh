cd /室内/gd/p; G="/室内/gd/Godot_v4.6.3-stable_linux.x86_64 --audio-driver Dummy"; rm -f /室内/gd/reb_done
timeout 300 $G --headless --path . --import > /室内/gd/li_all 2>&1
for q in "11051 S1,S2,S3,S4" "11051 S5,S6,K1" "11084 T1,T2,T3,T4" "11082 R1,R2,R3" "11082 R4,R5,R6"; do set -- $q; HID=$1 ROOMS=$2 timeout 500 xvfb-run -a $G --rendering-method gl_compatibility --path . -s build2.gd > /室内/gd/rb_$1_${2%%,*} 2>&1; date +%T; done
echo ok > /室内/gd/reb_done
