# 北角渔港 2119 与雾松哨 2121

依据 #740 的 995fb006。两座均有一间封闭的瞭望室。十四村造型程序 `共用/十四个村的房子/参考程序/zaoxing.py` 把舱室和正门抬高，室内表却仍把家具放到支柱底的标高。这会把四堵内墙悬在支架里。世界层现统一指向上方舱室，保留门面坐标和朝向，收短误套的四米山地基础。用原屋地板、工作台、木箱和长凳，雾松哨照明由顶板上方移至室内。

| 地点 | 正门地图坐标 | 基准面 → 舱面 | 改动与同步建议 |
|---|---|---|---|
| 北角渔港 2119 | (4903.10, 1297.90) | 1.60 → 8.60 m | 补齐地图 mole 地块的防波堤与岸坡衔接，按堤上空间在东侧补三跑 39 级木梯，顶廊转向南门。 |
| 雾松哨 2121 | (1875.79, 2801.26) | 7.30 → 19.30 m | 保留院子地面，外接四跑 68 级木梯。 |

地图不需要平移或更改地形。建议在室内表增加实际舱面偏移 +7/+12 m。两门源净高 1.45/1.75 m，游戏门框与通口已分别加高至 1.78 m。折返梯、平台、岸坡衔接高度是补足通行的 3D 细节，若要同步路线，可取 [生成器](../../../../../tools/country/tower_approach.py) 与 [实测路线](../../../../../tools/country/tower_approach_check.gd)。切勿再给游戏重复叠加高度。

## 核对画面

| 北角渔港 | 雾松哨 |
|---|---|
| ![](fishnetFront.jpg) | ![](resinFront.jpg) |
| ![](fishnetStair.jpg) | ![](resinStair.jpg) |
| ![](fishnetThreshold.jpg) | ![](resinThreshold.jpg) |
| ![](fishnetRoom.jpg) | ![](resinRoom.jpg) |

[堤面和港区](fishnetPort.jpg) · [接岸](fishnetShore.jpg) · [迎海侧](fishnetQuay.jpg) · [雾松哨侧面](resinLeft.jpg)

[世界连续步行记录](shore.txt) · [门口复检](walk.txt)

分别验证岸边至梯脚往返及两梯从塔脚至门内 0.85 m 再返回。逐步用实际角色胶囊体检测，单次水平位移最多 5 cm。岸边至塔脚实测 311.08 m，堤上进入步行模式高度 1.60 m。两座梯在门内均确认门扇打开和室内流载，返回梯脚时室内已回收。这里仅验证指定路线，不代表全堤任意点皆可上下岸。

```powershell
python tools/country/tower_approach.py $env:DESIGN
godot --headless --path game --script (Resolve-Path tools/country/tower_approach_check.gd).Path
$env:TOWER_QA = (New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid()))).FullName
godot --path game --rendering-method forward_plus --resolution 1056x660 --script (Resolve-Path tools/country/tower_approach_photos.gd).Path
```

DESIGN 指向 #740 的 codex 目录。生成器依赖 NumPy、Shapely 2.1 或更新版本。门扇重烘和模型包更新后，须复验两个楼层的原始内衬与地基所在块偏移。
