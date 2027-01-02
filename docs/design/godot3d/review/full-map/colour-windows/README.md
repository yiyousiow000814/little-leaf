# 樱花站、区域调色和屋顶 · Windows 复验

游戏 5c88dc0318bc，#740 3d5ce93d39df。后续 7e7809e43954 只新增停车塔说明、图及记录。对照 [原补丁和设计图](https://github.com/yiyousiow000814/little-leaf/tree/7e7809e43954/docs/design/world/codex/共用/屋顶和樱花车站_补丁) 和 [独立候选 7e05e42b7553](https://github.com/yiyousiow000814/little-leaf/tree/7e05e42b7553/docs/design/godot3d/review/A11-B12-B50)。核对 29 个游戏文件和 B14 共存版本。诊断版本仅取消 scatter()。三个模式使用独立目录，未把候选或诊断写进 765。

**暂缓整包。** 花瓣失去植被距离控制。请作者保留植被选项或给出按画质分档的显示距离。另外请给十项颜色的原相机和取样区域，便于精确复测。

## B12 · 核显实测

i7-14700K、UHD 770，Godot 4.6.3 Forward+，高画质，原生 1920×1080，TAA，垂直同步及帧率上限关闭。14 时晴。原版、整包、诊断关花瓣依次单独启动。每组三个固定机位各连续两轮，每轮 180 帧，静态 FPS 为 1080 帧除以总帧时。计入所有慢帧。步行另列。

|模式|静态 FPS|超过 100 ms 的帧|最长静态帧 ms|启动 / 首个机位等待秒|
|---|---:|---:|---:|---:|
|原版|10.18|254|141.3|11.24 / 38.77|
|整包|9.96|486|141.6|17.99 / 26.81|
|诊断关花瓣|10.19|269|122.6|16.30 / 15.14|

整包较原版低约 2.2%。关花瓣后接近原版，但三个模式都远低于 60 FPS。单次顺序试验，未清系统或驱动缓存，首轮等待含稳定帧，不宜推断加载加速。没有单独 GPU 帧时。引擎 process 计时包含等待，不能当纯 CPU 时间。监测到的物理、绘制、图元、显存和逐帧值见 [分机位表](frames.md)、[原版](stock.jsonl.gz)、[整包](full.jsonl.gz)、[诊断](petals-off.jsonl.gz)。

实载花瓣 2,480 → 22,204，其中地面 20,734、空中 1,470。原版 10 组随植被选项在 10 / 20 / 28 米间切换，整包 62 组均不响应，固定 52 / 70 米。这是实例数量，不能直接换算屏幕可见数或帧率。

原版和诊断走完 29.74 米。整包首次 25 秒到 29.15 米，测试脚本每步时间上限 80 ms，约 10 FPS 时模拟时间短于实际时间。保留失败记录。[另开完整游戏延时到 45 秒](repeat45.jsonl.gz)，同核显同起点 253 帧到 29.74 米，满足终点 0.35 米容差，未遇到阻挡。初版辅助脚本在采样段外调用编辑器专用全局变量读取，报错并返回空值。这些空值全部作废，复走脚本删去该读取，区域检测另外用画面着色器取值。

## A11、B12、B50 · 实拍

RTX 3090，Godot 4.6.3 Compatibility，高画质 1080p。与上面核显计时分开。左右依次为原版和整包。两版各 76 张，逐对核对镜头、时间及雨量，加载检查均通过。脚本固定天气参数，未测试连续天气过渡、雪地或整条跨区路线。原工程有 UID 回退和贴图导出警告。未验证发布包。

- 樱花站 [顺轨](platform-along.jpg) · [对侧月台](platform-across.jpg) · [中央](platform-centre.jpg)。轨道和道砟能正常看到，樱花从红色变粉紫，侧墙石更接近参考。草地偏亮，顶板仍偏暖。[十个独立固定窗口](crops.md) 取每通道中位数，与设计表中间色比。草取樱花镇屋顶角度，轨道和顶板框内混有其他材料。与作者机位、遮罩和统计方法有差异，不能据此认定十项达标或否决作者测试。
- 同一地区依次为街面、斜上、远景、20 时、雨量 0.175、雨量 0.6。七区 [樱花](cherry-1.jpg)、[灯河港](fogport-1.jpg)、[渡口](dukou-1.jpg)、[湖尾](huwei-1.jpg)、[桥头](qiaotou-1.jpg)、[东岔](dongcha-1.jpg)、[白鹤](crane-1.jpg)。三处对照 [枫林](maple-1.jpg)、[小叶](leaf-1.jpg)、[麦丘](wheat-1.jpg)。
- 用独立 8×8 视口读着色器实际收到的日间权重、夜间底光和樱花草地增益。七区晴天权重 1、小雨约 0.498、大雨和夜间 0，对照三处日间权重 0。20 时小叶、麦丘保留自身夜色。[原版日志](stock-views.jsonl) · [整包日志](full-views.jsonl)。
- 本轮只抽查这十处。桥头的斜上镜头主要是公路，湖尾屋顶距离偏远，均需补近景。小叶红屋顶和白鹤弯瓦仍未逐栋验收。未把十处取景当成全地图通过。

## B61 · 旧版现场

[17302 正面、夹层、斜上方和 17278 外观](B61.jpg)。三层停车楼设计楼板相对标高为 0、3.2、6.2 米。实机底层有草，柱间只有一道中间楼板，代码 parking_deck 仅在 3.12 米和顶部 9.2 米铺板，缺少 6.2 米这层。17278 八层塔只有长柱和顶。这里只记录现状，24 座塔的修复另验，17288 等设计。

## 复跑

在有完整导入缓存的基线按候选目录的 candidate_manifest.json 和 diagnostic_manifest.json 分别准备 stock、full、petals-off。安装 Pillow，用 Windows Segoe UI 字体。下例从本目录执行。每个模式单独进程，将 LL_BUNDLE_OUT 指向各自的新目录。GPU 序号须按机器确认。本次核显为 1。

```powershell
# $game 为该模式工程目录，$godot 为 4.6.3 控制台可执行文件
& $godot --gpu-index 1 --path $game --resolution 1920x1080 --windowed --rendering-method forward_plus --disable-vsync --script "$PWD/bundle_benchmark.gd" -- --quality=high "--condition=$mode" "--cases=$PWD/cases.json" --cases-only=platform-along,platform-across,platform-centre,platform-walk --frames=180 --hour=14 --weather=clear --rain=0 --trace-slider=1
# 补走只用 full，换 walk_repeat.gd 和 --cases-only=platform-walk，增加 --walk_seconds=45
# 拍照只用 stock、full，输出到 $out/stockshots 和 $out/fullshots
& $godot --path $game --resolution 1920x1080 --windowed --rendering-method gl_compatibility --disable-vsync --script "$PWD/views.gd" -- --quality=high --weather=clear "--condition=$mode" "--cases=$PWD/cases.json"
python frames.py
python probes.py $out
python sheets.py $out
```

frames.py 读取本目录随附的三份压缩实测记录。新一轮请另存后再生成表。停车楼和塔的四个额外镜头在计时后添加，不在计时名单中。
