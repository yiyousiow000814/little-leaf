# 麦丘村和周边六村

对照 [#740 上的 8aae3d59](https://github.com/yiyousiow000814/little-leaf/commit/8aae3d594f3e7528e2c9a1fd4ae6a1c62673be0c)。下表链接是 Godot 4.6.3 在七个实际地区用 Forward+ / Vulkan 拍摄的 1280 × 800 原始画面。

|地点|有外观设计的建筑|有内装的建筑|楼层|房间|家具|街边|室内|
|---|---:|---:|---:|---:|---:|---|---|
|麦丘村|96|96|103|455|2137|[街边店](wheat-11059-front.jpg) · [小学](wheat-2243-front.jpg)|[货架](wheat-11059-in0.jpg) · [教室](wheat-2243-in1.jpg) · [磨坊](wheat-1999-in0.jpg)|
|落羽村|99|94|94|427|2841|[12279](luoyu-12279-front.jpg)|[起居室](luoyu-12279-in0.jpg) · [过厅](luoyu-12316-in1.jpg)|
|桥头村|80|72|91|400|2679|[2012](qiaotou-2012-front.jpg)|[陈列](qiaotou-2012-in0.jpg)|
|东岔口|110|99|131|620|4266|[11332](dongcha-11332-front.jpg)|[客厅](dongcha-11332-in0.jpg) · [茶具](dongcha-2002-in0.jpg)|
|湖尾村|32|24|24|90|675|[12002](huwei-12002-front.jpg)|[起居室](huwei-12002-in0.jpg) · [壁炉](huwei-11990-in0.jpg)|
|渡口村|63|58|72|329|2139|[11226](dukou-11226-front.jpg)|[卧室](dukou-11226-in0.jpg) · [店铺](dukou-2001-in0.jpg)|
|南麦村|66|49|49|219|1821|[11380](nanmai-11380-front.jpg)|[门厅](nanmai-11380-in1.jpg)|
|合计|546|492|564|2540|16558|||

麦丘村的 95 个独立房屋节点包含 96 套设计，230701 挂在 2307 下。湖尾村车站 1952 继续沿用原样。七村共 1,974 个室内开口。屋内家具、门扇和家中小物随建筑节点搬动，按设计编号关联。落羽村、湖尾村、渡口村有附屋的单层房加了木天花板，防止屋顶交接处的外瓦露进房间。

## 检查边界和待同步

- 492 套内装均能由游戏摄像机接近后加载，归属检查通过。对每套第一道外门，门槛高 1.12 米处从外侧 45 厘米到内侧 73 厘米，在门中心及左右各 28 厘米发射三条射线。491 套全通过。这项检查不涵盖从街边走到门口的全程或所有室内动线。
- **给地图的待办**　麦丘村圆仓图书室 2244 的正门 (7351.63, 8504.25) 朝向麦丘小学 2243。离墙实测只有约 0.41 米，正面布置的 7 级台阶会穿进小学。建议同步旋转圆仓入口、室内书架缺口和外阶至开阔庭院一侧。当前保留原位置方向，未把这套计入通行通过数。
- 45 + 51 + 35 + 78 + 40 + 36 + 26 辆已停车辆做轮胎复测，共 311 辆。最大倾斜 4.381%，没有车身压到建筑或挡住入口。
- 抽查 66 张画面，上表选了可读视角。部分贴近柜子的自动镜位会被挡住。屋檐和摆设仍需逐室美术复核。

## 复查

从项目根目录执行。DESIGN 指向 #740 的 docs/design/world/codex，CAFE_OUT 指向独立的可写输出目录。Godot 为 4.6.3，命令使用 PowerShell。

```powershell
python tools/wheat/check_homes.py "$env:DESIGN" "$env:CAFE_OUT"
godot --path game --rendering-method forward_plus --resolution 1280x800 --script "$PWD/tools/wheat/check_homes.gd"
godot --path game --rendering-method forward_plus --script "$PWD/tools/wheat/check_homes.gd" -- --doors
python tools/wheat/check_village_parking.py "$env:DESIGN" "$env:CAFE_OUT/cars.csv"
```

## 跨地区生活痕迹

按实际内装索引读取 56 个地区，接入分卷家具模型，匹配地图提供的痕迹描述。增加线轴、旧信与墨瓶、杯印、窗台苹果、绳扣水桶、旧路牌及星川转车盘边磨损等。只对已知物件或明确表面做放置，未把设计文字写进游戏。经核对 240 种模型、9,087 处实例均能解压，所属内装编号有效。53 区有可放置的小物，红岩村、热带岛屿和雪笠村尚未落出额外实例。

本次读取 29,791 条痕迹说明，8,837 条关联到模型，649 条匹配后缺合适位置，20,305 条尚未匹配。叙事描述、长期动作、改变家具本体的设计等不能直接靠加静态小物实现。各区见 [统计表](traces.csv)。逐条复查可用 `python tools/town/traces.py "$env:DESIGN" "$env:CAFE_OUT/notes.csv"`，会重建全图痕迹包。
