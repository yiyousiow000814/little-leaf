# 几家一起做，最多三家同时；最后导入一次
cd /tmp/w; python3 mkxh.py
one(){ HID=$1 timeout 560 python3 xh.py > x$1.log 2>&1; python3 mkg.py $1 >/dev/null; cp things_$1.json x$1/东西说明.json; echo "$1 错 $(grep -c Traceback x$1.log) $(grep -a 总三角 x$1.log)"; }
export -f one; printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'one {}'
timeout 200 /opt/godot/Godot_v4.6.3-stable_linux.x86_64 --headless --path /tmp/gt --import 2>&1 | grep -i "error" | head -5
