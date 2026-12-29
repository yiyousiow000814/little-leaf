# 全图进度核查 · 站前街首段待审

[总览](../README.md) · [首段证据](#小叶镇站前街) · [材料与古树](#本轮设计变更) · [检查清单](#检查清单) · [地图与地面](#地图与地面) · [屋内与装修](#屋内与装修) · [58 项地区明细](#地区明细)

本页固定对照 [#740 设计 e3ac664e][spec] 与 [#765 游戏 3dbbe63b][game]。重新读取两个提交中的设计表、游戏索引、相机脚本和实测数据。游戏照片与帧率来自已提交的实测，本次核查未重新录制。后续提交另计。

**「粗做约九成、精修不到 1%」是对进度的估计。** 设计没有把地形、全图连接、房屋、室内、美术和通行分配成可相加的工作量。能核验的是以下不同单位的数量。即使一地有了模型，也要走过每段街、进屋看过并取得书面反馈，才能按新规则计为完成。

| 可以复查的进度 | 数量 | 还不能据此判定什么 |
|---|---:|---|
| [地区索引](#地区明细) | 57 地有 19,598 个外观单元，56 地进了共用室内表，另有 97 格城外地表 | 含附属物，贝壳岛单列。换底图、接缝、设施和实走未全部核清 |
| [室内调度](#屋内与装修) | 计入南角和城外后 17,436 份 | 包含敞面和公共建筑，各处家具未全走通 |
| [新版分户装修][decor] | 19,994 条设计里有 20 条在游戏计划中按地区和编号对上，约 0.10% | 仅反映此份计划的覆盖率。其余 19,974 条未在该计划中核实，不能由此倒推多少户没有基础室内 |
| [首段](../station12/Street.md) | 1 段 12 栋有内外复拍，另有公园路 8 栋装修样板 | [检查目录][checks]仍只有旧检查及其图片，未见给这一段写「可以」。按此口径已获书面通过 0 段 |
| [画面稳定性](../quality/Residual.md) | 69 个微移机位中仍有 19 个出现重复反跳 | 仍需定位闪动。没有证明全图稳定或达到了成品画质 |

区分「粗版」「待核」和「暂停」。前者已有基础场景，待核表示缺少对应范围的证据，暂停则按最新设计保留原状。以下包括旧检查的处置结果、未过项和设计限制。每个数字只对注明的范围负责。

## 小叶镇站前街

范围为咖啡馆前 x 8910–8985、y 7075–7130。北边 17655、17654、17653、17652、17651，南边 17657、17656、17448、17449、17450、17451、17452。17655 在 `站前街.json`，其他 11 栋在 `没有街名.json`。不改咖啡馆 17369。

| 核查项 | 已有证据 | 待做或限制 |
|---|---|---|
| 街面和近景 | [街景与门面前后图](../station12/Street.md)有两端白天、黄昏、12 栋门前、墙面、木头、窗边、檐下、台阶墙脚、路边及两张斜光与阴影。[二楼复拍](../station12/inside-review/README.md)有 12 张门内图和 17449、17652、17654 三张近照 | 27 张所需题材已有对应图。原门前对比距门约 2.85 米，沿用约 1.6 米眼高。新版街景和近景按约 1.7 米设置。仍需按新眼高统一抽查原角度、补查树下、墙角和地面。具体相机见[实拍脚本](../../../../../tools/country/station_review.gd) |
| 行走和开门 | [28.5 秒实录](../station12/Street.mp4)入镜 17654 和 17449 两间。[开合记录](../station12/gates.txt)另测全部 12 扇，每门在门槛附近取 28 个样本，最小开角 1.567 弧度，离开后均回零 | 实录分段切镜。脚本相机触发门扇，不能替代带角色碰撞的全程实走。楼上另测 63 个门中心与 58 个装修碰撞盒，未覆盖每件家具 |
| 局部地面 | 17652 和 17653 两院修正 162 个三角形，除一个零投影面积面，坡度中位数 28.3% 降至 8.9%。房屋和道路平面未动 | 后巷西墙脚局部仍约 41%。给地图方的[139 个地形点](../station12/ground.csv)为 11_9 地块相对双线性基础地面的最终偏移，不能再累加或直接套到 6 米格网 |
| 屋内外细节 | [同机位近看](../station12/inside-review/README.md)可查衣架、铜壶、炉门、轮子、窗帘和床品。街面调整门把、布棚、窗台与 17653 两箱水果 | 暗部一箱水果、门把和绿植仍难辨。17651 秋千梁高光、17449 猫窝、17652 盆栽仍需改进。逐户复查店内陈列、桌面、墙、窗、檐下和拼接处 |
| 三级实测 | RTX 3090、Forward+、1080p 窗口，限 60 帧，北侧 8.9 米各跑一次约 12 秒。[低](../station12/low.csv)、[中](../station12/medium.csv)、[高](../station12/high.csv)均值分别 60.00、60.00、59.99 帧 | 低中高各有 1、2、2 帧超过 33.33 毫秒，最慢分别 39.52、39.79、46.84 毫秒。低中内部缩放 70%、90%，未测核显或整个地图 |

**本段状态为待审。** 能核到截图、处理记录、实录和待修项。Git 快照不能证明在线 PR 说明的措辞已更新。按[总说明][spec]，复走修正后在 #765 写「这一段做好了」并列范围、问题和改动。等 #740 的街段检查写了「可以」再接站前街其余部分。等待时可继续地面、水、道路、铁路和地区粗形。材料样板的认可与街段实拍的验收分开记录。

## 本轮设计变更

### 近看材料

[材料和手工][materials]列了 16 种做法及各地分配。先用于这一段，禁止整图一次套用。核到[烘焙工具](../../../../../tools/country/station_finish.py)与[运行时](../../../../../game/terrain/places/station_finish.gdshader)接入木抹灰泥、方石、木纹、瓦、石板地、路面六层，48 组开洞后的数据。按构件长向取纹，路边石板沿街铺。低档保留颜色，中档加起伏，高档加外棱法线过渡。

- **仍需核。** 门窗洞边与外角近看是否圆顺，灰泥 2.5 厘米、方石 3 厘米、木头 1 厘米。检查木框 5 毫米缝影、墙脚与檐下 0.1–0.3 米冷色软影、外凸石脚。法线过渡不能证明实物轮廓也倒圆。海绵抹、清水砖与其他地区材料没有逐项完工证据。主墙、围栏和路缘保持直线。
- **雪区另查。** 墙脚、檐下、背风侧与铲雪边积雪要连片变薄，近处 25 米内按 0.25 米网格连续过渡，路边随人行弯曲约 0.1–0.2 米，屋顶雪缘略垂，阴影淡蓝。融雪带的远景测量不能覆盖这些近景要求。
- **地区规则。** 墙、石、木、瓦按所在地和用途选材。新城金属、玻璃和混凝土保留工业表面，贝壳屋和古树照各自设计，不随机分配做法。其余地区仍需逐街核对材料表和低中高的色差。

### 古树与树屋

**[40 间悬屋已解除暂停][hanging]，大枝近景仍暂停。** [树屋表][treeindex]共 176 间，分为 115 间凹处、21 间枝背、40 间枝下，按用途为 16 店、17 公共、143 住家。用凹处编号核对[气根表][roots]，40 间一一对应，共 216 条气根。这是设计数据。[四地旧报告](../four/README.md)和地面 28 份室内均未提供树上 176 间的接入证据。

- 旧圆屋和旧吊法作废。按地板、小梁、大梁、承重气根、大枝接力，粗根绷直托梁，细藤自然下垂。核根穿过木台和屋檐的留口，桥中下垂不超过 1.2 米。48 间在树冠内，52 个拨叶藤位置另验。依然按每段验收顺序制作。
- [古树定稿][tree]需核树干、根、路、瀑布、远近分级和帧率。地面 28 栋优先核 129、131、137、147、149，地图中的 137 移了 6 米，需同步并移除 129 到 137 的藤桥，核野茶和蕨，不动补物屋 150。

### 小棚、灯与交通

- [35 村修正与坐标](../wear/README.md)已恢复 24 间小棚，4 间各按原因处理。35 盏灯中 20 盏原本直立、11 盏扶正、4 盏局部处理。保留石滩石脚、东望港碰伤与铁箍、雪口驿雪压、风渡村风向特征。检查了 108 个替换片段与 30 个重复片段，潮见、杉下、枫脚、麦笛各一对跨区棚灯已排重。现有 12 张抽查图，未重烘世界远景或独立预览旧碰撞。重导原模型后必须再核差量。
- **请设计方复核**染井村 17170 资料中的无门窗封闭棚，以及雪口驿下层步道灯的位置。其他旧物按[指定清单][wear]及当地说明，每条街最多一处损坏，不批量加脏斑和歪斜。
- **车和火车造型仍暂停。** 保留替代车。归属地、车厢大小、牌照与车身字样规则、靠左行驶仍需核实。其他未列地区和缺设计内容暂不补造。

## 检查清单

[检查原文][review]的第一组针对 `56bd642a`，南角针对 `f83b228a`。下列是后续处理的证据范围，不能沿用早先总览中的旧结论，也不能把样例当成全图通过。

| 要求 | 已有证据 | 还要核对 |
|---|---|---|
| 区内外树冠统一 | [小叶片树](../grove/README.md)及[植被](../foliage/README.md)记录了连续世界和独立场景、枫林城 848 处，56 份树表 80,460 条 | 枫林城北 (24960,5976)、小叶镇东 (9822,7131)、石滩东 (2226,8613) 和星川独立场景要在换底图后复查，尤其17 棵车坊避让树、1 株与椰树共点及已烤进建筑的树 |
| 全图天空、水、地方光色 | [世界光照](../worldlight/README.md)有 5 套地方色与 52 地默认色、5,620 个过渡读数。[六地](../light/README.md)有样片 | 海边小镇方向获认可，其余五地未见回复。太阳东升、昼夜、入区渐变、远水、窗和路灯需按最终场景抽检 |
| 雪山南界 | [雪线](../snowline/README.md)沿 x=11352 实测由 95% 到 5% 约 323 米，超过 200 米要求 | 只代表该断面。要同时检查薄雪、草、树和桥墩 |
| 银河大街 30 号 | [星川屏幕](../starscreen/README.md)有 Forward+ 预留渐变屏、昼夜及广告、预告、比赛和亮街图 | 独立场景有图，全图运行时的深蓝青绿夜空、亮度与屏幕内容仍需对照 |
| 千层湾 56 | [道口](../crossing56/README.md)有路面和停车线露出前后图，另查六块提示砖 | 换地面后复核 (23269.3,14297.3) 及其他交叉处 |
| 文档检查 | [雪笠村](../../kasa/README.md)的图链改过 | 以每次推送的导航检查为准，不能用单个文件通过替代整库 |
| 第二组星川 | [星川基础版](../skyline/README.md)有医院、车站图和部分门、候座及图案 | 一楼走廊逐段对大楼设计，中央站和医院正午白墙的材质可读性未验收 |
| 第二组矿轨 121 | [问题记录](../quality/README.md)有沿线高差冲突。旧矿轨是废弃绳索斜轨 | (13981,5245) 到 (13815,5261) 等坡直线与 (13899,5252.9) 附近地表相差约 35 米，远超挖沟 1.5 米限制。保留原线待地图答复。[现有剖面](../../../../../game/terrain/rails/mine121.json)记录了高差。旧走向已有锈蚀、两处断轨和木架，复查时确认无电线信号 |
| 南角 | [门前调整](../cape/forecourts.csv)列出 12183 长凳、12186 菜架和单车、2021 木箱、12187 院门 | 草色硬边和灌木折面需回到那六个机位看，移动物品不能证明植被已修好 |

### 画质、空地和天气

- [画质设置](../quality/README.md)有集中入口、F8 与 Esc、低中高最高四档和五景记录。[检查工具](../../../../../tools/country/check_quality.py)可复查分散设置。32 个文件、84 处设置仍要按当前代码核对。新场景的阴影、可见距离、抗锯齿、光晕、草量都向 Quality 取值。高档要与迁移前同画面，各档位置、房屋、道路、碰撞和有名字的人一致。五景 RTX 3090 测量中 20 组有 16 组超出暂定图元预算，低档近景阴影有差异，高档枫林城和精灵森林比原来慢。没有核显达标证据。
- [空地](../surfaces/README.md)覆盖 57 地和 97 格，484 张分片。5,595 个候选留下 1,979 个，[未放的 3,616 个](../../../../../game/terrain/cover/props.json)中有 2,695 个涉及落差、916 个涉及场地或入口、4 个碰新增摆设、1 个重复，需给地图方逐项复核。复查 `6a4f7f93` 旧版环路误铺草、院地与田边过渡、草丛和踩踏土、红岩黑点。应以更新的 `cover.py` 和摆放表重新核算，不能只看分片数。
- [天气](../weather/README.md)有三景样片。雷雨完整接入排在房子之后，声音暂不找。沙漠绿洲、云端城市、雪山村庄和雾泉乡的雷按说明暂停。天气对人物、存读档和跨区恢复未整体核实。

## 地图与地面

[游戏底图清单](../../../../../game/terrain/atlas/manifest.json)与[星川记录](../skyline/README.md)仍指向 `7aa07995` 基础版，叠加分区修整。#740 最新地图为 `1798528540-ff74`。部分局部已对上，**未见整图完成切换的证据**。不要重新套已收过的海岸或门前调高量。

| 对象 | 有记录的部分 | 待验或须回报 |
|---|---|---|
| 版本差异 | [总览](../README.md)核了雾泉乡 36 个格点，[白鹤城](../crane373/README.md)有局部修正 | ff74 四处为精灵森林、云端城市 4851 北阶 (14459,3067) 最多北移 3 米、白鹤城两个小路口和雾泉乡 254、255。补核前版炉火街 2、4、17313、两条环街、中环小路、高速终点、153 条路、城外 45 栋、垃圾站 2381 新址 (22296.66,7460.39) 和分校升高 5 米的石阶 |
| 坡与门槛 | [门前](../edges/README.md)、[高坎](../terraces/README.md)、[台阶](../steps/README.md)、[临街修整](../street-reveals/README.md)有 2,400 个原始点和 14 栋后坡等局部记录 | 用[通行要求][ground]及 96 点表重新量剩余高差，超过一米的再修。西湾高架下不填土，横坡放平，纵坡过陡接阶，临空做直墙和栏杆。先复查雾泉乡和各站出入口。云端 92 栋与雪山 35 栋门阶、三十五村和小叶镇及麦丘村地板高程按新版复量 |
| 停车 | [坡度](../../grades/README.md)、[车库](../garage/README.md)、[雪地车位](../snowparking/README.md)有平台、墙、车轮和积雪样例 | 以[雪山设计][snow]和[其他地区][parking]覆盖旧规则。复查 85 处山坡设计、墙栏及路缘直线、车辆水平贴地，不能挖坑或把石车棚塞进山坡。查云端两辆、苔径口与雪口驿各一辆小车、灯河港两处小货车，热带岛和绿洲院外格拼接 |
| 铁路桥隧 | [轨面横坡](../rails/level.md)、[轨道](../rails/README.md)、[铁路桥](../trainbridges/README.md)、[公路桥](../roadbridges/README.md)、[隧道](../tunnels/README.md)有分段表 | 按地图线数一线一轨，旧城货港前 490 米与半岛共用。复查 109 座铁路桥、27 条铁路隧道、190 座公路桥、59 段高架、13 处桥底、22 号线站台、(8103,8306) 铁路桥下公路、7 段公路隧道和雪山公路露天段。星川 48 与 91 同高，灯河尾轨 94、95 平到 8.49 米并设木挡。矿轨另列 |
| 城外 | [97 格野树](../forest97/README.md)、[田与渠](../meadows/README.md)、[道口](../crossings/README.md)有相连世界记录 | 最新底图下重新沿边查地形、海、岸、田、野树、路、桥、铁轨、隧道和小物件。东望港和极光湾保留海崖，崖脚岩浪，只在路院旁距崖边 1.5 米设栏，两崖坐标 (16275,5679)、(9693,1101) |

[地图回答][answers]还确认了 42 地边线可在下次重做时换，5,131 处首层调整已被接受，旧城另看设计。需要给地图维护者回传除旧城外的地形差值和新基准。照回答核查小叶镇 102 块限速牌、早市集口台阶、提示砖前缘退 0.3 米、羊栏路按道路高度接坡。设施按编号去重，学校、车站、店、码头、停车、垃圾站和水龙屋要连同地名、房子和小物件一起查。总量对得上不能证明没有漏放。

### 容易在换底图时退回旧版的地方

- 雪山村庄炉火街南段 y 3400–3655 的 21 栋首层、2282 诊所后四层石台五道墙、8132 的 11 级木梯、谷口缆车站到松灯巷的折返梯分开核。保留一处露台车库、四格合用木车棚和 1 号屋两段楼梯，铜栗缆车站只留四个车位。主街有热水管不盖雪，步道人工铲雪边宽度变化。栏杆转角间顶沿直线，立柱竖直，离地空隙补矮墙。
- 云端城市 8227 从桥面平进，8229 与 8231 接 1.6 米小桥。核 8218、8223、8228 入口和五户车位，旧平台 (14443.92,2953.46) 与 (14397.38,2978.77) 恢复雪地。(14447.8,3153.2) 和绿洲 (14313.7,7859.9) 用两三道矮墙退坡。森林小镇木平台和雾泉乡合用木片顶车棚按专门设计核。
- 早期压缩包已作废。要排查旧版遗留的大型造型，包括扇贝候船厅、巨针、海螺灯、章鱼、龟顶、龙头窑、大碗、书本门、大蜂巢、大风铃和火炉旅馆等。小叶镇高草、蕨和三叶草仅在河边、湖边、学校草地，沙漠绿洲保持正常尺度。没有逐地点清除的验证记录。

## 屋内与装修

- [入口与室内](../README.md)、[生活细节](../settling/README.md)、[门口实测](../doorway/README.md)、[楼梯](../stair-review/README.md)记录了 305 户旧问题的 293 个入口、11 个敞面和 1 个电梯大堂。历史 56 区加南角共 18,614 扇登记门往返通过。门口的一段穿行不能证明从门口走到每张床、每把椅子、每部楼梯或出入时完全无切换痕迹。
- [第三次微移复查](../quality/Residual.md)与[原始数据](../quality/residual.csv)显示，在 768×432 下同顺序测 23 栋、69 个角度，反跳由 1,832 降至 1,756，重复位置由 184 降到 170。13642 屋内 9 降到 0，12177 回望 12 降到 7，2511 回望仍有 10。13642 门口旧机位受车轮遮挡。217、12186、1932 还要区分水面、远景和围栏。另测 1080p 固定镜头 24 个角度仍有 143 个重复像素。计数会受到阴影与反光影响，不能当作缺陷数，也不能用个别归零机位宣布门框、楼梯或墙面全修好。
- 生活痕迹与新版分户装修分开统计。历史 29,791 条生活细节中有 25,874 条处理、[3,917 条待查](../wheat/pending.csv)，其中 214 条待定位、3,703 条待处理。[305 户中余下 52 户 55 条](../wheat/doorway-pending.csv)是子集。[城外记录](../outland/marks.md)另有 871 条中的 315 条待查，后续表面调整不能直接从旧数扣除。
- 按[装修说明][decor]清点，56 地 396 个文件有 19,807 条，南角 71、散屋 116，合计 **398 个文件、19,994 条**。13,533 条那份作废。星川 6,461 条按楼内分户看，不等于大楼数。游戏 [装修计划](../../../../../game/terrain/rooms/decor/park.bin)能明确对应[公园路 8 栋](../decor/README.md)和[站前街 12 栋](../station12/README.md)。后者 64 间、514 件、1 把替换椅、22 张地毯、35 盏灯。星川须用编号、单元、层和必要时的楼体半区匹配。其他设计记录未在这份计划中逐户核实。不能将普通室内、生活痕迹或按户计的装修互相代替。
- 替换护墙板、画、窗帘、地毯、灯和摆件时，按设计留白，保留家具、门、楼梯。逐地抽五户从门口拍照，复查窗外可见物、灯位、墙挂、重叠、穿柜与碰撞范围。[45 家具名店](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/共用/有名字的店/说明.md)含 42 家分区设计与花瓣信纸坊、慢梭织布坊、一百二十片糕铺三个样板，逐间证据尚缺。核新版铁路模型和挂钟的桌子，按家具型号保留外置 `tex/`。逐户复核墙面方向、近景材质、门窗开关、楼梯净空、阳台进出和物品遮挡。
- [星川粗版](../skyline/README.md)有 2,038 个地图编号、2,044 个单元，普通楼 1,907 个编号因 6971 和 18258 拆分为 1,909 份。1,987 份室内含 7,793 层，7,531 处阳台中有 185 处按门洞补齐。3,148 个定位入口有往返检查，阳台只向外探 34 厘米，7,458 组楼梯未逐一走完。[两部车站电梯](../shelters/README.md)的样例不能外推到普通楼电梯、扶梯。134 栋大楼、住户装修、绿植和临街重复感仍需逐街核。

## 地区明细

点地名看 #740 的对应条目。所有行都按**粗版、待逐街复查**处理。最后一列是复核重点和暂停边界，不能当作已修清单。「复原」专指[已恢复的小棚](../wear/README.md)，其余提示仍需核查。第 3–8、28–42 按二十一个村的规则，第 43–56 按十四个村的规则。最后十四村另查 49 栋竹里屋顶横拱、7 栋边屋加门和风渡停车塔墙高 23.4 米加拱至 24.8 米。第 24–27 先复核地面，城外在星川前。

- 「外」取 [游戏外观索引](../../../../../game/terrain/places/index.bin)各区第 3 项，有附属块、车棚和摊位等。合计 19,598 个单元。
- 「内」取 [室内索引](../../../../../game/terrain/rooms/areas.bin)各区第 10 项，56 区合计 16,803 份，白鹤城和杉下村共用 13732，去重后 16,802。贝壳岛不在此表。
- 「装」为 #740 各区 `装修/*.json` 的数组条目。三列的单位不同，不能相减算遗漏或相除算完成率。

| 序 | 地区 | 游戏代号 | 外 | 内 | 装 | 要核对的设计差异或例外 |
|---:|---|---|---:|---:|---:|---|
| 1 | [贝壳岛](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L52) | shell | 75 | 单列 | 0 | 保留贝壳屋与现有成果，昼夜各查一组 |
| 2 | [麦丘村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L53) | wheat | 109 | 96 | 72 | 96 栋及两处麦田，棚与水塔只做外面 |
| 3 | [落羽村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L54) | luoyu | 101 | 94 | 76 | 复原 16949，重核野树 |
| 4 | [桥头村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L55) | qiaotou | 81 | 72 | 55 | 复原 17229，重核野树 |
| 5 | [东岔口](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L56) | dongcha | 110 | 99 | 77 | 复原 16948，重核野树 |
| 6 | [湖尾村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L57) | huwei | 53 | 24 | 19 | 保留 17235 沉降，车站先不动 |
| 7 | [渡口村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L58) | dukou | 66 | 58 | 47 | 复原 17144，重核野树 |
| 8 | [南麦村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L59) | nanmai | 73 | 49 | 34 | 复原 17205，重核野树 |
| 9 | [小叶镇](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L60) | leaf | 2190 | 1967 | 1853 | 站前街首段 12 栋待审。17441、17446、17447 照三店设计。17369 不动，走廊、塔、亭、棚和未建完的不做室内 |
| 10 | [沙漠绿洲](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L61) | oasis | 529 | 506 | 470 | 核 510 栋与环湖双层坡，城门、垃圾站与棚只做外形 |
| 11 | [海边小镇](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L62) | coast | 1148 | 875 | 875 | 核 877 栋及学校、医院、站、库、灯塔、鱼市等大房子 |
| 12 | [热带岛屿](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L63) | breeze | 463 | 360 | 346 | 360 栋，接雨棚、水缸、磨坊和小仓只做外形 |
| 13 | [红岩村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L64) | kiln | 103 | 83 | 78 | 83 栋，天桥、窑和棚只做外形。吊桥端高 189.7 米，垂 1.2 米，南引路加阶 |
| 14 | [旧城区](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L65) | oldcity | 1664 | 1287 | 1302 | 核 1,305 户、公共楼、专用高度与外观修改表，9054 重做，394 户门窗、343 店图牌、45 户门灯。取消 (10235.5,10006) 过街 |
| 15 | [森林小镇](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L66) | canopy | 860 | 704 | 638 | 704 栋。凉棚、步行桥、小神社、棚、13249、2375 不做室内 |
| 16 | [云端城市](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L67) | cloud | 616 | 614 | 520 | 614 栋，4851 北阶、两环街、两辆小车。两水箱只做外形 |
| 17 | [雪山村庄](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L68) | snow | 196 | 189 | 182 | 189 栋，雪地停车和车坊。未列站房、缆车站与小棚暂停室内 |
| 18 | [枫林城](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L69) | maple | 3189 | 2365 | 2365 | 2,365 栋及旧宫、寺、祠等公共楼，河边树和枫川西岸高差 |
| 19 | [白鹤城](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L70) | crane | 1198 | 1142 | 842 | 842 栋及公共楼。护城河两圈水位、拦水石、南门合一层桥面高 20 米 |
| 20 | [樱花小镇](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L71) | cherry | 1079 | 806 | 806 | 806 栋及花汤、落花寺等公共楼，12375 跨界接潮见村 |
| 21 | [灯河港](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L72) | fogport | 987 | 978 | 742 | 742 栋及公共楼，7556 不改，19732 后门及木桩平台。货场平台保留，改两处装卸位 |
| 22 | [长桥镇](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L73) | viaduct | 290 | 281 | 211 | 210 住商与 71 公共，16627 属站房，桥架 26×58 米，1993 檐高 4.78 米，食堂按旧说明，筒仓和车棚照地图 |
| 23 | [鹿鸣原](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L74) | antler | 255 | 179 | 135 | 135 栋及公共楼。以 9% 新塔替旧塔，旧石灯保留，矮灯余 54，废棚 (26015,9273) |
| 24 | [千层湾](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L75) | sheaves | 153 | 153 | 144 | 海湾、田、栈桥、路树及 56 道口。7989 仅改内装，晒稻架等位置 |
| 25 | [雪笠村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L76) | kasa | 75 | 86 | 44 | 地形、河、路、田、树。75 栋与公共楼，屋顶积雪 0.42 米，地面积雪另核 |
| 26 | [雾泉乡](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L77) | onsen | 68 | 67 | 38 | 河谷、泉田、路树、分校和村外垃圾站。13422 无室内，252 限一楼 |
| 27 | [精灵森林](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L78) | sylvan | 30 | 28 | 28 | 萤光池、泥路河石、野树、古树新版，地面与树上 176 间分列，40 间改用气根 |
| 28 | [盐湾](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L79) | brine | 69 | 67 | 58 | 复原 17234，重核野树 |
| 29 | [石滩](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L80) | shingle | 19 | 18 | 14 | 复原 17149，保留指定歪灯，检查东界树 |
| 30 | [茶坡](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L81) | tea | 53 | 48 | 36 | 复原 17224 |
| 31 | [青榄村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L82) | olive | 86 | 74 | 55 | 复原 17263，车站先不动 |
| 32 | [海门村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L83) | seagate | 95 | 89 | 76 | 复原 17261，重核野树 |
| 33 | [西湾村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L84) | westbay | 60 | 59 | 42 | 复原 17209，不填高架下方，核 11462 地坪 |
| 34 | [长滩村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L85) | strand | 57 | 54 | 37 | 复原 17268，停车楼先不动 |
| 35 | [盐田村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L86) | pans | 71 | 68 | 60 | 复原 17147，重核野树 |
| 36 | [鹭湾村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L87) | heron | 76 | 67 | 56 | 复原 17272，车站先不动 |
| 37 | [半山驿](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L88) | ridge | 114 | 109 | 87 | 复原 17142，重核野树 |
| 38 | [南灯村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L89) | lantern | 70 | 61 | 53 | 复原 17274，重核野树 |
| 39 | [风草村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L90) | windgrass | 48 | 41 | 29 | 复原 17257，重核野树 |
| 40 | [风沙驿](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L91) | sandpost | 38 | 38 | 30 | 核 11340、11338 地坪和野树 |
| 41 | [苔径口](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L92) | moss | 44 | 40 | 33 | 保留 17256 落枝破损，核换小车的位置 |
| 42 | [椰影岛](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L93) | coconut | 64 | 58 | 51 | 保留 17241 风害，重核野树 |
| 43 | [潮见村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L94) | nori | 69 | 65 | 54 | 复原 17157，海岸、码头与路树，接樱花小镇 12375 门 |
| 44 | [染井村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L95) | indigo | 69 | 56 | 52 | 复原 17170，漂布溪、路、田和树 |
| 45 | [杉下村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L96) | cedar | 67 | 63 | 51 | 复原 17183，杉林、麦田、路和树，核共用编号 13732 |
| 46 | [麦笛村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L97) | barley | 64 | 55 | 41 | 复原 17182，麦田、路和树 |
| 47 | [竹里村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L98) | bamboo | 64 | 56 | 51 | 保留 17188 竹害，竹海、柚园、码头和路 |
| 48 | [风渡村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L99) | sail | 62 | 57 | 47 | 复原 17171，保留指定歪灯，查 17277、17297、海岸码头及路树 |
| 49 | [东角村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L100) | plum | 58 | 54 | 42 | 复原 17192，海岸、蜜柑园、梅园和路 |
| 50 | [枫脚村](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L101) | persimmon | 52 | 46 | 37 | 复原 17175，枫林、登山口、泉水 |
| 51 | [东望港](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L102) | oyster | 93 | 87 | 79 | 海崖、港口、巴士总站地面和道路，保留指定歪灯 |
| 52 | [极光湾](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L103) | aurora | 53 | 52 | 39 | 海崖、海湾、路和树 |
| 53 | [松林牧场](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L104) | dairy | 19 | 18 | 12 | 草场、松林、路和围栏，奶酪窖地下一层暂停 |
| 54 | [北角渔港](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L105) | fishnet | 91 | 88 | 74 | 海岸、港口、铁路、站台和道路，北角站先不改 |
| 55 | [雪口驿](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L106) | snowgate | 38 | 37 | 29 | 地形、公路、车坊和树。保留指定歪灯，地面雪厚未定，先不盖 |
| 56 | [雾松哨](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L107) | resin | 30 | 29 | 22 | 松林、伐木场地面和小路 |
| 57 | [星川](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L108) | star | 2044 | 1987 | 6461 | 最后核全城，新普通楼和公共楼分开，6,461 条装修待逐户接入 |
| 58 | [城外](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md#L109) | 97 格 | 另列 | 92 + 546 | 187 | 先核地形和海、接缝，再核铁路、公路和野树。核南角、散屋与三间车坊 |

[城外报告](../outland/README.md)列 546 个编号，扣除与原有区域重复的 9865、5813、13612、13617 后，新增 542 个。故可调度记录为 16,802 + 92 + 542 = 17,436。**需要地图配合。** #740 [散屋说明](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/城外/房子/散屋/说明.md)写 544 栋，但[设计明细](https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/城外/房子/散屋/大房子.json)实数 543 项、543 个不同地图编号，加三间车坊才是 546 个。请确认说明数量或补齐缺项，不按数字差添加建筑。门厅、棚、分层和附属单元也不能算作独立住宅。

## 交付前再核

每段开工和交付后重新读 #740，不改其设计目录。地图按米，x 东 y 南，路、位置、高度、门、大小和设施以地图为准，造型与用料按当地设计。近景由木纹、砖缝、灰泥起伏和真实接缝体现，保持二次元风格。村内相近、村间可辨。除贝壳屋和小叶镇指定植物外不夸大尺寸。不放场景文字或假字，店靠实物和图案识别，可用数字和价格。逐户查侵路、压邻地、草穿铺地和灯窗昼夜。

每地地面应在 #765 给出高处、街面、近看地面、水边、树下各一张，贝壳岛日夜两套。用表列坐标、原状、改后和原因。还没有逐地核清最终版每一组照片和表格。房子按前述 27 张样板标准逐段交付，粗版保持标注。缺资料在 PR 说明写「缺设计」加地区、编号和缺项，地图冲突用「需要地图配合」加坐标、量值和复现图，先查[地图回答][answers]是否已有结论。

### 核查口径

对固定提交读取文件。外观索引跳过 8 字节后解压 zlib，按地区读取单元数。室内和装修文件取开头 4 字节小端长度，读取紧随其后的 JSON。逐区统计装修数组，城外两个文件另加。游戏计划的 20 个编号各在小叶镇装修表中出现一次。门扇样本与像素数按所链接的文本和 CSV 汇总。未根据 Git 快照推断网页审核或在线检查结果。

[spec]: https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/README.md
[game]: https://github.com/yiyousiow000814/little-leaf/tree/3dbbe63bce171f6d425fc136a40722959a818213
[review]: https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/检查/2026-12-29.md
[answers]: https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/地图回答.md
[wear]: https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/共用/坏掉的东西.md
[tree]: https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/精灵森林/古树/说明.md
[decor]: https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/共用/装修/说明.md
[ground]: https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/共用/好走的地面.md
[snow]: https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/雪山村庄/停车/说明.md
[parking]: https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/共用/停车的地方/其他地区/说明.md

[checks]: https://github.com/yiyousiow000814/little-leaf/tree/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/检查
[materials]: https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/共用/材料和手工/说明.md
[hanging]: https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/精灵森林/古树/屋子/说明.md
[treeindex]: https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/精灵森林/古树/屋子/一览.json
[roots]: https://github.com/yiyousiow000814/little-leaf/blob/e3ac664ec3fbb3d96a22d63b2249e707f51d8e19/docs/design/world/codex/精灵森林/古树/屋子/气根.json
