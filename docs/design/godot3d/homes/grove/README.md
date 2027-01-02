# 小叶片树冠 · 12 月 29 日

对应 #740 的 `995fb006`，检查第一组第 1 项。以下均为 Godot Forward+ 的游戏截图，分辨率 1200 × 750。左图保留本轮开始时的画面，右图包含同步完成的世界光照和阴影调整。各组相机位置、视向和视角固定。天空不同，不能单独据此比较叶色。

| 地点 | 调整前 | 调整后 |
| --- | --- | --- |
| 枫林城北 (24960, 5976) | ![](before-maple.jpg) | ![](maple.jpg) |
| 小叶镇东 (9822, 7131) | ![](before-leaf.jpg) | ![](leaf.jpg) |
| 石滩东 (2226, 8613) | ![](before-shingle.jpg) | ![](shingle.jpg) |
| 枫林城河边 (24658, 6105) | ![](before-river.jpg) | ![](river.jpg) |
| 枫林城沿岸 (24650, 6120) | ![](before-river_high.jpg) | ![](river_high.jpg) |

| 星川 (24950, 10206) | 全图 | 独立场景 |
| --- | --- | --- |
| 两个入口共用叶片。地方光照、树形变体和树冠朝向仍由各自场景控制。 | ![](star.jpg) | ![](star_scene.jpg) |

## 树种和距离

- 城内外共用叶片、风和按树冠半径与树高归一化的方法。保留各地的枝干、果实及颜色，古树使用精灵森林的根系。竹、棕榈、椰枣、香蕉和冷杉保留自身的长叶、针叶或扇叶形状。雪线南段沿树根位置渐变。
- 全图沿用原有的 136 米树群分块，按树群包围盒距离在 61 米内进入精细层，78 米外退出，复用实例变换和缓存模型。只给近处树群增加投影。全图叶片和阴影会增加绘制量，未做单机独占帧率测试。
- 枫林城保留河边的原木和每根枝条的颜色，在原木载入时挂上叶簇，随木段一同卸载。旧树冠不再加载。848 个枝头在 4 毫米容差内逐个匹配，无重复。路边物件库的旧折面树也已替换，保留原树高、半径和安装角度。
- [车坊让位清单](workshops.csv) 按车坊门面方向、实际屋檐和院子铺地，在全图和地方独立场景中同时隐藏 17 棵冲突树。20057 六棵、20058 十一棵、13330 零棵。没有移动房屋或改动地图数据，地图可据表同步。13677 屋后两棵属于沿路物件库，位置为 (3298.90, 10870.37) 和 (3305.84, 10885.95)，保留原位。

| 树木避让后的 20058 | 13677 屋后沿路树 |
| --- | --- |
| ![](20058.jpg) | ![](13677.jpg) |

## 复核

[日志](checks.txt) 包括 57 地区加载和退出、全图树种两级模型、村落果树及野树模型、河岸枝头唯一性、过境设施与物件模板。计时包含加载和等待，不能解释为每帧耗时。

从仓库根目录在 PowerShell 运行，使用 Godot 4.6.3。

```powershell
$here = Join-Path $PWD 'docs/design/godot3d/homes/grove'
$env:GROVE_OUT = Join-Path $env:TEMP 'LittleLeafGroveReview'
godot --headless --path game --script "$here/GroveCheck.gd"
godot --headless --path game --script res://terrain/crossings/check.gd
godot --path game --resolution 1200x750 --rendering-method forward_plus --script "$here/GroveTest.gd"
godot --path game --resolution 1200x750 --rendering-method forward_plus --script "$here/GroveTest.gd" -- --star
```
