# 麦丘村第二批 · 11051 实机未通过

A12 / A16 / A15 / A08 / A01 / A18 整村。[作者清单](https://github.com/yiyousiow000814/little-leaf/blob/251961bdc184/docs/design/world/codex/进度清单.md) · [接入 1cb4bcae](https://github.com/yiyousiow000814/little-leaf/commit/1cb4bcae2c85dcf22a4c1969da65e05ec850a558) · [独立生成版 f99e4c85](https://github.com/yiyousiow000814/little-leaf/commit/f99e4c85497fcf2fb3a19b4a9e3992d456157cb3)。游戏分支未接入。**请 Moon 保留候选，暂不合入。**

| 旧试装 aafa6898 · 18 扇全开 | 本次 f99e4c85 · 18 扇全开 |
|---|---|
| [![旧试装](before.jpg)](before.jpg) | [![新试装](after.jpg)](after.jpg) |
| 65.34 FPS，1,042 / 3,921 慢帧，26.57% | 84.79 FPS，141 / 5,088 慢帧，2.77% |

两张均为完整游戏实拍，相机 (7311.487, 69.54, 8658.735)，14 时，视角 68°。已逐张看过。逐像素最大通道差超过 8 的 844 个像素均落在壁炉区域，范围 x1123–1223、y593–690。这里看不到整村外墙、地基和路面。[旧全开数据](../joint/all-open-frames.json) 当时有 11096 材质报错。[7505340a 的 6.51%](../revision7505/README.md) 是自动开门，未混入全开对比。本次额外采集渲染计时，后台负载和文件缓存未完全隔离，不能将变化归因于单一改动。

## A18 性能和跨区问题

旧件与共用贴图均已安装。Windows，Godot 4.6.3 7d41c59c4，Compatibility OpenGL，RTX 3090 驱动 595.97，1920×1080，不限帧，关闭垂直同步，窗口有焦点。只取全开 11051。开始、结束及每 60 帧核实 18 扇全开。60.010428 秒所有帧均保留，超过 16,670 微秒的占 2.77123%，高于 1%。P99 21.014 毫秒，P99.9 32.580，最慢 0.1% 六帧均值 39.187，最大 56.442。按帧开始时刻分十秒段，慢帧依次为 37/823、3/876、5/880、12/865、84/762、0/882。按同一门槛，即便去掉第四十到五十秒仍超限，判定使用全部帧。

[原始微秒](open51-11051day.us.gz) · [日志](open51-trace.txt) · [警告](open51-error.txt) · [统计](metrics.json) · [视口计数](open51-counters.f32.gz)。以末 5,088 个过程采样对齐计时区间，渲染 CPU / GPU 均值 8.44 / 7.34 毫秒，两者可重叠。平均 6,463 次绘制，约 2,478 万图元，渲染器报告显存 2,404 MiB。没有单凭均值判定瓶颈。请 Claude 给下一步性能方案，保留原画面和草量。

**绿洲灯具回退。** 两次启动及全开测试都报 `B20: land source changed; retain original light styles pending review`。地下室改动使 [land.gdshader](https://github.com/yiyousiow000814/little-leaf/commit/1cb4bcae2c85dcf22a4c1969da65e05ec850a558) 的 SHA256 从 78f20a0f… 变为 577064cf…，触发 terrain/places/b20_variants.gd:91 与 world_lamps.gd:204。代码跳过符合条件的绿洲高低灯样式替换，尚未实拍绿洲。请确认局部地形改法和原灯兼容方案，不绕过校验。另两条旧警告为 leaf.png、blossom.png 的导出加载方式，非本次共用贴图报错。

**按作者要求止于此处。** 未重测常规开门、另外两户全开、53 院门、80 条路线、11065 转弯、59/63、库房内外及阶梯、22 车位、11 户昼夜远近、跨户贴图 RID、雨天和草。前版照片及云端验证均不作本轮通过依据。

## Windows 生成及复现

- 以独立工作树执行候选 docs/maiqiu-joint-offline-review.md。首次稀疏检出少工具和序号表，补出同提交原文件后在新空目录从头执行。[28 组编号](bake2.log.txt) 全对，快照 10,848,445 字节、Git 347dac9b，清单 43be7224 与候选已跟踪文件相同。[读取](verify.log.txt) 123/123，[索引](atlas_verify.log.txt) 16/16。
- 按 texture-share/FINAL_NATIVE_QA_CHECKLIST.md 核对 412 个输入，先用原导入参数导入 14 张图，再执行作者转换，412 个输出及 14 张图逐哈希通过。移出 290 份对应的旧 scn 和 md5 到工作树外，官方编辑器 --headless --import 完成 290 次保存，0 解码错误、0 缺图报错。导入后参数复核一致。[贴图](seed.result.txt) / [模型](native.result.txt) 进程退出均为 0。生成提交只含 290 个 GLB、14 张图、14 个导入设置、1 个快照，共 319 路径，tree `8b1c1e97ae1f5e6a13973bd058ba5f406288a2ee`。
- [首次](boot-first-trace.txt) / [再次](boot-repeat-trace.txt) 运行 [boot.gd](../v7/boot.gd) 到区域稳定为 26.99 / 21.04 秒，预检 4.018 / 3.390 秒。未清系统缓存。进程峰值工作集 3425 / 3314 MiB，稳定时渲染器报告 2383 MiB（含贴图 1416 MiB）。[首次采样](boot-first-process.csv.gz) / [再次](boot-repeat-process.csv.gz) / [全开](open51-process.csv.gz) 每 250 毫秒记录经过毫秒、工作集和峰值字节、累计 CPU 时间的 100 纳秒单位。
- 在独立完整生成版目录运行 Godot，使用 `--path game --windowed --resolution 1920x1080 --disable-vsync --script <open51.gd绝对路径> -- <空输出目录> <shots.json绝对路径>`。[计时脚本](open51.gd) 引用上级 [open.gd](../open.gd)。用 [metrics.py](metrics.py) 读取输出目录的上一级。原始计数每行 7 个小端浮点值，依次是视口 CPU、GPU、处理、物理毫秒、绘制次数、图元数和显存 MiB。
