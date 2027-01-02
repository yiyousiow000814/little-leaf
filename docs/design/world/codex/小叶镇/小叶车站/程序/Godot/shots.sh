# bash shots.sh 场景 时刻 出图.jpg 镜头…：两批一起拍，再拼成一张看
cd /tmp/t/gdc; S=$1; H=$2; O=$3; shift 3; T=调; [ "$H" = 白天 ] && python3 tune.py || { python3 tune.py $H; T=$H; }
n=$#; h=$(( (n+1)/2 )); a=("${@:1:$h}"); b=("${@:$((h+1))}")
go(){ timeout 280 xvfb-run -a -s "-screen 0 1600x900x24" /opt/gd/Godot_v4.6.3-stable_linux.x86_64 --audio-driver Dummy --fixed-fps 60 --rendering-driver opengl3 -s shot.gd -- $S "$@" 无人 > r_$1.log 2>&1; grep -A3 "SHADER ERR\|SCRIPT ERR" r_$1.log | head; }
go "${a[@]}" & [ ${#b[@]} -gt 0 ] && go "${b[@]}" & wait
python3 - $T $O "$@" <<'P'
import sys;from PIL import Image
T,O,*L=sys.argv[1:];c=2 if len(L)>1 else 1;im=Image.new('RGB',(800*c,450*((len(L)+c-1)//c)))
for i,n in enumerate(L):im.paste(Image.open(f'试_{T}_{n}.png').convert('RGB').resize((800,450),Image.LANCZOS),(i%c*800,i//c*450))
im.save(O,quality=90)
P
