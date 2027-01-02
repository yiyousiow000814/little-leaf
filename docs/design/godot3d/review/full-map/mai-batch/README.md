# 麦丘村整村复验 · 安装前

#740 按 7ad1951360d3 第二批，#765 取 0619317c5062（游戏文件 552374ecca04）。这次记录原游戏状况。尚未装入 A12、A16、A15、A08、A01、A18 六包的联合版本，不能判定验收通过。

- [十一户白天](base/day.jpg) · [夜间](base/night.jpg) · [三个室内原机位](base/interiors.jpg)
- [旧院门和院落白天](base/approaches-day.jpg) · [夜间](base/approaches-night.jpg)
- [逐机位统计](base/frames.json) · [设备、相机和警告](base/measure.txt) · [上一轮八门复查](../eight/README.md)

## 十一户并排图

左侧为作者参考，右侧为本次安装前实机。下表列出能从当前视角发现的差异，遮挡不能单独证明物件不存在。参考图中的人物仅用于比例对照。

|门牌与图|联合版复查重点|
|---|---|
|[11057](base/11057.jpg)|缺入口雨棚面、门前铺石和坡道，树篱后只见木边。|
|[11058](base/11058.jpg)|靠车一侧台阶接入草坡，平台与栏杆缺失。|
|[11059](base/11059.jpg)|旧门与地面齐平，设计有外阶、扶手和高窗。推车和斑马线一并核。|
|[11060](base/11060.jpg)|石块立面缺失，门前草坡突降，晾衣架和台阶待核。|
|[11061](base/11061.jpg)|围栏、鸡舍及院内小径缺失，车位紧贴入口。|
|[11062](base/11062.jpg)|山墙小窗、门廊、狗屋和宅前小径待核。|
|[11063](base/11063.jpg)|大窗分格、门旁挂件、桌椅和人行道铺石不同。|
|[11064](base/11064.jpg)|门前铺面缺失，长椅、绿篱与入口错位。|
|[11065](base/11065.jpg)|双山墙石面和阁窗缺失，院门与围墙不同。|
|[11067](base/11067.jpg)|矮墙、窗下花箱与晾晒区不同，烟囱和院门也要核。|
|[13607](base/13607.jpg)|晾衣挡住正面，入口花架与通道缺失，侧后方粮仓待核。|

本次未出现引擎错误。主拍摄日志中有十条资源 UID 回退警告、两条直接加载图片警告，未验证导出包。后续 A18 以 c5617393e792 的三家客厅为准，需补查 S1-071、S1-105、T1-061、R1-064。

## 测量条件

Windows，Godot 4.6.3，Compatibility，RTX 3090，1920×1080，不限帧，垂直同步关闭。完整 world.tscn，定位后锁定镜头和时刻，保留区域加载、氛围和子节点更新。没有玩家输入和驾驶负载。十一户用作者说明的相机、朝向、竖直视角及白天时间，屏幕比例为 16:9，作者参考为 16:10，横向视野略宽。房间用 [8bbb2303 机位](../../../maiqiu/room17/room_bench.gd) 和 place_rooms.gd 里的三户变换。原版未装 17 间新室内，保留原版门状态，不能打开尚不存在的内门。11051 旧墙遮住画面，11084 从屋里能看到屋外。这些机位与新包的全开门负载不同。其余院落用固定观察角度定位。

## 安装前帧耗时

每处 60 秒，采集相邻两次画面绘制完成之间的耗时，保留全部慢帧。千分位为最近秩 P99.9，另存最慢千分之一平均值。表内 16.67 毫秒按严格大于计算。原始 .us.gz 为 gzip 压缩的小端 uint32 微秒。

|位置|平均 FPS|P99.9 毫秒|最慢毫秒|超时帧 / 总帧|比例|
|---|---:|---:|---:|---:|---:|
|11051day|130.3|14.633|17.592|1 / 7818|0.0128%|
|11082day|119.66|15.592|54.361|4 / 7180|0.0557%|
|11084day|101.48|32.433|38.92|662 / 6091|10.8685%|
|11059day|187.83|13.992|21.231|2 / 11270|0.0177%|
|11059night|222.84|8.363|11.159|0 / 13371|0.0%|

11084 安装前已经超过 1% 线，后 20 秒 649 帧超时。稍后抽查时远程桌面与 Godot 同时使用显卡，没有覆盖整个测量窗口的负载记录。保留原数，不据此归因或批准变更。联合版需要记录开门状态和同机位结果，区分原场景慢帧与新增开销。禁止为通过而自行减家具或改光。

## 重跑

先在独立目录建立干净的 Godot 用户数据环境，在仓库根目录运行以下 PowerShell。把 $god 指向官方 4.6.3 控制台程序。report.py 需要 Python 和 Pillow，附加 --boards 可从本地 #740 Git 对象生成设计与实机对照，--before 可加入同一批的旧版目录。复测新版要先核对 17 间与内外门状态，锁住 42、59，保留 59 原阶。以下命令只负责机位与帧耗时，不替代行走和碰撞复查。

```powershell
$q = (Resolve-Path docs/design/godot3d/review/full-map/mai-batch).Path
$work = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
$env:APPDATA = Join-Path $work roaming
$env:LOCALAPPDATA = Join-Path $work local
New-Item -ItemType Directory -Path $env:APPDATA,$env:LOCALAPPDATA,"$work/views","$work/extra" | Out-Null
& $god --path game --windowed --resolution 1920x1080 --disable-vsync --script "$q/compare.gd" -- "$work/views" "$q/shots.json" *> "$work/views/trace.log"
& $god --path game --windowed --resolution 1920x1080 --disable-vsync --script "$q/compare.gd" -- "$work/extra" "$q/approaches.json" approaches *> "$work/extra/trace.log"
python "$q/report.py" "$work/views" "$work/report" --extra "$work/extra"
```
