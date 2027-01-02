cd /tmp/ll3; export HOME=/tmp/gdhome
exec timeout 20000 xvfb-run -a -s "-screen 0 1700x1100x24" /tmp/gd/Godot_v4.6.3-stable_linux.x86_64 --path game --audio-driver Dummy --rendering-method gl_compatibility --rendering-driver opengl3 --resolution 1360x800 --script ../tools/country/street_look4.gd -- $1 /tmp/g/v serve --quality=medium > /tmp/g/serve.log 2>&1
