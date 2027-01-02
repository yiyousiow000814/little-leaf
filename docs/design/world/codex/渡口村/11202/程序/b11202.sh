# 出模型、装进 /tmp/f2 、导入，再拷进旧版游戏 /tmp/ll3
cd /tmp/w; HID=11202 PYTHONPATH=/tmp/gx/pylib timeout 500 /tmp/gt/v/bin/python xh.py > xt.log 2>&1; grep -A12 "Traceback" xt.log; grep "总三角\|石阶" xt.log
python3 mkg.py 11202 || exit; D=/tmp/f2/maiqiu_houses/house_11202; rm -rf $D; cp -r /tmp/gt/maiqiu_houses/house_11202 $D; sed -i 's#res://maiqiu_houses/house\.gd#res://maiqiu_houses/house_day.gd#g' $D/house_11202.tscn
python3 /tmp/w/fin11202.py
[ -f /tmp/f2/project.godot ] || printf 'config_version=5\n[application]\nconfig/name="f2"\nconfig/features=PackedStringArray("4.6")\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n' > /tmp/f2/project.godot
HOME=/tmp/gx/home timeout 200 /tmp/gd/Godot_v4.6.3-stable_linux.x86_64 --headless --path /tmp/f2 --import > imp.log 2>&1; grep -i "error" imp.log | head -5
G=/tmp/ll3/game; rm -rf $G/maiqiu_houses; cp -r /tmp/f2/maiqiu_houses $G/; cp /tmp/f2/.godot/imported/* $G/.godot/imported/; grep -A1 "^leaves\|world_pos" $D/house_11202.tscn | head
