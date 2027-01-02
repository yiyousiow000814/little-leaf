# 小叶镇的车，等用户看

[返回住家与街景](../README.md) · [设计与车型限制](https://github.com/yiyousiow000814/little-leaf/blob/21f3a51e80b4101a14d1ee64655c5613cf6cae75/docs/design/world/codex/共用/车打磨/说明.md)

仅在连续世界的站前街 Little Leaf Café 前停一辆，地图 (8954.0, 7096.60)。保留小叶镇原来的薄荷绿、短鼻、右舵和轮距。轮胎保留白边，泥点收在轮拱和底沿。侧线绕开铰链，原来两侧都有的油箱口改成右侧一个。仪表木边、椅面缝线、遮阳板、脚垫、门袋、转向灯和制动盘可近看。车牌独立切中英文。窗和镜子用周围街景的反射探针，未做逐帧平面镜。

## 实拍

Godot 4.6.3，Forward+，1920 × 1080。原帧直接保存。小熊沿用原有模型，仅用于两张试坐图，开门时转头，驾驶视角隐藏头部。没有加入日常人物、第二种车型或可驾驶玩法。

### 街对面 · 视线高 1.62 米

![街对面 · 视线高 1.62 米](across.png)

### 斜前方 · 车灯和漆

![斜前方 · 车灯和漆](nose.png)

### 车尾

![车尾](back.png)

### 轮胎与轮拱

![轮胎与轮拱](tire.png)

### 打开驾驶门 · 右舵试坐

![打开驾驶门 · 右舵试坐](seat.png)

### 驾驶位往前看

![驾驶位往前看](dash.png)

### 傍晚亮灯

![傍晚亮灯](lights.png)

### 前盖下

![前盖下](hood.png)

### 尾门内

![尾门内](load.png)

## 负载与复测

|车身档位|三角形|切换方式|
|---|---:|---|
|近|82,882|15 米内或开门时回近景|
|中|32,508|离开 18 米转中景，从远处走近到 41 米也回中景|
|远|3,260|超过 48 米|

按烘焙后网格的索引计一次，不含试坐角色、动态车牌、描线与投影的重复绘制。保留 21 个近景分件，换档时车漆和车窗用 0.25 秒互补过渡。实机经过 18.5、49、39、13 米依次为中远中近。四个轮位与路面射线高度差都在 1 毫米内。三档各测 61 个合页姿势，方向盘、前轮、固定刹车钳、四组灯分别检查。试坐没有验证实际上下车动作。退出时有 7 个纹理 RID 的引擎警告，仍需排查。

[同一机位十辆样车](ten.png) · [原始数据](samples.csv)。保持机位、天空和场景一致，关闭帧率上限与垂直同步，预热后按 0、10、10、0 各取 240 帧。对照组隐藏车辆及探针，十车共享探针，2 辆近景、8 辆中景。表内汇总两次各 480 帧，最大帧时不剔除尖峰。未计加载和首次烘焙。

|1920 × 1080|空街 FPS|十辆 FPS|变化 FPS|最大帧时 ms（空街 / 十辆）|
|---|---:|---:|---:|---:|
|RTX 3090 high|201.14|188.72|-12.42|5.445 / 5.82|
|UHD 770 low|23.84|21.32|-2.51|51.412 / 61.965|

[实拍脚本](views.gd) · [帧时脚本](bench.gd) · [开合测试](check.gd)。设置 CAFE_OUT 为已存在的输出目录，从仓库根运行，UHD 770 使用对应设备号和 low 档。

```sh
godot --path game --resolution 1920x1080 --disable-vsync --script ../docs/design/godot3d/homes/leafcar/views.gd -- --quality=high
godot --path game --resolution 1920x1080 --disable-vsync --script ../docs/design/godot3d/homes/leafcar/bench.gd -- --quality=high
godot --headless --path game --script ../docs/design/godot3d/homes/leafcar/check.gd
```

游戏可直接读取提交的三档资源。若重烘，先取得 #740 的 21f3a51e 对象，运行 `python game/terrain/leafcar/originals.py` 取回三份原件，再运行 `godot --headless --path game --script res://terrain/leafcar/bake.gd`。
