# 城镇生活细节复核 · 雨天读书

从[上次记录](../lifenext/ledger.csv)的 3,917 条城镇要求中排除已复核的 10 条，另两条城外记录不在本表。此次新增 [130 条](ledger.csv)，实核 [167 个家具落点](models.csv)。以 #740 `e3ac664e` 及 #765 `5bbfd2a3` 为数据底稿，后图包含本次运行时遮雨修复。未修改摆设与设计。

**新增 21 条静态场景通过，按此口径仍留 3,896 条，包含上次 10 条。** 其中 20 条只核雨天阅读环境。若要验人物坐下阅读，这 20 条仍须保留，按整句仅计 1 条店内陈设通过。尚未逐项查实物的有 3,777 条。

## 雨丝穿进室内

森林小镇 20 户都在一楼店面核到了扶手椅和三座书架。旧版在完整世界下雨时没有注册这些屋顶，雨落在室内书架和椅子前。改用实际加载的 53 毫米水平天花板逐块挡雨。只在雨中首次遇到已加载房间时读取一次现有室内数据。重叠的下层板剔除，院子不整片封住。限这类平顶，特殊曲顶或露梁屋面尚未覆盖。未测性能。

|店号|改前|改后|
|---|---|---|
|8609|[雨天](before/Rain8609.jpg)|[同机位](Rain8609.jpg)|
|18899|[雨天](before/Rain18899.jpg)|[同机位](Rain18899.jpg)|
|2857|[雨天](before/Rain2857.jpg)|[同机位](Rain2857.jpg)|
|15500|[雨天](before/Rain15500.jpg)|[同机位](Rain15500.jpg)|
|5176|[雨天](before/Rain5176.jpg)|[同机位](Rain5176.jpg)|

20 户满雨强度逐一实拍，检查了每把目标椅子中心前后左右 30 厘米上方的遮挡、雨材质接收数量和画面。图名为 Rain 加编号。靠窗有些镜头能看见玻璃反光。静帧不代表运动质量验收。

## 其余 110 条

- [小叶镇 1038](Round.jpg) 对照店面全部顾客餐桌，大小两张都是圆桌。后厨私人用桌不计。
- [旧城区 18020](Dining.jpg) 三套饭桌挤在一起，少一把椅子的细节未体现。[星川 178](Chess.jpg) 六楼棋局可见，但桌椅下沉。[樱花 4868](Daybed.jpg) 最里侧确有长榻，茶盘占用躺卧空间。三条均保留。
- [半山驿 11114](Stone.jpg) 看到木台上的石样。相同描述的 14 户都有该模型，无法证明整块石桌。[枫林城 5999](Fruit.jpg) 等 65 户有晾架，14054 未核到，不据此推定枕内填料。
- 白鹤城 26 份设计写窗只开北边。用一楼作坊窗朝外法向与地图北向夹角不超过 45° 粗筛，24 处有偏离，4410 朝北，13149 没有明确标为作坊的窗。请设计方确认“北边”含义。未移动窗户。

## 复验

在仓库根目录运行 `python -B tools/country/lifetown15.py`，按原句、房间、型号、坐标和朝向核对，核原件哈希并解压网格，结论另含人工看图。Godot 4.6.3 实测 56 分区及 16,802 个轮廓加载回收通过。院子开口、重叠楼板和反序输入回归通过。

```powershell
godot --headless --path game --script res://terrain/rooms/check.gd
godot --headless --path game --script (Resolve-Path tools/country/lifetown15_check.gd).Path
$env:CAFE_OUT = Join-Path $env:TEMP 'town15'
godot --path game --resolution 800x450 --disable-vsync --rendering-method forward_plus --fixed-fps 30 --script (Resolve-Path tools/country/lifetown15.gd).Path -- --hour=14 --quality=high
```
