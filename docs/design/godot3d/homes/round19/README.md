# 逐层往返和地面修复

[上一轮 6,739 条](../round18/confirm/test.csv)中 5,895 条当时通过。对余下 844 条按地区和编号去重复测，新增 646 条全程往返，198 条未通过。[本批逐条结果](confirm/test.csv) · [未通位置、阶段和原因](confirm/pending.csv) · [805 条街道输入](confirm/routes.json) · [22 处岸边步道](breeze/README.md) · [17 处栈桥](piers/README.md)。这 39 条用相连步道作起点，没有把岸边走通算成旧路口也通。其余可用另一个实际街口或门。没有把过去通过的 5,895 条全部重跑。

- 逐帧检查行走轨迹和楼层到达顺序，水平步长不超过 5.3 厘米，单步高差不超过 29.701 厘米，最后距原点不超过 1.01 厘米。先用 through_retest.py 执行普通路线，再以 through_audit19.py 核对三份输出。落羽 2167、城外 13617 和 5813 三批在载入前超时，较低并发按原输入复跑，落羽通过，另两处仍记未通。雪山 2218 中途失去加载，不算设计缺失。
- 未通过包括寻路 137，阻挡 21，重叠 12，室内路径 8，无可用楼梯 7，高差 6，返程层高 4，载入 3。测试是人物碰撞，没有逐个房间的美术验收。仅有路径失败不能断言设计不通。
- 单列 [306 条设计对应关系](matching2/quay/README.md)，原 151 通、42 待查、113 未测。再接入[多编号公共建筑 7 处](public3/README.md)，合计 158 通、42 待查、106 未测。组内按一条入口测，未测含图纸无室内 25、标高待对 34、非本次公共通行 16、组合体 4 和其他 27。与前一表分开，不能直接相加。[首批](public/README.md) · [第二批](public2/README.md) · [编号核对](matching/README.md)
- [雪地和农舍近镜](flash/README.md) · [画质](quality/README.md) · [重合](border/README.md) · [站点基线](checklist/README.md) · [路线复查](routes/README.md)
- [小叶镇](leaf/README.md) · [西湾](terrain/README.md) · [城外](grade/outland/README.md) · [台阶](grade/README.md) · [旧城码头](oldquay/README.md) · [高地](highland/README.md)
- [星川](staropen/README.md) · [医院](hospital/README.md) · [楼梯](stairs/README.md) · [围墙](fence/README.md) · [寺院与地窖](orchard/README.md) · [树屋与衬板](forest/README.md)

请设计方核对各表中的冲突。尤其是 13343 隔墙挡住末级、184 与 2412、13310 与 1929、416 与 417、452 与 17567 的重叠，13445 门口水平 0.88 米落差 0.86 米，7221 围栏穿阶，旧码头 23、25 高程 2.80 与实面 1.55，树屋 137 新旧坐标差及 125 护栏。未擅自补设计缺少的楼梯或门。各专项在不同阶段复核，相同编号以最新整批记录为准，后续新站前街须另验。
