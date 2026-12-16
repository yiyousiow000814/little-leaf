# Little Leaf 版本开发总路线图

本页是产品范围、优先级和验收要求的唯一维护入口。设计要求不是完成证明；源码、测试、实际画面／集成、合并、发布应分别记录。只在有对应证据时更新状态。

**[暂时冻结 · 2026-12-16](#scope-freeze)**　当前 0.1.11，先看[新人物与魔法托盘](#freeze-proof)。[单人执行规则](#freeze-work) · [十个方向](#life-ten) · [逐版清单](#solo-checklist)。[主线核对与剩余工作](#audit-011-current) · 后续例子不增加当前交付范围。　[开局多族群](#opening-cast)

[十一领域验收](#area-review) · [持续新增人物与登场顺序](#resident-cycle) · [图鉴](#content-atlas) · [开发进度与证据](#freeze-proof) · [到店与脏桌](#arrival-policy) · [世界美术八领域](#world-art) · [逐版街景](#world-steps)

## Read this first

- **[站前街概念图](#street-study)** · [伏笔跟着每份存档走](#story-progress)

- **[内容图鉴](#content-atlas)** · [商品](#atlas-shop) · [经营账](#atlas-money) · [食谱](#atlas-food) · [居民](#atlas-people) · [系列造型](#atlas-style) · [配乐](#atlas-score) · [小镇](#atlas-world)
- **[人物、动作与场景音乐](#living-cafe)** · [商品定价 Class](#pricing-class) · [厨具与菜品](#recipe-path) · [餐具变化](#dishware) · [菜园位置](#first-garden)
- **[实物与衣橱设计册](#art-catalog)** · [起步店](#art-starter) · [岗位制服](#art-uniform) · [顾客穿搭](#art-closet) · [食物与餐具](#art-food) · [逐版物件](#art-packs) · [节庆与旅行](#art-season)
- **[逐版开发清单](#solo-checklist)** · [0.2.0](#solo-pack-1) · [0.3.0](#solo-pack-2) · [0.4.0](#solo-pack-3) · [0.5.0](#solo-pack-4) · [0.6.0](#solo-pack-5) · [0.7.0](#solo-pack-6) · [0.8.0](#solo-pack-7) · [远期五轮](#solo-pack-8)
- **[单人开发顺序 · 每次选一个小版本](#solo-roadmap)**
- [当前状态与验收范围](#current-state) · [已批准的 0.1.11 决策](#approved-011-decisions) · [0.1.11 的 76 项结果要求](#outcomes-011)
- [版本总规划（至 0.3.2）](#original-requirements) · [版本对照](#version-reconciliation) · [0.1.10a 明细](#10a-changes)
- [主要 PR 和未决缺口](#principal-prs) · [集成记录](#integration-audit) · [开发与验证入口](development/README.md)
- [十个长期系统与完整场景](#cafe-life) · [富有后的六条目标](#life-return) · [六阶段制作顺序](#life-sequence) · [版本验收对照](#long-term-version-gates)
- [十六个延伸方向与全部例子](#cafe-life-expansion) · [Maple 的一千天](#life-maple)
- [2026 年 10 月状态快照和原始证据](release/history/roadmap-status-2026-10.md)。旧草稿标签、日期和验收范围按原文保留，不用来判断今天的完成度。

<a id="scope-freeze"></a>

## 2026-12-16 · 路线图暂时冻结

[路线图修订 #631](https://github.com/yiyousiow000814/little-leaf/pull/631) · [当前证据](#freeze-proof) · [单人执行规则](#freeze-work) · [十个方向与例子](#life-ten) · [逐版清单](#solo-checklist)

[世界美术与到店规则修订 #637](https://github.com/yiyousiow000814/little-leaf/pull/637) · 合并状态以该 PR 为准，游戏实现与实机验收独立记录。

**当前只推进 0.1.11，先美术，再核对余项。** 本轮补齐后重新冻结系统范围与版本归属。现有系统内持续增加人物、回访和对应素材，人物名单保持开放。未来十个方向保留在原有版本下，先做最小场景。没有新增必须同时发布的系统，也没有交付日期承诺。0.1.11 完成后停下来复盘，由项目主人明确重开规划。期间允许修错、补证据、更新完成状态、拆小既有任务和处理回归。新想法只记在讨论中，不能悄悄增加当前发布条件。重开时列出要替换的内容、依赖、成本与受影响存档，再调整版本。

| 决策状态 | 冻结内容 | 实施边界 |
|---|---|---|
| 已确认 | 餐桌保持素净。商品有 T1–T6，T6 为 Special / Limited。菜谱按实际工序判断 | 收桌后无摆件。价格档不授予菜谱或速度。T6 价格、发行和复刻方式待定 |
| 已确认 | 新人物左手变出金属托盘，右手施法移杯，到桌前停稳后杯子瞬移上桌，托盘同步消失 | 适用于所有供应白水的机器。服务员无需贴桌。保持同一杯和同一订单 |
| 已确认 | [0.1.11 开店即有多族群](#opening-cast)，人物持续新增 | 首发覆盖动物、人类、精灵。后续增加居民、故事与更多族群，不封顶名单 |
| 已确认 | [无位离开，脏桌可坐](#arrival-policy)。取消室内外候位、散椅候位及替代队列 | 已入座等清桌时先显示脏桌，超时并列不满意。暂不扣满意度 |
| 已确认 | [世界美术与环境设计](#world-art)按[小版本](#world-steps)分配后继续冻结 | 0.1.11 先做一段道路、草地、路缘、绿化与远景剪影。未来可进入的地区按游玩进度另行开放 |
| 已排入候选 | [十个方向](#life-ten)、[内容图鉴](#content-atlas)、下面各版本的可选试验 | 可独立延期。具体数值、资产规格与故事需试玩确认 |
| 已否决 | 用餐桌装饰槽、炉灶升级链、以商品价格档锁菜、赶路中提前抛杯 | 历史记录只供追溯。以后遇到冲突，以这里的决定及对应已批准条目为准 |

<a id="audit-011-current"></a>
### 2026-12-16 主线核对 · 0.1.11 还差什么

[核对记录 #636](https://github.com/yiyousiow000814/little-leaf/pull/636) · 核对基线为 [f310d82](https://github.com/yiyousiow000814/little-leaf/tree/f310d828c5193ac5d7f8325b882d5157ab2843e8)。[逐版清单](#solo-checklist)增加 13 格环境验收后共 325 格，已勾 26 格。**0.1.11 已勾 4/13，余 9 格为 8 组分项和 1 次整体验收。** 下表按 [76 条原始要求](#outcomes-011)分组，覆盖编号供追踪。每格工作量不同，不能据此换算开发百分比。勾选只表示列出的行为有证据，体验、合并和发布分别记录。

**下一次只验一杯水。** 在开局三族同场的餐厅，让一名新服务员左手召出金属盘，右手把杯移上盘。走到正确桌位停稳，再由右手施法让杯子明确地从盘上瞬移到桌上，托盘同步消失。正常速度应看得出是谁施法。在落杯前后各重开一次，桌上始终只有一杯，交付和扣费不重复。详见[四拍和镜头](#freeze-proof)。

| 0.1.11 范围 | 已有证据 | 留空原因与下一次验收 |
|---|---|---|
| 01.01–01.09 人物 | [方向绘制](../game/scripts/rendering/directional_character_art.gd)有旧动物路径和分向帧 | 先补人类、精灵与动物同场和换岗，再核六种动物轮廓、比例、关节、表情、待机、耳尾、毛色和混合 52 人帧时间 |
| 02.01–02.07 员工 | 员工脚圈已有测试 | 核四工种裤装、厨师新装、岗位标识、外观与配色组合、试穿确认和取消 |
| 03.01–03.06 顾客 | 外观身份和服务恢复已有测试 | 逐族核对旧档身份、上下装、裙裤、鞋袜、头饰与耳朵在八向、入座和工作时的遮挡 |
| 04.01–04.07 设备 | [洗碗队列](../tests/service/test_dishwashing_queue.gd)已测并发交盘和满槽处理，炉灶直取能跑通 | 逐件看占格、台高、炉锅与手、椅边、空桌、收银和水槽遮挡。另验白水机四向及魔法落杯 |
| 05.01–05.03 层次 | 已有绘制排序与脚圈 | 同镜检查身体、椅背、手持物和脚底在转身与落座时的前后关系 |
| 06.01–06.11 装修 | [批量铺设](../tests/building/test_build_tiles_ui.gd)和浏览器跨分类点选有测试 | 靠墙桌面、桌椅缝、墙面逐点复测。检查移走残色、门选中、地板原色、隐藏物件、墙地批量价格、轮廓及重复提示 |
| 07.01–07.05 门窗与土地 | 既有墙体操作、扩地和出口已有测试 | 把新旧门窗移动、旋转、收纳、撤销、重开串起来。核单格门、真实开口、未购地绕行和购买入口 |
| 08.01–08.05 到店 | [旧测试](../tests/world/test_outside_queue.gd)验证无座与受阻的区别。[核对时的模型](../game/scripts/core/cafe_model.gd)仍含室外队列 | 按[新规则](#arrival-policy)移除排队，满座自然离开，脏桌可坐，超时双图标。复测交错离店和旧档恢复 |
| 09.01–09.05 路径 | 入座末段、离店绕行、工位出口已有测试 | 复测客人、员工、收银八向通行，斜角不穿墙，改布局后释放旧预留，软避让不互锁 |
| 10.01–10.03 服务 | [炉灶直取、旧柜台订单、暂停恢复和单次结算](../tests/service/test_fresh_service.gd)通过。[新档无免费桶、商店可买](../tests/service/test_starter_bin.gd)有覆盖 | 三条基础行为已核。新增的魔法托盘与整单画面同步仍需实拍 |
| 11.01–11.07 街景及[环境首段](#world-art) | 路人和站台已有测试。[场景绘制](../game/scripts/world/exterior_environment.gd)在固定位置画公交 | 核装修隐藏和退出恢复，补公交进站、停靠、驶离及车道方向，复看白缝、长椅、站牌和路缘草地，另验路面材质、植被和远景轮廓 |
| 12.01–12.08 界面 | [设置导航](../tests/presentation/test_settings_navigation.gd)覆盖 Inbox → Updates → Help、Log 归属、关闭、返回与键盘 | 复看登录居中、窄屏文字清晰与边界、顶栏、商店图价和提示，与车辆切换一起验收 |
| 跨系统 | [停车](../tests/world/test_parking.gd)和相邻地块购买有存读档测试 | 核四车位标牌、车流与同行访客中断恢复。未证实[后台净收益](#background-earnings-011)按有效隐藏时长 × 离开前单位时间平均净利润 × 0.75 只结一次，也未证实[游戏内 Google 绑定与本地迁移](#local-google-binding-011)冲突和回退全流程 |
| 最后整单 | [手动清扫](../tests/service/test_manual_ground_cleanup.gd)覆盖员工随后重复触发无效，自动清扫与洗碗通过 | 用同一段正常速度录像连看进门、入座、做菜、送水送餐、付款和收桌。逐拍核对道具归属、任务与余额，再勾整体验收 |

**复核依据与提前完成的小版本。** [合并前 CI](https://github.com/yiyousiow000814/little-leaf/actions/runs/49685096890)含 9 组引擎测试、浏览器新档教程与自然付款、恢复测试。本轮在上述主线用 Godot 4.6.3 无窗口复跑 26 项，492,457 个检查通过。以下补测使用隔离副本，未改玩家存档。补测脚本未纳入仓库。

- 0.1.10、0.1.10a 各 4/4。新档保存后核余额和家具。将 [v17 取杯存档](../tests/fixtures/drink-pickup-v17.json)另存，退出进程再启动，比较订单、物件、金额和服务快照，原件 SHA-256 不变。坏档保护另见 [启动检查](../tests/service/test_staff_start.gd)。
- 0.1.12 为 3/5。购买桌椅组后可同时接待人数从 1 到 2。[商店测试](../tests/presentation/test_storage_ui.gd)核对价格、用途和取消。还需观察新手能否解释选择。
- 0.1.16 为 2/5。已测无座与入口受阻、移除障碍后的恢复。久等与口碑回访仍留空。
- 0.1.17 为 4/5。商店选中植物后落在 (3, 6)，增加一盆，实扣 45。[仓储测试](../tests/building/test_storage.gd)另核身份、成本、取消、重放和出售。
- 0.1.19 为 4/5。买下 front_0，铺地，在 (1, 10) 放桌椅，恢复营业。新桌客人实际用餐，两桌结算共 400。另测余额不足、非相邻拒绝、重开及旧大店保留。
- 0.2.14 为 1/5。街景分项核过[路人移动](../tests/world/test_street_pedestrians.gd)与[扩地后街道端点](../tests/world/test_street_endpoints.gd)。公交班次另验。


<a id="arrival-policy"></a>
### 0.1.11 · 到店与脏桌验收（08.01–08.05）

依据 [#515](https://github.com/yiyousiow000814/little-leaf/issues/515) 与本轮确认，取消所有等餐位的队列。此处取代原 08.01–08.05 中冲突的描述。旧实现和旧测试只说明迁移起点。**已坐在自己的餐位上等清桌**是唯一与脏餐位相关的等待。公交乘客、后厨工序、结账和卫生间的独立使用规则照旧。

| 编号 | 场景 | 玩家看见什么及如何验收 |
|---|---|---|
| 08.01 | 有可达餐位 | 核对实际桌椅配对、通路、占用和预留，优先干净位。两人同时到、只剩一位时仅一人取得餐位。预约失效先释放，再看是否有其他可用位 |
| 08.02 | 无可用餐位 | 客人看见满座后顺着人行道离开，不进门等、不堵门、不原地消失。店内外都不设候位区，空位出现也不召回已离开者。停车来客完成正常返车离场 |
| 08.03 | 有空位却走不到 | 与满座分开提示。散椅、长椅或街机不产生餐位。正常行进中障碍消失可恢复原路线，仍无路则释放预留并离开，不驻足等解锁 |
| 08.04 | 上一位已离座、餐位可达但有脏盘 | 新客可以坐下，头顶先显示脏桌图标。超过清桌等待阈值后同时显示脏桌和不满意图标。阈值通过试玩确定。清完即撤下两图标，按正常流程接单。未清前不送新餐，不继承上一单。满意度数值和扣分留到后续系统 |
| 08.05 | 腾位、交错离店、暂停及读档 | 前一位尚未让开时不穿身抢座。离店者与新客交错不互锁。已离开者不再占位，后续自然到客才可接手。脏桌等候中途保存，重开保留同一人、餐位、清理进度与已等时间，不重复计时或结算 |

**验收顺序。** 用新档正常速度分别录下清洁空位、满座、只剩散椅、入口受阻、脏桌及时清理和超时再清理。再试清理前客人离开、两人争最后一席，以及含旧室外队列的存档副本。旧等待者应安全离场，不能丢失在店订单、重复来客或重写原件。检查 [到店模型](../game/scripts/core/cafe_model.gd) 与[旧队列测试](../tests/world/test_outside_queue.gd)时保留原因区分和通行保护，替换旧的排队成功断言。完成录像和回归后才勾选。

<a id="freeze-proof"></a>

### 0.1.11 先完成哪一幕

**白水交付 · Blink。** 用新人物、正常游戏速度和现有单格水机先完成一单。以后其他白水机共用这套动作。区分机器上的固定接水面和服务员临时变出的西式圆形金属托盘。旧的手持杯滑行方案撤下。

1. **接水与召盘。** 杯在出水口下接满。服务员左掌摊开，柔光一闪，出现有薄卷边和细亮弧的浅银色金属圆托盘。托盘先稳住，让玩家看清空盘。
2. **右手引杯。** 右手朝杯做短促而从容的引导动作。水机下的满杯闪现到托盘中央，全程不从右手倒到左手。托盘平托，杯底贴盘，手指在盘下。只转移同一只杯的显示位置。
3. **送达。** 走路和转身时杯跟盘走，杯口和水面保持平稳。抵达正确桌位的可服务范围后停步、转向顾客，留出一拍。无须胸口贴桌。被阻挡、仍在赶路或订单失效都不能送出。
4. **落杯与离开。** 右手轻引，杯子从托盘瞬移到对应餐位，金属盘在同一拍消失。留一拍让人看清杯已落稳，再收手转身。只在交付成功时更新桌上状态。全程避免投掷弧线、横穿顾客、左右手倒杯和整屏闪白。餐盘仍按捧盘规则。

**节奏试样。** 先试空盘展示 0.4 秒、杯落托盘后 0.35 秒、到位停稳 0.5 秒、送达后 0.4 秒。另做一次停顿加长四分之一的对照。优先在原有动作时间内调节，若影响真实吞吐，单列每单差值再决定。正常速度能看清召盘、移杯、到位、送达四拍才继续。低动态版用局部亮边和位置切换，关掉光也要读得懂。

**复看四镜。** 正面看完整服务，侧面逐帧看手腕、胸口、衣袖和盘底，斜向转身看远近手、桌沿与椅背，隔桌并发看杯位。覆盖四向设备、八向角色和左右来路，镜像不能交换人物自身左右手。分别在接满、召盘、移杯、行走、落杯前后插入暂停、取消和重载。未交付按订单恢复或释放，已交付不重播、不多杯、不多收费。托盘仅属于本次动画，不入库存。新人物穿模、节奏过快或提前交付均需重做对应片段。

**证据快照 · 2026-12-16。** 记录的是 GitHub 合并状态。实际画面、集成测试、用户验收和发布各记各的结果。本段保留当时的证据，当前范围以[到店修订](#arrival-policy)和[环境分配](#world-steps)为准，一条包含多个场景时，只完成一部分仍留空。

| 对应工作 | 可追溯记录 | 下次打开的场景 |
|---|---|---|
| 04、10 美术与交付 | 尚未合并 · [#624](https://github.com/yiyousiow000814/little-leaf/pull/624) 白水、[#632](https://github.com/yiyousiow000814/little-leaf/pull/632) 四向白水机、[#629](https://github.com/yiyousiow000814/little-leaf/pull/629) 水槽、[#633](https://github.com/yiyousiow000814/little-leaf/pull/633) 空桌 | 先核对两份白水变更的重叠与实际启用路径，同一杯从机内到桌面。再看洗完一盘和收桌 |
| 08–10 客人路径 | 已合并 · [#613](https://github.com/yiyousiow000814/little-leaf/pull/613) 入座末段、[#611](https://github.com/yiyousiow000814/little-leaf/pull/611) 离店绕行、[#610](https://github.com/yiyousiow000814/little-leaf/pull/610) 收银朝向、[#625](https://github.com/yiyousiow000814/little-leaf/pull/625) 入口受阻提示 | 用一份存档走完受阻、恢复、入座、结账和改道。逐项确认无新回归 |
| 05–07 装修与资产 | 已合并 · [#628](https://github.com/yiyousiow000814/little-leaf/pull/628) 平移后墙体预览、[#608](https://github.com/yiyousiow000814/little-leaf/pull/608) 零成本物品收纳 | 平移、拖墙、撤销，重开后核对实际购买成本 |
| 启动与引导 | 已合并 · [#575](https://github.com/yiyousiow000814/little-leaf/pull/575) 教程末页、[#606](https://github.com/yiyousiow000814/little-leaf/pull/606) 旧档原始字节归档 | 新档走完引导，复制旧档演练中断恢复。两项分别留结果 |

**登记办法。** 每次仅更新对应条目，写下版本、场景、提交或 PR、平台、实测结果、画面是否认可、是否已合并和发布、下一步。缺证据写「待核」，发现回归重新打开对应项。旧条目里的颜色和历史验收只描述当时版本。0.1.11 结束仍须对照[原 76 项](#outcomes-011)和[批准要求](#approved-011-decisions)，不能按上表 PR 个数计算完成率。

<a id="freeze-work"></a>

### 单人开发 · 怎样控制每一次更新

**读每张小版本卡。**「依赖」是先要具备的能力，已经有就复用。粗体中的动作是本次可以停手的最小成果，余下原清单仍逐项核对。每行素材是这一小步需准备或复用的数量，模型、动作、图标、声音按独立母版计，未列项默认复用。朝向和状态另核对，不能把四向验证算成一次。标有「后放」的内容可以独立拆出。以下预算是排程建议，不改变已经批准的发布范围。

| 工作量 | 一次做多少 | 何时拆开 |
|---|---|---|
| 极小 | 一条文案、一个状态或一个已有场景核对 | 涉及第二个界面就另存一步 |
| 小 | 一个物件或一次完整互动 | 第二款、第二人或第二首曲子另试 |
| 中 | 一个跨系统流程 | 先正常走通，再单独做中断恢复和视觉核对 |
| 大 | 多条流程或迁移敏感 | 只排第一个可独立验证的场景，按原清单分次完成。不得把整组作为一天工作量 |

**性能分配。** 每张卡按实际改动选下面一行或多行。先录同提交、同设备、同种子开关对比；无开关则用改动前后配对。以 60 FPS 的 16.67 ms 为帧长，预留 15% 后整帧工作目标约 14.17 ms。单次新增可用时间上限先取 max(0, 14.17 − 同场景基线 P95)，多功能合用一份余量。若基线 P95 为 14.00 ms，合计只余约 0.17 ms。超标场景先做隔离原型，保留测量结果，不靠降低画质或删角色换数字。此为规划参考，正式判定沿用[渲染](testing/rendering-performance.md)与[内存检查](testing/memory-regression.md)。

| 改动 | 最小对照与资产检查 | 退回或延期条件 |
|---|---|---|
| 模型、动作、特效 | 两桌、52 人营业、104 人压力，四向物件、八向角色，记录素材尺寸、批次、P50/P95/P99、最大帧和首次卡顿 | 同尺度下穿模、动作提前、持续慢帧就退回对应变更。先推迟额外款式 |
| 订单、关系、事件 | 同一订单序列比较空闲与高峰，记录更新次数、离店数和现金差。闲置功能目标为零新增逐帧扫描 | 只在入座、付款、回访等事件更新。若重复奖励或需全店逐帧配对，先保留单人单事件 |
| 菜单、声音、摄影和存档 | 首开、反复开关、缩放、冷启动和长时间回访。记录峰值与释放后保留量、文件增量和读写耗时 | 相同操作后占用持续增长、静音被覆盖或旧档损坏，停止扩内容并复现。未测平台单列 |

**共用存档演练。** 保留不可写原件，用副本走「升级前 → 首次读取 → 进行中保存 → 冷启动 → 再次读取」。资金、实付成本、订单、资产和奖励逐笔比对。新字段缺失时，历史日期和关系保持未知，未解锁内容保持原状态。旧档不会凭空多出十年经历。取消、断电或迁移失败时回到安全副本，不覆盖原档。照片缺图有文字回退，纪念记录只引用稳定身份，角色改名、家具移动和换装不会串人串物。各卡另列最容易出错的一点。

**结项顺序。** 先验证最小成果，再核对原版本尚余要求。功能失败先修本步，额外款式或支线拖累主循环时只延后支线。大版本只做连续试玩、修衔接与核对旧档。若某项被延后，写明原因、回到哪个版本及重试条件。完成冻结范围后停下，不自动滚入下一大版本。

<a id="area-review"></a>

## 十一领域 · 做到哪一步才算完成

以下十一项均有小版本入口、实物或行为样例、验收方法与失败处理。合并文档只确认规划覆盖。实际状态分成设计已定、原型已测、玩家认可、合入主线、已发布，分开附证据。尚无实测的数字沿用候选标记。完整清单见[逐版执行](#solo-checklist)。

| 领域与首次核对 | 本次最小验证 | 记录什么，未通过先改哪里 |
|---|---|---|
| 游戏愿景 · 0.1.12、0.1.21 | 从开店到一次自己选择的改变，保存后再回来 | 玩家能指出自己改变了什么和下次想做什么。若只能等金币，提前一次有意义的选择 |
| 核心经营 · 0.1.11–0.2.0 | 同档跑正常一餐、满座、改道、欠薪恢复和中途关闭 | 核对唯一订单、杯盘去向、余额和预约。卡住时先找最后成功的交接点 |
| 美术 · 0.1.11、0.2.15 | [新人物托盘](#freeze-proof)和[同店六套造型](#atlas-style)分别留同镜头样片 | 标朝向、帧号和遮挡物。退回穿模或过快动作，不用特效遮掉问题 |
| 物品与服装 · 0.1.17–18 | [商品图鉴](#atlas-shop)每款试穿或摆放、购买、撤销、收纳再读档 | 核对原成本、归属、工作面和穿戴冲突。材料证据不足的款式保留试样 |
| 食物与食材 · 0.1.13–15、0.2.9 | [首批菜单](#atlas-food)从未学、学会、供应到熟练，再用一次收成 | 记录缺料到首单的实际时间、库存和选择。任何菜只能靠运气获得时补确定来源 |
| 人物与情感 · 每轮 | [持续新增居民](#resident-cycle)，同一人换装、换座、转岗和回访 | 核对身份、初见、情境动作和再次相遇。串人时先停新增，修复历史关联 |
| 世界观 · 0.2.14、旅行 01–04 | [九个地方](#atlas-world)先从一条街和一个带回来的物件讲起 | 旅行前后各留一份记录，没去过的地方不会写进本人经历 |
| 音乐与声音 · 0.2.15、0.4.2 | [七首配乐](#atlas-score)逐首试八小节及循环，叠加门、雨、杯和收银 | 留下试听、来源、循环点和静音恢复结果。旋律未认可时保留原曲 |
| 经济平衡 · 0.1.12、0.1.21、0.3.2 | [经营账](#atlas-money)按同一到客序列跑新手、成熟、富有三档 | 对照实际流水、欠薪、机会成本和回本时间。单一解占优先改约束，逐次只改一个值 |
| 长期可玩性 · 0.3.4、0.7.6、记忆 05 | 富有档和半年回归档都能选择零消费目标 | 观察下一次主动回访的理由。若只能等限时奖励，补常驻的个人目标 |
| 单人交付 · 每个小版本 | [执行规则](#freeze-work)加一次独立复盘 | 最小场景、素材、实际工时、性能、旧档、证据都有出处。剩余工作拆到下一步，保留原验收义务 |

### 开发前可以直接用的判定例

**核心经营。** 对相同座位和厨房，记录到店、入座、接单、开工、待取、交付、付款、清桌八个时点，饮品另外记到位和落杯。并行步骤按各自时间线看。上菜和送水同时进行时，等齐的时间取较晚的完成时刻。满座离开多先查有效餐位，已入座等清理过久先查清桌，待取长先查取餐路径，厨房长先看工位占用。分别做一次只加座、只缩短路线和完全不改的对照。客人中途离开也要入表，不能只统计成功订单。

**商品与衣橱。** 先核查图鉴的 6 档 × 4 个系列。每款保存独立款号、系列、计价单位、基准来源、材质与用途、候选档位、售价依据、占地或穿戴部位、可用体型、获得与退回规则、来源授权、上架版本和停用回退。衣服分头部、上衣、下装、围裙、鞋与随身物件。例如新围裙遮住旧腰包时先预告会卸下腰包，取消恢复原套装。帽子与耳、肩带与翼、裙摆与尾、长袖与托盘逐项对照。T6 叶脉灯首试作为活动纪念候选，先展示来历，未定获取方式不扣钱，不用模拟售价填补正式目录。已取得的物品活动后仍可使用。

**研发库存。** 首次核对六种样本，逐种列出已有掌握状态、固定来源、首次用途、重复用途和缺货替代。番茄、胡萝卜可种也可通过营业取得。米在两款饭之间分配，香草可研究饭或汤，蘑菇先补新菜再练熟，牛奶用于奶纹。活动结束仍保留已学配方。新样本入表前，至少先试一次单人补缺和一次消耗后重载。没有后续用途的样本退出常规目标选项，保留库存且不擅自兑换。若所有样本均无需求，允许跳过或保留选择，不再显示虚假缺口。

**菜品和长期经济。** 先比较起步三菜的三种两两组合，再测新菜替换。把营业 1、5、20 小时作为离线试验采样点，另做 100 个营业日的长期模拟与富有档回放。记录种子、游戏时长与墙钟时间，保持员工、菜单外条件与布局一致。比较每小时订单、经验、净收入、等待 P95、离店率、购买次数、闲置样本和未付工资。再单独试到客或烹饪时长上下浮动 20%。每种变化只动一个输入。若一套菜单在所有档位同时赚钱最多、经验最高、等待最少且离店最少，复查菜品用途与客群选择。若基础店不花钱也持续亏损，先查工资与吞吐，暂停推高价格。

开账现金 + 实收订单 + 其他已核实流入 − 实付工资 − 采购与其他实际流出 = 期末现金。期初欠薪 + 当期应计 − 当期支付 = 期末欠薪。用物品取得时的实付成本核对退款。售出再买、快速撤销、断线重试、重开活动各跑两次，任何多出的金币或道具先定位。长期模拟只能检查账与边界，实际乐趣仍由试玩判断。

**常玩与回归。** 用三个独立档分别试「钱不够」「买得起整套」「已收藏所有常规款」。每档都要有一个当下能做、一个跨回访和一个可以放弃的目标。例如练汤、等熟客尝到、放弃节庆装扮；或重拍开业照、等画家回信、保留旧家具。记录七次实际游玩中的主动选择、反复放弃项和玩家自己的下次打算，没回来就记录未知。Lv.800 只承担纪念与指引，正常经营和新人物相遇可以继续。

**美术与声音交付。** 每次只审同一场景的旧版和候选版，保留相同相机、缩放、布局、光照与动作相位，另看正常速度。先测白天和夜晚、窄屏、触屏点选、低动态、静音与恢复。音乐先交旋律草稿，选定后留完整循环、分轨或可编辑源、授权说明、起止点与峰值记录。在低音量、耳机和小扬声器各试一遍，连续付款时仍分得清旋律与提示。听不清先调整编配和相对音量，不能靠全局加响解决。

**世界的时间线。** 先写地方的长期习惯，再写这次小镇事件，最后只记玩家亲历的一餐。例如雪山末班车有热饮习惯，某晚大雪导致旅客在壁炉旁等车，玩家带回食谱后才有店内的第一杯。无旅行记录的玩家可以听铜栗说家乡，日记不会声称本人到过。地域名称或台词本地化后仍用相同地点编号。故事、配方和人物分别保留来源，错过一段情节不阻挡下一位居民来访。

**单人复盘。** 每步记录预计与实际的制作、调试、复验时间，另记等待时间。首次没有参考就标未知。积累三个同类完成样本后，以实作时长中位数估下一件，另列最久一次的原因。用一个空闲时段试做，若连正常流程都跑不完，把第二种外观或第二个角色拆开。每个大版本从最新稳定版本升级一份测试档，再做一次全新开店。证据行可直接填写如下。

| 小版本和场景 | 制作 / 调试 / 复验 | 源提交和平台 | 行为、旧档、性能 | 画面与声音认可 | 合并 / 发布 | 下次从哪开始 |
|---|---|---|---|---|---|---|
| 0.1.11 金属托盘送水 | 待记录 | 见[证据快照](#freeze-proof)，待选统一候选 | 待核对单杯、转身、遮挡和打断 | 新人物正常速度复看，待认可 | 以实际实现 PR 及发布记录为准 | 先看左掌托盘与右手施法的连续镜头 |

<a id="resident-cycle"></a>

## 人物持续更新 · 名单没有终点

**已定方向。** 顾客、员工、街坊、旅行者和节庆访客会一直增加。[首批 15 个角色提案](#atlas-people)只是起点。0.1.11 让不同族群从第一场营业就一起生活，用新人物验证现有服务动作，先解决交付太快和穿模。后续沿用本节的小版本节奏，增加居民本身不需要重开整份路线图。若要新增骨架、职业系统、货币或联网关系，再单独评估范围。

<a id="opening-cast"></a>

### 0.1.11 · 第一次开门就能见到不同族群

**范围修订。** 多族群是开局要求，纳入 0.1.11 人物 01.02 与服装、动作、服务的交叉验收。沿用六种动物，加入人类与林地精灵各一位首发代表。三类居民从开店起都能成为普通顾客与员工，无需等级、旅行、活动、抽取或付费。后续更新增加同族新面孔、更多族群与生活经历。早期六种动物的历史证据保留，只验证动物不足以通过本次验收。

**第一幕提案。** 餐厅刚开门，熊厨师在炉前忙碌，人类服务员用左手托住刚变出的金属盘。第一位精灵客人把披肩收向身侧，坐下后抬眼看着水杯闪现在桌上。下次可以由精灵服务员招待人类客人。名字、岗位和顺序可以换，不能把人类或精灵永远锁在某个职业。安禾和莉榛是候选造型，先让玩家认识他们，后续在旧城钟铺、秋日街景再讲个人故事。

| 开局居民 | 普通缩放下的辨识点 | 首次动作与穿模检查 |
|---|---|---|
| 动物 · 熊、兔、狐、猫、狗、小熊猫 | 耳形、脸部比例、毛色与尾形按物种区分 | 转向入座，尾部避开椅背、邻座和托盘 |
| 人类 · 安禾 | 短卷发、圆耳、圆眼镜和背带，无动物耳尾 | 门铃响先抬眼再转头，帽檐、镜腿和袖口不穿头发或杯盘 |
| 林地精灵 · 莉榛 | 侧向尖耳、低束发、叶脉披肩，去掉配饰也认得出 | 落座前收披肩，肩带避开头发，耳尖不穿帽子。暂缓耳部动画时用眼神和头部表达 |

**生成与存档。** 先在现有员工和到店名额中安排混合阵容。建议新档开门时员工已有两族，首位实际入座的来客补齐第三族。若教程固定位或旧存档已有角色，保留原身份、顺序与接单关系，在最早可自由安排的来客名额补齐。不能靠独立图鉴、街道背景或调试开关满足要求。只调整人物选择，不凭空加人、改工资、提高到客率或绕过座位检查。满座时来客沿街离开。第三族的登场机会顺延到下一次可正常入座的来访，不挤走老客。重开同档不重新抽脸，不重复触发初见。

**单人制作顺序。** 先用同一镜头、同一扇门、座椅和杯盘对比三个轮廓。再分别完成无尾人类和尖耳精灵的头部、发型与起步服装适配。最后放回同一间店，互换顾客和员工，正常速度走完进店、点餐、坐下、吃饭、结账、离店以及服务员的 Blink 送水。分步制作，三类共同验收。其余族群、完整衣橱与专属剧情另行推进。新体型暂未达标时，先改姿态和衣服，不能退回只有动物的开局。

**单人开发节奏提案。** 多族群开局完成后，每个大版本都留一个独立的人物更新机会。一次只交付一位能被记住的新人，同时选一位老朋友补一个后续反应。一个人的首次登场、回访、共同故事可以分三次发。优先沿用已有体型、服装件和座位。新族群先做一位代表，在同一把椅子上通过动作验证后再扩。玩法修复版无需凑人数。角色档案增加不提高同屏人数上限，不挤掉已约好的访客。

### 登场顺序与回访

下表中的人名、台词和具体出场位置供选型。若相关工序、天气或地点尚未开放，先用表中的普通场景，后续动作等条件成立再做。每行的另一位角色可以顺延到独立内容更新。

| 小版本入口 | 新面孔与第一眼 | 第一次相遇 → 之后多知道一件事 | 当轮最小素材与回退 |
|---|---|---|---|
| 0.1.11 开业 | 六种动物、人类安禾、林地精灵莉榛同时进入常规人物池 | 第一场营业混合来客与员工 → 之后互换岗位重看同一流程 | 两个新增代表的头部、头发、服装适配和动作，三族同场是起步要求 |
| 0.1.18 → 0.2.0 | 熊厨师松饼的靛蓝双袋围裙 | 试穿后回到炉前 → 0.3.5 读到首次当班记录 | 1 件围裙，复用开业时的人物身份 |
| 0.2.1–0.2.15 → 0.3.0 | 兔子米粒，细条纹背包，习惯坐近门处 | 0.2.2 在独立座椅上收好包 → 0.2.8 看一眼新烤的面包 | 1 个背包、1 次收包。没有烤箱就沿用普通点餐 |
| 0.3.1–0.3.6 → 0.4.0 | 狐狸 Maple，燕麦开衫，喜欢靠窗 | 只记实际喝过的汤 → 回访时认出换过位置的老桌。与米粒比较选座 | 1 个尾尖动作、1 句回访话。旧桌已售就选新座 |
| 0.4.1–0.4.6 → 0.5.0 | 猫墨墨，袖口留有铅笔印 | 先看窗上的倒影 → 0.5.5 带回一幅店景 | 1 个袖口、1 次追视。无雨时画室内，不冒充旧照 |
| 0.5.1–0.5.5 → 0.6.0 | 小熊猫栗卷，带一册旧标签 | 收藏一张确实见过的店标 → 换标时翻出上一版 | 1 册小本、1 次翻页。没有旧标就只认当前款 |
| 0.6.1–0.6.5 → 0.7.0 | 园艺学徒青芽，兔居民，裤脚有泥点 | 给窗台花转个方向前先询问 → 看见蓝蝶后在信里画下翅纹 | 1 套裤脚贴图、1 个指窗动作。玩家拒绝则不动物品 |
| 0.7.1–0.7.6 → 0.8.0 | 狗麦克，浅黄短外套，进门先找朋友 | 在门口认出米粒 → 两人参加生日会时带同款小领结 | 1 次招手、1 个领结。朋友没来仍可独自用餐 |
| 临街 01–04 | 晨班送报员阿页，灰兔，胸前帆布袋 | 每次先折好报纸再拿咖啡 → 认出杯套上的店标 | 1 张折报。不给外带客占用堂食座位 |
| 空间 01–03 | 木匠榆叔，棕熊，袖袋夹木尺 | 看一眼庭院椅榫头 → 下雨天来找室内座位 | 1 根木尺。无庭院时先坐室内 |
| 旅行 01–04 | 安禾在旧城重逢，另试山地矮人铜栗 | 先在本店遇见 → 到当地才知道其职业和家乡 | 1 个新体型原型。过门、坐姿和握杯不合格时先保留来信 |
| 分享 01–04 | 羽翼邮差云雀，翅尖藏在包带下 | 在本地送一张镇上明信片 → 记住店主选的邮戳 | 1 个折翼姿态。全程可离线，不虚构真人好友 |
| 记忆 01–05 | 老朋友带来一位从未出现的家人 | 初次介绍使用新身份 → 后来可以独立回访 | 1 组同桌目光。没有关系记录就先普通相遇 |

### 0.8.0 以后怎样接着做

每次从尚未登场的人物卡选一人，按「初见 → 某次真实事件 → 下次回访」循环。保留职业、年龄阶段、体态、个性与生活圈的差异，不能只换颜色和名字。莉榛看秋叶属于老角色的新经历。新面孔可依次试芽灵豆芽等番茄变红，蘑菇小民榛伞躲雨，水岸族涟涟听潮，石陶族陶陶认出自己做的碗，星灯族微明哼出第一首曲子。做完后继续从当下的店里找人。

| 新一轮的来源 | 例子 | 再回来时的变化 |
|---|---|---|
| 一件玩家留下的物品 | 补椅匠小岚摸到老椅背的磨痕 | 老椅还在才问上次的座位，已售就看新木纹 |
| 一份被换下的菜 | 夜班护士禾雨习惯在交班后点热汤 | 看见菜单改了先读一遍，尝过新菜后才谈偏好 |
| 一项长期工作 | 学徒圆麦第一次跟着师傅收盘 | 能够独立上岗后，师傅休假时以客人身份回来 |
| 一段小镇生活 | 乐谱抄写员小调总在句尾停笔 | 听见旧曲轻点两拍，静音时只收好乐谱 |

**每位新人的制作卡。** 给出永久角色编号、可本地化姓名、身体与装备引用、职业、出现条件、不能出现的条件、偏好、普通替代行为、一条记忆和下次变化。写清普通、第一次相遇、再次来访三种表达。例「米粒」第一次说「靠门那张还空着吗？」。真的吃过面包后才会说「上次那个脆边，今天还有吗？」。面包下架时只说「那我看看今天的菜单」。无对白时靠收包与目光表达。名字碰巧相同也不共享记忆。

**招募与常客并行。** 员工先以一种岗位试用，记录真实入职、第一次工作、调岗、制服和休假。店里没有人手缺口时可先遇见本人，不能强制招工。顾客、轮班员工和访客身份互斥，同一人物不会同时在门口和炉前。只有同一个人能继承之前的关系。匿名客人不会在更新后被强行改写成新角色。

**让新人有机会，又能再见熟人。** 先履行真实预约与既定剧情，再从符合当前时段、场景和座位条件的人选中，分别试未见者、久未出现者和一般来客。只使用已有到客机会。没有合适人选时回到普通营业。用相同种子跑窄店、满座、无窗、无活动和全部候选已见五种档，对比新增前后的来客数、首次见面等待、老客间隔与重复登场。若一直遇不见新人或老客消失，先查资格条件和重复选择，不增加客流补救。

**交付与撤回。** 普通新角色先复用一个身体，新增一个辨识部件、一个情境动作和一条回访记录。新体型另测八向、窄门、落座、端盘、托杯、尾翼与背带遮挡。模型未通过就延后该角色，保留原名单。单独验证零新增人物、一个新人和大量历史人物三种档，测加载时间、内存、52 人整帧与存档体积。角色停用后保留编号、历史名称和纪念页，缺资源回退静态剪影，重新启用不重复初见奖励。按身份查当次需要的记录，避免每帧遍历全镇。

<a id="life-ten"></a>

## 十个长期方向 · 先试哪一步，再看什么

[消费](#life-step-1) · [店型](#life-step-2) · [职业](#life-step-3) · [工艺](#life-step-4) · [关系](#life-step-5) · [天气](#life-step-6) · [物史](#life-step-7) · [感官](#life-step-8) · [偶遇](#life-step-9) · [回归](#life-step-10)

以下十项按现有小版本分配。每条只在所列场景中试一次，延伸例子留在同一条下面。重开规划前不另设版本号。[回到本次冻结](#scope-freeze) · [逐版执行](#solo-checklist)

<a id="life-step-1"></a>

### 01　顾客会算自己的钱

0.1.13 先观察两道在售菜的选择，用相同账单记录原因。0.1.16 区分等太久、菜不合意与通路问题。0.3.2 用独立试验档比较预算偏好，先模拟选择，不改基准整单 200 的账本。未来若试差异售价，先比较明码标价与可接受支出，再看口味、等候和环境。没有合适菜时给可读原因，不能偷偷加价或让某类客人垄断座位。

| 典型来客 | 这次想要什么 | 可观察的决定 |
|---|---|---|
| 学生 | 花费少、出餐快 | 两份都负担得起时选快汤，超预算先看便宜替代 |
| 上班族 | 午休快结束 | 看到慢菜要久等，改选快菜，临街开放后可选外带 |
| 老夫妻 | 安静、舒适、相邻 | 有空位时选远离门铃的一桌，满座时一起沿街离开 |
| 美食家 | 尝一道店主招牌 | 愿为没尝过的菜多等一会，吃过后才写评价 |
| 旅行者 | 当地特色 | 在家常菜和地方菜之间先问今天的特色 |
| 贵族访客 | 精致服务与优雅环境 | 留意上菜顺序和灯光，便宜的素桌也能令其满意 |

这些是当次偏好，同一个人周末和工作日可以不同。不按种族或服装推断财富。用完全相同的到客序列对比三组菜单，记录无人选择的菜、等待、放弃、净收入和经验。若某一菜在所有情境都更优，先查制作时间、偏好和供应机会，再调奖励。保留单靠基础菜也能经营的路径。

<a id="life-step-2"></a>

### 02　店的身份从经营里慢慢出现

0.3.2 只比较两种店。0.5.3 用一条基于实情的留言解释印象，0.5.4 让玩家选择是否把称呼挂到店标。尝试从最近一段实际付款、开店时段、座位使用与回访记录提取两条理由。样本不足时留空。换菜单后新印象渐变，旧称号留在 Daybook，随时隐藏，绝不锁职业。

| 候选印象 | 两个能查证的理由 |
|---|---|
| Forest Café · 森林咖啡馆 | 木作区常有人坐，香草料理常被点 |
| Midnight Diner · 深夜食堂 | 夜间真实营业，晚归客常点热汤 |
| Royal Dining · 皇家餐厅 | 晚宴服务顺畅，收到精致摆盘的评价 |
| Artisan Bakery · 手工面包房 | 经常烤面包，客人回头买同一款 |
| Garden Restaurant · 花园餐厅 | 有采收研究记录，客人喜欢窗边或庭院座位 |
| Dessert House · 甜品屋 | 甜点订单稳定，常有人专程来尝新品 |
| Family Restaurant · 家庭餐厅 | 家庭合坐成功，多次一起回来 |

经营声誉看承诺能否兑现。记录等太久、漏单和满意回访的具体经历，后续顺利服务可以改善印象。试一次撤走豪华灯具，既有服务记录仍在。

<a id="life-step-3"></a>

### 03　员工有职业生涯

0.3.5 从一只小熊厨师的真实入职日开始。0.5.3 可让客人感谢做汤的人。0.7.5 借庆祝流程试一次周年制服。示例按游戏内在职日和真实经历触发，用短测试档跳到边界，日数不用连续登录。

| 里程碑举例 | 画面与记录 |
|---|---|
| 第 1 天 | 系好围裙，记下第一次负责的工位 |
| 第 30 天 | 若确实做过多次浓汤，在履历里标出熟悉的菜 |
| 第 100 天 | 做拿手菜时有自己的收勺动作，餐点仍同步完成 |
| 第 300 天 | 有新人同岗时演示一次，只有一人也能正常工作 |
| 第一周年 | 玩家可送纪念制服，旧衣留存，拒绝换装无损失 |

换岗保留经历，缺日期的老员工从首次可证实记录写起。重雇核对原身份，不能把另一只熊的履历接过来。指导、加薪和效率分开评估，不附送未验证的倍率。

<a id="life-step-4"></a>

### 04　贵在哪里，玩家看得见

0.1.17 先预览同用处两款，0.1.18 对比同角度材质，0.2.15 试一盏水晶灯，0.7.4 再看 T6 来历。T1 看简洁实用，T2 看木纹、布边和做工，T3 看榫接与结构，T4 看包边和釉面工艺，T5 看分层水晶在夜间的微弱折射，T6 看独有故事、年份与纪念意义。完整试价见[商品图鉴](#atlas-shop)。

白天、夜间、关闭动态三次对照。关掉微光仍能认出材质。允许富有玩家收藏整套、重装一角或复原旧店，试穿和预览免费，拥有过的物品按原所有权处理。T6 不默认比 T5 贵，错过活动不删除既得物品。限定是否复刻另行决定。

<a id="life-step-5"></a>

### 05　同一张桌旁的人彼此认识

0.7.1 先试两位朋友约饭，核对并桌、让座失败与各自订单。0.7.2 让熟客推荐自己吃过的菜。0.7.5 再借同一流程做情侣纪念日。记忆 03 试父母带孩子，另一轮才做老友偶遇、两位熟客逐渐认识、老员工休假带家人回店。

关系由共同经历推动。两名常客第一次同场只点头，后来真的同桌才可能打招呼，再下一次才考虑约饭。没坐到一起不会伪造共同用餐。休假员工此刻只有顾客身份，不重复排班或发工资。已离职员工回访与休假分开。只在到店、入座、离店更新关联，优先查已知同伴。

<a id="life-step-6"></a>

### 06　天气改变窗外，也改变一餐

| 首试 | 天气 | 第一眼和第二个小细节 |
|---|---|---|
| 0.4.1 | 小雨 | 进门收伞，窗上留细雨痕 |
| 0.4.2 | 大雨 | 路面积水，屋檐滴水，开门时声场变近 |
| 0.4.5 | 雨后 | 先留路面倒影，之后偶尔出现彩虹 |
| 0.7.3 | 大风 | 树叶先偏向一侧，衣摆跟着动，端盘手保持稳定 |
| 0.7.3 后的季节替换 | 炎热 | 有冷饮时部分客人更愿意点，无冷饮仍可营业 |
| 旅行 04 | 冬季 | 室外有呼气白雾，室内玻璃边缘结雾 |
| 旅行 04 后续 | 初雪 | 客人停下望窗，服务任务开始就收回目光 |
| 0.7.4 后续 | 月圆 | 特殊夜景与稀有访客，后续游戏内月夜可再见 |

先用同一窗景验证小雨开始、持续和结束，保留清晰的入口与气泡。低动态模式靠静态雨痕和窗色辨别。跨日重载不重发首次纪念。每轮只替换一种天气。

<a id="life-step-7"></a>

### 07　物品也有自己的历史

0.1.17 保留物品身份，0.2.2 分清桌与椅的来源，0.3.3 开始写有证据的事件，0.7.6 留下一次周年记录。记忆 02 再让玩家查旧位置。示例详情卡如下。

> **Basic Oak Table · 开业时的橡木桌**  
> 开业第 1 天购入  
> 已接待 12,846 位顾客  
> Maple 最常选择的位置  
> 曾参与 3 次周年庆典

每个实际用餐客人每次完成服务计一次，换座按最终服务桌记，取消不计。移动、旋转、收纳再摆保留身份。只有能比较多次真实选择才写「最常」。套组拆分保留原始来源，不把历史人数复制到每把椅子。售出保留纪念页，重买同款从新物品开始。旧档缺早期记录时标「自开始记录以来」。

<a id="life-step-8"></a>

### 08　让玩家感到热气、香味和距离

0.2.8 面包出炉时，附近有视线的一位路人转头。0.4.3 热汤到桌，客人先靠近闻香再吹气。临街 01 咖啡做好，等候者短暂闭眼。0.4.2 开门一瞬雨声变近，关门渐远。0.2.15 深夜减少伴奏，打烊后在有对应家具时只留时钟与壁炉声。保留手选曲和静音。

动作由出炉、交付或开门触发，连续多炉合并邻近反馈。门一直开着不会反复起音。顾客正在喝水时不再叠加闻香。关闭声音后也能靠视线、热气和杯面读懂情景。

<a id="life-step-9"></a>

### 09　罕见又温暖的偶遇

0.5.5 先做一位顾客留下亲手画的餐厅画像。0.6.4 借店猫动线试迷路小动物在门外探头。0.7.1 下雨且两人相遇时，一位客人把伞留给另一位。0.7.4 的音乐之夜变体让人坐在窗边短奏。0.7.5 的庆祝变体是一对老夫妻回来过结婚五十周年。记忆 03 可遇见离职多年后回来吃饭的员工。

只在条件成立时抽取，先用测试开关逐个看发生、没发生和中途退出三种情况。正常频率待试玩。一次只播一件，忙时让路，不挡门、不打断服务。无条件不抽，错过以后可重遇。无金币奖励也能成立，永久纪念只领一次。五十周年来自人物故事，无需玩家实际玩五十年。

<a id="life-step-10"></a>

### 10　半年后再推开门

0.1.21 先验余额、布局与旧订单。0.2.9 加一轮作物，0.3.4 加上次记录和熟客偏好，记忆 05 再组合完整重逢。用同一测试档分别模拟短离开、半年离开、时间回退和第二次重开。保留既有后台结算边界，不能补造半年客流、工资、关系或签到损失。

灯还是当时选的颜色，员工穿着离开时的制服。作物最多长到本轮成熟，不枯死。Daybook 停在上次写过的那页。若 Maple 确实认识玩家并喝过汤，下一次真实回访时可以听到这句问候。

> 好久不见。今天还有那碗汤吗？

已撤汤就自然点别的菜，旧桌挪走就另找位置。陌生客人不说这句，重开不重复欢迎。回归页可跳过，直接营业。离开半年只是验证场景，不是领取内容的门槛。

<a id="solo-roadmap"></a>

## 单人开发路线 · 一次做完一个能玩的变化

**每次开工只选一个目标。** 先看当前游戏，已经能玩的部分直接复用。用一句话写出“这次玩家可以做什么”，再选一个场景验证。能独立试玩、保存后继续、原有流程仍可用，就可以停下交付这一步。下一步可以隔一段时间再做。没有周更、月更或追赶进度的要求。

- **现在**只推进一项。**接下来**留一个候选。其余例子保存在下文，需要时再展开。修复坏档、卡死、严重掉帧等问题可以独占一次小更新，当次不再加玩法。
- **小版本**按下面每个带圈数字单独安排，从左往右做。比如“0.1.13 ②”只改上菜单的选择。序号供开发和试玩使用，沿用仓库现有发布编号规则。必要的存档兼容、输入和回归检查随当步完成。需要第二套新界面、新资源系列或另一条独立玩法时，另拆一步。
- **大版本**把已经稳定的小版本放在同一家店中连续试玩，修整它们之间的衔接。大版本当天不再塞进一个全新系统。若组合体验有缺口，回到对应小步补好。已批准的验收要求继续有效，未来愿景和举例不会自动成为当前发布条件。
- **维护方式**只在 PR 中记录本步、试玩结果和余项，复用现有证据。试玩完成、合并与公开发布分开判断。下表是工作顺序，不代表这些功能都还没做，也不要求每步打公开 Tag。

### 第一轮 · 把一家小店经营起来 → 0.2.0

**0.1.11 先收住当前工作。** 建议先用现有炉灶跑一单到结算，已通过的部分跳过。若只剩取餐侧面或厨师站位有问题，就只修这一个场景。下一步再挑一件设备，例如洗碗槽四方向洗完一只盘子。白水机单独试接水和取杯。人物先选一个角色的一个动作，其他种族和动作逐个补。清扫、手动清洁、烟雾各自可单独验收。[76 项结果](#outcomes-011)保留为对照，防止漏项。不要在同一次开发中同时重做人物、家具、渲染器和服务逻辑。

| 原有版本归属 | 从左到右，每个序号都是一次可停下的小更新 | 最后串起来看什么 |
|---|---|---|
| 0.1.12 第一笔投资 | ① 看懂一套桌椅多几个座位 → ② 看到买后多接了一位客人 → ③ 再比较另一种有实际用途的购买 | 新手能说明花钱改变了什么 |
| 0.1.13 菜单 | ① 查看已学食谱 → ② 换一道在售菜，旧单照做 → ③ 结算一单只记一次餐厅经验 → ④ 单独试手动清洁经验 | 选菜和经验各自清楚，互不加锁 |
| 0.1.14 研发 | ① 选一道想学的菜，看缺什么 → ② 营业获得第一份样本 → ③ 集齐后永久学会一道菜 → ④ 再试商人补缺 | 一个人可以从想学到真正上桌 |
| 0.1.15 招牌菜 | ① 一道菜记录熟练度 → ② 第一次换摆盘 → ③ 试出第三阶段的独特价值 | 玩家愿意为一道菜投入，十级留待以后 |
| 0.1.16 服务反馈 | ① 看懂一种被挡原因 → ② 改布局后看到恢复 → ③ 再试一条可改善的服务评价 | 看得出问题，也有办法解决 |
| 0.1.17 商店与收纳 | ① 看图选一件家具 → ② 存入并找回同一件 → ③ 放回、取消和重开后核账 | 家具不丢，费用不重复 |
| 0.1.18 店面细节 | ① 试铺一种地板 → ② 单独调一种材质配色 → ③ 一名员工试穿一件衣服 | 每次都能在原店辨认变化 |
| 0.1.19 扩地 | ① 预览相邻地块和费用 → ② 买一块并摆进一张桌 → ③ 从新位置完成一次服务 | 扩地解决了一个具体问题 |
| 0.1.20 收藏 | ① 留下一件永久纪念物 → ② 重开后找到它和来源 | 没有每日领取义务 |
| 0.1.21 回访 | ① 只处理头十分钟最大的困惑 → ② 再走第一小时 → ③ 隔次回来试一个自选目标 | 每轮只修最影响体验的一点 |

**0.2.0 组合试玩。** 从普通小店赚到第一笔钱，选一次投资，换菜单、学会一道菜，调整摆设后保存。下次回来能继续自己的目标。再用富有存档看看去掉额外金币奖励后还想做什么。核心循环成立就结束这一轮，暂不等待雨天、旅行、联网或完整十级菜品。

### 第二轮 · 让店有自己的样子 → 0.3.0

每个版本先做一种物件、一个方向明确的用途。扩展同类内容可以留给以后。原章节的前置条件、可选项与完整验收仍适用。

| 版本 | 本步先交给玩家什么 | 可独立留到下一次的工作 |
|---|---|---|
| 0.2.1 | 一台多格饮品机能正常出一杯饮料 | 第二种机器与更多配方 |
| 0.2.2 | 一张桌子配一把能单独移动的椅子 | 再增加第二把椅子的组合 |
| 0.2.3 | 柜顶放一只奖杯，移动柜子时跟随 | 独立展示台与纪念牌 |
| 0.2.4 | 先拼两段沙发 | 再单做低隔断与围栏 |
| 0.2.5 | 换一面墙的壁纸 | 再做单段补片 |
| 0.2.6 | 一扇门能随客人进出开合 | 更多门型 |
| 0.2.7 | 一位客人能使用并离开厕所 | 清洁衔接独立试，再组合营业 |
| 0.2.8 | 一道菜用一种专用设备做完 | 新设备系列 |
| 0.2.9 | 种一株、收一次 | 再让收获用于一道菜的研究 |
| 0.2.10 | 陈列一件已经得到的纪念物 | 整套收藏馆 |
| 0.2.11 | 原创街机暂缓，保留造型 | 取消候位前提，不加替代队列或耐心奖励 |
| 0.2.12 | 一处可选小水景 | 大面积水面与复杂倒影 |
| 0.2.13 | 保存一家店的第二种布置 | 再试比较、切回与缺件提示 |
| 0.2.14 | 先看一辆公交到站再离开 | 再跟随一位行人走过街角 |
| 0.2.15 | 一个夜景、一盏暖灯、一扇窗 | 再试移动灯具、窗光和黄昏过渡；雨天另排 |

**0.3.0 组合试玩。** 分三次走完效率店、主题店和菜园店。最后复查服务、装修、保存与回访能否共存。先从玩家最想保留的角落看起，检查灯下还能不能看清盘子、顾客和点选位置。

### 第三轮起 · 每次只选一段值得回来的经历

0.3.1、0.3.2 沿用原安排。从 0.3.3 起为**建议顺序**，可按试玩和个人精力插入修复版、拆分或顺延。只细化眼前一轮。下列大版本各自回答一个问题，不要求在同一轮完成整本图鉴、全部节庆或所有角色。

| 建议里程碑 | 小版本依次推进 | 大版本只验证这一段经历 |
|---|---|---|
| 0.4.0 · 这家店记得我吗？ | 0.3.1 先认出 Maple，再分别试换座、一个可拒绝的心愿和第二位熟客。0.3.2 比较两条已有经营路线，只选一个有需要的扩展原型。0.3.3 留一页真实初访记录。0.3.4 回访时翻到旧页。0.3.5 留住一名老员工的入职日。0.3.6 收到一张有来历的明信片 | 改装后回来，认出熟客、老员工和从前的店。用短测试档验证第 100 次来访，不让开发等一百天 |
| 0.5.0 · 会想在店里多待一会儿吗？ | 0.4.1 窗外下雨。0.4.2 开关门听见雨声变化。0.4.3 客人吹一吹热汤。0.4.4 看见汤逐渐喝完。0.4.5 隐藏界面拍一张照片。0.4.6 把这张照片放进 Daybook | 同一张窗边桌从黄昏到夜雨，玩家可以安静看完一餐，再找到当晚的记录 |
| 0.6.0 · 认得出我的店吗？ | 0.5.1 换一种配料。0.5.2 给自创菜命名并保存。0.5.3 一条真实留言。0.5.4 把自己的店标挂上招牌。0.5.5 一位画家留下一幅店景 | 用 Forest Whisper、招牌和画里的旧店讲出这家店的特色 |
| 0.7.0 · 店里会有意外的小发现吗？ | 0.6.1 一盆花开花。0.6.2 一只蝴蝶来访。0.6.3 试一个隐藏花盆组合。0.6.4 店猫挑一个晒太阳的位置。0.6.5 把一次发现记入图鉴 | 装修前后仍能自然发现小事，错过后可再遇，离线不受罚 |
| 0.8.0 · 能记住一起度过的日子吗？ | 0.7.1 两位朋友同行。0.7.2 Maple 推荐一道实际吃过的菜。0.7.3 一个秋日街景。0.7.4 一次萤火虫之夜。0.7.5 试办一场生日派对。0.7.6 单独保存周年画 | 熟人回来参加一次聚会，结束后恢复日常营业，纪念物仍在 |

**更远的候选轮次，每次只开一轮。** 重开规划后可以调整顺序，等上一轮结束再给下一轮编号。每个箭头都允许独立交付、暂停或继续拆小。

- **临街经营。** 一杯外带咖啡 → 印上自家杯套 → 窗口取走 → 街上认出这只杯子。大版本验证堂食与外带互不抢单。外送、预约、餐车和小商店分别保留。
- **空间。** 一种外立面 → 一个庭院座位 → 一条可用的户外送餐路线。大版本验证从街上认出并走进自己的店。楼层、电梯和水上平台另开轮次。
- **小镇与旅行。** 先到花店 → 在餐厅摆出带回的花 → 再试车站出发与返回 → 带回一个地区的一道菜。大版本验证一次旅行怎样改变店里的一餐。
- **分享。** 先导出一张选定的照片 → 分享一套不含私人记录的布局 → 单独试只读参观 → 自愿收一张明信片。大版本验证独自玩和邀请好友都完整。赠礼、交换等联网交易另行评估。
- **世界记忆。** 老照片、同行关系、家庭角色与音乐回忆各自成立以后，再试[第 1000 天的重逢](#life-maple)。每次只补一个缺失条件，任何前面的版本都不用等这场戏。

**控制内容量。** 第二种菜、下一套服装、另一位客人或另一首曲子，都可以单独成为一次轻量内容更新。十级菜品、七个节庆、九个地区、十本收藏册是可长期取用的例子。一个例子做完、玩起来有意思，就可以休息或换方向。没有终局，也没有必须填满的更新数量。

<a name="current-state"></a>
<a name="current-state-and-ownership"></a>

## 当前状态与验收范围

[本轮路线图 #631](https://github.com/yiyousiow000814/little-leaf/pull/631) 整合[十一领域](#area-review)、[长期人物更新](#resident-cycle)与[单人开发顺序](#solo-roadmap)。文档合并记录以 PR 为准，游戏交付另验。

**已确认的设计边界。** 商品按 Class 定价。厨具能制作哪些菜由实际烹饪功能决定，无炉灶升级链。餐桌不设任何装饰，收桌后保持空桌。下文旧版本的设备数值和美术试验仅作历史记录。

- **渲染与性能** · [#584](https://github.com/yiyousiow000814/little-leaf/pull/584) 已合入默认关闭的地形分块。[#587](https://github.com/yiyousiow000814/little-leaf/pull/587) 已合入共享图集与透明度采样。[#590](https://github.com/yiyousiow000814/little-leaf/pull/590) 按方向和服装选择同步动画帧。[#557](https://github.com/yiyousiow000814/little-leaf/pull/557) 继续集成前景，默认渲染方式未变。

- **Foundation / Geometry** · [#554](https://github.com/yiyousiow000814/little-leaf/pull/554) 与 [#555](https://github.com/yiyousiow000814/little-leaf/pull/555) 已合入主线，分别覆盖图集绘制和跨重启所有权验证。[#558](https://github.com/yiyousiow000814/little-leaf/pull/558) 提供[尺寸基准、原画校准与离线交付约定](art-audio/master-geometry.md)。[#560](https://github.com/yiyousiow000814/little-leaf/pull/560) 落实已确认的方桌 1 × 1 格桌面与配套座椅校准。[#564](https://github.com/yiyousiow000814/little-leaf/pull/564) 扩展离线资产清单、绘制顺序和原始透明度校验。[#565](https://github.com/yiyousiow000814/little-leaf/pull/565) 提供地形拼接、显示透明度和员工连续轨迹检测。[#566](https://github.com/yiyousiow000814/little-leaf/pull/566) 提供原画部件离线导出与回放。[#567](https://github.com/yiyousiow000814/little-leaf/pull/567) 导出共享墙面顶点、门窗与场景部件。[离线部件导出](art-audio/master-geometry.md)支持单独补齐缺失的上衣、围裙与后视尾部。其他新比例仍待确认，完整几何验收、运行时切换与发布均未完成。

- **ECO01–ECO10** · [#537](https://github.com/yiyousiow000814/little-leaf/issues/537) tracks [merged PR #539](https://github.com/yiyousiow000814/little-leaf/pull/539) and [offline calibration](development/economy-qualification.md). [Merged PR #544](https://github.com/yiyousiow000814/little-leaf/pull/544) adds [offline product classification and pricing](development/product-pricing.md) for ECO01, ECO02 and ECO10. Live prices, progression and save policy remain unchanged pending qualification and owner review.

- **0.1.11：**先完成「进店 → 入座 → 做菜 → 上菜 → 清理」的循环。精确行为、已有存档兼容及视觉验收以[批准决策](#approved-011-decisions)和[对应条目](#outcomes-011)为准。
- **验收口径：**桌面、网页与真机触屏各自验证。GitHub 合并、通过 CI 或生成预览包，都不能替代已发布或实机可玩证明。新状态只引用有明确提交、测试范围或发布记录的证据。
- **后续版本：**0.1.12 及之后见[原始规划](#original-requirements)；其中的提案、数值和版本分配不是已交付功能。

- **Gameplay bug closeout:** Draft [PR #511](https://github.com/yiyousiow000814/little-leaf/pull/511) covers walking pace, the chef pre-cook pose, the water-station handoff and direct cleanup on Web. Windows and Chromium gameplay comparisons are available for review. CI and player acceptance are pending.

- **REL01 release entry point:** [PR #457](https://github.com/yiyousiow000814/little-leaf/pull/457) binds the release plan to the existing common tag qualification receipt. Activation requires a separately approved tag at an exact qualified main commit. Each Web platform retains its independent delivery gates, and desktop release targets remain unavailable.

- **REL01–REL15 unified release pipeline** ([PR #494](https://github.com/yiyousiow000814/little-leaf/pull/494), [release guide](release/README.md#unified-tag-delivery-candidate)). One owner-pushed version tag triggers delivery. Each target finishes at provider acknowledgment. Preview and stable remain distinct. The first tagged delivery and live recovery evidence are pending.

- **CI10 Main Web CI** ([PR #502](https://github.com/yiyousiow000814/little-leaf/pull/502)). The timing record compares five and nine native shards and tracks full Guard-to-Gate duration separately from runner queueing.

- **Full-scene Web rendering** ([PR #506](https://github.com/yiyousiow000814/little-leaf/pull/506)). The Web floor-stroke optimization is merged. [PR #507](https://github.com/yiyousiow000814/little-leaf/pull/507) evaluates the independent staff simulation follow-up. The 60 FPS target, asset expansion and physical-device qualification remain open.

### 持续有效的产品范围补充

- **装饰与存档：**X 取消整个装饰会话（含出售），✓ 才一次应用；有未存进度才每 5 秒自动保存，手动和生命周期保存仍即时触发。[装饰事务与存档裁定](https://github.com/yiyousiow000814/little-leaf/blob/e10a02e2bc73c7c5a30933a6c4d5ec3fc574b8c0/docs/roadmap.md#L127-L129)
- **账户、仓库与邮件：**Google 登录以已确认云存档为准，不静默上传本地或回退；帮助下的数字 UID 是可复制的公开编号，不是存档认证身份。先交付已拥有物品的仓库，再接邮件领奖，不等于提前完成整个 0.1.17。[账户裁定](https://github.com/yiyousiow000814/little-leaf/blob/e10a02e2bc73c7c5a30933a6c4d5ec3fc574b8c0/docs/roadmap.md#L98-L110) · [仓库与邮件裁定](https://github.com/yiyousiow000814/little-leaf/blob/e10a02e2bc73c7c5a30933a6c4d5ec3fc574b8c0/docs/roadmap.md#L21-L23)
- **界面与美术：**FPS 上限保留 30/60；Show stats 默认关，区分实测 FPS 与上限。公交站用 D 配色，前提是符合原风格；这不是上线批准。[画面与 UI 裁定](https://github.com/yiyousiow000814/little-leaf/blob/e10a02e2bc73c7c5a30933a6c4d5ec3fc574b8c0/docs/roadmap.md#L246-L262) · [FPS 选项](https://github.com/yiyousiow000814/little-leaf/blob/e10a02e2bc73c7c5a30933a6c4d5ec3fc574b8c0/docs/roadmap.md#L312)
- **Preview cadence and scope (plan):** When more than 10 distinct, verified improvements have merged since the last fully delivered Preview, prepare one new Preview for the newest qualified integrated commit on `main`. Count an improvement once, not per PR, retry or test.
  - **One tag, all required targets:** One separately approved, exact-source Preview tag should automatically deliver that Preview to Web (itch.io and Firebase, each with its existing gates) and all required qualified desktop downloads in its approved plan (Windows x64, macOS ARM64 and Linux x64 as applicable). iPhone and iPad Safari acceptance belongs to Web and is not a separate native build. Do not drop a required target just because it is not ready.
  - **Delivery and approval:** Keep the Preview pending and carry the count forward until every required target is verified delivered and its required acceptance checks pass; a tag, source-only Release, CI run or partial upload does not reset it. Preview approval is scoped to its approved targets; it is not stable or broader public release approval and does not bypass any existing gate. This is a plan, not evidence of desktop tag support or permission to create a tag or publish. [Earlier Preview decision](https://github.com/yiyousiow000814/little-leaf/blob/e10a02e2bc73c7c5a30933a6c4d5ec3fc574b8c0/docs/roadmap.md#L190-L198) · [Current release gates](release/README.md#publish-an-approved-version)


### Character and music presentation plan

- **0.1.11: Keep the current 2D isometric characters.** Preserve existing appearances, clothing, equipment, work props and save compatibility. The 3D character pipeline (01.01) is paused with no release slot. This does not delete existing assets or pause unrelated scenery work.
- **0.1.11: Compact Music panel.** Plan a smaller, simpler panel as UI polish without displacing the current service and bug-fix gates. Keep the existing tracks, recordings, playback controls, volume settings and save behavior. Keep controls usable on desktop and Web, including touch.
- **0.1.18: Modular 2D clothing and equipment.** Target new variety alongside the original-style art work. Keep wearables aligned with character facing and motion, with readable role cues, correct front/back layering and consistent contacts. This supersedes the October 13 requirement that wardrobe outcomes 03.01 through 03.08 wait for 3D. [PR129](https://github.com/yiyousiow000814/little-leaf/pull/129) remains historical and closed.

These are planning targets under the [existing version plan](#original-requirements), not implementation or release approval.

<a id="long-term-version-gates"></a>

### Long-term design and version gates

Owner direction, 2026-12-13. Use this as a planning cross-check for the existing version sequence in [Part I](#original-requirements), not as a new feature list for the current release. Keep existing version numbers, dependencies, accepted scope and evidence gates. Do not treat an art study, a proposal, or this plan as runtime, merge or delivery approval.

**What keeps Little Leaf worth returning to.** There is no endgame. The intended restaurant-level cap is Lv. 800; levels mainly guide players through available features and record achievements, not define a finish or the only way to play. The short introductory range already proposed for 0.1.13 is a first slice, not a different final cap or a promise to author 800 progression gates. Even with more coins than they can spend, players should have reasons to return: make a cafe they recognize as their own, try a different menu or style of service, and enjoy a cute character or a scene they want to remember. Do not manufacture poverty, repeated expenses or compulsory goals to extend play.

| Existing version | Smallest worthwhile development step | Evidence before broadening |
| --- | --- | --- |
| 0.1.11 | Finish the basic service and safe decoration loop. Qualify approved 2D visual updates one at a time. Blender is an offline authoring option, not a runtime 3D conversion. | In real play an object looks right from four sides, a visible foreground object owns the tap while placement still uses the grid, and moving, storing and reopening preserve its identity. A character pilot must preserve motion, task timing, existing wearables and the ability to fall back. No pilot bypasses the existing integration, performance or release gates. |
| 0.1.12 | Make the first investment a real choice between useful capacity, a verified improvement to service, and a corner the player wants to decorate. | The player can say what changed and why the purchase was worth it. No guaranteed revenue or unverified stove-speed promise; earlier upgrade examples do not reverse the approved stove-upgrade removal. |
| 0.1.13 | Give learned recipes a home in the Cookbook and let the player choose a limited active Menu. Keep the exact number of slots open for playtesting. | Two different menus feel meaningfully different; a menu change affects new orders only. The player understands the first few guidance achievements without needing a level grind or a second set of progress locks. |
| 0.1.14 | Let the player pursue an identified missing research ingredient and permanently learn a dish. | A normal solo shop has a dependable path to the first required sample. Running out of samples does not remove a learned meal or turn cooking into a restock chore. |
| 0.1.15 | Test dish mastery on one signature dish before expanding it. Try a recognizable change such as plating or presentation alongside a reason it might suit this cafe. | A player who does not need more coins can explain why they wanted to develop this dish. The exact effect, cap, cost and reward are open; the older example levels, XP and research thresholds are hypotheses, not agreed mechanics. |
| 0.1.16 | Make service failures readable and recoverable before deeper customer preferences. | The player can distinguish a blocked route, a long wait and an unserved guest, and can change the layout or service to improve a later visit. |
| 0.1.17–0.1.19 | In order: make Shop and Storage safe to use; use the existing 0.1.18 plan for modular floors, visual options and a small 2D wardrobe slice; then make the first expansion serve a purpose. | The player can keep, move and combine what they own without changing its value or losing a save. The early art and outfit slice is useful on its own; it does not require every species, wardrobe slot or style to ship. |
| 0.1.20–0.2.0 | Try a small permanent achievement or collection in 0.1.20; test first-hour and return play in 0.1.21; keep 0.2.0 as the combined core-loop checkpoint. | Try both a normal early budget and a wealthy synthetic save (for example, 10,000 and 10,000,000 coins). Leaving and returning should preserve progress, with no deadline or daily penalty. A wealthy player can name something they would still cook, build or look for without another cash reward. Neither 0.2.0 nor completing the collection is an ending. |
| 0.2.10 / 0.2.14 / 0.2.15 | Keep the existing achievement-display, street and night-lighting slots. Night starts with one memorable scene with readable warm interior light, window light and restrained shadows. | The same cafe is enjoyable to look at while people, food and interactions are still legible and performance remains acceptable. Don't couple ambience to a new penalty or economy. Rain is a follow-on atmosphere experiment once that visual baseline is proven, with no assigned release number. |
| 0.3.0–0.3.2 | Keep the existing combined, regular-customer and branching-cafe milestones. Start relationships with one recognizable customer and a memory of something that really happened. Later, compare distinct food, decor and atmosphere preferences. | Two contrasting cafes can attract different customers and remain worth running; no single best menu or decor score. A regular should feel like someone with a history in this cafe, not another daily checklist. |

**Keep open, without scheduling implementation.** Seasons and optional events can combine scenery, food, clothing and audio; they should feel like a world changing, not just a recolor or deadline. [Opening cast](#opening-cast) includes animal residents, humans and woodland elves in 0.1.11. Later additions follow the same visual and interaction rules. For personality and memory, try lightweight event-driven behavior first. Generative AI is only a potential optional enhancement; base play must work without it, and runtime cost, performance and operating cost need independent validation before choosing it. No implementation, version or date is assigned here to rain, seasons, additional groups beyond the opening cast, or generative AI.

**Avoid paying for the same foundation twice.** Keep stable object/recipe/character identities, compatibility with existing saves, and a shared visual contract for direction, anchor, coverage, layer order and action phase. The selected owner should follow the actual visible foreground; cells remain placement rules. Keep presentation, ownership and task timing separate so a new lighting preset, a clothing variant, or a new recipe can be described as data instead of changing unrelated renderer code or historical saves. Introduce only the data the next playable slice needs; do not build a universal wardrobe, weather engine, or behavior system in advance. Preserve the existing renderer until exact visual, interaction and performance evidence supports retiring a replaced path.

### How to use current requirements and historical evidence

| If you are deciding… | Use this source |
| --- | --- |
| What to work on and what behavior to preserve | Start with [current scope](#current-state). For 0.1.11, read the [approved decisions](#approved-011-decisions) and the matching [outcome](#outcomes-011) together. Where an approved decision explicitly supersedes an older proposal, follow the decision. |
| Whether a change is accepted | Check the [development and verification guide](development/README.md) and the [release gates](release/README.md). Record the exact source or build, what was observed and which gate passed. Keep implementation, automated checks, visual or device acceptance, merge and publication separate; leave an unverified gate open. |
| What an earlier source, draft PR or test reported | Use the [original requirements](#original-requirements), [PR record](#principal-prs), [integration audit](#integration-audit) and [frozen status index](release/history/roadmap-status-2026-10.md) for their stated dates and sources. Do not copy an old completion label, ownership assignment or release claim into current state without current evidence. |

For example, the historical baseline records three stove levels. The active 0.1.11 requirement is the approved removal of upgrades with legacy-save normalization. The older description stays as evidence of the source it describes; neither description proves that the current build passes the removal and save checks.

<a name="当前执行状态与完整历史规划"></a>
<a name="当前优先级与所有权"></a>
<a name="状态口径"></a>
<a name="最新事实"></a>

此前这些标题下的日期、责任交接、草稿 PR 状态、CI、画面及发布记录已归入[原始历史索引](release/history/roadmap-status-2026-10.md)。

## Latest approved 0.1.11 decisions

<a id="approved-011-decisions"></a>

2026-12-16 · [到店与脏桌](#arrival-policy)及[世界美术首段](#world-art)为本轮批准范围。原有编号继续沿用。

These user decisions were recorded on 2026-10-10 in [PR141's frozen requirements](https://github.com/yiyousiow000814/little-leaf/blob/48e4a815eb58dd40d88f41c266df0ebbadc9555a/docs/roadmap.md#approved-011-decisions). They supplement the existing 76 outcomes; retaining Stove Upgrade benefits and the whole-map green/red placement overlay are superseded. Background earnings belongs entirely to 0.1.11, outside the 10a release gate. Implementation, ownership, actual verification, merge and release status remain governed by [current state](#current-state) and the corresponding domain contracts. Restoring requirements does not activate a private save capability, transfer old evidence or approve new gameplay/economy policy.

### Stove Upgrade removal — 04.03

Remove the upgrade UI, purchase paths, runtime mechanism and legacy level/speed bonuses; all stoves use base cooking behavior. Normalize historical upgraded placed/inventory stoves safely through save/reload while preserving unrelated identity, ownership, dishes/jobs and save/wallet integrity. Do not invent refunds, compensation, tiers or prices. Acceptance covers fresh and legacy levels 2/3, base-speed consistency, absence of upgrade paths and the actual UI.

### Physical placement — 06.01 / 06.09

Remove the entire green/red map overlay. Invalid feedback belongs only to the selected physical footprint for overlap, bounds or floor/wall surface violations. Reachability and door connectivity produce a separate nonblocking walking/access warning, not a purchase/move/confirm veto; physically valid staff islands do not require front-door connectivity. Preserve actual routing, bodies and ownership without teleportation. Verify enclosed placement and blocked/unblocked access after save/reload, and door move/cancel/confirm/restore with no stale red area at either position. The reported stale door area does not establish a hardcoding cause.

### Concurrent sink wash, dropoff and fallback — 04.07

A wash job must allow dirty-plate dropoff through another accessible side until capacity is full, preserving the janitor's job/contact and existing washing mechanic. If that sink is full or unusable, use another reachable sink with capacity. If all options are blocked, retain the carried dish and retry without stealing claims, exceeding capacity, teleporting or invisibly dropping it. Acceptance includes multiple waiters, both fallback cases, cancellation, pause and save/reload with exactly-once plate/queue custody; hand/plate contact and rim/occlusion need their own rendered evidence.

### Direct workstation pickup — 10.01 / 10.02

Remove the new service flow's serving-table dependency and reuse the existing direct chef-workstation pickup, preserving legacy owned counters and outstanding handoffs needed by old saves. The waiter may share the chef's logical standing tile, with distinct physical/visual contact positions so full sprites do not overlap; this is a Little Leaf decision, not verified original Restaurant City behavior. Keep one output/plate owner and one transfer. Verify repeated two-chef orders, genuine blocked-path retry, pause and save/reload without duplicate/lost plates or stranded orders; this requirement does not restate an old defect as currently unfixed.

**Implemented and accepted:** [PR #512](https://github.com/yiyousiow000814/little-leaf/pull/512) merged as [`ea6c646`](https://github.com/yiyousiow000814/little-leaf/commit/ea6c64628fcfc21992e012a10c49cf1079c78b94) on 2026-12-11. At cooking completion, a covered plate replaces the pot at the same burner. The waiter takes it directly from the stove. Purchased counters keep their value and saved counter handoffs finish. [Main Web CI](https://github.com/yiyousiow000814/little-leaf/actions/runs/48740486941) · [Main desktop qualification](https://github.com/yiyousiow000814/little-leaf/actions/runs/48740486935). Both exact-main checks passed. Release remains pending.

### Fixed four-bay parking purchase

Unlock the existing four bays through a fixed map For Sale/unlock sign, analogous to land expansion. Remove parking purchase from the placeable Decorate catalog; it cannot be dragged, relocated or instantiated as furniture. Show locked/unlocked state and a clear action. Cancellation/insufficient funds preserve the wallet; repeated activation and save/reload must not double-charge, duplicate bays or reset ownership. Retain the existing location, prices and economy policy. Acceptance includes actual sign interaction and usable unlocked bays.

### Coherent traffic and persistent visitor parties

<a id="parking-visitor-party-011"></a>

Road/parking cars share coherent traffic rules and velocity scale: slow on approach, yield on conflict, turn smoothly into a bay and yield before exit merging. Preserve ownership through transitions without speed jumps, teleportation, snapping or conflicting-car overlap. Each car carries 1–4 persistent restaurant visitors using existing customer/seating rules. Keep each member's stable party/customer identity, species and appearance tied to the same vehicle through disembarkation, the visit, return and applicable save/restore. Staggered meals/returns are allowed; the car waits until all original members board, with no replacement or unrelated passenger. Verify parties of 1–4, full/occupied restaurant handling, entry/exit conflicts, interrupted phases and recovery without orphan cars, stranded claims or identity substitutions. Do not invent admission, payment or seating policy; reported speed/appearance discrepancies remain observations until reproduced.

### Orthogonal land-expansion frontier

<a id="land-expansion-adjacency"></a>

Any in-bounds unowned plot sharing an orthogonal edge with any owned plot is eligible; no prescribed purchase chain or diagonal-only contact qualifies. After each purchase and load, recompute every eligible fixed sign from saved ownership, including subsequent north/south/east/west neighbors; eligibility is not automatic purchase. Verify the existing 10,000-to-adjacent-18,000 example, continued frontier expansion, diagonal/out-of-bounds exclusion, insufficient funds/cancellation and save/reload without missing signs or duplicate charges. Those amounts identify existing examples, not new prices or refund policy.

### Background earnings — 0.1.11 only

<a id="background-earnings-011"></a>

Settle eligible open-game hidden duration × the observed pre-absence average net-profit rate × 0.75 once. Use actual-play net profit with matching time units, not gross revenue, a wallet multiplier or an invented estimate. The averaging window, sufficient samples and fallback require explicit design/verification. Exclude manual Pause and close/reopen catch-up. Verify interval eligibility, local/cloud session authority, owner/device/clock/visibility changes and repeated-return/retry/interruption/save-reload without duplicate, lost or foreign-owner credit. Historical brief-callback or emulator evidence does not accept this formula or its authority boundaries.

### Explicit local progress migration and in-game Google binding

<a id="local-google-binding-011"></a>

Provide an explicit in-game bind/sign-in action after local play begins; account entry alone is insufficient. Keep the complete local restaurant intact until the intended cloud write and account/profile/revision are verified. If cloud progress exists, show both states for an explicit choice/cancellation; never silently prefer, overwrite or combine them, and protect the unselected state. Refresh cloud ownership/version at choice time so concurrent writes invalidate stale choices safely. Verify cancellation, denied/failed sign-in, network/interruption/retry and repeated actions without data loss, duplicate coins/items/restaurants or replayed transfer. State which origin's local save is actually accessible; cross-origin transfer requires an explicit supported path and verified source identity. Actual in-game presentation, recovery and hosted acceptance remain separate from source/mock checks; no Auth/rules change is authorized here.

<a id="original-requirements"></a>

## PART I 完整原始版本规划

### Little Leaf 版本开发路线图

从 0.1.10 到 0.3.0 逐步搭建基础与玩法

版本规划日期 2026 年 10 月 8 日

### 一 路线结论

Little Leaf 从童年玩 Restaurant City 的怀念出发，保留经营自己的小店、研究食物和自由装修的乐趣，并加入我们自己的原创改进。下一阶段要补齐的，是让玩家持续产生「我想把这家店变成什么样」的经营循环。当前已经有真实服务、行走、清理、工资、家具、炉灶和扩地；继续加动画或修表现，能够改善体验，却不能单独解决核心乐趣不足。

建议的核心循环是：看见想要的菜或店面效果 → 选择先投资厨房、菜单还是装修 → 营业得到金币、经验和研发食材 → 自动开放可制作的菜并培养招牌菜 → 扩出新空间 → 面对新的布局和经营选择。0.2.0 的含义是这条循环已经连起来，并经过实际试玩，而不是功能数量够多。

每个版本都必须交付一段可玩的变化。这是一份待讨论的开发方案，不把各版方案当成已经实现的功能。每次只推进一个可玩版本：确认本次范围 → 开发与基本检查 → 推送独立开发版 → 用户实际试玩 → 收集反馈并决定下一步。先解决这一版暴露的问题，再进入下一版，不把后续所有版本打包开发。版本顺序表示依赖关系，不表示已承诺的工期；不填写虚构日期、完成百分比或留存成绩。所有标为「试玩假设」的数字，都需要用实际服务速度和玩家反馈修正。

核心边界：单人也能完整成长，不做好友交易或交易锁；设备和食材条件满足后自动可做菜；不额外购买菜谱；研发食材不按每盘饭扣除；装修可以表达个人喜好；离开游戏不受损失或连续签到惩罚。联网交易、强制社交、季票和限时稀缺不进入本轮。

#### 本次调整的优先级

先把服务流程简化，再叠加成长。下一版计划取消独立出餐台作为必需环节，改为做完后从炉灶取餐；清洁工完成清扫后脏污消失，不再必须搬运到垃圾桶。0.1.10 的冻结交付不改，这两项放在 0.1.11。原有出餐台与垃圾桶仍是旧资产，不因新规则被清零或强迫重买。

本路线把三类内容分开：用户已提出的需求、能独立查证的 Restaurant City 历史机制、Little Leaf 自己的实现提案。用户描述的全页菜单、服务问题图标和色彩方向可直接作为需求；没有完成视觉核验的图片，不据此断言具体按钮、菜名、动画或星级公式。

### 二 当前游戏基线

本节记录 0.1.10 冻结阶段的源码快照 dd48fd9，不代表其全部流程都将沿用到后续版本。后继 938ad37 只改发布说明，不增加玩法。本节属于源码核对结果；它不等于新一轮真人试玩或性能测试。教程、开场到客、渲染与测试仍在独立推进，不能提前当成已经交付。

#### 已经存在的能力与旧流程

- 新档源码余额为 1200 金币。初始餐厅有一组桌椅、炉灶、饮品台、水槽、出餐台、垃圾桶和收银设施，已有核心员工。

- 一次完整用餐结算收入 200 金币；饮品是整单服务的一部分，没有另一笔独立饮品收入。初始上岗员工工资合计为每游戏分钟 50 金币。真实整单耗时还包含备餐、行走、饮品、就餐和结账，不能只用做饭时间推算收入。

- 历史版本曾有炉灶速度档位，已按 04.03 取消该设计。旧档只做兼容处理。基础烹饪动作参考为 45 秒。员工雇佣、轮班、欠薪约束存在，但没有员工训练、疲劳或技能树。

- 历史记录中的桌椅款式价格为 280、420、1200、3600；贵款主要是外观选择，没有已证实的收益加成。植物、灯、书架、地毯、隔断、地板、墙体、门窗均已可用。

- 家具移动、旋转、通路校验、装修会话内退款和历史物品转售已经存在。历史转售通常按原购买成本的一半计算，不能在新价格上线后改用今天的价格。

- 初始范围 12×9，共有 24 块 3×3 土地可扩至 18×18。现有每块土地按空间圈层定价 10000、18000、30000，含邻接和分区推进规则，没有等级门槛。

- 旧代码中的室外排队（按[新规则](#arrival-policy)移除）、等餐不耐烦、离店，以及顾客在实际经过的地面上留下碎屑或香蕉皮均已实现。清洁工会清扫并送往垃圾桶。不能再把「实现随机垃圾」列为新功能。

- 停车场已有四个车位，价格 2000，产生真实来车顾客并共享到客节拍；目前不能宣称它必然增加客流或利润。

#### 本轮真正需要补齐

源码中尚未找到餐厅经验等级、具名菜品和可选菜单、研发食材库存、菜品成长、永久目标奖励、按成长推进的商品目录，以及装修收藏奖励。服务统计已有，但还没有把经营成果变成一条让玩家想继续完成的成长线。

初始资金的当前确认基线为 1200，用户此前提出的 1000 保留为历史参考。是否改动仍待决定；本路线只允许在隔离的新档里比较两个候选数值，不将 1000 当成已批准的新规则，不扣减旧档余额。

### 三 新需求已经安排在哪里

下表用于检查本轮补充是否有遗漏，右栏是到时实际验收的事情。前一轮桌椅、厕所、菜园、壁纸、门、沙发、围栏、水景、奖杯和夜景仍保留在后续依赖路线中，并未被这次补充替代。

| 需求 | 版本 | 验收重点 |
| --- | --- | --- |
| 炉灶直接取餐 | 0.1.11 | 不要求独立出餐台 订单与取餐预约不丢失 |
| 清洁后脏污消失 | 0.1.11 | 无必需的垃圾桶运输链 旧在途任务安全迁移 |
| 玩家点脏污和小烟雾 | 0.1.11 | 点一次完成一次 扩大淡出的短效果不遮挡 |
| 清洁获得少量经验 | 0.1.13 起 | 经验存在后才发放 同一脏污不能重复刷取 |
| 简化厨师与炉灶显示 | 0.1.11 | 厨师原地小动作 烹饪不露食物 成品完成后出现 |
| 只保留正常速度与暂停 | 0.1.11 | 移除1×/2×切换 旧档2×归一 暂停状态保留 |
| 全页 Menu | 0.1.13 | 菜品 设备食材缺口 成长与供应选择一页看清 |
| 店外食材商可交互 | 0.1.14 | 可查看并购买样本 缺失食材有确定获得路径 |
| 原因图标与服务口碑 | 0.1.16 | 脏乱 缺座 等餐等原因可区分 影响有限且可恢复 |
| 图片优先商品目录 | 0.1.17 | 图片与价格清楚 鼠标悬停和手机点击都有详情 |
| Shop 与 Storage 分开 | 0.1.17 | 购买 收纳 再摆放 出售四种操作不会混淆 |
| 免费收放并保留资产 | 0.1.17 | 风格 升级 历史成本和数量不因收放变化 |
| 地砖组合与稍鲜艳的配色 | 0.1.18 | 中心边角接得上 颜色更饱满但风格不突变 |
| 有辨识度的饮品机 | 0.2.1 | 外观与实际接杯流程对应 可用作多格样例 |
| 展示台和柜顶可以摆东西 | 0.2.3 | 承托 父子关系 高度遮挡正确 不占用食物槽 |
| 低隔断 | 0.2.4 | 区分空间同时保留视线 通行规则清楚 |
| 路面 路缘 排水细节 | 0.2.14 | 店门和真实进出路线连贯 不只是背景贴图 |
| 不做好友交易与锁 | 全部版本 | 食材获取完整单人可行 不新增社交门槛 |
| 真实前后对照与缩放验收 | 每次视觉变更 | 相同机位缩放场景 动画实录 正常及最大缩放检查 |

### 四 版本总览

| 版本 | 这一版交给玩家玩的东西 | 必须先具备 |
| --- | --- | --- |
| 0.1.10 | 先稳定开门 教程 到客 服务和保存 | 当前冻结范围保持 |
| 0.1.11 | 炉灶取餐 直接清扫 手动清洁与烹饪小动效 | 旧订单和清洁任务可安全迁移 |
| 0.1.12 | 自选首笔投资并看见实际结果 | 简化后的服务与结算稳定 |
| 0.1.13 | 全页菜单 菜品选择 餐厅经验与少量清洁XP | 逐单与逐事件唯一账本 |
| 0.1.14 | 研发食材与可交互的店外食材商 | 菜品和永久掌握条件 |
| 0.1.15 | 培养招牌菜并获得可见成果 | 食材与菜品成长可保存 |
| 0.1.16 | 原因图标 布局反馈与服务口碑 | 实际失败原因与服务统计可靠 |
| 0.1.17 | 图片目录 独立Shop和Storage 免费收放 | 资产身份与原购买成本稳定 |
| 0.1.18 | 模块地板与小幅更饱满的配色 | 放置 旋转与材质规范 |
| 0.1.19 | 为具体用途扩地并重新布置 | 投资与装修路径可行 |
| 0.1.20 | 永久收藏目标和再次回来 | 菜品 装修 空间连通 |
| 0.1.21 | 第一小时与回访完整调优 | 核心链路与恢复路径齐全 |
| 0.2.0 | 核心经营循环验收 | 功能 体验 乐趣分别验证 |

这些版本不是孤立系统。0.1.12 的投资目标会指向 0.1.14 的食材和 0.1.19 的空间；0.1.15 的招牌菜会让 0.1.20 的收藏有意义；0.1.16 的布局反馈会用于判断每次扩地是否值得。

### 五 解锁规则和经济的共同约定

#### 一条条件链避免三重锁

<a id="pricing-class"></a>

#### 商品如何定价 · Class

家具、厨具、装饰和地板等商品共用一套定价分档。先找同一商品系列、同一计价单位的 Basic 基准价 B，T1–T5 用对应倍率检查候选售价。不同系列各有基准价，同档商品不必同价。

| 商品 Class | 相对 B 的候选售价范围 |
|---|---|
| T1 Basic | 1 倍 |
| T2 Standard | 1.5–2 倍 |
| T3 Advanced | 2.5–4 倍 |
| T4 Premium | 5–8 倍 |
| T5 Luxury | 10–20 倍 |
| T6 Special / Limited | 特别款／限定款，定价规则待定 |

**T6 已确认为第六档。** 当前离线评估工具只识别 T1–T5，另有独立的 `special` 标记。该标记本身不加价。T6 的倍率尚未确定，不从 T5 向上推算。

T1–T5 沿用[商品定价评估](development/product-pricing.md)与[评估代码](../tools/qualification/product_pricing.py)。这些区间用于离线审核，具体价格还要核对材料、品质、可比商品和经营预算。未定档的旧款保留待审状态，不按售价倒推档位，不自动改写现价。定价档位本身不给任何玩法加成。

#### 菜品如何开放

商店按[商品定价 Class](#pricing-class)核对售价。菜谱单独列出需要的烹饪功能。餐厅等级只引导供应渠道和成长奖励。菜品熟练度独立记录，不能改变厨具类别。

所需研发食材全部掌握后自动学会菜品。有能完成该工序的厨具 才可制作，加入当班菜单才接新单。菜卡分别显示食材缺口、厨具类别与供应状态。无需另买菜谱。旧订单保留接单时的菜品和熟练度。

起步菜必须免费并永久可用。新手不需要先升等级、再等食材、再存设备费才能开始营业。旧档已买入的设备、土地和家具保留使用权；新增目录门槛不追溯没收已有物品。

#### 三种成长资源各有用途

- 金币用于设备、员工、家具、土地和少量确定性的研发补缺。营业收入是主要来源；工资是持续流出。物品转售只返还一部分已支付成本，不构成赚钱循环。

- 餐厅经验只记录成长，不可消费。成功结算的订单提供主要经验，菜品熟练度主要改善经验效率；经验系统上线后，有效玩家清洁只给少量辅助经验。购买家具、反复摆放和取消交易不给经验。

- 研发食材用于首次掌握和菜品研究，成功消耗后得到永久成果。已掌握食材不会因为研发库存归零而失效，日常出菜也不扣研发库存。不新增体力、钻石、研究券等另一套通用货币。

建议暂时保留整单基础收入 200，不同时引入复杂的菜价、原料成本、租金和小费。先通过经营效率决定现金，通过菜品研究决定成长和身份，降低通胀和调参难度。餐厅经验、金币与食材不能互相无限兑换。

#### 第一轮平衡实验

以下均为隔离测试档中的试玩假设，不是已批准的实现范围或最终上线价格。600 等提案用于比较投资取舍，不代表必须涨价；若涨价只增加等待，就弃用，不能为了给版本制造内容而增加刷钱。

| 项目 | 候选起点 | 需要验证的问题 |
| --- | --- | --- |
| 新档金币 | 1200 当前基线；1000 仅作待决定的独立对照 | 会不会尚未理解经营就把钱花光 |
| 完整用餐收入 | 200，先沿用当前值 | 基础营业能否扣完工资仍稳定赚钱 |
| 核心员工工资 | 合计 50 每游戏分钟，先沿用 | 真实整单速度是否支撑可恢复的现金流 |
| 第一组额外基础桌椅 | 实验价 600，历史价 280，[离线基准](#atlas-money) 300 | 增加座位和布置店面能否构成取舍 |
| 小件装修 | 先保留现有 45 至 110 的低价层 | 玩家能否在经营投资之外也买一件喜欢的东西 |
| 初次相邻扩地 | 4000 至 6000 的试验区间，当前为 10000 | 存钱时是否仍有小目标可做 |
| 经验台阶 | 累计 0、25、75、150、250、375，对应 1 至 6 级 | 高速布局和装修优先玩法能否都自然成长 |
| 基础订单经验 | 5；熟练等级提升为 6、7 | 菜品成长能否有价值而不碾压基础菜 |

新价格只影响未来购买。原有财富、购买成本、退款基础和已拥有的土地不重算。若先期实测表明当前价格已经产生好选择，就不为符合表格而涨价。0.1.11以后按正常速度分别报告真实墙钟时间和游戏时间，不再让玩家选择加速档。

#### 防止失误变成死档

基础服务设施和免费起步菜永远可以恢复。停业不再接新客，但完成已接服务和清理；进入真正空闲后停止工资。遇到欠薪先给出实际原因、让额外员工休息、保留基础营业能力，而非禁止开门。

需要验证工资债务能靠正常营业偿还。如果现有自动扣款会让玩家每次收入归零，可试验「每笔结算最多拿一半偿还旧欠薪」并明确展示剩余债务；它不是额外收费或债务豁免。最后一笔未营业的装修交易可撤销，历史物品按既有成本规则处理，不给反复购退套利空间。

#### 0.1.10 当前这一版先稳定交付

本版只完成当前在推进的教程、开场到客、服务呈现、渲染和保存等既定修正。给用户的是一个能顺利开始、看懂基础操作并持续运行的开发试玩版。新增食材、厕所、种菜、模块家具和夜景不塞回这一版。

通过条件是新档能完成真实服务、跳过与完成教程都不破坏进程、保存重开不丢现有资产，关键画面与输入经过实际检查。用户先试当前版本，提出实际问题后再收紧 0.1.11 的范围；不为了路线图而继续扩大 0.1.10。

### 六 0.1.11 服务流程先简化

#### 玩家体验与规则

做饭完成后，菜留在炉灶对应的待取状态，服务员到炉灶取餐并送到目标餐位。保留厨师、菜品、订单和取餐预约的真实关系；不需要先搬去另一张独立出餐台。炉灶上的待取菜不能被下一锅覆盖，两个服务员也不能拿走同一份菜。

清洁工到达脏污并完成清扫后，脏污从场景移除，任务结束。不再要求把它装进携带物再走到垃圾桶。桌上的脏盘、洗碗及水槽是另一条流程，本版不因此一起取消；工资、收银和已完成订单的结算也不顺带改写。

玩家可以点中店内实际存在的地面脏污，主动帮忙清洁。成功时只出现一小团短暂扩散并淡出的烟雾，结束后露出干净地面；不做覆盖人物和餐具的大特效。不要求玩家不停点击才能经营，清洁工仍能自动完成自己的工作。经验系统尚未上线时不显示假经验条，也不补发想象中的历史XP。

炉灶在烹饪中不展示细碎食材和详细食物，只用锅与锅盖表达工作；完成后才出现装有成品的盘子，服务员直接取走。厨师原地面向炉灶，以小幅手部和肩部动作表达轻量操作，清楚区分「烹饪中 → 可取餐 → 已取走」。减少反复备料、拿放与无必要绕路，不再走一趟独立出餐台。

锅具表现只由真实烹饪状态驱动：锅身轻轻起伏或摆动，锅盖稍有滞后或反向小幅运动，偶尔出现一次小幅跳盖；取餐、空闲或停工后归位。它是轻量手绘式动态，不是一直弹跳的装饰，更不改变当前起步45秒烹饪时长。提供减弱动态的方式，不能靠频繁抖动表达效率。

本版移除玩家界面的1×/2×速度切换，运行统一为正常速度，保留Pause。读取旧档时，即使保存过2×也归一为正常速度；原来是否暂停仍然保留，不能迁移后擅自开门或继续扣工资。简化动画不等于缩短45秒基础烹饪时间，新完整服务耗时另外测量。

#### 经营取舍与范围

减少中转和垃圾运输，是用户选择的服务方向，不代表已经测得整单更快或净利润更高。必须重新测量取餐排队、炉灶占用、服务员走路与清洁任务量；简化后工资和雇员价值可能变化，但先不连带涨价或改全部数值。

布局仍有取舍：炉灶必须让厨师和服务员够得着，更多座位依然会增加厨房负担。已有出餐台与垃圾桶可保留为可选旧资产或收纳物，不再作为基本营业的强制条件。本版不新增另一种必需中转设施来替代它们。

#### 存档和功能验收

旧档保留金币、员工、家具、付费成本和布局。在途菜仍使用原订单身份；已有出餐台上的待取菜采用一次性的兼容交接，安全结束后不再生成旧中转任务。不能迁移时把同一份菜同时留在旧台和新炉灶。清洁工已经携带的旧垃圾按唯一清洁任务安全结清，不复制脏污或再次发奖励。

自动清洁与玩家点击共享同一个脏污身份和完成锁。已经被清理的目标再次点击不触发第二次奖励，NPC走向被玩家清掉的目标时能够取消或选择下一个任务。清理中保存重开，不重复删除、不留悬空预约。

#### 给用户试什么

从新档完成一单，再在同一间店观察一次自动清扫和一次玩家点击清扫。另用复制的旧档测试炉灶正在做菜、旧台有菜、服务员持盘、清洁工已拾起垃圾等中间状态。问：「现在做菜和清洁是否更直观？锅盖动起来是否恰到好处？」如果只是步骤少了却更堵，先修交接和工作面，不靠更快速度掩盖问题。

### 七 0.1.12 第一笔自己选择的投资

#### 玩家体验和本版规则

玩家首先需要回答「我现在能改变什么，为什么要改」。这一版沿用现有桌椅、炉灶和装修，做出真正可选择的第一轮投资，而不是只增加统计面板。

提供三个可固定的目标：多接待一位顾客、缩短厨房等待、布置一个喜欢的角落。玩家可以任意更换目标，保留已经完成的投资记录。目标卡显示所需金币、购买入口、预计改变的环节；完成后展示真实发生的结果，不杜撰预测收入。

首轮用现有桌椅、调整取餐路线和两三件低价墙饰做比较。先在独立新档试座位和装修预算。厨房等待目标先拆开查看烹饪、待取与送餐时间，只有取餐路程确实过长时才建议移动现有家具。

自选目标是购买与经营计划，不是免费金币任务。完成时记录买了什么、用途是什么，并让玩家看见实际使用或店面效果；不额外送金币、食材或可售卖奖品。小循环是「营业攒钱 → 自选投资 → 看到变化 → 记录成果 → 选下一个目标」。本版新增的是这条可理解的目标和反馈线，座位、炉灶和装修本身是沿用能力。它能否构成足够明显的可玩改进，必须交给用户试，不能先宣布核心乐趣已经解决。

营业摘要显示本段收入、工资、净变化、完成订单数和流失原因。账面余额与摘要必须可核对。「多一张桌」不是保证多赚，「停车场」也不能标成无依据的利润加成。

#### 取舍和范围

多一组座位可能加重厨房等待。缩短取餐路线能减少走路，对烹饪时长没有影响。装修只改变外观。三条路径都保留正常经营的机会。

本版不增加新的设备类型、员工技能、菜品系统或任务货币。也不重做已经可用的移动、旋转、垃圾生成和工资系统。目标是让已有系统第一次成为一段有动机的玩法。

#### 验收与给用户试什么

功能验收：一笔订单只收入一次；营业摘要和存档余额一致；目标切换不重复计入投资完成记录，也不产生额外金币；取消购买和余额不足不扣钱；关闭后完成在途工作并正确停薪。

试玩假设：用户在前 10 分钟完成至少一次自行选择的投资，并能说清「我为什么先买这个」。试三条不同路线，观察选择后是否出现可感知的变化；不要求三个选项收入完全相同。给用户的实际问题是：「如果我不提示，你接下来最想买哪个？刚买的东西有用或让你更喜欢这家店吗？」

不通过时：如果三样都能立即买完，调整预算与相对价格；如果调整动线没有效果，先找真实瓶颈；如果装饰始终被忽略，改善预览和组合效果，保留低价入口，而不是给所有装饰强塞金币加成。

#### 依赖和存档

依赖0.1.11已稳定的新取餐和清洁流程；教程只教本版实际存在的目标和购买。新增目标标识与摘要账本；旧档默认没有固定目标，余额、原购买成本和布局原样保留。验收后交付独立开发版供用户试，不因此自动正式发布。

### 八 0.1.13 菜单选择与餐厅成长

#### 玩家体验和本版规则

把没有身份的通用饭变成可以记住、选择并比较的菜。首包只做三道原创菜，不先堆大量灰色图鉴：青蔬浓汤、香草焖饭和番茄烩饭。它们都能使用现有炉灶，饮品仍是整单服务的配套环节。

Menu 使用独立的全页菜单界面，清楚展示大图、菜名、当前供应、熟练等级、设备条件和食材缺口。顶部能回到餐厅，选择一款菜后看它的完整信息与下一步，不把重要规则塞进只能悬停才出现的小角落。桌面、键盘和触屏都能完成选择；首次只显示当前真实可用的分类，不照搬未经核验截图中的具体标签。

第一轮采用两个当班主菜位，第三道是替换选择。限制的理由是小厨房同时准备的菜式有限，界面必须说明；这是待试玩的规则，不是为了拖慢成长。换菜单只作用于新订单，可随时更换且不收费。若玩家只觉得被限制而没有取舍，应改为一至三道自由选择，或取消数量限制。

候选差异是基础烹饪时间系数 1.00、1.10、1.20，搭配每单经验 5、6、7，金币仍为 200。基础起步菜仍保留当前 45 秒烹饪动作；后两种候选菜略慢，换取更多经验，不擅自把用户认可的起步烹饪时长缩短。快菜现金吞吐较好，慢菜经验偏高。必须用整单服务实测修正，不能把动作时间系数直接当成整店利润比例。菜品外观、订单图标、等待说明都应对应实际菜。

引入餐厅经验与 1 至 6 级的短成长线。成功结算的新订单提供主要经验；有效的玩家清洁事件只给少量辅助经验。等级奖励与采购是两件事：奖励可解开新供应预览或发一个明确物品，但不能仅给玩家一条「又升一级」通知。起步菜单和已有设备不受等级阻挡。

#### 解锁关系和经济

本版先做菜品身份、菜单与经验，0.1.14 再接研发食材。初始三道菜暂按起步菜开放；下一版迁移必须保留其可用状态。2 级可以展示新食材来源，3 级展示招牌研究，后面的等级优先给目录预览、摆件或收藏进度，不按等级另锁每一道菜。

经验上线后，玩家帮助完成一个真实且唯一的地面清洁事件，可以试给1点餐厅XP作为小反馈。此数值是初始假设，应明显小于正常服务与菜品发展的收益；清洁收益若超过正常服务的合理比例，就调整参数。重复点击、反复载入、收放摆件和同一脏污的NPC接续都不能重复得分，也不鼓励故意制造脏乱。经验系统上线前的清洁不凭空追补经验。

不引入涨价、饮品单卖或顾客口味细分。每道菜的数据中保留设备要求、基础时长、基础经验与插图。订单在接单时保存菜品标识和奖励快照，避免换菜单、升级或重载时改写旧订单报酬。

#### 验收与给用户试什么

功能验收：换菜单不使已接订单消失；桌面显示与订单一致；结账、重载和重试不重复给经验；离开的未完成订单不发完整经验；菜单为空或所有菜不可做时有免费安全回退。

试玩假设：给用户两段各约 5 分钟的营业，允许换菜单。问：「你能感觉到两种菜单的差别吗？你想要现金更快还是等级更快？为什么？」若所有人只是选高经验数字而不看厨房状态，说明时长或奖励差异不成立。

不通过时：先调整两三个菜的数据和反馈；不要靠增加十道相同菜来掩盖选择无效。等级若频繁弹窗打断观看，改成安静积累、里程碑集中展示。

#### 依赖和存档

依赖 0.1.12 的收入账本和目标卡。旧档在途通用饭映射为兼容起步菜，继续按原先 200 结算；经验从升级后新订单开始记录。若要用历史服务数补经验，应单独明示方案，不能虚构历史菜品或悄悄重算玩家等级。

### 九 0.1.14 食材收集与自动开放新菜

#### 玩家体验和本版规则

让玩家第一次因为「还差一样食材」而想再营业一小段。研发食材是收藏和研究资源，不是厨房日常补货负担。库存用完以后，已开放的菜仍可制作。

首包控制在六种食材：番茄、胡萝卜、米、香草、蘑菇和牛奶。起步菜所需的基础食材预先掌握；新档教程给一份可选择的研发样本，玩家据目标选择下一种食材。第一次研究某食材消耗一份样本并永久掌握；后续样本留作招牌研究。没有额外的「买下这张菜谱」按钮。

先预览一道候选菜「香草蘑菇汤」。提案沿用现有炉灶做这道汤。掌握蘑菇和香草后自动学会，缺厨具时保留学习记录。具体步骤见[菜品与厨具对应表](#recipe-path)。

获得样本的主路是自选营业目标：例如成功结算若干单后，从三个明示样本中选一份，至少一份对应玩家固定的菜品目标。首轮门槛可试 4 至 6 单；必须根据整单实测缩放。目标不设现实时间截止，不要求连续登录，也不需要好友。

#### 取舍与经济

同一份米或香草样本将来能投入不同招牌菜，带来「做新菜还是先把拿手菜练好」的取舍。新食材首份必须有确定的单人途径；随机额外掉落只能增添惊喜，不能堵住唯一主线。

店外食材商是真正可交互的角色或摊位。玩家走到或点击它可打开小型商品面板，看到食材图、拥有数量、售价和能帮助哪些菜，确认后把样本加入研发库存。首轮先提供少量明确货品；若测试轮换货品，必须同时保留一个较慢但确定的指定补缺途径，不能让唯一目标无限等随机刷新。

金币买样本会与装修和设备争夺预算，这种选择可以保留；但不复制Restaurant City不同时期的高价、付费直购、好友供应或签到断档。首轮不做好友交换、库存锁和交易许可。样本不能循环换回更多金币或样本，不靠强制每日限购人为拉长等待。商人点击、成交、余额不足、重复确认与保存重开都必须保持一次性交易，外部摊位也不能堵住店门与顾客路线。

#### 验收与给用户试什么

功能验收：样本消费和永久掌握原子化；失败不扣库存；重载不重复领取；配方缺口、设备缺口和自动开放结果一致；已会做的菜不因研发库存为零消失。

试玩假设：玩家固定一款新菜后，能在第一次正常游戏时段内完成其中一条明确路径。先以 10 至 15 分钟作为观察窗口，不把它当成承诺。问：「你知道下一份食材从哪里来吗？你想要哪道菜？食材用完以后，你觉得还能继续营业吗？」最后一问用于检查规则是否讲清。

不通过时：若只是被动等随机掉落，增加目标奖励的确定性；若所有食材随手买齐，减少无差别供给、保留自选路线；若觉得像补货劳动，移除任何按盘扣研发库存的实现。

#### 依赖和存档

依赖具名菜单和逐单奖励账本。新增食材库存、已掌握集合和已领目标记录；旧档起步菜对应食材全部标记已掌握。教程只需一次真实选择与研究，不能用要求无法获得食材的任务阻断营业。

### 十 0.1.15 招牌菜成长

#### 玩家体验和本版规则

这版解决「新菜有了，为什么还要经营它」。每道菜先做三个有意义的熟练等级，暂不做十级重复点击。候选规则是新菜为 1 级；累计成功服务达到 8 和 24 次，并分别消耗一组明示的研发样本，可研究到 2 和 3 级。实际次数必须结合并行餐位和整单速度修正。

研究奖励主要是每单经验在本菜基础值上增加 1 和 2，以及实物表现变化：更完整的摆盘、菜品卡上的成长记号、最高级可放进店里的小型招牌展示。金币仍保持整单 200，避免菜品等级、到客量和设备效率同时倍增现金。

不能仅把同一张图角落数字改大。研究前显示下一阶段外观和准确效果；完成后新订单会呈现变化。已接订单不因研究立刻改变报酬。最高级展示品是长期成果，不需要重复购买或每天维护。

#### 取舍与内容上限

把同一份样本投入招牌菜，或拿去掌握另一种食材，都应有合理动机。起步菜与后来菜各留不同厨房节奏，避免新菜只是旧菜的全面上位替代。0.2.0 前总量控制在约六道完整可辨认的菜，重点做好差异和成长呈现。

本版不做员工技能树、菜品稀有度抽卡、随机研究失败或限时成功率。金币支出仍集中于经营与装修；研发样本负责食物成长，不再叠加研究费来制造双重付费。

#### 验收与给用户试什么

功能验收：研究条件、扣样本、提升等级和发展示品一次完成；重复点击与重载不能重发；达到满级后不再误扣；在途订单继续使用原奖励快照；所有菜都能通过确定路径升到顶级。

试玩假设：玩家愿意自己指定一道拿手菜，且能说清为什么。测试中给出「升级当前菜」和「研发新食材」两个真实可行选项，观察是否存在偏好不同的合理选择。问：「你会给哪道菜当招牌？这次提升哪里让你觉得值？下一步还想做别的菜吗？」

不通过时：如果只有数值感而无成就感，先改外观和展示；如果满级一菜压倒全部其他选择，缩小经验差并增强不同菜单的适用情境；如果重复营业像刷次数，降低硬性次数，保留样本分配的选择。

#### 依赖和存档

依赖研发食材与菜品订单身份。迁移时已开放菜从 1 级开始，旧通用服务统计不猜测分配到具体菜。展示品用唯一奖励记录发放，后续移动和存放不影响已获得资格。

### 十一 0.1.16 看得懂也改得动的布局经营

#### 玩家体验和本版规则

当前行走、服务和清理已经有实际空间成本。本版不重写模拟，而是让玩家看得出瓶颈，并验证自己的改法。具名菜单出现后，快菜和慢菜会给厨房、服务和座位带来不同负荷，这时优化布局才有更明确的问题。

加入简洁的阶段反馈：无座离开、等烹饪、等送餐、等清桌和通路受阻。点开时只显示实际原因和可达入口，不用含糊的「效率低」。营业小结按最近一段有效营业比较完成订单、流失原因和员工移动，不把未校准的预测当事实。

角色身边增加短暂、对应真实条件的需要提示，例如缺可用炉灶、缺工作台或尚未安排工作，只用于员工确实不能执行任务的时候。一次优先显示一个最相关问题，解决后消失，点击可以定位对应物件或安排入口。这些交互是 Little Leaf 的提案；参考图片只能证明原游戏有附着角色的短文字提示，不能证明其动画和清除规则。正常工作不持续冒文字泡。无位者边走边离开，不显示队列位置。

本版同时明确后续物件共同遵守的放置规范：资产身份、占地格、朝向、工作面、通路、历史成本与保存方式。已有能力直接沿用，不做无必要的重写；此时仍用现有家具改善布局，真正多格设施留到 0.2.1 以一个可用样例验证。

装修预览沿用现有通路检查；补齐针对新菜单和订单状态的提示。允许免费挪动已有家具，让玩家用摆法解决问题。比较试验必须保持正常速度，并尽量让菜单与员工相同，否则应标出条件已变，不能声称全部改善来自布局。

#### 原因反馈和可以恢复的服务口碑

紧凑服务区节省走路，但会牺牲想要的店面分区；增加座位可能拉长等餐；再招员工有买入成本和工资，必须有可用工位。以两种都能挣钱的房间为目标：紧凑效率型与留有装修空间的舒适型，而不是唯一标准答案。

顾客提示要区分真正原因：没座位、等餐太久、地面脏乱、桌上脏盘未清、通路或设施不可用，不能全部显示同一张生气脸。优先显示当下最影响服务的一项，旁边可查看短文字说明。情绪是结果，图标负责解释原因；离店记录保留实际触发原因，不把偶然遇到的一片垃圾全部判成拒客。 [脏桌超时](#arrival-policy)为双图标例外，保留原因并同时表示不满意。

加入明确命名的「服务口碑」，与餐厅XP、菜品熟练度分开。首轮可用最近20次有效到店结果作观察窗口，正常完成与因真实服务问题离开分别记账，同一顾客最多记录一个最终结果。教程暂停、装修暂停或主动安全关闭造成的特殊退出不当作差评。这是Little Leaf的提案，不声称等同于参考图中的星级算法。

口碑需要有可感知但可恢复的作用。初始实验可让它在有限范围内影响到客节拍，例如基准上下10%，每完成一小组访问再更新；这些数字必须经过净收益和容量测试。低口碑保留基础客流，正常完成一段服务便可回升，不永久锁住食材、等级或土地。高口碑也不能突然灌入远超厨房能力的客流。先用已存在的等待失败驱动变化，脏乱拒客等新增分支单独验证其阈值和提示，不照搬未核实的原作公式。

手动清洁XP沿用0.1.13的唯一事件规则，自动化与玩家帮助互相兼容。不要通过增加垃圾数量制造刷经验劳动；清洁应该让店恢复正常，而非成为必须不断点屏幕的主线。

#### 验收与给用户试什么

功能验收：显示原因与模型状态一致，角色需要提示只在真实阻塞时出现且修复后清除；服务口碑与XP分别保存，重复离店回调不重复扣分，改善服务后能回升；不可达座位提示正确；调整家具不吞在途盘子、顾客或员工任务；客人正常进出；新增统计不改变原先结算或随机垃圾规则。

试玩假设：给用户一个有明显但可修复瓶颈的测试店，允许他自行调整。问：「你觉得堵在哪里？你只改一处，会改哪里？改完比原来好吗？」完成后再让他自由摆一个自己喜欢的版本，检查它仍然可经营。

不通过时：如果提示变成照着箭头完成唯一布局，减少答案式指引；如果最佳策略是堵门、迷宫或故意囚住服务员，修正到客、寻路或计时边界；如果只有招人有用，重新检查步行、炉灶取餐工作面和菜单差异。

#### 依赖和存档

依赖 0.1.13 至 0.1.15 的不同菜单负荷。新增的比较统计可以重建，不能成为存档必填硬依赖。历史布局保留，不按新的建议自动搬动家具。针对满座、旧墙门、扩地边界和旧垃圾状态做兼容用例。

### 十二 0.1.17 看图选物与可靠的Shop和Storage

#### 玩家体验与规则

商品目录以大图为主，格子直接显示价格与基本可用状态，玩家能先认出物件再决定查看详情。鼠标悬停或键盘聚焦显示名称、用途、占地、条件和说明；触屏用点按打开等价详情，不能依赖没有悬停能力的手机去猜。购买必须有清楚的确认入口，不能把查看详情误当成交。

Shop只表达可购买商品，Storage只表达已拥有但当前没放在店里的物件。两者有清晰标题、数量和操作文案，切换后仍能看出自己是在花钱还是取用库存。出售是独立操作，明确写出预计退款；不把「收起来」做成默认卖出。

收纳和再摆放免费，物品身份、风格、升级、原始实付成本与数量完整保留。移动和旋转也不触发重新购买；同一件物品不能同时在店里和仓库各有一份。营业中正在使用的炉灶或餐位先安全停用、等订单完成，不能让收纳吞掉食物或顾客。

#### 试玩与验收

首包直接使用现有家具完成购买一件、放下、收纳、再摆放和单独出售的全流程。问用户：「你现在知道哪些是新的商品，哪些已经属于你吗？收起来之后还担心会损失钱或升级吗？」如果两处仍混淆，先修操作词、价格呈现和物品归属，不加更多分类。

验证鼠标、键盘和触屏查看详情；校验余额不足、重复购买、撤销、收纳中断与保存重开。历史物品转售继续按保留的实付基础计算，不能因为今天改了价格而改变旧资产价值。这一版只交付可靠目录和资产操作；新地砖几何与配色集中到下一版。

### 十三 0.1.18 模块地板与更饱满的原有风格

#### 玩家体验和本版规则

让玩家赚来的钱真正变成「我的店」。沿用现有橡木、乡村、复古、精致桌椅和植物等物件，把其中能搭配的内容组织成两至三组原创风格示例。示例是灵感和购物预览，不要求照抄，也不把最贵风格写成最强等级。

提供组合预览和单件替代：玩家可以看见一种窗边角落大致需要哪些东西、总价多少、哪些已拥有，再自由换材质和摆法。至少包含一组低预算方案和一组跨数次营业的心愿方案。研究得到的招牌展示物可以与普通家具同样摆放。

地板不能只是一张平铺纹理换颜色。加入两组可组合的原创地砖家族：安静的中心块、连续装饰边、专门绘制的外转角；内转角和连接块按实际组合需求再补，属于 Little Leaf 的设计提案。每块清楚标识类型、朝向和可旋转方向，先支持玩家手动选择与旋转，不假设自动识别边框已经存在。让玩家用同一家族拼出完整的铺地、窗边区域或入口边框，而不是从零猜哪些图案能够接上。

参考中已看见 Restaurant City 素雅中心与花边、转角组成的完整地面；官方资料也能确认部分道路与方向性地砖以单块提供。但截图不能证明所有吸附、自动拼接或旋转交互。本版只借鉴组合后的视觉组织，使用 Little Leaf 自己的图案、配色和素材。

沿用0.1.17已经验证的免费移动、收纳、再摆放与撤销，不在这一版重新设计资产操作。命名的多套全屋蓝图留到 0.2.13，安排在后续桌椅拆分之后，避免这一版同时承担整个布局快照系统。

颜色只做小幅校准：让木材、植物、食物和重点家具稍微更饱满，减少发白感，保留原有柔和、温暖的餐厅方向。通过同一镜头的前后对照确认，而不是整幅画统一加高饱和或转成霓虹风格。先校准少量代表性材质，再按同一规则扩到其他资产。

对照同时检查日间背景、角色与物件的区分、文字可读性和未来夜景兼容；不因为某个单独物件更鲜艳就让它抢走所有注意力。用户应能说「精神了一点，还是我们的店」，若像彻底换皮则退回幅度重做。

#### 取舍与经济

装修主要提供表达和收藏价值。墙面、地面和小件让空间有限的玩家仍有表达入口；不设置用大量植物刷分的强制美观评分。原有高价桌椅保持审美支出定位，不用隐形收入加成逼迫玩家购买。

玩家可以先把店做漂亮，也可以先扩产，二者都能继续成长。试看装修支出后剩余的钱能否支持基本营业，必要时提供余额与工资提醒，但不弹出「你不该买装饰」式训斥。

#### 验收与给用户试什么

功能验收：组合预览不暗中购买；确认金额等于实际扣款；库存和现场物品不重复；撤销顺序与退款正确；重新读取存档后位置、旋转、风格和原始成本保留。地砖至少验证 3×3、4×4 和 L 形组合，检查四个朝向的边线、外角和需要时的内角是否连续，不能有接缝、错向或重复收费；在实际正常和最大游戏缩放、默认机位及窄窗口中仍看得清。宽屏和小窗口都能完整浏览与放置。

试玩假设：让用户只看已有物品和两个风格示例，自由布置一个愿意保存的角落。问：「哪一处最像你自己的店？还有哪件东西是你愿意继续赚金币来买的？」同时看两位玩家会不会自然摆出不同样子，不把区别数量当硬性美术指标。

不通过时：如果东西只是多但不好搭配，先修尺寸、色调、视觉层次和组合；如果玩家不敢试，优先改善撤销与预览；如果装修永远只能挤在无用角落，检查基础房间比例和扩地价格。

#### 依赖和存档

依赖稳定布局与奖励物品唯一身份。收纳时保存物品种类、风格、升级级别和历史付费基础；旧物不因新增风格组而消失。旧地板的位置、风格、所有权和历史付费保留，兼容映射到原有外观或对应中心块；不得因加入边角系统要求旧面积重新付钱。同款已购地面的图案朝向调整不重复按面积收费。教程教一次预览、放置和撤销，后续不重复占满屏幕。

### 十四 0.1.19 为具体用途扩地

#### 玩家体验和本版规则

现有扩地已经能买土地；这版要回答「为什么要买这一块」。保留 3×3 地块、邻接规则和已拥有范围，先优化第一次相邻扩地的可达性和预览。点一块地时展示面积、实际位置、价格和可连接方向，并允许临时预览桌区、窗边区或招牌展示区。

不把地皮、地板和家具混成一笔不透明价格。土地购买页明确说明空地不等于已装修区域，并展示一个可选的简易布置预算。玩家可以只买地，之后慢慢布置。

第一块试验价格 4000 至 6000，后续沿用空间圈层体系再按真实收入校准，不承诺简单线性翻倍。若需要成长提示，餐厅等级可以提示推荐时机或赠送首扩装饰，不再给已可购买土地叠一个必须刷满的经验锁。

#### 取舍与经济

玩家可以把钱用在已有房间的装修、额外员工和厨房，或攒第一块土地。买下扩地不自动增加客流，更不能假设面积扩大就立刻增收。新增座位需要厨房和服务能承受，新增员工带来工资。

停车场保留为可选外观及来客形式内容；只有后续明确设计并测试其需求作用，才把它宣传为经营投资。本版不增加二楼、庭院、多分店或新土地货币。

#### 验收与给用户试什么

功能验收：相邻和分区规则与预览一致；余额不足不部分购买；地板另计；已购地块重载后不收回；路径、墙门和镜头范围适配扩地；旧档更大范围不能被小版本新限制压缩。

试玩假设：用户在第一小时附近有一次可达的扩张机会，具体时间由实测决定。买之前问：「你想用这块地做什么？」买之后观察是否真的重排或新增一个用途明确的区域。扩地应该改变房间，不只改变面积数字。

不通过时：如果攒钱期间只剩等待，先增强小型食材和装修目标，或下调第一块成本；如果扩后只机械复制桌椅，改善空间预览、菜单负荷与可展示成果；如果扩张使工资压力失控，调整招工建议和恢复路径。

#### 依赖和存档

依赖投资、装修和布局反馈。旧土地坐标、所有权、已支付成本原样迁移，新定价不追溯退补差价。对未扩、仅前方、仅右方、角落解锁和全扩张存档分别测试。

### 十五 0.1.20 永久收藏目标与再次回来

#### 玩家体验和本版规则

让菜单、装修与空间形成一件玩家愿意完成的作品。先做两个永久小项目，玩家任选其一固定，不要求同时做完。例如「花园午餐」要求掌握三道相关菜并把其中一道研究到二级，奖励可摆放的香草展示架；「我的招牌角落」要求获得一份招牌成果并完成一个自选布置，奖励外观变体或招牌牌面。

项目条件必须基于可验证的已有动作。自由布置不能被系统武断评审漂亮与否；可以由玩家确认完成展示，再核验是否拥有和放置目标物，而非套用隐藏美观分。

奖励在开始前完整可见，整个项目无现实时间截止。用户关闭游戏后，进度不衰减、食物不坏、员工不掉能量。下次打开只给一张简短回顾：上次目标、已完成部分、下一步可做什么，随后回到餐厅。

#### 取舍与范围

偏爱食物的玩家可以广泛掌握菜品，偏爱装修的玩家可以围绕一份招牌成果造景。两条路径共享金币和研发样本，但都不要求大量陌生系统。收藏奖励强调可见成果，不再用高倍率收益让所有人被迫完成同一套。

本版没有每日重置、签到断档、离线工资、限时顾客或现实时间种植。离线收益也暂不加入，因为它会改变收入节奏，且不能替代回来后有事情想做。

#### 验收与给用户试什么

功能验收：项目条件在菜单、装修和存档中一致；重复领取不增殖；存放奖励不清除完成状态；跨版本重载不倒退；离开一天或改动系统时间不制造工资或免费奖励。

试玩假设：第一次结束前，让用户固定一个自己想继续的目标。下一次回来，观察他是否不靠解释就知道先做什么。问：「你还想完成上次那个目标吗？如果不想，现在想改成什么？」更换目标无需惩罚。

不通过时：如果用户只为清任务而营业，减弱任务感，增强完成后的店面变化；如果回顾面板比游戏更抢眼，缩短为一行目标；如果两个项目实际要求完全一样，重新区分样本投入和展示成果。

#### 依赖和存档

依赖菜品熟练度、奖励物件和装修存储。用稳定项目标识与一次性领奖记录迁移；修改项目条件时保留已完成资格，不回收奖励。目标说明应清晰版本化，防止旧存档卡在已不存在的条件上。

### 十六 0.1.21 第一小时与回访调优

#### 本版工作方式

这版原则上停止加新系统，用已实现的机制完成连续试玩。固定基础配置，分别跑效率优先、装修优先、广泛菜单、专精招牌，以及低余额误操作五类档。比较真实净收益、可达目标、选择频率、停顿原因和恢复能力。

把首次服务、首次自行投资、新菜、招牌研究、首次扩地和收藏成果放在一条实际时间线上。它们不必严格按顺序出现，但不应全挤在开场，也不应中间出现长时间没有可做选择的空档。真人节奏只以正常速度测量，同时记录墙钟与游戏时间；如自动化测试内部加速，不把测试时间当作玩家实际用时。

#### 需要回答的平衡问题

- 基础营业扣完工资是否为正，且无需不断点击补给？

- 招更多员工增加的能力，是否值得其雇佣费和工资？多余员工能否正确休息？

- 菜品经验收益有没有让一种菜单压倒全部其他菜单？

- 研发样本有没有长期无用积压，或唯一目标被一份稀缺样本堵住？

- 装修优先的人能否继续经营，扩地优先的人能否仍有自己的店面？

- 完成第一道最高级菜之后，是否还有看得见、想去完成的目标？

#### 验收和不通过时的动作

功能验收包括整条新档流程、所有旧档迁移、重复领取防护、欠薪恢复、离线不处罚以及关键窗口尺寸。测试全通过只能说明可靠，不能替代真人觉得好玩。

建议至少观察 5 名首次玩家，每人 30 至 60 分钟，再请愿意继续的人做一次回访。这个小样本用于发现问题，不用来发布「留存达到某百分比」。用户本人每个开发版的实际感受优先进入问题列表，但也要区分个人审美和所有新手都会遇到的障碍。

试玩假设：多数观察者能在没有下一步命令的情况下选择一个可达目标，并解释一次取舍。若失败，按原因回到对应版本修正：不懂目标回 0.1.12；新菜没有期待回 0.1.14；升级无感回 0.1.15；房间无差异回 0.1.18；中期空白回 0.1.19 或 0.1.20。不要用新货币或每日任务盖住旧问题。

#### 依赖和存档

只调整已验证字段和内容，必要时明确生成一个独立平衡测试档。禁止用用户正在经营的档反复清零试价格。最终保存本轮数值表和测试结果，区分候选参数、实测参数和已采用参数。

### 十七 0.2.0 核心循环成立

#### 进入这个版本的条件

0.2.0 是验收里程碑。玩家可以从一间小店开始，理解经营、选自己的投资、开发新菜、培养拿手菜、把成果摆进店里、为具体用途扩地，并在下一次打开时继续自己的目标。每个关键进展都能解释由什么行为获得，不依赖开发者口头讲规则。

不要求所有人都喜欢同一条路线，也不要求无限内容。前一小时和后续几次短时游玩需要有连贯的进展，并在现有内容接近耗尽时清楚告诉玩家目前可以追求什么。

#### 三类独立验收

功能通过：没有已知的主线死档；菜品与订单一致；金币、经验、样本、收藏领奖和购买都是一次性事务；正常和异常退出可恢复；已有资产和布局无损迁移。

体验通过：首次玩家能说清收入、工资、下一个目标和它的获得方式；至少存在两种合理投资或布局路线；首次研究和扩张在世界中可看出变化；失败能理解和补救，回访无需重看全部教程。

乐趣证据：在观察中出现真实的自主目标与取舍，有玩家在可以结束时仍想完成一个具体改变；离开时能说出下一件想做的事。记录反例和厌烦点，不把「都完成教程」或「运行没报错」写成好玩。

#### 可交付范围和发布边界

交付完整开发试玩包、版本说明、迁移说明、已知问题和本轮平衡表。正式发布仍需单独确认，不能因为版本号变成 0.2.0 就自动发到公开平台。公开前还要核对实际发行目标的技术与平台要求。当前仍在选择临时免费好友试玩托管和托管式账号存档方案，尚未确定新平台；存档需要支持 iPhone 与 iPad 跨设备继续。Newgrounds 因其 AI 生成游戏政策不适合本项目而排除，CrazyGames 仍保留为发行候选。Firebase Spark 与其他方案仍在调研，账号、云存档和访问方式均待验证。平台技术准备单独推进，不作为核心玩法的前置门槛，也不等于已获准公开发布。

若乐趣证据不足，保留开发版并继续修最短缺的一环。不要为了编号按时跳到新系统，也不承诺没有来源的完成日期。

### 十八 玩家三个阶段的目标

#### 前十分钟

先看懂一次真实服务和收入，再自行选择一笔投资，并在店中看见结果。起步菜无锁，少量装修可负担。教程允许跳过和回看，以真实操作推进；不在食材尚未上线时教食材，也不要求先浏览一整本说明。

观察问题是「他想做什么」而非「他点对了多少次」。当前一次新档验收曾记录首单结算约 142 秒；另有约 97 秒的改善候选仍待完整验证。这些单次结果不能直接推算长期平均收入，也不能作为所有设备和布局的保证。首次回报偏晚值得试，但先优化到客、开门、摆设与教学衔接，保留当前起步 45 秒烹饪动作；最终同时记录实际时间和游戏时间，再决定是否需要另提时长调整。

#### 第二次回来

保留店面、菜单、样本、工资债务和固定目标的准确状态。不会因现实中离开而新增债务或损坏。玩家可以接着差一份样本的新菜，也可以换到装修目标。回来后应很快找到一个有意义的动作，而不是先领取十个弹窗。

#### 中期几次游玩

至少出现一次「先拓宽菜单还是升级招牌」「先招人还是改善摆法」「先装好现在的店还是扩出一块新区域」的真实选择。项目奖励成为店面的一部分。成长应逐步引入新问题，不只把下一次价格变得更贵。

### 十九 测试和迁移的共同底线

#### 每版最小测试组合

规则测试检查收入、工资、经验、食材、升级、采购、退款和领奖；流程测试从新档开门到完成本版目标；存档测试覆盖保存前后、退出重进和迁移；真实界面测试检查实际可见反馈、输入、尺寸与路径；真人试玩检查理解、选择、期待和厌烦。五类各司其职，不能互相替代。

每个新系统至少安排一次「发生到一半就保存重开」：结账到一半、菜单改动时、样本刚领取、研究刚确认、家具收纳中、地块付款后和奖励刚领取。重试不能多给、漏给或重复扣除。

#### 按画面需要选择制作工具

适合用图形软件制作的物件、图案和材质，优先使用合适的图形工具，不要求全部由代码绘制。代码负责实际交互、状态和复用规则；美术制作按可编辑性、质量与游戏内效果选择方式。每项新资产保留可编辑源文件、导出图和尺寸及锚点说明，使用原创或已获授权的素材。

目前已核验 Inkscape 图形界面绘制、保存可编辑 SVG 并导出 PNG 的基础流程。这只证明制作流程可用，不代表样例已经达到游戏美术质量。正式资产仍需放进 Little Leaf，以相同场景对照比例、材质、颜色、接缝和遮挡后再决定采用。

#### 每次视觉变化的真实对照

每次美术或动画变更，都要随开发版提供实际运行得到的前后对照，保持相同机位、缩放和场景状态，标明改了哪里。不得用概念图、重绘图或不相同的镜头充当前后结果。画面至少在正常游戏缩放与游戏内最大缩放各检查一次，确认比例、线条、接缝、遮挡和状态仍清楚。

动画可使用短而真实的运行录屏，对比同一个烹饪、取餐或清洁动作，辅以关键帧截图。它是开发验收证据，不恢复已取消的宣传视频制作。颜色对照只追求稍更饱满，不借对比改变整体风格；性能与动态舒适度也要随同记录。

#### 旧档保护

为存档添加明确版本号和逐版迁移。先在复制出的测试档中迁移并校验，再替换有效存档；保留可恢复的前一份，不把迁移失败的半成品覆盖原档。新版本可能不适合直接被旧程序读取，应保留旧版可用备份并明确回退方式。

至少维护这些兼容样本：最小新档；有欠薪的档；持盘和等餐中的档；改过墙门且有地面垃圾的档；大量旧家具与不同原购买成本的档；部分和全部扩地的档。后续每加入菜品、食材、熟练度或收藏，再加入对应中间态样本。

迁移不得清零金币、倒扣旧购买、重新锁住旧资产或猜造历史菜品贡献。新字段缺失时安全补默认值；无法辨认的内容应保留并给出恢复提示，而不是静默删除。奖励与购买使用唯一事务标识，避免换版本后重复送礼。

#### 试玩交付节奏

每版提供一个能复现目标的干净开发档和一个从上一版迁移的档，明确哪一个是演示档。用户自己的进度始终单独保留。随包只给三件事：这次新增的可玩点、建议试的一个场景、需要回答的一至三个问题。等用户实际试过后，再决定是否拓展，而非把所有版本一次做完才见面。

### 二十 0.2.1 到 0.3.0 按依赖逐步丰富餐厅

后续不再按一张功能愿望清单直接堆内容。先用一个可玩的物件把占地、旋转、通路和保存做实，再往同一套基础上加入桌椅关系、模块组合、生活设施、种菜和氛围。每版先确认范围、交付一个样例给用户玩，再决定下一步；版本数量可以超过九个，不为了凑整提前合并工程。

0.1.10 保持当前范围。0.1.11 至 0.2.0 先简化基础并补经营核心，并逐渐明确放置、图案、材质和提示规范。下表是依赖顺序提案，具体数值和范围仍由逐版试玩决定。小水景等表现样例可以在成本不合适时暂缓，不让它阻挡核心设施和经营继续推进。

| 版本 | 这一版交给玩家玩的东西 | 必须先具备 |
| --- | --- | --- |
| 0.2.1 | 使用一台有辨识度的多格饮品机 | 占地 旋转 工作面 通路 高度遮挡与保存一致 |
| 0.2.2 | 桌椅独立购买 混搭并正确服务 | 稳定物件身份与桌席关联 |
| 0.2.3 | 在展示台和柜顶摆小物并安全收放 | 父子资产 承托区 高度遮挡与食品槽隔离 |
| 0.2.4 | 直段转角沙发 低隔断和围栏组成新区域 | 模块端点规则与可用餐位模型 |
| 0.2.5 | 主图壁纸与单段补片拼成完整墙面 | 墙面身份 朝向 接缝与门窗裁切 |
| 0.2.6 | 看得见门扇开启并正常穿过入口 | 门洞通路 阈值与门叶安全状态 |
| 0.2.7 | 顾客实际使用厕所 洗手并由员工清洁 | 多格设施 占用预约 隐私与任务互斥 |
| 0.2.8 | 一套形态与工序不同的专用厨房设备 | 多格工位 菜品与实际服务流程 |
| 0.2.9 | 播种 成长 采收并用于食材研究 | 食材账本 菜畦占地与确定来源 |
| 0.2.10 | 用奖杯和模块展架组成成就陈列区 | 已有唯一奖励资产与收藏目标 |
| 0.2.11 | 街机暂缓 | 不依赖候位，不改变入座顺序 |
| 0.2.12 | 一个小型动态水景 可按成本暂缓 | 多格放置 原创材质与效果性能 |
| 0.2.13 | 保存并切换两套自己的餐厅布局 | 资产关系 设施状态与安全停业稳定 |
| 0.2.14 | 完整街道 门前空间与真实进出路线 | 室内外尺度 材质与行人车辆通路 |
| 0.2.15 | 冷色夜景与暖色室内局部灯光 | 统一材质 窗光遮挡与性能基线 |
| 0.3.0 | 家具 设施 菜园与氛围组成完整餐厅 | 跨系统组合试玩与无损旧档迁移 |

#### 0.2.1 有辨识度的多格饮品机

首个多格样例改为一台双格饮品机，沿用已有饮品服务，不再把已取消的独立出餐台作为必需示范。玩家可横放或竖放，看到服务员从明确接杯位置完成真实取饮；它不是只把旧图拉宽，也不增加另一条强制主菜中转链。

设备有自己可辨识的主体、接杯位置和工作状态，造型与当前餐厅比例和材质统一。具体壶体、出液口和托盘外观由原创设计确定，不能把尚未核验的参考图细节写成现成资产。饮品准备、待取、空闲与受阻状态都与实际任务对应，不因外观更大就宣称产能翻倍。

共同数据同时描述资产身份、逻辑占地、朝向、工作面、可通行边、高度遮挡、历史付费和任务引用。旋转后占地和接杯位置一起变化，预览显示真正占用的格子。图像高处可遮挡，但不能让玩家误判哪一格能走。已有可复用能力保留，不做纯技术重写。

一次购买获得一件物品，移动旋转不重收费。旧饮品台保留使用权与原功能，不强迫玩家换购。校验四个朝向、墙边门边、扩地边界、收纳、任务中断和重载；不得丢杯、重复交付或产生两个相同预约。

给用户试着用两个方向摆出不同服务区，观察完整取饮流程，问「你看得出机器做什么、员工从哪里用吗？」如果漂亮但作用难辨，先修状态与工作面。稳定后，后续大设备、菜畦、水景复用这套多格基础。

#### 0.2.2 桌子与椅子独立摆放

玩家体验：从选择整套桌椅，变成自由搭配桌面、椅子款式和位置。可以摆出窗边单人座或不同颜色的椅子，不必为了换一把椅子重买一整套。先实现独立选择与正确服务，不能把两张独立图片当成系统已经拆分。

具体规则：桌子和椅子分别拥有购买、移动、旋转、风格和收纳操作。椅子放在桌子的有效邻接位置且朝向合适，才能关联为餐位；预览明确显示关联哪张桌、顾客如何走到座位、服务员从哪里送餐。离桌的椅子可作为摆设保存，但不能被计算成可接待餐位。移动桌子时先预览关联变化，不能悄悄带走旁边未选中的物件。

首个可玩范围保留现有一桌一位的可靠服务能力，先让款式与位置独立。如果要支持一桌两椅或更多座位，必须同时具备每位顾客独立的预约、订单、盘子、饮品、清理和结算；在这些流程通过前，不以摆上更多椅子直接增加容量。多席能力可以作为同版的后续小步或下一补丁，不能用美术占位冒充完成。

取舍与经济：同样面积中，椅子的方向、服务通路和餐桌占地会影响布局；风格价格仍主要体现外观，不把贵椅子变成隐藏收入升级。新商品分别标价，整套采购只是一种可选便捷操作，扣款总额应清楚。拆分本身不收费用，不借此让玩家再买一次原本拥有的东西。

旧档迁移：每个旧桌椅组合拆成稳定的桌子标识和椅子标识，保留原位置、朝向、风格及可服务关系。原组合的历史实付成本按明确且固定的分配规则落到两件资产上，两者总和必须等于旧实付成本；退售二者的总价值不得凭拆分提高。初始免费组合仍为零成本。已经坐下的顾客和在途订单继续关联同一餐位，不清客、不重新收费。迁移后可以检查原组合来源，方便恢复和追溯。

功能验收：独立买入、旋转、混搭、收纳和再放置均可用；一把椅子不能同时属于两张桌；失去关联的椅子不再接新客，已接服务安全完成；在旧套装、混搭布局和在途订单中保存重开，资产数量、购买成本和结算保持一致。若测试多席，还须同时完成两位顾客的不同菜、不同离座时间和各自清理，无串单或重复收入。

给用户试：用同一张桌分别搭两种椅子，移动或旋转其中一件，再营业观察顾客和服务员。问：「现在能摆出以前摆不出的样子吗？你知道哪些椅子是真正能坐的吗？」通过标准是表达空间确实增加，关联提示可理解，服务仍可靠；失败时先简化吸附、关联和预览，不继续堆椅子款式。

依赖与范围：这一版依赖 0.2.1 的稳定物件身份和旋转占地，先于模块沙发与多套保存布局系统。菜单、工资和菜品成长不因拆分重算；不顺带引入多人聚餐、拼桌社交或团体订单。

#### 0.2.3 柜顶与独立展示台

先在一只柜子上摆一座奖杯，验证存档和移动。再试独立展示台与纪念牌。

承托物提供明确的可摆区域、高度和允许尺寸；小物保存父物件身份及局部位置。移动或旋转展柜时，小物随它做同样变换，遮挡顺序与实际高度一致。过大或不受支持的摆件在预览时说明原因，不允许看似摆上去却悬空。

所有餐桌保持素净。没有固定摆件、可选装饰槽或边角展示位。只有实际用餐时的食物、饮品与餐具可以上桌。柜顶与展示台也不允许任意堆叠。

收纳父物件时，明确显示会一并收纳哪些附着摆物，保留各自独立资产和原成本；再摆放恢复关系。也允许先把小物单独取下。出售展柜不能静默出售其上的物品，先收回子物件或逐项确认。父子关系不得形成循环，复制布局不能复制资产。

试放奖杯、旋转展柜、收纳再取出，检查高度、遮挡、点选和重载。尝试将奖杯拖到餐桌，预览应拒绝且不扣款。完整送餐和收桌一次，确认桌面回到空置状态。

#### 0.2.4 模块沙发与低隔断围栏

本版交付一组直段、转角、端头清晰的原创模块，包含可保持视线的低隔断。低隔断的高度和遮挡不同于整面墙，但是否阻挡行走必须明示。先做一个转角沙发样例和一段带转角、端柱的围栏，用来布置一个新区域。模块保存自己的身份与位置，同时记录连接关系；改变一段时只更新相邻衔接，不重建或重买整组。

沙发与围栏的用途要分开。首轮沙发至少包含一个真正能与餐桌关联的服务座位，沿用 0.2.2 的预约、订单、送餐、结账和清理；转角段可先是非坐席的连接件，界面清楚标识。只有新增座位通过完整服务验收，才增加接待容量。参考图中的沙发是否全部可坐并无证据，不能拿截图代替我们的功能定义。

围栏先是空间分隔与装饰模块，不提供座位或收益。端头、内外转角和柱帽要接得自然，并有明确开口供人通行；它是实体阻挡还是可跨越装饰必须统一说明，不允许画面像围栏、寻路却任意穿过。暂不加入复杂自动生成围栏工具，先让手动组合可靠。

取舍是区域感、座位方向与空间占用之间的平衡。模块分别按件付费，旋转与重接不收费；组合价需等于明示的组成价格。旧套装不被替换，玩家可以渐进采用新模块。

给用户试：用直段与转角围出一个小角落，再把其中的沙发席接到桌子上营业。检查所有支持的端点组合、旋转、拆段、收纳、重载与通行。用户应能分辨哪些能坐、哪些只连接、入口在哪里；如果组合只增加摆放负担，减少件型并改善吸附预览，先不扩曲线种类。

#### 0.2.5 主图壁纸与单段补片

先建立墙面段的稳定身份、面向、连续顺序和门窗开口，再做一套原创壁纸样例：一幅跨三段墙的主图，加可以单段重复的同风格补片、两端收口与必要转角。三段只是首轮样例，不是对参考图片实际规格的断言。

玩家可以把主图放在连续墙面，再用补片延伸剩余部分。预览明确标出主图的起点、方向和占用墙段，不能只是把同一张图重复三次。第一版主图先用于直墙，转角用专门的衔接或补片过渡，避免把画面硬拉伸到另一个面。

门窗是墙面的开口裁切，不应把整个主图的对齐顺序挤乱。移走窗口后恢复原墙面内容；换向、拆墙和重接时有明确预览，不能悄悄删除整幅画。墙纸、墙体与门窗的资产身份分开保存，来源和已付成本可追溯。

经济上按清楚展示的主图组合与补片数量计价；旧墙、旧墙纸仍保留，不因数据升级要求重买。纯粹调整已拥有图案的起点、顺序和朝向不重复收费。先完成一个可搭配的风格，不一口气扩出大批只换颜色的壁纸。

给用户试：把主图铺在一面墙，用两块单片补齐，再加一扇窗检查画面。验收包括三段主图、补片延伸、旋转、端角、门窗裁切、撤销与重载。问「你是否能把这幅画摆完整，剩下的墙也自然？」若接缝或裁切破坏主图，先修表面规则，不加更复杂的画。

#### 0.2.6 真正开合的门与入口

沿用已经存在的门洞与顾客通行，不把门洞重新实现一遍。首包新增一扇原创门：门框、门槛、门叶、材质、把手、厚度与阴影明确，并有空闲关闭、准备通行、打开和安全关闭的表现。

角色到达门前后，门应先打开到可以通过，再让角色越过门槛；只要有人仍在门口通行，就不能把门叶关到人身上。连续进出共用一个门的通行状态，避免每人都触发互相覆盖的动画。不允许角色看起来穿过一扇完全关闭的实心门。

门叶旋转或滑动需要的视觉空间应在摆放时可预览。逻辑上能走与视觉上打开必须一致，既不因美术门叶卡住原本有效的通路，也不能为了动画好看改变顾客结账、餐位预留或离店身份。首轮不加钥匙、门锁权限和开门费用。

旧门直接保留使用权与开口位置，可沿用原样或获得兼容的新表现，不额外收费。保存时如果有人在通行，重载必须恢复安全打开状态或将动画同步到有效阶段，不能保存成一堵关闭的门。

给用户试：观察一人进入、两人连续进出和门边摆设后的通行，再保存重开。核对把手、门框深度、门叶遮挡与角色先后顺序。若只是换了贴图而仍穿门，不通过；先修门洞与动画同步，再增加更多门的风格。这一步为后续厕所的门与隐私提供稳定基础。

#### 0.2.7 可以实际使用的厕所

玩家体验：餐厅增加一块有真实用途的空间，玩家需要决定放在哪里、如何兼顾客人动线与清洁。这不是只有外观的摆件，也不靠周期性扣钱逼迫玩家点击。

首包规则：先做一个可组合布置的小型卫生间，包含有遮挡的厕位、可开闭的门、洗手设施及可达入口。首轮可用一块现有 3×3 扩地做空间原型，最终占地以真实角色尺寸与通行验收为准。隐私表现使用门的占用标识和墙体遮挡，不展示私密行为。门不能把使用者或清洁工锁在房内。

顾客流程：首轮把如厕安排在完成结算之后、离店之前，先释放餐位。产生需求的顾客展示简短意向，预约一个可用厕位，走入、使用、洗手后正常离店。每个厕位同时仅一人占用；顾客和清洁工的预约互斥。没有可用厕位时可在明确的候位位置短暂等待，或正常离开并留下可读反馈，不能重新计一次用餐、倒扣已经结算的钱或占着原餐桌不放。

清洁规则：脏污随实际使用累积，不随关闭游戏或现实时间自动恶化。可先试每 2 至 4 次使用产生一次清洁任务，作为待验证参数。已有清洁工在无顾客使用时进入清理，再恢复可用；任务需与清桌、扫地协调，不能让厕所一直抢占全部清洁能力。首轮只做基础清洁与占用状态，不添加疾病、耗材补货、故障抽奖和每次使用收费。

首次开放：在玩家已经理解基础服务、开始规划更多空间时展示目录，建议与首次扩地的预览同时介绍。基础厕所不设另一个高等级硬门槛；价格和装修配套必须落在一次正常经营投资能达到的范围内，按实测净收益决定。第一间未建成之前不产生持续罚款或强制流失；升级旧档也不立即给未配置厕所的餐厅施加新惩罚。玩家看过规则、拥有可用设施后，再观察它对顾客服务和清洁安排的影响。

取舍与经济：厕所占用的面积原本可以摆餐位或装饰，清洁任务会占用已有员工时间。第一轮成本只有设施和必要装修的买入，以及既有清洁工工资，不另加自动租金或神秘维护账单。其回报首先是可见的完整服务和新的空间规划；若以后增加满意度效果，要用清晰且有上限的规则另行验证，不先许诺固定利润倍数。

功能验收：顾客可从餐区走到入口并安全离开；多人争用不重复预约；使用中禁止删除关键设施，或先安全停用等待结束；堵路、断门、收纳、存档重载与停业均有恢复路径；清洁不进入有人使用的厕位；如厕前后收入和已释放餐位不重复计数。

给用户试：先规划厕所位置，开店观察至少一次完整使用与清洁，再把入口换到另一边比较动线。问：「你看得懂谁在等、谁在用、什么时候需要清洁吗？这个空间安排有意思，还是只添麻烦？」通过标准是存在可理解的布局选择、完整可见的使用流程，并且不会被维护打断主要经营。失败时先降低需求频率、清洁负担或候位复杂度，而不是添加付费跳过。

存档与依赖：保存设施身份、门状态、占用预约和清洁任务，重载时校验预约者仍存在；无效预约安全释放，真实使用者恢复到合法位置。依赖已稳定的通路、室内遮挡、任务调度、0.2.1 的多格设施、0.2.2 的独立物件，以及 0.2.5 至 0.2.6 的墙面开口与门扇状态。后续 0.2.13 的布局快照必须同时记录厕所与桌椅关联，不能只复制外观坐标。

#### 0.2.8 有独特工序的专用厨房设备

进入条件：0.2.1 的多格工作面稳定，0.2.0 的菜单差异、收入与食材节奏已被验证，玩家确实想要更多食物选择。候选交付是一组约三道新菜和一个现有流程可承接的专用设备或工序，优先选择能改变空间或服务节奏的内容。新厨具说明能做哪些菜。

用工序、轮廓和对应菜品说明厨具用途。用锅盖和炉面表现炖煮，用炉门和烤盘表现烘焙。各自标清工作面、取餐面与待取状态。同类外观变化不改菜品权限。先按[对应表](#recipe-path)选一个候选类别和一道菜做完整试玩。

试玩重点是玩家是否为了新菜单主动改摆法或投资顺序。若只是收藏数字增加，则先调整菜的用途，不继续堆菜。设备买入、工资和食材来源沿用原经济，不加新通用货币；旧菜依然有用途。

功能与存档验收：实际备料、烹饪、待取、空闲及阻塞状态与动画对应；大设备各朝向的占地和工作面正确；旧炉灶、旧菜和已接订单不失效。新设备如果需要新的雇员安排，先明确工资与产能关系。让用户亲自换一套设备、选一种菜并观察完整流程；若只能看出更漂亮而看不出用途不同，先修正交互与工序，不继续扩设备数量。

#### 0.2.9 自己种菜并用于厨房成长

[第一块田的位置与试种步骤](#first-garden)

进入条件：研发食材已有明确用途和确定的单人来源，0.2.1 的菜畦占地及 0.2.4 的边界模块可以复用，玩家知道自己正在为哪道菜收集。种菜是用户明确提出的后续玩法，要交付能操作的循环，不能只加几块好看的菜畦。

首个可玩包只做两块可放置菜畦和两种已有食材作物，例如番茄与胡萝卜。玩家选择种植 → 看见幼苗和成长阶段 → 成熟时自己采收 → 收成进入已有研发食材库存 → 用于掌握食材或研究招牌菜。先沿用既有库存和菜品规则，不引入新的万能园艺币；日常出菜仍不逐盘消耗研发样本。

选择在于两块有限菜畦种什么，以及优先服务哪道菜的目标。首轮可试一种较快、单次收成少的作物与一种较慢、收成多的作物；具体分钟和产出数都要按已校准的样本获得速度制定，不能凭空把种菜设成远胜营业的唯一路线。地块上的苗、成熟植株和空床必须看得出差别，边框、园路和工具保持 Little Leaf 原创风格。

经济和休息规则：种植可消耗少量金币购买种子，或使用确定获得的种子包，两种入口先择一；采收不额外收费。第一轮不允许把收成卖成高额金币，不产生播种与交换套利。成长无需保持游戏或标签页打开，也不要求不断浇水。保存种植时间、阶段与进度，下次打开按经过时间最多推进至本轮成熟，不自动跨多轮播种采收。成熟不会枯死，离开不产生额外成本。时钟回退不倒扣进度，异常跳时按保守上限处理，每株仍只能采收一次；短时主动游玩原型只可临时验证，不能成为要求挂机的最终规则。

给用户试：固定一道还缺食材的菜，为它选一块菜畦，完成至少一次播种到采收，再实际点一次研究。问：「你为什么选这两种菜？收成是否正好帮到你的餐厅？等待时还有别的事情想做吗？」通过标准是用户理解整条用途，种植选择改变获得食材的计划，且普通营业仍是可行替代。若只是收菜计时器，就缩短首轮成长、强化目标联动或暂时减少作物，不堆更多等待条。

功能和存档验收：种子扣除、成长状态、采收和入库分别可重载；正常离线返回、时钟前后跳变和重复打开均不多轮产出或损失进度；同一株只结算一次；移动菜畦不重置成熟或重复产出；未成熟作物收纳前明确说明处理方式，不静默销毁。已拥有的餐厅区域和土地不被菜园自动占用。后续再根据玩家需求增加作物、菜畦或种植方式。

#### 0.2.10 更丰富的成就陈列区

0.1.15 的招牌菜展示和 0.1.20 的唯一收藏奖励已经存在于这条路线中；本版复用它们的资产与领奖记录，不重新实现或重新发一遍奖杯。新增价值是复用0.2.3的展柜承托关系，把已有成果摆成一块有层次的成就空间。

首包做一组原创展示台与一件更精细的里程碑奖杯，沿用已有父子资产和承托槽位。已有菜品成果可以放上台面、靠墙陈列或与普通摆件混搭；每个展示点有明确容纳范围和高度，不能让奖杯悬空或穿过墙体。先支持少量明确插槽，不顺带建设任意物理堆叠系统。

奖杯来自已看得见条件的永久目标；展台可以用金币购买。摆放、收回和换台不重领、不增加收益倍率，玩家也可以继续使用旧展示方式。若同一奖杯在两套布局出现，仍然只是同一份资产的不同摆法。

给用户试：选择自己的一份招牌成果，配展台和一个摆件组成陈列区。问「这块地方看起来是否代表你做成过什么？」验收覆盖高低遮挡、拿放、库存、保存与一次性奖励；若只有体积变大而没有纪念意义，先加强成果标识与展示层次，不新增昂贵奖杯刷金币任务。

#### 0.2.11 原创街机（暂缓）

[取消候位](#arrival-policy)后，原有街机使用场景失效。撤销叫号入座、排队身份和额外 30 游戏秒耐心试验。没有独立获批的使用场景时整项跳过，不阻挡后续版本。

保留一台上大下窄、斜屏、单摇杆、双按钮的原创街机，屏中播放小芽破土。候选方案仍用金币买入、免费使用，无街机币、自动产钱和离线收入。参考作品的收费机制只供研究。

若将来重启，沿用多格放置、0.2.2 餐位身份和 0.2.7 设施独占预约。一次只允许一名使用者，其他人继续自身行程。验证离开、收纳、打烊、多人争用、重载和 0.2.13 切换布局，确保没有重复预约、抢座或阻塞服务。

#### 0.2.12 小型水景样例

在多格占地、模块连接和材质已经稳定后，选择一个原创小水池或喷泉作为可选样例。先让边框、端角、水面层次和少量流动效果协调，玩家可以放在庭院角落或划分店外区域；不同时开发河流、真实流体和大型地形系统。

水面、边沿和可走区域要一眼分清。反射、波纹、泡沫或流水只选择少数与视角相容的效果，不能让噪点盖过人物。若支持短水渠组合，端点和转角复用 0.2.4 的模块规则，先验一个完整小组合。

只使用金币与已有资产系统，无新水资源货币、维护倒计时或自动收益。旧地面和装饰不因放水景被静默销毁；水景收纳后回到合法的原地面状态。

给用户试着换两个位置，检查动线、遮挡与实际游玩性能。用现有正常场景作对照，记录新增效果的开销，并提供低效果或静态表现。若性能、可读性或资产归属不过关，就暂缓此版本，不以巨型渲染改造阻挡后续经营内容。

#### 0.2.13 保存和比较我的两种店面

进入条件：多格设施、桌椅拆分、模块组合、厕所和菜园状态已经稳定，玩家也确实反复装修且手动重摆构成阻力。交付两套命名布局的保存、预览与切换，同时保存桌椅关联、卫生间结构及安全入口，保留物品身份、成本和升级；缺少物品时只展示缺口，不自动花钱补齐。营业中切换需先完成在途工作或使用安全关闭流程，不能瞬移顾客和盘子。

试玩重点是「午餐效率版」与「想看着舒服的版」等两种真实用途是否成立。若大家从不切换，就先改善现有装修，不扩到复杂蓝图市场或分享平台。

切换规则：布局保存结构和物件关联，不复制金币、经验、样本、作物收成或领奖记录。作物成长、厕位预约、员工任务等运行状态按其原资产继续存在；如目标布局移除了正在使用的设施，必须先安全停用或保留到任务完成。切换不重复购买、出售、采收或奖励。验证两个布局之间来回切换和中断重载，确认资产数量、原始成本及进行中的任务保持一致。

#### 0.2.14 街道与店外空间更完整

进入条件：店内经营与现有镜头已经稳定，外部场景能在正常游玩中看到。只处理一个店面周边的完整街道段落，分清绿化带、人行道、路缘、排水细节、道路和标线；树木、路灯与店门形成有层次的空间，不用密集贴图填满所有空白。

可玩的变化是玩家能更清楚地看见顾客从哪里来、沿哪里走、有座时如何进店、无座时怎样沿街离开。原有停车场的真实车辆路线要与道路构图一致，不能画出无法使用的假入口，也不借美术更新擅自增加来客或收益倍率。可在自有范围试放少量入口装饰，不扩成整座城市建造系统。

给用户试：从默认镜头观察一次步行顾客和一次停车来客的完整进出，再调整入口附近的一个装饰。问：「这家店和街道是不是连成了一个地方？入口、行人与车路清楚吗？」检查正常与最大游戏缩放下的遮挡、边界、人物尺寸与实际路径。若街景抢掉餐厅注意力，减少饱和度、细节与视觉噪声；如遮挡关键互动，先修可读性。

存档与范围：街道背景不重新分配玩家地块，已有入口、停车设施和外沿摆设原样保留。先做当前街区，不新增邻居账号、访问功能或道路经营经济。

#### 0.2.15 夜间温暖的餐厅气氛

进入条件：街道与店内配色已稳定，并且能在实际游玩配置下承受局部光照。先做一个可自由预览的夜间状态：室外偏冷暗，室内灯具呈温暖的琥珀或奶油色，灯下与窗边有局部光域，阴影克制，保留家具、地板和角色原本的颜色。

不能把整幅画盖一层黄色滤镜。灯光应有来源，窗光外溢与店内位置相符；关灯、被墙遮挡或改变窗位后的表现应一致。先支持玩家切换日夜预览或一个轻量的游戏内循环，不按用户现实时间强制只玩黑夜，也不捆绑新的夜班工资、耗电费或疲劳机制。

给用户试：把同一间店切到夜间，移动一盏灯并查看窗边与入口。问：「晚上是否更想待在自己的店里？盘子、客人和可点击物件还看得清吗？」通过标准是氛围有明显改善且经营状态仍清楚；同时检查帧率、低光对比度、UI与场景的辨识。若太暗或发黄，优先调整明暗层次和局部光范围，不靠提高全屏亮度覆盖问题。

存档与范围：保存玩家选择的日夜预览偏好及灯具状态，旧档默认维持熟悉的日间外观。灯具和窗户的既有资产不被重置；这是单独的表现增量，后续若做夜间经营规则，需要另开玩法验证。

#### 0.3.0 一家层次丰富而仍然好玩的餐厅

这是第二个综合验收里程碑。玩家已经能在稳固的经营循环上，选择独立桌椅、模块沙发、生活设施、专用厨房、小菜园与自己的陈列；店面与街道、日间与夜间也形成统一风格。重点是这些系统可以一起使用，仍然看得懂、改得动、存得住。

组合试玩必须包含三类实际店面：空间紧凑的效率店、强调装修与成果的主题店、利用小菜园发展菜单的店。每类都从能经营的小档逐步建成，不用无限金币演示档替代经济验证。检查厕所清洁、种菜、普通服务和新工位有没有争抢任务并制造无解堵塞。

通过条件是用户可以自主选目标并逐步完成，主要选择有可见结果，日夜可读性及性能可接受，0.1.10 和关键中间版本的旧资产能无损迁移。至少经历一次完整开店、装修、保存重开和回访。没有选择或拖累体验的可选水景等内容可以暂缓，不能靠堆满画面获得版本通过。

0.3.0 不自动等于正式公开发布，发行仍按用户决定。若组合后只剩繁琐维护，应减少操作、修正任务分配与反馈，回到造成问题的最小一环，而不是马上追加更多系统。

#### 0.3.1 熟客带来有选择的目标

进入条件：核心循环稳定，普通收藏项目开始重复，并且玩家对店中人物有兴趣。先做两至三个可记住的熟客，提供无截止日的偏好订单或布置愿望；任务奖励为指定食材、装饰或剧情片段。

玩家可以接、暂放或更换请求，不影响普通经营。不给强制稀有菜，不借熟客引入每天上线义务。验收是玩家记住人物和要求，并因自己的店面或菜单作出不同选择；如果只变成任务表换头像，则暂停扩量。

#### 0.3.2 经营方向进一步分化

进入条件：0.3.0 的综合体验通过，且此前试玩已证明玩家会形成不同菜单、布局和种植目标偏好，而目前的餐厅框架开始限制这些偏好。目标是让玩家选择一家偏快餐午市、招牌慢食或庭院茶食的店，而不是进入同一套更高价格。

只选择一个经试玩支持的扩展方向进入原型：新增有空间约束的庭院服务区，或者可选择路线的供应渠道。庭院应改变座位、动线和装修，而不只是更大的矩形；供应渠道可以与 0.2.9 的小菜园形成自种与采购的选择，改变确定性、菜系和样本分配；不能把已能玩的种菜循环改成签到义务。两者不默认一起做。

经济继续使用金币、经验和研发食材，先验证一条新流入或新支出的平衡。进入正式制作前需要原型证明两种经营路线都能盈利、都能形成不同店面，且旧档可自主选择加入。若没有证据，继续做小型 0.3.x 内容，不为了 0.3.2 编号扩大工程。

#### 更远的系统按需要决定

在线访问、排行榜、多分店和活动日历只有在解决明确玩家需求时才立项。截至 0.3.2 不安排好友交易、好友库存或交易锁。远期的[参观、赠礼与食材交换](#life-social)按单人可完成、玩家自愿和资产安全的条件分步验证。它们会增加账号、隐私、服务器、平衡与维护成本，不是单人餐厅有趣的前提。先通过已有版本的试玩，再提出下一小步；不预先承诺付费服务、工期或已取消的视频制作。

<a id="cafe-life"></a>

### 一家值得回来的餐厅 · 十个长期系统

2026-12-15 确认十个系统的产品方向。这里保存玩家应该能经历的具体时刻，供设计、制作和试玩共同使用。下文的名字、数量、事件和奖励是需要保留的设计样例，可在试玩后注明调整原因。版本表决定先做哪一步；未排期的扩展不追加到当前 0.1.11，也没有承诺发布日期。[规划记录 #631](https://github.com/yiyousiow000814/little-leaf/pull/631) 承接 [#585](https://github.com/yiyousiow000814/little-leaf/pull/585) 的长期规划，原版本的试验边界仍有效。

**想象一家开了好几年的小店。** 窗外在下雨，Maple 收起伞，挑了靠窗的位子。开店第一天就在这里工作的厨师，端详了一下新摆盘的蘑菇汤。服务员把汤送到桌上，Maple 认出了这道招牌菜。晚上打烊，你翻开 Daybook，第一页的照片里还只有一个炉灶、两张桌子。今天这一页夹着 Maple 第 100 次来店时写的明信片。

这个场景把十个系统串在一起。制作时可以从一张桌子、一位熟客和一次确实发生的用餐开始。每一步都要单独有趣，玩家也可以只看一场雨。

[常客](#life-guests) · [天气与声音](#life-weather) · [经营路线](#life-business) · [员工](#life-staff) · [菜谱](#life-cookbook) · [装修](#life-decor) · [节庆](#life-events) · [小镇](#life-town) · [社交](#life-social) · [回忆](#life-daybook)

<a id="life-guests"></a>

#### 01　常客与记忆 · Maple 还记得那张桌子

每个常客有名字、性格、喜欢的菜、偏好的氛围和来店习惯。用外形、动作和选择让玩家认出来。0.3.1 先把一位做完整，再扩到原计划的两至三位。请求可以暂放、替换或拒绝，普通顾客照常营业。

- **第一次。** 小狐狸 Maple 第一次来时店里只有两张桌子。它点了蘑菇汤，坐在窗边。记录实际吃到的菜和当时的店貌。它只是路过、没进店或没吃到汤，就不生成这段回忆。
- **再来时。** Maple 偏爱雨天和窗边。有几个可用座位时，它倾向靠窗。玩家把老座位移走后，它会找另一个喜欢的角落。没合适的位置时照常选可用座位，不能抢座、阻塞入店或要求玩家还原装修。
- **第一次尝到招牌菜。** 送餐到桌时，它先凑近闻一下，再露出惊喜的表情。以后换菜单也保留这次记忆。喜欢安静的 Maple 和偏爱热闹的另一位熟客可以对同一家店有不同感受。
- **第 100 次光临。** Maple 送来一张手写明信片。“我第一次来的时候，窗边只有两张桌子。今天下雨，我又想起了你的蘑菇汤。”文字只能引用真实经历。若早期没有记录桌数，就换用能证实的片段。明信片可以放进 Daybook，也可以摆在店里。

**试玩。** 经历初访、回访、撤掉老座位、换菜单和重开存档。玩家能认出 Maple，说出它喜欢什么，并亲眼看见它适应新布局。明确一次光临的计数时点，跨午夜、暂停、重读第 100 次记录都不能重复计数或发礼。先用轻量事件和规则；可选 AI 以后再评估，离线也能完整运行。

<a id="life-weather"></a>

#### 02　时间、天气与环境声音 · 值得放在桌面上的一间店

从 0.2.15 的同店日夜预览开始。先让一盏灯、一扇窗和一张桌子在夜里变得令人留恋。雨天接在灯光、遮挡和性能验证之后。日夜循环、天气与季节可分别试验，玩家不必在现实深夜登录才能看到夜景。

| 时刻 | 画面和人物 | 闭上眼睛还能听到什么 |
|---|---|---|
| 清晨 | 斜照的阳光落到桌脚，员工开门、整理围裙 | 鸟叫、门铃和第一只杯子落桌 |
| 下午 | 微风吹动树影，街上有人经过，窗边光斑缓慢移动 | 树叶、脚步、远处车声与杯碟轻碰 |
| 黄昏 | 金色光线退到窗沿，街灯一盏盏亮起 | 街声渐缓，店内谈话渐清楚 |
| 夜晚 | 冷色街道、暖黄色灯池、窗光外溢，远处有星空 | 轻声交谈、厨房小火和偶尔经过的车 |
| 雨天 | 顾客撑伞，玻璃上有雨滴，湿路映着招牌，屋檐向下滴水 | 窗上细雨、檐滴、开门时短暂变响的雨声 |
| 秋季 | 暖色树冠，几片落叶从门前滑过 | 风吹干叶，落叶擦过路面 |
| 冬季 | 飘雪、玻璃薄雾、壁炉火光，仍能看清窗边的客人 | 街声变轻，木柴偶尔噼啪作响 |

**试玩。** 固定同一镜头，从黄昏看到夜雨，关掉音乐也能听出地点与天气。移动灯具、遮住窗户、开关门，光与声音应跟着变化。保留安静观看、独立音量和减少动态效果的选择。检查默认缩放下的盘子、表情、气泡和可点物件。雨滴、倒影和灯光不能挡住操作，也不附带强制电费、疲劳或天气罚款。

<a id="life-business"></a>

#### 03　经营路线 · 同样的预算也能开出不同的店

从 0.1.12 的第一笔投资开始。是满座导致客人离开、脏桌清理慢、出餐慢，还是送餐慢？让玩家先看得出原因，再决定加座、调整菜单和动线，或干脆把窗边布置得更喜欢。买设备只展示真实作用，不能承诺一定增收。0.3.2 用两种可盈利的店先验证分化。以下六种是玩家可以混搭或转型的经营例子。

| 店型 | 玩家会怎么做 | 需要权衡什么 |
|---|---|---|
| 街边小餐馆 | 亲民定价、少量快菜、短送餐路线 | 翻桌快，午市高峰容易积压收银和清洁 |
| 精品咖啡厅 | 咖啡配甜点，布置适合久坐的角落 | 饮品工位和服务员时间会与送餐竞争 |
| 高级餐厅 | 慢工料理、精致摆盘、较高客单价 | 等候体验和厨房节奏比塞满座位更重要 |
| 家庭餐厅 | 多人桌、共享菜、方便同行顾客一起坐 | 要为整组客人留空间，也要兼顾单人客 |
| 深夜食堂 | 夜间常客、热汤和少量特色料理 | 小菜单与夜班氛围要有吸引力，现实时间不锁客 |
| 花园餐厅 | 户外座位、自然装饰、庭院茶食 | 景观、通道与送餐距离共用有限空间 |

**试玩。** 给两位玩家相同起点，一位增加餐位，一位做招牌慢食。观察真实订单、等候、放弃、净收入和回访原因。两条路线都能经营下去，换路线能保留已学食谱和已有家具。若所有人都只能买同一件东西，应回查瓶颈和价格。定价、多人服务、夜间客流和庭院各自依赖相应玩法验证，表格不提前开启这些规则。

<a id="life-staff"></a>

#### 04　员工个性与成长 · 开业第一天的厨师

员工有名字、生日、入职日、性格、工作经验、擅长的岗位、喜欢的服装和熟悉的同事。沿用同一角色身份、服装与动作系统。可爱感来自工作间隙的小习惯，例如害羞的服务员上菜后轻轻点头，厨师等火时扶一下帽子，两位老搭档交班时互相挥手。

**先做一位老员工。** 从第一次入职就记住名字、围裙和入职日。玩家几年后换了店面、换了衣服，它仍然是当年那个厨师。生日可以收到同事的卡片，入职周年可以回看第一道完成的菜。后来招到能力更强的员工，老厨师仍可凭熟悉的招牌菜、搭档关系和独特动作让玩家愿意留住它。

**试玩。** 脱离脚下白圈也能识别岗位；换装、调岗、暂停、重开后仍认得同一个人。待机动作不打断端盘和洗碗，不能凭空加快服务。后续技能先验证一个可观察的专长，再决定数值。错过生日不会扣好感，员工关系不会变成每天必须处理的麻烦。

<a id="life-cookbook"></a>

#### 05　Cookbook、有限菜单与招牌菜 · 为什么还想再做一碗汤

Cookbook 永久收藏学会的菜，Menu 决定今天卖哪几道。即使将来学会 500 道，玩家仍要挑选有限的搭配。500 是规模示例，槽位数由试玩决定。新菜单只影响新订单。已经点菜的顾客仍能吃到原来的菜，研究样本用完也不忘记食谱。

**一次有意义的取舍。** 雨天想留住 Maple，就给蘑菇汤一个位置。想做午市快餐，可以换成更快出餐的小食。最后一份研究样本，是让招牌汤换上新摆盘，还是研发一份能和咖啡一起卖的甜点？玩家在选择前能看到用途，之后能在桌上看到结果。

0.1.13 先选菜单，0.1.14 验证单人收集与永久学会，0.1.15 先用一道菜试三个有区别的熟练阶段。下表保留完整十级成长体验，后续扩展时把已获得的进度和表现映射过去。餐厅 Lv.800 与单道菜的熟练度分别记录。

| 菜品等级 | 玩家得到什么 | 以蘑菇汤为例 |
|---|---|---|
| Lv.1 | 基础料理 | 第一碗热汤可以正式上菜单 |
| Lv.2 | 更熟练的制作动作 | 厨师搅拌、收勺更利落，动作与真实工序同步 |
| Lv.3 | 新摆盘 | 可以给汤面加一圈漂亮的奶油纹 |
| Lv.4 | 更稳定的制作效率 | 比较同等负载下的出餐节奏，实际改善才显示效率收益 |
| Lv.5 | 特殊装饰与配料 | 选择烤蘑菇片或一小枝香草 |
| Lv.6 | 顾客专属反应 | 喜爱这道菜的 Maple 闻香后开心地眯起眼睛 |
| Lv.7 | 新食谱分支 | 从原汤延伸研发森林浓汤，原配方依然可选 |
| Lv.8 | 高级餐具选择 | 换上手绘陶碗，也可以继续用开店时的白碗 |
| Lv.9 | 独特制作动画 | 厨师在出锅前完成一笔标志性的拉花 |
| Lv.10 | 招牌菜与永久纪念奖励 | 获得可展示的纪念牌，Daybook 留下第一碗与今日成品 |

**试玩。** 让不缺钱的玩家自己指定一道招牌菜，隔一次登录仍愿意做它。对比普通碗和陶碗在端盘、转身、就座、清洗时的效果。若某一级只能解释成“还要再点几次”，先补足可见价值。原有三级研究门槛继续按试玩校准，十级表不预定倍率或强制次数。

<a id="life-decor"></a>

#### 06　自由装修与摄影 · 留得住上一间店

从格子、地板和安全收纳开始，逐层开放墙纸、天花吊饰、墙面挂件、柜顶小摆件、室内植物、家具颜色和材质、自定义招牌、可调颜色与亮度的灯具。户外用餐区、庭院、阳台、二楼依次验证通行、服务距离、楼层遮挡与点选。小店也要有足够的创作空间。

**想换季，又舍不得拆。** 沿用 0.2.13 的两种店面比较。先保存“春日花窗”，把同一间店改成“圣诞暖屋”，再切回去。将来可同时收藏日式小馆、森林餐厅等多套方案。自由拍照可隐藏界面、选择镜头、时间和天气，拍下窗边小桌或员工合照。拍照预览与真正发生的营业历史分开标记。

**试玩。** 在 0.1.17–0.1.19 验证购买、移动、收纳和扩地，0.2.2–0.2.6 检查承托、墙面与开口。切换方案前列出缺少的家具、费用、被挡的入口和无法安放的物件。预览不扣款，取消原样返回，确认后不复制财产。重开再切回时，柜顶奖杯、灯色、招牌和摆件位置仍正确。照片能独立保留，卖掉旧桌也不会改写旧照片。

<a id="life-events"></a>

#### 07　季节与节庆 · 错过一次，也赶得上下次

先选一个小活动，做出从日常、准备、当晚到恢复日常的完整过程。把环境、音乐、来客、菜品、服饰、家具和能留下的回忆一起设计。用普通经营参与即可，玩家可以不参加。

| 活动 | 当时的店与声音 | 来客、料理和留下的东西 |
|---|---|---|
| 萤火虫之夜 | 庭院亮起点点微光，音乐间留出虫鸣 | 提灯的小客人来吃薄荷冻，留下萤火灯笼 |
| 森林丰收节 | 街边摆起木箱和谷穗，响起轻快木琴 | 围上格纹围裙，用小菜园的南瓜做浓汤，收藏丰收花环 |
| 樱花季 | 花瓣掠过窗沿，木笛伴着微风 | 穿春装的客人来喝花茶，用粉釉茶杯盛茶 |
| 雨季咖啡节 | 雨打遮篷，柔和钢琴声从屋里传出 | 穿雨衣的熟客点热咖啡，收藏伞架与雨滴杯 |
| 月光晚宴 | 银色月光落在长桌上，弦乐轻响 | 佩戴月亮胸针的员工端出月形甜点，点亮墙灯 |
| 冬日市集 | 远处传来铃声，门口摊位亮起暖灯 | 围巾客人带来热可可配方，收藏小木摊 |
| 餐厅周年庆 | 奏起熟悉的开店旋律，墙上挂起旧照片 | 老员工与常客分享周年蛋糕，留下一张合照和纪念章 |

**试玩。** 活动结束后正常菜单、店面和动线恢复，主动保留的装饰与纪念品仍在。没有连续登录、断签惩罚或永久错失。通过轮换、重演或常设回忆入口让后来者也能体验。跨季读档、离线回归、重演活动时，首获奖励与每届纪念记录要分清。

<a id="life-town"></a>

#### 08　店外的生活 · 送走客人之后，再看一眼街道

0.1.11 先做店门前的一段街景和公交进出站。0.2.14 让整段街区的居民和交通连起来。有人从花店提着小花经过，有人沿人行道去公园。店满时，没座位的客人顺着街道继续走；用餐后也能看到他们离开。保持入口清楚，不用模拟整座城市的每一分钟。

| 地方 | 与餐厅发生的联系 |
|---|---|
| 花店、家具店、服装店 | 窗边的鲜花、换季家具、员工喜欢的围裙都有可以发现的来源 |
| 食材市场、面包店 | 遇到一份想研究的食材，或为咖啡找一款配套面包 |
| 邮局、公园 | Maple 寄来明信片，老员工下班后在公园散步 |
| 火车站与不同地区的小镇 | 新地区带来不同的访客、地方食谱、建筑和生活习惯 |

**试玩。** 从窗边跟随同一位路人，看得出从哪来、在哪里停、离店后去哪。先让地点承担一个可见用途，再考虑可进入的店铺和跨区旅行。镜头外简化为事件；回来时不能重复生成访客、订单或奖励。街道保持通畅，外景不遮住餐厅边角，不抢占厨房和人物的帧预算。

<a id="life-social"></a>

#### 09　分享与社交 · 让朋友看到我的窗边

先让单人玩家拍出愿意保存的一张照片，再由玩家主动选择是否公开。第一步可以只分享照片或装修方案。下一步用只读店面快照，让朋友来参观、点赞、留下明信片，或参加餐厅摄影比赛。好友的角色也可以偶尔以访客身份来用餐。

**例子。** 朋友看到我的雨夜照片，来店里参观，留下“我也想坐在那盏黄灯下面”的明信片。他保存了布局方案，回自己店里用已有家具试摆。没有那盏灯时可以先预览或换成自己的灯。参观不会改变主人的金币、存档和真实订单。

**后续扩展。** 小礼物和食材交换纳入远期方向。先验证每种食材都有稳定的单人取得方式，再独立设计双方同意、取消、重复请求、断线恢复和防复制。当前版本不引入交易锁或好友库存。账号、隐私、访问撤回、屏蔽与举报、服务器和维护成本要在联网前评估。比赛以欣赏不同风格为主，不把点赞数换成经营优势。

**试玩。** 零好友、离线或拒绝分享时，全部核心玩法和收集目标仍可完成。访客不能编辑原店或读取私人 Daybook。测试撤回分享、重复收礼、网络中断和旧版方案导入；失败后双方资产清楚可查。

<a id="life-daybook"></a>

#### 10　Daybook · 餐厅的一生

把店里的 Daybook 做成玩家愿意主动翻开的书。翻页时纸张轻响，魔法笔迹写下刚发生的事。可以停下细看、直接翻到某年，或跳过动效。第一次先留一页开业记录和一页回访记录，能跨存档重开，再扩展成一本有照片、手写卡片和纪念物的店史。

| 翻到哪一页 | 这一页留下什么 |
|---|---|
| 开业第一天 | 当时的原始店貌、第一位员工、第一位顾客和第一笔实际收入。一个炉灶、两张桌子是示例，按真实开局记录 |
| 第一个雨天 | 雨打窗户的一刻，窗边坐着谁、当时端出了什么。没有人在场也可只留下雨景 |
| 第一次满座 | 第一张满座照片，记下当时真正可用的座位数和当时的客人 |
| 第一次扩建 | 新旧店面并排，能看见第一次多出来的地方后来做了什么 |
| 我的第一道招牌菜 | 最初的白碗、后来的摆盘，以及第一次尝到它的常客 |
| 第 100 次光临 | Maple 的手写明信片，翻回它第一次来店的那一页 |
| 历代装修 | 春日花窗、圣诞暖屋、日式和森林主题的旧照，按玩家实际保存的方案浏览 |
| 每年周年 | 老员工合照、这一年添加的菜、熟悉的面孔和玩家自己最想保留的一刻 |

**几年后再打开。** 今天的店已经有庭院和阳台。翻回第一页，老厨师还戴着第一顶帽子，Maple 曾经坐过的位置现在是一盆花。玩家可以并排看两张照片，听一段当年的环境声，关上书继续经营。允许收藏最喜欢的页、手动拍照和补写心情，避免每卖一碗汤都弹出提示。

**保存与试玩。** 只在真实事件确认后写入一次，区分点单、送达与结算。历史页保存当时的信息，改名、换装、搬桌不会重写过去。旧档缺少早年记录时从“今天的店”开始，不能伪造开业照。照片采用受控尺寸与容量，先测存档大小、加载、跨设备恢复及掉电重试；图片缺失仍保留文字与事件。玩家能在重开后找到同一段记忆，能解释自己为什么舍不得删掉这一页。默认私人，分享单张照片不连带公开整本书。

<a id="life-return"></a>

#### 富有之后仍然想回来 · 六条可以自由选择的目标

| 目标 | 金币充足后仍可做的事 | 试玩时观察什么 |
|---|---|---|
| 财富 | 自由尝试不同经营方式，给新方案留出试错空间 | 玩家有钱后敢不敢把高效店改成自己喜欢的店 |
| 创造 | 设计雨夜窗边、春季庭院、保存多套店面 | 玩家会不会为了某个角落主动回来调整一盏灯 |
| 收藏 | 找到还缺的家具、服装、食谱和纪念品 | 玩家能否说明想找哪一件、打算摆在哪 |
| 情感 | 等老朋友回来，给老厨师挑周年礼服 | 能否记住一位员工或顾客以及共同经历 |
| 成就 | 餐厅最高 Lv.800，经营纪录、可选挑战和陈列 | 达到上限后能继续开店、创新和参加活动 |
| 回忆 | 翻看每一年的变化，留下照片、卡片和店史 | 玩家能否找回一件只有这家店发生过的事 |

**四个问题贯穿回访测试。** 成就感——“哪些是我从零做出来的？”归属感——“遮住店名，你还能认出自己的店吗？”期待感——“下次打开想遇见谁、想试什么？”怀念感——“翻回第一页，哪个变化最让你舍不得？”先让玩家自由玩，再问这些问题，保留他们主动提到的细节和反例。

没有终局。Lv.800 主要用于引导与成就。财富让玩家更自由，不用无限涨价、强制维修、不断加税或签到断档来消耗积蓄。分别试普通预算和富有存档，取消额外金币奖励后再观察选择。如果玩家只剩下等钱或领钱，回到菜单、布置、人物反应和纪念价值找原因。

<a id="life-sequence"></a>

#### 从今天到长期更新 · 制作顺序与交叉试玩

以下六阶段表示投入顺序。已有版本中的最小尝试照常进行，例如先保存第一段真实回忆，之后再完善整本 Daybook。优先保护三个长期体验——天气与灯光、记得玩家的常客、记录店史的 Daybook。三者可以用同一家店连续验收。

| 阶段 | 与现有版本的衔接 | 做到什么再扩大 |
|---|---|---|
| 一 · 基础体验 | 0.1.11 的人物、动作、美术、性能、点选和服务流程 | 正常速度下从入店看到结账、清洁，玩家能看懂谁在做什么。新旧存档能重开 |
| 二 · 经营选择 | 0.1.12–0.1.16 的第一笔投资、菜单、食材、菜品成长、布局与经济 | 新手十分钟内能解释下一笔投资，能选择研发或升级，也能找到并改善一次服务问题 |
| 三 · 造自己的店 | 0.1.17–0.1.19 打好装修基础，0.2.1–0.2.15 逐步验证设备、承托、店面、街道与灯光；天气后续试 | 亲手布置一个窗边角落，保存、切换、重开，昼夜都能看清并操作。0.3.0 仍做组合试玩 |
| 四 · 认识店里的人 | 0.3.1 熟客起步，衔接 0.3.2 经营分化。员工关系与完整 Daybook 单独排期 | 换座、换菜、换装后，角色仍记得真实经历，玩家能在书里找到相应一页 |
| 五 · 有变化的日子 | 0.1.20 先留永久收藏，0.1.21 与 0.2.0 验证回访，0.2.10 用于陈列。完整季节、活动和摄影后续扩展 | 参加一次、错过一次、再回来一次，收藏仍有意义，没有永久损失 |
| 六 · 分享与小镇 | 0.2.14 先让街道有生活感，远期开放参观、分享、互动与地区 | 一位独自经营、一位邀请好友，都能完整玩；访问权限、存档和资产互不干扰 |

**长期更新。** 按玩家喜欢的故事和地区逐步增加新生活内容、地方菜、环境音乐、服装与物种。从开业起就在店里的人类、精灵、动物与后续族群延续可爱、温暖的世界观，保留方向一致、关节接触、换装与岗位辨识。先完成一个可信的小场景，再决定是否扩大到整套内容。

**贯穿验收的一次回访。** 用普通开局亲手打造第一间店，留下开业页。换菜单，接待 Maple，在雨夜把灯移到窗边，改装店面后保存退出。再次打开，检查老员工、熟客偏好、菜单、照片与资产。再用富有测试档走另一条经营路线，观察玩家自选的目标。尚未实现的环节单列待验，不能用演示图替代真实经营证据。新增环境与人物效果分别测普通两桌、52 人高峰、104 人压力场景，记录平台、平均帧时间、P95、内存与长时存档增长。保留现有性能目标和视觉质量要求，分别报告原生、Web、纯 CPU 与 ARM 的实测和空缺。

<a id="cafe-life-expansion"></a>

### 从开店到第 1000 天 · 十六个延伸方向

2026-12-15 追加到[十个长期系统](#cafe-life)。下文沿用本轮讨论的 01–16 序号，供查找例子，不改变原有版本、任务编号或交付范围。先从可以在现有餐厅里看见的小事做起。新业务、旅行、建筑和跨代故事按依赖逐步试做，暂不指定上线版本。

| 玩家在哪个阶段 | 玩家留下来的原因 | 可以先试什么 |
|---|---|---|
| 初期 | 好玩、可爱，想赚钱、想扩建 | 看到顾客吹凉热汤，发现再加一张桌子能解决什么问题 |
| 中期 | 想创造、想收集、想经营得更好 | 自创一道菜，设计店标，看看哪一类客人因此回来 |
| 后期 | 舍不得自己的餐厅、员工和顾客 | 认出旧照片里的座位，等一位久别的熟客带家人回来 |

[人物与小事 01–03](#life-moments) · [创作与口碑 04–06](#life-brand) · [访客与自然 07–09](#life-visitors) · [经营与空间 10–12](#life-venues) · [旅行、收藏和彩蛋 13–15](#life-travel) · [Maple 的一千天 16](#life-maple)

<a id="life-moments"></a>

#### 01　顾客之间的故事

从[常客记忆](#life-guests)延伸到客人之间的关系。先让 Maple 带一位朋友来。它指指菜单上的蘑菇汤，朋友看看它，再决定点什么。当天没卖汤时，Maple 可以望一眼菜单，再向朋友推荐另一道实际吃过的菜。

- 老夫妻习惯每星期一起吃早餐。两位学生常在放学后来分享甜点。
- 小兔子最初跟妈妈来，后来第一次独自进门，还是想坐原来的位置。
- 两位陌生常客因为常在店里碰面，从点头到同桌，渐渐成为朋友。
- 有人第一次独自来，后来带另一半，再后来带着孩子。一位很久没出现的老客人也可能突然推门回来。

**先试一次相遇。** 让玩家在没有关系说明的情况下认出这对朋友。分桌、满座、换菜单、其中一人缺席或重开存档时，同行关系仍可信。只为确实相遇的人保留必要记录。关系发展按经历推进，不要求玩家每周准时上线。

#### 02　Little Moments · 不弹通知的小事

让玩家偶尔停下来，想把画面放大一点。以下细节可以安静地发生，不派任务、不发奖励、不弹提示。

| 观察哪里 | 可能发现什么 |
|---|---|
| 窗边 | 小猫趴着晒太阳，蝴蝶停在花盆上 |
| 餐桌 | 顾客对着太烫的汤轻轻吹几下，小朋友盯着隔壁桌的蛋糕，吃到喜欢的料理后开心地晃脚 |
| 厨房 | 厨师用尝味勺偷偷尝一口自己煮的料理，再满意地点头 |
| 员工经过的地方 | 服务员经过镜子时整理帽子，两位空闲的员工凑在一起聊几句 |
| 门口与季节 | 雨天客人进门前抖一抖伞，冬天有人用双手捧着热饮取暖 |

**先试吹汤。** 热汤已经上桌、顾客坐稳、双手有空才触发。冷饮不会触发，端盘途中不能整理帽子。长时间观看时同一排顾客不会同时做同一动作。加入新任务、暂停、降低动态效果和读档都不能延误服务或重复结算。

#### 03　食物的生命力

把[招牌菜成长](#life-cookbook)延伸到备餐、上桌、进食与收盘。食物随着实际进食逐渐减少，让人能看出刚端上桌、吃到一半和吃完的区别。

| 料理 | 希望玩家看到的动作和变化 |
|---|---|
| 拉面 | 热气升起，夹起面条时汤汁滴回碗里 |
| 咖啡 | 奶泡上出现拉花，搅拌后花纹散开 |
| 牛排 | 煎烤、淋酱、切开，盘里逐渐剩下几小块 |
| 冰淇淋 | 不同口味有不同颜色，边缘缓慢融化 |
| 蛋糕 | 切片后，叉子每次挖走一小块 |
| 火锅 | 汤底沸腾，陆续加入食材，同行客人共享 |
| 面包 | 在烤箱里膨胀，出炉后掰开露出松软内芯 |
| 披萨 | 切块、拉丝、分给同桌，剩余片数看得见 |

**先用一碗汤和一块蛋糕建立食物美术与动作标准。** 同一份食物经过出锅、托盘、转身、桌面和洗碗槽时，餐具、握点、份量和遮挡应连续。暂停、存档后半块蛋糕不会变回整块。融化等表现不自动引入报废或损失。共享菜等多人用餐稳定后再试。

<a id="life-brand"></a>

#### 04　自创料理 · Forest Whisper

熟悉基础食谱后，允许玩家从学会的配方和可用材料中创造自己的菜。先从一种主食和少量可替换部件做出两种确实不同的成品。

| 基础料理 | 酱汁 | 主食材 | 配料 | 装饰 | 餐具 | 玩家命名 |
|---|---|---|---|---|---|---|
| 意大利面 | 奶油 | 蘑菇 | 松露 | 香草 | 白色陶瓷盘 | Forest Whisper |

试做时能看出风味、成本、制作时间和可能喜欢它的顾客。把松露换掉后，观察味道与成本如何变化。换盘子只改变摆盘，除非以后明确设计其他作用。保存到 Cookbook，再决定要不要占用当天有限的 Menu 位置。某一天，Maple 会专程回来点玩家自己研发的 Forest Whisper。

**试玩。** 做出两份同名不同配方的意大利面。改名或改配方后，未完成订单仍按原样送达，熟客记得自己尝过的那一版。撤下自创菜不丢配方，失败或取消试做不重复扣料。

#### 05　餐厅品牌与文化

从一枚自定义餐厅 Logo 开始，让店名和图案出现在招牌、菜单封面、餐具图案、纸巾、杯套、外带包装和会员卡上。员工制服可以搭配店色，营业时间和背景音乐也由玩家选择。观察远处的招牌、近处的杯子和工作中的员工时，都能认出同一家店。

**想留下的画面。** 小狐狸走在街上，手里拿着印有玩家餐厅 Logo 的外带咖啡。镜头跟到街角，杯套上的小叶子仍朝着正确的方向。

**先试招牌和杯套。** 同一套图案在两种尺寸都清楚，换制服后仍看得出岗位。改店名不会重写旧照片。营业时间采用可体验的游戏内时段，会员卡先做纪念设计，折扣和积分另行验证。

#### 06　餐厅的名声与顾客留言簿

把 0.1.16 的服务反馈和 0.3.2 的经营分化连起来。口碑可以并存、变化和恢复。让玩家从谁回来、坐在哪里、留下什么话看出店的性格。

| 口碑 | 可能吸引的客人 | 店里能观察到的原因 |
|---|---|---|
| 温馨舒适 | 独自用餐的客人、老年顾客 | 暖光、舒服的座位和一碗热汤 |
| 浪漫 | 情侣 | 窗边双人桌、烛光和轻音乐 |
| 热闹 | 朋友聚会 | 能围坐的长桌和共享菜 |
| 安静 | 作家、学生 | 远离门口和喧闹区的阅读角 |
| 高级 | 美食家 | 细致的摆盘与稳定的服务 |
| 亲子友善 | 家庭顾客 | 同行座位、宽敞通道和适合分享的餐点 |
| 自然清新 | 喜欢植物的顾客 | 庭院、绿植与窗景 |
| 深夜美食 | 夜班员工 | 晚间营业时还能吃到的特色热食 |
| 宠物友善 | 携带宠物的顾客 | 宠物可以安静停留的角落 |

**留言簿里的三句话。**

> “今天下雨了，还好这里有一碗热汤。”

> “窗边的位置很适合看书，不过今天有一点吵。”

> “希望下次还能吃到上个月的草莓蛋糕。”

留言只引用客人实际经历过的天气、座位、环境和菜单。先试同一张窗边桌在安静午后和聚会当晚的两种评价。玩家调整布局后，下次来访会有新的反馈。不同客人可以有不同意见，店型不能把任何一类角色永久排除在外。

<a id="life-visitors"></a>

#### 07　特殊顾客与稀有访客

有些客人只来一次就让玩家记住很久。先让流浪画家坐下来，观察这一天的店，离开时留下一张小画。之后搬走桌椅，画里仍看得出当时的布局。

| 来客 | 可能发生的事情 |
|---|---|
| 流浪画家 | 画下今天的餐厅，把画送给玩家 |
| 旅行商人 | 带来另一个地区的食材，提起当地的吃法 |
| 音乐家 | 看见钢琴后，为店里的客人演奏一小段 |
| 美食评论家 | 写下有具体菜品和服务经历的评论 |
| 老园丁 | 赠送一颗特别的种子，说说它开花的样子 |
| 摄影师 | 拍下玩家平时看不到的餐厅角度 |
| 退休厨师 | 分享一道失传的料理，留下可以慢慢研究的配方 |
| 邮差 | 送来远方顾客的信，让人想起一次旧相遇 |
| 森林精灵 | 在特定环境中短暂停留，细看才能发现 |
| 神秘旅人 | 留下一段没有解释完的故事，日后还能遇见 |

稀有来访不阻断正常经营。没有遇见旅行商人也能研究基础菜，错过一次演奏还会有下次。测试满座、没有钢琴、临时打烊和事件中途重开，访客能自然离开，礼物只发一次。

#### 08　植物与自然生态 · 开业那天种下的树

一颗种子发芽、长出新叶、开花结果。季节改变叶色，花朵吸引蝴蝶、蜜蜂和小鸟，藤蔓沿围栏生长。玩家可以修剪形状、收集不同品种与花色。开业那天种下的小树，几年后已经是门前的大树。把两张照片并排放在 Daybook 里，树的高度也成了时间的刻度。

先接续 0.2.9 的种植经验，区分厨房收获与长久陪伴的观赏植物。试一盆花和一棵树，检查换季、修剪、移栽、扩地、收纳和恢复。长大后不能默默占用入口、挡住重要点选或破坏旧布局。离开游戏几天不会让植物枯死。

#### 09　店宠 · 它自己挑了那张椅子

从一只猫咪开始。它会自由走动、睡觉、晒太阳、跟随熟悉的员工，偶尔回应喜欢它的客人。它偏爱一张椅子，装修后会去找新的舒服角落。某位常客每次进门先四处张望，原来是专程来看它的。

以后逐步加入小狗、小鸟、仓鼠、乌龟和小型幻想生物。小狗会跟着熟悉的脚步，小鸟会在窗边停留，乌龟慢慢寻找阳光。各有自己的习惯和活动空间。

**试玩。** 猫睡着时来了客人，椅子仍能正常使用，猫能安全让开。收走旧椅子、移动窗户、存档重开，店宠仍是原来那一只。独处时不会因玩家离线受罚，也不会堵住送餐通道。

<a id="life-venues"></a>

#### 10　特殊营业模式 · 今天把店交给一场聚会

在普通营业稳定后，让玩家主动选择一次特别的营业安排。预约前看到预计来客、菜单、桌位、布置与人员需要，可以试摆、取消，结束后恢复日常店面。

| 场合 | 值得重新安排的事情 |
|---|---|
| 生日派对 | 留好蛋糕上桌的路线，安排大家围坐和拍照 |
| 婚礼晚宴 | 长桌、入口花艺、分批上菜和宾客席位 |
| 下午茶自助餐 | 茶点台的位置、取餐方向和补充点心的节奏 |
| 圣诞聚餐 | 围炉座位、分享烤物、老客人的合照 |
| 情侣烛光晚餐 | 双人桌之间的距离，灯光与安静的角落 |
| 公司聚会 | 大组到店，长桌分区和同时出餐 |
| 私人包场 | 预留时间与座位，交代已有订单如何完成 |
| 户外烧烤 | 庭院、取餐路径和下雨时的备用位置 |
| 音乐之夜 | 钢琴或小舞台、听众座位和服务通道 |
| 慈善义卖 | 选择义卖料理，清楚展示游戏内筹得的成果 |
| 美食比赛 | 用指定食材创造料理，让评语指出具体特点 |

先试一场生日派对。富有玩家即使不用考虑预算，也要为合照、蛋糕和上菜动线作选择。核对普通顾客的在途订单、取消、活动中途重开和恢复旧布局，不能重复收费、丢失家具或留下无法完成的任务。

#### 11　外带、外送与其他经营方式

- **临街生意。** 外带窗口与咖啡快速取餐共用现有厨房。观察早餐高峰时，留一个人做外带会怎样影响堂食。
- **提前准备。** 电话预约、预订座位、蛋糕预订分别占用时间、空间或制作能力。确认前让玩家知道承诺了什么。
- **把店带出去。** 外送订单需要打包与交接，餐车可以去市集试卖招牌小食。
- **把味道带回家。** 餐厅附属小商店可以陈列自制酱料、包装食品和节日礼盒。

先跑通一杯外带咖啡，从接单、制作、套上店标杯套到窗口交付。验证一杯只卖一次，不占堂食座位，取消或重开时杯子和款项都能对上。每种业务独立选择，专做堂食的小店也能长期经营。

#### 12　建筑与空间创造 · 从房间到整栋店

沿用[装修方案与摄影](#life-decor)，分三组打开创作空间。

| 层次 | 可以设计的东西 | 用什么场景检查 |
|---|---|---|
| 从街上认得出 | 屋顶造型、建筑外立面、不同形状的窗户、拱门与落地玻璃、壁炉与烟囱 | 黄昏从街上看见窗边暖光，进店后仍能点中玻璃后的桌子 |
| 从一层走到另一层 | 楼梯与电梯、下沉式用餐区、挑高空间、私人包厢 | 员工端盘上下楼，玩家切层查看时能找到人和订单 |
| 从屋里走到水边 | 屋顶花园、玻璃温室、水上平台、小桥与池塘 | 从厨房穿过小桥送到水边，倒影、栏杆和绿植不遮住关键动作 |

先试同一间店两种外立面，保留原有入口、墙体、点选与存档。可通行高差需要独立验证寻路、遮挡、撤销、移除楼梯与旧档恢复。不能只凭一张漂亮的建筑效果图认定跨层服务已经可用。

<a id="life-travel"></a>

#### 13　地区与旅行 · 把灵感带回店里

从[店外街道](#life-town)和火车站开始。玩家可以用积蓄安排一次自愿的旅行，把食谱、当地音乐、家具和植物带回自己的店。先选一个目的地，验证出发、发现、回家、实际使用这四步。

| 地区 | 旅途中想发现的东西 |
|---|---|
| 森林小镇 | 蘑菇、蜂蜜、木制家具 |
| 海边小镇 | 海鲜、贝壳、海风和潮声 |
| 雪山村庄 | 热巧克力、奶酪、壁炉 |
| 樱花小镇 | 抹茶、和菓子、庭院 |
| 热带岛屿 | 椰子、水果、藤编家具 |
| 欧洲旧城区 | 面包、咖啡、石砖建筑 |
| 沙漠绿洲 | 香料、烤肉、彩色地毯 |
| 精灵森林 | 发光植物、幻想料理 |
| 云端城市 | 特殊建筑与奇幻装饰 |

**试玩。** 从雪山回来，在窗边添一座壁炉，把学会的热巧克力放进菜单，听见旅途中收藏的曲子。确认前说明旅费和店里正在进行的订单如何处理。途中退出后可恢复，返程不重复发放发现物。不旅行也能经营、成长和发展本地特色。

#### 14　收藏博物馆 · 每件收藏都有来处

从 0.1.20 永久收藏和 0.2.10 陈列区开始。先让一张明信片既能在册子里找到，也能挂在墙上。下表是十个浏览入口，复用已有记录，避免同一道菜、同一位客人出现两套进度。

| 收藏入口 | 打开后想看见什么 |
|---|---|
| Culinary Book · 料理图鉴 | 从 Cookbook 看第一道成品、配方分支与招牌摆盘 |
| Guest Book · 顾客图鉴 | 初访、喜好、共同经历和同行朋友 |
| Wardrobe · 服装收藏 | 穿过的制服、节庆装束和不同角色的试穿效果 |
| Furniture Collection · 家具收藏 | 家具款式、材质和曾经使用它的店面 |
| Botanical Journal · 植物图鉴 | 花色、第一次开花和来访的小动物 |
| Music Collection · 音乐收藏 | 听到曲子的地点、季节和可选的店内播放 |
| Postcard Album · 明信片收藏 | 寄件人、手写内容、收到当天的故事 |
| Wildlife Journal · 动物图鉴 | 窗边的小鸟、蜜蜂和罕见蝴蝶 |
| Travel Journal · 旅行记录 | 去过的地区、当地风景和带回来的灵感 |
| Achievement Hall · 成就殿堂 | 经营纪录、纪念牌与玩家自己挑选的展示品 |

售出家具后仍可知道曾经拥有，不能凭图鉴重新复制财产。把明信片从墙上收回不会删掉来信。收藏齐全后仍可重新布置、拍照和经营。

#### 15　隐藏秘密与彩蛋

给玩家留出自己发现、和朋友交流的空间。线索可以藏在对话、植物图鉴、天气和场景里。以下组合保留为可反复尝试的例子。

- 连续摆放三盆特定植物，可能引来罕见的蓝色蝴蝶。
- 满月的夜晚，湖边偶尔会出现森林精灵。
- 下雨天给某位顾客送上热巧克力，后来收到一张特殊明信片。
- 在角落摆放钢琴，来店的音乐家可能主动坐下演奏。
- 特定员工搭档会在不忙时出现独有的互动。
- 开业满一周年，老顾客们可能约好一起回来，给玩家一个惊喜。

先试蓝色蝴蝶。调换花盆、恢复排列、换季再回来，仍有机会观察。错过一次不永久失去内容。区分可重看的表演和只收藏一次的纪念物。满月与周年提供游戏内再次体验的机会，不要求特定现实日期登录。

<a id="life-maple"></a>

#### 16　世界会记住玩家做过的事情 · Maple 的一千天

这是整条路线最想保留的一段故事。用游戏日标出时间的距离，实际演出要尊重每家店发生过的事。玩家不需要连续登录一千天。

**游戏第 1 天**

Maple 第一次来到你的餐厅。那时候你只有一个炉灶、两张桌子。它坐在靠窗的位置，点了一碗蘑菇汤。

**游戏第 30 天**

Maple 开始带朋友来吃饭。它把菜单转向朋友，指了指自己一直喜欢的蘑菇汤。

**游戏第 100 天**

你重新装修了餐厅。Maple 发现原来的座位不见了，走到以前的位置停留了一下，然后选了另一张靠窗的桌子。

**游戏第 365 天**

餐厅举办周年庆。Maple 送给你一张画，画的是它第一次来店时看见的餐厅。窗边还是那张旧桌子，厨房里只有一个炉灶。翻开 Daybook 的第一页，你认得画里的每一件东西。

**游戏第 1000 天**

Maple 已经很久没有出现了。

某个下雨的晚上，它突然推开门，带着自己的孩子走了进来。

它们坐下来，点了两碗蘑菇汤。

背景音乐慢慢变成了你开店第一天听到的那首曲子。

没有任务完成提示，没有金币奖励，也没有成就弹窗。

只有这一幕。

##### 怎样让玩家相信这是自己的故事

- **保留真实的过去。** 初访只记录当时确实存在的店面、位置、订单和可用的音乐标识。若初访在开业之后，周年画就画初访那天。没有旧照片时用可信的文字或片段，不能拿今天的店冒充过去。
- **分清时间和次数。** 第 100 天换座与[第 100 次光临的手写明信片](#life-guests)是两件事。周年画、明信片和带孩子回来的故事各自成立，互不要求同一天发生。顾客关系按已经发生的经历发展，不凭日期强行补齐。
- **尊重玩家的店。** 旧座仍在，可以回到原位。旧址不能到达，就从附近望一眼。有别的客人时不抢座。没有窗、没有两人座、暂停供应蘑菇汤时，沿用真实的入店和点单规则，允许自然改选或把场景留到合适的下次。不能凭空塞进两份订单。
- **让这一刻安静地发生。** 音乐关闭时保留雨声和动作，并尊重环境音设置。旧曲不可用时自然延续当前环境。画面里不加活动横幅或特别奖励，正常用餐仍按普通规则结算。玩家可以继续经营，也可以停下来看看。
- **先试最小的一段。** 从初访、撤掉旧座、回访这三步开始。等[Daybook](#life-daybook)能够重现旧店，再试周年画。同行、儿童角色、雨夜和音乐过渡分别准备好后，才组合最后一幕。用合成存档分别重开五个节点，核对人物身份、座位可达、订单归属、旧店样貌和纪念品唯一性。最后让玩家自由观察，听听他们自己认出了什么。

**这条路线希望留下的感受。** 赚钱让玩家开始经营，创造让玩家持续经营，感情让玩家舍不得离开。

### 二十一 设计依据

Restaurant City 可借鉴的是个人店面、菜品成长和餐厅扩张互相支持的关系。其早期研发食材用于学习和升级，已学会的菜可以持续供应；金币用于经营与装修，菜品成长影响经验。这些是设计参考，不是要照搬其美术、原始数值或社交要求。

视觉方向还参考用户提供的 Restaurant City 参考截图：其中可观察到组合地面、专用设备、局部角色提示、菜畦、街道、暖夜景、多尺寸家具、沙发、围栏、水景、跨墙主图壁纸与带层次的门。这些图不能证明实际占地格数、功能座位数、自动拼接机制或动画时序；对应实现规则均是 Little Leaf 的后续提案。

#### 参考图片的位置与覆盖

参考资料保留于私人研究资料中，共 41 张。分类为厨房与服务 17 张、家具与布局 7 张、地板与墙面 2 张、街道与灯光 2 张、菜单与经济 6 张、待核对主题 7 张。可按这些子文件夹查找原图，原文件名与历史身份保留。

最早的 8 张已逐图看过，其余 33 张按用户说明归档，图像细节仍待核对。全页菜单、图片目录、服务原因反馈和烹饪简化等已明确需求均已安排进版本；未核验图中的精确标签、图标形状、数值与动画不作为事实。用户观察到服务失败会影响图中评价的动态表现，支持把服务口碑列入需求，但不据此直接确定原作星级公式。原图用于研究与原创设计参考，不直接作为 Little Leaf 资产移植。

历史资料来自官方发布说明与同时期玩家资料。官方资料能证明功能与设计定位，玩家攻略和回忆用于理解玩法及可能的问题；个别人的体验不能代表全部玩家。路线中的新数值均为 Little Leaf 的试验提案。

- [Playfish 2009 年发布介绍](https://playfish.wordpress.com/2009/04/28/cook-up-a-storm-with-restaurant-city/)

- [同时期菜品学习与升级说明](https://restaurantcity-tips.blogspot.com/2009/04/how-do-i-learn-and-level-up-dishes.html)

- [2009 年布局与服务路线攻略](https://char.tw/blog/post/34546159)

- [官方博客玩家成长与内容耗尽回忆](https://officialrestaurantcity.wordpress.com/2009/11/20/my-journey-in-restaurant-city-by-xnadchrist/)

- [2011 年菜品收集与披萨设施的后期联动案例](https://playfish.wordpress.com/2011/02/23/it%E2%80%99s-pizza-time-in-restaurant-city/)

- [Restaurant City 原美术作者的资产展示](https://www.behance.net/gallery/12335199/Restaurant-City-Vector-Artwork)

- [2010 年官方方向性地砖与巴黎道路介绍](https://officialrestaurantcity.wordpress.com/2010/09/14/paris-love-lights-and-cafe/)

- [2009 年官方街机使用介绍](https://officialrestaurantcity.wordpress.com/2009/12/01/let-the-festivities-begin/)

- [2010 年官方街机收入机制变化](https://officialrestaurantcity.wordpress.com/2010/05/31/under-the-sea/)

- [2010 年官方玩家指南中的脏乱与服务问题](https://officialrestaurantcity.wordpress.com/2010/11/20/top-10-tips-to-getting-started-in-restaurant-city/)

- [2009 年食材市场与交易的同期记录](https://steelowl.wordpress.com/2009/05/27/restraunt-city-ingredients/)

- [2009 年经验 人气与玩家评价的同期记录](https://shadowcraze.blogspot.com/2009/05/?m=0)

Little Leaf 实现依据为 dd48fd9 源码中的 cafe_model、cafe_checkout、cafe_dining_sets、cafe_footprint、cafe_floor_tasks、cafe_parking、cafe_outside_queue、minimal_start 与相关测试定义。该核对没有运行新的测试，也没有改变用户存档。后续实施必须以当时实际合入的版本再次核对，不能把本路线中的提案误读为已经实现。

<a id="living-cafe"></a>

## 一家店从早到晚 · 谁会来、怎么动、听见什么

[人物族群](#cast-families) · [动作与表情](#cast-motion) · [场景与原创音乐](#scene-score) · [食材与解锁](#recipe-path) · [餐盘变化](#dishware) · [第一块田](#first-garden)

**读法。** 这组内容把[实物设计](#art-catalog)接回[单人开发顺序](#solo-roadmap)。[开业阵容](#opening-cast)包括六种动物、人类与林地精灵，后续按[持续更新计划](#resident-cycle)扩展。其余族群、曲风、配方、器皿和菜园位置先作为可试玩提案，版本号指第一次值得试的地方。每次只挑一个角色、一个动作、一首短曲或一道菜。可以先在餐厅认识居民，再展开家乡故事。

<a id="cast-families"></a>

### 来店的人 · 先认识一个角色，再扩一个族群

区分族群、职业、个性和生活经历。任何族群都能当顾客或员工，也可以内向、外向、挑食或喜欢热闹。用体态、耳尾、材质与小动作辨认，口味和职业不由出身锁定。

| 族群与第一位来客（暂名） | 一眼看得见的形状与穿着 | 记得住的一次动作 | 先在哪种场景试 |
|---|---|---|---|
| 动物居民 · Maple | 橙红狐狸、浅色尾尖、燕麦开衫。熊、兔、狐、猫、狗、小熊猫保留各自的耳形与体型 | 看到热汤，鼻尖微抬，眼睛弯起，尾尖轻轻扫一下 | 0.1.11 先核查现有动作，0.3.1 再让它认出喜欢的菜 |
| 人类 · 修钟师安禾 | 短卷发、圆眼镜、皮背带与旧怀表，沿用可爱头身比例 | 等人时摸一下怀表，门铃响了先抬眼再转头 | 0.1.11 先试无耳尾的同一套坐姿、握杯与帽子 |
| 林地精灵 · 莉榛 | 横向尖耳、叶脉披肩、低束发，耳尖露出发丝 | 听见窗外动静，耳尖略抬，目光追着一片叶子 | 0.1.11 先试头发、耳尖与椅背 |
| 山地矮人 · 铜栗 | 宽肩、短靴、编织袖口，胡须款和无须款共用围裙 | 举杯前把袖口往上推，喝完双手扶杯 | 雪山壁炉。先确认坐高和桌沿，不靠整体缩小应付 |
| 芽灵 · 豆芽 | 圆种子形脑袋、头顶两片嫩叶，短斗篷像种壳 | 早晨向亮处偏头，闻到香草时两片叶子慢慢展开 | 菜园窗边。叶片代替耳部表情，帽子留出芽口 |
| 蘑菇小民 · 榛伞 | 栗色圆伞盖、奶油色面颊、苔绿小挎包 | 进门轻抖帽沿上的水珠，坐下时伞盖回弹一下 | 雨季，先检查过门、并坐、雨伞收起和背后遮挡 |
| 水岸族 · 涟涟 | 鳍形耳、青蓝渐层发梢、贝壳扣短外套，双脚可穿鞋 | 听见雨点，耳鳍像小扇子张开，再慢慢收拢 | 海边小镇。先试侧面透明边与深浅背景 |
| 羽翼族 · 云雀 | 短圆翼贴背，羽缘比外套浅一阶，单肩邮差包 | 给熟客送信前微张一侧翅膀，过门和坐下时折好 | 邮局来信，先解决翅膀、包带、椅背的先后关系 |
| 石陶族 · 陶陶 | 圆润陶片拼成的身体、釉面眉、茶褐围巾，关节有细缝 | 开心时眉片弯起，脸颊釉色变暖，两脚轻点一下 | 陶器铺来客。用哑光大面和短反光，避免像金属机器 |
| 星灯族 · 微明 | 软云状发梢、深蓝披风、星点纽扣，轮廓内一圈柔光 | 听到熟悉旋律，星点亮起一次，又安静下来 | 月光晚宴稀客。关闭发光也要能看懂脸和动作 |

**扩族顺序建议。** 开局同场核对动物、人类和林地精灵。其余每轮选一位访客，先完成进门、落座、吃饭、离开。确定衣服、餐具、门洞和座位都合适，再扩成可换装的员工。尾巴和耳朵只在相应物种具备时使用。暂缓的耳部动画可先用视线和姿态表达。

<a id="cast-motion"></a>

### 灵动来自反应 · 一次只让玩家读懂一个情绪

**三层动作。** 身体负责走路、端盘、坐下等实际任务。空闲时才抽取一个与性格相符的小动作。真实事件触发短反应，先看向发生的地方，再有表情，最后才是耳、尾、衣角跟随。嘴、眼、头、双手和尾巴无需一起动。

| 当时发生了什么 | 动作顺序 | 何时结束或避免触发 |
|---|---|---|
| 安静待机 | 重心从一只脚移到另一只，偶尔眨眼。狐狸尾尖缓摆，兔鼻轻动，熊轻伸肩 | 接到任务马上让位；同屏角色错开，不整齐地一起摆尾 |
| 走路和急转弯 | 眼睛先看方向，肩与胯转过去，尾根跟身体，尾尖稍后回正 | 停步后逐渐收住，不滑步、不像螺旋桨。无尾角色用发梢或外套余摆 |
| 老朋友进门 | 先抬眼、认出后眯眼微笑，空手才挥手；内向角色可以只点头 | 陌生人不触发。双手端汤时只露出笑意 |
| 刚坐下等菜 | 先安顿尾巴，把手放好。好奇型看邻桌，安静型看窗外 | 椅背挡住远侧尾巴；等候动作不占用厨房时间 |
| 等得有点久 | 看一眼厨房，笑容收起，指尖轻点一下。狗耳略低，猫尾尖短促一动 | 沿用真实等待状态，绝不提前显示生气离店；送达即清除 |
| 喜欢的菜到了 | 眼睛睁大、身体前倾、闻香，再弯眼笑。第一口之后才轻晃脚 | 只有真正送达喜欢的菜才触发；吃饭时嘴不同时说话 |
| 汤烫、饮料冷 | 热汤先轻吹，冬天双手捧杯；冰饮入口眨一下眼，肩膀略缩 | 按菜品和环境标签选一种，空盘不能吹，手不能穿杯 |
| 下雨或放晴 | 门口收伞、轻抖水珠。窗边客人看向玻璃，阳光回来时闭眼片刻 | 室内不反复甩水。没有伞就换成抬头看天 |
| 工作间隙 | 厨师扶帽，服务员整理围裙，清洁工折布，收银员对齐票纸 | 工作任务优先。握刀具、托盘、扫帚、杯子时不抢占对应手部 |
| 吃完与离店 | 满意时点头或摸肚子，熟客向员工道别。失望时抿嘴、收尾、转身离开 | 沿用已有离店与付款规则，不改变走速、账单、座位释放时点 |

**先试同一只狐狸的三次用餐。** 普通饭只有自然眨眼；最爱蘑菇汤才闻香微笑；久等后终于吃到先放松肩膀再笑。关掉气泡、静音、正常倍率看，能分辨三次经历就值得继续。再让没有尾巴的人类演同一段，确认视线和脸已经表达了情绪。

- 0.1.11 先查八方向、停步、手部接触与待机衔接。0.1.16 复用等待和恢复原因。0.3.1 先做一次认菜反应。0.4.3 加吹汤。0.6.4 单独试店猫晒太阳。0.7.1–2 再做两人对视、推荐和回应。
- 个性影响选择。活泼型短促摇尾后挥手，害羞型先避开目光再微笑，沉稳型轻点头。同一反应有间隔，只有状态发生变化时才选，离屏不补演。暂停冻结，恢复不重复触发。减少动态效果时保留静态表情。
- 先在两桌试，再对照 52 人和 104 人的帧时间与内存。共用基础动作，按需加表情、尾巴或服装层。避免每种衣服、料理和心情都重画一整套动作。

<a id="scene-score"></a>

### 同一间店的六种夜晚 · 华丽程度和声音一起选

华丽可以来自高窗、墙裙、灯具和光的层次。桌面一律留给实际用餐。先在同一个房间换一盏灯、一段墙面和一段原创音乐，比较整体气质，再决定要不要做全套家具。

| 场景 | 主景与色彩 | 原创配乐方向 | 听得见的生活 |
|---|---|---|---|
| 清晨面包房 | 浅木格窗、亚麻帘，低角度日光 | 轻快的室内小品，钢琴短句、单簧管回答、拨弦点拍 | 烤箱轻响、街边鸟鸣 |
| 雨夜茶室 | 墨绿墙裙、黄铜壁灯、窗外湿路倒影 | 慢板钢琴夜曲，低音大提琴只在句尾进入，乐句间留给雨声 | 门开时雨声近，瓷杯轻碰 |
| 古典小沙龙 | 胡桃木护墙、拱窗、奶油色灰泥线脚 | 古典室内乐，弦乐四重奏轮流接旋律，三拍小步舞曲 | 翻书、地板脚步、远处马路 |
| 华丽月光厅 | 挑高穹顶、孔雀蓝绒帘、窄金边、中央一盏分层水晶吊灯 | 原创管弦圆舞曲，先钢琴与弦乐，再加长笛与竖琴，高潮后退回轻编制 | 开场钟声一次，平时保留轻谈与杯盘声 |
| 森林温室 | 铁艺玻璃顶、沿墙藤蔓、琥珀小灯和窗外萤火 | 木笛、拨弦和木质打击乐，旋律轻盈，留出虫鸣空隙 | 叶片摩擦、远处水声 |
| 雪夜深食堂 | 深木梁、矮壁炉、窗下积雪、门外蓝影 | 毛毡钢琴与柔和中提琴，少量八音盒重现开业旋律 | 炉火、木门、热汤微沸 |

**第一段音乐怎么做。** 0.1.11 保留现有曲目和控制。0.2.15 先做日夜同一短动机的两种配器。0.4.2 做开关门与雨声层。0.7.4 试节庆变奏，后续音乐之夜再试小沙龙和月光厅。使用原创旋律和可交付音源，记住玩家的手动选曲。切场景在乐句边界淡入淡出，付款音效不重启整曲。留一个只听环境音的选项。

**试玩。** 同一角度看普通与华丽两版。吊灯不能挡住脸、路口或气泡，金边不能比食物更抢眼。连续听完几次循环，检查接缝、刺耳高音、开关门叠音和静音恢复。玩家选朴素小店也能完成所有核心经营目标。

<a id="recipe-path"></a>

### 翻开 Cookbook · 这道菜在哪做，还缺什么

**厨具用途与价格分开。** 菜卡显示实际需要的厨具或工序。单独改变商品的定价 Class 不会解锁菜品、加快烹饪或改变熟练度。

**以下为分步试玩提案。** 食材负责学会，厨具负责做出，Menu 决定今天卖什么。拿走最后一台相符厨具时，保留 Cookbook 的学习记录与熟练度，提示暂停接新单。忙碌中的厨具先完成交接再收纳。重新放回即可恢复供应资格，无需重学。暂时排队和店里缺少相应厨具 要显示不同原因。

| 首试版本 | 厨具或工序示例（待定） | 菜品与研发样本 | 玩家如何验证 |
|---|---|---|---|
| 0.1.13 | 现有炉灶 | 青蔬浓汤、香草焖饭、番茄烩饭起步已会 | 先试三选二。把烩饭换成汤，跟完一份旧订单和一份新订单 |
| 0.1.14 | 同一炉灶 | 香草蘑菇汤需要蘑菇、香草 | 香草已会时只缺蘑菇，拿到后研究一次即可供应 |
| 0.1.15 | 同一炉灶 | 汤用蘑菇、牛奶样本试招牌研究 | 先预览碗里会发生什么，再决定是否投入样本 |
| 0.2.1 | 饮品设备 | 先用白水验证接杯、取杯和交付 | 没有新增食谱门槛 |
| 0.2.8 | 烘焙类候选 | 小面包用面粉，后续可试牛奶卷和香草面包 | 先给面粉确定来源，只做一款。用炉灶无法接烘焙单，烤箱也不接汤单 |
| 0.2.8 之后备选 | 蒸制类候选 | 米和蘑菇做菌菇蒸饭 | 只有值得新增蒸笼工序才排期，先不与烘焙一起做 |
| 0.5.1–0.5.2 | 沿用能做意面的类别，归属待定 | Forest Whisper 用意面、蘑菇、牛奶与香草，松露可选 | 先给意面稳定来源，做一次无松露版本，再比较摆盘与顾客反馈 |

**六种首批样本怎么用。** 首轮沿用起步菜已会的设置，番茄用于烩饭研究，胡萝卜用于浓汤，米可投两款饭，香草可投焖饭或蘑菇汤。蘑菇是第一次补缺，牛奶留给汤面的奶油纹。样本只列研发所需的关键材料，不要求每种画出来的配料都有库存。

**一次完整选择。** 固定蘑菇汤，菜卡显示「香草已掌握 · 蘑菇还差 1 份」。教程可直接选，之后试每结算 4–6 单三选一，至少有一项补目标缺口。也可去店外商人处购买。研究前显示库存变化和受益菜品，确认后消耗一份，永久掌握该食材。已经掌握的材料可以再收集用于熟练研究。样本归零后照常出餐。重开存档不重复扣料或发奖励。

<a id="dishware"></a>

### 同一道菜端出来有什么变化

**先做一只碗的三个阶段。** 下表的 Lv. 指菜品熟练度。器皿是可选外观，沿用同一握点、占位和洗碗流程。餐盘随订单上桌，收走后桌面清空。只在菜卡和近景需要时增加细纹。

| 阶段 | 香草蘑菇汤 | 米饭类对照 | 玩家看得见的反馈 |
|---|---|---|---|
| 0.1.15 · Lv.1 | 奶白双耳陶碗，栗色小把，两片蘑菇 | 低沿浅盘，米饭居中 | 先从侧面认出碗和盘 |
| Lv.2 | 保留原碗，菌片展开，收勺干净 | 饭丘收边，露出一圈盘底 | 制作动作更利落，原料颜色仍看得清 |
| Lv.3 | 细青釉边，汤面一笔奶油弧 | 盘沿一道青线，番茄瓣排成扇形 | 菜卡并排预览前后，解锁招牌小牌供柜顶陈列 |
| 后续 · Lv.4–6 | 保留碗型，先验出餐稳定性，再试烤菇片或香草，Maple 闻香眯眼 | 同盘可选焦脆米粒或嫩叶，客人尝第一口后点头 | 每次只加一个能看见的变化 |
| Lv.7–8 | 森林浓汤分支保留原汤，另选手绘叶纹碗 | 增加宽边白瓷盘，叶纹只占一角 | 老款可自由换回，分支单独核对食材和工序 |
| Lv.9–10 | 出锅前画出叶形奶纹，Daybook 收藏第一碗与今日对照 | 收汁画出弧线，纪念牌刻上菜形 | 纪念牌沿用原记录，避免重复发同一件奖励 |

**验收。** 同机位看出锅、双手捧盘、落桌、吃掉一半、空盘、收走六个时刻。食物逐步减少，碗沿不穿手，尾巴不扫过邻桌。换款后仍能认菜，缩小镜头也能区分满盘和空盘。先做汤，米饭仅作下一轮对照。

<a id="first-garden"></a>

### 0.2.9 · 从厨房往外看，第一块田在哪里

**提案位置。** 默认预览在厨房后墙外侧、靠近侧门的自有露天地块。从厨房窗边能看到菜苗，由侧门绕到田边。以门在下方为例，预留 3×3 格。靠门一排三格全留给通行，后两排左右各放一条 1×2 木框菜畦，中间一格宽的小径直通两畦。先放一畦就能玩，第二畦按需加。入口、公共道路、员工取餐面和未购土地不可占。没有合适空地就让玩家旋转或另选自有空地，保留营业和商人供货。

1. **先种一株。** 固定番茄烩饭的熟练研究，从菜卡跳到菜畦。预览种子成本和收获用途，确认后出现湿土与木牌。
2. **从窗里认出成熟。** 番茄从双叶长到架上红果，胡萝卜从细叶长到橙色根肩露出地面。先试番茄快收少量、胡萝卜慢收较多。离线最多长到本轮成熟，不枯萎，不必反复浇水。
3. **把收成带回厨房。** 点一次采收入研发库存，提示「番茄烩饭可以继续研究」。起步菜已学会，收成用来改摆盘。第二块可以种胡萝卜帮青蔬浓汤，也可继续种番茄。
4. **再测装修与旧档。** 移动菜畦保留作物进度，重复点收获只结算一次。旧餐厅不自动拆墙、开门或扣土地。种植前后各跑一单，检查没有堵住员工和客人。

<a id="art-catalog"></a>

## 实物与衣橱设计册 · 打开一个版本，先知道要画什么

[起步店](#art-starter) · [岗位制服](#art-uniform) · [顾客衣橱与物种](#art-closet) · [食物与餐具](#art-food) · [逐版物件](#art-packs) · [节庆与旅行](#art-season) · [试做顺序](#art-first)

**第一眼应该看见什么？** 站在街上，先认出屋檐下那片微微卷起的叶子和透出暖光的窗。进门看见浅橡木方桌与细边椅。后面一排奶白与鼠尾草绿的柜体上，锅盖在动，水杯能看见，水龙头下的白盘与员工的手分得开。转过身，服务员背后有交叉肩带，清洁工腰侧挂着折好的布。放大才看见木纹与针脚。

**使用范围。** 以下是供选型、画草图与建模的文字提案。除明确引用的既有约定外，名字、颜色、尺寸观感、款式与奖励外观均可在看过同场景样图后修改。沿用[美术规范](art-audio/ART_BIBLE.md)和[几何基准](art-audio/master-geometry.md)，已有成品先复用，不能据此重画已接受的炉灶、改变碰撞、物价、角色技术路线或发布范围。每次只挑一件，其他行保留给下次。

**起步店的共同语言。** 大面用燕麦奶白、浅蜂蜜橡木，较暗的工作面用鼠尾草绿，深可可色压住接缝和鞋底。小面积暖黄留给灯火、纽扣和食物高光。木材用顺着结构走的两三道纹理，搪瓷用一条圆润亮边，金属用短而硬的反光，布面用宽色块和少量褶皱。圆角保留转折，避免每件都变成圆团。叶形只出现在店标、书签、少数扣件上。普通游戏倍率先读大形和用途，细节可以在放大后再出现。

<a id="art-starter"></a>

### 起步店 · 先画清楚同一家店的物品

| 物件与依据 | 轮廓、结构与材质提案 | 玩家最容易看到的动作与易错处 |
|---|---|---|
| Basic 方桌 · [#561](https://github.com/yiyousiow000814/little-leaf/pull/561) | 浅橡木方桌，四角轻磨圆，面板薄，桌沿下有窄一圈较深的围板。四条微收的方腿靠近四角，腿间留空 | 保留方桌角部约束。靠墙、两桌相邻时仍分得出各自桌边，膝盖能进桌下 |
| 配套椅 · 04.04 | 薄木座，两侧细立柱夹一块弧形靠背板，背板下留一道透空。座前沿有一条浅亮边 | 坐下后背板只遮应遮的身体部分，露出的座面可点。椅下不加落地阴影 |
| 素净桌面 · 04.05 | 只保留桌体、木纹与收边，不加任何摆件 | 从空桌到送餐再到收桌，桌面恢复原状 |
| Stove B · [#597](https://github.com/yiyousiow000814/little-leaf/pull/597) | 沿用现有四向炉灶和锅具。画相邻设备时对齐柜体、台面与锅沿三层高度，灰色厨师站位提示独立于柜体 | 从点火、稳火、锅盖动作到一盘出菜连续可读。蒸汽从锅边散开，别漂成隔壁机器在冒烟 |
| Basic 白水机 · [#624](https://github.com/yiyousiow000814/little-leaf/pull/624) | 沿用候选的暖白外壳、鼠尾草绿下柜。上罩内凹形成深色取杯口，短出水嘴朝下，杯底贴实接水托盘 | 看见清水流入透明杯，右手施法将同一只杯移至左掌变出的金属盘。不能多画一只固定杯 |
| Basic Sink 2.1 · [#629](https://github.com/yiyousiow000814/little-leaf/pull/629) | 对照现有候选，保留盆口、工作面与龙头分层。试用较暗的内盆、窄亮盆沿和弯颈金属龙头衬托白盘 | 盘子压在水流下，近侧盆沿遮下半部，手掌擦过盘面；空盆时手臂及时放下 |
| 收银台 · 04.06 | 低矮落地柜，暖木台面略突出，机身是前低后高的奶白楔形。深墨绿显示窗、一颗较大的确认键、一排小键、后侧出纸缝 | 收银员能碰到键，客人看得到显示窗。付款时纸条向上卷出，取下后留空；一笔付款只出一次 |
| Daybook · 店史入口 | 厚而小的圆脊精装本，苔绿色布封、压凹叶纹、米色分层纸边，赭红书签从下沿露出。打开时中缝略陷 | 书角先翘再翻，细小暖金笔迹跟着书写方向出现。最后停在真实记录，允许跳过动画 |
| 有盖餐盘与水杯 | 象牙白浅盘，灰青细边，圆盖有小木钮。水杯上宽下窄，一侧短亮线，液面画成椭圆 | 捧盘时两掌托住盘底，转身时远手、盘沿和近手换层。杯中液面与实际装水阶段一致 |
| 扫帚、擦布与旧档水渍 | 蜂蜜木柄，扇形短刷毛用一圈绿布束起。擦布折成不等长两角。水渍薄而透地板纹理 | 刷毛扫到纸屑或香蕉皮才清除。水渍沿用旧档处理，不新增生成规则 |
| 手动清洁烟雾与金币 | 对照现有清洁效果，保留小团烟雾扩张淡出与原金币造型。金币轮廓、厚边和亮面先从原画取样 | 只在已有奖励事件出现金币，普通清洁不凭空发钱。原速查看烟雾消散后地面与脚部 |
| 窗灯与门牌 | 短黄铜弯臂托一只磨砂乳白灯罩，木质开店牌用两根短绳悬挂，正反两面明暗有别 | 推门时牌子轻摆，夜里光落在门槛；招牌和灯罩不遮入口或顾客提示 |

**同一用途也可以有不同气质。** 同一张桌先保留 Basic。后续单独试“森林木作”的深胡桃木框、浅木拼板与榫接端头；“海盐小馆”的漂白木面、雾蓝横撑与藤编椅背；“雨夜茶室”的窄黄铜包边、墨绿桌面与焦糖色坐垫。先改轮廓或结构中的一处，再看材质。仅换颜色不额外算一款新模型，换风格也不暗增座位、收益或效率。

<a id="art-uniform"></a>

### 四个岗位 · 遮掉白圈也认得出是谁

先复核 0.1.11 的现有外观、岗位装备和动作接触。0.1.18 起逐件试模块化衣服。以下四套是可拆开的搭配提案，厨师服为新草案，旧版被否决的款式不作为标准。岗位必需配件保留，允许选兼容款。白圈仍按现有规则显示，遮圈只用于辨识测试。

| 岗位与第一套 | 头部、上身与正面识别 | 侧面和背面 | 下装、鞋与动作 |
|---|---|---|---|
| 厨师 · 奶油面包房 | 奶白矮蓬厨师帽，帽顶三瓣，帽箍平贴。米白短双排扣外套，斜襟、深绿领巾，袖口上翻 | 后背短褶给肩膀留量，腰间系窄带，侧面仍读得出帽高和卷袖 | 可可色直筒长裤、圆头深色防滑鞋。举臂搅拌时袖口跟肘走，领巾不进锅 |
| 服务员 · 三叶草 | 燕麦色圆领衬衫，鼠尾草绿短围裙，上缘呈缓弧，侧袋露出点单本一角 | 两条宽带在背后交叉，腰后扁结偏一侧，避开尾根。侧面保留短围裙的前后落差 | 炭棕收脚长裤、栗色系带鞋。点单时拿出现有设备，双手托盘时胸前没有悬空道具 |
| 清洁工 · 晴空 | 浅蓝卷袖工作衫、靛蓝背带工作裤，方胸袋和一枚大扣。腰侧折一块奶黄擦布 | H 形背带与服务员交叉带区分。侧袋在外侧，扫帚仅工作时出现 | 长裤裤脚卷一折，低筒胶靴有浅色包边。洗碗时袖口高于盆沿，扫地时布角不穿腿 |
| 收银员 · 栗子 | 米色小翻领、栗色短马甲、两颗黄铜扣和小领结。前襟下缘开浅 V | 背面一条横向调节带，侧面露出衬衣下摆，胸牌靠一边 | 墨棕直筒长裤、黑巧色便鞋。按键和递小票时手腕露出来，纸不穿过袖口 |

**每次只增加一个可换部件。** 首轮先做服务员短围裙的正、侧、背与斜向，试站立、八向走路、转身、点单、捧盘、放盘。第二步才试替换围裙颜色。厨师帽、清洁工背带、收银员马甲各自独立制作。后续可以试面包师条纹围裙、茶室斜襟短褂、冬日针织背心。每款沿用岗位识别和手部接触，预览取消后还原原装。

<a id="art-closet"></a>

### 顾客衣橱 · 从一只狐狸做起

**Maple 的日常搭配。** 橙红毛色、浅奶油脸颊和尾尖保持可认。穿一件短到腰线的燕麦色针织开衫，圆木扣，内搭浅杏衬衣，配深苔绿长裤与栗色圆鞋。雨天候选为芥末黄短雨披、宽帽檐和深绿小雨靴。进门收伞后仍看得出原来的耳形和尾巴。第 30 天带来的朋友可穿雾蓝条纹衫和背带裤，在同一桌远看也能分清。以上仅作造型试案，不能覆盖已保存的顾客外观。

| 分件 | 先做的轮廓 | 以后每次可独立加一件 | 试穿时特别看 |
|---|---|---|---|
| 上衣 | 圆领短袖，肩线清楚，袖口有窄边 | 水手领条纹衫、宽松连帽衫、灯笼袖小衫 | 端杯和举手时肩袖连续 |
| 外衣 | 短开衫，下摆两侧小开衩 | 牛角扣大衣、拼色雨披、绗缝背心 | 坐下不盖住整张椅面，帽子不吞耳朵 |
| 下装 | 直筒裤和小 A 字裙分别打样 | 卷边短裤、背带长裤、两道大褶的百褶裙 | 分腿走时看得清步幅，裙摆在座面上收住 |
| 袜与鞋 | 奶白短袜配圆头便鞋 | 条纹长袜、搭扣鞋、帆布鞋、雨靴 | 裤脚压住鞋口，脚底贴地，不多画一层脚掌 |
| 帽饰 | 短檐贝雷帽，偏一侧留耳位 | 小草帽、针织帽、软发带、平贴花形发夹 | 侧转时帽带在耳根后，发夹不竖成第三只耳 |
| 面饰 | 细圆框眼镜，两侧短镜腿 | 半框眼镜、小雀斑贴、窄围巾 | 镜片不挡眼神，侧面镜腿贴头不悬空 |
| 背饰 | 低矮扁蝴蝶结，结心贴背 | 斜肩小邮包、布面双肩包、小斗篷 | 转身时斜带、袖子、包体和尾巴按前后关系换层 |

**物种适配先看六个最容易穿模的位置。** 兔子为长耳与耳垂留开口，狐狸检查尖耳和蓬尾，熊检查圆耳与宽肩，猫检查三角耳和细长尾，狗检查垂耳与镜腿，小熊猫检查宽脸和粗环尾。先在一只角色上验证设计，再一次适配一种体型。衣裤、裙装和配色可自由搭配，外观选择不限定岗位。换装、转向、坐下与重开后要认得出同一个人。

<a id="art-food"></a>

### 从厨房到餐桌 · 食物本身就能认出菜名

| 首次试做 | 料理与容器 | 轮廓、颜色与最值得做的变化 |
|---|---|---|
| 0.1.13 | 青蔬浓汤 · 宽口白瓷碗 | 浅豆绿汤面、偏心的奶油弧线、两粒金黄面包丁。汤面低于碗沿，喝完露出浅色碗底 |
| 0.1.13 | 香草焖饭 · 浅青椭圆盘 | 米白矮圆饭丘，顶上一对深绿香草叶，几颗烤黄小粒。侧面读得到饭丘高度 |
| 0.1.13 | 番茄烩饭 · 奶白浅口盘 | 砖红色低而宽的烩饭，露出两块番茄瓣和一片叶。与焖饭靠体块和色相同时区分 |
| 0.1.14 | 香草蘑菇汤 · 双耳陶碗 | 栗色小耳把，浅褐汤面，两片蘑菇切面露出深色菌褶。让 Maple 认出的招牌版本再添奶油纹 |
| 0.1.15 | 招牌展示 · 木底纪念牌 | 窄木座托一枚凸起的汤碗剪影，碗上两道蒸汽。远看认得是哪道菜，近看才见刻字 |
| 0.2.8 候选 | 小面包 · 烤盘与藤篮 | 生面团是浅色圆团，烤好呈三道斜切口的金黄椭圆，掰开露米白内芯。先做一只，篮布以后补 |
| 0.4.4 后续 | 草莓蛋糕 · 花边小碟 | 三角切片、两层奶油夹心、顶上一颗半切草莓。叉子从尖角挖走第一口，碟上只剩少许碎屑 |
| 0.5.1–2 | Forest Whisper · 白瓷大盘 | 奶油意面绕成松卷，扇形蘑菇片、深色松露薄片和嫩绿香草各占一个清楚的位置。去掉松露后仍能识别原菜 |

**食材先做六个好认的外形。** 番茄扁圆带星形绿蒂，胡萝卜长锥带短叶，米用开口小布袋露出白粒，香草用三叶短枝，蘑菇用栗色圆伞配短粗柄，牛奶用白肚玻璃瓶配蓝封口。先画菜单里的小图，再按需要加商摊实物。缩小后只看剪影也要区分牛奶和透明饮用水。

**一道菜的交付顺序。** 先画静止上桌的主形，再看菜单大图和小图，最后按真实服务流程补托盘、开盖、吃到一半和收盘。共用的盘底、杯子和盖子沿用同一套接触点。菜单大图可多画配料，不能把只在插画里出现的摆设算为玩家已经拥有的家具。

<a id="art-packs"></a>

### 从小版本找到第一件实物

同一行出现多件时，按从左到右依次试做。标明复用的版本可以零新增美术。每个大版本只检查旧物能否组合使用。对应[逐版清单](#solo-checklist)中的玩法，选中一行即可开始，不必先画完整套。

| 小版本 | 首件与可见设计 | 后续单件或检查场景 |
|---|---|---|
| 0.1.10 / 10a | 复用原店门牌和桌椅 | 用旧档辨别物件是否缺失，保留原有样式 |
| 0.1.11 | 从[起步店](#art-starter)挑一件未完成的工作台或收银机 | 逐件验收工作面、旋转、点选和遮挡，人物沿用既定版本范围 |
| 0.1.12 | 复用方桌和椅子，购买预览把真正增加的座位完整露出来 | 对照同价位装饰，避免凭空做出效率升级外观 |
| 0.1.13–15 | 依[料理表](#art-food)先一碗汤、再一盘饭、再食材与纪念牌 | Cookbook 候选为米色活页册和侧边食材标签，与绿布 Daybook 区分 |
| 0.1.16 | 复用等菜时钟、橙色路障和生气面孔的现有气泡 | 只在对应客人头上辨认，不能用新图遮住耳朵或门洞 |
| 0.1.17 | 同一盆植物在商店画完整轮廓，收纳时复用同角度缩图 | 看得到陶盆与叶冠，不能只靠文字分清相似商品 |
| 0.1.18 | 浅木错缝地板，宽木板配窄暗缝；首件换装试交叉带短围裙 | 第二块试奶油色小方砖，边缘一排雾绿线，检查铺满后是否太花 |
| 0.1.19 | 复用原有土地边界，未确认区域用稀疏角标显示真实边角 | 扩地后角标消失，地板花纹可延续 |
| 0.1.20–21 | 香草展示架用两层阶梯木板托三只矮陶盆；另一项复用招牌牌面 | 0.1.21 只回看上述成果，不强加新奖品 |
| 0.2.1 | 双格饮品机，左侧圆筒储罐、右侧深凹取杯口，下部同高落地柜 | 长边与短边一眼分清，旋转后仍能找到取杯处 |
| 0.2.2 | 细立柱木椅先独立；第二把试弧形藤编靠背与棉麻坐垫 | 换椅不改桌面；坐垫高度按同一坐姿复核 |
| 0.2.3 | 木底纪念牌与低矮奖杯；柜顶留出完整平面 | 杯身双耳、深色窄底，明确哪个部件贴在支撑面 |
| 0.2.4 | 雾绿卡座用两块宽软垫、圆角靠背和深木底座 | L 形转角用一块连续靠垫；低围栏两道横木和短端柱 |
| 0.2.5 | 三段壁纸画一条横向蔓藤，中段开花，两侧叶片收小 | 单段补片只留小叶和连续底线，绕窗时不切断主花 |
| 0.2.6 | 蜂蜜木窄框门，上半扇玻璃，下半扇实木，弯黄铜把手 | 门轴侧留可见厚度，开门后能看清门槛 |
| 0.2.7 | 浅色隔间门，圆形空闲与占用标记用不同图形 | 壁挂圆角小盆、椭圆镜和短毛巾架分次做；遮挡完整 |
| 0.2.8 | 候选小烤箱，方机身嵌拱形深色炉口，横向隔热把手 | 先做烤盘滑进滑出的深度，炉内光只在工作时亮 |
| 0.2.9 | 木框矮菜畦，深土分垄，斜插一块叶形标牌 | 幼苗两叶、成熟叶冠、收获后土面三态，不能只换颜色 |
| 0.2.10 | 窄边木陈列柜，两层搁板，墙侧有浅色背板 | 先放已有奖牌，玻璃仅用短高光，不能挡住收藏本身 |
| 0.2.11 | 候选街机上大下窄，微斜屏幕、单摇杆、两颗按钮 | 屏内用原创发芽小动画。整件暂缓，重启需有独立使用场景 |
| 0.2.12 | 小石池以圆角浅石围边，中心一片睡莲与两道水纹 | 先看水面层次，之后才考虑细水柱 |
| 0.2.13 | 复用真实店面缩图对照春日花窗与圣诞暖屋 | 两张图用相同镜头和尺度，避免手绘预览与实店不符 |
| 0.2.14 | 公交站用弧顶雨棚、细柱和木长凳；车身圆角，宽前窗 | 先修路缘接缝，再看停靠和驶离；保留人行道净空 |
| 0.2.15 | 先用一盏磨砂窗灯；再试低垂的半球搪瓷吊灯 | 灯内暖白、灯罩外侧深绿，光域跟实际位置和窗墙变化 |
| 0.3.1–2 | Maple 日常装和窗边桌；经营路线各复用一种桌椅搭配 | 午市快餐露出易擦木面，慢食店先靠器皿和桌距区分 |
| 0.3.3–4 | 初访页左侧保留当时店景，右下角一枚小座位印记 | 翻回旧页只读旧记录，书签不要盖住日期 |
| 0.3.5–6 | 小围裙形入职别针；米色毛边明信片印一枚蘑菇汤邮戳 | 别针可放在纪念页，避免遮住岗位配件。卡片背面留手写空间 |
| 0.4.1–2 | 透明窗滴有短尾，檐滴在最低处聚成一粒后落下 | 门开时雨声变化，声音这一步无需新物品 |
| 0.4.3–4 | 复用双耳汤碗，汤面从接近碗沿降到只露浅色残汤 | 先做吹汤和半碗，别让碗本身一起缩小 |
| 0.4.5–6 | 复用原始照片；入册时用两枚斜角纸贴和一行日期 | 纸贴只出现在相册，不烘进原始照片 |
| 0.5.1–3 | 自创菜沿用白瓷盘；留言簿用横向砖红软皮本与铅笔环 | 与 Cookbook、Daybook 并排，凭开本和轮廓认出三本书 |
| 0.5.4–5 | 悬挑木牌切出卷叶外形；画家带细框画板和斑点调色盘 | 同一叶形缩到杯套仍清楚；画框内保留来访当天的店貌 |
| 0.6.1–3 | 赤陶盆宽沿、短底，雏菊先花苞再开花。蓝蝶上翼大、下翼短 | 普通蝶先试奶黄圆翼，稀有蝶靠翼形与色带同时区分 |
| 0.6.4–5 | 店猫试白袜虎斑，尾尖向内勾；图鉴角落留一枚爪印 | 趴下像一团软面包，起身后露出四只白脚，不挤占座位 |
| 0.7.1–2 | Maple 与雾蓝背带裤朋友，沿用现有菜单与汤碗 | 同桌靠近时仍能辨认两双手，推荐动作指向实际在售菜 |
| 0.7.3–4 | 琥珀色扇叶、短柄提灯与透明薄荷冻 | 微光避开脸部，降动态时灯仍看得清 |
| 0.7.5–6 | 矮圆生日蛋糕，一圈奶油峰、一根条纹蜡烛；周年画用旧木窄框 | 合照先看人脸，蜡烛不遮住客人。画中只出现旧店当时的物件 |

<a id="art-season"></a>

### 节庆与旅行 · 先做一件，也能带回一段记忆

每一行是一组可拆选的设计，不要求活动首发就画齐服装、家具与食物。第一件优先挑在普通营业中也能继续用的物件。统一适配起步店的尺度，用材质、外轮廓和穿法体现地域，不靠整套滤色。

| 节庆 | 一件可穿的东西 | 一件可摆的东西与搭配食物 |
|---|---|---|
| 萤火虫之夜 | 深蓝短披肩，边缘三颗不规则浅黄绣点 | 细藤把手的磨砂小灯笼，旁边一碟薄荷冻 |
| 森林丰收节 | 铁锈红大格围裙，斜插一片麦穗 | 麦穗编的椭圆花环，搭配矮胖南瓜汤盅 |
| 樱花季 | 粉白交领短外衣，腰侧一片折花结 | 淡粉釉茶壶配白瓷把手，低矮茶杯露出花瓣 |
| 雨季咖啡节 | 蜡黄短雨衣与深绿胶靴，帽沿向外翻 | 镂空竖条伞架，杯身一枚浅蓝雨滴 |
| 月光晚宴 | 午夜蓝短马甲，偏襟一枚弯月胸针 | 单枝弧形烛台与月牙形甜点，避开脸部高度 |
| 冬日市集 | 砖红罗纹围巾，短流苏收在胸前 | 木摊斜顶覆一条薄雪，热可可杯有厚实耳把 |
| 餐厅周年庆 | 老员工原制服加一枚小叶别针，保留第一套衣服 | 浅木合照框，周年蛋糕上用第一天的店标 |

| 旅行地区 | 可单独试做的穿搭 | 可以带回店里的一件实物 |
|---|---|---|
| 森林小镇 | 苔绿背心配橡果扣 | 蜂蜜罐扎格纹布盖，罐身透琥珀色 |
| 海边小镇 | 雾蓝水手领配白滚边 | 扇贝形浅碟，外侧有放射状浅沟 |
| 雪山村庄 | 奶油色粗针织背心与护耳帽 | 小型石砌壁炉，拱口内有两根交叉木柴 |
| 樱花小镇 | 靛蓝短褂和花瓣形平发夹 | 低矮抹茶碗，釉色由灰绿过渡到米白 |
| 热带岛屿 | 宽檐草帽与短袖叶纹衬衣 | 环形藤编靠背椅，中间透空，座垫象牙白 |
| 欧洲旧城区 | 咖啡色贝雷帽、细条纹烘焙围裙 | 圆肚铜咖啡壶，细弯壶嘴和深木把 |
| 沙漠绿洲 | 沙色宽松长衫、青绿窄腰带 | 短流苏地毯，中央一枚大菱形，边缘两道细纹 |
| 精灵森林 | 叶片叠领和半透明短纱披肩 | 夜光蕨盆，只有叶尖发光，白天保留清楚叶脉 |
| 云端城市 | 云朵弧边短斗篷与银色扣 | 悬吊式白瓷风铃，三片长短不同的垂片 |

**其余远期轮次也先有一件实物。** 临街经营先做锥形纸杯、深色压盖和有卷叶标记的牛皮纸杯套。庭院先做细木格栅下的一把弧背藤椅。小镇花店先试斜放的镀锌花桶和一束牛皮纸包花。分享先做一张背面分为留言区和邮戳区的卡片，私人页不入镜。世界记忆复用初访时的服装、旧桌、原画和两只汤碗，保留它们随年月变化的痕迹。

<a id="art-first"></a>

### 单人美术顺序 · 做完一件就能停

**第一件建议选收银机。** 先复用现有柜体与付款流程，画一版楔形机身、显示窗和按键。用当前桌椅、员工和顾客作比例参照，从四个方向看收银员能否自然碰到确认键。只在这一版通过后，再单独试小票卷出、撕下和递交。第一件衣服则从服务员短围裙开始，不与收银机绑在同一版。

| 这一步 | 只需回答的问题 |
|---|---|
| 选款 | 当前已有原画、候选或已接受版本吗？记录来源和准备保留的特征，只改一个明确问题 |
| 大形 | 原尺寸、同一相机下，去掉花纹还能认出用途和前后吗？先画正面、侧面和背面，物件复核四向，穿戴件再补斜向 |
| 接触 | 标清地面、握点、坐面、台面、开口或衣服连接处。标准单格按俯视外包尺寸检查，椅子等沿用例外。不得为了占满格子把空隙画实 |
| 配色 | 压到正常游戏大小，放到同一店面与相邻物比较。白盘配深内盆，白衣与浅毛用接缝或明暗分层。旋转柜体时光源留在房间里 |
| 入戏 | 只选一个完整动作，用真实游戏的前后画面对照。另看透明处点选、遮挡、暂停、换装取消或收纳重开中与它有关的部分 |
| 留档 | 在现有 PR 附可编辑源、实际用途、对照图和未通过项。草图、已选造型、已接入、玩家验收、已发布分别记录。没有证据的状态留空 |

**后续每增加一件时，在对应小版本补一行。** 写清“物件名 / 玩家从哪里看到它 / 一眼认得的轮廓 / 主材质和点色 / 正侧背与动作变化 / 与谁接触 / 本次先做哪一处”。一件一行即可，不另建一份需要同步维护的进度表。

<a id="content-atlas"></a>

## 内容图鉴 · 从一个小版本挑一件来做

[商品](#atlas-shop) · [经营账](#atlas-money) · [食谱](#atlas-food) · [居民](#atlas-people) · [系列造型](#atlas-style) · [配乐](#atlas-score) · [小镇](#atlas-world) · [返回逐版清单](#solo-checklist)

**使用方法。** 先找当前版本，挑一行里最小的一件。比如 0.1.14 只跟一碗汤，从缺蘑菇到上桌，先不画后面的烤箱。版本表示最早可借用的场景，后续例子可以单独发，也可以删去。这里的候选价格、菜名、数值、人物故事和曲目都是设计草案。既有批准项和旧档权益保持原样。

<a id="atlas-shop"></a>

### 商品 · 打开商店时能比较什么

[六档规则](#pricing-class)适用于商品定价。下表用[离线样本](../tests/fixtures/economy-basic.json)里的桌椅套组 300、炉灶 150、灯 200 作为 B。短围裙暂用假设 B = 100。数字均为金币，T2–T5 选取区间内试算点，未经过材质、成本和购买力审核。套组按一套计价，0.2.2 拆卖时另核算桌和椅，不能把套价各收一次。

| 档位 | 桌椅套组 | 炉灶 | 灯具 | 短围裙 |
|---|---|---|---|---|
| T1 Basic · 基准 | 浅橡木方桌配直背椅 300 | 奶白炉灶 150 | 乳白罩灯 200 | 本白交叉带 100 |
| T2 Standard · 试算 | 森林榫接桌配弧背椅 450 | 青釉铸铁炉 225 | 木框折纸灯 300 | 靛蓝双袋 150 |
| T3 Advanced · 试算 | 海盐漂木桌配藤椅 900 | 蓝砖拱脚炉 450 | 波纹玻璃灯 600 | 双层细格 300 |
| T4 Premium · 试算 | 雨夜铜边桌配软椅 1,800 | 墨绿搪瓷铜把炉 900 | 黄铜双臂灯 1,200 | 斜裁缎边 600 |
| T5 Luxury · 试算 | 月光拼木桌配绒椅 3,600 | 象牙釉嵌边炉 1,800 | 分层水晶灯 2,400 | 手绣月桂 1,200 |
| T6 Special / Limited · 待定价 | 周年桌椅，刻年轮于椅背 | 丰收节麦穗浮雕炉门 | 萤火节叶脉灯 | 初次开店纪念围裙，内侧绣日期 |

**分批拿取。** 0.1.12 看一套桌椅，0.1.17 核对收纳和实付成本，0.1.18 试一件围裙，0.2.15 点亮一盏灯。先在同一场景比较两款。炉灶款式保持工作面与菜谱一致。T6 先在 0.7.4 预览叶脉灯，获取方式、复刻和售价分开决定。未确定时不显示伪造原价、倒计时或限量数字。

**其他可复用基准。** 饮品机 300、水槽 250、柜台 90、垃圾桶 35、植物 300、书架 200、地毯 350、隔断 550、暖橡木地板每格 5。旧款 Cottage、Retro、Refined 和两种非基础地板沿用[待审记录](development/product-pricing.md)，不由价格反推档位。商店预览显示单位、占地、功能、已有数量和购买后余额。免费换装、撤销或恢复已拥有物品不应重复收费。

<a id="atlas-money"></a>

### 经营账 · 多摆一张桌，真的值得吗

**先分清口径。** 桌椅 280 是早期记录，300 是离线样本，600 是另一组价格实验。每轮只选一套口径，记录版本、初始余额、价格表、员工和布局。实测前从当次游戏目录读取售价。按整单 200、初始合计工资每游戏分钟 50 演算，饮品随餐，不重复收款。

| 首试 | 具体试法 | 看什么结果 |
|---|---|---|
| 0.1.12 开店 | 1,200 开局，测试预留 600。买 300 套组和 200 灯后剩 700，再买 150 炉灶只剩 550 | 玩家能预见后果。预留额只用来评估，不能擅自锁住余额 |
| 0.1.14 研发 | 同一份蘑菇分别走目标奖励和商人。试价 100，与留钱买灯比较 | 记录省下几单、提前多久学会、是否挤掉工资。若只能靠买，先修免费途径 |
| 0.1.19 扩地 | 用各档真实净收入对照 4,000 与 6,000 两个实验价 | 若净收入每游戏分钟 30，分别需约 134 和 200 分钟从零攒足。只作算例，另记真实等待 |
| 0.1.21 首小时 | 同种子各跑原布局、加座、缩短取餐路线，保留一次中途离开再返回 | 对比完成单、放弃单、等待、欠薪和最低余额。占座增加但订单没增加时查瓶颈 |
| 0.3.2 成熟店 | 同额预算分别布置快餐店和收藏店，比较五个游戏小时 | 分开记录经营净收入和一次性消费。观察玩家是否还愿意保留慢菜与熟客座位 |
| 0.7.6 富有档 | 给一份买得起全部常规款的测试档，允许做周年布置、收藏一套制服或重拍开业照 | 记录玩家主动挑了什么和下次想做什么。保留不花钱的回忆路线，不以强制折旧消耗财富 |

**手算回归例。** 10 游戏分钟内结算 4 单，收入 800，应计工资 500，无其他经常开支，经营净收入 300。若另购灯 200，工资付清后现金净增 100。同期只做 2 单会亏 100。欠薪记入费用，后续补发只影响现金，避免重复计费。新增座位的回本时间用实付价除以每分钟新增经营净收入，增量不为正时显示「本轮未见回本」，不许拿总流水代替增量。

<a id="atlas-food"></a>

### 食谱 · 从研发卡跟到空盘

**候选厨房表。** 秒数只计工序，另测排队、端送和吃完的时间。堂食各行先按每份完整订单 200 金币比较，经验为每单基础值。食材列只列研发关键项。起步菜已会，其他按[食材路径](#recipe-path)一次掌握。先保留两道在售菜做对照。

| 首次可试 | 菜名 | 关键样本与获得方式 | 工序 · 秒 / 经验 | 端上桌与吃到一半 |
|---|---|---|---|---|
| 0.1.13 | 青蔬浓汤 | 胡萝卜、香草，起步 | 炉灶煮 45 / 5 | 白碗青汤，半碗露出内沿 |
| 0.1.13 | 香草焖饭 | 米、香草，起步 | 炉灶焖 49.5 / 6 | 浅青盘圆饭丘，先缺近侧一角 |
| 0.1.13 | 番茄烩饭 | 番茄、米，起步 | 炉灶烩 54 / 7 | 奶白盘、红酱扇面，吃后留一道酱痕 |
| 0.1.14 | 香草蘑菇汤 | 目标奖励选蘑菇，沿用香草 | 炉灶煮 50 / 6 | 双耳碗两片菌菇，半碗剩一片 |
| 0.2.8 | 麦香小面包 | 商人常备面粉 | 烤箱烤 55 / 7 | 三道斜口，掰开露出白芯 |
| 烘焙后续 | 牛奶卷 | 面粉、牛奶，目标可选 | 烤箱烤 60 / 8 | 两个相连的圆卷，剩一个 |
| 烘焙后续 | 香草脆片 | 面粉、香草，复用已学材料 | 烤箱烤 40 / 4 | 绿点薄片，半份剩两片 |
| 蒸制原型 | 菌菇蒸饭 | 米、蘑菇，先验证蒸制需求 | 蒸笼蒸 55 / 7 | 深碗米粒分明，露出底层菌菇 |
| 0.5.1–2 | Forest Whisper | 商人供意面，蘑菇、牛奶、香草，松露可选 | 炉灶拌煮 60 / 8 | 白盘松卷，吃完半圈露出浅色酱汁 |
| 0.7.4 | 萤火薄荷冻 | 活动试吃给薄荷和凝冻粉，重演可补 | 冷制台定型 40 / 4 | 透明浅碟，半份露出叶形底纹 |
| 丰收节 | 烤南瓜浓汤 | 节庆目标或商人补南瓜，牛奶 | 预烤南瓜泥入锅 50 / 6 | 橙色汤面，奶纹随液面下降 |

**饮品结算的三个例子。** 白水随餐，0.2.1 只看接杯与交付。临街 01 单卖咖啡时，试咖啡豆由商人供应，萃取 20 秒、80 金币、2 经验，另建一次付款，不能再收堂食费。旅行 04 的热巧克力先以可可与牛奶在小锅加热 30 秒，带回食谱后由玩家主动加入 Menu，试随餐替换饮品，额外收入与经验均为零，杯内可可线逐渐降低。

**研发与日常供应。** 0.5.1 首次试松露由商人提供一份可选样本，确认试做才扣一次，撤回预览不扣。0.5.2 保存命名与原配方，日常出餐不逐盘扣研发库存。节庆菜没有合适设备时先留在候选表，不为一道菜强制新增厨房系统。

**第一次招牌研究。** 0.1.15 先试蘑菇汤。成功结算 8 份后投入蘑菇样本 1，Lv.2 经验由 6 到 7。累计 24 份后试牛奶样本 1，Lv.3 到 8，出现奶油纹。两次都先确认，取消不扣，读档后可继续。Maple 的专属反应留到熟客阶段。[餐具变化](#dishware)按菜品熟练度逐步试，收费与厨具保持不变。

<a id="atlas-people"></a>

### 居民 · 同桌吃饭，反应各不相同

接续[造型与穿着](#cast-families)。比例供同镜头草图试排，以现有狐狸脚底到头顶为 1，耳、角、翼、帽另测。沿用六种动物现有体型并按几何证据复核。新比例不覆盖几何数据，先验门高、眼线、坐面、握杯和邻座空间。喜好属于这个人，换衣或换岗后仍认得他。

| 首次对照场景 | 居民与体态 | 性格和偏好 | 平时的小动作 → 这一次为什么不同 |
|---|---|---|---|
| 0.3.1 窗边 | 狐狸 Maple · 1 | 慢热，爱雨窗和蘑菇汤 | 尾尖绕椅脚 → 认出汤，眯眼轻笑，尾尖扫一下 |
| 第二位熟客 | 兔子米粒 · 长耳 | 赶时间，爱靠门吃脆片 | 轻点脚尖 → 同伴进门便停下挥手 |
| 0.4.3 热汤 | 熊松饼 · 宽掌 | 细心，喜欢汤稍凉 | 两掌虚扶碗 → 先吹气再小口尝 |
| 0.4.5 光影 | 猫墨墨 · 长尾 | 爱静，挑暖光位 | 尾巴贴椅侧 → 云遮阳时慢眨眼 |
| 0.7.1 同行 | 狗麦克 · 垂耳 | 爱交谈，常等朋友 | 望门 → 看见同行者时转身短摆尾 |
| 0.7.3 秋窗 | 小熊猫栗卷 · 环尾 | 收藏家，喜欢秋叶 | 理袖口 → 看到叶子沿窗滑下，视线跟到底 |
| 0.1.11 开业 → 旧城钟铺 | 人类安禾 · 1.03 | 守时，爱安静的咖啡角 | 看怀表 → 朋友迟到仍先笑着招手 |
| 0.1.11 开业 → 林间秋景 | 林地精灵莉榛 · 1.06 | 好奇，喜欢香草 | 拢发 → 听见叶响，目光先转，耳尖随后抬 |
| 雪山村庄 | 山地矮人铜栗 · 0.94，宽肩 | 热心，爱热巧克力 | 推袖口 → 杯子太烫时松手吹气 |
| 菜园采收 | 芽灵豆芽 · 0.92 | 喜光，爱番茄 | 歪头向窗 → 看见红果，嫩叶张开 |
| 雨季回访 | 蘑菇小民榛伞 · 0.96，宽帽 | 害羞，喜欢角落 | 摸挎包 → 进门抖掉水珠，落座收好包 |
| 海边小镇 | 水岸族涟涟 · 1 | 爱听雨，喜欢咸鲜 | 轻拨发梢 → 雨停时收起耳鳍 |
| 邮局来信 | 羽翼族云雀 · 1.02 | 健谈，爱外带 | 护着邮包 → 交信时单翼微张，过门收起 |
| 陶器铺 | 石陶族陶陶 · 0.98 | 讲究手艺，偏爱旧碗 | 摸围巾 → 认出自己做的碗，釉眉弯起 |
| 月光晚宴 | 星灯族微明 · 1 | 安静，认得开店旋律 | 手指点拍 → 熟悉乐句时抬眼，胸扣微亮一次 |

**先把 Maple 做活。** 0.3.1 只认实际吃过的汤，0.4.3 加吹汤，0.7.2 才会向朋友推荐。第一次来不能提前怀旧。老位被占可选别处，菜单撤汤仍能点餐。端盘、坐下、进食优先于招手和待机。每次事件只响应一次，打断就回到任务姿态，重载不补播。先试目光与尾尖，耳部动作可后补。全店 52 人时检查不同步摆尾、不穿椅、无空踏步，并对比加入反应前后的帧时间。

<a id="atlas-style"></a>

### 系列造型 · 同一扇窗前换六次装

先锁定一张素桌、一把椅子、一扇窗、一名服务员和一碗汤。相同机位、缩放、时间各留一张图。每行只替换一个部件开始。色值仅供试色，风格可以跨定价档位。与[岗位制服](#art-uniform)共用握点、帽位与肩带。

| 最早可试 · 系列 | 主色 / 辅色 / 点色 | 家具结构、墙地与灯 | 制服与一眼可见的验收点 |
|---|---|---|---|
| 0.1.11 基础店 | #E9D4AF / #F6F0E3 / #789479 | 浅木直腿、暖木地板、奶白柜门，漫射光 | 交叉背带，白碗边界与柜门分开 |
| 0.1.18 森林木作 | #674737 / #B9CA99 / #D59850 | 明榫框、弧背椅、错缝木板、纸罩灯 | 苔绿短围裙，背面榫头不穿尾巴 |
| 0.2.2 海盐小馆 | #F3EDDD / #89ACBC / #BA7957 | 漂木横撑、透孔藤背、浅砖、波纹玻璃 | 雾蓝滚边，缩小看藤面不闪烁 |
| 0.4.1 雨夜茶室 | #21483F / #A96543 / #CEA568 | 墨绿墙裙、焦糖椅垫、窄铜边、暖壁灯 | 斜裁围裙，窗外反光不淹没脸 |
| 音乐之夜 · 小沙龙 | #563A32 / #E9DCCA / #855563 | 胡桃木护墙、拱窗、奶油线脚、双臂灯 | 酒红领结，琴凳和宾客通道分开 |
| 月光晚宴 · 月光厅 | #18354C / #3B777D / #DAC28D | 绒帘、拼木地面、拱背椅与水晶吊灯 | 银线袖边，吊灯避开气泡，华丽感来自上方和墙面 |

**交付一件的标准。** 空置、使用、选中和收纳后重摆各看一次。桌面始终不加陈设，服务结束恢复素桌。服装看八向转身和捧盘，家具看各可用朝向。新材质不得改变座位、触达、点选或菜谱。先审一套同场景对照，再决定是否扩整组模型。

<a id="atlas-score"></a>

### 配乐 · 一句旋律陪店开很多年

以下是原创试写任务，曲名暂定。先在 C 大调试一个四音句「E–G–A–G」，以四分、四分、四分、附点二分占两个 3/4 小节。首轮只写八小节，听出开业主题再做整曲。下表速度均按四分音符每分钟计。

| 场景与顺序 | 暂名 · 拍号 / 速度 | 谁接过旋律 | 进出场与循环 |
|---|---|---|---|
| 0.2.15 清晨面包房 | 《第一炉光》3/4 · 96 | 钢琴问，单簧管答，拨弦在弱拍 | 开店引子只响一次，16 小节回到第一句 |
| 0.2.15 黄昏 | 《窗灯亮了》3/4 · 96 | 保留钢琴，换中提琴，撤拨弦 | 与清晨共用小节位置，下一句交接 |
| 0.4.2 雨夜茶室 | 《玻璃上的慢拍》3/4 · 66 | 钢琴夜曲，大提琴接长音 | 雨声单独循环，开门只改变环境音，关门不重播 |
| 0.7.4 森林温室 | 《萤火停一拍》6/8 · 132 | 木笛与拨弦轮流，句尾留虫鸣 | 提灯时加一声木琴，事件结束移除节庆声部 |
| 音乐之夜 · 古典小沙龙 | 《旧城小步舞》3/4 · 108 | 弦乐四重奏，大提琴起步，小提琴应答 | 两段各 16 小节，掌声只在主动谢幕时播放 |
| 华丽月光厅 | 《月下长窗》3/4 · 144 | 圆舞曲，竖琴引入，弦乐展开，长笛收尾 | 8 小节序奏后循环 32 小节，钟声只在开宴时响 |
| 旅行 04 雪夜深食堂 | 《留一杯暖》3/4 · 72 | 毛毡钢琴与中提琴，八音盒重述四音句 | 回家后可在旅行页重听，退出恢复此前选择 |

**听感验收。** 先听三次循环，再连续模拟开门、落杯、付款、停雨和暂停。保留手选曲、静音和仅环境声，自动场景切换只在自动播放下生效。不同速度在句尾淡出再进入，避免两个节拍叠打。结账提示要听得到，连续付款不能盖住整句。记忆 04 读取真实听歌记录，缺记录时让玩家自己挑。

<a id="street-study"></a>

## 站前街 · 从第一天就能看见的世界

[伏笔与个人进度](#story-progress) · [开局三族](#opening-cast) · [人物持续更新](#resident-cycle) · [地区与旅行](#atlas-world)

![雨夜的餐厅窗边，熊厨师为狐狸端汤，街上安禾撑伞看表，远处有一座钟楼](art-audio/concepts/rainy-street.webp)

*《街尾的那盏灯》· 氛围概念图。* 先看到窗里的热汤，再注意街上的人。塔楼在远处，不用镜头推近。将来同一街角可以再拍一次，让玩家自己发现有什么变了。

![餐厅、修钟铺、车站的建筑轮廓，安禾、莉榛、熊厨师和狐狸，以及怀表、邮筒与挂钟](art-audio/concepts/town-study.webp)

*站前街 · 早期造型研究。* 两图均为 Little Leaf 在 2026-12-16 使用图像生成工具制作的原创概念草稿，文档采用 WebP。建筑并排用于比较剪影，人物比例、表针时刻和细节未校准。暂不作为实机画面、正式美术标准或上线承诺。餐桌保持素净，窗外花箱与用餐面分开。

**现在准备。** 先固定三个视线位置，近处是餐厅的叶片招牌，对街是修钟铺，街尾是方形塔楼。人物先核对人类、林地精灵和动物同场。用一只怀表、一块邮筒铭牌、一张长椅试大小。远景只需外轮廓，先不上碰撞、任务箭头或锁定提示。用同一机位比较日间、雨夜与街景变化后的草图。预告可先试灯光、门铃、看表三镜，标明开发中概念画面。没看过预告的玩家在游戏中照样能认识这个地方。

<a id="story-progress"></a>

### 伏笔跟着每份存档走

**小版本决定开发先后。故事看这份存档里发生过什么。** 从现在起，其他章节里标注的版本号仅指素材和功能最早可以制作或验证的时点。玩家不需要安装过某个旧版本、看过预告、达到统一等级或连续签到。正常营业、装修和旅行独立开放，未发现伏笔不会卡住主玩法。

| 先看什么 | 例子 | 怎么安排 |
|---|---|---|
| 个人经历 | 真的招待过安禾、服务过一碗汤、收到过一封信 | 用已发生的事实选择内容。角色在当班时，来客剧情等到下班或下一次合适相遇 |
| 人物关系 | 初见、再次见面、有共同经历 | 初见只露出习惯。共同经历成立后才说「上次」。其他客人的来访次数不替代本人经历 |
| 所处情境 | 手空、靠窗、雨后、安静时段 | 决定怎么演。没有窗、没下雨、关声音或关动态时有普通场景替代 |
| 游玩节奏 | 刚看过一段回忆、正在忙着处理订单 | 决定何时让出空间。只在合适的相遇或动作结束时再试，不按现实时间积压或补播 |
| 内容可用性 | 新故事尚未交付，或玩家跳过多个更新 | 保持最后一个成立的阶段。更新后读取旧事实，从第一个还没经历的节点继续 |

**显眼程度和跨度分开记。** 明显、自然、隐秘描述第一次有多容易被注意到。短线、跨阶段、长期描述要经过多少段经历。一个很明显的车站可以长期留在背景，一次极隐秘的动作也可以下次见面就有回应。普通气氛可以永远没有解答，影响人物故事的关键线索至少有一条常驻替代路径。

| 线索 · 显眼程度 | 什么时候出现 | 怎样再次遇见 | 错过时的独立入口 |
|---|---|---|---|
| 站台与长椅 · 明显、长期 | 第一次看到街尾，能分辨车站和空椅 | 下一次从街口看，长椅像刚有人照料过 | 车站已开放才来的玩家可以看旧站牌照片，正常搭车无需先看照片 |
| 安禾的怀表 · 自然、长期 | 初次空闲时看表，像个守时的普通人 | 实际再遇时，收表前望向街尾。以后同一动作少一拍 | 忙碌、离屏或没窗时改到店门口。初次见面太晚就从他随身带的旧物讲起 |
| 侧门 · 明显、短线 | 玩家第一次查看适合放菜畦的店外空地 | 自己种过以后能从厨房看见新叶 | 没有侧门时由种子袋上的小图说明，允许另选地块或完全不种 |
| 邮筒铭牌 · 自然、跨阶段 | 经过邮筒能看到一块普通黄铜牌 | 第一封真实镇上来信带有相似的图案 | 先收到信就从印记反向认识邮筒，不要求联网、好友或百次来访 |
| 制作者纹样 · 隐秘、长期 | 在旧物近景里自然露出一角 | 另一个地方出现相似纹路，愿意对照的人可自己发现 | 不要求放大或截图。物件售出后可借工坊样本看旧式做法 |
| 旋律里的空拍 · 隐秘、长期 | 在一段安静的曲子里留出一句未完的乐句 | 某次场景变化后出现另一种配器的回应 | 静音玩家能看到人物抬头和摆锤动作。未听过旧曲时可自愿重听 |

### 同一个故事，三种入场方式

- **从开业玩到现在。** 第一次见安禾只看见他摸表。之后在另一次相遇看到他停步。若后续故事尚未制作好，这个动作独立成立。更新后在下一次自然相遇接上，不要求重开新档。
- **很晚才开始玩。** 即使最新版已能直接坐车，玩家仍可先去旅行。回店后第一次见安禾，他可以拿出过去的照片。旧照片说明小镇发生过的事，日记只写「今天第一次听他说起」，不能写玩家亲历过往。
- **回来时已跨过多个版本。** 先恢复旧店、人物与订单。每条故事只找下一次合理机会。先让玩家自己营业，不在登录时连放多段剧情。错过一场雨、一个节庆或一段限时演出，可以在平常营业时听见同一段关键故事。

### 制作和验收 · 每条重要线索留一张记录

每条记录写下固定编号、关联对象、显眼程度、跨度、前置事实、第一次怎样出现、第二次怎样呼应、可替代场景、揭晓后的微小变化和重看入口。开发者另记素材首次交付版本，剧情选择只读存档事实。保留完整谜底的内部设定稿与公开预告分开维护。

**先试一只怀表。** 普通演出只记录「画面呈现过」，不推断玩家已经注意到。看见线索不是剧情门槛。重要对话显示完才记完成。中断后保留机会，明确跳过可稍后回看，选择暂缓不会反复弹出。剧情阶段与奖励领取分开记，重复读档、重看、切换设备后不重复送物品。仅在入座、交付完成、出门或点开旧物等事件判断，避免每帧扫描所有人物。

| 试验档 | 必须能观察到的结果 |
|---|---|
| 新档直接进最新版、旧档跨多版、缺历史字段 | 都有完整入口。缺失事实保持未知，能从一次新的真实相遇继续 |
| 连续几次都没看到怀表、从未下雨、角色改成当班员工 | 不必重新刷早期动作。可从替代场景理解故事，不影响经营 |
| 先揭晓后回看、卖掉旧物、拆掉窗边座位 | 当前世界不倒退，旧景在有出处的回忆中展示，后续对白与真实状态一致 |
| 两条故事同一刻满足、演到一半关闭、重载两次 | 先服务当前订单，选一条合适内容，另一条保留。无重复结算、无永久遗漏 |
| 第一次试玩与知道答案后重看同一镜头 | 初看能理解日常行为，重看能认出前后呼应。若必须看攻略才能懂，补一条自然线索 |

<a id="atlas-world"></a>

### 小镇 · 让客人先把远方带进店里

**故事提案。** 店开在一条通向小车站的街上。清早送货车经过侧门，傍晚修钟铺收起遮棚，旧站停运时，餐厅的窗灯照着街尾。等线路恢复，最晚一班车到站时，窗里的灯还亮着。镇上的人习惯在明信片背面画下当日那一餐。开业时只给一张空白页，等玩家真正招待过谁，再把那一餐写进去。

**先做窗外一条街。** 0.2.14 留出店门、食材摊和站牌的视线。0.3.6 在 Maple 第 100 次真实光临后收到第一张画着旧座位的卡片。0.5.5 画家来时取当日实景。旅行 01–02 只去街角花店，把带回的植物安放在窗台或地面。旅行 03 才开放往返，旅行 04 先完成雪山一站。以下九地共用车票、来信和食谱入口，每次选一地。

| 地方 | 谁带来什么习惯 | 当地的一餐或物件 | 回店后能看见的变化 |
|---|---|---|---|
| 雪山村庄 | 铜栗替晚班车乘客留一杯热饮 | 壁炉边学热巧克力 | 主动上菜单后，杯沿与旅行页出现同款雪线 |
| 森林小镇 | 木匠在交货纸上拓下树纹 | 蜂蜜小面包和榫接椅 | 椅背保留拓纹，面包掰开有一层蜜色 |
| 海边小镇 | 涟涟用贝壳纹记潮时 | 贝壳浅碟盛海鲜饭 | 熟客认出盘纹，回信画出不同潮位 |
| 樱花小镇 | 茶师按花开顺序配茶点 | 抹茶碗配一枚叶形和菓子 | 喝完才看见碗底叶印 |
| 热带岛屿 | 藤匠午后把椅子转向风口 | 椰奶冻与藤背椅 | 端盘停下时奶冻轻颤，座位仍由玩家摆 |
| 欧洲旧城区 | 安禾收工后和邻居听一支小步舞曲 | 铜壶咖啡和钟面杯套 | 临街窗口也能认出旧城杯套 |
| 沙漠绿洲 | 香料商让人闻两种混合香料再选 | 香料烤蔬菜和短流苏地毯 | 自创菜卡记住选过的风味 |
| 精灵森林 | 莉榛把夜行路线绣在披肩上 | 香草茶和夜光蕨 | 日间见叶脉，入夜只亮叶尖 |
| 云端城市 | 云雀把回程日期写在风铃纸条上 | 云朵蒸糕与白瓷风铃 | 门开轻响一次，关闭环境声后只动不响 |

**第一段可玩的故事。** Maple 初访点了汤。后来下雨，它带朋友回来，发现旧桌已经移走。若仍有窗位，就朝窗边看一眼。若没有，便在新座位展开旧照片。若当天不卖汤，朋友改点在售菜。只有确实留下照片和订单时，周年画才把两次真实场景放在一起。缺照片就画今天，未点过汤就沿用真实菜品。老店能改造，记忆也能留下。

<a id="world-art"></a>
## 世界美术与环境设计 · 从餐厅门口看见小镇

[逐版落点](#world-steps) · [站前街概念图](#street-study) · [伏笔按存档推进](#story-progress) · [到店规则](#arrival-policy) · [开发清单](#solo-checklist)

**0.1.11 的目标画面。** 保持原来的等距镜头、人物尺度与柔和的卡通色彩。近处能看到店内的手和盘子，视线沿门口石板越过草边、人行道与有厚度的路缘，抵达有标线的路面和公交站。再远一点能辨出高低错落的屋顶和一座钟楼。客满时新客顺着街道走远，门口仍然畅通。先交付一个连续街段和几层轮廓，后续再逐件做精细店面、居民生活和夜景。

### 一　地图与区域布局

用店门和真实行走路线定位置。近景是玩家能改动的店面与入口，中景是公共人行道、公交站、车道和停车场，远景是镇上其他街道、林缘与山丘。在新店、扩地店和旧大店各拍同角度全景。沿街走过时能分辨进店、继续直行和转入停车场三条路线。背景不得占用未购地、覆盖可购标牌或改变可建格。镜头移到边缘时，道路继续伸出画面，树带与山坡接住空白。

### 二　建筑与店面

以木质门框、奶油色墙面、小招牌和石板入口为基本店面。两侧种低矮绿植，窗户透出员工走动和炉火，保留服务员端盘经过的可见高度。用同一扇门作人物、窗台、檐口与路灯的比例参照。面包店用高低屋脊，花店用条纹遮阳棚，住宅用成组的小窗。只画外观的楼不显示可进入按钮。先用小稿确认剪影，再补材质，最后用正常镜头核验门能开、手能点、桌面不被遮挡。

### 三　道路与公共设施

先铺低对比沥青底色，加入细颗粒、局部色差、车轮轨迹附近的轻微磨损。路缘石分段画顶面、竖面和接缝，车道口逐渐放低接斜坡。沿低处铺排水沟，转角放排水盖，车道留圆井盖。人行道分块，盲缝和路缘缝避免机械地排成一线。补路灯、交通牌、公交专用标线和少量落叶、缝隙杂草。停车场入口要让人行道连续通过，车辆转入时能看出让行关系。

按 11.01–11.07 先在 0.1.11 看一次进站、停靠、驶离，核车道方向、站台白缝、弧顶雨棚、细柱、长椅、站牌与装修隐藏恢复。0.2.14 再把全段标线、排水、站台、真实车路和乘客活动接在一起。站台乘客与餐厅来客分别处理，不产生排餐位的人群。

### 四　自然环境与植被

| 位置 | 画法 | 检查 |
|---|---|---|
| 开阔草地 | 两到三种相近绿色成片交错，疏落短草尖，留安静的大色块 | 拖动镜头看不到棋盘、复制印章或闪烁 |
| 路边、树根与围栏 | 边缘长草，树根和常走处露少量裸土，灌木高低错开 | 土色顺着真实通路，长草不盖脚、不像新道路 |
| 花丛与树下 | 白、黄、淡紫小野花分簇，间留空隙，季节变化时换落叶颜色 | 花丛与可采集食材能分辨，树冠不挡店角 |
| 有风的片刻 | 少数草尖、叶片错时轻摆，偶尔飘一片叶 | 静止时仍有层次，低动态下不依赖摇动传达信息 |

### 五　环境生物与居民生活

先做短小、可独立播放的片段。邮差骑车经过，提着面包的人转过街角，精灵抱着一束花从窗前走过。两位居民在路边交谈后分开，修钟师走过时偶尔抬头看远处的钟楼。公交载客离开后，站棚顶的小鸟跳一下。树荫里的猫打盹，蝴蝶在两簇野花间飞。每次只试一件，远处可以只保留方向和离场结果。普通路人不消耗真实来客名额，不预订桌椅、不生成账单。重回镜头不能重复生成同一人或发放奖励。

### 六　远景、地标与地图边界

从窗边看过去，近处招牌边缘清楚，中段建筑保留屋檐、门窗与色块，远处住宅、树林、小山丘逐层降低对比度。钟楼高出屋脊，换镜头仍能辨方向。道路拐入屋后，林间小径暂时封闭。初期只需接近最终比例的未打磨人物、物件和建筑剪影，可用于构图与预告草稿。预告区分概念画面和实机，并标明尚不可进入的地点。缩到最远、拉到最近、扩到边界都要检查空洞、重复、穿帮和点选。

### 七　环境伏笔与未来区域

**版本决定素材何时可用，玩家的经历决定何时看懂。** 下表是可选演出例子。环境线索可以先出现，正式揭晓跟随该存档的游玩条件。没有看到初遇时可由同地点重现、下一次来访或日记补回。老档已满足条件时补一段短引子，按存档记录已见与已揭晓，不能因跨版本、离线或镜头移开永久错过，也不能重复领奖。

| 早期可见物 | 强弱与初见 | 后续呼应示例 |
|---|---|---|
| 钟楼 | 隐秘，修钟师经过时看一眼 | 与他有过几次交集，再听他讲钟声的故事 |
| 花店遮阳棚 | 明显，抱花的精灵从街角过来 | 第一次布置花坛后联系花商，延伸到花卉、庭院和节日 |
| 蔬菜小货车 | 隐秘，货箱一角露出菜叶 | 首次遇到缺料时认出相同标记，对应食材商与采购 |
| 远处农田 | 明显，小片整齐的田垄 | 玩家实际开始种植时联系菜园和收获 |
| 封闭林径 | 明显，路口留有叶纹 | 与精灵熟悉后再引向森林区域 |
| 公交路线图 | 明显，站牌上有几个地名 | 发现对应目的地后再说明去处与交通 |
| 远方火车 | 隐秘，屋顶后偶尔闪过车窗 | 有过旅行邀请后才引出车站与旅行 |
| 不亮灯的旧建筑 | 隐秘，入夜时只有这一扇窗暗着 | 新居民来访或新店筹备时第一次亮灯 |

### 八　环境性能与低配置设备

复用道路、草地与建筑的静态绘制结果，按块缓存，仅在材质、地块或可见范围变化时更新必要部分。远处优先简化轮廓和绘制层次。对环境人物、生物和摆动分开限制同屏数量，镜头外暂停纯装饰动作。先量出可用余量再定数量。保留真实来客、可交互目标、方向、剧情状态及低动态提示。

同一机器、档案、镜头、随机种子下分别记录环境关闭与开启，覆盖默认小店、52 人混合营业、最大扩地拖动、公交与停车同屏、装修进出和昼夜切换。记录整帧 P50/P95/P99、慢帧、绘制次数、内存及缓存重建，分列原生、Web、纯 CPU 和可取得的 ARM 实测。60 FPS 下留 15% 余量，整帧工作目标约 14.17 ms，所有新增内容共享 max(0, 14.17 − 基线 P95) ms。无余量先处理热点，未测平台留空。保留同尺度前后图，不能靠隐藏客人、降低可读性或让点击错位换性能。

<a id="world-steps"></a>
### 环境任务按小版本分配

一次只做一行中的一个镜头。0.1.11–0.1.21、0.2.14 和 0.2.15 在[逐版清单](#solo-checklist)各有一格。0.2.1–0.2.13 只随原功能检查相邻画面，暂缓项跳过，不另开美术工程。0.2.0 复用首次回访的画面验收，0.3.0 合看店内、街道与夜景。可选伏笔的回收按存档进度，不设版本截止日。

| 版本 | 画面 | 本次怎么试 |
|---|---|---|
| 0.1.11 | 从门口画到对街 | 分四次看沥青与标线、路缘和草地、低灌木、屋顶与钟楼剪影。用同一镜头核白缝、树冠、满座离场、公交方向和帧时间。 |
| 0.1.12 | 餐厅入口 | 摆一块小招牌，接好石板路和两侧绿植。再走一次开门和取消装修，门前不被挡。 |
| 0.1.13 | 街边菜单 | 让一位路人扫一眼真实在售菜单后继续走。换菜后牌面同步，满座不滞留。 |
| 0.1.14 | 送货线索 | 让蔬菜小货车经过，记住箱角标记。没看到也能学菜，不提前开采购或发食材。 |
| 0.1.15 | 花草与小动物 | 先放一簇野花，再分别试站棚小鸟、花间蝴蝶与树荫小猫。切镜头不重复生成。 |
| 0.1.16 | 街坊的反应 | 先试提面包的居民回望店面，再看抱花精灵走过。路人表情与真实顾客的脏桌双图标不混淆。 |
| 0.1.17 | 店外装饰 | 在自有入口旁放一件可收纳物，试放回、取消和卖出，公共道路、坡道及进门路线保持畅通。 |
| 0.1.18 | 店面材质 | 先换一段木窗框，再单试外墙与门槛。取消恢复原色，窗内仍看得清人物与餐盘。 |
| 0.1.19 | 扩地过渡 | 购买相邻地块前后对拍草边、道路和树带，重开验证旧店边界、车位与入口。 |
| 0.1.20 | 地标与收藏 | 先让修钟师抬头看钟楼。试错过后再次看到、重开去重，再把已发现的地标关联收藏记录。 |
| 0.1.21 | 第一阶段验收 | 从开业到首次回访跟拍一段街景，比较小店和扩地存档。能辨店门、车路与地标，远景不抢餐厅焦点。 |
| 0.2.1 | 双格机器 | 窗外看取饮料，检查机身、窗框和托盘遮挡。 |
| 0.2.2 | 独立桌椅 | 移动窗边餐椅，确认散椅不触发候位。 |
| 0.2.3 | 柜顶陈列 | 从街上看奖杯和窗框前后关系。 |
| 0.2.4 | 围栏 | 检查草边与围栏转角，不把公共通路围死。 |
| 0.2.5 | 墙纸 | 检查窗洞与外立面接缝，室内图案不漏到街上。 |
| 0.2.6 | 门扇 | 从街上跟一位客人跨过门槛，开合不扫到招牌。 |
| 0.2.7 | 卫生间 | 核对外墙遮挡与离店动线，厕位预约不生成餐位队列。 |
| 0.2.8 | 面包出炉 | 让视线可达的路人转头一次，再沿人行道走远。 |
| 0.2.9 | 菜园 | 对照远处农田和自有菜畦，只有真实菜畦可以操作。 |
| 0.2.10 | 纪念物 | 核对陈列品与地标记录，重开不重复奖励。 |
| 0.2.11 | 街机暂缓 | 跳过候位场景，店外不留专用队列或占地。 |
| 0.2.12 | 庭院水景 | 可选检查池边、草地与人行道交界的深度和帧时间。 |
| 0.2.13 | 第二套布局 | 切换店面时保留公共街道、路线和已见伏笔。 |
| 0.2.14 | 完整街区 | 接通排水盖、井盖、站牌、灯柱、停车斜坡和街角店面。分次跟拍骑车邮差、交谈后分开的居民、公交乘客与停车来客，核真实流线。 |
| 0.2.15 | 第一盏夜灯 | 从一盏街灯照到一扇暖窗，核室外冷色、窗光外溢、旧楼暗窗和日景恢复。餐具与人物仍清楚，雨景另排。 |

<a id="solo-checklist"></a>

## 逐版开发清单 · 每次只勾一件事

先按[单人开发顺序](#solo-roadmap)选一轮，再打开对应的小版本。这里把每一步拆成可核对的事项，原有详细设计、历史证据和批准范围继续保留。下列空框表示尚未在本清单登记核对结果，不能据此断定功能未实现。已有成果先在当前主线上复核，能用就勾掉，并在对应 PR 留下证据。只完成一项也可以停下。

[0.2.0](#solo-pack-1) · [0.3.0](#solo-pack-2) · [0.4.0](#solo-pack-3) · [0.5.0](#solo-pack-4) · [0.6.0](#solo-pack-5) · [0.7.0](#solo-pack-6) · [0.8.0](#solo-pack-7)

[临街经营](#solo-pack-8) · [空间](#solo-pack-9) · [小镇与旅行](#solo-pack-10) · [分享](#solo-pack-11) · [世界记忆](#solo-pack-12)

**怎样接着做。** 每次在工作的 PR 顶部留一行“当前小版本 / 已验证到哪一步 / 下一次打开哪个场景 / 还有什么没试”。先看现有入口和存档能否复用，再动手。序号内若有两件能分开玩的事，分两次提交。每轮只做当前选择，原计划中另有条件的可选玩法可以跳过并记下原因。

**每次收尾。** 正常走通一次，再试取消、失败或中断。改到持久状态就用测试档保存重开，检查身份、数量、进度和余额。改到画面就在同一尺度看实际游戏，改到性能就复测受影响场景。最后按原版章节复查范围。勾选仅表示该项有证据，玩家认可、合并和发布分别记录。0.3.3 之后按本次冻结的候选顺序保留，重开规划后可调整，五个远期轮次只用本地序号。

<a id="solo-pack-1"></a>

### 0.2.0 · 核心经营

本轮可查　[商品](#atlas-shop) · [经营账](#atlas-money) · [食谱](#atlas-food) · [系列造型](#atlas-style) · [人物登场与回访](#resident-cycle)

用一份可丢弃的小店存档，从开门走到回访。0.1.10 与 10a 只核查继承的能力，已通过的项目附原证据即可。

#### 0.1.10 · 开门基线

**小 · 先核对首次付款。** 依赖新档与教程。素材复用教程。存档核对重开余额不变。后放新手支线。

- [x] 用新档走完开门与教程。
- [x] 让首位客人自行点单、就座、用餐、付款。
- [x] 重开同一测试档核对余额和桌椅。
- [x] **试玩确认**　不开调试快进也能自然收到第一笔钱；沿用已冻结范围。

#### 0.1.10a · 启动与恢复

**中 · 冷启动恢复一单。** 依赖旧档副本。素材复用恢复页。存档核对保留原件与订单。后放新存档功能。

- [x] 复制一份支持的旧档，保留原件。
- [x] 分别试正常启动和中断后恢复。
- [x] 另存后冷启动，核对订单、物件和金额。
- [x] **试玩确认**　读坏档不会以空店覆盖原件；异常先按原恢复章节处理。

#### 0.1.11 · 从炉灶到收桌

**大 · 先验新人物用魔法托盘送一杯水。** 依赖现有服务循环。复用一只杯和一台机器，准备一只西式金属托盘、召盘和两次移杯。重开核对杯子归属和托盘消失。后放额外光效和双格机器。[动作分解与合并证据](#freeze-proof)

- [ ] [环境 · 从门口画到对街](#world-steps)　门口至对街的路面、草地、路缘、绿化与远景轮廓分镜验收，复测点选和帧时间。
- [x] 按下方分步核对取餐、送餐和结算。
- [x] 分别试自动扫地、手动清洁和洗碗。
- [x] 用当前角色、设备和旧订单做暂停与恢复。
- [ ] **试玩确认**　整单只结算一次，画面与任务同步；对照 76 项逐条保留未验范围。

**0.1.11 分次核对**　从下面择一场景开工。分组便于查找，完整要求以[原来的 76 项](#outcomes-011)和[已批准决策](#approved-011-decisions)为准。

- [ ] 01–03 人物。先看一个角色走、转身、坐下的衔接；再一件件试上衣、裤鞋与装备。最后按物种和工种补测，核对老顾客外观。
- [ ] 01.02 [开局多族群](#opening-cast)。用新档实拍三族同场，再换人类和精灵分别任顾客与服务员。核对八向动作、帽发、托盘、入座、旧档身份和 52 人混合营业帧时间。
- [ ] 04 设备。炉灶完成只出现一盘，厨师与取餐员工不争用同一工作面。另一次只试白水机取杯，再另一次只试洗碗槽清空。每件各看四向。
- [ ] 05–07 装修。先点靠墙桌面，再试桌椅缝隙和后方墙面。分别验证拖动、旋转、收纳、撤销、开口与重开。
- [ ] 08–09 [到店](#arrival-policy)。有座正常进、无座沿街离开、有座受阻单独提示。室内外均不候位。脏桌可坐，超时双图标。核对斜走、入座末步、离店绕行、旧档与并发释放。
- [x] 10 服务。分别跟一份订单从炉灶直取到桌、一次清扫到垃圾消失、一次手动清洁到烟雾淡出，员工与玩家同时碰到同一处也只处理一次。
- [ ] 11–12 界面。进入装修后检查车辆隐藏，退出后恢复。再单独检查设置、收件箱、更新、帮助和返回，覆盖窄屏与键盘。
- [ ] 跨系统。分别核查停车、扩地、后台收益和本地存档迁移。每次只用一份测试档验证一个中断点，保留原始副本。

#### 0.1.12 · 第一笔投资

**小 · 对比买一组桌椅前后。** 依赖0.1.11 结算。素材需1张购买卡。存档核对撤销不扣款。后放第二项目标。

- [ ] [环境 · 餐厅入口](#world-steps)　小招牌、入口石板与两侧绿植不阻碍进出。
- [x] 用现有座位显示一套桌椅实际增加的容量。
- [x] 用一次真实购买比较前后接待情况。
- [x] 再给一种可选用途，例如布置角落，写清价格与作用。
- [ ] **试玩确认**　新手能解释为什么买；取消不扣钱，送餐慢时不会误称加座能加速。

#### 0.1.13 · 有限菜单

**中 · 三选二换一次菜单并记录选择理由。** 依赖0.1.12 收支。素材需3张菜图。存档核对旧单仍按原菜结算。后放顾客独立预算。 [消费](#life-step-1)

- [ ] [环境 · 街边菜单](#world-steps)　菜单牌随在售菜变化，观看者自然走开。
- [ ] 先展示青蔬浓汤、香草焖饭、番茄烩饭的图、条件和熟练度。
- [ ] 试两个当班主菜位，换一道后观察新旧单。
- [ ] 分开接入结算经验与有效清洁经验，逐事件防重复。
- [ ] **试玩确认**　已点菜保持原配方，重开仍保留选择；两个槽位可调，等级不重复锁菜。

#### 0.1.14 · 学会新菜

**中 · 补一份蘑菇学会汤。** 依赖0.1.13 菜卡。素材需1碗汤与1个样本图标。存档核对研究只扣一次。后放商人轮换。

- [ ] [环境 · 送货线索](#world-steps)　送货车留下可再次看到的食材线索。
- [ ] 固定香草蘑菇汤，展示缺少的蘑菇或香草。
- [ ] 营业选样本，研究后永久掌握，集齐自动开放。
- [ ] 单独试商人补缺与六种首批食材，取消购买不扣钱。
- [ ] **试玩确认**　样本耗尽仍会做汤，同类厨具菜谱一致，收起最后一台后保留学习记录。

#### 0.1.15 · 第一道招牌菜

**小 · 同一碗汤第一次熟练研究。** 依赖0.1.14 已学菜。素材需1个摆盘差异。存档核对保留累计服务数。后放十级扩展。

- [ ] [环境 · 花草与小动物](#world-steps)　野花与小动物分次出现，切镜头不重复。
- [ ] 为一道菜记录成功服务次数和研究条件。
- [ ] 先完成一次有变化的摆盘升级。
- [ ] 再试第三级与研究另一道菜之间的取舍。
- [ ] **试玩确认**　重读进度不重复消耗，玩家从桌上认出成果；完整十级另扩。

#### 0.1.16 · 看懂服务问题

**小 · 区分缺座与久等。** 依赖0.1.11 等餐事件。素材需2个提示图标。存档核对恢复后不残留错误原因。后放消费偏好提示。 [消费](#life-step-1)

- [ ] [环境 · 街坊的反应](#world-steps)　分清路人回望和真实顾客的情绪提示。
- [x] 先区分无座与有座却进不去。
- [x] 移开障碍，观察同一位客人的提示消失。
- [ ] 再分别试久等、放弃和一次可恢复的口碑反馈。
- [ ] **试玩确认**　只有受影响的客人显示对应原因；改善后下一次来访能反映变化。

#### 0.1.17 · 买、收、放

**中 · 买入收纳再摆同一件，保留物品身份。** 依赖0.1.12 实付成本。素材需1张物品卡。存档核对零成本仍为零。后放历史统计展示。 [工艺](#life-step-4) · [物史](#life-step-7)

- [ ] [环境 · 店外装饰](#world-steps)　入口装饰能收放，保持公共路线畅通。
- [x] 在 Shop 看图选一盆植物，预览并购买。
- [x] 在 Storage 找回并放回同一件，再试取消。
- [x] 分别核对赠品、零成本、旧桌椅组和原购买价。
- [x] **试玩确认**　重新摆放不再收费，取消恢复原店，出售不会连带无关物件。

#### 0.1.18 · 地板与造型

**小 · 预览一种材料再撤销。** 依赖0.1.17 所有权。素材需1块地砖。存档核对原款不丢。后放第二套制服。 [工艺](#life-step-4)

- [ ] [环境 · 店面材质](#world-steps)　外墙窗框换材质和撤销，窗内餐盘仍清晰。
- [ ] 试铺一小块地板，旋转、取消，再提交。
- [ ] 独立调整一组材质配色，保留有效与无效提示。
- [ ] 给一名员工试穿一件衣服，确认和取消分开试。
- [ ] **试玩确认**　小屏能看清纹理，旧配色可恢复，换装后岗位和端盘动作仍可辨认。

#### 0.1.19 · 为座位扩地

**中 · 扩一块地并服务一桌。** 依赖0.1.17 布局。素材需1层地界预览。存档核对旧地块不重收。后放第二次扩张。

- [ ] [环境 · 扩地过渡](#world-steps)　扩地前后道路和草边连贯，旧入口不移位。
- [x] 预览一块相邻土地、费用和可用边界。
- [x] 购买后单独铺地，摆一张桌与椅子。
- [x] 让顾客入座，员工从厨房送到新位置。
- [x] **试玩确认**　拒绝越级或余额不足的操作，重开不重复扣款，旧大店不缩水。

#### 0.1.20 · 永久收藏

**小 · 领一件不可重复的纪念物。** 依赖已确认完成事件。素材需1枚纪念牌。存档核对领奖标记不回滚。后放整套陈列。

- [ ] [环境 · 地标与收藏](#world-steps)　钟楼线索可补看，收藏记录不重复。
- [ ] 分别展示“花园午餐”和“我的招牌角落”的条件与奖励。
- [ ] 任选一个固定，换目标后保留真实进度。
- [ ] 完成后领一次香草展示架或招牌成果，回访查看来源。
- [ ] **试玩确认**　不按隐藏美观分评判，奖励不会重复领；不要求同时完成两项。

#### 0.1.21 · 第一小时与回访

**中 · 短离线后核对余额和最后一单，再用半年测试档复核。** 依赖经营收支与恢复。素材需1张摘要。存档核对后台结算一次。后放久别对白。 [回归](#life-step-10)

- [ ] [环境 · 第一阶段验收](#world-steps)　新店、扩地店和首次回访同镜对照，复核帧时间。
- [ ] 观察前十分钟，先修最让人困惑的一步。
- [ ] 用普通预算走过第一小时并记录第一次停滞。
- [ ] 隔次重开，再换富有档观察玩家主动选择。
- [ ] **试玩确认**　回访无需签到补课；若只剩等待就回到对应小版本修正，不加新货币。

**本轮合起来试玩**　从一桌小店完成一单，用收入改变店面或菜单，固定一个收藏目标。退出再回来，能说出上次做了什么、接下来想做什么。用富有档再试一次，确认还存在花钱以外的选择。

[返回逐版目录](#solo-checklist)

<a id="solo-pack-2"></a>

### 0.3.0 · 店面与生活设施

本轮可查　[商品](#atlas-shop) · [食谱](#atlas-food) · [系列造型](#atlas-style) · [配乐](#atlas-score) · [人物登场与回访](#resident-cycle)

从能正常经营的店出发。先试一件物品，再试与相邻物件组合。对可选样例先判断是否有玩法价值。

#### 0.2.1 · 双格饮品机

**中 · 双格机完成一次接水。** 依赖0.1.11 单格交付。素材需1台四向母版。存档核对旧机可用。后放新饮品。

- [ ] 横放和竖放一台，标出占地与接杯面。
- [ ] 服务员在接杯面取走唯一一杯饮料并送达。
- [ ] 挡住其中一格，再试收纳、旋转、重开。
- [ ] **试玩确认**　占用第二格也能阻止重叠；机身不穿墙，已接订单不会凭空消失。

#### 0.2.2 · 独立桌椅

**大 · 拆出一桌一椅重新落座。** 依赖0.1.17 资产身份。素材需1桌1椅。存档核对套组不复制成本或历史。后放多椅型。 [物史](#life-step-7)

- [ ] 给一张桌配一把可移动的椅子。
- [ ] 换椅、转向，核对实际可服务的座位。
- [ ] 再独立试第二把椅子及旧套装读档。
- [ ] **试玩确认**　顾客能坐下、离座；隔墙不配对，移动一把椅子不误卖邻桌。

#### 0.2.3 · 柜顶和展示台

**小 · 柜顶奖杯随柜旋转。** 依赖0.2.2 物件关系。素材需1柜1奖杯。存档核对父子绑定不丢。后放自由叠放。

- [ ] 在柜顶摆奖杯，移动、旋转后检查奖杯跟随。
- [ ] 餐桌拒绝任何摆件。送餐和收桌后，桌面没有残留。
- [ ] 再试独立展示台和纪念牌，分别收纳和撤销。
- [ ] **试玩确认**　点中可见摆件能选对物件，移走支撑物后没有悬空或复制。

#### 0.2.4 · 模块沙发与围栏

**中 · 两段沙发连接后入座。** 依赖0.2.2 邻接。素材需1段直座复用两次。存档核对拆段后座位可达。后放转角组合。

- [ ] 先拼两段直沙发，再补转角和端头。
- [ ] 另摆一段有端柱的低围栏，标明能否穿过。
- [ ] 拆掉中段，再转角、保存并重开。
- [ ] **试玩确认**　接缝与端头正确，遮挡低于整墙，顾客沿真实通道走。

#### 0.2.5 · 连续壁纸

**小 · 跨两格对齐一幅图。** 依赖墙面坐标。素材需1张连续纹样。存档核对转角裁切可恢复。后放第二套墙纸。

- [ ] 沿连续墙面预览一幅三段主图。
- [ ] 替换中间一段，再试重复补片和边角收口。
- [ ] 在门窗两侧旋转视角或换墙段，撤销后重开。
- [ ] **试玩确认**　图案方向和相邻墙段稳定，门窗开口不被盖住。

#### 0.2.6 · 会开合的门

**中 · 一人推门通过。** 依赖墙面开口与通行。素材需1扇门和1段开合。存档核对门中断不困人。后放双开门。

- [ ] 让一位客人靠近、通过，离开后关门。
- [ ] 试两人相向和紧随通过。
- [ ] 在门开到一半时暂停，恢复并移动入口。
- [ ] **试玩确认**　门不夹人、不把门洞变墙，入口和旧路线可恢复。

#### 0.2.7 · 卫生间

**大 · 一人进出并释放设施。** 依赖0.2.6 通行和预约。素材需1套设施和1个占用提示。存档核对读档无死锁。后放多隔间。

- [ ] 用一个遮挡厕位、门和洗手处验证入口。
- [ ] 顾客结账释放餐位，再预约、使用、洗手和离店。
- [ ] 单独试清洁工与顾客互斥、设施不可用和读档。
- [ ] **试玩确认**　同一厕位一次一人，门不会困住人；无可用设施仍可离店，不展示私密行为。

#### 0.2.8 · 专用设备

**中 · 一道面包出炉并取走。** 依赖0.2.1 工作面和菜卡。素材需1烤箱1成品。存档核对移走设备不丢旧单。后放闻香路人和第二道菜。 [感官](#life-step-8)

- [ ] 选一个现有厨房能承接的新工序和一道菜。
- [ ] 展示厨具功能与菜品对应关系，验证改价不改变可做的菜，完成制作、取餐与交付。
- [ ] 再逐道测试同组候选菜，移走设备观察已接订单。
- [ ] **试玩确认**　玩家看出新工序的价值，基础菜照常供应；首轮不铺开全部设备。

#### 0.2.9 · 菜园

**中 · 一畦番茄采收后研究。** 依赖0.1.14 研究与可用空地。素材需1菜畦和3态作物。存档核对半年后最多一轮。后放第二畦与胡萝卜。 [回归](#life-step-10)

- [ ] 选一道研究目标，为它种一株作物。
- [ ] 观察生长、成熟，收获一份样本。
- [ ] 用于一次研究，并与普通营业取得样本对比。
- [ ] **试玩确认**　重复点击只收一次，离线不枯死，不种也能学会同一道菜。

#### 0.2.10 · 成就陈列

**小 · 摆出原纪念物。** 依赖0.2.3 和已领奖记录。素材复用1奖杯。存档核对不重发。后放展示墙。

- [ ] 从已有奖励中选一件纪念物。
- [ ] 放在柜顶并查看获得原因。
- [ ] 移柜、收起、重新摆回，核对收藏记录。
- [ ] **试玩确认**　旧奖励直接复用，展示不再发奖，收起不清除成就。

#### 0.2.11 · 原创街机（暂缓）

**可跳过。** 取消候位后暂停。以下仅供获批重启时使用，不占当前版本工期。

- [ ] 先确认独立使用场景，禁止借街机恢复候位。
- [ ] 让一位有资格的客人使用一台街机。
- [ ] 主动离开、打烊或机器收起时释放占用。
- [ ] **试玩确认**　重开与布局切换不复制预约，不增加队列、耐心或收入。

#### 0.2.12 · 可选小水景

**小 · 一处可静止的浅池。** 依赖地面与点选。素材需1池和1层水纹。存档核对保存动态开关。后放喷泉组合。

- [ ] 摆一处小池或喷泉，先核对边框和占地。
- [ ] 添加轻微水面运动，检查前后景。
- [ ] 关闭动态效果，再移走水景比较帧时间和点选。
- [ ] **试玩确认**　水面不盖住人物，取消恢复原布局；无明显价值可延后。

#### 0.2.13 · 两套店面

**大 · 存两套并切回原店。** 依赖资产与通行验证。素材需2张缩略图。存档核对失败原子回退。后放更多方案。

- [ ] 保存并命名“春日花窗”和“圣诞暖屋”。
- [ ] 比较两份预览，列出缺件、费用与堵塞入口。
- [ ] 先取消，再确认切换，重开后切回。
- [ ] **试玩确认**　不复制资产，保留菜园进度、桌椅关系和卫生间通行。

#### 0.2.14 · 门前街道

**小 · 一段路缘对齐店门。** 依赖店门与道路边界。素材需1道路模块。存档核对旧入口畅通。后放车站全景。

- [ ] [环境 · 完整街区](#world-steps)　沿整段道路跟拍居民、公交和停车来客，复查街角设施。
- [ ] 先对齐一段路缘、人行道、排水和绿化。
- [ ] 让公交到站、停靠、离开。
- [x] 跟随一位路人经过店门，再试扩地后的边界。
- [ ] **试玩确认**　没有道路白缝、树冠遮角或入口堵塞，车辆不会改变店内接客规则。

#### 0.2.15 · 第一盏夜灯

**中 · 同一盏灯切换昼夜，先试夜色。** 依赖0.2.14 街景。素材需1灯和2种光色。存档核对保留手选曲。后放水晶折射与打烊音。 [工艺](#life-step-4) · [感官](#life-step-8)

- [ ] [环境 · 第一盏夜灯](#world-steps)　看一盏街灯、一扇暖窗与一座暗楼，切回白天。
- [ ] 在同一店面手动切换日夜。
- [ ] 移动灯具、遮住窗户，观察灯池与窗光。
- [ ] 比较开关灯后的盘子、人物、按钮和帧时间。
- [ ] **试玩确认**　室外偏冷、室内温暖，旧档仍能看日景；黄昏过渡和下雨可后补。

**本轮合起来试玩**　分开试玩紧凑效率店、装修主题店和菜园店。每家都从正常预算建成，走过开店、装修、服务、重开和回访。确认新设施不会让服务任务互相卡住，白天与夜间均能准确操作。

[返回逐版目录](#solo-checklist)

<a id="solo-pack-3"></a>

### 0.4.0 · 熟客与店史

本轮可查　[经营账](#atlas-money) · [居民](#atlas-people) · [小镇](#atlas-world) · [人物登场与回访](#resident-cycle)

先用一位熟客、一名员工和一家可重开的店。

#### 0.3.1 · 窗边的 Maple

**小 · Maple 认出上次喝过的汤。** 依赖0.1.14 汤与顾客身份。素材需1段眯眼摆尾。存档核对换座仍认对人。后放第二位熟客。

- [ ] 固定一位小狐狸的身份和偏好，记录确实吃过的汤。
- [ ] 撤掉老座位，再试有窗、无窗、满座三次回访。
- [ ] 先给一个可拒绝的心愿，再单独加入第二位偏好不同的熟客。
- [ ] **试玩确认**　不抢座、不强迫换菜单；拒绝请求不影响正常营业。

#### 0.3.2 · 两种店都能活下去

**中 · 等预算比较两店，试预算偏好与印象。** 依赖0.1.13 菜单与经营账。素材需2份测试布局。存档核对试验不改正式账本。后放其余客群和店型。 [消费](#life-step-1) · [店型](#life-step-2)

- [ ] 用相同预算开午市快餐和招牌慢食两家店。
- [ ] 比较出餐、等待、离店与净收入，找出真正限制。
- [ ] 只选庭院或供应渠道之一做小原型，没有限制就继续调现有玩法。
- [ ] **试玩确认**　两条路线都能盈利并有不同取舍，老玩家可选择维持原店。

#### 0.3.3 · 初访一页

**小 · 写初访及实际座位。** 依赖0.3.1 来访事件。素材需1页记录。存档核对历史未知不补造。后放完整物品年表。 [物史](#life-step-7)

- [ ] 捕捉第一次真正进店的客人和座位。
- [ ] 送达后补实际菜名，付款后再写收入。
- [ ] 中途退出、旧档首次打开分别核对。
- [ ] **试玩确认**　未吃到的汤不写成回忆，缺开业资料时从今天起记。

#### 0.3.4 · 翻回旧日

**小 · 回访翻到旧页。** 依赖0.3.3 初访页。素材需1个页签。存档核对旧页缺图仍可读。后放半年后专属对白。 [回归](#life-step-10)

- [ ] 在第二次来访时找到第一次的页码。
- [ ] 从今日记录翻回去，再返回今天。
- [ ] 改名、换座和装修后重看同一页。
- [ ] **试玩确认**　老名字和桌位保持当时样子，返回不打断服务。

#### 0.3.5 · 第一名老员工

**小 · 记录小熊入职和第一岗位。** 依赖员工身份和排班。素材需1张履历。存档核对转岗不重置。后放熟练动作与指导。 [职业](#life-step-3)

- [ ] 给明确入职的员工留下名字、日期与岗位。
- [ ] 换围裙、调岗、保存再回店。
- [ ] 在入职周年回看第一份真实工作记录。
- [ ] **试玩确认**　同一员工的历史连续，旧档日期未知则不伪造生日或工龄。

#### 0.3.6 · 第 100 次来信

**小 · 99 到 100 发卡一次。** 依赖0.3.3 有效计数。素材需1张手写卡。存档核对重复读档不重发。后放其他纪念次数。

- [ ] 约定一次有效来访只计一次，用测试档从第 99 次开始。
- [ ] 完成一次来访，收到引用真实记忆的手写卡片。
- [ ] 在送达前后分别重开，再把卡片移入相册。
- [ ] **试玩确认**　第 100 个游戏日不自动触发，重复加载不会出现第二张卡。

**本轮合起来试玩**　改装后请玩家认出老员工与 Maple，从书里找到第一次光临的座位和后来收到的明信片。第 100 天与第 100 次光临分别验证。

[返回逐版目录](#solo-checklist)

<a id="solo-pack-4"></a>

### 0.5.0 · 雨夜与摄影

本轮可查　[食谱](#atlas-food) · [居民](#atlas-people) · [系列造型](#atlas-style) · [配乐](#atlas-score) · [人物登场与回访](#resident-cycle)

固定一扇窗、一盏灯、一个座位，先用手动天气预览。

#### 0.4.1 · 窗外第一场雨

**小 · 窗外小雨开始与停止。** 依赖0.2.15 窗景。素材需1层雨丝。存档核对重开无重复雨层。后放收伞与暴雨。 [天气](#life-step-6)

- [ ] 同一视角手动切晴雨，先画窗外雨丝。
- [ ] 单独补窗滴、屋檐和路面湿色，每次只选一种。
- [ ] 停雨、缩放和移动镜头，核对室内外分界。
- [ ] **试玩确认**　屋里不下雨，气泡仍清楚，关雨后粒子和耗时不会持续累积。

#### 0.4.2 · 开门听雨

**小 · 开关门听雨远近。** 依赖0.4.1 和门状态。素材需1条雨声分两种混音。存档核对静音优先。后放屋檐水声。 [天气](#life-step-6) · [感官](#life-step-8)

- [ ] 门关闭时听见轻微雨声。
- [ ] 让顾客经过，门开时雨声自然变近。
- [ ] 快速连续开关门，再试静音、暂停和停雨。
- [ ] **试玩确认**　没有重复叠音或突跳，环境音量独立于音乐。

#### 0.4.3 · 吹一吹热汤

**小 · 闻香再吹一次。** 依赖热汤与空闲双手。素材需1段面部动作。存档核对打断后不重复。后放多人反应。 [感官](#life-step-8)

- [ ] 等热汤送达且双手有空再触发。
- [ ] 对照冷饮、空桌和端盘中的服务员。
- [ ] 中途暂停、快进或减少动态效果。
- [ ] **试玩确认**　吹汤不穿过碗，原有进食和结算时刻不变。

#### 0.4.4 · 剩下半碗

**小 · 从满碗到空碗。** 依赖真实进食进度。素材需1碗3态。存档核对半碗不回满。后放更多菜型。

- [ ] 先用满碗、半碗、空碗对应实际进食进度。
- [ ] 喝到一半存档，重开后继续。
- [ ] 观察最后一口、收盘和洗碗的衔接。
- [ ] **试玩确认**　半碗不回满，一只碗只交接一次，蛋糕等其他食物留后。

#### 0.4.5 · 自由拍照

**中 · 无界面拍摄并退出。** 依赖镜头和界面恢复。素材需1个快门图标。存档核对恢复原镜头。后放雨后彩虹。 [天气](#life-step-6)

- [ ] 隐藏界面并保存原镜头状态。
- [ ] 拍一张窗边照，再试取消和返回。
- [ ] 改变取景后核对按钮、焦点和操作方式。
- [ ] **试玩确认**　照片没有操作面板，退出恢复原镜头，不因拍照重复下单。

#### 0.4.6 · 照片入册

**中 · 插入一张图再重开。** 依赖0.4.5 本地照片与日记。素材需1张缩略图。存档核对缺图保留文字。后放批量相册。

- [ ] 选一张本地照片，预览后插入指定页。
- [ ] 区分摆拍与真实营业记录，保留当时日期。
- [ ] 重开、移除图片和模拟缺图，记录存档大小。
- [ ] **试玩确认**　照片能找回，缺图仍看得到文字，不自动对外分享。

**本轮合起来试玩**　同一镜头从傍晚切到雨夜，看完一碗汤，拍照并重开找回。关闭音乐或减少动态效果后仍能读懂服务。

[返回逐版目录](#solo-checklist)

<a id="solo-pack-5"></a>

### 0.6.0 · 做出自己的品牌

本轮可查　[食谱](#atlas-food) · [小镇](#atlas-world) · [人物登场与回访](#resident-cycle)

沿用已学菜谱、真实订单和可保存的旧店记录。

#### 0.5.1 · 替换一种配料

**小 · 替换一次松露。** 依赖已学意面与样本。素材需1份配料图。存档核对取消不扣料。后放自由混搭。

- [ ] 选奶油蘑菇意面，先只允许换松露。
- [ ] 并排预览两份成品、风味与已确定的成本差异。
- [ ] 取消试做，再确认一份，检查扣料。
- [ ] **试玩确认**　选择有看得见的差别，取消不损失资源，暂不开放任意混合。

#### 0.5.2 · Forest Whisper

**中 · 命名后重开再做一次。** 依赖0.5.1 变体。素材需1张配方卡。存档核对保留原菜。后放多分支。

- [ ] 给配方命名并存入 Cookbook。
- [ ] 换入有限菜单，等客人点单后再改配方。
- [ ] 测试同名菜、改名和撤下后重开。
- [ ] **试玩确认**　旧单收到原版，熟客记得吃过的版本，同名菜不会相互覆盖。

#### 0.5.3 · 第一条留言

**小 · 写一条能追溯的留言。** 依赖真实付款与天气。素材需1条文案。存档核对删除菜后记录仍可读。后放整套声誉。 [店型](#life-step-2) · [职业](#life-step-3)

- [ ] 先从一位雨天喝过热汤的客人生成一句话。
- [ ] 用晴天、未送达和已离开的顾客做对照。
- [ ] 把留言存入簿中，换菜单再看。
- [ ] **试玩确认**　留言能追溯到具体一餐，不凭空生成天气、噪声或差评。

#### 0.5.4 · 第一枚店标

**小 · 把一个店标挂上去。** 依赖招牌与款式保存。素材需1枚图形。存档核对改色不丢标。后放店型称呼。 [店型](#life-step-2)

- [ ] 选一个原创图形与店色，挂到招牌上。
- [ ] 预览短名和长名，试取消与确认。
- [ ] 远近看一次，再改名并翻开旧照片。
- [ ] **试玩确认**　街上认得出，文字不溢出，旧照片保持原样。

#### 0.5.5 · 流浪画家

**中 · 画家留下当天画像。** 依赖有座位和真实店景。素材需1张画框底图。存档核对领奖不重放。后放更多随机画风。 [偶遇](#life-step-9)

- [ ] 让一位画家像普通客人一样找到座位。
- [ ] 从当时的门窗、桌椅和招牌生成一幅简化店景。
- [ ] 收画后移动桌椅并重开，另试满座来访。
- [ ] **试玩确认**　画作保留旧布局，无座不强行入店，同次相遇只送一幅。

**本轮合起来试玩**　玩家给 Forest Whisper 换配料、命名、上菜单。熟客留下有依据的评价，画家画下带店标的店面。改装后仍认得这家店。

[返回逐版目录](#solo-checklist)

<a id="solo-pack-6"></a>

### 0.7.0 · 自然与小发现

本轮可查　[居民](#atlas-people) · [小镇](#atlas-world) · [人物登场与回访](#resident-cycle)

先用一个可放置的花盆和一段不挡路的窗台。

#### 0.6.1 · 花开了

**小 · 窗边一盆开花。** 依赖0.2.9 成长记录。素材需1盆3态。存档核对移栽保留进度。后放换季花色。

- [ ] 让一盆花经历发芽、长叶和开花。
- [ ] 开花前移动花盆，收纳后再取出。
- [ ] 跨季节或离线一段时间再回来。
- [ ] **试玩确认**　同一株花保留进度，不枯死、不突然扩大占地。

#### 0.6.2 · 蝴蝶来访

**小 · 蝴蝶停落离开。** 依赖0.6.1 花期。素材需1蝶1动作。存档核对移盆后不悬空。后放第二物种。

- [ ] 给一朵开放的花设置可停留的位置。
- [ ] 蝴蝶飞来、落下、离开。
- [ ] 停留时移走花盆，再缩放或移开镜头。
- [ ] **试玩确认**　蝴蝶自然离开，不悬空，不妨碍选花盆或顾客。

#### 0.6.3 · 蓝蝶秘密

**小 · 三盆组合引来蓝蝶。** 依赖0.6.2 停落。素材需1款蝶色。存档核对变更布局后可重试。后放其他秘密。

- [ ] 选三盆特定植物相邻摆放作为线索。
- [ ] 对照少一盆、顺序不符和正确排列。
- [ ] 把花拆开再摆回，验证还能遇见。
- [ ] **试玩确认**　普通营业不受影响，错过可以再遇，不提前用弹窗揭晓。

#### 0.6.4 · 店猫的椅子

**中 · 猫晒太阳后让座。** 依赖空座和光照。素材需1猫1休息姿态。存档核对重开不占用客座。后放门外迷路动物。 [偶遇](#life-step-9)

- [ ] 让猫在空闲且晒到阳光的位置休息。
- [ ] 客人需要椅子时先让开。
- [ ] 撤掉旧椅、换位置再重开。
- [ ] **试玩确认**　猫仍是同一只，找不到椅子时可以去窗边，不长期占用餐位。

#### 0.6.5 · 第一条自然图鉴

**极小 · 首次发现入册。** 依赖0.6.2 目击事件。素材需1枚剪影。存档核对记录不重复。后放整本图鉴。

- [ ] 只记录确实出现过的蝴蝶。
- [ ] 显示初见时间、地点和相关植物。
- [ ] 第二次发现时核对收藏，再试缺图。
- [ ] **试玩确认**　首次记录不被改写，不重复发奖，也不要求先发现蓝蝶。

**本轮合起来试玩**　先自由观察，再移动花盆、换掉椅子并重开。玩家能重新找到小动物和自己的第一次发现，离线没有损失。

[返回逐版目录](#solo-checklist)

<a id="solo-pack-7"></a>

### 0.8.0 · 共同度过的日子

本轮可查　[商品](#atlas-shop) · [居民](#atlas-people) · [配乐](#atlas-score) · [小镇](#atlas-world) · [人物登场与回访](#resident-cycle)

复用同行身份、季节表现和已有店史，先让两个人一起吃一餐。

#### 0.7.1 · 朋友同行

**中 · 两位朋友一起就餐。** 依赖0.2.2 座位和人物身份。素材复用2角色和1招手。存档核对同行订单不串位。后放雨天借伞与偶遇。 [关系](#life-step-5) · [偶遇](#life-step-9)

- [ ] 让两位有明确关系的朋友一起到店。
- [ ] 分别试相邻空座、只剩一座和店满。
- [ ] 在途中存档再继续，核对队伍、座位与账单。
- [ ] **试玩确认**　沿用既有同行和付款规则，不拆出重复订单或强占他人座位。

#### 0.7.2 · Maple 推荐汤

**小 · 推荐一道吃过且在售的菜。** 依赖0.7.1 和真实菜史。素材需1条对白。存档核对撤菜时安全回退。后放更多对话。 [关系](#life-step-5)

- [ ] 从 Maple 吃过且当前在售的菜中挑一道。
- [ ] 让它指向菜单，朋友自己决定点什么。
- [ ] 撤下蘑菇汤后再来一次。
- [ ] **试玩确认**　不会推荐从没吃过的菜，没有可推荐菜时也能正常点单。

#### 0.7.3 · 第一个秋天

**小 · 换一段秋树冠。** 依赖0.2.14 街道。素材需1款秋色。存档核对换季恢复原景。后放强风与炎夏。 [天气](#life-step-6)

- [ ] 在门前一段街道换上秋色树冠。
- [ ] 另试少量落叶与风声。
- [ ] 切回日常外观，检查地面清洁和点选。
- [ ] **试玩确认**　落叶不被当作营业垃圾，关动态后保留季节辨识。

#### 0.7.4 · 萤火虫之夜

**中 · 点亮一小片萤火。** 依赖夜景与可用庭院场景。素材需1层微光。存档核对重演不重发灯。后放月圆与窗边演奏。 [工艺](#life-step-4) · [天气](#life-step-6) · [偶遇](#life-step-9)

- [ ] 先让庭院亮起少量微光。
- [ ] 再按次加入一位提灯访客、一份薄荷冻、一盏纪念灯。
- [ ] 结束、离线错过与重演分别试一次。
- [ ] **试玩确认**　日常菜单和布局恢复，纪念灯保留，首次奖励不重复。

#### 0.7.5 · 生日派对

**中 · 一次生日预览到送蛋糕。** 依赖0.7.1 同桌与服务。素材需1蛋糕1邀请卡。存档核对取消后释放餐位。后放金婚和员工周年。 [职业](#life-step-3) · [关系](#life-step-5) · [偶遇](#life-step-9)

- [ ] 预览同桌来客、蛋糕和服务通道，允许取消。
- [ ] 只办一桌，走完到场、送蛋糕和合照。
- [ ] 中途重开，结束后还原布局。
- [ ] **试玩确认**　原有订单能完成，蛋糕只送一次，不丢家具，不要求包下整店。

#### 0.7.6 · 周年画

**中 · 熟客送一张有来源的周年画。** 依赖0.3.3 初访证据。素材需1张画或文字页。存档核对与百次来信分开。后放物品周年统计。 [物史](#life-step-7)

- [ ] 从可证实的初访店面选一幅旧景。
- [ ] 请当时到过的熟客在周年时送画。
- [ ] 对照初访晚于开业、旧图缺失和重复登录。
- [ ] **试玩确认**　画的是客人记得的店，缺证据就留文字，不与百次明信片混发。

**本轮合起来试玩**　从两位朋友进门到参加一次聚会，活动后恢复原店。周年画引用真实旧店，错过活动后不用补签到。

[返回逐版目录](#solo-checklist)

<a id="solo-pack-8"></a>

### 临街经营 · 一杯外带咖啡

本轮可查　[经营账](#atlas-money) · [食谱](#atlas-food) · [人物登场与回访](#resident-cycle)

已有配套饮品服务可用后，先给外带订单独立身份。

#### 临街 01 · 仅买一杯

**小 · 只卖一杯咖啡。** 依赖饮品工作面。素材需1外带杯。存档核对与堂食分账。后放闭眼闻香。 [消费](#life-step-1) · [感官](#life-step-8)

- [ ] 接一份不占餐位的咖啡单。
- [ ] 复用饮品机，区分堂食托盘与外带杯。
- [ ] 并发两单后取消其中一单。
- [ ] **试玩确认**　杯子不串单，取消释放占用。

#### 临街 02 · 店标杯套

**极小 · 印一款杯套。** 依赖临街 01 与店标。素材需1张贴图。存档核对旧单保留原标。后放多色印刷。

- [ ] 把现有店标缩到杯套上。
- [ ] 观察出杯、拿起和转身。
- [ ] 换店标并检查未完成订单。
- [ ] **试玩确认**　杯套方向正确，缺图仍能交杯。

#### 临街 03 · 窗口交付

**中 · 交付一个正确杯号。** 依赖临街 01 可达取餐面。素材需1个窗口。存档核对中断释放预约。取餐不产生餐位队列。

- [ ] 选一个能到达的取餐面。
- [ ] 取走一杯并结算。
- [ ] 窗口被挡与交接中断后重试。
- [ ] **试玩确认**　不会隔墙取杯、重复收费或堵住入口。

#### 临街 04 · 街角的小狐狸

**小 · 跟杯子到街角。** 依赖临街 03 离店。素材需1段持杯动作。存档核对离场回收一次。后放更多街景。

- [ ] 让离开的客人继续拿着杯子。
- [ ] 观察过门、转身和街角遮挡。
- [ ] 离开视野后重进店。
- [ ] **试玩确认**　能认出自家杯套，街上不再生成一单。

**本轮合起来试玩**　同时来一位堂食客和一位外带客。两杯都交给正确的人，款项准确，堂食无需等外带客找座。外送、预订、餐车和商店以后各开一轮。

[返回逐版目录](#solo-checklist)

<a id="solo-pack-9"></a>

### 空间 · 庭院的一张桌

本轮可查　[系列造型](#atlas-style) · [人物登场与回访](#resident-cycle)

先完成墙面、入口和可达座位。若 0.3.2 已试过庭院，直接复用。

#### 空间 01 · 门面

**小 · 替换一段立面。** 依赖0.2.14 门面。素材需1种材质。存档核对入口不变。后放整栋楼。

- [ ] 替换一种立面材质。
- [ ] 比较昼夜的窗光和招牌。
- [ ] 取消后检查门窗与室内桌。
- [ ] **试玩确认**　门洞不变，点中玻璃后的桌子仍选对。

#### 空间 02 · 一张户外桌

**中 · 庭院一桌可用。** 依赖空间 01 和合法地界。素材复用1套桌椅。存档核对撤销恢复原状。后放多桌。

- [ ] 标出可用庭院范围。
- [ ] 放一桌一椅，预览通道。
- [ ] 试边界、撤销和重新摆放。
- [ ] **试玩确认**　不侵占公共道路，未开放服务前不分配不可用座位。

#### 空间 03 · 跨门送餐

**中 · 跨门完成一单。** 依赖空间 02 和门。素材复用1托盘。存档核对关门不丢单。后放多层送餐。

- [ ] 让顾客走到庭院入座。
- [ ] 沿真实路线送餐、结账、收盘。
- [ ] 途中移动障碍，再读档。
- [ ] **试玩确认**　不穿墙，入口被堵有可恢复反馈，收桌后能再次接客。

**本轮合起来试玩**　从街上认出店面，进门坐到庭院，完成送餐和收桌后冷启动。楼层和水上平台留给下一轮。

[返回逐版目录](#solo-checklist)

<a id="solo-pack-10"></a>

### 小镇与旅行 · 从花店到雪山

本轮可查　[食谱](#atlas-food) · [配乐](#atlas-score) · [小镇](#atlas-world) · [人物登场与回访](#resident-cycle)

先验证一次带物回店，再引入车站与旅费。

#### 旅行 01 · 到花店

**小 · 往返一次花店。** 依赖街道边界。素材需1个店面。存档核对返回原餐厅。后放其他商家。

- [ ] 从店门走到一个花店入口。
- [ ] 看一盆可获得的花。
- [ ] 直接返回，不做购买。
- [ ] **试玩确认**　进出不丢原店进度，不强制旅行。

#### 旅行 02 · 带花回家

**小 · 带回一盆花放窗台。** 依赖旅行 01 和库存。素材需1盆植物。存档核对只入库一次。后放更多盆栽。

- [ ] 选一盆花并确认取得。
- [ ] 回店后从收纳中找出并摆放。
- [ ] 重复返回、取消与重开。
- [ ] **试玩确认**　来源可查，数量只增加一次。

#### 旅行 03 · 第一次坐车

**大 · 一个目的地往返。** 依赖离店保存和计费。素材需1票1站点。存档核对中断不重扣车费。后放路线网。

- [ ] 选择一个目的地并说明费用与营业处理。
- [ ] 试取消再往返。
- [ ] 途中断开并重新进入。
- [ ] **试玩确认**　可安全回家，费用不重复，在途订单按提示处理。

#### 旅行 04 · 雪山热巧克力

**中 · 带回热巧克力并上菜单。** 依赖旅行 03 与菜谱。素材需1杯1配方图。存档核对保留原在售菜。后放初雪与其余地区。 [天气](#life-step-6)

- [ ] 在雪山找到一份当地食谱。
- [ ] 带回 Cookbook，再主动加入 Menu。
- [ ] 完成一单后回看旅行记录。
- [ ] **试玩确认**　配方保留，原有菜单不被自动顶替。

**本轮合起来试玩**　从雪山带回热巧克力，回到原店换进菜单并送到窗边。只验证一个地区，保留其余八个地区的故事。

[返回逐版目录](#solo-checklist)

<a id="solo-pack-11"></a>

### 分享 · 把窗边分享给朋友

本轮可查　[系列造型](#atlas-style) · [小镇](#atlas-world) · [人物登场与回访](#resident-cycle)

从本机导出开始。联网部分先验证权限、撤回、屏蔽和举报，使用测试账号。

#### 分享 01 · 一张照片

**小 · 预览单张导出范围。** 依赖0.4.5 主动选图。素材需1预览框。存档核对取消无导出。后放批量发送。

- [ ] 明确选择单张照片。
- [ ] 预览将要导出的内容。
- [ ] 取消，再保存到本地。
- [ ] **试玩确认**　不包含私人手账、账号信息或其他照片。

#### 分享 02 · 一套布局

**中 · 验证去除私人信息的布局副本。** 依赖0.2.13 布局。素材需1预览图。存档核对不复制所有权。后放联网市场。

- [ ] 导出摆设与必要款式。
- [ ] 让另一家测试店预览。
- [ ] 缺件时替换或放弃，试旧版方案。
- [ ] **试玩确认**　不复制资产或余额，不改原店。

#### 分享 03 · 只读参观

**大 · 只读查看一份授权快照。** 依赖分享 02 和访问控制。素材需1访客视图。存档核对撤回后拒绝新请求。后放实时联机。

- [ ] 由主人主动开放一份快照。
- [ ] 访客只看公开区域。
- [ ] 撤回后重新请求，并试断网。
- [ ] **试玩确认**　访客不能改店或翻私人记录，明确已下载副本的限制。

#### 分享 04 · 一张来信

**中 · 确认一张来信的接收范围。** 依赖分享 03 与双方同意。素材需1张卡面。存档核对拒收和去重有效。后放礼物交易。

- [ ] 仅向愿意接收的人开放卡片。
- [ ] 试收取、拒收、屏蔽和举报。
- [ ] 重试同一次发送。
- [ ] **试玩确认**　只收一份，关闭社交不影响任何核心解锁。

**本轮合起来试玩**　分别以独自经营、主动分享、访客身份试玩。撤回后不能继续访问在线内容，离线玩法完整。交易与礼物不随本轮开放。

[返回逐版目录](#solo-checklist)

<a id="solo-pack-12"></a>

### 世界记忆 · 第 1000 天的重逢

本轮可查　[居民](#atlas-people) · [配乐](#atlas-score) · [小镇](#atlas-world) · [人物登场与回访](#resident-cycle)

先检查已有的旧照、朋友关系、周年画和雨夜。只补缺少的条件，参见 [Maple 的完整故事](#life-maple)。

#### 记忆 01 · 过去的店

**小 · 比较开业和初访。** 依赖0.3.3 原始记录。素材需2页旧照或文字。存档核对不覆盖旧页。后放完整时间轴。

- [ ] 对照开业与初访两次记录。
- [ ] 改名、装修后翻到原页。
- [ ] 模拟没有照片的老档。
- [ ] **试玩确认**　留得住真实桌位，缺图不伪造。

#### 记忆 02 · 老位置

**小 · 追溯一张旧桌。** 依赖记忆 01 与物品身份。素材需1详情卡。存档核对重买不继承。后放整屋年表。 [物史](#life-step-7)

- [ ] 重访仍存在的座位。
- [ ] 再试撤走、被占、无法靠近。
- [ ] 从附近望一眼再找可用座位。
- [ ] **试玩确认**　不抢座、穿墙或中断营业。

#### 记忆 03 · 新同行者

**中 · 一个家庭同桌。** 依赖0.7.1 和角色尺寸。素材需1组同行姿态。存档核对保存原关系。后放离职员工回访。 [关系](#life-step-5) · [偶遇](#life-step-9)

- [ ] 先验证一种家庭同行关系与角色尺寸。
- [ ] 试进门、就座、进食和离座。
- [ ] 只剩一个座位时沿用接待规则。
- [ ] **试玩确认**　关系来自真实进展，日期不会凭空增加家庭成员。

#### 记忆 04 · 第一首曲子

**小 · 重听第一首曲子。** 依赖真实播放记录。素材复用1首曲子。存档核对缺曲允许跳过。后放自动配乐。

- [ ] 保存当年确实播放过的曲目标识。
- [ ] 在雨夜平缓接回旧旋律。
- [ ] 试静音、曲目缺失和暂停恢复。
- [ ] **试玩确认**　无强制开声、叠播或突然切断。

#### 记忆 05 · 两碗汤

**中 · 两份汤或真实替代菜完成重逢。** 依赖实际来访及相关记忆记录。素材复用2份菜和1段对白。存档核对重开不重复欢迎。后放更多重逢场景。 [回归](#life-step-10)

- [ ] 用已有关系触发久别重逢。
- [ ] 两人入座后按真实菜单点餐。
- [ ] 撤下汤、满座、重开分别验证。
- [ ] **试玩确认**　条件合适时看到两碗汤，否则自然改选或下次再来。

**本轮合起来试玩**　用五份合成存档分别重开第 1、30、100、365、1000 天。让玩家自然观看最后一幕，无任务弹窗、额外奖励或强制镜头。这场重逢之后仍可继续营业。

[返回逐版目录](#solo-checklist)

<a id="version-reconciliation"></a>

## PART II — Version allocations and cross-cutting reconciliation

### Version coverage that must survive DOCX reconciliation

| Original allocation | Original playable purpose | Section/page |
| --- | --- | --- |
| 0.1.10 | Frozen opening/tutorial/arrivals/service/save baseline, historical dd48fd9 | Baseline pp2–3; frozen scope throughout |
| 0.1.11 | Direct stove pickup, direct cleanup, manual dirt/puff, small cooking motions, normal speed/pause and legacy asset preservation | Request matrix p3; version detail pp7–8 |
| 0.1.12 | Self-chosen first investment with visible result; restoreable economics/goal | First investment section pp8–9 |
| 0.1.13 | Full-page Menu, named dishes/selection, restaurant XP, small one-time valid manual-cleaning XP | Menu/XP pp9–11 |
| 0.1.14 | Research ingredients, permanent mastery/automatic dish availability, interactive outside merchant and deterministic solo acquisition | Ingredients pp11–13 |
| 0.1.15 | Signature-dish progression with real visual/display rewards and one-time transaction identity | Signature pp13–14 |
| 0.1.16 | Actual bottleneck icons/reasons, bounded recoverable service reputation, layout tradeoffs | Layout/reputation pp14–16 |
| 0.1.17 | Image-first catalog, separate Shop/Storage, free storage/replacement and stable identity/cost/upgrade | Catalog/storage p16 |
| 0.1.18 | Original modular center/border/corner floor families, slightly richer existing palette, compatible style examples | Floors/style pp17–18 |
| 0.1.19 | Expansion for a chosen purpose, clear land/floor/furniture costs and old-parcel ownership | Expansion pp18–19 |
| 0.1.20 | Permanent collectible projects and return goal, one-time visible rewards, no deadlines/leave penalty | Permanent projects pp19–20 |
| 0.1.21 | First-hour and return tuning, five play styles, real understanding/choice/recovery rather than test-only fun claim | Play tuning pp20–21 |
| 0.2.0 | Core loop integration: independent functional/experience/fun acceptance and separate release authorization | Milestone p22 |
| 0.2.1 | Double-cell drinks machine, real cup pickup and shared multi-cell/rotation/workface/save contract | pp25–26 |
| 0.2.2 | Independently bought/placed tables and chairs, seat association, preserved old dining sets | pp26–27 |
| 0.2.3 | Cabinet and display stand support, height and occlusion. Dining tables reject all décor. | pp27–28 |
| 0.2.4 | Straight/corner modular sofas, low partitions/fences and valid seating/connection models | pp28–29 |
| 0.2.5 | Main-picture wallpaper plus segment patches, seams/orientation and door/window clipping | p29 |
| 0.2.6 | Visible opening door leaves with safe thresholds/real ingress | pp29–30 |
| 0.2.7 | Actual toilet/wash/cleanup lifecycle, privacy, exclusive reservations and recovery | pp30–31 |
| 0.2.8 | Distinct kitchen equipment/process and meaningful new dish/layout choices | pp31–32 |
| 0.2.9 | Plant/grow/harvest to research inventory; bounded elapsed-time maturation, no crop death/multi-cycle replay | p32 |
| 0.2.10 | Existing unique achievements presented with new support/display modules; no duplicate rewards | p33 |
| 0.2.11 | Arcade deferred after removal of seat queues. Retain the original cabinet study only | pp33–34 |
| 0.2.12 | Optional small water feature, readable boundaries/effect performance, may be deferred | p34 |
| 0.2.13 | Two named restaurant layouts, asset/association integrity, safe task/state handling and no economy cloning | p34 |
| 0.2.14 | One coherent street/storefront and actual walking/parking ingress, no forced extra traffic/economy | p35 |
| 0.2.15 | Cool outdoor/warm local indoor night lighting, readable play and optional preference | p35 |
| 0.3.0 | Three actual integrated restaurant play styles, systems still understandable/changeable/saveable | p36 |
| 0.3.1 | Two–three memorable regular customers, optional requests, no deadlines or daily obligations | p36 |
| 0.3.2 | One justified specialization prototype: courtyard OR selectable supply route, not both by default | pp36–37 |

Version allocation references identify the named original sections below; page numbers from previous document renderings are historical references, not repository navigation.

### Cross-cutting original detail must remain, not merely the version titles

- Core loop: self-chosen food/shop investment, earnings/XP/research ingredients, permanently learned food, visible signatures, purpose-driven expansion and return goals. Single-player complete; no friend trade/inventory locks, forced social, season passes, timed scarcity or recipe purchases.

- Unlock rule: equipment availability/level plus mastered ingredients automatically allow dishes; no third recipe/level/paywall lock. Starter food permanently free. In-flight orders retain their accepted recipe/level/reward snapshot.

- Resource boundary: coins buy equipment/staff/furniture/land/deterministic research gaps; non-spendable XP tracks growth; research ingredient consumption creates permanent mastery, not per-plate stock deductions. No new energy/diamond/research-ticket universal currency or infinite resource exchange loop.

- Preserve historical baseline and numerical hypotheses as such: 1200 new coins confirmed; 1000 historical undecided comparison; 200 complete-meal revenue, wage50/game-minute; old stove45sec/180+260 and1.4/1.8. Proposed 600 table set,4000–6000 expansion,XP steps,sample4–6orders,signature8/24 and arcade30sec are test hypotheses, not approved prices/deadlines or performance promises.

- Preserve restoreable soft-failure economics, old paid-cost/resale basis, free asset movement/storage, ownership, land and old-route/order/dirty-floor/holding-plate/debt compatibility fixtures. Never clear old progress or reconstruct invented historical dish contributions.

- Preserve first10min/return/midterm goals, five play styles, actual player questions, failure-specific repair actions and 5 novice observations30–60min as proposal—not claimed retention statistics. Tests validate reliability, not fun.

- Keep actual matched before/after native output at normal and maximum play zoom, true animation recordings, editable original art/licensing/anchors, palette restraint. Source/technical tests do not substitute for visual/Web/hardware/player acceptance.

- Keep bounded current business hidden execution distinct from future crop maturation. Original0.2.9 explicitly allows bounded mature-on-return while page closed, one crop cycle only; current #126 excludes closed-page business/economy replay, not all future elapsed-time systems. Do not erase either requirement with a blanket “never use elapsed time” rule.

- Keep original evidence caveats/reference provenance:41 reference images,8 viewed/33 unverified details, historical mechanisms vs original proposals, no extracted third-party assets. Preserve physical-speaking/track identity/performance limitations and separate platform/security approvals.

### Explicit allocation reconciliation with newer 10a/11 work

1. 10a is a later inserted prerequisite, containing #101/#113 save/session/update/startup and separate diagnostics #114–116. Preserve original0.1.10 freeze/history and future growth tasks. Do not shift all future version numbers without an explicit decision.

2. Later11 contains all76 outcomes from merged#112/#117–122, including species/staff/outfits/furniture/editor/doors/reception/routing/service/traffic/UI. Append them as detailed new scope with dated status. Existing source needs one exact integrated acceptance; merged acceptance docs are not runtime implementation.

3. Old0.1.11 direct janitor/bin-independent cleanup and normal-speed/pause overlap already-released behavior (audit b8b80ee includes#82). Record delivered base vs remaining manual dirt/puff#88, starter inventory/migration and visual tasks separately; never delete original requirements or call historical candidate trees accepted.

4. New11 shop price/tooltips overlap old0.1.17 catalog presentation, but do not implement separate Storage, free asset transfers, quantity/identity preservation or all keyboard/touch details. Keep those future tasks unless explicit reallocation is approved.

5. New11 editor true-color/paint/perimeter does not implement old0.1.18 modular decorative center/edge/corner families or whole palette proposal. Retain both and label overlap, not completion.

6. New11 one-grid doors/history migration and routing do not implement old0.2.6 animated door leaves. Current exterior refinements do not replace old0.2.14 whole-street play objectives. Staff/outfit changes do not erase later growth/resource/regular-customer scope.

7. Cross-release#121 gates remain outside76: actual hosted sign-in (#124 shell entry is not migration), hidden progression(#126 cloud credit0), FPS(#1283.37%~34→35unresolved),64squarecamera(#123input215checks/atlasgate). Version placement beyond stated10a-before11 and #126after10a is pending allocation where undecided.

8. Preserve latest rejection and inactivity: staff-window theme rejected2026-10-10/persistence/art pending; scheduler#12710,641checks on frozen d8c5573 remains inactive; music functional f690 checks passed but strict sampling inconclusive, not proved playback bug. Each item requires behavior/rules/dependencies/acceptance/status/next-step plus exact supporting PR/file.

Updated routing/FPS facts at the start of this draft supersede any earlier owner-state shorthand in supporting audit tables. Future0.1.12–0.3.2 work remains unimplemented proposals unless explicitly marked with exact runtime/release evidence. Original0.2.9 bounded crop maturation while closed is separate from #126 no closed-business replay; preserve both requirements.

<a id="10a-changes"></a>

## PART III — 10a detailed task behavior, acceptance and next actions

10a is separate from the76 outcomes in0.1.11. The following eight detailed requested changes and their evidence are candidate update notes, not a released changelog. Last status update 2026-10-10T02:46:50.908882+00:00; newer statements below override historical snippets.

### 0.1.10a: save safety and startup first

The save/session candidate is [#101](https://github.com/yiyousiow000814/little-leaf/pull/101); the combined startup successor [#113](https://github.com/yiyousiow000814/little-leaf/pull/113) is stacked on it. Do not replay #101 independently when composing #113. Latest reported 10a base is f690cb7e0c7d1e04c64dc6a3cf6a8cfbb0b50473. Preserve released cleanup, tutorial Next explanations, account controls, original save bytes, and all existing native/Web/CrazyGames/Firebase consumers.

This is the shared 10a specification entrypoint: the previous master index only linked #101/#113, #115/#116 and #114, and #112 primarily recorded 11 design. Read the candidate PRs for the detailed transaction/protocol and validation contracts; no later work may drop the requested behaviors listed here. The canonical 11 item definitions remain in the linked 76-outcome index.

| ID / requested outcome | Code / review home | Tests | Visual | Web | Release / blocker |
| --- | --- | --- | --- | --- | --- |
| 10a.01 Safe reconciliation of proven same-base, harmless old cache and lost acknowledgements | Candidate [#101](https://github.com/yiyousiow000814/little-leaf/pull/101) → [#113](https://github.com/yiyousiow000814/little-leaf/pull/113) | Earlier source-bound session and compiled emulator checks reported; final source must qualify | Recovery/presentation review needs final source | Fresh final ordinary Web and explicit Firebase stage required | Pending; no historical retained-export pass qualifies current release |
| 10a.02 Genuine divergent-save choice with Coins, Last saved, generic Device, cancel and protected exact copies; no mandatory Load/Export flow | Candidate #101/#113; [#96](https://github.com/yiyousiow000814/little-leaf/pull/96) remains held/superseded | Choice, cancellation, protected-byte and privacy regressions reported | Earlier paired visuals are historical; exact integrated review pending | Actual two-device choice/reload matrix required | Pending; a second distinct protected conflict must stop safely; no unapproved retention/deletion policy |
| 10a.03 Graceful final-save-before-transfer and explicit forced device handoff, stale-writer fencing, offline pending recovery | Candidate #101/#113 | Session/update and ownership tests reported | Integrated recovery/hand-off presentation pending | Same-source emulator and compiled two-device checks required | Pending; production Firebase rule cutover and old-tab reopening need separate approval |
| 10a.04 Save and update / Later, exact cloud confirmation and one same-tab fenced reload continuation; latest qualified release must not downgrade | Candidate #101/#113 | Version grammar, release metadata, update and logger guards reported | Exact integrated update/Log UI review pending | Confirm timeout means no reload, Later preserves work, and one confirmed update reload | Pending; preserve full 0.1.10 notes and letter-tag compatibility |
| 10a.05 Move first-use art/HUD work under opaque loading; measured readiness, first-gesture entrance and smoother welcome-to-restaurant transition | Combined candidate #113 includes reviewed [#105](https://github.com/yiyousiow000814/little-leaf/pull/105)/[#107](https://github.com/yiyousiow000814/little-leaf/pull/107) work | Source-bound readiness/recovery/intro checks and earlier atlas equality reported | Fresh final paired transition/native review pending | Final symmetric cold/warm comparison and ordinary Web startup required | Pending; account/owner loss must cancel warm-up and expose paused recovery, not overwrite saves |
| 10a.06 Welcome BGM after real click/touch/Enter, no autoplay bypass; enabled/disabled/zero controls and unchanged audio settings | Runtime in #113; QA [#114](https://github.com/yiyousiow000814/little-leaf/pull/114) remains a diagnostic, not a runtime fix | Coordinator reports f690 functional audio checks passed; passive-reader/control checks exist | Actual welcome text/activation captures retained; no physical-speaker or decoded-track claim | Historical QA observation collected11–16 samples vs20 with gaps/state lag; that is a sampling/environment limitation, not evidence of a playback defect. Functional checks passed. | No demonstrated runtime music defect. Functional checks passed; historical strict sampling shortfalls were QA/environment issues. Treat this as regression/compatibility coverage, not a bug fix or unresolved feature. PR114 remains paused. |
| 10a.07 Released pending-save migration into final 10a: automatic reconciliation, both explicit conflict choices, cancellation and resumed coins | QA [#115](https://github.com/yiyousiow000814/little-leaf/pull/115), no production runtime implementation | Synthetic immutable source/artifact guards reported; current terminal execution result must be checked | Compiled migration/conflict captures required | Released adapter → final compiled UI at same synthetic origin, unchanged rules/emulator | Diagnostic only; final-source acceptance separate; never use player saves |
| 10a.08 Bounded owner-renewal race retry under one explicit request ID, unchanged owner/epoch/device, newer renewal, null request/ack | Reviewed correction in #113 f690; retained-export diagnostic [#116](https://github.com/yiyousiow000814/little-leaf/pull/116) | Reported real diagnostic: exactly 2 request-writing transactions, compiled matrix 29/29; targeted regressions | No new UI; existing recovery still must remain valid | Fresh integrated emulator/export qualification required | Pending; no loops on same-state denial, changed authority, auth/network failure or second denial; override diagnostic cannot qualify release |

Startup experiments [#102](https://github.com/yiyousiow000814/little-leaf/pull/102) and [#110](https://github.com/yiyousiow000814/little-leaf/pull/110) remain rejected. [#98](https://github.com/yiyousiow000814/little-leaf/pull/98), [#109](https://github.com/yiyousiow000814/little-leaf/pull/109) and [#111](https://github.com/yiyousiow000814/little-leaf/pull/111) are diagnostic/historical measurement homes, not independent release dependencies. The original first/second gesture, explicit skip, pause/recovery and save-order requirements remain in #113.

See the [October coordinator CI confirmation](testing/history/010a-coordinator-ci-confirmation-2026-10-10.md#october-10a-coordinator-ci-confirmation) for the dated report.

### Player-facing additions staged on10a base113 — each separate from the76-outcome11 list

| Player-facing candidate change | Principal implementation PR | Verified status / source | Remaining acceptance |
| --- | --- | --- | --- |
| Eligible local guest progress through brief hidden callbacks; cloud sessions earn zero hidden credit | [#126](https://github.com/yiyousiow000814/little-leaf/pull/126) | Open draft based on113; last reported heade55c6a8;36policy+1781Main checks owner-reported; eligible local callback<=0.25s, long gaps/transitions zero | Controlled genuine tab-hide/save/reload smoke passed at e55c6a; default Windows occlusion/BFcache pending and canonical atlas blocked on permission. Preserve ownership; no closed business catch-up; not released. |

The October draft rows for [#123](https://github.com/yiyousiow000814/little-leaf/pull/123), [#124](https://github.com/yiyousiow000814/little-leaf/pull/124) and [#128](https://github.com/yiyousiow000814/little-leaf/pull/128) are now [historical records](testing/history/README.md#october-10a-candidate-draft-records). These PRs merged; this does not establish their release or runtime acceptance. Keep the four separate acceptance contracts below. Historical ownership approvals still apply, including the owner-only scope for #128 implementation and measurement. Skipped Firebase checks remain skipped, not passed.

### Granular10a candidate update notes and maintenance ledger

The [frozen 10a candidate matrix and PR handoff](https://github.com/yiyousiow000814/little-leaf/blob/e10a02e2bc73c7c5a30933a6c4d5ec3fc574b8c0/docs/roadmap.md#L1349-L1358) record the October source and statuses, not current verification or publication. PR #101's `release_notes.json` is source evidence; its `status=released` field does not prove publication. The recorded #113 merge cancellation requires renewed user approval; do not infer approval from a new commit, test, or source metadata. PR #128 remains user-owned in this handoff: assistants must not implement or run its performance measurements without new user authorization.

| ID | Player-facing change / technical maintenance | Implementation PR | Verified status | Remaining acceptance |
| --- | --- | --- | --- | --- |
| 01 | Harmless old cached progress loads the latest cloud save automatically | 113;101 historical | 🟡 YELLOW — Candidate reconciliation; source-bound checks reported | Fresh same-origin compiled old-cache fixture, no lost local change |
| 02 | Proven same-base progress reconciles without unnecessary conflict choice | 113;101 historical | 🟡 YELLOW — Candidate protocol and synthetic checks | Final same-base matrix and cloud byte assertions |
| 03 | Lost save acknowledgements recover without duplicate progress or needless choice | 113;101 historical | 🟡 YELLOW — Candidate acknowledgement recovery | Interrupted/replayed acknowledgement exact-state test |
| 04 | Genuine divergent saves show Coins, Last saved and generic Device | 113;101 historical | 🟡 YELLOW — Candidate conflict presentation | Final rendered two-device comparison and privacy labels |
| 05 | Choose either genuine save or cancel without mandatory Load/Export steps | 113;101 historical | 🟡 YELLOW — Choice/cancellation regressions reported | Both choices and cancellation in actual compiled final UI |
| 06 | Unsynced originals remain protected during conflicts and interrupted connections | 113;101 historical | 🟡 YELLOW — Exact-copy guards reported | Distinct second-conflict safe stop; no invented deletion policy |
| 07 | Connected active game pauses and completes final save before handing control over | 113;101 historical | 🟡 YELLOW — Candidate graceful transfer | Actual two-device graceful handoff and confirmed persistence |
| 08 | Explicit forced switch fences stale writers rather than allowing two owners | 113;101 historical | 🟡 YELLOW — Ownership/fencing checks reported | Same-source emulator plus compiled stale-owner denial matrix |
| 09 | Offline pending changes resume safely after recovery or device switching | 113;101 historical | 🟡 YELLOW — Candidate pending recovery | Released pending-save migration and recovery; synthetic only |
| 10 | Save and update waits for exact cloud confirmation before updating | 113;101 historical | 🟡 YELLOW — Update guards reported | Timeout/failure never reload; accepted cloud state bound to request |
| 11 | Later leaves the player working and preserves pending changes | 113;101 historical | 🟡 YELLOW — Candidate update deferral | Actual final Later interaction and retained-save assertions |
| 12 | One same-tab fenced continuation resumes after a confirmed update | 113;101 historical | 🟡 YELLOW — Continuation guards reported | Reload exactly once; stale/replayed tokens rejected |
| 13 | Qualified update/version selection cannot downgrade to an older release | 113;101 historical | 🟡 YELLOW — Version grammar/release metadata guards | Final released-artifact comparison and letter-tag compatibility |
| 14 | First-use art/HUD work occurs under opaque loading with measured readiness | 113 | 🟡 YELLOW — Reviewed105/107 work included; atlas equality earlier | Fresh symmetric cold/warm source/export comparison |
| 15 | First real click/touch/Enter begins welcome without autoplay bypass | 113 | 🟡 YELLOW — Functional f690 gesture/audio checks reported | Final ordinaryWeb/native first-gesture presentation |
| 16 | Welcome-to-restaurant transition retains second gesture, automatic6.5sec path and explicit Esc/B skip | 113 | 🟡 YELLOW — Candidate startup paths; preserve all paths | Final timing/skip/input matrix; owner loss cancels warm-up into paused recovery |
| 17 | Welcome music respects enabled/disabled/zero controls and existing audio settings | 113;114 diagnostic only | 🟢 GREEN — Functional audio checks passed; regression/compatibility verification, no demonstrated playback defect | Preserve existing music behavior. PR114 QA remains paused; investigate only a specific observed symptom or approved regression question. |
| 18 | Bounded owner-renewal race retries once under the same request and authority | 113;116 diagnostic only | 🟡 YELLOW — Reported2transactions/29compiled checks; reviewed f690 correction | Fresh integrated qualification; no retry on denial/auth/network/changed authority |
| 19 | 64x64 square overview and correct zoom/pan/input bounds | 123 | 🟡 YELLOW — Open draft;215browser input checks reported | Exact production atlas and native/Web overview parity |
| 20 | itch entry offers local play or account shell in a new tab | 124 | 🔴 RED — Open draft; no automatic save migration | Actual hosted Google sign-in and safe recovery; explicit migration decision |
| 21 | Eligible guest-only hidden callbacks advance briefly; cloud receives zero hidden credit | 126 | 🟡 YELLOW — Open draft;1817focused checks reported | Controlled genuine tab-hide/save/reload smoke passed at e55c6a; default Windows occlusion/BFcache pending; canonical atlas blocked on permission. Long gaps zero; no closed business replay. |
| 22 | Two related render optimizations preserve identical pixels and reduce draw calls | 128 — USER-OWNED | 🔴 RED — 833e3d5;1232vs1394draws; combined timing unmeasured | User took over02:45UTC; await user result; no assistant implementation/measurement;60/120FPS unpassed |
| M1 | Diagnostic logs identify0.1.10a correctly; release workflow accepts letter-suffix versions | 113;101 historical | 🟡 YELLOW — Technical maintenance in candidate scope, not newly invented old-history feature | Verify exact logger/release metadata and letter-suffix workflow; no release claimed |

Rows01–22 are a granular scope decomposition for navigation; M1 is technical maintenance. They do not redefine the independent76-outcome11 list or count the historical/successor PRs as extra completed features. No copied old0.1.10 release note is presented as newly delivered10a work.

### 10a task acceptance and next actions

The earlier status table keeps source/tests/visual/Web/release separate; this table makes the next action explicit for each task.

| Task | Acceptance condition | Next action |
| --- | --- | --- |
| 10a.01 | Proven safe same-base/cache/lost-ack reconciliation; divergent bytes never silently overwritten | Run fresh final-source reconciliation matrix and bind receipt |
| 10a.02 | Both choices/cancel preserve exact protected originals, clear Coins/Last saved/Device UI, second conflict stops safely | Inspect final compiled choice/protected-copy matrix and visuals |
| 10a.03 | Final save precedes transfer; stale writers fenced, offline pending/explicit force recover correctly | Qualify two-device final source and obtain separate rules/cutover approval |
| 10a.04 | Later keeps work; timeout never reloads; one confirmed fenced update reload, correct version/log/latest semantics | Qualify current export, update and privacy checks |
| 10a.05 | Opaque loading performs measured preparation; first/second gestures and skip retain lifecycle; owner loss opens safe paused recovery | Verify atlas parity and final cold/warm transition/source evidence |
| 10a.06 | Trusted gestures activate enabled output; disabled/zero stay quiet with sufficient temporal coverage | Retain regression/compatibility coverage only. No demonstrated runtime defect and no speculative music edits; PR114 remains paused. |
| 10a.07 | Released pending bytes reconcile or produce both safe explicit choices in final compiled same-origin synthetic test | Obtain latest #115 terminal result and final-source migration receipt |
| 10a.08 | At most one same-ID retry only with server-proven unchanged authority/newer renewal; all invalidations reject replay | Requalify f690 transaction/emulator/browser sequence in final export |

Release10a before11. Principal successor is113;101 has mergedaf68d236. 113 retarget resolved at326a12e;113 not merged and requires renewed approval. Do not independently consolidate; historical source links are not extra completed work. Actual coverage gaps must say not opened; active unknown owner PRs say awaiting owner PR/result.

<a id="outcomes-011"></a>

## PART IV — All76 current0.1.11 outcomes: exact behavior and evidence

**以下状态栏保留历史快照。当前勾选与差异见[主线核对](#audit-011-current)。**

Audit snapshot2026-10-09, with dated owner updates2026-10-10 at the front. Contract review homes are #117-120/#122, not implementation PRs. Every item retains its behavior, code/test links, visual status and missing work. Treat tests present as source evidence; passing separate heads cannot accept a combined tree. Four cross-release gates remain outside these76.

### 01.01 — Unified 3D character authoring and game-sprite import pipeline; preserve the original 2D isometric game style.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🔴 RED — No complete new pipeline/species/expression implementation in the audited PR set | 🔴 RED — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No exact-head six-species acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: No complete new pipeline/species/expression implementation in the audited PR set

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests present: No outcome-specific implementation tests in audited set

Visual acceptance: No exact-head six-species acceptance

Missing work / next action: Frozen character owner source, lifecycle and direction tests, production captures

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 01.02 — Support bear, rabbit, fox, cat, dog and red panda with species-correct silhouettes.

**Updated 0.1.11 requirement.** Keep these six animal silhouettes and include humans and woodland elves from opening service. Apply the [mixed-cast checks](#opening-cast) to customers and staff. The historical audit below covers the earlier scope only.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🔴 RED — No complete new pipeline/species/expression implementation in the audited PR set | 🔴 RED — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No exact-head six-species acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: No complete new pipeline/species/expression implementation in the audited PR set

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests present: No outcome-specific implementation tests in audited set

Visual acceptance: No exact-head six-species acceptance

Missing work / next action: Frozen character owner source, lifecycle and direction tests, production captures

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 01.03 — Head, torso and clothes face the same direction through movement, turns and task transitions.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Existing directional renderer; #100 head contours are a study | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — Head/flower visual workflow failed | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: Existing directional renderer; #100 head contours are a study

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/aea07424f55a996003e9230b098615392af65114/scripts/directional_character_art.gd)

Tests present: [test_chef_hat.gd](https://github.com/yiyousiow000814/little-leaf/blob/aea07424f55a996003e9230b098615392af65114/tests/test_chef_hat.gd)

Visual acceptance: Head/flower visual workflow failed

Missing work / next action: Species/head/body/clothing direction agreement across movement and task transitions

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 01.04 — Shoulders, sleeves, arms, legs and shoes join naturally without detached or floating parts.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🔴 RED — Existing character joints and role motions; no complete new wardrobe acceptance | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — Cabinet visual workflow passed; task-wide approval pending | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: Existing character joints and role motions; no complete new wardrobe acceptance

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/scripts/directional_character_art.gd); [cooking_tool_pose.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/scripts/cooking_tool_pose.gd)

Tests present: [test_gentle_cooking.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/tests/test_gentle_cooking.gd); [test_food_contact.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/tests/test_food_contact.gd)

Visual acceptance: Cabinet visual workflow passed; task-wide approval pending

Missing work / next action: Shoes owner result; all joins, idle, task contacts and pause captures

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 01.05 — Use one coherent character/furniture scale rather than stretching body parts independently.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Uniform scale opt-in study #94; #93 standard is documentation | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — Scale capture workflow passed; no approved production ratio | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: Uniform scale opt-in study #94; #93 standard is documentation

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/a473ff69818b789642f091594d283f122a8734f5/scripts/directional_character_art.gd); [illustrated_cafe.gd](https://github.com/yiyousiow000814/little-leaf/blob/a473ff69818b789642f091594d283f122a8734f5/scripts/illustrated_cafe.gd)

Tests present: [test_whole_character_scale.gd](https://github.com/yiyousiow000814/little-leaf/blob/a473ff69818b789642f091594d283f122a8734f5/tests/test_whole_character_scale.gd)

Visual acceptance: Scale capture workflow passed; no approved production ratio

Missing work / next action: Reject production 1.40 rabbit until 100.8 height versus 97 door clearance is resolved

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 01.06 — Provide a coherent expression system with readable, natural faces.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🔴 RED — No complete new pipeline/species/expression implementation in the audited PR set | 🔴 RED — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No exact-head six-species acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: No complete new pipeline/species/expression implementation in the audited PR set

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests present: No outcome-specific implementation tests in audited set

Visual acceptance: No exact-head six-species acceptance

Missing work / next action: Frozen character owner source, lifecycle and direction tests, production captures

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 01.07 — Natural idle and role-specific small motions, with stable task contacts and pause behavior.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🔴 RED — Existing character joints and role motions; no complete new wardrobe acceptance | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — Cabinet visual workflow passed; task-wide approval pending | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: Existing character joints and role motions; no complete new wardrobe acceptance

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/scripts/directional_character_art.gd); [cooking_tool_pose.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/scripts/cooking_tool_pose.gd)

Tests present: [test_gentle_cooking.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/tests/test_gentle_cooking.gd); [test_food_contact.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/tests/test_food_contact.gd)

Visual acceptance: Cabinet visual workflow passed; task-wide approval pending

Missing work / next action: Shoes owner result; all joins, idle, task contacts and pause captures

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 01.08 — Rabbit ears have soft/asymmetric droop, pink inner ears and natural motion.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🔴 RED — No complete new pipeline/species/expression implementation in the audited PR set | 🔴 RED — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No exact-head six-species acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: No complete new pipeline/species/expression implementation in the audited PR set

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests present: No outcome-specific implementation tests in audited set

Visual acceptance: No exact-head six-species acceptance

Missing work / next action: Frozen character owner source, lifecycle and direction tests, production captures

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 01.09 — Individual natural fur palettes/patterns fit each species and remain stable across directions and the character lifecycle.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🔴 RED — No complete new pipeline/species/expression implementation in the audited PR set | 🔴 RED — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No exact-head six-species acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: No complete new pipeline/species/expression implementation in the audited PR set

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests present: No outcome-specific implementation tests in audited set

Visual acceptance: No exact-head six-species acceptance

Missing work / next action: Frozen character owner source, lifecycle and direction tests, production captures

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 02.01 — Provide trousers for all four staff roles.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — New staff wardrobe/customization requirement pending active owner | 🔴 RED — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No complete wardrobe/window acceptance in audited heads | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: New staff wardrobe/customization requirement pending active owner

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests present: No outcome-specific implementation tests in audited set

Visual acceptance: No complete wardrobe/window acceptance in audited heads

Missing work / next action: Integration coordinator must obtain frozen staff UI and shoes source, tests, preview/confirm/cancel and persistence evidence

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 02.02 — Redesign chef clothing; do not treat the earlier rejected outfit as approved.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — New staff wardrobe/customization requirement pending active owner | 🔴 RED — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No complete wardrobe/window acceptance in audited heads | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: New staff wardrobe/customization requirement pending active owner

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests present: No outcome-specific implementation tests in audited set

Visual acceptance: No complete wardrobe/window acceptance in audited heads

Missing work / next action: Integration coordinator must obtain frozen staff UI and shoes source, tests, preview/confirm/cancel and persistence evidence

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 02.03 — Role-identifying accessories cannot be removed, but compatible variants and colors can be chosen.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — New staff wardrobe/customization requirement pending active owner | 🔴 RED — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No complete wardrobe/window acceptance in audited heads | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: New staff wardrobe/customization requirement pending active owner

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests present: No outcome-specific implementation tests in audited set

Visual acceptance: No complete wardrobe/window acceptance in audited heads

Missing work / next action: Integration coordinator must obtain frozen staff UI and shoes source, tests, preview/confirm/cancel and persistence evidence

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 02.04 — Use a rotating white ring exclusive to staff, with consistent ground contact.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — New staff wardrobe/customization requirement pending active owner | 🔴 RED — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No complete wardrobe/window acceptance in audited heads | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: New staff wardrobe/customization requirement pending active owner

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests present: No outcome-specific implementation tests in audited set

Visual acceptance: No complete wardrobe/window acceptance in audited heads

Missing work / next action: Integration coordinator must obtain frozen staff UI and shoes source, tests, preview/confirm/cancel and persistence evidence

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 02.05 — Support male/female appearance choices.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — New staff wardrobe/customization requirement pending active owner | 🔴 RED — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No complete wardrobe/window acceptance in audited heads | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: New staff wardrobe/customization requirement pending active owner

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests present: No outcome-specific implementation tests in audited set

Visual acceptance: No complete wardrobe/window acceptance in audited heads

Missing work / next action: Integration coordinator must obtain frozen staff UI and shoes source, tests, preview/confirm/cancel and persistence evidence

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 02.06 — Allow clothing and color combinations without losing role identity.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — New staff wardrobe/customization requirement pending active owner | 🔴 RED — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No complete wardrobe/window acceptance in audited heads | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: New staff wardrobe/customization requirement pending active owner

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests present: No outcome-specific implementation tests in audited set

Visual acceptance: No complete wardrobe/window acceptance in audited heads

Missing work / next action: Integration coordinator must obtain frozen staff UI and shoes source, tests, preview/confirm/cancel and persistence evidence

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 02.07 — Dedicated customization window with true preview, explicit confirm and full cancellation.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — New staff wardrobe/customization requirement pending active owner | 🔴 RED — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No complete wardrobe/window acceptance in audited heads | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: New staff wardrobe/customization requirement pending active owner

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests present: No outcome-specific implementation tests in audited set

Visual acceptance: No complete wardrobe/window acceptance in audited heads

Missing work / next action: Integration coordinator must obtain frozen staff UI and shoes source, tests, preview/confirm/cancel and persistence evidence

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

> Current wardrobe order (user2026-10-13): finish the real3D character foundation01.01 first, then adapt and qualify modular customer outfits03.01–03.08. PR129 is closed without merge; head1109c78 and its original assets/contracts/tests/captures remain historical reusable work. Do not revive its old2D bear implementation as a release bridge or ask its pixels to be approved again. Existing staff/character ownership is retained; no production restart is requested.

### 03.01 — Generate genuinely modular outfits rather than choosing fixed prebuilt sets.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Candidate PR129 at1109c78; base93a4221b. Item-level acceptance pending; full revision below. | 🟡 YELLOW — PR129 focused local checks passed; item-level and integrated acceptance pending; Web pending | 🔴 RED — No complete modular outfit acceptance in audited heads | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: Candidate customer wardrobe in Draft PR129, head1109c78b71b35580861b4164b31439456caa444e, base main93a4221b; full acceptance pending

Historical baseline code links below are comparison evidence, not the current PR129 implementation. Current candidate: https://github.com/yiyousiow000814/little-leaf/pull/129 at1109c78b71b35580861b4164b31439456caa444e.

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests evidence: historical audit had no item-specific tests. Current PR129 focused local checks passed; full item mapping and Web acceptance remain pending.

Visual acceptance: No complete modular outfit acceptance in audited heads

Missing work / next action: Deferred until the accepted real3D character foundation01.01. Then use preserved PR129 contracts/source as reference for current modular outfits, stable visit IDs/save compatibility and species/directional integration; shoes remain separate. PR129 is closed, not awaiting oldbear visual approval.

Principal implementation history: closed PR129, preserved head1109c78b71b35580861b4164b31439456caa444e/base93a4221b. Its local results remain source-bound history; the next implementation follows real3D foundation01.01 with current integration gates. Shoes remain a separate owner scope.

### 03.02 — Keep each customer's appearance stable and restore it faithfully after save/load.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Candidate PR129 at1109c78; base93a4221b. Item-level acceptance pending; full revision below. | 🟡 YELLOW — PR129 focused local checks passed; item-level and integrated acceptance pending; Web pending | 🔴 RED — No complete modular outfit acceptance in audited heads | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: Candidate customer wardrobe in Draft PR129, head1109c78b71b35580861b4164b31439456caa444e, base main93a4221b; full acceptance pending

Historical baseline code links below are comparison evidence, not the current PR129 implementation. Current candidate: https://github.com/yiyousiow000814/little-leaf/pull/129 at1109c78b71b35580861b4164b31439456caa444e.

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests evidence: historical audit had no item-specific tests. Current PR129 focused local checks passed; full item mapping and Web acceptance remain pending.

Visual acceptance: No complete modular outfit acceptance in audited heads

Missing work / next action: Deferred until the accepted real3D character foundation01.01. Then use preserved PR129 contracts/source as reference for current modular outfits, stable visit IDs/save compatibility and species/directional integration; shoes remain separate. PR129 is closed, not awaiting oldbear visual approval.

Principal implementation history: closed PR129, preserved head1109c78b71b35580861b4164b31439456caa444e/base93a4221b. Its local results remain source-bound history; the next implementation follows real3D foundation01.01 with current integration gates. Shoes remain a separate owner scope.

### 03.03 — Combine upper/lower clothing including trousers/skirts and color choices.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Candidate PR129 at1109c78; base93a4221b. Item-level acceptance pending; full revision below. | 🟡 YELLOW — PR129 focused local checks passed; item-level and integrated acceptance pending; Web pending | 🔴 RED — No complete modular outfit acceptance in audited heads | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: Candidate customer wardrobe in Draft PR129, head1109c78b71b35580861b4164b31439456caa444e, base main93a4221b; full acceptance pending

Historical baseline code links below are comparison evidence, not the current PR129 implementation. Current candidate: https://github.com/yiyousiow000814/little-leaf/pull/129 at1109c78b71b35580861b4164b31439456caa444e.

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests evidence: historical audit had no item-specific tests. Current PR129 focused local checks passed; full item mapping and Web acceptance remain pending.

Visual acceptance: No complete modular outfit acceptance in audited heads

Missing work / next action: Deferred until the accepted real3D character foundation01.01. Then use preserved PR129 contracts/source as reference for current modular outfits, stable visit IDs/save compatibility and species/directional integration; shoes remain separate. PR129 is closed, not awaiting oldbear visual approval.

Principal implementation history: closed PR129, preserved head1109c78b71b35580861b4164b31439456caa444e/base93a4221b. Its local results remain source-bound history; the next implementation follows real3D foundation01.01 with current integration gates. Shoes remain a separate owner scope.

### 03.04 — Combine shoes and stockings/socks; show them cleanly from every direction.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Candidate PR129 at1109c78; base93a4221b. Item-level acceptance pending; full revision below. | 🟡 YELLOW — PR129 focused local checks passed; item-level and integrated acceptance pending; Web pending | 🔴 RED — No complete modular outfit acceptance in audited heads | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: Candidate customer wardrobe in Draft PR129, head1109c78b71b35580861b4164b31439456caa444e, base main93a4221b; full acceptance pending

Historical baseline code links below are comparison evidence, not the current PR129 implementation. Current candidate: https://github.com/yiyousiow000814/little-leaf/pull/129 at1109c78b71b35580861b4164b31439456caa444e.

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests evidence: historical audit had no item-specific tests. Current PR129 focused local checks passed; full item mapping and Web acceptance remain pending.

Visual acceptance: No complete modular outfit acceptance in audited heads

Missing work / next action: Deferred until the accepted real3D character foundation01.01. Then use preserved PR129 contracts/source as reference for current modular outfits, stable visit IDs/save compatibility and species/directional integration; shoes remain separate. PR129 is closed, not awaiting oldbear visual approval.

Principal implementation history: closed PR129, preserved head1109c78b71b35580861b4164b31439456caa444e/base93a4221b. Its local results remain source-bound history; the next implementation follows real3D foundation01.01 with current integration gates. Shoes remain a separate owner scope.

### 03.05 — Support compatible glasses, hats, ribbons and back bows; clips remain flat and hat/headband geometry avoids ear collisions.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Candidate PR129 at1109c78; base93a4221b. Item-level acceptance pending; full revision below. | 🟡 YELLOW — PR129 focused local checks passed; item-level and integrated acceptance pending; Web pending | 🔴 RED — No complete modular outfit acceptance in audited heads | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: Candidate customer wardrobe in Draft PR129, head1109c78b71b35580861b4164b31439456caa444e, base main93a4221b; full acceptance pending

Historical baseline code links below are comparison evidence, not the current PR129 implementation. Current candidate: https://github.com/yiyousiow000814/little-leaf/pull/129 at1109c78b71b35580861b4164b31439456caa444e.

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests evidence: historical audit had no item-specific tests. Current PR129 focused local checks passed; full item mapping and Web acceptance remain pending.

Visual acceptance: No complete modular outfit acceptance in audited heads

Missing work / next action: Deferred until the accepted real3D character foundation01.01. Then use preserved PR129 contracts/source as reference for current modular outfits, stable visit IDs/save compatibility and species/directional integration; shoes remain separate. PR129 is closed, not awaiting oldbear visual approval.

Principal implementation history: closed PR129, preserved head1109c78b71b35580861b4164b31439456caa444e/base93a4221b. Its local results remain source-bound history; the next implementation follows real3D foundation01.01 with current integration gates. Shoes remain a separate owner scope.

### 03.06 — Fit clothes and head accessories to every supported species and check clipping through idle, walking, seating and work poses.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Candidate PR129 at1109c78; base93a4221b. Item-level acceptance pending; full revision below. | 🟡 YELLOW — PR129 focused local checks passed; item-level and integrated acceptance pending; Web pending | 🔴 RED — No complete modular outfit acceptance in audited heads | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/117)

Code status: Candidate customer wardrobe in Draft PR129, head1109c78b71b35580861b4164b31439456caa444e, base main93a4221b; full acceptance pending

Historical baseline code links below are comparison evidence, not the current PR129 implementation. Current candidate: https://github.com/yiyousiow000814/little-leaf/pull/129 at1109c78b71b35580861b4164b31439456caa444e.

Exact code evidence: [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests evidence: historical audit had no item-specific tests. Current PR129 focused local checks passed; full item mapping and Web acceptance remain pending.

Visual acceptance: No complete modular outfit acceptance in audited heads

Missing work / next action: Deferred until the accepted real3D character foundation01.01. Then use preserved PR129 contracts/source as reference for current modular outfits, stable visit IDs/save compatibility and species/directional integration; shoes remain separate. PR129 is closed, not awaiting oldbear visual approval.

Principal implementation history: closed PR129, preserved head1109c78b71b35580861b4164b31439456caa444e/base93a4221b. Its local results remain source-bound history; the next implementation follows real3D foundation01.01 with current integration gates. Shoes remain a separate owner scope.

### 04.01 — Suitable furniture occupies the complete standard grid cell without silently changing logical footprints.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟢 GREEN — Full-cell, grounded cabinet candidate #91 | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — Cabinet paired workflow success; native contact review still required by PR | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/118)

Code status: Full-cell, grounded cabinet candidate #91

Exact code evidence: [illustrated_furniture.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/scripts/illustrated_furniture.gd); [kitchen_worktop_geometry.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/scripts/kitchen_worktop_geometry.gd)

Tests present: [test_modular_cabinets.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/tests/test_modular_cabinets.gd); [test_stove_full_tile.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/tests/test_stove_full_tile.gd)

Visual acceptance: Cabinet paired workflow success; native contact review still required by PR

Missing work / next action: Exact integrated floor footprints, sink reach and checkout proportion approval

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 04.02 — Counters are lower, floor-mounted and have no legs.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟢 GREEN — Full-cell, grounded cabinet candidate #91 | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — Cabinet paired workflow success; native contact review still required by PR | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/118)

Code status: Full-cell, grounded cabinet candidate #91

Exact code evidence: [illustrated_furniture.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/scripts/illustrated_furniture.gd); [kitchen_worktop_geometry.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/scripts/kitchen_worktop_geometry.gd)

Tests present: [test_modular_cabinets.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/tests/test_modular_cabinets.gd); [test_stove_full_tile.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/tests/test_stove_full_tile.gd)

Visual acceptance: Cabinet paired workflow success; native contact review still required by PR

Missing work / next action: Exact integrated floor footprints, sink reach and checkout proportion approval

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 04.03 — Stove/pot scale and chef hand/body contact work together through cooking and pickup.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Grounded stove candidate plus direct pickup delta #104 | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — Exact-head pickup production workflow success; 56-frame review claimed for earlier byte-identical candidate | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/118)

Code status: Grounded stove candidate plus direct pickup delta #104

Exact code evidence: [cooking_tool_pose.gd](https://github.com/yiyousiow000814/little-leaf/blob/ae7ca9aeaf7ecde707494276682950d55dcb1ced/scripts/cooking_tool_pose.gd); [cafe_stove_layout.gd](https://github.com/yiyousiow000814/little-leaf/blob/ae7ca9aeaf7ecde707494276682950d55dcb1ced/scripts/cafe_stove_layout.gd); [cafe_chef_pickup_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/ae7ca9aeaf7ecde707494276682950d55dcb1ced/scripts/cafe_chef_pickup_art.gd)

Tests present: [test_food_contact.gd](https://github.com/yiyousiow000814/little-leaf/blob/ae7ca9aeaf7ecde707494276682950d55dcb1ced/tests/test_food_contact.gd); [test_stove_output_geometry.gd](https://github.com/yiyousiow000814/little-leaf/blob/ae7ca9aeaf7ecde707494276682950d55dcb1ced/tests/test_stove_output_geometry.gd); [test_chef_pickup_pose.gd](https://github.com/yiyousiow000814/little-leaf/blob/ae7ca9aeaf7ecde707494276682950d55dcb1ced/tests/test_chef_pickup_pose.gd)

Visual acceptance: Exact-head pickup production workflow success; 56-frame review claimed for earlier byte-identical candidate

Missing work / next action: Integrated cook/pickup contacts and all rotations with released cleanup/tutorial retained

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 04.04 — Chairs have refined details, thin seat edges and no ground projection/shadow.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🔴 RED — Existing chair art; new thin-edge/no-shadow refinement not established | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No requested chair refinement acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/118)

Code status: Existing chair art; new thin-edge/no-shadow refinement not established

Exact code evidence: [illustrated_furniture.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/illustrated_furniture.gd)

Tests present: [test_chair_ground_contact.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_chair_ground_contact.gd); [test_dining_occlusion.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_dining_occlusion.gd)

Visual acceptance: No requested chair refinement acceptance

Missing work / next action: Review thin seat edges and remove chair ground projections/shadows; retain material-plane shading

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 04.05 — Keep dining tables clear during service and after cleanup

The #100 flower study below is archived evidence only. Its decorative scope is retired.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Flower arrangement candidate #100 | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — Exact-head head/flower visual workflow failed | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/118)

Code status: Flower arrangement candidate #100

Exact code evidence: [illustrated_cafe.gd](https://github.com/yiyousiow000814/little-leaf/blob/aea07424f55a996003e9230b098615392af65114/scripts/illustrated_cafe.gd)

Tests present: [capture_art_polish.gd](https://github.com/yiyousiow000814/little-leaf/blob/aea07424f55a996003e9230b098615392af65114/tests/capture_art_polish.gd)

Visual acceptance: Exact-head head/flower visual workflow failed

Current check — Verify bare tables before service and after cleanup, including seasonal variants.

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 04.06 — Refine checkout display and button details while preserving cashier contact.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Existing checkout plus lower cabinet #91; display/button refinement not accepted | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — Cabinet capture exists; complete checkout detail acceptance pending | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/118)

Code status: Existing checkout plus lower cabinet #91; display/button refinement not accepted

Exact code evidence: [cafe_checkout_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/scripts/cafe_checkout_art.gd)

Tests present: [test_modular_cabinets.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/tests/test_modular_cabinets.gd)

Visual acceptance: Cabinet capture exists; complete checkout detail acceptance pending

Missing work / next action: Review checkout display/buttons and cashier physical contact at normal scale

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 04.07 — Refine the sink rim and occlusion during washing so hands/plates remain believable.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Existing washing action and #91 sink stance/art adjustments; refinement incomplete | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — Cabinet workflow success is not dedicated sink-cycle acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/118)

Code status: Existing washing action and #91 sink stance/art adjustments; refinement incomplete

Exact code evidence: [cafe_sink_wash_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/scripts/cafe_sink_wash_art.gd); [illustrated_furniture.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/scripts/illustrated_furniture.gd)

Tests present: [test_sink_basin_visual.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/tests/test_sink_basin_visual.gd); [test_sink_wash_action.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/tests/test_sink_wash_action.gd); [test_build_actor_positions.gd](https://github.com/yiyousiow000814/little-leaf/blob/104bcf116745f6496ca4dfb4853bc6b9e7f240a7/tests/test_build_actor_positions.gd)

Visual acceptance: Cabinet workflow success is not dedicated sink-cycle acceptance

Missing work / next action: Production rim/hand/plate local occlusion through washing phases and rotations

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 05.01 — Use a coherent depth-ordering system for people and objects.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Existing depth/contact mechanisms; #93 defines broader standard only | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No integrated new shared-depth acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/118)

Code status: Existing depth/contact mechanisms; #93 defines broader standard only

Exact code evidence: [illustrated_cafe.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/illustrated_cafe.gd); [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests present: [test_dining_occlusion.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_dining_occlusion.gd); [test_arm_occlusion.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_arm_occlusion.gd); [test_chair_ground_contact.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_chair_ground_contact.gd)

Visual acceptance: No integrated new shared-depth acceptance

Missing work / next action: Review chairs, held objects, foot roots and markers after character/furniture composition

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 05.02 — Layer bodies, chair backs and held objects correctly through transitions.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Existing depth/contact mechanisms; #93 defines broader standard only | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No integrated new shared-depth acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/118)

Code status: Existing depth/contact mechanisms; #93 defines broader standard only

Exact code evidence: [illustrated_cafe.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/illustrated_cafe.gd); [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests present: [test_dining_occlusion.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_dining_occlusion.gd); [test_arm_occlusion.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_arm_occlusion.gd); [test_chair_ground_contact.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_chair_ground_contact.gd)

Visual acceptance: No integrated new shared-depth acceptance

Missing work / next action: Review chairs, held objects, foot roots and markers after character/furniture composition

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 05.03 — Align feet, floor markers and furniture ground contact consistently.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Existing depth/contact mechanisms; #93 defines broader standard only | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No integrated new shared-depth acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/118)

Code status: Existing depth/contact mechanisms; #93 defines broader standard only

Exact code evidence: [illustrated_cafe.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/illustrated_cafe.gd); [directional_character_art.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/directional_character_art.gd)

Tests present: [test_dining_occlusion.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_dining_occlusion.gd); [test_arm_occlusion.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_arm_occlusion.gd); [test_chair_ground_contact.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_chair_ground_contact.gd)

Visual acceptance: No integrated new shared-depth acceptance

Missing work / next action: Review chairs, held objects, foot roots and markers after character/furniture composition

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 06.01 — Clear the original red placement cell while moving an item.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟢 GREEN — Editor preview/selection candidate #103 | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — Exact-head editor native workflow passed; ten PNG inspections reported in PR | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/103)

Code status: Editor preview/selection candidate #103

Exact code evidence: [illustrated_cafe.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/illustrated_cafe.gd); [illustrated_openings.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/illustrated_openings.gd)

Tests present: [test_editing_visual_feedback.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_editing_visual_feedback.gd)

Visual acceptance: Exact-head editor native workflow passed; ten PNG inspections reported in PR

Missing work / next action: Integrated door selection and moving-original-cell captures

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 06.02 — Make selected objects, particularly doors, visually clear.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟢 GREEN — Editor preview/selection candidate #103 | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — Exact-head editor native workflow passed; ten PNG inspections reported in PR | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/103)

Code status: Editor preview/selection candidate #103

Exact code evidence: [illustrated_cafe.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/illustrated_cafe.gd); [illustrated_openings.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/illustrated_openings.gd)

Tests present: [test_editing_visual_feedback.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_editing_visual_feedback.gd)

Visual acceptance: Exact-head editor native workflow passed; ten PNG inspections reported in PR

Missing work / next action: Integrated door selection and moving-original-cell captures

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 06.03 — Select scene objects across shop categories, including a wall while browsing Tables.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟢 GREEN — Cross-category world selection candidate #103 | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — Editor native workflow passed | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/103)

Code status: Cross-category world selection candidate #103

Exact code evidence: [cafe_interaction.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_interaction.gd); [cafe_compact_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_compact_ui.gd)

Tests present: [test_cross_category_selection.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_cross_category_selection.gd)

Visual acceptance: Editor native workflow passed

Missing work / next action: Integrated wall selection while browsing Tables; input/touch ownership

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 06.04 — Show true floor colors without red/cyan preview tint.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟢 GREEN — True-color floor inspection/hide-objects candidate #103 | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — Editor native workflow passed with portrait/landscape scenes | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/103)

Code status: True-color floor inspection/hide-objects candidate #103

Exact code evidence: [cafe_build_tools.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_build_tools.gd); [illustrated_cafe.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/illustrated_cafe.gd)

Tests present: [test_floor_inspection.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_floor_inspection.gd)

Visual acceptance: Editor native workflow passed with portrait/landscape scenes

Missing work / next action: Integrated enter/exit/resize and restoration of objects

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 06.05 — Temporarily hide scene objects to inspect the floor.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟢 GREEN — True-color floor inspection/hide-objects candidate #103 | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — Editor native workflow passed with portrait/landscape scenes | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/103)

Code status: True-color floor inspection/hide-objects candidate #103

Exact code evidence: [cafe_build_tools.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_build_tools.gd); [illustrated_cafe.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/illustrated_cafe.gd)

Tests present: [test_floor_inspection.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_floor_inspection.gd)

Visual acceptance: Editor native workflow passed with portrait/landscape scenes

Missing work / next action: Integrated enter/exit/resize and restoration of objects

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 06.06 — Drag-paint floors in atomic batches.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟢 GREEN — Atomic floor/wall planner and stroke candidate #103 | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — Editor native workflow passed with Pay 40/165 scenes | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/103)

Code status: Atomic floor/wall planner and stroke candidate #103

Exact code evidence: [cafe_paint_plan.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_paint_plan.gd); [cafe_paint_stroke.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_paint_stroke.gd)

Tests present: [test_atomic_paint_plan.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_atomic_paint_plan.gd); [test_paint_stroke_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_paint_stroke_ui.gd)

Visual acceptance: Editor native workflow passed with Pay 40/165 scenes

Missing work / next action: Integrated one-wallet-change/one-save; cancel, focus loss, recovery and stale-layout cases

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 06.07 — Drag-paint walls in atomic batches.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟢 GREEN — Atomic floor/wall planner and stroke candidate #103 | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — Editor native workflow passed with Pay 40/165 scenes | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/103)

Code status: Atomic floor/wall planner and stroke candidate #103

Exact code evidence: [cafe_paint_plan.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_paint_plan.gd); [cafe_paint_stroke.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_paint_stroke.gd)

Tests present: [test_atomic_paint_plan.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_atomic_paint_plan.gd); [test_paint_stroke_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_paint_stroke_ui.gd)

Visual acceptance: Editor native workflow passed with Pay 40/165 scenes

Missing work / next action: Integrated one-wallet-change/one-save; cancel, focus loss, recovery and stale-layout cases

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 06.08 — Show batch quantity/price clearly with centered layout.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟢 GREEN — Responsive and optical quantity/coin/price layout candidate #106 | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — PR reports 24 pixel comparisons/62 geometry assertions; editor workflow success alone is not optical proof | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/106)

Code status: Responsive and optical quantity/coin/price layout candidate #106

Exact code evidence: [cafe_shop_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/0669d2ca54007c03595ecfc1e72d360ab9103b15/scripts/cafe_shop_ui.gd); [verify_action_board_ink.py](https://github.com/yiyousiow000814/little-leaf/blob/0669d2ca54007c03595ecfc1e72d360ab9103b15/qa/verify_action_board_ink.py)

Tests present: [test_stroke_price_layout.gd](https://github.com/yiyousiow000814/little-leaf/blob/0669d2ca54007c03595ecfc1e72d360ab9103b15/tests/test_stroke_price_layout.gd); [test_selected_tile_resize.gd](https://github.com/yiyousiow000814/little-leaf/blob/0669d2ca54007c03595ecfc1e72d360ab9103b15/tests/test_selected_tile_resize.gd)

Visual acceptance: PR reports 24 pixel comparisons/62 geometry assertions; editor workflow success alone is not optical proof

Missing work / next action: Retain final optical captures/measurement receipts and integrated viewport review

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 06.09 — Keep furniture available/unavailable colors consistent across floor materials.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟢 GREEN — Opaque placement colors candidate #106 | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — PR reports generated native three-floor comparison | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/106)

Code status: Opaque placement colors candidate #106

Exact code evidence: [cafe_placement_feedback.gd](https://github.com/yiyousiow000814/little-leaf/blob/0669d2ca54007c03595ecfc1e72d360ab9103b15/scripts/cafe_placement_feedback.gd)

Tests present: [test_placement_feedback_colors.gd](https://github.com/yiyousiow000814/little-leaf/blob/0669d2ca54007c03595ecfc1e72d360ab9103b15/tests/test_placement_feedback_colors.gd)

Visual acceptance: PR reports generated native three-floor comparison

Missing work / next action: Integrated warm oak/cream/sage validity feedback with distinct borders/symbols

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 06.10 — Use one natural continuous fine outline for floor selection.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟢 GREEN — Continuous material/perimeter candidate #106 | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — PR reports actual native four-tile captures | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/106)

Code status: Continuous material/perimeter candidate #106

Exact code evidence: [cafe_tile_paint_preview.gd](https://github.com/yiyousiow000814/little-leaf/blob/0669d2ca54007c03595ecfc1e72d360ab9103b15/scripts/cafe_tile_paint_preview.gd)

Tests present: [test_tile_paint_perimeter.gd](https://github.com/yiyousiow000814/little-leaf/blob/0669d2ca54007c03595ecfc1e72d360ab9103b15/tests/test_tile_paint_perimeter.gd)

Visual acceptance: PR reports actual native four-tile captures

Missing work / next action: Integrated seam/material and invalid-stroke visual checks

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 06.11 — Remove duplicate or unhelpful tooltips.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Candidate input/tooltip adjustments; complete tooltip outcome not established | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No dedicated tooltip visual acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/103)

Code status: Candidate input/tooltip adjustments; complete tooltip outcome not established

Exact code evidence: [cafe_compact_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_compact_ui.gd); [cafe_shop_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_shop_ui.gd)

Tests present: [test_cross_category_selection.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_cross_category_selection.gd)

Visual acceptance: No dedicated tooltip visual acceptance

Missing work / next action: Inventory all shop/scene tooltip duplicates across pointer/touch layouts

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 07.01 — Original and newly purchased doors/windows/walls support consistent buy, sell and move actions with correct ownership/payment provenance.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Original/purchased wall transactions plus existing openings; partial until all provenance cases accepted | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — Editor wall actions captured; all doors/windows provenance not visually accepted | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/119)

Code status: Original/purchased wall transactions plus existing openings; partial until all provenance cases accepted

Exact code evidence: [cafe_wall_transactions.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_wall_transactions.gd); [cafe_shell_segments.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_shell_segments.gd); [cafe_model.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_model.gd)

Tests present: [test_wall_transactions.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_wall_transactions.gd); [test_wall_move_sell_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_wall_move_sell_ui.gd); [test_existing_wall_actions.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_existing_wall_actions.gd)

Visual acceptance: Editor wall actions captured; all doors/windows provenance not visually accepted

Missing work / next action: Integrated old/new buy/move/sell, hosted-opening support, tombstones and reject double sale

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 07.02 — Doors have consistent one-grid-cell width and visual size. Existing 0.76-width historical doors are not already normalized by PR #103; compatibility and visual migration remain explicit gates.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — New doors 1.0; historical .76 width explicitly preserved by #103 | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — Historical-door migration absent | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/119)

Code status: New doors 1.0; historical .76 width explicitly preserved by #103

Exact code evidence: [cafe_wall_openings.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_wall_openings.gd); [cafe_model.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_model.gd)

Tests present: [test_starter_door_grid.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_starter_door_grid.gd); [wall_compatibility_layout.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/wall_compatibility_layout.gd)

Visual acceptance: Historical-door migration absent

Missing work / next action: Design and compatibility-safe visual migration; old ownership and offsets must remain valid

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 07.03 — Customers and staff enter/exit through actual doors or missing-wall openings.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Existing opening/owned-floor routing; #103 adds removed-shell collision hosts | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No integrated door/missing-wall/unowned-land acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/119)

Code status: Existing opening/owned-floor routing; #103 adds removed-shell collision hosts

Exact code evidence: [cafe_model.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_model.gd); [cafe_shell_segments.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_shell_segments.gd)

Tests present: [test_departing_route_edit.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_departing_route_edit.gd); [test_existing_wall_actions.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_existing_wall_actions.gd)

Visual acceptance: No integrated door/missing-wall/unowned-land acceptance

Missing work / next action: Owner routing result; verify exterior joins, all staff/customer routes, missing shell and purchased land

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 07.04 — Never route through unpurchased land.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Existing opening/owned-floor routing; #103 adds removed-shell collision hosts | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No integrated door/missing-wall/unowned-land acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/119)

Code status: Existing opening/owned-floor routing; #103 adds removed-shell collision hosts

Exact code evidence: [cafe_model.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_model.gd); [cafe_shell_segments.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_shell_segments.gd)

Tests present: [test_departing_route_edit.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_departing_route_edit.gd); [test_existing_wall_actions.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_existing_wall_actions.gd)

Visual acceptance: No integrated door/missing-wall/unowned-land acceptance

Missing work / next action: Owner routing result; verify exterior joins, all staff/customer routes, missing shell and purchased land

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 07.05 — Make door movement and the parking/land purchase entry point easier to discover.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Wall actions exist; land/discovery improvement incomplete | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — Wall actions captured, discovery not accepted | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/119)

Code status: Wall actions exist; land/discovery improvement incomplete

Exact code evidence: [cafe_compact_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_compact_ui.gd)

Tests present: [test_wall_move_sell_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_wall_move_sell_ui.gd); [test_parking_decor_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_parking_decor_ui.gd)

Visual acceptance: Wall actions captured, discovery not accepted

Missing work / next action: Product review door-move entry and parking/land purchase discovery

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 08.01 — Assign an available reachable dining place before entry.

[Current acceptance](#arrival-policy) · The following October evidence and contract links describe the retired queue implementation only.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Required new reception flow absent from audited PRs; existing outside FIFO queue remains | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No new reception production acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/119)

Code status: Required new reception flow absent from audited PRs; existing outside FIFO queue remains

Exact code evidence: [cafe_outside_queue.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_outside_queue.gd); [cafe_model.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_model.gd)

Tests present: [test_outside_queue.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_outside_queue.gd); [test_departing_route_service.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_departing_route_service.gd)

Visual acceptance: No new reception production acceptance

Missing work / next action: Frozen owner reception result: enter-first, dirty/waiting-chair ownership, refill, blocked admission and departure clearance

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 08.02 — Leave naturally along the sidewalk when full. No indoor or outdoor line.

[Current acceptance](#arrival-policy) · The following October evidence and contract links describe the retired queue implementation only.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Required new reception flow absent from audited PRs; existing outside FIFO queue remains | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No new reception production acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/119)

Code status: Required new reception flow absent from audited PRs; existing outside FIFO queue remains

Exact code evidence: [cafe_outside_queue.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_outside_queue.gd); [cafe_model.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_model.gd)

Tests present: [test_outside_queue.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_outside_queue.gd); [test_departing_route_service.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_departing_route_service.gd)

Visual acceptance: No new reception production acceptance

Missing work / next action: Frozen owner reception result: enter-first, dirty/waiting-chair ownership, refill, blocked admission and departure clearance

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 08.03 — Distinguish blocked access from capacity. Never use unpaired chairs for waiting.

[Current acceptance](#arrival-policy) · The following October evidence and contract links describe the retired queue implementation only.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Required new reception flow absent from audited PRs; existing outside FIFO queue remains | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No new reception production acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/119)

Code status: Required new reception flow absent from audited PRs; existing outside FIFO queue remains

Exact code evidence: [cafe_outside_queue.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_outside_queue.gd); [cafe_model.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_model.gd)

Tests present: [test_outside_queue.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_outside_queue.gd); [test_departing_route_service.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_departing_route_service.gd)

Visual acceptance: No new reception production acceptance

Missing work / next action: Frozen owner reception result: enter-first, dirty/waiting-chair ownership, refill, blocked admission and departure clearance

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 08.04 — Allow seated dirty-table waits with a dirty-table icon, then both dirt and dissatisfaction until cleaned.

[Current acceptance](#arrival-policy) · The following October evidence and contract links describe the retired queue implementation only.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Required new reception flow absent from audited PRs; existing outside FIFO queue remains | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No new reception production acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/119)

Code status: Required new reception flow absent from audited PRs; existing outside FIFO queue remains

Exact code evidence: [cafe_outside_queue.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_outside_queue.gd); [cafe_model.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_model.gd)

Tests present: [test_outside_queue.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_outside_queue.gd); [test_departing_route_service.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_departing_route_service.gd)

Visual acceptance: No new reception production acceptance

Missing work / next action: Frozen owner reception result: enter-first, dirty/waiting-chair ownership, refill, blocked admission and departure clearance

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 08.05 — Release claims safely during departure, rerouting and save recovery without recalling departed guests.

[Current acceptance](#arrival-policy) · The following October evidence and contract links describe the retired queue implementation only.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Required new reception flow absent from audited PRs; existing outside FIFO queue remains | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No new reception production acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/119)

Code status: Required new reception flow absent from audited PRs; existing outside FIFO queue remains

Exact code evidence: [cafe_outside_queue.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_outside_queue.gd); [cafe_model.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_model.gd)

Tests present: [test_outside_queue.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_outside_queue.gd); [test_departing_route_service.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_departing_route_service.gd)

Visual acceptance: No new reception production acceptance

Missing work / next action: Frozen owner reception result: enter-first, dirty/waiting-chair ownership, refill, blocked admission and departure clearance

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 09.01 — Use consistent eight-direction routing for customers, staff and cashier flows.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — New eight-direction flow absent from audited PRs; current model uses four cardinal directions | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — 50-case plan in #112 is not a run | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/119)

Code status: New eight-direction flow absent from audited PRs; current model uses four cardinal directions

Exact code evidence: [cafe_model.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_model.gd); [cafe_runtime_codec.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_runtime_codec.gd)

Tests present: [test_departing_route_edit.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_departing_route_edit.gd); [test_furniture_worker_egress.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_furniture_worker_egress.gd)

Visual acceptance: 50-case plan in #112 is not a run

Missing work / next action: Integration coordinator obtains routing owner source, corner guards, soft avoidance, replan/endpoints and old/new codec evidence

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 09.02 — Disallow diagonal corner cutting through walls, furniture or door frames.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — New eight-direction flow absent from audited PRs; current model uses four cardinal directions | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — 50-case plan in #112 is not a run | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/119)

Code status: New eight-direction flow absent from audited PRs; current model uses four cardinal directions

Exact code evidence: [cafe_model.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_model.gd); [cafe_runtime_codec.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_runtime_codec.gd)

Tests present: [test_departing_route_edit.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_departing_route_edit.gd); [test_furniture_worker_egress.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_furniture_worker_egress.gd)

Visual acceptance: 50-case plan in #112 is not a run

Missing work / next action: Integration coordinator obtains routing owner source, corner guards, soft avoidance, replan/endpoints and old/new codec evidence

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 09.03 — Replan correctly after layout changes without stale reservations.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — New eight-direction flow absent from audited PRs; current model uses four cardinal directions | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — 50-case plan in #112 is not a run | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/119)

Code status: New eight-direction flow absent from audited PRs; current model uses four cardinal directions

Exact code evidence: [cafe_model.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_model.gd); [cafe_runtime_codec.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_runtime_codec.gd)

Tests present: [test_departing_route_edit.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_departing_route_edit.gd); [test_furniture_worker_egress.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_furniture_worker_egress.gd)

Visual acceptance: 50-case plan in #112 is not a run

Missing work / next action: Integration coordinator obtains routing owner source, corner guards, soft avoidance, replan/endpoints and old/new codec evidence

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 09.04 — Use bounded soft person avoidance rather than hard mutual blocking.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — New eight-direction flow absent from audited PRs; current model uses four cardinal directions | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — 50-case plan in #112 is not a run | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/119)

Code status: New eight-direction flow absent from audited PRs; current model uses four cardinal directions

Exact code evidence: [cafe_model.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_model.gd); [cafe_runtime_codec.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_runtime_codec.gd)

Tests present: [test_departing_route_edit.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_departing_route_edit.gd); [test_furniture_worker_egress.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_furniture_worker_egress.gd)

Visual acceptance: 50-case plan in #112 is not a run

Missing work / next action: Integration coordinator obtains routing owner source, corner guards, soft avoidance, replan/endpoints and old/new codec evidence

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 09.05 — Resolve chair/equipment task endpoints and seat ownership correctly.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — New eight-direction flow absent from audited PRs; current model uses four cardinal directions | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — 50-case plan in #112 is not a run | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/119)

Code status: New eight-direction flow absent from audited PRs; current model uses four cardinal directions

Exact code evidence: [cafe_model.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_model.gd); [cafe_runtime_codec.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_runtime_codec.gd)

Tests present: [test_departing_route_edit.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_departing_route_edit.gd); [test_furniture_worker_egress.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_furniture_worker_egress.gd)

Visual acceptance: 50-case plan in #112 is not a run

Missing work / next action: Integration coordinator obtains routing owner source, corner guards, soft avoidance, replan/endpoints and old/new codec evidence

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 10.01 — Remove the new service flow's dependency on service counters while preserving existing ownership.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| Complete — Fresh preparation, delivery and reopening work without a service counter | Passed — Direct service, save/reload and legacy counter handoffs | Owner accepted the Windows and Chromium candidate | [PR #512](https://github.com/yiyousiow000814/little-leaf/pull/512) · [`ea6c646`](https://github.com/yiyousiow000814/little-leaf/commit/ea6c64628fcfc21992e012a10c49cf1079c78b94) | Pending |

Purchased counters retain their purchase basis and resale value. Legacy saves with a reservation, a plate at the counter or a waiter mid-pickup each completed one delivery and one payment. Current ownership checks retain one output per stove.

Exact code and checks: [main.gd](https://github.com/yiyousiow000814/little-leaf/blob/ea6c64628fcfc21992e012a10c49cf1079c78b94/game/scripts/main.gd) · [cafe_runtime_codec.gd](https://github.com/yiyousiow000814/little-leaf/blob/ea6c64628fcfc21992e012a10c49cf1079c78b94/game/scripts/persistence/cafe_runtime_codec.gd) · [test_fresh_service.gd](https://github.com/yiyousiow000814/little-leaf/blob/ea6c64628fcfc21992e012a10c49cf1079c78b94/tests/service/test_fresh_service.gd) · [Main Web CI](https://github.com/yiyousiow000814/little-leaf/actions/runs/48740486941) · [Main desktop qualification](https://github.com/yiyousiow000814/little-leaf/actions/runs/48740486935).

[Historical prototype #104](https://github.com/yiyousiow000814/little-leaf/pull/104) supplied compatible service logic and tests.

### 10.02 — Chef finishes at the stove, yields space, and the waiter physically picks up the plate.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| Complete — Covered meal replaces the pot at the same burner, and the chef clears the waiter’s approach | Passed — Four rotations, repeated orders, contention, blocked pickup, retry and stove reuse | Owner accepted the Windows and Chromium recordings | [PR #512](https://github.com/yiyousiow000814/little-leaf/pull/512) · [`ea6c646`](https://github.com/yiyousiow000814/little-leaf/commit/ea6c64628fcfc21992e012a10c49cf1079c78b94) | Pending |

The waiter takes the covered plate directly from the stove and serves it at the existing table contact. The pickup releases the stove for its next order. The production atlas files match the prior main bytes.

Exact code and checks: [illustrated_cafe.gd](https://github.com/yiyousiow000814/little-leaf/blob/ea6c64628fcfc21992e012a10c49cf1079c78b94/game/scripts/rendering/illustrated_cafe.gd) · [test_simple_kitchen.gd](https://github.com/yiyousiow000814/little-leaf/blob/ea6c64628fcfc21992e012a10c49cf1079c78b94/tests/service/test_simple_kitchen.gd) · [test_chef_pass_allocation.gd](https://github.com/yiyousiow000814/little-leaf/blob/ea6c64628fcfc21992e012a10c49cf1079c78b94/tests/service/test_chef_pass_allocation.gd) · [test_stove_pause_service.gd](https://github.com/yiyousiow000814/little-leaf/blob/ea6c64628fcfc21992e012a10c49cf1079c78b94/tests/service/test_stove_pause_service.gd) · [Main Web CI](https://github.com/yiyousiow000814/little-leaf/actions/runs/48740486941) · [Main desktop qualification](https://github.com/yiyousiow000814/little-leaf/actions/runs/48740486935).

### 10.03 — Do not give an unnecessary trash bin in a fresh start, but retain the item for optional shop purchase; preserve already-owned items and saved value.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🔴 RED — Not implemented in audited candidates; released model retains included_bin_pending and shop bin | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No new bin-free starter acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/120)

Code status: Not implemented in audited candidates; released model retains included_bin_pending and shop bin

Exact code evidence: [cafe_model.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_model.gd); [minimal_start.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/minimal_start.gd)

Tests present: [test_direct_janitor_cleanup.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_direct_janitor_cleanup.gd)

Visual acceptance: No new bin-free starter acceptance

Missing work / next action: Change fresh inventory separately; preserve owned bins/value and historic saves; do not restore candidate auto-bin insertion

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 11.01 — Hide buses and vehicles while in Decorate mode; restore correct live visibility on exit.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟢 GREEN — Decorate bus/vehicle visibility candidate #103 | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — Editor native workflow exists; traffic-specific cycle acceptance pending | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/120)

Code status: Decorate bus/vehicle visibility candidate #103

Exact code evidence: [exterior_environment.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/exterior_environment.gd); [illustrated_cafe.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/illustrated_cafe.gd)

Tests present: [test_editing_visual_feedback.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_editing_visual_feedback.gd); [test_parking_render.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_parking_render.gd)

Visual acceptance: Editor native workflow exists; traffic-specific cycle acceptance pending

Missing work / next action: Integrated live/decorate/exit visibility including parking and bus

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 11.02 — Buses arrive and depart in distinct trips.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Distinct bus trips absent; static draw_bus(BUS_POSITION) remains | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No new trip/lane production acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/120)

Code status: Distinct bus trips absent; static draw_bus(BUS_POSITION) remains

Exact code evidence: [exterior_environment.gd](https://github.com/yiyousiow000814/little-leaf/blob/0669d2ca54007c03595ecfc1e72d360ab9103b15/scripts/exterior_environment.gd)

Tests present: [test_bus_stop.gd](https://github.com/yiyousiow000814/little-leaf/blob/0669d2ca54007c03595ecfc1e72d360ab9103b15/tests/test_bus_stop.gd)

Visual acceptance: No new trip/lane production acceptance

Missing work / next action: Implement trips/lane direction with bounded clocks; keep paused/edit visibility behavior

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 11.03 — Bus direction matches its lane.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Distinct bus trips absent; static draw_bus(BUS_POSITION) remains | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No new trip/lane production acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/120)

Code status: Distinct bus trips absent; static draw_bus(BUS_POSITION) remains

Exact code evidence: [exterior_environment.gd](https://github.com/yiyousiow000814/little-leaf/blob/0669d2ca54007c03595ecfc1e72d360ab9103b15/scripts/exterior_environment.gd)

Tests present: [test_bus_stop.gd](https://github.com/yiyousiow000814/little-leaf/blob/0669d2ca54007c03595ecfc1e72d360ab9103b15/tests/test_bus_stop.gd)

Visual acceptance: No new trip/lane production acceptance

Missing work / next action: Implement trips/lane direction with bounded clocks; keep paused/edit visibility behavior

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 11.04 — Fix the fine white seam at the bus platform.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Existing environment artwork only; requested refinements absent from scoped candidates | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — Historical environment images are not new outcome acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/120)

Code status: Existing environment artwork only; requested refinements absent from scoped candidates

Exact code evidence: [exterior_environment.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/exterior_environment.gd)

Tests present: [test_bus_stop.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_bus_stop.gd)

Visual acceptance: Historical environment images are not new outcome acceptance

Missing work / next action: New exact-source native/browser platform seam, bench, sign and both-curb/grass review

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 11.05 — Refine bus-stop benches.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Existing environment artwork only; requested refinements absent from scoped candidates | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — Historical environment images are not new outcome acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/120)

Code status: Existing environment artwork only; requested refinements absent from scoped candidates

Exact code evidence: [exterior_environment.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/exterior_environment.gd)

Tests present: [test_bus_stop.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_bus_stop.gd)

Visual acceptance: Historical environment images are not new outcome acceptance

Missing work / next action: New exact-source native/browser platform seam, bench, sign and both-curb/grass review

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 11.06 — Refine bus-stop sign artwork.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Existing environment artwork only; requested refinements absent from scoped candidates | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — Historical environment images are not new outcome acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/120)

Code status: Existing environment artwork only; requested refinements absent from scoped candidates

Exact code evidence: [exterior_environment.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/exterior_environment.gd)

Tests present: [test_bus_stop.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_bus_stop.gd)

Visual acceptance: Historical environment images are not new outcome acceptance

Missing work / next action: New exact-source native/browser platform seam, bench, sign and both-curb/grass review

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 11.07 — Connect both road curbs and corridor grass naturally.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Existing environment artwork only; requested refinements absent from scoped candidates | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — Historical environment images are not new outcome acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/120)

Code status: Existing environment artwork only; requested refinements absent from scoped candidates

Exact code evidence: [exterior_environment.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/exterior_environment.gd)

Tests present: [test_bus_stop.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_bus_stop.gd)

Visual acceptance: Historical environment images are not new outcome acceptance

Missing work / next action: New exact-source native/browser platform seam, bench, sign and both-curb/grass review

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 12.01 — Settings orders Inbox, Updates and Help in that sequence.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Absent from requested source set; Settings still Inbox, Help & Updates, Log and Close button | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No requested Settings/order/X-close acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/120)

Code status: Absent from requested source set; Settings still Inbox, Help & Updates, Log and Close button

Exact code evidence: [cafe_settings.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_settings.gd); [cafe_compact_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_compact_ui.gd)

Tests present: [test_cloud_settings.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_cloud_settings.gd)

Visual acceptance: No requested Settings/order/X-close acceptance

Missing work / next action: Obtain separate Settings source; preserve cloud controls and Help recovery/log entry behavior

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 12.02 — Move Log into Help.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Absent from requested source set; Settings still Inbox, Help & Updates, Log and Close button | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No requested Settings/order/X-close acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/120)

Code status: Absent from requested source set; Settings still Inbox, Help & Updates, Log and Close button

Exact code evidence: [cafe_settings.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_settings.gd); [cafe_compact_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_compact_ui.gd)

Tests present: [test_cloud_settings.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_cloud_settings.gd)

Visual acceptance: No requested Settings/order/X-close acceptance

Missing work / next action: Obtain separate Settings source; preserve cloud controls and Help recovery/log entry behavior

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 12.03 — Use an X inside the panel's upper-right corner for close.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Absent from requested source set; Settings still Inbox, Help & Updates, Log and Close button | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No requested Settings/order/X-close acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/120)

Code status: Absent from requested source set; Settings still Inbox, Help & Updates, Log and Close button

Exact code evidence: [cafe_settings.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_settings.gd); [cafe_compact_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_compact_ui.gd)

Tests present: [test_cloud_settings.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_cloud_settings.gd)

Visual acceptance: No requested Settings/order/X-close acceptance

Missing work / next action: Obtain separate Settings source; preserve cloud controls and Help recovery/log entry behavior

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 12.04 — Center the Sign in panel.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Existing hosted account UI; requested centering not established | 🔴 RED — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No actual itch sign-in acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/120)

Code status: Existing hosted account UI; requested centering not established

Exact code evidence: [little_leaf_firebase.js](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/web/little_leaf_firebase.js)

Tests present: No outcome-specific implementation tests in audited set

Visual acceptance: No actual itch sign-in acceptance

Missing work / next action: Integration coordinator obtains hosted-entry owner result and actual supported-origin panel captures

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 12.05 — Keep every label/text inside its panel at supported viewport sizes.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Existing responsive UI and retained OCR; #103 OCR repair not full UI acceptance | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — Editor portrait/landscape acceptance only; other panels pending | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/120)

Code status: Existing responsive UI and retained OCR; #103 OCR repair not full UI acceptance

Exact code evidence: [cafe_compact_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_compact_ui.gd); [cafe_shop_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_shop_ui.gd)

Tests present: [wall_compatibility_ocr_test.js](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/wall_compatibility_ocr_test.js); [test_build_tiles_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_build_tiles_ui.gd)

Visual acceptance: Editor portrait/landscape acceptance only; other panels pending

Missing work / next action: Full supported-panel bounds/readability matrix; retain negative/clipping OCR checks

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 12.06 — Make blurry text clear without changing its meaning.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Existing responsive UI and retained OCR; #103 OCR repair not full UI acceptance | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — Editor portrait/landscape acceptance only; other panels pending | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/120)

Code status: Existing responsive UI and retained OCR; #103 OCR repair not full UI acceptance

Exact code evidence: [cafe_compact_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_compact_ui.gd); [cafe_shop_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/scripts/cafe_shop_ui.gd)

Tests present: [wall_compatibility_ocr_test.js](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/wall_compatibility_ocr_test.js); [test_build_tiles_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/fc3e584b08b25de48503bc64d17d17778af13d41/tests/test_build_tiles_ui.gd)

Visual acceptance: Editor portrait/landscape acceptance only; other panels pending

Missing work / next action: Full supported-panel bounds/readability matrix; retain negative/clipping OCR checks

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 12.07 — Rearrange the top bar after removing speed controls.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Released Pause-only controls exist; requested post-removal layout not fully accepted | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🔴 RED — No new top-bar acceptance | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/120)

Code status: Released Pause-only controls exist; requested post-removal layout not fully accepted

Exact code evidence: [cafe_settings.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_settings.gd); [cafe_compact_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/scripts/cafe_compact_ui.gd)

Tests present: [test_build_tiles_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/b8b80eea57ac3cb141cb5c771b375207a284436a/tests/test_build_tiles_ui.gd)

Visual acceptance: No new top-bar acceptance

Missing work / next action: Obtain layout owner result and safe-area viewport captures

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

### 12.08 — Show shop imagery with price below and useful, nonduplicated tooltips.

| Code | Tests | Visual acceptance | Merged | Released |
| --- | --- | --- | --- | --- |
| 🟡 YELLOW — Existing shop cards and #106 selected-card/price work; broader catalog outcome partial | 🟡 YELLOW — Source presence and result scope below; integrated acceptance incomplete | 🟡 YELLOW — Editor/placement captures cover subset | Runtime merge not established; merged contracts are separate | No integrated11 runtime release verified |

Contract source (documentation only): [Contract review source](https://github.com/yiyousiow000814/little-leaf/pull/120)

Code status: Existing shop cards and #106 selected-card/price work; broader catalog outcome partial

Exact code evidence: [cafe_shop_ui.gd](https://github.com/yiyousiow000814/little-leaf/blob/0669d2ca54007c03595ecfc1e72d360ab9103b15/scripts/cafe_shop_ui.gd)

Tests present: [test_selected_tile_resize.gd](https://github.com/yiyousiow000814/little-leaf/blob/0669d2ca54007c03595ecfc1e72d360ab9103b15/tests/test_selected_tile_resize.gd); [wall_compatibility_ocr_test.js](https://github.com/yiyousiow000814/little-leaf/blob/0669d2ca54007c03595ecfc1e72d360ab9103b15/tests/wall_compatibility_ocr_test.js)

Visual acceptance: Editor/placement captures cover subset

Missing work / next action: All catalog imagery/price-below and useful tooltip acceptance; do not count OCR preprocessing as feature completion

Principal implementation PR: reconcile against PartV; no contract PR counted. Acceptance still requires applicable integrated behavior, exact-source tests, reviewed native/Web visuals, save compatibility and separate release approval.

<a id="principal-prs"></a>

## PART V — One principal implementation PR, coverage gaps and current gates

### Latest explicit workflow decision: one principal PR per related item

Apply [branch and review hygiene](development/README.md#branch-and-review-hygiene) to current work.
The [October workflow record](testing/history/README.md#october-10a11-implementation-pr-coverage) preserves the original decision and reconciled PR examples.

#### Foundation review scope

| Work | Principal review | Acceptance boundary |
| --- | --- | --- |
| Documentation and executable checks | [#527](https://github.com/yiyousiow000814/little-leaf/pull/527) | Landed in [e5f28812](https://github.com/yiyousiow000814/little-leaf/commit/e5f288123768e0c93d340207e1bcf6301e1e7f1a) with staging, navigation and mixer test evidence. Listening and creative decisions remain separate. |
| GEO01–40 | [#526](https://github.com/yiyousiow000814/little-leaf/pull/526) | Landed in [52c5d493](https://github.com/yiyousiow000814/little-leaf/commit/52c5d493f78b111a08b63fa42621ae8a32acd8b5) with independent geometry observations and applicability. A scoped pass leaves other assets and parts open. |
| FND01–10 and EXT01–10 | [#534](https://github.com/yiyousiow000814/little-leaf/pull/534) and [supplementary requirements](https://github.com/yiyousiow000814/little-leaf/issues/540) | [Landed 057e081f](https://github.com/yiyousiow000814/little-leaf/commit/057e081fa9060659718e9737652f2db61fbb6a08) with owner acceptance of the reviewed visual scope. The [Shop window exercise](../tests/diagnostics/catalog_window.gd) covers reuse, ownership and texture lifetime. Device and integration acceptance remain open. [Economy](https://github.com/yiyousiow000814/little-leaf/issues/537) and [character presentation](https://github.com/yiyousiow000814/little-leaf/pull/543) retain separate approval. |

#### Required 10a/11 implementation PR coverage

Use [current scope and acceptance](#current-state) for maintained status and the [0.1.11 outcomes](#outcomes-011) for product requirements.
See the [October PR inventory](testing/history/README.md#october-10a11-implementation-pr-coverage) for the original coverage evidence.

### Four cross-release gates, outside 76

These remain the complete PR121 acceptance contract (https://github.com/yiyousiow000814/little-leaf/pull/121; source path docs/acceptance/10a-011-additional-gates.md). They are not extra counted 11 features and must not disappear when 10a or 11 changes hands.

| Gate | Code / current PR | Tests | Visual | Web | Release / blocker |
| --- | --- | --- | --- | --- | --- |
| A Hosted Google sign-in on itch | [#124](https://github.com/yiyousiow000814/little-leaf/pull/124) adds explicit local/account entry on #113; account game opens in new tab | Full CI38017916050 passed atcd28a9c; actual hosted Google acceptance remains separate and pending | Local viewport captures; actual hosted panel still required | Hosted popup/redirect success/cancel/failure/repeat and real Google sign-in pending | Not accepted; local itch and account progress remain separate, no automatic migration/continuity claim; security changes need separate approval |
| B Hidden-page progression, excluding closed-page catch-up | Guest-only r3 [#126](https://github.com/yiyousiow000814/little-leaf/pull/126), e55c6a8838364ba1e731e45c457bd3589639516c on f690; independently reviewed | Frozen 36 policy + 1,781 Main checks reported, independent source review and focused JS passes | Actual exported lifecycle/audio review pending | Genuine controlled tab-hide/save/reload smoke passed at e55c6a. Default Windows occlusion/BFcache pending; canonical atlas blocked on permission. | Cloud hidden credit remains 0. Eligible local callbacks ≤.25s only; long gaps/visibility transitions add zero; no debt/closed catch-up. Merge ordering after 10a remains owner-controlled |
| C Actual 60/120 FPS | PR128 at833e3d5, both related optimizations; USER-OWNED from2026-10-10 02:45 UTC. No assistant implementation or measurement. | Historical single-change result:3.37%, about34→35 FPS. Combined833e3d5 timing remains unmeasured; owner reports1232 vs1394 draw calls and pixel-identical output. | No accepted smoothness/60/120 presentation | Await user FPS result. Representative acceptance remains unresolved; assistants must not run measurements. | Unresolved; configured cap, tiny local gain and scheduler timings do not establish 60/120 FPS |
| D Square 64×64 overview/minimum zoom/pan | [#123](https://github.com/yiyousiow000814/little-leaf/pull/123) on f690; 64×64 x/z −24..40 world square projects as isometric diamond | Candidate reports 553,542 focused assertions; latest two-line input fix reports 215 browser checks | Exact production edges, corners, low zoom, mode switches and Fit review pending | Latest input result is scoped, atlas parity/provenance remains blocked; fresh exact-source export required | Pending; preserve world geometry/ownership/save data; camera CPU timings are not GPU FPS proof |

### Appended requests and latest handoff (do not replace original scope)

This section preserves later decisions separately from the original 76 and 10a responsibilities. Implementation owners must append further requests with a date, target release, PR or not yet opened, source and all five status categories. Do not silently remove an older requirement or count a test case as a feature.

- 2026-10-10 · staff-window redesign · 11, group 02. Today's proposed visual theme was rejected. Rework the window to the existing LittleLeaf UI style; maintain true preview, explicit confirm, complete cancellation, role identity and accessible layout. Persistence, clothing/art and final visual/Web acceptance remain pending; implementation PR not yet opened.

- 2026-10-10 · camera input tail · gate D. Two-line input correction reports 215 browser checks. Link it to the exact #123 successor head when published; atlas parity remains blocking. This does not erase whole-square overview, pan, touch/modal or native visual requirements.

- 2026-10-10 · bounded inactive routing scheduler · 11, group 09. Frozen source d8c5573f3dc6d2412ecf562d3ad1b2aa8a99545c; published byte-identical patch in #127, stacked on #125. Reports 10,641 synthetic checks. It has no production caller and gameplay remains inactive. Immutable snapshots, non-reused layout epochs, cancellation, once-only results, endpoint claims, codec and browser/native/performance integration still need owners and review.

- 2026-10-10 · guest hidden-business r3 · gate B, after 10a. Reviewed source e55c6a8 is now #126. Cloud hidden simulation credit remains zero until a separately reviewed authority-history/checkpoint design can prove ownership for the interval. Do not generalize local callbacks to cloud replay or closed-page progress.

- 2026-10-10 · FPS mesh-fill result · gate C. Retain the limited historical3.37% result and roughly34→35 FPS as single-change evidence. CurrentPR128 at833e3d5 contains both optimizations, combined timing unmeasured. USER-OWNED: await the user, no assistant implementation or measurements.

- Music evidence: functional checks passed on f690; no demonstrated playback defect. Historical strict sampling was inconclusive QA evidence, not incomplete music functionality. PR114 remains paused; retain compatibility/regression checks and avoid speculative runtime fixes for a measurement limitation.

The above earlier handoff is historical evidence. Latest explicit status at the front takes precedence. No hosted sign-in, full FPS target, complete character/native acceptance or integrated76-outcome release is asserted.

<a id="integration-audit"></a>

## PART VI — Exact-source integration risks and minimally safe sequence

## Little Leaf 0.1.11 integration readiness audit

This is a historical audit, not a report on current integration or release readiness. See [the preserved audit](testing/history/011-integration-readiness-audit.md#little-leaf-0111-integration-readiness-audit) for its complete findings, test results and original scope. Use [current scope and acceptance](#current-state) for the maintained plan.

### Most urgent findings

[Read this section in the preserved audit.](testing/history/011-integration-readiness-audit.md#most-urgent-findings)

### Minimal safe integration sequence

[Read this section in the preserved audit.](testing/history/011-integration-readiness-audit.md#minimal-safe-integration-sequence)

### Focused verification and limitations

[Read this section in the preserved audit.](testing/history/011-integration-readiness-audit.md#focused-verification-and-limitations)

### Exact PR inventory

[Read this section in the preserved audit.](testing/history/011-integration-readiness-audit.md#exact-pr-inventory)

### Exact-head remote CI

[Read this section in the preserved audit.](testing/history/011-integration-readiness-audit.md#exact-head-remote-ci)

### Shared integration surfaces

[Read this section in the preserved audit.](testing/history/011-integration-readiness-audit.md#shared-integration-surfaces)

### Product checklist and evidence

[Read this section in the preserved audit.](testing/history/011-integration-readiness-audit.md#product-checklist-and-evidence)

Cold-start acceptance: a reader with only this master should recover0.1.10–0.3.2, all76 outcomes, the22 granular10a changes plus maintenance and four cross-release gates; locate source/head/test instructions; explain major gaps and one safe next action. Historical audit statements below retain their source-date scope; use the current status section first.

## Documentation authority and maintenance

Use this single roadmap for current product scope and status. [Developer instructions](development/README.md) group technical contracts; [archive](testing/history/README.md) preserves historical approval, failed evidence and source recovery. One coherent related change per PR includes its code, tests and fixes; successor experiments are consolidated with history and dependency-relative deltas preserved. Documentation or test success is not merge/release authorization. Retire duplicate current status only after every unique requirement has a retained home.

Edit this repository roadmap as the single current plan. Library master v3 is a preserved historical snapshot, not an automatically synchronized export or a competing editable master. If a document export is requested, derive it from an identified Git commit and explicitly record its source/version; no such refreshed export is claimed here. Private references and operational handoffs stay outside GitHub. Do not copy images or unpublished source artifacts into this document.
