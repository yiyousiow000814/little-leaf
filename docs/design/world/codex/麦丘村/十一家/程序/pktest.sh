export HOME=/tmp/n/h VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
timeout 100 /opt/godot/Godot_v4.6.3-stable_linux.x86_64 --headless --path /tmp/pk res://mqtest.tscn -- $1 $2 2>&1 | grep -v "^$\|Godot Engine" | head -40
