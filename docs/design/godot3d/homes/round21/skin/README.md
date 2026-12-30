# 站前街第一段 · 十二间店的侧墙和后坡

依据 #740 的 `29ae677de942b2aff4e288a39dff240b335033b6` 第二版配色表。[逐栋结果](measurements.csv)以房屋编号对应，左右按站在门外看向屋里计算。

原来一楼的外侧墙沿用了旧店面的彩漆，还套用了木板缝的暗色。旧逻辑把新灰泥色刷到了室内衬墙上。现在一楼外侧墙、后墙、楼上原灰泥和洞口的 40 厘米进深一起采用该栋的灰泥色。室内衬墙保留原配色。墙角和落水管后方也按整面墙处理。

| 核查项 | 结果 |
|---|---|
| 一楼撤下的旧漆 | 270 个三角面，约 900.12 平方米，含相邻建筑遮住的面 |
| 17652 修理铺 | 原紫色 34 面换为 #e6dcc6 |
| 17656 | 原绿色 10 面换为 #e7dcc4 |
| 楼上楼下外墙 | 左侧 179 面、右侧 245 面、后墙 261 面，全部匹配各自灰泥色 |
| 门窗洞口和保留部分 | 696 面洞口匹配。其余 2,838 个墙体批次三角面的顶点颜色与处理前一致 |
| 屋面 | 现有处理已覆盖两坡 48 面及屋脊 144 面，每栋瓦面延伸到后墙外。沿用原处理 |
| 旧色残留 | 逐栋检查墙、石、木、屋顶，共 48 批，原店面漆和原灰泥色残留 0 面 |

用 Godot 4.6.3 无窗口加载场景、导出实际门窗裁切后的顶点，再调用游戏的外墙处理器。复核程序用原始房宽、进深和局部坐标独立识别墙面，逐顶点比较色值，验证墙体位置除既定地板升降外无变化，法线未变。此处核对的是实际顶点底色，画面还受光照和材质影响。正面模型和室内通行另验。

## 复核

在仓库根目录执行，需 Git 本地已有上述 #740 提交、Python 和 NumPy。将 `godot` 替换为本机 Godot 命令。

```powershell
$env:CAFE_OUT = Join-Path $env:TEMP ("leaf-skin-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $env:CAFE_OUT | Out-Null
godot --headless --path game --script "$PWD/tools/country/station_scan.gd"
godot --headless --path game --script "$PWD/tools/country/station_skin_check.gd"
python tools/country/station_skin_check.py "$env:CAFE_OUT/measurements.csv"
```
