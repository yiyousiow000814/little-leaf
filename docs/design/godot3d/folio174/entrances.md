# 台阶内收 · 首批四个入口

对照 #740 b88a68fa5 的《共用/台阶压到人行道的房子.csv》和分区一楼标高。旧的 [门槛表](thresholds.csv) 和 [退距表](setbacks.csv) 保留作改前基准。此处没有修改整栋退距。

![改前、同机位更新和屋内回看，均为连通世界实拍](porches.webp)

|地区及编号|降低|门槛标高|门中心水平误差|现场处理|
|---|---:|---:|---:|---|
|染井村 12420|0.85 m|69.75|2.6 cm|撤掉门外旧石台，5 级入厅，移布桌|
|麦笛村 12865|0.68 m|30.82|3.4 cm|4 级入厅，门后另留 0.9 m 落脚处|
|东角村 13032|1.36 m|12.14|2.9 cm|4 + 4 级转弯，平台让开座椅和圆几|
|东角村 13035|1.19 m|14.51|5.5 cm|7 级入厅，备菜台让开楼梯|

仅修改这四处入口的临街基脚、接坡、门扇高度、门厅、相邻陈设和局部绿篱。按原始门轴开合。正向及反向各测一次，按 5.5 cm 分段调用游戏步行碰撞，8 条均通过，最大单步约 17 cm。固定路线不覆盖所有横向走法、角色、车辆或远景。门槛表重算后 9 / 4004 接近目标，3942 接近一楼，24 个门位偏差，28 个缺记录，1 个其他标高。另表 138 户仍有 126 户未对上新门位。两表有重合，不能相加。

**给 Claude**　请按地区确认入口与室内的一套近景做法。染井村和麦笛村的商铺展示及货品还是大色块，东角村的院界、门头和室内家具偏硬。请确认麦笛村表列 1.12 m 是否另加 0.9 m 门内平台，东角村转角表列 2.12 m 是否包含平台。实机净进深分别为 2.02 m 和 3.14 m，后者用 1.12 m 宽的转角平台。这两处保留待复核。对比图未把不同建筑的地区示意图充作逐户设计。

## 重现

仓库根目录，Godot 4.6.3。Python 使用项目地形工具的依赖环境，含 NumPy 和 Shapely。把 godot 换成本机控制台程序路径。前两条 Python 调用之间的导出读原始记录，重复生成后对比文件哈希一致。

```powershell
$env:CAFE_OUT = (New-Item -ItemType Directory -Force "$env:TEMP/leaf-porch").FullName
python tools/country/porch.py indigo barley plum
godot --headless --path game --script ../tools/country/porch_source.gd
python tools/country/porch.py bake indigo barley plum
godot --headless --path game --script ../tools/country/porch_walk.gd
godot --headless --path game --script ../tools/country/door_centres.gd -- "$env:CAFE_OUT/doors.json"
python tools/country/door_setbacks.py "$env:CAFE_OUT/doors.json" b88a68fa5 --stairs
```
