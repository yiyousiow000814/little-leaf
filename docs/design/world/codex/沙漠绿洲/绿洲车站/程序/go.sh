cd /tmp/t/gdp; cp ../g_oas/m/*.glb src/; cp ../g_oas/动/*.glb src/lift/; cp ../g_oas/pack.json ../g_oas/oas_ground.json ../g_oas/lift_move.json src/; python3 mkcfg.py; G=/opt/gd/Godot_v4.6.3-stable_linux.x86_64
timeout 60 $G --headless -s build.gd 2>&1 | grep "ERR\|存"; 
