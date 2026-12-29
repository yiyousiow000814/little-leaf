# 树冠拨叶与垂藤

依据 #740 的 e3ac664e，读取古树/屋子/树冠里/叶门.json。52 个位置，41 道枝叶，11 道垂藤。按原数据生成 114 根母枝、3,667 根细枝及小杈、232 条藤、1,788 组侧面叶群。共 327,913 片叶，按门独立加载。静止叶团也有支枝，悬藤上方新增承托枝，未移动原门位。

## 整图第一人称

| 位置 | 门前 | 接近 | 门心 | 经过后 |
|---|---|---|---|---|
| 1 | ![](world1--3.25.jpg) | ![](world1--0.80.jpg) | ![](world1-0.00.jpg) | ![](world1-1.60.jpg) |
| 42 | ![](world42--3.25.jpg) | ![](world42--0.80.jpg) | ![](world42-0.00.jpg) | ![](world42-1.60.jpg) |

沿局部朝向平移相机，非贴地自动导航。两处附近有台阶，1 号经过门心时有叶尖靠近镜头，42 号向后外推 3.25 米的视点进入树干。应按实际弯道和坡度继续核对，白色光球也需要调暗。复拍用下方相同的图形命令，把脚本文件名换成 bough_gates_world.gd。

## Godot 独立场景

下列为 1.51 米机位，棕色板仅用来对照路宽和投影，背景留空。固定相机，模拟沿路径穿过的另一观察点。两侧高 1.1 米的挡墙在物理层 8，中间枝叶不设碰撞。只给出叶门局部效果。

| 位置 | 未拨开 | 停留 | 离开后 |
|---|---|---|---|
| 1 号枝叶 | ![](1-0.jpg) | ![](1-62.jpg) | ![](1-244.jpg) |
| 42 号垂藤 | ![](42-0.jpg) | ![](42-62.jpg) | ![](42-244.jpg) |

## 复测

[逐处记录](gates.csv)。52 处逐处加载，按每秒 1.4、3、5 米以及左右偏移 0.2 米和正中，正反两方向合计 936 趟。每趟均触发分拨。另在门心停留 1 秒，检查响应枝梢、速度倍率 0.70/0.85 及镜头系数。离开 9 秒后，各处最大剩余横移 0.00074 米。检查的是运动与回弹，未逐片计算人体遮挡，也未做性能或音频听感验收。

供第一人称路线读取 speed_scale。手势、镜头距离和环境声恢复只是接口，目前没有角色抬手、第三人称镜头或鸟声接线。落叶和近场轻刷声由本模块触发。保留现有投影和全局光照。

```powershell
python tools/country/bough_gates.py
$env:CAFE_OUT = (New-Item -ItemType Directory -Force "$env:TEMP/LeafGates").FullName
& $godot --headless --path game --script ../tools/country/bough_gates_test.gd
& $godot --path game --resolution 768x432 --disable-vsync --rendering-method forward_plus --fixed-fps 30 --script ../tools/country/bough_gates_check.gd -- --hour=14 --quality=high
```
