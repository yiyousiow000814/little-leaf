# 小叶镇站前街第一段 · 从街面到后房

[设计 e3ac664e](https://github.com/yiyousiow000814/little-leaf/tree/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex) · [上一轮](../field/README.md) · [全图核对范围](../../audit/README.md) · [两站月台](../../platform/README.md) · [吊屋支承](../../arbor/README.md) · [待地图核对的坐标](../../fieldnotes/README.md)

小叶镇东 8910–8985、南 7075–7130 米，首段 12 栋待书面复查。未移动街线、门位或房屋，咖啡馆 17369 不在这次施工范围。游戏仍使用 7aa07995 世界数据加局部更新。以下是 Godot 连续世界实拍，无后期调色。

| 北侧出发 | 另一端回望 | 傍晚 |
| --- | --- | --- |
| ![北](North0.jpg) | ![南](South0.jpg) | ![傍晚](Evening.jpg) |

## 近看后改了什么

| 位置 | 原来 | 本次 |
| --- | --- | --- |
| 17448 冷启动，原先开门五金在进街时逐件生成，实体墙来得比家具慢。改为预存同一套铰链局部网格，室内等相应外墙就位。两图都在约第 88 帧取样 | ![外墙未到](Late.png) | ![整栋已到](Early.png) |
| 17451 窗边，补肩部接头、木销、玻璃压条 | ![改前](OldFace-Near17451.png) | ![改后](Steady-Near17451.png) |
| 17654 内门，保留锁高和木色，把方形把手改成弯曲的铜柄和车制底座，横档与立梃的木纹各顺其方向。近照固定关门，开关另测 | ![旧柄](Flat.jpg) | ![铜柄](Turned.jpg) |

[十二栋窗边](Steady-Near.jpg) · [十二栋檐口](Steady-Roof.jpg) · [绕开树复查 17451](Roof17451.png) · [17657 窗](Near17657.png) · [花茎、花蕊与盆沿](../flowers/README.md) · [院墙脚、铺石和排水](../grade2/README.md)

## 按门牌复查

门前约 2.85 米。楼上按原房间机位复拍。右列近照与店面在同一栋，铜柄特写取最靠入口的内门。

| 楼号 | 门前 | 楼上 | 店内及内门 |
| --- | --- | --- | --- |
| 17655 | ![门前 17655](17655-0.jpg) | ![屋内 17655](Inside17655.jpg) | [房间位置](../rooms.json) |
| 17654 | ![门前 17654](17654-0.jpg) | ![屋内 17654](Inside17654.jpg) | [店内](17654-119.jpg) · [内门](Turned.jpg) |
| 17653 | ![门前 17653](17653-0.jpg) | ![屋内 17653](Inside17653.jpg) | [房间位置](../rooms.json) |
| 17652 | ![门前 17652](17652-0.jpg) | ![屋内 17652](Inside17652.jpg) | [房间位置](../rooms.json) |
| 17651 | ![门前 17651](17651-0.jpg) | ![屋内 17651](Inside17651.jpg) | [房间位置](../rooms.json) |
| 17657 | ![门前 17657](17657-0.jpg) | ![屋内 17657](Inside17657.jpg) | [店内](17657-119.jpg) · [内门](Grip17657.jpg) |
| 17656 | ![门前 17656](17656-0.jpg) | ![屋内 17656](Inside17656.jpg) | [房间位置](../rooms.json) |
| 17448 | ![门前 17448](17448-0.jpg) | ![屋内 17448](Inside17448.jpg) | [房间位置](../rooms.json) |
| 17449 | ![门前 17449](17449-0.jpg) | ![屋内 17449](Inside17449.jpg) | [房间位置](../rooms.json) |
| 17450 | ![门前 17450](17450-0.jpg) | ![屋内 17450](Inside17450.jpg) | [店内](17450-119.jpg) · [内门](Grip17450.jpg) |
| 17451 | ![门前 17451](17451-0.jpg) | ![屋内 17451](Inside17451.jpg) | [房间位置](../rooms.json) |
| 17452 | ![门前 17452](17452-0.jpg) | ![屋内 17452](Inside17452.jpg) | [房间位置](../rooms.json) |

## 材料接缝

[外墙](JoineryPlaster.jpg) · [木纹](JoineryWood.jpg) · [窗边](JoineryWindow.jpg) · [檐底](JoineryEaves.jpg) · [墙脚](JoineryStone.jpg) · [路边](JoineryStreet.jpg) · [遮棚](JoineryShade.jpg) · [侧面](JoinerySide.jpg)

- 17450 镜头里的 17449 门槛与石基顶面重叠。检查十二栋前后门洞，地面收口层抬高 2.5 毫米，仍低于室内面层。17452 镜头里的邻楼木楼板与石基侧面共面，厚 125 毫米的板角向中心收 22 毫米。保持门框和行走位置。
- 墙、窗、柜子和室内外门的投影先计算相对相机的位置，减少离世界原点数公里时的轮廓跳动。未调低清晰度，未改画质档位。
- 两个近景区块的单次工作线程用时分别约 4857 → 52 毫秒、1755 → 140 毫秒，局部计时只用于定位。两区块从第 88 帧均未加载，到复测第 22 帧均已加载。未承诺所有机器的加载时间。
- [12 扇前门进出](doors.txt) 都触发开合，门槛范围采样各 28 次。另逐门测试 91 个角度，门框范围越界 0。使用相机触发，未测试角色碰撞。

## 微移检查

Godot 4.6.3，Forward+，RTX 3090，14 时，基线 3affbc77。同机位六帧，每帧横移 0.75 毫米。两个相邻亮度变化方向相反且绝对值都大于 12 记一次反跳。表中累加每个机位反跳两次以上的像素数，包括风动、细边和阴影，不能直接当作缺陷个数。拍摄工具会检查外墙是否就位，超时即失败。

| 检查 | 基线 | 本次 | 本次非零机位 |
| --- | ---: | ---: | ---: |
| [1080p 高，18 机位](1080p.csv) | 5650 | 354 | 14 |
| [768×432 高，站前街 36 机位](street.csv) | 131 | 97 | 13 |
| [768×432 高，其他 69 机位](world.csv) | 56 | 65 | 18 |
| [1080p 高，不移动相机](still.csv) | 未测 | 29 | 5 |
| [1080p 本版高与最高档对照](high-best.csv) | 354 | 221 | 13 |

**尚未通过零闪烁。** [12186 回望](Return.png) 仍有 242，集中在户外屋檐、车和草边。10404 室内 32 → 46。另一个低分辨率组的 [217 临水栏杆](Rail.png) 从 0 到 11。站前街旧样本 17448 有外墙缺失，前后画面内容不同。[街尾蓝屋旁](South780.jpg) 的路缘高差和阴影仍需复查。没有把上述样本剔除。未以抽检代替全图验收。

## 沿街镜头复查

复拍时，第 42.9 秒原路径穿过了街树。把镜头路线在树池前平滑移向商店一侧，越过树梢后回到原路线。没有修改树、道路或玩家碰撞。

| [初次拍摄记录](Walk84-track.csv) | [绕行复测](Walk85-track.csv) |
| --- | --- |
| ![穿过枝叶](Walk84-1287.jpg) | ![树池内侧](Walk85-1287.jpg) |

沿街两段共 1734 组三帧，镜头切换处断开计算。画面缩至 320×180，检查至少 5% 的位置发生超过 24 灰阶的往返变化，或整幅平均亮度偏离相邻两帧的均值至少 10 灰阶。触发复查的组数从 31 变为 0。此项只用于发现大范围遮挡或突变，逐像素闪烁以上表为准。使用 `python tools/country/check_station_walk.py FRAMES track.csv` 读取沿街原帧。

## 复测入口

仓库根目录运行 Godot，脚本相对 game。设置 CAFE_OUT 指向独立空文件夹。站前街沿两侧行走、逐间进入的完整拍摄为 3178 帧，30 帧每秒，镜头段落之间直接切换。

```text
godot --headless --path game --script ../tools/country/station_joinery.gd
godot --headless --path game --script ../tools/country/station_check.gd
godot --path game --resolution 1280x720 --disable-vsync --fixed-fps 30 --script ../tools/country/station_review.gd -- --quality=high --walk-all
godot --path game --resolution 1280x720 --disable-vsync --fixed-fps 30 --script ../tools/country/station_traverse.gd -- --quality=high
godot --path game --resolution 1280x720 --disable-vsync --fixed-fps 30 --script ../tools/country/inner_review.gd -- --quality=high
godot --path game --resolution 1920x1080 --disable-vsync --fixed-fps 30 --script ../tools/country/wall_motion.gd -- --hour=14 --quality=high 17450 17451 17452 17657 10404 12186
python tools/country/check_wall_motion.py BEFORE AFTER report.csv
```

静止组在最后一个 Godot 命令的双横线后加 `--stationary`。重建门网格用第一条命令加 `-- --write`。两组小图按表中门牌去重后替换分辨率与编号。房间全景使用 decor_review.gd 和复制到拍摄目录并改名为 poses.json 的 [rooms.json](../rooms.json)。