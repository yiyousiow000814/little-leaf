cd /tmp/w; python3 mkxh.py && HID=$1 timeout 400 python3 xh.py > x$1.log 2>&1; grep -A8 Traceback x$1.log | cut -c1-300; grep "总三角" x$1.log; python3 mkg.py $1

timeout 200 /opt/godot/Godot_v4.6.3-stable_linux.x86_64 --headless --path /tmp/gt --import 2>&1 | grep -i "error" | head -5
