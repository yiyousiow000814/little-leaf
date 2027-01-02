# 后坡楼梯与 96 处地面复测

按 [#740 的通行说明](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/共用/好走的地面.md) 重查 #765。未全图换高，没有移房、移路，也没有向西湾村高架下填土。

|位置|本轮处理|沿实际楼梯往返|
|---|---|---|
|渡口村 11219|将原有 3 段连续 18 级拆分为 6 跑，每跑 9 级，高 17 厘米，进深 30 厘米。中间休息平台 1.2 米。扶手在平台转为水平。|每方向 650 次推进，最大步差 0.1701 米以内。|
|西湾村 11495|长椅留在原位。上段靠坡、下段避开路边旧栏，共 15 级，分为 7 级和 8 级。每级高 16.68 厘米，进深 30 厘米。中间平台宽 2.74 米、深 1.2 米。护栏旁 [9 个局部地形点](bench.csv) 下切，并补阶梯挡墙。|每方向 176 次推进，最大步差 0.1671 米以内。|

|渡口村|西湾村|
|---|---|
|![渡口村](11219.jpg)|![西湾村](11495.jpg)|

两条路线用 0.58 米宽的测试胶囊，步差超 0.24 米即失败。另复测[全部 14 栋后坡](../terraces/README.md)的 23 段平台、挡墙、护栏碰撞，142 项通过。两条楼梯以外仅查平台边缘和挡墙，未走遍各栋庭院。西湾上层路边仍可见陡坡。照片均取自 Godot 世界场景。

## 交给地图复核

[96 个点的分层复测](point_results.csv)沿用 #740 的原始坐标与参考值，优先加载雾泉乡。原始地面与参考高度差超过 1 米的有 93 个。定位到对应楼板、站台或铺面可改变结果。以原表最近房屋或道路的参考高度为起点调用游戏脚下探测，差值超过 1 米的有 52 个，雾泉乡 16、西湾村 17、云端城市 7，其他 12。先核对雾泉乡药草石阶 (23025, 6849)、2381 号房周围 (22731, 7143) 和 (22731, 7149)。

脚下探测只在参考面附近捕捉物理表面，未命中则返回地形。原表选点可能在屋外、桥下或岩壁侧面。差值是复查依据，不能直接当作应填土量或通行失败数。96 点未作逐条行走与横坡验收。整图新地面、云端和雪山的门阶以及雾泉乡临空走道仍需接着做。

## 复测方法

仓库根目录运行，使用 Godot 4.6.3。驱动渲染时关闭逐帧出图，仍加载实际场景和碰撞面。

```powershell
$env:CAFE_OUT = Join-Path $env:TEMP LittleLeafWalkNext
New-Item -ItemType Directory -Force -Path $env:CAFE_OUT
git show e3ac664ec3fbb3d96a22d63b2249e707f51d8e19:docs/design/world/codex/共用/好走的地面_Codex地面要改的.csv | Set-Content "$env:CAFE_OUT/points96.csv" -Encoding utf8
godot --path game --rendering-method forward_plus --disable-render-loop --resolution 360x220 --disable-vsync --script "$PWD/tools/country/walknext.gd"
godot --headless --path game --script "$PWD/tools/country/terraces.gd"
godot --headless --path game --script "$PWD/tools/country/terraces_walk.gd"
godot --path game --resolution 960x600 --rendering-method forward_plus --disable-vsync --fixed-fps 30 --script "$PWD/tools/country/terraces_detail.gd" -- --hour=14 --quality=high
```
