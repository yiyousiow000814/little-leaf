# 枫林城 · 8 户楼梯复查

核对 #740 `fcb84282189b6f5a164e5988619fcac5545e4450` 的《枫林城/房子设计》、地图小物件和《街上的造型》。[原始 8 处停步记录](before.csv)来自第 19 轮同一批门、街道起点和楼梯的复跑。涉及 7 户的场景网格与碰撞。另 1 户实景没动。

| 户号 | 地图坐标（东、北，米） | 处理和同步建议 |
| --- | --- | --- |
| 4011 | 24463.92, 6571.34 | 旧院子木箱等穿到一楼楼梯过道。3D 取消此组 sr_courtr，地图可同步 |
| 6134 | 24523.51, 6505.20 | 同上，取消 sr_court 组 |
| 6269 | 24609.59, 6781.37 | 同上，取消 sr_court 组 |
| 10100 | 24908.40, 6550.21 | 同上，取消 sr_court 组 |
| 10213 | 24679.34, 6714.12 | 同上，取消 sr_courtr 组 |
| 10210 | 24645.89, 6706.47 | 螺旋最后一级后有空隙，沿末级 248° 切边补 7 厘米厚实木板到二楼，顶高 30.65 米 |
| 10215 | 24682.10, 6695.66 | 同式收口，顶高 30.55 米。两块板各约 0.257 平方米，保留原楼梯洞与护栏 |
| 5881 | 24743.74, 6503.45 | 晾布高架柱贯穿室内，原检查脚本直线斜穿该柱。实测能从休息平台外缘绕开，未删柱或放宽碰撞。建议后续设计将柱纳入墙内 |

两户狭长铺面从内门中心走入过道后才去找首级。5881 在第八级同一块平台上用两个落脚点绕柱。三户的绕行仅在[独立复测](walk.gd)中指定，未修改通用检查或玩家行为。未指定中间点的原脚本可能仍在这三户停步。所有房子和道路原位。

[实测结果](checks.csv) · Godot 4.6.3 无画面模式，8 户全部从街道进门，上二楼再原路返回，合计 9,591 次实际步进、497.488 米。检查逐步坐标，最远一次水平位移小于 5.3 厘米，单步高差最大 19 厘米，二楼与入户落脚点高差约 2.848 米。无画面实测不能判断动态闪烁或材质表现。

## 从仓库根目录复查

使用已装 numpy、shapely 的 Python 环境。重建前须确认枫林城街屋与院子网格没有重新分片。原始复测输入见 [routes.json](routes.json)。

```powershell
python -B tools/country/maple_aisles.py
$here="$PWD/docs/design/godot3d/homes/round19/maple"
$run=Join-Path $env:TEMP ("maple19-"+[guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $run
Copy-Item -LiteralPath "$here/routes.json" -Destination $run
$env:APPDATA="$run/roaming"
$env:LOCALAPPDATA="$run/local"
& $godot --headless --fixed-fps 60 --path game --script "$here/walk.gd" -- "$run"
Get-Content -LiteralPath "$run/walk.csv"
```

本次游戏文件 `game/terrain/places/maple_aisles.bin` 的 SHA-256 为 `f1869721bddf3fc5a6715157d0b6e98c838cf469926e0156c01f56323334ff73`。
