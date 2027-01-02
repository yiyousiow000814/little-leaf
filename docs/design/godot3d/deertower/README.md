# 鹿鸣原 · 鹿影塔

[调整坐标](sync.csv) · [机位、照片校验值](cameras.csv)

#740 的塔设计和灯笼步道按 `9c64331f`。保留原有街区 `54502f59`，只在本轮更新 336 和院子、参道，以及地图回答指定的路灯。全区新版坐标精度变化会改变远处路基，未用整片重建覆盖旧街。野树按独立重种批次处理。

- 中心 (26320, 9236)。旧 43 米高塔已替换。实测最高处离基准 33.38 米。十二根圆柱，六圈坡，36 盏低灯，顶层开口、两张弧凳、纸灯和石盆。
- 864 块板各查中线及左右 0.55 米的两列，合计 2,592 个竖向采样。扣除草叶，最小结构净空 2.793 米，中线最小 3.023 米。设计中线平面长 303.42 米，去掉每圈休息段约 9% 坡度。第三圈两块板用替身分别验证碰触触发，没有做可玩角色全程实走。
- 灯笼步道按新版删 22 盏，剩 54 盏，旧石灯保留。需要地图配合：原撞歪的矮灯已被删除，暂把撞歪效果转到最近的 (26732.56, 9239.33)，请确认。
- 新图为 Godot 4.6.3 Forward+，1440 × 900。旧图为同机位 Compatibility，1280 × 800，仅比较轮廓和位置。

## 同机位改前、改后

![原塔](PreviousSpiral.jpg)
![新塔](Spiral.jpg)
![原塔黄昏](PreviousTowerDusk.jpg)
![新塔黄昏](TowerDusk.jpg)

## 实拍

### 第三圈坡上

![第三圈坡上](Ramp.jpg)

### 顶层黄昏

![顶层黄昏](PaperDusk.jpg)

### 俯视塔心

![俯视塔心](Loft.jpg)

### 草原远景

![草原远景](Tower.jpg)

### 接坡处

![接坡处](PorchStair.jpg)

### 坡上夜灯

![坡上夜灯](RampNight.jpg)

### 顶层白天

![顶层白天](Upper.jpg)

### 平台入口

![平台入口](Summit.jpg)

### 石水盆

![石水盆](Basin.jpg)

### 塔下草地

![塔下草地](Grass.jpg)

### 仰视中庭

![仰视中庭](Under.jpg)

### 院钟

![院钟](Bell.jpg)

### 转移的歪灯效果

![转移的歪灯效果](BendNight.jpg)

### 院落俯瞰

![院落俯瞰](High.jpg)

## 核验

从两次 #740 快照分别取出 `docs/design/world/codex`，包括共用数据。在项目根目录运行以下命令。生成全景时预先设置 CAFE_OUT 指向独立输出目录。渲染需完成独立野树批次的松树调整。

```
python tools/town/bake_deertower.py <54502f59>/鹿鸣原 <9c64331f>/鹿鸣原
python tools/town/check_deertower.py <9c64331f>/鹿鸣原
godot --headless --path game --quit-after 120 --script ../tools/town/probe_deer_step.gd
godot --path game --resolution 1440x900 --rendering-method forward_plus --rendering-driver vulkan res://town/antler.tscn -- --photos --survey
```
