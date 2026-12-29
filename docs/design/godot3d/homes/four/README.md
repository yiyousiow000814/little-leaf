# 四地房屋外观

Godot 4.6.3 Forward+ 实景，1080 × 648。[机位](views.json) 按 Godot 的 X、Y、Z 顺序记录相机位置、目标、垂直视角和时间。

| 地区 | 地图房屋数 | 俯视 | 街景 |
|---|---:|---|---|
| 千层湾 | 153 | [海湾](sheavesAerial.jpg) | [舟屋](sheavesStreet.jpg) |
| 雪笠村 | 75 | [村落](kasaAerial.jpg) | [263 号草屋](kasaStreet.jpg) |
| 雾泉乡 | 68 | [温泉街](onsenAerial.jpg) | [17361 号](onsenStreet.jpg) |
| 精灵森林 | 30 | [藤桥](sylvanAerial.jpg) | [121 号灯草屋](sylvanStreet.jpg) |

[灯草屋夜景](sylvanNight.jpg) · [127 号空屋](sylvanEmpty.jpg)

## 取材和检查

外观取自 #740。精灵森林更新至 f84f795c。28 栋按新树屋图纸建造，150 号补物屋沿用旧样板，127 号用 135 号外形改为空屋。地图在 127 号旁保留两条藤桥，平台两端均与地图接驳。旧古树保持原状。雪笠村同号附屋跟着主屋显示，共 86 份设计、75 个地图编号。

在仓库已有的城镇构建环境中，令 D 指向展开后的 map 目录。逐地运行下列命令，地名替换为表中的地区名。地形检查读取构建结果。雪笠村和雾泉乡另需各自通过游戏的照片模式输出 godot.log 和 Views 目录。

```powershell
python tools/town/regions.py "$D/精灵森林" houses
python tools/town/check_sylvan_homes.py "$D/精灵森林"
python tools/town/check_kasa.py "$D/雪笠村" "$Photos/kasa"
python tools/town/check_onsen.py "$D/雾泉乡" "$Photos/onsen"
```

树屋逐栋检查一楼地形与草叶、正门外 1.5 米内三条间距 29 厘米的测线，以及 25 条藤桥端点。地形采样和照片用于复核，未覆盖角色逐级走过全部楼梯的过程。
