# 站前街换灯和星川试装

以 #740 的 `e5067615c85771316d36353a773ec859f4f383c1` 为准。站前街启用新灯时撤下 50 套旧杆、底座和玻璃罩。深夜食堂街仅在预览时另外撤下 10 套。两份清单均以米为单位，第一个坐标朝东，第二个坐标朝南。

- [60 套旧灯逐项对照](style-cuts.csv) 给出原位、目标、默认及预览状态和各灯的原始面数。最后一列为取出模型包围盒的平面中心相对原位的偏差。
- [全图旧灯迁移基准](moves.csv) 记录换款前的处理。含地图调整 1,163 个和净空调整等 113 个。原灯平移 1,250 个、改墙灯 8 个、撤除 6 个、暂缓 10 个，另有 2 个已被隧道切除。跨区重复件 28 个归入对应原灯。发生换款时，以第一份清单为准。

站前街 7 套、星川 6 套已在迁移表内，启用换款时将相应平移改为移除。余下 47 套从独立的 `lamp_shifts_styles.json` 取出。两份索引在生成时一起核对区间，进入游戏后只对启用的街合并，并从原批次末尾依次裁切。10362 旁的交通信号灯单独保留，旧灯只取 80 面杆身和 18 面玻璃。10362 从 (8646.2, 7113.7) 改至 (8645.31, 7113.385)，11283 从 (25520, 10577.3) 改至 (25519.04, 10577.333)。

最终调整中，12963 的目标从 (15055.18, 6935.12) 改为 (15054.865, 6934.968)，整套 282 面随灯心一起移动。386、2662 为新增灯，由公共灯表直接定位，没有需要拆除的旧杆。

## Godot 4.6.3 复测

每轮用真实世界图集和游戏的 detailed 流程读 67 个文件的 799 个相关批次。核对原位与灯罩位移、受影响的所有顶点、保留件法线和颜色及相邻几何，三轮均无错误。

| 用户参数 | 旧灯平移数 | 旧灯撤下数 | 其中换款 | 平移面 | 撤下面，含副本 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `--lamp-baseline` | 1,250 | 24 | 0 | 248,053 | 8,819 |
| 默认 | 1,243 | 74 | 50 | 247,367 | 13,719 |
| `--lamp-star-preview` | 1,237 | 84 | 60 | 245,675 | 16,539 |

默认和预览分别检查 4,900 和 7,720 个被撤下的旧三角面。对相关批次保留下来的 7 和 14 份网格，调用游戏的 Footpath._nearby 生成第 8 层碰撞。未找到原灯残面，碰撞和保留网格的顶点数一致，最大顶点偏差 0.05341 毫米。此项无画面检查只覆盖旧模型及上述混合批次，不替代新灯的外观、独立碰撞和亮灯效果检查。

## 复现

在仓库根目录运行。需要本地 #740 提交、numpy、scipy、shapely。将 $r 设为临时目录，$god 设为 Godot 4.6.3 控制台可执行文件。

```powershell
$dir=(Resolve-Path docs/design/godot3d/homes/round28/move).Path
python -B tools/country/world_lamps.py --points "$r/Lamps"
python -B tools/country/lantern27.py "$r"
python -B tools/country/village_lights27.py "$r"
python -B tools/country/lamp_shifts.py "$r"
foreach ($mode in @('baseline','station','star-preview')) {
    $env:LAMP_SAMPLE="$r/$mode.bin"
    $opts=if ($mode -eq "station") {@()} else {"--lamp-$mode"}
    & $god --headless --path game --script "$dir/check.gd" --log-file "$r/check-$mode.log" --quit-after 2 -- $opts
    if ($LASTEXITCODE -ne 0) {throw "Failed $mode"}
}
python -B "$dir/check.py" "$r"
```

| 文件 | SHA-256 |
| --- | --- |
| world_lamps.json | `1853786977b4fe7a0fbee9131945156fba004a66ffdc08bad353db4e34800918` |
| lamp_shifts.json | `6de945532eb0c241448f5f4f8579e7f089bfaea137a0f5a364b9b320700f0da3` |
| lamp_shifts_styles.json | `33536a89ccd55d95c5feef0313b2cf76ca45efd9e2b47f742a89c76f9a897494` |
