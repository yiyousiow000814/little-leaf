# 小叶镇站前街 3D 街景和室内实走

独立场景 `game/station/preview.tscn`。沿用 Godot 工程，没有修改默认启动场景。推荐 Godot 4.6.3 Forward+。空格切换巡览和手动模式，Home 回到咖啡馆。手动时按左右键沿街移动，拖动旋转，滚轮缩放，Esc 退出。

## 数据来源

* [#740](https://github.com/yiyousiow000814/little-leaf/pull/740) 的 b1a6dd9d9237cca6aceecfc95f9434da9e1d947d，原始 tools/world_map/data/world_data.tar.xz，Git blob 282643d752d77ac34f285389329274f8d7d1f6f7。
* 原点取自站前街 12 号。地图的东、南、高转到 Godot 的 X、Z、Y，一单位一米。街线长 1084 米，路宽 16 米，每侧人行道 3 米。沿街 28 个地址的平面轮廓、朝向、门点和源标高保存在 street.json。街道以原始高度折线为准，横坡简化。为避免斜坡穿地，13 栋店屋把门槛抬高了 1.49 至 2.40 米，保留相对层高。原始值和预览值分别是 base、level。
* Blender 文件来自 docs/art-audio/blender。Blossom 和 Coaches 提供车辆，Willow 提供候车亭，WillowRoad 提供排水格栅，Oak 提供广场桌椅和店前盆栽。候车亭从长亭截取一跨。材质从原文件提取基色后适配街景照明。建筑立面、瓦面、植被、钟面、橱窗等为本次场景制作。
* 这是独立的街景演示。车辆只沿街行驶，不运行调度和全路网规则。俯瞰模式关闭演示车流。没有人物、NPC 寻路、商店交互或正式存档逻辑。街道以外的背景房屋和地形仅供远景。Blender 编辑副本含静态街景网格和物件，文字、交通、动态材质及灯光在 Godot 中加载。

## 复现

在仓库根目录启动。已有 game/station 下的编译资源时只需最后一行。重建需要 Blender 4.5.9、Python 3、NumPy 和 Shapely 2.1 以上。将上述原始压缩包保存到 QA3D/Station/world.tar.xz，变量 $bl 和 $god 指向对应程序。

```powershell
$lab = (Resolve-Path QA3D/Station).Path
python tools/station/extract.py $lab
& $bl --background --factory-startup --python-exit-code 2 -P tools/station/blender.py -- $lab
python tools/station/street.py $lab
python tools/station/verify.py $lab
python tools/station/clearance.py
& $god --path game --rendering-method forward_plus --scene res://station/preview.tscn -- --walktest
& $bl --background --factory-startup --python-exit-code 2 -P tools/station/archive.py -- $lab
& $god --path game --rendering-method forward_plus --resolution 1600x900 --scene res://station/preview.tscn
```

录制时设置环境变量 CAFE_OUT 为独立空目录，在最后一行加入 `--audio-driver Dummy --fixed-fps 30 --disable-vsync -- --record`，长街俯瞰使用 `--survey` 替换 `--record`。帧序列分别是 %05d.jpg 和 r%05d.jpg。视频为 30 帧每秒固定步长录制，不代表实时帧率。


## 实走范围

F 从咖啡馆外开始。WASD 移动，按住鼠标左键拖动看四周，方向键左右转身。Page Up 和 Page Down 可直接切换到上一个或下一个门外，F 或 Esc 结束步行。普通步行不加载其它场景。各楼层之间通过楼梯连通，出门后也可以连续步行至对面店铺。室外漫游只为近街预览，未完整处理远景房屋、车流和街边小物的碰撞。

本次包括站前街 28 个门牌、小叶车站、钟楼、旧楼巷 1 号和两间无号小店，共 33 栋 90 层。房间分隔、楼梯和陈设是按占地新设计的。层高按 3 米，视线高 1.595 米，通行检查用宽 0.58 米、高 1.82 米的包围体。窗户和橱窗用装饰展示面，门和楼梯井有实际开口。18、20 号台阶沿墙转向，旧楼由长阶连接街面。绕行测试按每栋的入口、通道、每层楼梯平台和返程采样，额外实走咖啡馆外到家具店的路线。没有逐平方米验证所有可移动区域。

--visit 录制 74 秒四处实走（w%05d.jpg），--doors 依次录制所有门口（d%05d.jpg），--fronts 隐藏背街背景房屋并导出 28 张独立门面图。Station-Rooms.blend 是带家具和门扇的编辑副本。重建时 Blender 静态家具从同一组模型实例化。场景网格分装在 game/station/street.bin 和 rooms.bin，原模型资源在 willow.bin，桌面版独立预览按上述命令启动。
