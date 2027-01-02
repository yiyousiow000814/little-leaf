# 鹿鸣原 · 公共建筑与鹿影塔

以 #740 的 `ca22c245` 为准。图片来自 Godot 4.6.3 的鹿鸣原场景，1280 × 800，游戏镜头原图。

## 鹿鸣大殿

[白天正面](Hall.jpg) · [天井和草顶](Crown.jpg) · [庭院](HallGarden.jpg) · [没扫走的叶子](SweptLeaf.jpg) · [火塘](HallHearthNight.jpg)

![夜里的木柱、挂饰、坐垫和天井](HallLanternsNight.jpg)

大殿 335 在 (26470, 9074)。保留原模型的四条缓坡和中庭开口，按原始坐标放回七团树冠、草和家具。台阶、木柱、纸窗和扫帚印取自资料模型。叶脉、檐边垂草和花是额外的小细节。

## 站区

[居中的前后门](StationAxis.jpg) · [车站门面](Station.jpg) · [站台](Platform.jpg) · [两端电梯井](RailLift.jpg) · [巴士总站](Bus.jpg)

![过轨天桥和两侧站台](RailFootbridge.jpg)

- 339 在 (26018.5, 9310) 的前门按新版说明居中，前后门洞均宽 3 米。门口接 16622 的 10 厘米高差由石坡过渡。
- 342 在 (26000, 9347.4)。保留 32 级楼梯和双电梯井的模型，地图上 26 个楼梯符号和两个电梯符号不再重复生成楼梯与盒子。模型基准 33.4 米，游戏站台 33.0 米，以局部坡道接到楼梯和井座，轨道与桥面高度均不变。电梯是建筑模型，未接入升降交互。

## 其他公共建筑

[南大门](Gate.jpg) · [守卫](Guardian.jpg) · [长廊夜景](ArcadeNight.jpg) · [钟楼](BellTower.jpg) · [温室](Nursery.jpg) · [望火塔](Lookout.jpg) · [诊所](Clinic.jpg)

| 333 长廊，(26522, 9192) | 13387 水桶，(26732.2, 9025.9) |
| --- | --- |
| ![斜撑与绑绳](Lashings.jpg) | ![漏水处的蓝布与木桶](Repair.jpg) |

水管下的支柱按模型坐标落在坡上，补了石脚让它接地。[水桶全景](Cistern.jpg)

## 鹿影塔

![鹿影塔日暮](TowerDusk.jpg)

[塔底仰视](Under.jpg) · [螺旋坡道](Ramp.jpg) · [夜景](TowerNight.jpg)

336 延用资料中已有的六圈螺旋坡道。实测烘焙塔高 33.38 米，路径中线长约 303.42 米。在中线和两侧各偏 0.55 米处共检测 2,592 个位置，最低净空 2.79 米，踏面高度绝对偏差不超过 1.15 厘米。鹿影塔 36 盏灯与公共建筑分开登记。

## 复查

- 公共建筑 44 份，含诊所 2363 的两部分。住宅草顶 135 份通过原有接地检查。
- 11 份特殊模型、36 件专用家具和 60 个灯位逐项核对。模型顶点以 2 毫米容差核对游戏烘焙结果。房屋、道路和停车位坐标未动。
- 特殊模型的家具按面采样原材质颜色，细纹受三角面密度限制。檐草本轮采用固定密度，未另做远距离 6 根/平方米切换。灯光保留原始亮度比例，使用游戏的昼夜时间表调光。
- 在项目的地图烘焙环境中，`D` 指向 #740 解包后同时含有鹿鸣原和共用资料的目录。先完成室内及家具烘焙，再执行以下命令。

```powershell
python tools/town/regions.py "$D/鹿鸣原" houses town_traffic views
python tools/town/check_antler_public.py "$D/鹿鸣原"
python tools/town/check_deertower.py "$D/鹿鸣原"
& $Godot --path game --resolution 1280x800 --rendering-method forward_plus --rendering-driver vulkan res://town/antler.tscn -- --photos --survey
```

截图输出到 `CAFE_OUT` 环境变量所指目录下的 `Views`。
