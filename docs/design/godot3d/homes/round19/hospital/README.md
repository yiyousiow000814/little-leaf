# 星川综合医院 2350 · 室内门和楼梯接缝

[复核前记录](../checklist/README.md) · [#740 设计原文](https://github.com/yiyousiow000814/little-leaf/blob/83ed17294ebd083b7db5b931461e1648e207b4a4/docs/design/world/codex/星川/房子设计/大房子/大房子.json) · [门洞与通行复测](check.gd) · [门扇扫掠复测](sweep.py)

## 一楼同机位对照

| 位置 | 修前 | 修后 |
|---|---|---|
| 左廊入口、楼梯 | [修前](../checklist/WestIn.png) | [修后](WestIn.png) |
| 左廊中段 | [修前](../checklist/WestSide.png) | [修后](WestSide.png) |
| 右廊入口 | [修前](../checklist/EastIn.png) | [修后](EastIn.png) |
| 右廊中段 | [修前](../checklist/EastSide.png) | [修后](EastSide.png) |

![左廊侧视](WestSide.png)
![右廊侧视](EastSide.png)

九个机位沿用 [原脚本](../checklist/review.gd)，这里列出四个室内机位。Godot 4.6.3，RTX 3090，Forward+ Vulkan，高画质，晴天正午，1600 × 900。地图载入版本为 `0f106335`，医院使用 #740 `83ed17294ebd083b7db5b931461e1648e207b4a4` 的门表与墙体。复拍时仍能看见门板边缘的窄锯齿阴影，两侧长墙的大面积斜纹已不再明显。静帧不能验收移动时的闪烁。复拍后另以物理测试补齐上层楼梯平台、降低药库货架并将每侧门框向外让出 2 毫米，四张照片未反映这三项末次修正。

## 本轮变更

- 旧房间数据在医院的室内门数组为空。九层设计共 448 个门口。保留外墙原有的 3 个门口，补上 345 扇随接近打开的木门、27 组关闭的电梯厅门。73 处通道按设计敞开。电梯运行、门款细做和新增装修不在本次范围。
- 保留原有 29,908 个墙体三角柱的碰撞数据。用每段高度下合并的墙体轮廓生成外露表面，避免内部相邻切面重复绘制。护墙板与墙面共用网格，在 1.05 米处切色。
- 另有 18 个楼梯口位于楼梯表。补上走廊与平台之间 15 厘米的空隙、二至九楼两段梯之间的 10 厘米空隙和顶层缺半边的平台。未移动踏步。
- 门框原本伸进净开口 10 毫米。扫掠检查发现合页侧的后角旋转时会擦到框边，已将伸入量收至 8 毫米。

### 请 Claude 同步的暂行修正

| 对象 | 地图坐标（东、北） | 房屋局部中心（u、v） | 变更 | 原因 |
|---|---|---|---|---|
| 2350 一层药库 高货架_C@叶 | (25464.77, 11069.40)，底高 11.40 米 | (5.40, 19.97) | 高 3.60 米暂降至 3.02 米，保留原中心与占地 | 楼层高 3.20 米，天花底 3.08 米。原货架伸入二层，挡住诊室 13 的入口 (4.77, 19.04)。改后与天花相距 6 厘米。 |

该修正只匹配本栋原始尺寸的货架。原地图、建筑位置、家具中心和原始家具模型均未修改。

## 复测范围

- 按原设计对每扇木门从 0° 到 90° 每度一测，共 31,395 个角度。门板和把手的平面范围与原设计的墙、家具、楼梯、门框及其他门的扫掠范围无交叉。该测试依据设计轮廓，不是逐三角动态碰撞测试。
- Godot 运行时挂入医院原室内与 1,306 个家具碰撞体。未降低货架前，允许通行的位置仅 435/436 通过。修正后，关闭状态的 345 扇木门与 27 组电梯门阻挡，73 个常开口和 18 个梯口可通行。
- 模拟沿每扇木门的两侧法线以每秒 3 米接近、穿过及远离，690/690 次进入中心前打开、离开后关闭。独立将木门全开，按游戏的脚底射线和碰撞胶囊测试每处门中线前后五个采样点，436/436 通过。楼梯入口另测每处 5 条线各 10 点，共 900 个地面与碰撞样本。未覆盖逐级爬完全楼和所有家具之间的任意路线。

## 复现

在仓库根目录执行。生成工具需要本地可读取上述 #740 提交，实测 Python 环境为 NumPy 2.4.2、Shapely 2.2.0。已生成的 `game/terrain/rooms/hospital.bin` SHA-256 为 `0545b9f9d3b7bd84b7da933752b99f87e98f15c4082963353036c7ff59c9deb0`。

```powershell
python -B tools/country/star_hospital.py
python -B docs/design/godot3d/homes/round19/hospital/sweep.py
godot --headless --path game --script ../docs/design/godot3d/homes/round19/hospital/check.gd
$env:STAR_19 = Join-Path $env:TEMP "hospital-review"
godot --path game --resolution 1600x900 --disable-vsync --rendering-method forward_plus --rendering-driver vulkan --fixed-fps 30 --script ../docs/design/godot3d/homes/round19/checklist/review.gd -- --quality=high
```
