# 南角 · 92 栋房屋

依据 #740 的 `35eb5e0b`，南角在整图 C6 格，使用地图坐标和米制海拔。住宅 71 栋，另有 7 栋公共或生产建筑和 14 间小棚。小棚来自三份设计，按各自坐标展开。“同样的还有”已经包含原型所在的那一间。

![南角与海岸](overview.jpg)

## 资料和核验

- [住宅细节与街景](homes.md) · [室内、家具和门扇](../cape-rooms/)
- [门面地面及一楼标高](levels.csv) · [公共建筑门前铺地](forecourts.csv)
- [鱼干架](2021.jpg) · [熏鱼房](2166.jpg) · [卫生所](2299.jpg) · [补网和修船铺](2308.jpg) · [水龙屋](2467.jpg) · [鱼丸店](12183.jpg) · [超市](12186.jpg) · [花盆棚](17255.jpg)

21 栋公共、生产及附属建筑在生成时逐栋核对，共 25 个外门和 150 扇窗。熏鱼房与修船铺门前去除了与原地图院子重叠的铺地。

南角 6 号的屋顶覆盖斜格渔网，檐边悬挂玻璃浮球。街对面可以看到熏鱼房的四个烟囱。

![南角6号](12168.jpg)

超市门前保留原地图的人行道和路缘。

![南角超市](12186.jpg)

## 接入整图

`tools/country/cape.py` 读取 `城外/格子/C6/房子高度.json`，另按 `南角/大房子/一楼_抬高.json` 把 2021 号鱼干架从 9.1 米抬到 9.5 米。住宅使用 `tools/town/nanjiao.py`，其余建筑使用 `tools/town/south_large.py`。核验各门面中心地板与地形三角网的高差为 0.110 至 1.202 米，包含入口台阶。地形页为 5_14 和 5_15，采样不含另铺的人行道。12187 号门外原地图院门与入户门距离很近，正面看有局部遮挡，见[实拍](12187.jpg)。未逐户测试人物碰撞与通行。

`game/terrain/world.gd` 直接挂载 `cape/main.gd`，沿用整图相机和光照。相机距房屋包围盒不足 475 米时按距离读取模型，已经加载的房屋在 530 米外释放。后台线程读取和解压，主线程分帧上传。室内和庭院物件由 `cape/rooms.gd` 单独管理。

Godot 4.6.3 无界面测试在加载途中远离后返回，确认 92 栋全部加载，再移到原点，外观全部卸载。共 622,447 个外观三角面。`game/terrain/cape/shells.bin` 的 SHA-256 为 `61dd8b7d704daa346b696f7c4105b870e2f2735e70a97ef652fe2bd53b282316`。整图实拍采用 1152 × 648，共 18 个机位。图形模式退出时 Godot 提示 `scripts/rendering/` 下 5 个资源仍被引用，无界面独立加载测试未出现该提示。

## 重现

在仓库根目录设置 `$D` 为 #740 的 `docs/design/world/codex` 目录，`$godot` 为 Godot 4.6.3 控制台程序。Python 需要 NumPy、SciPy 和 Shapely，实测分别为 2.4.2、1.17.0、2.2.0。若从原始地形重建，先在未修整的整图 atlas 上运行一次 `python tools/country/cape_ground.py "$D"`，已包含修整的页面跳过此步骤。

```powershell
$env:PYTHONUTF8 = 1
$env:PYTHONPATH = "tools/town;tools/wheat;tools/shell"
python tools/country/cape.py "$D" --survey
python tools/country/cape.py "$D"
& $godot --headless --path game --script res://terrain/cape/check.gd
$env:CAPE_OUT = (New-Item -ItemType Directory -Force "$env:TEMP/LeafCape").FullName
& $godot --path game --resolution 1152x648 --script res://terrain/cape/check.gd -- --capture
```
