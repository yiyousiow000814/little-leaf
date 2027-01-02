# stage.sh HID…：把成品放进一个干净的 Godot 项目 /tmp/pk（只有要交出去的文件），导入，开关门，走路
P=/tmp/pk/maiqiu_houses; G=/tmp/gt/maiqiu_houses; mkdir -p $P/day
fix(){ sed -e 's#res://look/#res://maiqiu_houses/day/#g' -e 's#res://maiqiu_houses/materials/anime_color.gdshaderinc#res://maiqiu_houses/day/anime_color_room.gdshaderinc#g' -e 's#res://maiqiu_houses/materials/#res://maiqiu_houses/day/#g' -e 's#res://maiqiu_houses/house\.gd#res://maiqiu_houses/house_day.gd#g' "$1" > "$2"; }
fix $G/house.gd $P/house_day.gd; for f in living.gd swallows.gd chimney_steam.tscn; do fix $G/$f $P/$f; done
for f in surface.gdshader leaf.gdshader sway.gdshader room.gdshader steam.gdshader coat_house.gdshaderinc; do fix $G/materials/$f $P/day/$f; done
fix $G/materials/anime_color.gdshaderinc $P/day/anime_color_room.gdshaderinc
for f in clear.gdshader rail_shadow.gdshader day.gd anime_color.gdshaderinc 颜色.gdshaderinc; do fix /tmp/gt/look/$f $P/day/$f; done
for h in "$@"; do rm -rf $P/house_$h; mkdir -p $P/house_$h; cp $G/house_$h/*.glb $P/house_$h/; fix $G/house_$h/house_$h.tscn $P/house_$h/house_$h.tscn; done
cp /tmp/gt/mqtest.gd /tmp/gt/mqtest.tscn /tmp/gt/test.gd /tmp/gt/project.godot /tmp/pk/
# 玻璃原来用 765 的 res://town/relative.gdshaderinc；房子的墙不用它，玻璃也不用，免得少了文件打不开
sed -i -e '/relative\.gdshaderinc/d' -e '/relative_clip/d' $P/day/clear.gdshader
