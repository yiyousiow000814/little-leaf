# 全部重做：模型、软影、一件一件的 glb、场景、导入。bash build.sh
cd /tmp/k; python3 bake.py 12 2>&1 | tail -1 && python3 export.py /tmp/pk | tail -2
export HOME=/tmp/pkhome; cd /tmp/pk; G=/tmp/gd/Godot_v4.6.3-stable_linux.x86_64; $G --headless --path . --script mkleaf.gd 2>&1 | grep -i error; timeout 110 $G --headless --path . --import 2>&1 | grep -iE "error" | head -5; echo 导入完
