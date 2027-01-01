cd /tmp/t/gds; G=/opt/gd/Godot_v4.6.3-stable_linux.x86_64; rm -f 看_*.jpg; timeout 110 xvfb-run -a -s "-screen 0 1600x900x24" $G --fixed-fps 60 --rendering-driver opengl3 -s shot.gd -- "$@" > s.log 2>&1; grep "ERR" -A4 s.log | head -20 | cut -c1-240
python3 -c "
from PIL import Image,glob
" 2>/dev/null
python3 - <<'P'
import glob
from PIL import Image
f=sorted(glob.glob('/tmp/t/gds/看_*.jpg'));o=Image.new('RGB',(1920,540*((len(f)+1)//2)))
for i,n in enumerate(f):o.paste(Image.open(n).resize((960,540)),(i%2*960,i//2*540))
o.save('/tmp/t/l.jpg');print(f)
P
