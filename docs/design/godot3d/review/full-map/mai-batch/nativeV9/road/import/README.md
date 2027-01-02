# A12 · 整平原件导入对照与周边检查

**仅诊断。** 在 [f6e4515d 的完整世界](../README.md) 运行两个独立进程。左边使用该版本的默认导入，右边仅在测试进程内加载同一份 GLB 的无压缩缓存。没有写回游戏、移动草面或更改公路。未拿这次诊断代替正式候选复验。

![三车位近看，左为原导入，右为临时换缓存](close.jpg)

[约 97 米高处对照](long.jpg) · [返回原位](return.jpg)

- Windows、Godot 4.6.3、RTX 3090、Compatibility、1920×1080，14 时。相同机位各 9 张实拍。右图的 44 号折角色块和三处错位砖缝消失，拉远再回到原位未复现。未测试其他地区。
- 完整场景下，35、44、51 近处石板三个顶点横向贴图坐标相同的三角面分别从 590/1280、277/591、238/486 降至 0/1280、0/588、0/485。分母按三角形中心是否在车位外圈内筛选，精度会影响边界计数。
- 实际装入场景的 223 个碰撞形状顺序、类型、启用状态、点数组和世界变换的记录逐字节一致，SHA256 为 `d6c2fc56d033deb003a8fd30b9592f47f69cb6be6cf23dadd9eda0f89d7d75d2`。不替代新候选上的实走与射线检查。
- 导入缓存 14,265,152 → 15,339,635 字节。三处近景的 Godot 渲染缓冲统计均增加 7,530,488 字节，约 7.18 MiB。显存总计包含缓冲，不能重复相加。两个进程装载顺序不同，不从本次读数推断启动、帧率或整机内存变化。

## 请 Claude 确认两处边界

![左俯视，右近看](edgeviews.jpg)

1. **51 墙脚**。两版都有绿色尖角。坐标 (7316.343, 8682.061)，原件 `块_114_135` 表面 9 的院子草面 Y 68.370922，表面 5 的车位石板 Y 68.369037，草面高约 1.88 毫米。实机像素 (1595,647) 命中两面。这里重叠的是原件地表，踏板禁种不会消除草面。请确认墙脚要保留哪一侧边线。
2. **44 附近车道**。从车位往外约 24 米，(7473.591,8467.309) 周围，深色车道和浅色路口之间有锯齿分界，远近都看得见。两版远景都有。远景两侧射线命中 `terrain/hand/lane.gdshader` 同一实例 1787 和 1751 面，近处再次取样。此次裁剪只处理旧 Cobbles，未触及该车道。请确认路口的铺装分界和色差是否保留。未断定是哪个着色参数造成。

## 复测

[脚本和原始记录](records.zip) SHA256 `33f732ec5187fb36e861c282f7b362c027220819d6b6280137bd73ff5f699a45`。含每组实机日志和碰撞表，单帧照片另以本页对照图呈现。将 ZIP 解压到独立目录，在解压根运行。ROOT 是已用官方 Godot 4.6.3 导入的 f6e4515d 完整仓库，GODOT 是可执行文件。使用 Python、NumPy、Pillow 和 Windows 微软雅黑。输出用新目录。

```text
python qa/roadcheck.py . . diagnostic --logs-only
python qa/wall51.py ROOT
python qa/test_import44.py GODOT ROOT uv-compare
python qa/retest.py GODOT ROOT fresh roadcheck cacheonly edgeRoad
python qa/roadcheck.py fresh fresh diagnostic
```

诊断时 cacheonly 的 SOURCE 行记录原项目设置，CACHE_ONLY 行是实际替换的缓存。最终候选有自己的导入设置，须用完整、干净导入的候选仓库另跑，跳过缓存替换。

```text
python qa/retest.py GODOT CANDIDATE after roadcheck
python qa/roadcheck.py fresh after
```
