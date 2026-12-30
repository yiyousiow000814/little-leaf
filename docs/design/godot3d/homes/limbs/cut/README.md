# 古树近景替换范围和行走复核

依据 [#740 的 6914b995](https://github.com/yiyousiow000814/little-leaf/tree/6914b995a20542df46cbb795fb4ae6f6d1db0cc4/docs/design/world/codex/精灵森林/古树/近看)，保留 V14 路线、碰撞、吊屋和门前平台。

**63 条路中，62 条整段双向通过。** [连续行走](travel.csv)的 126 次里有 124 次走到终点。第 479 路通往 1152 户，最后一跑的第 11 根小梁仍露出台阶。上行停在地图 (3457.974, 3837.838)，下行停在 (3458.047, 3837.950)。与[先前的梁位记录](../../round22/joists/README.md)一致，等地图确认。这次没有改变桥头、梁位或行走规则。

## 旧外观处理

| 内容 | 处理 |
|---|---|
| 大枝下侧与两侧 | B2 980–2200 米、G10 860–1990 米按每米取样，向下两侧各 1.85 弧度。保留每端 150 米、枝背、洞口周围和距离走法 1.5 米内的表面。12 个分区的近、中、远模型分别移除 8,570、6,697、1,596 个三角面。见[分区记录](bark.csv)。整树的地平线备用模型不切，避免近景还在加载时透空。 |
| 木桥和侧路 | 依照 qiao5.py 选出全部 40 座木桥和 23 条侧路，共 6,303.83 米。用游戏原生成器重取这些路的板、扶手和柱子，逐三角形匹配，桥上 269,486 面、侧路 144,064 面全数命中。门前平台、藤篮和其他路线不随近邻关系误删。 |
| 粗叶 | [树冠](../crown/)共用沿路每 40 厘米取样的 17 米排除规则，旧冠近、中、远三档分别命中 25、4、0 面。 |
| 旧直藤和灯 | 游戏已在 places/main.gd 跳过旧的 ElderBark、ElderLeaves、ElderGlow，旧路桥网格没有重复灯。V14 树皮仅由木头轮廓生成，额外校验没有绿杆顶点。屋子资料规定的 216 条承重气根和 91 条带弯曲的装饰藤继续使用原 supports.bin。 |

近景整套就绪后，同一帧换掉旧画面。152 页路桥网格中，69 页只含被替换的物件，另 83 页保留其他物件。碰撞始终取自原网格。Godot 4.6.3 无画面加载后，对 152 页的 299,693 个碰撞三角面逐顶点比对，差异为 0，切回原页也无差异。树皮游走仍使用原 near.bin。

## 验证范围与复现

[静态抽样](walk.csv)按不超过 20 厘米间距检查 31,613 点，未发现缺地面或胶囊阻挡。连续行走使用游戏的迈步方法，每步不超过 9.5 厘米，因此能发现上面的窄梁问题。静态和连续结果逐行与第 22 轮同路线一致。此测试包含树干、桥、扶手、楼板和支撑体，不测家具、相机遮挡或帧率。

从仓库根目录执行，需 Python 3.14、NumPy、SciPy、Shapely 和 Godot 4.6.3。若重烘 lod.bin、paths.bin 或 spans.bin，需一并重建替换索引。

```powershell
python tools/country/bough_cut.py
godot --headless --path game --script "$PWD/docs/design/godot3d/homes/limbs/cut/check.gd"
$env:CAFE_OUT = Join-Path $env:TEMP 'leaf-elder-63'
python tools/country/bough_cut.py --probes $env:CAFE_OUT
godot --headless --path game --script "$PWD/tools/country/bough_probe.gd" -- --travel
```

第一项 Godot 检查退出码为 0。最后一项在第 479 路仍被阻挡时退出码为 1，保留这一项失败。
