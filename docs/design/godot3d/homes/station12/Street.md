# 小叶镇站前街 · 十二栋试做

[实录 28.5 秒](Street.mp4) · [二楼 12 户近看](inside-review/README.md) · [全图清单](../audit/README.md) · [闪烁复测](../quality/Residual.md) · [上一轮](README.md)

[设计要求 e3ac664e](https://github.com/yiyousiow000814/little-leaf/tree/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/共用/材料和手工)的第一段，东 8910–8985、南 7075–7130。保留店铺编号、门位、建筑轮廓、道路和咖啡馆 17369。无位置调整。门外和室内合看，尚未通过整街验收。

![北侧白天](After/North0.jpg)

## 从两侧看

[北侧白天](After/North0.jpg) · [南侧白天](After/South0.jpg) · [北侧傍晚](After/Blue0.jpg)

实录来自 Godot 连续世界。第 0 秒从北侧 17655 沿街向东，第 6 秒进 17654，第 10.5 秒从南侧 17452 沿街向西，第 18 秒进 17449，第 22.5 秒回北侧看傍晚。镜头沿脚本轨迹行进，跨机位直接切镜。没有调色、插帧和背景音乐。另有[室内检查表](inside-review/checks.txt)。

| 门牌 | 原门面 | 现门面 | 楼上 |
|---|---|---|---|
| 17655 | [原图](Before/17655.jpg) | [同角度](After/17655.jpg) | [入户](inside-review/17655.jpg) |
| 17654 | [原图](Before/17654.jpg) | [同角度](After/17654.jpg) | [入户](inside-review/17654.jpg) |
| 17653 | [原图](Before/17653.jpg) | [同角度](After/17653.jpg) | [入户](inside-review/17653.jpg) |
| 17652 | [原图](Before/17652.jpg) | [同角度](After/17652.jpg) | [入户](inside-review/17652.jpg) |
| 17651 | [原图](Before/17651.jpg) | [同角度](After/17651.jpg) | [入户](inside-review/17651.jpg) |
| 17657 | [原图](Before/17657.jpg) | [同角度](After/17657.jpg) | [入户](inside-review/17657.jpg) |
| 17656 | [原图](Before/17656.jpg) | [同角度](After/17656.jpg) | [入户](inside-review/17656.jpg) |
| 17448 | [原图](Before/17448.jpg) | [同角度](After/17448.jpg) | [入户](inside-review/17448.jpg) |
| 17449 | [原图](Before/17449.jpg) | [同角度](After/17449.jpg) | [入户](inside-review/17449.jpg) |
| 17450 | [原图](Before/17450.jpg) | [同角度](After/17450.jpg) | [入户](inside-review/17450.jpg) |
| 17451 | [原图](Before/17451.jpg) | [同角度](After/17451.jpg) | [入户](inside-review/17451.jpg) |
| 17452 | [原图](Before/17452.jpg) | [同角度](After/17452.jpg) | [入户](inside-review/17452.jpg) |

## 一米左右和街边

[板面和门把](After/JoineryWood.jpg) · [橱窗与窗台](After/JoineryWindow.jpg) · [雨棚内侧](After/JoineryEaves.jpg) · [墙脚和台阶](After/JoineryStone.jpg) · [店角](After/JoineryPlaster.jpg) · [路边](After/JoineryStreet.jpg) · [两米斜光](After/JoinerySide.jpg) · [两米阴影](After/JoineryShade.jpg)

- 旧门上有贯穿玻璃和下部的竖条。改为下部镶板、两面门把和单层玻璃，转轴随门框定位。12 扇门逐扇从关到开取 91 个角度。两个网面顶点在门框检查范围内未越界。未涵盖每件家具碰撞。
- 木边、窗台支托、檐下布棚、卷杆、挂牌按各自开间调整。清除 4 处从街设和建筑重复加载的布棚，另 3 顶与挂牌错开。
- 先按开洞后的实际墙面、方石、木件和瓦面烘焙 48 组顶点数据。木纹顺构件长边。近看按外棱距离调整法线，墙角不靠贴黑线。人行道沿街铺石板，道路和路边使用较细颗粒，街段外渐退。低档保留色差，中档加表面起伏，高档加外棱过渡。限该街段，未替换全图材料。
- 自查仍有问题。门把和绿植辨识度不足。室内还有秋千横梁高光、猫窝和盆栽细节。要按最新要求继续查墙角、沿街地面和树下，不能凭这组照片把下一条街放行。

## 第二轮实走与地面同步

[院子改前](Before/Courts.jpg) · [改后](After/Courts.jpg) · [水果改前](Before/Produce.png) · [改后](After/Produce.png) · [地形点表](ground.csv) · [开合检查](gates.txt)

- 17653 店外两箱共 12 颗水果保留原中心和配色，重新做轮廓、果蒂和果萼，消除平面棱线。午后棚影里深色一箱仍偏暗。
- 17652 和 17653 之间两块院子被地形盖住。修复范围东 8927.00–8936.34，南 7072.73–7091.71。保留院界、房屋、道路和中间 0.54–0.66 米地缝。调整 162 个三角形的高度和法线，平面坐标不变，铺面最大竖向调整 1.415 米。局部重设 139 个地形采样。排除一个既有投影零面积的三角形后，161 个面坡度中位数 28.3% → 8.9%。后巷西墙脚接回旧标高处仍有约 41% 的局部收坡。
- 给地图维护者的点表最后一列是相对游戏双线性基础地形的最终偏移，单位米，**不要累加到已有地基，也不要直接套用到 6 米格网**。按 [station_grade.py](../../../../../tools/country/station_grade.py) 读取 11_9 地块。无需同步道路或房屋位置。
- 复查时发现 17656 和 17657 门前地面高于室内，旧镜头走到门口会高过门楣。现在按地面与门槛分别算眼高。以 [station_traverse.gd](../../../../../tools/country/station_traverse.gd) 在场景中逐间穿过门槛再离开。每间在门槛前后 45 厘米内记录了 28 次转角，全部为 1.567 弧度，离开后全部回到 0。测试采用脚本相机触发实际门扇，不含角色碰撞胶囊。

## 三档画质

Godot 4.6.3 Forward+，RTX 3090，窗口 1920 × 1080，关闭垂直同步，保留游戏 60 帧上限。白天载入后沿北侧同一路段 8.9 米往返，单档 12 秒。记录两次引擎绘制结束之间的实际时间，包含首帧，不计读盘预热。每档一次，不能外推到低配设备、整个地图或完整启动。

| 画质与原始数据 | 内部分辨率系数 | 平均帧率 | 99% 帧耗时不超过 | 最慢一帧 | 超过 33.33 毫秒 |
|---|---:|---:|---:|---:|---:|
| [低](low.csv) | 70% | 60.00 | 18.46 ms | 39.52 ms | 1 |
| [中](medium.csv) | 90% | 60.00 | 18.42 ms | 39.79 ms | 2 |
| [高](high.csv) | 100% | 59.99 | 19.50 ms | 46.84 ms | 2 |

## 复现

每次用新的空目录作为 CAFE_OUT 和独立的用户配置。门前用 [poses.json](poses.json) 原角度，距门约 2.85 米，眼高延用约 1.6 米。街景和近景提高到约 1.7 米。拍摄固定 30 帧，测帧不加固定帧率参数，分别传 low、medium 和 high。

```powershell
godot --headless --path game --script ../tools/country/station_check.gd
godot --path game --resolution 1280x720 --rendering-method forward_plus --disable-vsync --fixed-fps 30 --script ../tools/country/station_review.gd -- --hour=14 --quality=high
godot --path game --resolution 1920x1080 --rendering-method forward_plus --disable-vsync --script ../tools/country/station_review.gd -- --hour=14 --quality=high --measure-street
```

重烘时先按 [station_detail.py](../../../../../tools/country/station_detail.py) 生成构件，再用 Godot 收集开洞后的 48 组数据。Python 需要 NumPy 和 SciPy。

```powershell
godot --path game --resolution 1280x720 --rendering-method forward_plus --fixed-fps 30 --disable-vsync --script ../tools/country/station_scan.gd -- --hour=14 --quality=high
python tools/country/station_finish.py "$env:CAFE_OUT"
```
