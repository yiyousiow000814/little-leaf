# 此前的分区记录

以下是本次更新前 #765 的分区截图和坐标存档。当前状态以[本轮记录](README.md)为准。

### 雪山村庄与全图停车 · 5335b992

[同角度实拍与地图清单](https://github.com/yiyousiow000814/little-leaf/blob/5335b9920814980a22ba7c253ef2ade0b06656ba/docs/design/godot3d/grades/README.md)（含 12 秒实录与图册）

核对 #740 至 8810da36，已改缆车站双层墙、墙角和坡面积雪。新表其余车棚、矮墙及 222 条陡路待做。55 片实测 4,569 辆，轮心误差均小于 3 厘米。停车平台均在 5% 内，193 辆街边车仍超坡。

需要地图配合：8 处暂空车位、羊栏路交点、6 处提示砖、白顶峰和雾泉登山道缺图幅，坐标见清单。

缺设计：灯河港 195、189 短货车或更长装卸位。精灵森林古树等新版。

![缆车站墙脚](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/5335b9920814980a22ba7c253ef2ade0b06656ba/docs/design/godot3d/grades/camera-close-Corner.jpg)


### 雾泉乡 · 河谷和野外 · f61851d6

核对 #740 b250e1e7。雾泉乡 21 份地图数据逐文件一致。68 栋建筑和附属件等设计。32 条道路、两座木桥、3 段公路隧道、97 段铜槽、3,837 个水平池、2,980 棵野树。Godot 77 个视角，静态车辆。[30 张实拍和复现方法](https://github.com/yiyousiow000814/little-leaf/blob/f61851d69fb86c342dd8b1b2b51d3b8adb7a60c7/docs/design/godot3d/onsen/README.md) · [坐标和改动](https://github.com/yiyousiow000814/little-leaf/blob/f61851d69fb86c342dd8b1b2b51d3b8adb7a60c7/docs/design/godot3d/onsen/changes.csv) · [地面复核表](https://github.com/yiyousiow000814/little-leaf/blob/f61851d69fb86c342dd8b1b2b51d3b8adb7a60c7/docs/design/godot3d/onsen/grades.csv)。隧道内是路基高度，山顶另建，勿据此削山。

需要地图配合：药草石阶 (23065.6,6896.4) 起点与斑马线重叠，3D 从步道后约 (23058,6892) 接地，需复核坡长。青石坡 (23078,7048) 局部纵坡约 33%。绿车 (23359.6,6846.1) 车身包络压步道约 3.52 平方米，未移动。院界 (23066,6836) 到 (23102,6885) 高差大。眠风环路 (23456.5,6698.4) 短桥两端请统一桥隧分段。房子 229、253 轮廓自交，坐标在表中。[泉田 11 个补点](https://github.com/yiyousiow000814/little-leaf/blob/f61851d69fb86c342dd8b1b2b51d3b8adb7a60c7/docs/design/godot3d/onsen/extra.csv) 只在小物件表，暂用 scale 作半径，请确认。

缺设计：请标出漏水铜槽和桶、干裂池片区的坐标，及洞内照明。汤伯澡堂门、温泉蛋标记、三处遮棚留到建筑阶段。

![河谷俯瞰](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/f61851d69fb86c342dd8b1b2b51d3b8adb7a60c7/docs/design/godot3d/onsen/Aerial.jpg)
![泉田街景](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/f61851d69fb86c342dd8b1b2b51d3b8adb7a60c7/docs/design/godot3d/onsen/ValleyLightDusk.jpg)
![红栏桥](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/f61851d69fb86c342dd8b1b2b51d3b8adb7a60c7/docs/design/godot3d/onsen/Red.jpg)

### 雪笠村 · 无雪季地面 · b7cb5d0c

[30 张 Godot 实拍及复查方法](https://github.com/yiyousiow000814/little-leaf/blob/b7cb5d0c5525d8e16ae3d481910d0c8d0fcd4385/docs/design/godot3d/kasa/README.md) · [地图坐标和改动](https://github.com/yiyousiow000814/little-leaf/blob/b7cb5d0c5525d8e16ae3d481910d0c8d0fcd4385/docs/design/godot3d/kasa/changes.csv) · [30 个地区的屋旁高度对照表](https://github.com/yiyousiow000814/little-leaf/blob/b7cb5d0c5525d8e16ae3d481910d0c8d0fcd4385/docs/design/godot3d/kasa/heights/README.md)

按 #740 75706166 做地面。75 处建筑留空，没改路网、房址或 #740。231 块田按等高线分为 406 级，逐三角形检查田面和地形，校验 2,015 棵野树、49 棵定点树及 545 条物件分类。3 座桥、巴士站与雪见台已入场。车辆静置，未验收通车。

需要地图配合：晒架 (22010, 6270) 在放水田里，(21760, 6390) 在绿田里。红牌坊 (21772, 6162) 离 walk 约 4.68 米，靠车道。请核对干地操作面与小祠入口步道。南桥 (22047.5, 6620.2) 原路局部纵坡约 22%，请复核。东北桥东端紧贴图幅边缘 (22264.6, 6085.2)，山路和河岸待邻区衔接。

需要地图配合：按《地图回答》导出 30 区房屋周边 6 米格心地面差异，普通候选 59,369 点，另列 27,613 条需复核记录。按原值核对后选择采纳，勿整批覆盖或叠加。重点看盐湾 13480 附近 (15633, 8589)，新旧差 −26.74 米。未改旧城区。

缺设计：雪笠村 75 栋建筑与积雪厚度按表等待。16961 号单车棚外梯子在 (22141.1, 6311.5) 暂平放。

![雪笠村南坡](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b7cb5d0c5525d8e16ae3d481910d0c8d0fcd4385/docs/design/godot3d/kasa/Water.jpg)
![田埂旁的晒架](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b7cb5d0c5525d8e16ae3d481910d0c8d0fcd4385/docs/design/godot3d/kasa/Grass.jpg)
![东侧水田里的晒架待核对](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b7cb5d0c5525d8e16ae3d481910d0c8d0fcd4385/docs/design/godot3d/kasa/Rack.jpg)

### 千层湾 · 地面和野外 · fe8182f8

需要地图配合：26 辆车的外接矩形距建筑占地不足 0.45 米，最近处 (23097, 14783.9) 距 8019 号约 0.18 米。请复核车位余量。362 号入口 (22953.7, 14771.9) 离屋体约 3.4 米，预览用木桥接回原点。

缺设计：千层湾 2419 号屋入口 (22990, 14728.4) 文字描述有蓄水田，门前只有碎石地，最近的放水田距门约 75 米。请补田界或说明用途，当前留空。舟屋街低晒架缺位置，站旁 (23092.8, 14421.7) 已有一条 ricerack 记录，依第 24 行也暂不摆放。房屋、店面、室内等完整设计。

[30 张 Godot 实拍及数据](https://github.com/yiyousiow000814/little-leaf/blob/fe8182f88d08b359bf51e2af390e147833630fc0/docs/design/godot3d/sheaves/README.md) · [调整坐标](https://github.com/yiyousiow000814/little-leaf/blob/fe8182f88d08b359bf51e2af390e147833630fc0/docs/design/godot3d/sheaves/changes.csv) · [车辆间距](https://github.com/yiyousiow000814/little-leaf/blob/fe8182f88d08b359bf51e2af390e147833630fc0/docs/design/godot3d/sheaves/clearance.csv) · [四轮处坡度](https://github.com/yiyousiow000814/little-leaf/blob/fe8182f88d08b359bf51e2af390e147833630fc0/docs/design/godot3d/sheaves/wheel-grade.csv) · [梯田](https://github.com/yiyousiow000814/little-leaf/blob/fe8182f88d08b359bf51e2af390e147833630fc0/docs/design/godot3d/sheaves/terraces.csv) · [舟屋水深](https://github.com/yiyousiow000814/little-leaf/blob/fe8182f88d08b359bf51e2af390e147833630fc0/docs/design/godot3d/sheaves/slips.csv)

| 山坡俯瞰 | 舟屋街人眼高度 |
|---|---|
| ![千层湾](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/fe8182f88d08b359bf51e2af390e147833630fc0/docs/design/godot3d/sheaves/Aerial.jpg) | ![街道](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/fe8182f88d08b359bf51e2af390e147833630fc0/docs/design/godot3d/sheaves/Town.jpg) |
| ![暮色梯田](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/fe8182f88d08b359bf51e2af390e147833630fc0/docs/design/godot3d/sheaves/FieldDusk.jpg) | ![田埂](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/fe8182f88d08b359bf51e2af390e147833630fc0/docs/design/godot3d/sheaves/Field.jpg) |
| ![海湾](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/fe8182f88d08b359bf51e2af390e147833630fc0/docs/design/godot3d/sheaves/Cove.jpg) | ![夜间倒影](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/fe8182f88d08b359bf51e2af390e147833630fc0/docs/design/godot3d/sheaves/CoveNight.jpg) |

核对 #740 至 7928af7c。千层湾目录沿用 0bc0e004。613 块田按田块标高分层，228 块放水，44 处草垛。58 栋舟屋下方抽测床面，98 辆小车轮位地面复测，最大纵坡 4.30%，横坡 6.24%。原路和建筑平面没移动。按新顺序暂停建筑，已做外观仅作预览。未验证行船、车辆行驶、人物、室内和性能。草稿不合并。

### 鹿鸣原 · 室外第一轮 · 543d159c

[30 张 Godot 实拍](https://github.com/yiyousiow000814/little-leaf/blob/543d159c38e49707215bad14ffeb75cf5e265bd8/docs/design/godot3d/antler/README.md) · [坐标与调整](https://github.com/yiyousiow000814/little-leaf/blob/543d159c38e49707215bad14ffeb75cf5e265bd8/docs/design/godot3d/antler/changes.csv) · [后檐采样](https://github.com/yiyousiow000814/little-leaf/blob/543d159c38e49707215bad14ffeb75cf5e265bd8/docs/design/godot3d/antler/seams.csv) · [地图清单](https://github.com/yiyousiow000814/little-leaf/blob/543d159c38e49707215bad14ffeb75cf5e265bd8/docs/design/godot3d/antler/inventory.csv)

需要地图配合：鹿影塔 (26320, 9236) 占地 12 × 12 米。六圈爬升 38 米，按中线半径 4.41 米算，平均坡度 22.9%。如果希望接近 10%，保留六圈需要中线半径约 10.1 米，连坡道和护栏建议预留约 24 米直径。灯笼步道有 45 座旧石灯笼距新增矮灯不足 6 米，最近一对仅 1.08 米，见 (26731.8, 9232.2) 和 (26730.8, 9231.8)，请确认是否保留两排。站台边废棚缺独立点，暂放 (26015, 9273)。

| 高处看草原与三条街 | 从街上看屋顶 |
|---|---|
| ![俯瞰鹿鸣原](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/543d159c38e49707215bad14ffeb75cf5e265bd8/docs/design/godot3d/antler/Aerial.jpg) | ![三条街](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/543d159c38e49707215bad14ffeb75cf5e265bd8/docs/design/godot3d/antler/Porch.jpg) |
| ![鹿鸣大殿](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/543d159c38e49707215bad14ffeb75cf5e265bd8/docs/design/godot3d/antler/CourtDusk.jpg) | ![鹿影塔](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/543d159c38e49707215bad14ffeb75cf5e265bd8/docs/design/godot3d/antler/TowerDusk.jpg) |
| ![屋后草坡](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/543d159c38e49707215bad14ffeb75cf5e265bd8/docs/design/godot3d/antler/Back.jpg) | ![灯笼步道](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/543d159c38e49707215bad14ffeb75cf5e265bd8/docs/design/godot3d/antler/PathNight.jpg) |

核对 #740 至 ef920be6。鹿鸣原目录与 54502f59 相同。256 条建筑记录含外围，191 处已标门口，134 栋草顶街屋。保留平面，车站轨面、门前和车位局部整平见表。41 个机位已复拍，未做人物、动物通行、松板音效或室内验收。街屋和远景还有重复感。草稿不合并。

### 长桥镇复拍与全图路面检查 · db9fa6da

[12 组同角度实拍和复核方法](https://github.com/yiyousiow000814/little-leaf/blob/db9fa6dad72c2a920482593cceec07e9a4debfb1/docs/design/godot3d/transfer/README.md) · [3D 改动坐标](https://github.com/yiyousiow000814/little-leaf/blob/db9fa6dad72c2a920482593cceec07e9a4debfb1/docs/design/godot3d/transfer/changes.csv) · [全图统计](https://github.com/yiyousiow000814/little-leaf/blob/db9fa6dad72c2a920482593cceec07e9a4debfb1/docs/design/godot3d/transfer/by_place.csv) · [按地区定位](https://github.com/yiyousiow000814/little-leaf/blob/db9fa6dad72c2a920482593cceec07e9a4debfb1/docs/design/godot3d/transfer/outline.csv)

需要地图配合：已查 #740 最新 90d9cd87（含精灵森林）。42 份路面文件中 4,615 条要素有 952 条未通过几何检查。508 条环自接触、402 条自交、42 条分量点数不足。请优先在导出时排查精度与退化孔洞，保留合法转角。长桥镇第 24 条在 (20960.8, 7609.4294) 附近导致车道面积合并失败。定位表给每条的首个报错点，未认定均为游戏破面。精灵森林有 5 条步道仍记为步道红砖，请核对是否按泥路与河石处理。

需要地图配合：长桥镇 1993 号 (20834.8, 7688.5) 检查棚的低檐由 3.20 提到 4.78 米，最高点 7.80 米不变。三处货车原位留装卸口，无需挪动房子或车。409 号旧桥主跨仍照地图 58 米，说明约 70 米待核对。

| 从高处看长桥镇 | 接站大街傍晚 |
|---|---|
| ![山海与红顶](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/db9fa6dad72c2a920482593cceec07e9a4debfb1/docs/design/godot3d/transfer/Aerial.jpg) | ![店前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/db9fa6dad72c2a920482593cceec07e9a4debfb1/docs/design/godot3d/transfer/LaneDusk.jpg) |
| ![巴士换乘](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/db9fa6dad72c2a920482593cceec07e9a4debfb1/docs/design/godot3d/transfer/Transfer.jpg) | ![货场](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/db9fa6dad72c2a920482593cceec07e9a4debfb1/docs/design/godot3d/transfer/Freight.jpg) |

本轮只改长桥镇外景。补四座巴士候车岛、车身与轮毂、棚下吊灯、车行雪链、商铺陈列及外围山海。原 291 个建筑锚点、门向和道路保留。按 10.4 × 3.3 米货车占位复检，离墙或柱最小水平间隔 0.769 米。Godot 复拍 28 个角度并核对八个时刻。侧墙重复、远处路网和林带过渡仍待改进。未验证行车、人物、室内或性能。其余地区本轮仅查路面源数据，草稿不合并。

### 眠风岛 22 · 长桥镇外景 · f2114496

[场景实拍和复核方法](https://github.com/yiyousiow000814/little-leaf/blob/f2114496a2de9ae8faf4b7de810f44780cdafe98/docs/design/godot3d/viaduct/README.md) · [坐标与改动](https://github.com/yiyousiow000814/little-leaf/blob/f2114496a2de9ae8faf4b7de810f44780cdafe98/docs/design/godot3d/viaduct/changes.csv) · [地图原始清单](https://github.com/yiyousiow000814/little-leaf/blob/f2114496a2de9ae8faf4b7de810f44780cdafe98/docs/design/godot3d/viaduct/inventory.csv)

按照 #740 的 54502f59 制作。保留平面、门向与地图设施，镇内排屋按造型说明分一至三层。长桥站、站台、接站大街、行李街、快慢车巷和换车食堂已接入独立场景。地图含镇内 277 条建筑和周边 14 条，核对 52 条道路、3,023 个物件点、226 个入口和七层模型数据。原 35 个地区建筑锚点及地形高程与 0151f8ff 相同。窗面反光、夜间灯色调整后，复拍樱花小镇、灯河港、雪山村庄、云端城市。

需要地图配合：长桥站桥架 409 的文字为约 70 米，已采用地图 26 × 58 米，中心 (21290, 7548.5)。请确认说明尺寸。其余道路及建筑无需平移。排屋高度、月台西端旧轨和修补位置见表。

| 高处看车站 | 站在接站大街 |
|---|---|
| ![车站夜景](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/f2114496a2de9ae8faf4b7de810f44780cdafe98/docs/design/godot3d/viaduct/BridgeNight.jpg) | ![街景](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/f2114496a2de9ae8faf4b7de810f44780cdafe98/docs/design/godot3d/viaduct/Main.jpg) |

Godot 4.6.3 Forward+ 复核 8 个时刻、174 根活动臂和 1 根锈住的臂。当前用模拟时刻，未接居民行程。独立外景待视觉评审，站前车辆、重复街面、玻璃通透度和跨区边界还需打磨。未验证人物、列车通行或帧率。鹿鸣原、千层湾、雪笠村和雾泉乡待做，保持草稿。

### 世界外景复查 · 0151f8ff

[7 组实拍对照和地图坐标](https://github.com/yiyousiow000814/little-leaf/blob/0151f8ffc62e6ab3a3324836da84f8317b2b3390/docs/design/godot3d/grades/README.md) · [35 区汇总](https://github.com/yiyousiow000814/little-leaf/blob/0151f8ffc62e6ab3a3324836da84f8317b2b3390/docs/design/godot3d/grades/regions.csv) · [高差复查清单](https://github.com/yiyousiow000814/little-leaf/blob/0151f8ffc62e6ab3a3324836da84f8317b2b3390/docs/design/godot3d/grades/review.csv) · [果园点位](https://github.com/yiyousiow000814/little-leaf/blob/0151f8ffc62e6ab3a3324836da84f8317b2b3390/docs/design/godot3d/grades/orchard.csv)

以 eea8c27c 为基准。35 区 15,766 个建筑及构筑物锚点保持平面位置和朝向。在 16 个地区调整地面与 2,508 个建筑基底的衔接，补雪山停车楼外部结构、入口和门前围栏缺口，调整玻璃、屋瓦和草地的色调。

复核 12,675 个门坐标，地面高过门槛 10 厘米以上的点由 599 降至 0，门槛高出地面 1.25 米以上的点由 479 降至 65。高差包含水上屋与台阶，还需复查山坡及部分门前通行。桥头村果园部分点位随生成器变化。未验证角色通行、跨层行车和帧率。保留草稿。

| 小叶镇 429 · 调整前 | 同机位 · 调整后 |
|---|---|
| ![前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0151f8ffc62e6ab3a3324836da84f8317b2b3390/docs/design/godot3d/grades/leaf-before.jpg) | ![后](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0151f8ffc62e6ab3a3324836da84f8317b2b3390/docs/design/godot3d/grades/leaf-after.jpg) |

### 四城街面与樱花 · eea8c27c

[14 组同机位前后对照和坐标](https://github.com/yiyousiow000814/little-leaf/blob/eea8c27cce8fea063d3cc3d9a1b5ce37f2a7b052/docs/design/godot3d/streetcraft/README.md) · [外景导航](https://github.com/yiyousiow000814/little-leaf/blob/eea8c27cce8fea063d3cc3d9a1b5ce37f2a7b052/docs/design/godot3d/regions.md)

保留 #740 平面及现有门向。枫林城补染布门帘，白鹤城补高门五金和木台，灯河港加深窗框、调整夜间灯窗。樱花小镇细分花簇，136 个树池随铺面取高。共 2,888 栋建筑模型更新，无需地图搬迁。

Godot 4.6.3 外景复拍 97 张。核对建筑锚点、门口高程、镜头和道路网格，4,949 个门口通过遮挡筛查。视觉待评审，未测角色通行和帧率。仍为无人物外景草稿，未指定发行版本。

| 花见大道 | 灯河港 |
|---|---|
| ![花见大道](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/eea8c27cce8fea063d3cc3d9a1b5ce37f2a7b052/docs/design/godot3d/cherry/Walk.jpg) | ![灯河港](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/eea8c27cce8fea063d3cc3d9a1b5ce37f2a7b052/docs/design/godot3d/fogport/Glass.jpg) |

### 枫林城 · 复查六处门前坡度 · 0a138b4

[六处门口同机位改前改后](https://github.com/yiyousiow000814/little-leaf/blob/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/maple/slopes.md) · [全部外景导航](https://github.com/yiyousiow000814/little-leaf/blob/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/regions.md)

[外景实拍](https://github.com/yiyousiow000814/little-leaf/blob/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/maple/README.md) · [坐标变化](https://github.com/yiyousiow000814/little-leaf/blob/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/maple/changes.csv) · [地图清单](https://github.com/yiyousiow000814/little-leaf/blob/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/maple/inventory.csv)

#740 2f643644 · 3189 条建筑，175 条道路，19660 个小物件点。六处入口连同铺面一起调坡，门前高差从 78 至 142 厘米降至 12 至 22 厘米。相邻 18745 号地坪也随坡调整。只改高程，保持建筑和道路平面坐标。枫川两岸有 71 座木台、34 幅漂布、14 座晾架和 8 根残桩。全区 554 处天光脊，夜间 262 处亮灯。补了织布街 10002 号木撑和新瓦，锦街市场有 100 个摊位。

需要地图配合：沿用原路网。请复核枫川西岸 5900 至 5906 及六处坡口的高程，具体坐标见表。

| 高处 | 街上 |
|---|---|
| ![高处](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/maple/Stream.jpg) | ![街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a138b437ac93519bfa9a676a86dd06ea2086865/docs/design/godot3d/maple/CanalDoor.jpg) |

### 21/36 · 灯河港 · e5b56c9

[外景实拍](https://github.com/yiyousiow000814/little-leaf/blob/e5b56c9616d85a42dc26f6d584a4806805945d7c/docs/design/godot3d/fogport/README.md) · [坐标变化](https://github.com/yiyousiow000814/little-leaf/blob/e5b56c9616d85a42dc26f6d584a4806805945d7c/docs/design/godot3d/fogport/changes.csv) · [地图清单](https://github.com/yiyousiow000814/little-leaf/blob/e5b56c9616d85a42dc26f6d584a4806805945d7c/docs/design/godot3d/fogport/inventory.csv)

#740 46a79765 · 988 条建筑，77 条道路，6411 个小物件点。旧海关四面钟快七分钟。504 扇灯窗按街道配色，37 处近岸灯窗向河面投下彩色倒影。补齐装卸场、旧船坞、渡轮码头和车站，保留一盏待修煤气灯。

需要地图配合：道路和建筑平面保留。货场中心 (24279.7, 12832.3) 增设 7.75 米装卸平台，保留海床和水位。

| 高处 | 街上 |
|---|---|
| ![高处](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/e5b56c9616d85a42dc26f6d584a4806805945d7c/docs/design/godot3d/fogport/ClockDusk.jpg) | ![街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/e5b56c9616d85a42dc26f6d584a4806805945d7c/docs/design/godot3d/fogport/Glass.jpg) |

### 20/36 · 樱花小镇 · ce4cbd4

[外景实拍](https://github.com/yiyousiow000814/little-leaf/blob/ce4cbd47aa7ecd6f8616c33670c60c76d7e9d434/docs/design/godot3d/cherry/README.md) · [坐标变化](https://github.com/yiyousiow000814/little-leaf/blob/ce4cbd47aa7ecd6f8616c33670c60c76d7e9d434/docs/design/godot3d/cherry/changes.csv) · [地图清单](https://github.com/yiyousiow000814/little-leaf/blob/ce4cbd47aa7ecd6f8616c33670c60c76d7e9d434/docs/design/godot3d/cherry/inventory.csv)

#740 46a79765 · 1080 条建筑，87 条道路，6752 个小物件点。花见大道按底图栽了 250 株行道樱，四月与五月同角度对比见 Walk 和 May。五月复拍加 --month=5。铜皮屋面、茶铺、浴场、河边洗衣阶和三处坡口有近照。

需要地图配合：道路和建筑平面保持原位。12375 号门在边界外约 1.5 米，接入潮见村时复核。

| 高处 | 街上 |
|---|---|
| ![高处](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/ce4cbd47aa7ecd6f8616c33670c60c76d7e9d434/docs/design/godot3d/cherry/Copper.jpg) | ![街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/ce4cbd47aa7ecd6f8616c33670c60c76d7e9d434/docs/design/godot3d/cherry/Walk.jpg) |

### 19/36 · 白鹤城 · 45a99f4

[外景实拍](https://github.com/yiyousiow000814/little-leaf/blob/45a99f4459c4260e759825990f42fa8dc3363b31/docs/design/godot3d/crane/README.md) · [坐标变化](https://github.com/yiyousiow000814/little-leaf/blob/45a99f4459c4260e759825990f42fa8dc3363b31/docs/design/godot3d/crane/changes.csv) · [地图清单](https://github.com/yiyousiow000814/little-leaf/blob/45a99f4459c4260e759825990f42fa8dc3363b31/docs/design/godot3d/crane/inventory.csv)

#740 2f643644 · 1200 条建筑，116 条道路，7782 个小物件点。白鹤楼和四座细塔保留原址。433 座落脚台、1 处封板高门，鹤寿寺檐下有褪色纸鹤。两道护城河接红桥，西侧潮滩有 5 只白鹤。

需要地图配合：老宅大街和盐屋坊等街屋按造型说明补上层，调整表保留原层数。请核对护城河水位和南门两段重叠桥线。

| 高处 | 街上 |
|---|---|
| ![高处](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/45a99f4459c4260e759825990f42fa8dc3363b31/docs/design/godot3d/crane/RoostDusk.jpg) | ![街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/45a99f4459c4260e759825990f42fa8dc3363b31/docs/design/godot3d/crane/Salt.jpg) |

### 18/36 · 枫林城 · ce730f1

[外景实拍](https://github.com/yiyousiow000814/little-leaf/blob/ce730f1cad9cb1e281d48ef2613f8dba957f441d/docs/design/godot3d/maple/README.md) · [坐标变化](https://github.com/yiyousiow000814/little-leaf/blob/ce730f1cad9cb1e281d48ef2613f8dba957f441d/docs/design/godot3d/maple/changes.csv) · [地图清单](https://github.com/yiyousiow000814/little-leaf/blob/ce730f1cad9cb1e281d48ef2613f8dba957f441d/docs/design/godot3d/maple/inventory.csv)

#740 2f643644 · 3189 条建筑，175 条道路，19660 个小物件点。枫川两岸有 71 座木台、34 幅漂布、14 座晾架和 8 根残桩。全区 554 处天光脊，夜间 262 处亮灯。补了织布街 10002 号木撑和新瓦，锦街市场有 100 个摊位。

需要地图配合：请复核枫川西岸 5900 至 5906 一段的底层高程，5902 号原高出街面约 6.52 米。游戏端已调整，未移动平面坐标。另有 6 处靠近陡坡的入口仍需复核，含 18651 和 18652。

| 高处 | 街上 |
|---|---|
| ![高处](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/ce730f1cad9cb1e281d48ef2613f8dba957f441d/docs/design/godot3d/maple/Stream.jpg) | ![街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/ce730f1cad9cb1e281d48ef2613f8dba957f441d/docs/design/godot3d/maple/Loom.jpg) |
