# 落羽村 20 号巷，12309–12316 门前

[改前](paving-before.jpg) · [同机位近看](paving.jpg) · [沿街弯道](between.jpg) · [回望上坡](uphill.jpg) · [宅前路缘](entry.jpg) · [石条收边](seam.jpg) · [日落](evening.jpg) · [六台相机](poses.json)

## 范围

依照 #740 的 `f26bba9460cd2b59f3e03df3bc123d21b6a07e30`，核对落羽村说明、村地图、共用材料和铺法。20 号巷宽 4.2 米，沿中心线第 24–144 米覆盖八户。起止点约 (6486.82, 7053.63) 和 (6574.37, 7120.01)。两端分别用 8 米、4 米渐变。路和屋子位置、标高、门前台阶、车位、地块及碰撞未改动。

- 村里的浅色碎石按 3 米一铺，石粒用 14 厘米以下大小，压实的轮迹稍淡，边缘留较粗砂砾。共用乡村铺法写了中央长草，落羽村说明另写了路和铺地不长草，这段按当地说明保留整片无草路面。
- 人行道以约 0.8 × 0.4 米的浅石板错缝铺，按每侧已有的路缘分别量弧长，经过车道口时随原来坡度延续。每块长度有变化，缝口两侧做约 2 厘米软边。凹凸为材质法线，未另叠一层面。
- 21 号路在 (6550.4, 7113.6) 接进来。20 号巷在原有柏油交界两端各留 0.4 米齐平石条。共用路口的柏油只在 20 号车道宽度内加细砂，横向距中心 1.3–2.1 米渐隐，不延伸到支路。
- 地面低档保留砖缝与碎石颜色，中档增加缝深及逐块石色，高档增加大片色调起伏。未在本子项做性能测量。

## 验证

实际 Godot 4.6.3、Forward+、高画质、1920 × 1080，核看了上列六张实拍。另有同时施工中的室内和树篱，不在本段铺装验收范围。静帧无法覆盖动态闪烁。

在游戏读入相同记录后，将新材质和原材质的面按原顺序合回。碎石 1,322 面、人行道 1,793 面、路缘及侧壁 1,952 面、路口 155 面，共 5,222 面的顶点坐标、法线和颜色逐字节一致。旧麦丘 26 号巷 4,653 面回归通过。两份材质独立，只共用细砂纹理。

仓库根目录执行。重建需上述地图提交、NumPy 和 SciPy。实拍前将本目录的 poses.json 复制到独立目录，将 CAFE_OUT 设为该目录。

```sh
python -B -X utf8 tools/country/lane20.py
godot --headless --path game --script "$PWD/docs/design/godot3d/homes/streets/luoyu/lane/verify.gd"
godot --headless --path game --script "$PWD/docs/design/godot3d/homes/streets/mai/lane/verify.gd"
godot --path game --rendering-method forward_plus --resolution 1920x1080 --fixed-fps 60 --script "$PWD/tools/country/street_visit.gd" -- --quality=high
```
