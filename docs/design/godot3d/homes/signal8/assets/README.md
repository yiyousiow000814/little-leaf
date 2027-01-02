# 共用红绿灯模型复核

采用 [#740 f8a58fa9](https://github.com/yiyousiow000814/little-leaf/tree/f8a58fa98b37bd3221c3a40cb69d6034afa189f8/docs/design/world/codex/共用/红绿灯) 的八款全套资产。新增小叶镇、枫林城、灯河港各两件，合计 17 件模型，含独立行人矮款及星川横臂款。[近远两档实测](native.csv)共 164 个原始材质分组。与前五款版本 `3084de3e9` 对照，原有 22 份压缩几何数据均未改变。

| 新增款式 | 近景面数 | 远景面数 | 行人矮款近景 | 行人矮款远景 |
|---|---:|---:|---:|---:|
| 小叶镇 | 15,682 | 1,900 | 7,960 | 1,901 |
| 枫林城 | 12,704 | 1,907 | 4,612 | 1,323 |
| 灯河港 | 13,244 | 1,923 | 4,696 | 1,340 |

- 面数包括底座原轮廓下延 5 厘米的侧壁，未计游戏中单独的光晕。完整计数见[逐杆切换记录](../live/posts.csv)。监测到第一版枫林城远模屋脊装饰有 6 毫米断层，已在木顶和旧铜衔接处保留原接环。当前 17 个远模逐个通过垂直高度覆盖检查。
- Godot 4.6.3 导入源 GLB 后与游戏网格逐组比对，地上部分的材质名、索引与颜色通道全等。顶点最大差值 0.119 毫米，法线向量差值最长 0.002735。六份材质程序和 11 张纹理与本版提交逐字节相同。新增三款使用各自对应的站立与行走图标。
- [正面、斜侧、侧面剪影](silhouette.csv)以每米 100 个采样点比对。新增 18 组投影中，最低交并比为小叶镇正面 91.65%。这项检查只核对几何外轮廓，换灯另见[运行时复核](../live/)。

## 复现

在工程根目录运行。使用 NumPy、SciPy、fast-simplification 0.2.0、Pillow。最后一个参数指向上面提交中的 `模型` 文件夹，需保留全部 17 份 GLB 的原名。

```text
python tools/country/signal_assets.py
python docs/design/godot3d/homes/signal8/assets/silhouette.py
godot --headless --path game --script ../docs/design/godot3d/homes/signal8/assets/test.gd -- /path/to/模型
```

本轮游戏模型库 `game/terrain/signals/models.bin` SHA-256 为 `621ad2c6be5618d2faab265d2c8547a1b09e56813794e37ddf547ff6d77ce04e`。
