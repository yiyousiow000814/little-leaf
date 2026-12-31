# #740 的 109 款道路车辆

基准为 #740 b88a68fa5 的 `共用/车打磨/外形`。每个文件算一款，换色不另计。109 款均可在 Godot 展示场查看。地图已有 73 款，36 款只有展示场。小叶镇沿用拆件样车，展示场保留它的闭合外形作参照。

[地图近照](streets.jpg) · [街景一](district1.jpg) · [街景二](district2.jpg) · [旧城站西停车场同机位](west.jpg) · [枫林城巴士修前后](maple.jpg) · [按车型查落点数及面数](models.csv) · [街景机位](poses.json)

| 展示场实拍 | 原稿款数 | 地图已有 | 仅展示场 |
|---|---:|---:|---:|
| [乘用与特种](car.jpg) | 21 | 19 | 2 |
| [巴士](b.jpg) | 16 | 14 | 2 |
| [货车](g.jpg) | 18 | 12 | 6 |
| [救护车](a.jpg) | 18 | 15 | 3 |
| [消防车](f.jpg) | 18 | 13 | 5 |
| [巡守车](p.jpg) | 18 | 0 | 18 |

地图加载器按实际交通区块复查，18 区匹配 3,135 个位置，另有雪口驿原有 25 个位置。七村原有的 298 辆同款车未重复计入。这个数字仅表示能挂载对应模型。实拍是抽查，不代表检查过每个车位。只替换能确认的车身，保留车棚、杆件、旧摩托和没有匹配的旧车。星川 164 辆小电车、5 辆跑车。旧城站西侧 3 辆已换旧城版。鹿鸣原的急救车原来分在两个区块，只在前轴所在区块挂载一次。

## 实现及边界

- 共用车漆、玻璃与轮胎材质，保留地区涂装和标牌。三档网格共用顶点。枫林城巴士重做轮胎、轮圈、轮毂螺栓、前灯、号牌和地名牌。地名牌没有编造线路号。星川跑车抬高车顶。小叶镇保留原车位的配色与样车结构。
- 展示场可测试 106 款轮式车的转动和前轮转向。履带雪车、履带救护车和雪地摩托没有套用轮式转向。灯组可单独切换，部分车借主灯位置模拟转向提示。驾驶、方向盘联动、铰链与座舱拆件、乘员净空、动件、车身文字多语言、全车近景和十车帧耗仍需逐款核验。原稿部分文字已焊进网格。枫林巴士侧窗和前围仍有折面。
- 仍有跨区块的旧车和较小车位。旧城巴士旁边的旧方车仍可见。没有在未确认的地点放巡守车或雪地特种车。请设计侧提供 [仅展示场车型](models.csv) 的落点与线路，尤其是 18 款巡守车、两款雪地车，及各地巴士的真实编号。
- 本次没有改写站前街手工建筑或列车。检查控制台有原有的树叶贴图加载警告，地图实拍退出时报告 7 个 Texture RID 未释放。无全岛零闪烁或零穿模结论。

## 复现

在仓库根目录运行。使用 Godot 4.6.3，画面为 Forward+。将 `godot` 换成本机可执行文件。左右键换车，拖动旋转，滚轮变焦。W 转动车轮，上下键转向，1 至 4 为前灯、尾灯、双闪、车内灯，N 切换昼夜，R 重置视角。

```powershell
godot --path game res://terrain/fleet/showroom.tscn -- --model=b_feng
godot --path game --resolution 960x600 --rendering-method forward_plus res://terrain/fleet/showroom.tscn -- --quality=best --fleet-out="$PWD/parked"
godot --path game --resolution 960x600 --rendering-method forward_plus res://terrain/fleet/showroom.tscn -- --quality=best --motion --fleet-out="$PWD/turn"
godot --headless --path game --script ../tools/country/check_road_fleet.gd --quit-after 90
godot --headless --path game --script ../tools/country/check_terminal91.gd -- --quality=best
python tools/country/check_quality.py game
```

如需重新生成模型，先取回 #740 指定的提交，环境需要 NumPy、SciPy 和 meshoptimizer 0.2.30a0。运行 `python tools/country/road_fleet.py`。本轮两次生成 109 个文件，逐一比对内容相同。项目已经提交游戏所需的二进制模型，平时运行无需重建。
