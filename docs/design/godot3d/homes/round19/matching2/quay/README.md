# 旧城防波堤 · 两座灯塔的完整往返

[最终 306 条去向](ledger.csv) · [最终 193 条逐项结果](current.csv) · [仅两座灯塔](walk.csv) · [高度和越界检查](checks.csv) · [道路和堤心引导点](routes.json) · [版本指纹](metrics.json)

**替换规则**　[原实测](../walk.csv)保留，包括两次横跨港池失败。按地区和编号把 oldcity 的 2332、2333 两行替换为本次复验结果，另外 191 行不变，不增加样本。总计 193 条实测，151 条往返通过，213 层，190,593 步。第一批 125/155，第二批 25/37，另海风小学 1/1。仍有 42 条待查，街道 25、入口 9、上二层 7、回程 1。未测仍为 113。

| 设施 | 实际出发和返回坐标（东、南） | 往返米数 | 步数 |
|---|---|---:|---:|
| 红灯 2332 | 11134，10117 | 837.111 | 16,634 |
| 绿灯 2333 | 11109.5，10573.55 | 700.777 | 13,936 |

原先只按最近道路选点，直线目标隔着港池。红灯改从[防波堤小径](https://github.com/yiyousiow000814/little-leaf/blob/fcb84282189b6f5a164e5988619fcac5545e4450/docs/design/world/codex/旧城区/地图/道路.geojson)末端进入北堤，绿灯保留原路起点，沿码头绕到南堤。[引导脚本](../../../../../../../tools/country/through_quay.gd)继承原走测逻辑，只在街道阶段依次给出堤面目标。转弯段目标间距不超过 3 米，北堤入口的斜坡从原街道一次走到平台，避免在坡中要求平地标高。全程连续走，原碰撞、门口、楼梯、返程检查不变。

[逐步复核](../../../../../../../tools/country/through_quay.py)要求起点在地图道路线上，并且引导线和实际走出的每段折线都被对应的[驳岸地块](https://github.com/yiyousiow000814/little-leaf/blob/fcb84282189b6f5a164e5988619fcac5545e4450/docs/design/world/codex/旧城区/地图/地块.geojson)完整覆盖。两条路线脚底最低均为 1.55 米，依次到达 1.6、4.8、7.8、10.8 米，再返回原点。最大水平单步 0.051564 米，最大单步高差 0.177778 米。这里验证的是给出防波堤方向后可以连续通行，不能据此断言任意地点均能自动规划绕海路线。

在项目根目录用全新工作目录复验。默认读取 [matching2](../README.md) 原始结果。首条命令使用库内数据。若[从头重跑](../README.md#复验)产生了新的第一阶段结果，用第二条命令替代首条。复核失败时不会输出成功替换表。

```powershell
python tools/country/through_quay.py $pier --godot $godot --report $summary
python tools/country/through_quay.py $pier --godot $godot --source $report --report $summary
```
