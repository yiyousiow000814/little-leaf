# 贝壳岛 · 壳屋与彩窗

[坐标和调整原因](changes.csv) · [模型与室内摆放数据](../../../../game/shell/pearl.json)

按 #740 的 `7a9ecf0a` 制作，已复核 `67cae632` 的制作资料目录未变。地图门点优先。原风铃亭保留，74 栋新壳屋另加候船厅和钟楼。65 户、195 个床位、37 户睡眠布帘，三店 49 项家具另有三个泡壳池。钟楼与教堂共享地图编号，候船厅无指定门点，开口朝海。街道、海岸、原地形和车位未重画。彩光采用与窗相同的拼片图案模拟，不计算逐片折射。日夜为同一位置实拍。

## 复查

Godot 4.6.3，工作目录为仓库根。启动 `res://shell/island.tscn` 可用 N 切换日夜，F 进入步行，Tab 切换门口。已有交通演示由自己的时钟控制。以下命令中 $island 指向该版本的 docs/design/world/codex/贝壳岛，$env:CAFE_OUT 指向可写截图目录。

```powershell
python tools/shell/round_site.py
python tools/shell/pearl.py $island
godot --headless --path game --fixed-fps 60 res://shell/island.tscn -- --check
godot --path game --rendering-method forward_plus --resolution 1360x880 --fixed-fps 30 res://shell/pearl_views.tscn -- --scout
```

| 位置 | 日间 | 入夜 |
|---|---|---|
| 街区俯瞰 | ![街区俯瞰日间](hill.jpg) | ![街区俯瞰夜间](hill_pm.jpg) |
| 教堂前 | ![教堂前日间](street.jpg) | ![教堂前夜间](street_pm.jpg) |
| 钟楼 | ![钟楼日间](spire.jpg) | ![钟楼夜间](spire_pm.jpg) |
| 教堂半圆座席 | ![教堂半圆座席日间](inside.jpg) | ![教堂半圆座席夜间](inside_pm.jpg) |
| 鸟蛤住家 | ![鸟蛤住家日间](home.jpg) | ![鸟蛤住家夜间](home_pm.jpg) |
| 住家起居室 | ![住家起居室日间](bed.jpg) | ![住家起居室夜间](bed_pm.jpg) |
| 海螺住家 | ![海螺住家日间](spiral.jpg) | ![海螺住家夜间](spiral_pm.jpg) |
| 海螺候船厅 | ![海螺候船厅日间](water.jpg) | ![海螺候船厅夜间](water_pm.jpg) |
| 候船厅内 | ![候船厅内日间](hall.jpg) | ![候船厅内夜间](hall_pm.jpg) |
| 杂货铺 | ![杂货铺日间](food.jpg) | ![杂货铺夜间](food_pm.jpg) |
| 船柜台 | ![船柜台日间](store.jpg) | ![船柜台夜间](store_pm.jpg) |
| 烤鱼小馆 | ![烤鱼小馆日间](grill.jpg) | ![烤鱼小馆夜间](grill_pm.jpg) |
| 吧台 | ![吧台日间](dining.jpg) | ![吧台夜间](dining_pm.jpg) |
| 扣子坊内 | ![扣子坊内日间](craft.jpg) | ![扣子坊内夜间](craft_pm.jpg) |
| 扣子坊门前 | ![扣子坊门前日间](button.jpg) | ![扣子坊门前夜间](button_pm.jpg) |
| 全岛 | ![全岛日间](island.jpg) | ![全岛夜间](island_pm.jpg) |
