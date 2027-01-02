# 总入口第 6 项与站前街天色

依据 #740 的 99219851 地图答复、4e1b9fef 天色和 37e10e89 古树小梁。沿用连通世界和真实人物碰撞，逐层往返与画面验收分开记录。

[新增 42 条](added.csv) · [余 64 条及坐标](remaining.csv) · [船运 5 处](boat.csv) · [306 条图纸对照](ledger.csv) · [重算](audit.py)

主表上次通过 6,628 条，本次达到 6,670 条。原 6,739 条中的 16707–16711 只从水上抵达，陆路分母变为 6,734。余下原记录中 50 条未连通、7 条找不到下一段梯、5 条起点重叠、2 条被挡。图纸另表原 201 条通过，复查增加 42 条，撤掉一个城外重复编号，现 242 条通过、57 条未测、6 个动物小屋、1 条重复撤下。两表有交集，不能相加。

## 分区复核

[站前街白天、傍晚和夜间](light/README.md) · [小叶镇与相邻入口](leaf/README.md) · [货运站台 1929 双门](leaf/freight/walk.csv) · [六处室内衔接](rooms/README.md)

[白鹤城](crane/README.md) · [船坞路 32 栋](dock/README.md) · [旧城区](old/README.md) · [樱花与枫林](cherry/README.md) · [城外](outland/README.md) · [西湾](west/README.md)

[星川街面](star/README.md) · [星川内梯](starinside/README.md) · [精灵森林](forest/README.md) · [古树小梁](joists/README.md)

1929 两翼原门占用车站，换用仓库街 171 人行道与两扇后门，3,068 步往返，替换旧成绩。北翼约 0.65 米内下降 1.74 米，不计作平顺。其他待核含 125 顶平台、479 至 1152 小梁、184 与 183 交叠、213 城外高差、2400 消防站门坡和西湾 11464 窄道，见各区。房间联测用 `godot --headless --fixed-fps 60 --path game --script res://terrain/rooms/check.gd`，56 区、16,970 轮廓及载卸通过。通行数字不代表美术通过。
