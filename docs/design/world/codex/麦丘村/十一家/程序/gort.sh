cd /tmp/w; python3 gort.py $1; export HID=$1 HOME=/tmp/n/h VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
timeout 200 xvfb-run -a /opt/godot/Godot_v4.6.3-stable_linux.x86_64 --path /tmp/gt --audio-driver Dummy --rendering-method gl_compatibility res://gortho.tscn 2>&1 | grep "ERROR" | head; ls ort$1 | wc -l
