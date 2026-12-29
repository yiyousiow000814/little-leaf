# 城镇楼梯与日常用品

[回本轮总表](../canopy16/README.md) · [198 条核对结果与位置](ledger.csv)

对照 #740 的 12 月 29 日说明。旧句子只用来找可能有矛盾的地方，不再逐句摆物。排除站前街首段和之前查过的行后，比对了 18 个地区的楼层表、实装楼层与阶梯索引。

- 130 条写到楼梯但只有一层，另有 7 条一层带台阶，未增加虚构的楼梯、脚印或水渍。
- 59 条有多层，按参考保留现状。另 1 条同号对应多栋，不按编号强行套用。
- 雪山村 2567 在已有的扶手上系了三小束草药，绕过立柱，向走道外侧垂落。七个试摆位置仅留这一户。未实现气味。

|原楼梯|同机位实拍|
|---|---|
|![原先](before/Herbs2567.jpg)|![晾草](Herbs2567.jpg)|

运行 `python tools/country/lifetown16.py` 生成核对表。设置空目录为 `CAFE_OUT`，用 Godot 4.6.3 复拍。

```powershell
godot --path game --resolution 960x540 --rendering-method forward_plus --fixed-fps 30 --script (Resolve-Path tools/country/lifetown16.gd).Path -- --hour=14 --quality=high --pick Herbs2567
```
