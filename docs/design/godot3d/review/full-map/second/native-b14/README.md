# B14 星川三组桌椅 · 完整游戏自动加载碰撞

[原版记录](original.txt) · [候选记录](candidate.txt) · [同一候选的日夜实拍](../B14.jpg)

2027-01-02，#765 基线 `0b8f103e800418d4fda44a13c3c9d3f67a607987`，Godot 4.6.3 Compatibility，RTX 3090，1280×720。原版、候选各起一个游戏进程，再用自动脚本从提交重建候选包各跑一次，两轮均通过。保留首轮关键行和原有资源导出警告，省略调用栈。原版和候选均有直接加载图片的警告，未检验导出包。

使用 Moon 的 [原始检查脚本](https://github.com/yiyousiow000814/little-leaf/blob/c282c5d34bb67bb36aa1e92c2b302f31ec3264ee/docs/design/godot3d/review/B14/collision-recheck/b14_collision_recheck_full.gd)。先等待 11208、11209、11499 三个区块生效。玩家进入前已挂载的碰撞体为零，正常调用 Footpath.move 后自动挂载四个。没有手动刷新或添加阻挡。每条路线先验证落脚支撑和桌椅区块已注册，再调用玩家 advance 逐步前进。

|检查|原版|候选 eccb44943a3|
|---|---|---|
|经过 5431、5432、5433 中心|12/12 通过白线|12/12 被 11499 第 8 层阻挡，X 方向第 8 步，Z 方向第 17 步|
|距中心 1.65 米四边双向|24/24 走通|24/24 走通|
|垂直检测|3/3 命中 11209 标线|3/3 命中 11499 桌面|

只验收星川三组的摆放和碰撞。候选只覆盖 game/terrain/places/ 下 main.gd 和 b14_star_tables.bin，两个文件均逐字节核对。坐下交互、其他 11 处和车位共用线不在本次通过范围。

在仓库根目录使用未装候选的基线。已取得下述两条分支时可跳过 fetch。仅复查记录时省略 --godot 及后面的参数。

```sh
git fetch origin helper/review-b14-collision-qa-20270102 helper/review-b14-star-tables-20270102
python docs/design/godot3d/review/full-map/second/native-b14/check.py --godot GODOT_4_6_3 --output OUT
```
