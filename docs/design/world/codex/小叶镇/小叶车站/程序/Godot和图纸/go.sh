# go.sh id g_目录 灯 ：拷零件、写设定、拼场景
cd /tmp/t/gds;I=$1;G=/opt/gd/Godot_v4.6.3-stable_linux.x86_64;mkdir -p src_$I/lift;cp ../$2/m/*.glb src_$I/;cp ../$2/动/*.glb src_$I/lift/;cp ../$2/*.json src_$I/
cp story/路灯/第二版/模型/$3.glb src_$I/;[ -f src_$I/件_盲道砖_30厘米.glb ]||cp ../gdp/src/件_盲道砖_30厘米.glb src_$I/
[ -f src_$I/件_碎石一段_6.2米.glb ]||cp ../g_leaf/m/件_碎石一段_6.2米.glb src_$I/
rm -rf terrain/stations/$I/mesh;python3 mkcfg_$I.py&&timeout 110 xvfb-run -a $G --fixed-fps 60 --rendering-driver opengl3 -s build.gd -- $I 2>&1|grep "ERR\|存\|rror"|head
