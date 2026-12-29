# 总入口第 6 项 · 走测基线

基准游戏 #765 961f9646f1fb9f350b90169a651c03faac127f9b，设计 #740 0f106335ae3e0f0a1d6ce018573d2dc2add4149c。先测公共与大型建筑，再测店和其他用途、星川住家。按资料用途分组，含城外等 58 个来源，不能当成 58 个城镇或全图所有建筑。未把 15 栋专项另加。

先读 summary.csv、districts.csv。以地区和编号为联合键。6,422 栋首轮 5,094 栋通过。对 611 栋用设计里的另一扇门或沿原路的另一街边点重走，新增 76 栋，合计 5,170 栋 13,390 层，1,252 栋待查。原路仍有问题的记录保留在 main.csv；retry.csv 的 gate 和 street 从 0 起算，记录替代入口和街边点。total.csv 优先取成功的复测。首次 7 批及替代线 2 批曾有引擎告警，空白环境重跑核对了结果和原因。走测不代替人工审美验收。

review.csv 收录这轮还没有通路证明的项。path 可能是寻路没找到，不能据此说图纸有误。没有入口或匹配不上已烘焙室内的 306 条公共与大型记录另在 unmatched.csv，含小型附属物，不列入 6,422。真实碰撞角色从街头开始，抵达图纸各层再走回原点，未改行走参数。逐步检查水平不超 0.053 米，垂直不超 0.29701 米，返程与起点距离不超 0.0101 米。

## 复跑

用带上述两个提交的仓库，在基准版本根目录运行。用本目录 alternate.py、combine.py 或新版 tools/country/through_alternate.py、through_combine.py。Python 需 NumPy 及 Shapely 2.1，Godot 4.6.3。以下参数均为本机绝对路径，三个输出目录从空白开始。

```powershell
python tools/country/through_walk.py $main
python tools/country/through_batches.py $main --workers 4 --godot $godot
python tools/country/through_alternate.py $main $godot $retry
python tools/country/through_combine.py $main $retry $verified
```

through_walk.gd SHA-256 5537d7743869d0444709e7e98d8b55c9fc4ccca3dc0f290e3ffbaabad21b4aa2。此表固定于修补灯河港、沙漠绿洲和旋梯之前。后续结果由上级表按相同键逐栋更新。
