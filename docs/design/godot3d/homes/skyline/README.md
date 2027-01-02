# 星川 · 街景、住家和阳台基础版

[36 秒游戏实录](Walk.mp4) · [38 个门口的坐标和处理](../doorway/star-thresholds.csv) · [门框、楼梯复查](../quality/Followup.md) · [公园路样板](../decor/README.md) · [站前街装修与门面现状](../station12/README.md) · [回到总览](../README.md)

本轮按 [#740 的 80a18e7b](https://github.com/yiyousiow000814/little-leaf/tree/80a18e7b108e0a2dc11002e35c73f061339bad54/docs/design/world/codex/星川) 制作。收尾复读了 [8662baf8 的新要求](https://github.com/yiyousiow000814/little-leaf/blob/8662baf81ad325774114d36aab3b8a5ca1dc6866/docs/design/world/codex/README.md)。两版的星川目录只有地图说明变动。此后 8b0eb115 发布的星川分户装修尚未应用。这批是粗版，未逐街验收。当前世界运行的全图地形仍来自 7aa07995，未在这一轮替换城外地形。

## 看图

Godot 4.6.3，Forward+，高档，使用实际相连的世界场景。下表的前后图使用同坐标、朝向和时间，原版为 fdea0b56。视频用九段预定机位移动，固定每秒 30 帧，无音轨。画面没有模拟玩家输入，通行另做碰撞检查。录制帧率不能用来判断运行性能。

| 实录 | 位置 | 之前 | 现在 |
|---|---|---|---|
| 0 秒 | 街口 (25208, 9814) | [街口](Before/Street.png) | [日景](After/Street.png) |
| 4 秒 | 横看凹入与外挑阳台 | [楼面](Before/Gallery.png) | [楼面](After/Gallery.png) |
| 8 秒 | 晨光下的街角 | [转角](Before/Sunrise.png) | [转角](After/Sunrise.png) |
| 12 秒 | 大道 (25409, 10260) | 这次换了机位 | [新机位](After/Avenue.png) |
| 16 秒 | 窗、花槽、玻璃栏板 | [近景](Before/Upper.png) | [近景](After/Upper.png) |
| 20 和 24 秒 | 7058 二楼推拉门 | 本次新增 | [出门](After/Inside.png) · [回看](After/Threshold.png) |
| 28 秒 | 回到同一街口 | [傍晚](Before/Blue.png) | [傍晚](After/Blue.png) |
| 32 秒 | 商场预留屏幕 | [夜间](Before/Cloud.png) | [夜间](After/Cloud.png) |
| 补图 | 车站和医院 | [车站](Before/Station.png) | [车站](After/Station.png) · [医院](After/Hospital.png) |

## 数量与限制

- 2,038 个地图编号对应 2,044 个建筑单元。6971、18258 各有两份普通楼设计，车站等还有附属块。普通楼共 1,909 份。1,987 份室内数据含 7,793 层、91,379 间、338,135 件家具。7,458 段楼梯按数据核对，未逐段实走。
- 7,531 处阳台分为凹入 3,105、外挑 2,938、相连 1,488。185 处依据室内开口记录补齐。外墙开口和室内门槛复测未发现阻挡，室内探测宽 58 厘米、高 1.82 米，向外只测到阳台前 34 厘米。另用有图形设备的 Godot 逐扇检查半开、全开、回关时门框和玻璃的位置。
- 7058 的窗帘曾挡住活动门扇。把相交窗帘拉到固定玻璃侧，花槽补了下层叶片，消除整排倒锥。近看绿植仍偏硬，临街店面重复，预留屏幕保持渐变。普通楼电梯和扶梯动态、住户生活细节仍待完善。
- 3,148 个有定位的地面入口往返通过。另测 1330702 建筑中心，只作补充。车站两部电梯各自上行、下行并走出轿厢通过。1,608 组双扇推拉门和 1,398 组内开门做了开关与卸载检查，未把公建特殊门计入其中。
- 给地图维护者的说明见[门口表](../doorway/star-thresholds.csv)。37 处铺地就近顺坡，其中 17 处收高门帘，另有一处接平末级。房子和道路平面未移动，不用照表挪动底图。以上为局部验证，未证明每件家具都能从大门走到。

## 复查

从仓库根目录运行，D 指向对应版本的设计文件夹，QA 为独立输出路径。先将 tools/town、tools/wheat、tools/shell 加入 Python 搜索路径，安装项目原用的几何处理依赖。在游戏导入完成后运行，录制前设置 CAFE_OUT 指向已创建的空目录。

```powershell
python tools/town/star_check.py "$D"
python tools/town/check_star_rooms.py "$D"
python tools/town/check_star_sliders.py "$D"
python tools/country/reindex_star.py
python tools/country/entry.py --verify
python tools/country/doorway_walk.py "$QA" star
godot --headless --path game --script ../tools/country/doorway_walk.gd -- "$QA" star
godot --headless --path game --script ../tools/country/tower_lift_check.gd -- "$QA"
godot --headless --path game --script ../tools/country/star_entries.gd
godot --path game --rendering-method forward_plus --script ../tools/country/star_tracks_test.gd
godot --path game --resolution 1280x720 --rendering-method forward_plus --fixed-fps 30 --disable-vsync --script ../tools/country/star_review.gd -- --quality=high --star-film
```
