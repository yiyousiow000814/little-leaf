# 桥头村 21 号路室内复核

按 #740 `f26bba94` 桥头村房子、里面、装修和共用布料说明，只接入 11735 至 11744。游戏实拍 28 张，使用 Godot 4.6.3 Forward+，RTX 3090，1920×1080。保留原来的入户机位，另拍主要房间、三户楼上和五张细节。

|门牌|逐户处理|同机位与补拍|
|---|---|---|
|11735|豆腐坊的石磨、露石墙和编盘。二楼换回设计指定的扶手椅，楼下三盏灯的吊线顶从 2.850 收到 2.789 米，避开 2.8 米楼板。|[入户](11735-home.jpg) · [楼下](11735-inner.jpg) · [楼上](11735-upper.jpg)|
|11736|压汁机加螺杆、木条、金属圈和铆接，苹果落到槽内，保留挂枝与果酱架。|[入户](11736-home.jpg) · [屋里](11736-inner.jpg) · [压汁机](11736-press.jpg)|
|11737|楼下的照片墙和楼上的盘饰分层处理，楼上木墙裙与窗帘按楼板高度重算。|[入户](11737-home.jpg) · [楼下](11737-inner.jpg) · [楼上](11737-upper.jpg)|
|11738|南瓜壁龛旁的五层果箱补承托、紧固件和分层水果，调整窗帘下摆避开家具。|[入户](11738-home.jpg) · [屋里](11738-inner.jpg) · [果箱](11738-crate.jpg)|
|11739|石磨分上下扇，开磨眼、沟槽，补轴芯和石沿。冷藏罐旁保留石墙。|[入户](11739-home.jpg) · [屋里](11739-inner.jpg)|
|11740|保留罐架转角、侧间和皮扶手椅，检查厨房石磨与桌面的衔接。|[入户](11740-home.jpg) · [屋里](11740-inner.jpg) · [石磨](11740-mill.jpg)|
|11741|石匠家用编盘、蓝色木墙裙和样石台，重新核对挂钟和新墙件的间距。|[入户](11741-home.jpg) · [屋里](11741-inner.jpg)|
|11742|上下两层各三根杆、八串挂件，补固定圈和两块圆牌的吊带，保留帽钩。|[入户](11742-home.jpg) · [楼下](11742-inner.jpg) · [楼上](11742-upper.jpg) · [挂架](11742-rack.jpg)|
|11743|保留稻浪壁画和收成果箱，沿墙调整旧挂件高度，避免盖住画。|[入户](11743-home.jpg) · [屋里](11743-inner.jpg)|
|11744|样石边缘倒圆，补石锤与手柄，复查杯子和卧室旗饰。|[入户](11744-home.jpg) · [屋里](11744-inner.jpg) · [样石台](11744-stone.jpg)|

## 核对范围

- 46 间房，核对 451 件原家具和挂件的模型及变换。474 件装修中 5 件替换原扶手椅，469 件新增，含 40 处灯具。另有 36 块地毯。墙钟、辣椒串和挂勺等 [24 处避让记录](returns.csv) 列出原有平面坐标、前后高度和沿墙比例。
- 124 副窗帘。原楼上窗户高度按整栋计，判断窗帘时误用单层净高。按楼板标高换算后，11735、11737、11742 分别补回 9、12、8 副。逐窗检查内收和下摆。42 种帘褶预存后，一次无画面测试总构建时间由 31.938 降至 7.605 毫秒，此数只测帘褶，不代表游戏帧率。
- [实测](run.txt) 新增 85 个实体碰撞。51 处门洞中心逐个用半径 0.29 米、高 1.82 米的胶囊检查，装修层新增阻挡 0。只覆盖门中点和新装修层，完整路线及门扇归通行验收。[实拍日志](cap.txt) 和 [机位](poses.json) 可复查。
- 11742 首层主意写晾围裙和毛巾，摆件清单写八串小旗，按明细保留小旗，待地图核定。11740 侧间门口另见黑线，核对门洞范围内没有本层护墙板，交门套及外壳复查。11735 楼下开门后右缘受门扇遮挡，11737 墙钟附近仍偏密。图片未为避开这些情况更换入户角度。

## 复现

`$codex` 指向上述提交的 docs/design/world/codex，`$godot` 指向 Godot 4.6.3 控制台程序，`$env:CAFE_OUT` 预设为空目录。

```powershell
$env:PYTHONPATH="tools/town;tools/wheat"
python tools/country/qiaotou_inside.py $codex
& $godot --headless --path game --script "$PWD/tools/country/qiaotou_folds.gd"
& $godot --headless --path game --script "$PWD/tools/country/qiaotou_inside_check.gd"
Copy-Item docs/design/godot3d/homes/streets/qiaotou/inside/poses.json $env:CAFE_OUT
& $godot --rendering-method forward_plus --gpu-index 0 --resolution 1920x1080 --disable-vsync --path game --script "$PWD/tools/country/street_visit.gd" -- --quality=high
```
