cd /tmp/t/gdc; rm -rf terrain/stations/forest/mesh; python3 mkcfg_forest.py && timeout 115 xvfb-run -a /opt/gd/Godot_v4.6.3-stable_linux.x86_64 --fixed-fps 60 --rendering-driver opengl3 -s build.gd -- forest 2>&1 | grep "存\|SCRIPT ERR\|SHADER ERR"
# 材质里不留跟默认一样的光和画面参数，去掉它们，以后只改共用的那一份就够
sed -i -E '/^shader_parameter\/(q_[a-z]+|lit_k|shade_sky|shade_low|shade_side|sun_k|day_sky|exposure|aces) = /d' terrain/stations/forest/material/*.tres
