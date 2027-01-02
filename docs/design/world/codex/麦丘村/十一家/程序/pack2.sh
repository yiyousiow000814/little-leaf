# pack2.sh 目标文件夹 编号…：干净项目里导入、试门、试走，再把成品、图纸、图、说明、程序放进目标文件夹
cd /tmp/w; O="$1"; shift; bash stage.sh "$@"; export HOME=/tmp/n/h; G=/opt/godot/Godot_v4.6.3-stable_linux.x86_64
timeout 400 $G --headless --path /tmp/pk --import 2>&1 | grep -iE "error" | head
declare -A DP=([11057]=10.1 [11058]=9.8 [11059]=9.5 [11060]=11.6 [11061]=6.8 [11062]=9.1 [11063]=9.1 [11064]=7.1 [11065]=10.0 [11067]=11.0 [13607]=12.5); mkdir -p /tmp/v/chk
for h in "$@"; do echo "$h ${DP[$h]}"; done | xargs -P 3 -L1 bash -c 'bash pktest.sh $0 $1 > /tmp/v/chk/$0.txt'
rm -rf "$O"; M="$O/模型/maiqiu_houses"; mkdir -p "$M" "$O/图" "$O/要拿掉的旧件" "$O/程序/测试"
cp -r /tmp/pk/maiqiu_houses/day "$M/"; cp /tmp/pk/maiqiu_houses/{house_day.gd,living.gd,swallows.gd,chimney_steam.tscn} "$M/"
for h in "$@"; do mkdir -p "$M/house_$h" "$O/图纸/$h"; cp /tmp/pk/maiqiu_houses/house_$h/*.glb /tmp/pk/maiqiu_houses/house_$h/*.tscn "$M/house_$h/"
 cp sheets$h/* x$h/尺寸.json "$O/图纸/$h/"; (cat /tmp/v/chk/$h.txt; echo; if grep -q "ERROR\|少了" /tmp/v/chk/$h.txt; then echo 打开时有报错，见上面; else echo "已在空的 Godot 4.6.3 项目里打开这一包，没有报错"; fi) > "$O/图纸/$h/检查.txt"
 cp /tmp/n/outv/${h}_q.jpg "$O/图/${h}_正面_游戏画面.jpg"; cp things_$h.json cfg_$h.py "$O/程序/"; done
cp /tmp/v/all.jpg "$O/图/十一家_总览_游戏画面.jpg"; cp drop/*.json "$O/要拿掉的旧件/"
Q="$O/程序"; cp mkroofg.py roofg.py mkxh.py xh_body.py xh.py xlib.py xwall.py things.py things2.py rooms.py fur.py ao_house.py stone.py mkg.py par.sh go.sh gort.py gort.sh site.py gsite.sh slicer.py gsheets.py sheets.py stage.sh pktest.sh pack2.sh mkdoc.py vs.sh shotsg.sh areas.py yardprep.py clipyard.py left.py left2.py mkdrop.py 线.json "$Q/" 2>&1
cp {town,items,roof82,head,h82,h82x,vkit,v_an,leaf_in,hgt,putopen,gapchk,tex,an,dckit,leaf,scn,town_ground,vk2}.py "$Q/" 2>/dev/null; cp -r xtex "$Q/"; cp /tmp/mq/麦丘村.json "$Q/"
cp /tmp/gt/{gortho.gd,gortho.tscn,gsite.gd,gsite.tscn,mqtest.gd,mqtest.tscn,test.gd,hs.gd} /tmp/pk/pkshot.* /tmp/n/g9/night/mqnew.gd "$Q/测试/" 2>/dev/null; rm -f "$Q"/测试/*.uid
python3 mkdoc.py "$O"
