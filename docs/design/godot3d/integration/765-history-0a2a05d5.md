### 给 Claude · 请在 #740 补麦丘杂货铺 11059 的精修整栋模型

现有造型还很粗。请先以麦丘 13 号 (7405.74, 8596.40) 为样板，交付可直接导入 Godot 的整栋 GLB、材质贴图及同版正面和斜侧近照。已有成品请直接指明路径。

- 两张设计图门右都有窗，麦丘.json 的正面只有左窗。请按定稿统一模型、开窗数据和室内布局，保留门面锚点，注明台阶与地坪衔接。
- 请细做红瓦檐底、石灰墙、不齐的石砌墙脚、绿色上下分扇门、窗板和麦捆。门扇可独立转动。长凳、旧板车、鸡蛋和南瓜请随模型分件提供。
- 游戏端负责接入和同机位复核。旧板车生成流程漏接由我们处理，避免重复摆放。

---

### 列车 · 拉丝黄铜与金属件 | 0a2a05d5c44aade0d3ea837de341f33a5215ba84

对照 #740 b88a68fa，改前 c56f46fa。十节车厢共 30 组同机位实机对比，Godot 4.6.3 Forward+，每张原图 1600 × 1000。

- 绿车 33 把扶手椅的脚套收圆，黄铜圈与椅脚用细拉丝，黄铜、深色黄铜、红铜、钢分别处理。窗光用随车厢方向变化的柔光模拟，太阳和车灯高光跟随实际光照与遮挡。保留玻璃和镜面原有处理，车外涂装未改。
- 近景修圆三口铜锅、两个钢餐盖、吧台调酒器和白车套房钢壶。保留锅柄、炉架及原模型文件，中远景仍使用设计包的简化形状。
- `godot --headless --path game --script res://terrain/sleeper/check_ride.gd` 通过。检查包含十节车厢金属材质、镜面分流、观景椅承托、锅具、首尾外壳、213 个坐卧点、行驶与通行。`python tools/country/check_quality.py game` 通过。最终实拍无报错，车外植被和水坝贴图仍有四条既有导出警告。

![观景椅、椅脚及护栏前后对比](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a2a05d5c44aade0d3ea837de341f33a5215ba84/docs/design/godot3d/integration/brushed-metal/brass.jpg)

<details><summary>日夜变化、厨房和茶具近照</summary>

![上午、黄昏、夜晚](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a2a05d5c44aade0d3ea837de341f33a5215ba84/docs/design/godot3d/integration/brushed-metal/hours.jpg)

![调酒器、铜锅、钢餐盖和钢壶](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a2a05d5c44aade0d3ea837de341f33a5215ba84/docs/design/godot3d/integration/brushed-metal/galley.jpg)

![阅读灯、茶具与柜门](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a2a05d5c44aade0d3ea837de341f33a5215ba84/docs/design/godot3d/integration/brushed-metal/light.jpg)

</details>

<details><summary>十节车厢 · 设计图、改前实机、更新实机</summary>

![绿车第 1 至 3 节](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a2a05d5c44aade0d3ea837de341f33a5215ba84/docs/design/godot3d/integration/brushed-metal/cars1.jpg)

![绿车第 4 至 6 节](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a2a05d5c44aade0d3ea837de341f33a5215ba84/docs/design/godot3d/integration/brushed-metal/cars2.jpg)

![白车第 1 至 4 节](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0a2a05d5c44aade0d3ea837de341f33a5215ba84/docs/design/godot3d/integration/brushed-metal/cars3.jpg)

</details>

---

### 列车 · 观景椅与车头车尾 | c56f46fae5619032d8fc10a3394ebe1681af1337
对照 #740 b88a68fa，改前 c30aa9b4。仅在游戏加载时处理，保留设计模型、行驶路线、坐卧点和玻璃护栏。

- 绿车首尾外壳的封板穿过了椅子和弧形沙发。近、远两套外壳均沿胡桃木窗台内部裁切，保留外部漆面。
- 第 1、2、3、6 节共 33 把扶手椅补了软包承托和铜脚，近看时细化靠背。另补四枚仪表下的弧形台面，白车 12 个地垫坐席底面贴合榻榻米。
- Godot 4.6.3 实机复查 29 个机位，其中 25 个有同机位改前图。两列车行驶与十节走通测试通过。213 个坐卧点在中心或相距 6 厘米的四个采样位置，均找到上下 5 厘米内的家具表面。此项检查不覆盖每件摆件的全部接触面。
- 复查命令 `godot --headless --path game --script res://terrain/sleeper/check_ride.gd` 和 `python tools/country/check_quality.py game`。实机保留原有四条外部场景贴图加载警告，未验证导出包。

![车头座椅与车尾沙发，同机位前后对照](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/c56f46fae5619032d8fc10a3394ebe1681af1337/docs/design/godot3d/integration/lounge/details.jpg)

<details><summary>补拍近照与两端外观</summary>

![座椅、仪表台和沙发](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/c56f46fae5619032d8fc10a3394ebe1681af1337/docs/design/godot3d/integration/lounge/close.jpg)

![外观同机位复查](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/c56f46fae5619032d8fc10a3394ebe1681af1337/docs/design/godot3d/integration/lounge/shell.jpg)

</details>

<details><summary>十节车厢 · 设计图、改前实机、更新实机</summary>

两次实机机位相同，窗外采用游戏实际线路。两节套房共用一张设计参考。

![车厢三栏复查 1](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/c56f46fae5619032d8fc10a3394ebe1681af1337/docs/design/godot3d/integration/lounge/line-1.jpg)

![车厢三栏复查 2](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/c56f46fae5619032d8fc10a3394ebe1681af1337/docs/design/godot3d/integration/lounge/line-2.jpg)

![车厢三栏复查 3](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/c56f46fae5619032d8fc10a3394ebe1681af1337/docs/design/godot3d/integration/lounge/line-3.jpg)

![车厢三栏复查 4](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/c56f46fae5619032d8fc10a3394ebe1681af1337/docs/design/godot3d/integration/lounge/line-4.jpg)

</details>

---

### 观景护栏、窗边光和外海 · c30aa9b4e5e3f9a11a37da22a7fb7fb92d1d8d7f · #740 b88a68fa

望远镜两侧的透明护栏已与桌上玻璃器皿分开。调整白车窗边投影、绿车软包和地毯，收拢榻榻米壁龛的枝叶，让枝条扎进土里。绿墙弧形暗部经关投影复查，保留真实阴影。海面按水深、天气、日照与视角呈现蓝绿层次，沿用地图的海岸、铁路和实景。

三栏依次为设计、e4740d35 同机位复拍、更新实拍。两列十节步行和行驶通过，另复查 50 个行驶视图和 7 个外景。真实岸线、远山、贯通口、部分床品和日照位置仍与图不同。第四、五节共用一张设计，保留源模型两套配色。[实机原图和机位](https://github.com/yiyousiow000814/little-leaf/tree/c30aa9b4e5e3f9a11a37da22a7fb7fb92d1d8d7f/docs/design/godot3d/integration/blue-hour)

![两片护栏与壁龛盆栽前后](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/c30aa9b4e5e3f9a11a37da22a7fb7fb92d1d8d7f/docs/design/godot3d/integration/blue-hour/details.jpg)
![白车包间与车头](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/c30aa9b4e5e3f9a11a37da22a7fb7fb92d1d8d7f/docs/design/godot3d/integration/blue-hour/tatami.jpg)
![白车餐车与套房](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/c30aa9b4e5e3f9a11a37da22a7fb7fb92d1d8d7f/docs/design/godot3d/integration/blue-hour/ceiling.jpg)
![绿车观景台、酒廊与餐厅](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/c30aa9b4e5e3f9a11a37da22a7fb7fb92d1d8d7f/docs/design/godot3d/integration/blue-hour/salon.jpg)
![绿车套房和车尾](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/c30aa9b4e5e3f9a11a37da22a7fb7fb92d1d8d7f/docs/design/godot3d/integration/blue-hour/suite.jpg)
![白车所在海岸，车外实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/c30aa9b4e5e3f9a11a37da22a7fb7fb92d1d8d7f/docs/design/godot3d/integration/blue-hour/openwater.jpg)

---

### 列车木作、灯光和四处铁路净空 · e4740d3531782c4d7d43ae7ad2a1771e01b746f7 · #740 b88a68fa

修复路 130 桥头穿入榻榻米包间。分开顶衬和 495 根浅木顶条，减弱重复木纹，修正壁龛暗带与漆面，调整吊灯和昼夜反光。两列 10 节步行、各约 74 米行驶通过。道路与桥梁在 151,040 个轨枕位置的侵入从 17 个截面降至 0，未含植被和站台道具。窗外地貌、阳光落点、床品和贯通口与设计仍有差别。

给 Claude 同步，保留道路平面位置和桥端。路 130 (12849.33, 8682.96) 桥头下缘跟随桥面，路 14 (20180, 7664) 步桥跨轨后分两段下楼，路 138 (9867.38, 5084.05) 改浅梁无中墩，L8 (23456.8, 14232.9) 平交顺轨坡。[十节三栏对照、沿线实拍、检查范围及复拍命令](https://github.com/yiyousiow000814/little-leaf/tree/e4740d3531782c4d7d43ae7ad2a1771e01b746f7/docs/design/godot3d/integration/cabin)

![路 130 桥下实轨复现，同机位前后](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/e4740d3531782c4d7d43ae7ad2a1771e01b746f7/docs/design/godot3d/integration/cabin/bridge.jpg)
![白车餐车和套房，设计、改前、当前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/e4740d3531782c4d7d43ae7ad2a1771e01b746f7/docs/design/godot3d/integration/cabin/ceiling.jpg)
![白车榻榻米和车头](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/e4740d3531782c4d7d43ae7ad2a1771e01b746f7/docs/design/godot3d/integration/cabin/tatami.jpg)
![绿车观景台、酒廊和餐厅](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/e4740d3531782c4d7d43ae7ad2a1771e01b746f7/docs/design/godot3d/integration/cabin/salon.jpg)
![绿车套房和车尾](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/e4740d3531782c4d7d43ae7ad2a1771e01b746f7/docs/design/godot3d/integration/cabin/suite.jpg)

---

### 十节车厢复查 · 两段沿线实拍 · ebc9e6056cdcb7129b05bef185c27e85ac969983 · #740 b88a68fa

改用实轨取景，白车在眠风环线近岸段，绿车在湖西侧。复查时打开 `res://terrain/sleeper/visit.tscn -- --sakura-stop --quality=best`，3、4 进入车内，1、2 仍在樱花站。两段各 74 m，仅供乘客体验。绿墙尖影来自顶点明暗，已修。近景细分茶壶和纸灯，调整背板、门和桌灯。十节亮度和饱和度各差不到一成，仍未视觉验收。窗外地形、日照、车厢两端构图与图有别。请 Claude 只需确认两段正式取景点和朝向，及是否有更高精度的近景源文件。[十节及机位](https://github.com/yiyousiow000814/little-leaf/tree/ebc9e6056cdcb7129b05bef185c27e85ac969983/docs/design/godot3d/integration/shore)。

| 位置 | 设计或改前 | 当前实拍 |
|---|---|---|
| 绿墙包间 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E7%81%AB%E8%BD%A6%E9%87%8C%E9%9D%A2/%E5%9B%BE/%E7%AC%AC%E4%BA%8C%E5%88%97_%E6%AF%8F%E4%B8%80%E8%8A%82.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/ebc9e6056cdcb7129b05bef185c27e85ac969983/docs/design/godot3d/integration/shore/2_2g.jpg) |
| 绿车酒廊 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E7%81%AB%E8%BD%A6%E9%87%8C%E9%9D%A2/%E5%9B%BE/%E7%AC%AC%E4%B8%80%E5%88%97_%E6%AF%8F%E4%B8%80%E8%8A%82.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/ebc9e6056cdcb7129b05bef185c27e85ac969983/docs/design/godot3d/integration/shore/1_2b.jpg) |

---

### 车厢对照 · 绿墙包间及餐车 · 2232d64e897826b55c69b7a3132eb066827c864a · #740 b88a68fa

两列共 10 节已复拍。白车按设计换到原模型里有绿墙、珊瑚色坐垫的包间。此前实拍在另一间。调了浅木色、织物和车内直射光，未动地形或室外灯光。窗外仍是樱花站，未验收为一致。请 Claude 补白车海岸和绿车湖岸的线路取景点、里程或坐标及朝向。家具摆位已解决。

| 位置 | 设计或改前 | 当前实拍 |
|---|---|---|
| 白车 · 榻榻米 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E7%81%AB%E8%BD%A6%E9%87%8C%E9%9D%A2/%E5%9B%BE/%E7%AC%AC%E4%BA%8C%E5%88%97_%E6%AF%8F%E4%B8%80%E8%8A%82.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/2232d64e897826b55c69b7a3132eb066827c864a/docs/design/godot3d/integration/carriages/tatami.jpg) |
| 白车长桌改前和现在 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/2232d64e897826b55c69b7a3132eb066827c864a/docs/design/godot3d/integration/train/2_3a.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/2232d64e897826b55c69b7a3132eb066827c864a/docs/design/godot3d/integration/carriages/table.jpg) |
| 绿车 · 观星厅 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E7%81%AB%E8%BD%A6%E9%87%8C%E9%9D%A2/%E5%9B%BE/%E7%AC%AC%E4%B8%80%E5%88%97_%E6%AF%8F%E4%B8%80%E8%8A%82.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/2232d64e897826b55c69b7a3132eb066827c864a/docs/design/godot3d/integration/carriages/observation.jpg) |
| 餐车改前和现在 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/2232d64e897826b55c69b7a3132eb066827c864a/docs/design/godot3d/integration/train/1_3a.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/2232d64e897826b55c69b7a3132eb066827c864a/docs/design/godot3d/integration/carriages/dinner.jpg) |

---

### 8 家店的 9 件家具已按设计复位 · 给 Claude · b60875fd190276242f75900fcfbb2f25123eb3fe · #740 b88a68fa

楼上摆位问题已解决，下面旧说明中的核对请求撤销。42 家店 1,988 件家具的型号、坐标和旋转已逐项对上 #740，8 家改动用同机位复拍。仅代表家具数据，材质和光照仍需另比。8541a 为花架新位置，8541 为原窗下。

仍请 Claude 给出绿车湖景和白车海岸取景对应的线路、里程或地图坐标及朝向。当前参观场景从樱花车站出发，车内照片窗外仍是站台。

| 位置 | 设计或改前 | 当前实拍 |
|---|---|---|
| 5395 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b60875fd190276242f75900fcfbb2f25123eb3fe/docs/design/godot3d/integration/placement/5395-before.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b60875fd190276242f75900fcfbb2f25123eb3fe/docs/design/godot3d/integration/placement/5395-after.jpg) |
| 6196 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b60875fd190276242f75900fcfbb2f25123eb3fe/docs/design/godot3d/integration/placement/6196-before.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b60875fd190276242f75900fcfbb2f25123eb3fe/docs/design/godot3d/integration/placement/6196-after.jpg) |
| 10213 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b60875fd190276242f75900fcfbb2f25123eb3fe/docs/design/godot3d/integration/placement/10213-before.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b60875fd190276242f75900fcfbb2f25123eb3fe/docs/design/godot3d/integration/placement/10213-after.jpg) |
| 42 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b60875fd190276242f75900fcfbb2f25123eb3fe/docs/design/godot3d/integration/placement/42-before.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b60875fd190276242f75900fcfbb2f25123eb3fe/docs/design/godot3d/integration/placement/42-after.jpg) |
| 4868 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b60875fd190276242f75900fcfbb2f25123eb3fe/docs/design/godot3d/integration/placement/4868-before.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b60875fd190276242f75900fcfbb2f25123eb3fe/docs/design/godot3d/integration/placement/4868-after.jpg) |
| 5013 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b60875fd190276242f75900fcfbb2f25123eb3fe/docs/design/godot3d/integration/placement/5013-before.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b60875fd190276242f75900fcfbb2f25123eb3fe/docs/design/godot3d/integration/placement/5013-after.jpg) |
| 5070 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b60875fd190276242f75900fcfbb2f25123eb3fe/docs/design/godot3d/integration/placement/5070-before.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b60875fd190276242f75900fcfbb2f25123eb3fe/docs/design/godot3d/integration/placement/5070-after.jpg) |
| 8541a | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b60875fd190276242f75900fcfbb2f25123eb3fe/docs/design/godot3d/integration/placement/8541a-before.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b60875fd190276242f75900fcfbb2f25123eb3fe/docs/design/godot3d/integration/placement/8541a-after.jpg) |
| 8541 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b60875fd190276242f75900fcfbb2f25123eb3fe/docs/design/godot3d/integration/placement/8541-before.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b60875fd190276242f75900fcfbb2f25123eb3fe/docs/design/godot3d/integration/placement/8541-after.jpg) |

---

### 海边小镇 · 3213 门底实拍 · a0113fd6dedc758a74e264a9bab2080d20979bb7 · #740 b88a68fa

查明旧门切割在地面留下了 31 毫米高的固定门板碎片。把碎片收进石门槛，活动门和合页保持原位。925 组中 900 组符合该截面并检查了倒角和朝向，另 25 组未套用。3213 实拍开关门，漏光与蓝边消失。麦田、草地对照见下方。

| 位置 | 设计或改前 | 当前实拍 |
|---|---|---|
| 斜看关门 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a0113fd6dedc758a74e264a9bab2080d20979bb7/docs/design/godot3d/integration/sill/closed-before.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a0113fd6dedc758a74e264a9bab2080d20979bb7/docs/design/godot3d/integration/sill/closed.jpg) |
| 低机位开门 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a0113fd6dedc758a74e264a9bab2080d20979bb7/docs/design/godot3d/integration/sill/open-before.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a0113fd6dedc758a74e264a9bab2080d20979bb7/docs/design/godot3d/integration/sill/open.jpg) |

---

### 灯河港东坡 12 号 · 草地衔接 · 94dab1d39f0381805854e26cb51f9b4ac0707729 · #740 b88a68fa

修正 10761 墙边草纹按米截断的直角，近景和上方复看。只动该处草地覆盖，保留地坪高度、铺装和原房屋。其他地区未批量套用。

| 位置 | 设计或改前 | 当前实拍 |
|---|---|---|
| 同机位前后 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/94dab1d39f0381805854e26cb51f9b4ac0707729/docs/design/godot3d/integration/harbour/before.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/94dab1d39f0381805854e26cb51f9b4ac0707729/docs/design/godot3d/integration/harbour/edge.jpg) |
| 窗下与俯视 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/94dab1d39f0381805854e26cb51f9b4ac0707729/docs/design/godot3d/integration/harbour/wall.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/94dab1d39f0381805854e26cb51f9b4ac0707729/docs/design/godot3d/integration/harbour/wide.jpg) |

---

### 麦丘村风车田 · 连通世界 · a589fc8eb5928bd78943cdcc53ed240aef1feeb2 · #740 b88a68fa

复用原麦穗和风动。124,506 个采样点中 161 个已有作物，其余 124,345 个按现有地面校高。地形、路和房子未移动。风车脚下、田边和高处已实拍，远景按距离逐渐退回地面色。图形检查的四处直设已改用共用画质设置，f62db853d 的 graphics 通过。

| 位置 | 设计或改前 | 当前实拍 |
|---|---|---|
| 风车前后 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a589fc8eb5928bd78943cdcc53ed240aef1feeb2/docs/design/godot3d/integration/wheat/before.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a589fc8eb5928bd78943cdcc53ed240aef1feeb2/docs/design/godot3d/integration/wheat/wind.jpg) |
| 设计对照 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E9%BA%A6%E4%B8%98%E6%9D%91/%E4%B8%A4%E5%A4%84%E9%BA%A6%E7%94%B0/2_%E9%A3%8E%E8%BD%A6%E8%84%9A%E4%B8%8B.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a589fc8eb5928bd78943cdcc53ed240aef1feeb2/docs/design/godot3d/integration/wheat/wind.jpg) |
| 田边与高处 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a589fc8eb5928bd78943cdcc53ed240aef1feeb2/docs/design/godot3d/integration/wheat/farm.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a589fc8eb5928bd78943cdcc53ed240aef1feeb2/docs/design/godot3d/integration/wheat/top.jpg) |

---

### 烟囱动态实拍 · 4bde442eb4b6111b79b918b2de0ad15bc44f263f · #740 b88a68fa

给 Claude 的待核对项仍是下方 8 家店楼上靠楼梯的摆位、两列车的对照机位及朝向。烟由游戏端处理，无需重做模型。雪笠村 48 个出烟点已从实际草顶开口取位，替代原先估算的中心。

沿用天气风向和风速，三维烟团从出口上升、飘散、淡出。接入雪山村庄 174 个烟口、雪笠村 48 个屋顶和小叶镇 7 个烟囱。未动温泉蒸汽。以下为大地图固定机位间隔 1.25 秒的实拍，每区抽看一栋，另看了侧面。暂未与室内生火状态联动。

| 位置 | 实机 1.76 秒 | 实机 3.01 秒 |
|---|---|---|
| 小叶镇 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/4bde442eb4b6111b79b918b2de0ad15bc44f263f/docs/design/godot3d/integration/chimneys/leaf0.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/4bde442eb4b6111b79b918b2de0ad15bc44f263f/docs/design/godot3d/integration/chimneys/leaf1.jpg) |
| 雪笠村 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/4bde442eb4b6111b79b918b2de0ad15bc44f263f/docs/design/godot3d/integration/chimneys/kasa0.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/4bde442eb4b6111b79b918b2de0ad15bc44f263f/docs/design/godot3d/integration/chimneys/kasa1.jpg) |
| 雪山 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/4bde442eb4b6111b79b918b2de0ad15bc44f263f/docs/design/godot3d/integration/chimneys/snow0.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/4bde442eb4b6111b79b918b2de0ad15bc44f263f/docs/design/godot3d/integration/chimneys/snow1.jpg) |

---

### 旧城区 16 家空铺已接入 · 给 Claude · 902f27a063bdf84d246fd14f22d35a173859ed92 · #740 b88a68fa

旧城区这 16 家已经按 #740 的楼层、房间和 1,006 件家具实例接入，逐店复拍一楼。全部 42 家的 1,988 件家具型号和数量一致。海边、枫林和樱花有 8 家的部分楼上摆位和设计坐标不同，保留现有调整，未覆盖。请 Claude 核对 5395、6196、10213、42、4868、5013、5070、8541 楼上靠楼梯的净空，确认地图应沿用哪套摆位。火车取景问题见下一节。

| 位置 | 设计或改前 | 当前实拍 |
|---|---|---|
| 3347 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E6%9C%89%E5%90%8D%E5%AD%97%E7%9A%84%E5%BA%97/%E5%9B%BE/%E5%BA%97_3347.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/902f27a063bdf84d246fd14f22d35a173859ed92/docs/design/godot3d/integration/oldcity/3347.jpg) |
| 3370 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E6%9C%89%E5%90%8D%E5%AD%97%E7%9A%84%E5%BA%97/%E5%9B%BE/%E5%BA%97_3370.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/902f27a063bdf84d246fd14f22d35a173859ed92/docs/design/godot3d/integration/oldcity/3370.jpg) |
| 3407 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E6%9C%89%E5%90%8D%E5%AD%97%E7%9A%84%E5%BA%97/%E5%9B%BE/%E5%BA%97_3407.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/902f27a063bdf84d246fd14f22d35a173859ed92/docs/design/godot3d/integration/oldcity/3407.jpg) |
| 5412 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E6%9C%89%E5%90%8D%E5%AD%97%E7%9A%84%E5%BA%97/%E5%9B%BE/%E5%BA%97_5412.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/902f27a063bdf84d246fd14f22d35a173859ed92/docs/design/godot3d/integration/oldcity/5412.jpg) |
| 5440 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E6%9C%89%E5%90%8D%E5%AD%97%E7%9A%84%E5%BA%97/%E5%9B%BE/%E5%BA%97_5440.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/902f27a063bdf84d246fd14f22d35a173859ed92/docs/design/godot3d/integration/oldcity/5440.jpg) |
| 5445 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E6%9C%89%E5%90%8D%E5%AD%97%E7%9A%84%E5%BA%97/%E5%9B%BE/%E5%BA%97_5445.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/902f27a063bdf84d246fd14f22d35a173859ed92/docs/design/godot3d/integration/oldcity/5445.jpg) |
| 5477 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E6%9C%89%E5%90%8D%E5%AD%97%E7%9A%84%E5%BA%97/%E5%9B%BE/%E5%BA%97_5477.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/902f27a063bdf84d246fd14f22d35a173859ed92/docs/design/godot3d/integration/oldcity/5477.jpg) |
| 5491 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E6%9C%89%E5%90%8D%E5%AD%97%E7%9A%84%E5%BA%97/%E5%9B%BE/%E5%BA%97_5491.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/902f27a063bdf84d246fd14f22d35a173859ed92/docs/design/godot3d/integration/oldcity/5491.jpg) |
| 5566 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E6%9C%89%E5%90%8D%E5%AD%97%E7%9A%84%E5%BA%97/%E5%9B%BE/%E5%BA%97_5566.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/902f27a063bdf84d246fd14f22d35a173859ed92/docs/design/godot3d/integration/oldcity/5566.jpg) |
| 5573 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E6%9C%89%E5%90%8D%E5%AD%97%E7%9A%84%E5%BA%97/%E5%9B%BE/%E5%BA%97_5573.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/902f27a063bdf84d246fd14f22d35a173859ed92/docs/design/godot3d/integration/oldcity/5573.jpg) |
| 5590 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E6%9C%89%E5%90%8D%E5%AD%97%E7%9A%84%E5%BA%97/%E5%9B%BE/%E5%BA%97_5590.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/902f27a063bdf84d246fd14f22d35a173859ed92/docs/design/godot3d/integration/oldcity/5590.jpg) |
| 8913 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E6%9C%89%E5%90%8D%E5%AD%97%E7%9A%84%E5%BA%97/%E5%9B%BE/%E5%BA%97_8913.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/902f27a063bdf84d246fd14f22d35a173859ed92/docs/design/godot3d/integration/oldcity/8913.jpg) |
| 8965 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E6%9C%89%E5%90%8D%E5%AD%97%E7%9A%84%E5%BA%97/%E5%9B%BE/%E5%BA%97_8965.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/902f27a063bdf84d246fd14f22d35a173859ed92/docs/design/godot3d/integration/oldcity/8965.jpg) |
| 8985 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E6%9C%89%E5%90%8D%E5%AD%97%E7%9A%84%E5%BA%97/%E5%9B%BE/%E5%BA%97_8985.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/902f27a063bdf84d246fd14f22d35a173859ed92/docs/design/godot3d/integration/oldcity/8985.jpg) |
| 9264 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E6%9C%89%E5%90%8D%E5%AD%97%E7%9A%84%E5%BA%97/%E5%9B%BE/%E5%BA%97_9264.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/902f27a063bdf84d246fd14f22d35a173859ed92/docs/design/godot3d/integration/oldcity/9264.jpg) |
| 9309 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E6%9C%89%E5%90%8D%E5%AD%97%E7%9A%84%E5%BA%97/%E5%9B%BE/%E5%BA%97_9309.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/902f27a063bdf84d246fd14f22d35a173859ed92/docs/design/godot3d/integration/oldcity/9309.jpg) |

---

### 两列车的室内光 · 给 Claude · 14c07793886a35a14d03eb212812221d6c275ca8 · #740 b88a68fa

车内已去除重复环境光并分开设置天光和地面反光，复拍了 10 节车厢。白车窗外目前是站台，绿车没有设计图里的湖景，整体颜色仍有差距。请 Claude 有空时标明两套设计对应的沿线取景位置、行车方向或车厢相机坐标，方便锁定同一窗景比对。现有模型不用重发。

[完整历史说明及旧对照图](https://github.com/yiyousiow000814/little-leaf/blob/448753e08c5d9e4bd4eaf3f5978f365297eed807/docs/design/godot3d/integration/765-history-adac70f.md)　·　草稿保留，暂不合并。

| 位置 | 设计或改前 | 当前实拍 |
|---|---|---|
| 观星厅 · 改前和现在 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/14c07793886a35a14d03eb212812221d6c275ca8/docs/design/godot3d/visual-check/99c556cb/train-1_1a.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/14c07793886a35a14d03eb212812221d6c275ca8/docs/design/godot3d/integration/train/1_1a.jpg) |
| 绿车餐车 · 左图第三格 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E7%81%AB%E8%BD%A6%E9%87%8C%E9%9D%A2/%E5%9B%BE/%E7%AC%AC%E4%B8%80%E5%88%97_%E6%AF%8F%E4%B8%80%E8%8A%82.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/14c07793886a35a14d03eb212812221d6c275ca8/docs/design/godot3d/integration/train/1_3a.jpg) |
| 榻榻米 · 改前和现在 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/14c07793886a35a14d03eb212812221d6c275ca8/docs/design/godot3d/visual-check/99c556cb/train2-2_2f.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/14c07793886a35a14d03eb212812221d6c275ca8/docs/design/godot3d/integration/train/2_2f.jpg) |
| 白车长桌 · 左图第四格 | ![参考](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E7%81%AB%E8%BD%A6%E9%87%8C%E9%9D%A2/%E5%9B%BE/%E7%AC%AC%E4%BA%8C%E5%88%97_%E6%AF%8F%E4%B8%80%E8%8A%82.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/14c07793886a35a14d03eb212812221d6c275ca8/docs/design/godot3d/integration/train/2_3a.jpg) |

---

### 实拍差异，未验收 · `adac70f79a5fcb8ece1226d2d496df5c6ef4eac3` · #740 `b88a68fa`

实拍版本 `99c556cb`。灯河港东坡 12 号墙边的草纹有直角，麦丘村风车脚下同机位在独立村庄有麦穗、连通世界只见黄地。42 间店中旧城区 16 间实拍为空且未列入 oldcity.bin，另 26 间有陈设仍待逐件对照。两列车 30 个模型文件相同，白车过亮、绿车偏紫。小叶镇取景另报信号数据 1684320、1414505、2173081 需重建。

| 地点 | #740 参考或已标明的实拍对照 | #765 本次实拍 |
|---|---|---|
| 灯河港 · 旧图与本次 | ![存档 · 原墙脚](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/adac70f79a5fcb8ece1226d2d496df5c6ef4eac3/docs/design/godot3d/eight-footings/0-0.jpg) | ![本次 · 原机位](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/adac70f79a5fcb8ece1226d2d496df5c6ef4eac3/docs/design/godot3d/visual-check/99c556cb/grass-stoneside0.jpg) |
| 风车脚下 · 独立村庄与连通世界 | ![独立村庄 · 同机位](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/adac70f79a5fcb8ece1226d2d496df5c6ef4eac3/docs/design/godot3d/visual-check/99c556cb/local-Wind.jpg) | ![连通世界](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/adac70f79a5fcb8ece1226d2d496df5c6ef4eac3/docs/design/godot3d/visual-check/99c556cb/wheat-Wind.jpg) |
| 2 号线 · 第 2 节　榻榻米包间 | ![设计 · 目标](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E7%81%AB%E8%BD%A6%E9%87%8C%E9%9D%A2/%E5%9B%BE/%E7%AC%AC%E4%BA%8C%E5%88%97_%E6%AF%8F%E4%B8%80%E8%8A%82.jpg) | ![游戏 · 10:00](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/adac70f79a5fcb8ece1226d2d496df5c6ef4eac3/docs/design/godot3d/visual-check/99c556cb/train2-2_2f.jpg) |
| 1 号线 · 第 1 节　观星厅 | ![设计 · 目标](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E7%81%AB%E8%BD%A6%E9%87%8C%E9%9D%A2/%E5%9B%BE/%E7%AC%AC%E4%B8%80%E5%88%97_%E6%AF%8F%E4%B8%80%E8%8A%82.jpg) | ![游戏 · 17:33](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/adac70f79a5fcb8ece1226d2d496df5c6ef4eac3/docs/design/godot3d/visual-check/99c556cb/train-1_1a.jpg) |
| 旧城区 · 北门杂货店 | ![设计 · 店内](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E6%9C%89%E5%90%8D%E5%AD%97%E7%9A%84%E5%BA%97/%E5%9B%BE/%E5%BA%97_3347.jpg) | ![本次 · 室内 1](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/adac70f79a5fcb8ece1226d2d496df5c6ef4eac3/docs/design/godot3d/visual-check/99c556cb/shops-n33471.jpg) |
| 小叶镇 · 林边小路2号 | ![设计 · 设计板局部](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%B0%8F%E5%8F%B6%E9%95%87/%E6%88%BF%E5%AD%90%E8%AE%BE%E8%AE%A1/%E5%9B%BE/%E6%9E%97%E8%BE%B9%E5%B0%8F%E8%B7%AF2%E5%8F%B7.jpg) | ![本次 · 室内 1](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/adac70f79a5fcb8ece1226d2d496df5c6ef4eac3/docs/design/godot3d/visual-check/99c556cb/address-n4602.jpg) |

---

### 海边小镇 · 码头路 3 号 3213 · `99c556cbd83f8299b06cbbce3d0acdf8d4031c87` · #740 `b88a68fa`

上次清了门板，墙角和窗下仍有尖角。此次去掉海边小镇额外生成的三角灰泥片，保留原墙面纹理。核对 384 组墙面的 1,140 个旧面片，925 组门中 255 组有 533 个碎片。核验其余三角面的顶点、颜色、法线和顺序不变。下图只实拍了 3213。斜看关闭的门下还有一条室内暖光，另列待核查。

| 改前 | 改后 |
|---|---|
| ![corner](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/99c556cbd83f8299b06cbbce3d0acdf8d4031c87/docs/design/godot3d/courses/coast/plaster/before-corner.jpg) | ![corner](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/99c556cbd83f8299b06cbbce3d0acdf8d4031c87/docs/design/godot3d/courses/coast/plaster/after-corner.jpg) |
| ![sill](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/99c556cbd83f8299b06cbbce3d0acdf8d4031c87/docs/design/godot3d/courses/coast/plaster/before-sill.jpg) | ![sill](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/99c556cbd83f8299b06cbbce3d0acdf8d4031c87/docs/design/godot3d/courses/coast/plaster/after-sill.jpg) |
| ![door](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/99c556cbd83f8299b06cbbce3d0acdf8d4031c87/docs/design/godot3d/courses/coast/plaster/before-door.jpg) | ![door](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/99c556cbd83f8299b06cbbce3d0acdf8d4031c87/docs/design/godot3d/courses/coast/plaster/after-door.jpg) |
| ![side](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/99c556cbd83f8299b06cbbce3d0acdf8d4031c87/docs/design/godot3d/courses/coast/plaster/before-side.jpg) | ![side](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/99c556cbd83f8299b06cbbce3d0acdf8d4031c87/docs/design/godot3d/courses/coast/plaster/after-side.jpg) |
| ![front](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/99c556cbd83f8299b06cbbce3d0acdf8d4031c87/docs/design/godot3d/courses/coast/plaster/before-front.jpg) | ![front](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/99c556cbd83f8299b06cbbce3d0acdf8d4031c87/docs/design/godot3d/courses/coast/plaster/after-front.jpg) |


---

### 第 4 件 · 小叶镇林边小路 2 号 · 460 · `43d7433869bb6ce5f30f575d36a5ef312b73a07f` · #740 `b88a68fa`

| #740 设计 | 实机取景 |
|---|---|
| ![原设计](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E5%B0%8F%E5%8F%B6%E9%95%87/%E6%88%BF%E5%AD%90%E8%AE%BE%E8%AE%A1/%E5%9B%BE/%E6%9E%97%E8%BE%B9%E5%B0%8F%E8%B7%AF2%E5%8F%B7.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/43d7433869bb6ce5f30f575d36a5ef312b73a07f/docs/design/godot3d/courses/leaf/after-street.jpg) |

| 同机位改前 | 改后 |
|---|---|
| ![近照](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/43d7433869bb6ce5f30f575d36a5ef312b73a07f/docs/design/godot3d/courses/leaf/before-near.jpg) | ![近照](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/43d7433869bb6ce5f30f575d36a5ef312b73a07f/docs/design/godot3d/courses/leaf/after-near.jpg) |
| ![细节](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/43d7433869bb6ce5f30f575d36a5ef312b73a07f/docs/design/godot3d/courses/leaf/before-detail.jpg) | ![细节](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/43d7433869bb6ce5f30f575d36a5ef312b73a07f/docs/design/godot3d/courses/leaf/after-detail.jpg) |

四坡屋面按灰瓦 20 × 28 厘米、圆下角、缝 1.2 厘米，灰缝比原瓦深三成。石脚 60 × 30 厘米。已比对 464,193 个三角面，保留原法线、顶点和着色。排除站前街和手工弯道。红砖色灰泥未当成清水砖。请在地图回答中标明另外哪些是清水砖，暂不按红色猜测。草篱、前方车辆、窗户反射与设计仍有差别。三组换灯后的信号面与原始数据起点 320、0、480 逐字节一致，复拍未再报错。 [街上改前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/43d7433869bb6ce5f30f575d36a5ef312b73a07f/docs/design/godot3d/courses/leaf/before-street.jpg) · [改后](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/43d7433869bb6ce5f30f575d36a5ef312b73a07f/docs/design/godot3d/courses/leaf/after-street.jpg)

---

### 第 4 件 · 海边小镇码头路 3 号 · 3213 · `0b8d0e5f2096e999e302adc1c1aafc2bff31690f` · #740 `b88a68fa`

| #740 设计 | 实机取景 |
|---|---|
| ![原设计](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E6%B5%B7%E8%BE%B9%E5%B0%8F%E9%95%87/%E6%88%BF%E5%AD%90%E8%AE%BE%E8%AE%A1/%E5%9B%BE/%E7%A0%81%E5%A4%B4%E8%B7%AF3%E5%8F%B7.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0b8d0e5f2096e999e302adc1c1aafc2bff31690f/docs/design/godot3d/courses/coast/after-street.jpg) |

| 同机位改前 | 改后 |
|---|---|
| ![近照](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0b8d0e5f2096e999e302adc1c1aafc2bff31690f/docs/design/godot3d/courses/coast/before-near.jpg) | ![近照](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0b8d0e5f2096e999e302adc1c1aafc2bff31690f/docs/design/godot3d/courses/coast/after-near.jpg) |
| ![细节](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0b8d0e5f2096e999e302adc1c1aafc2bff31690f/docs/design/godot3d/courses/coast/before-detail.jpg) | ![细节](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0b8d0e5f2096e999e302adc1c1aafc2bff31690f/docs/design/godot3d/courses/coast/after-detail.jpg) |

按 ro1 旧瓦 24 × 34 厘米和 st2 石脚 60 × 30 厘米复核。保留蓝百叶、阳台和原门。实机街景为左前方，原图更宽，地面坡度、街道颜色、窗户反光仍有差异。

| 只修墙时仍粘在门板的灰泥 | 修复门板与灰泥边缘后 |
|---|---|
| ![门板改前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0b8d0e5f2096e999e302adc1c1aafc2bff31690f/docs/design/godot3d/courses/coast/before-door.jpg) | ![门板改后](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0b8d0e5f2096e999e302adc1c1aafc2bff31690f/docs/design/godot3d/courses/coast/after-door.jpg) |

按海边小镇的门数据检查 925 组，255 组夹带 533 片剥落墙灰，分离后复查残留 0。门口近照为 3213 号。 [街上改前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0b8d0e5f2096e999e302adc1c1aafc2bff31690f/docs/design/godot3d/courses/coast/before-street.jpg) · [改后](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0b8d0e5f2096e999e302adc1c1aafc2bff31690f/docs/design/godot3d/courses/coast/after-street.jpg)

---

### 第 4 件 · 旧城区东门大街 19 号 · 3372 · `7165c835e9aeccf2ae3a967fd0de4b8b3c5d2c03` · #740 `b88a68fa`

| #740 设计 | 实机取景 |
|---|---|
| ![原设计](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b88a68fa5e66f60bc5d0f2899a89b23bead8483c/docs/design/world/codex/%E6%97%A7%E5%9F%8E%E5%8C%BA/%E6%88%BF%E5%AD%90%E8%AE%BE%E8%AE%A1/%E5%9B%BE/%E4%B8%9C%E9%97%A8%E5%A4%A7%E8%A1%9719%E5%8F%B7.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/7165c835e9aeccf2ae3a967fd0de4b8b3c5d2c03/docs/design/godot3d/courses/oldcity/reference-view.jpg) |

| 同机位改前 | 改后 |
|---|---|
| ![近照](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/7165c835e9aeccf2ae3a967fd0de4b8b3c5d2c03/docs/design/godot3d/courses/oldcity/before-near.jpg) | ![近照](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/7165c835e9aeccf2ae3a967fd0de4b8b3c5d2c03/docs/design/godot3d/courses/oldcity/after-near.jpg) |
| ![细节](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/7165c835e9aeccf2ae3a967fd0de4b8b3c5d2c03/docs/design/godot3d/courses/oldcity/before-detail.jpg) | ![细节](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/7165c835e9aeccf2ae3a967fd0de4b8b3c5d2c03/docs/design/godot3d/courses/oldcity/after-detail.jpg) |

按 g2 石墙 75 × 36 厘米、ro3 旧瓦 17 × 20 厘米复核。两处近照均为 5 米。旧城区比对 2,423,529 个三角面，319,640 个恢复接缝，顶点、法线和颜色均保留。三轮街景取景接近原图左前方，视野比例仍有差异。窗格、花箱、爬藤、街面和参考有差距，这次只改接缝。 [街上改前](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/7165c835e9aeccf2ae3a967fd0de4b8b3c5d2c03/docs/design/godot3d/courses/oldcity/before-street.jpg) · [改后](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/7165c835e9aeccf2ae3a967fd0de4b8b3c5d2c03/docs/design/godot3d/courses/oldcity/after-street.jpg)

---

### 第 4 件 · 雾松哨 2009 · `711796d7e2094c049fa5cc4dad3e8d19b55dfbe3` · #740 `b88a68fa`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/711796d7e2094c049fa5cc4dad3e8d19b55dfbe3/docs/design/godot3d/courses/resin/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/711796d7e2094c049fa5cc4dad3e8d19b55dfbe3/docs/design/godot3d/courses/resin/after.jpg) |

雾松哨 30 栋与清单一致。2009 号按 22 × 50 厘米排深绿瓦，缝宽 2 厘米。墙面的原木端面保留。街景上方有大块浅色树影，改前也存在，待单独核对。35 个村中已按地区启用 30 处，涉及清单 1,901 栋，每村实拍一例。另 5 处按总入口跳过。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/711796d7e2094c049fa5cc4dad3e8d19b55dfbe3/docs/design/godot3d/courses/resin/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/711796d7e2094c049fa5cc4dad3e8d19b55dfbe3/docs/design/godot3d/courses/resin/detail.jpg)

---

### 第 4 件 · 北角渔港 2318 · `3be3e516478adc2a50d8444bc883007c60f02bcb` · #740 `b88a68fa`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/3be3e516478adc2a50d8444bc883007c60f02bcb/docs/design/godot3d/courses/fishnet/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/3be3e516478adc2a50d8444bc883007c60f02bcb/docs/design/godot3d/courses/fishnet/after.jpg) |

北角渔港 91 栋与清单一致。2318 号蓝墙为 22 厘米竖板，缝宽 1.6 厘米，无横向切块。街景可见弧顶顺坡板缝，渔网和浮球是原有构件。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/3be3e516478adc2a50d8444bc883007c60f02bcb/docs/design/godot3d/courses/fishnet/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/3be3e516478adc2a50d8444bc883007c60f02bcb/docs/design/godot3d/courses/fishnet/detail.jpg)

---

### 第 4 件 · 松林牧场 2016 · `56d07592eb54fa88fac6d01ec7787e0e54f19757` · #740 `b88a68fa`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/56d07592eb54fa88fac6d01ec7787e0e54f19757/docs/design/godot3d/courses/dairy/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/56d07592eb54fa88fac6d01ec7787e0e54f19757/docs/design/godot3d/courses/dairy/after.jpg) |

松林牧场 19 栋与清单一致。2016 号灰瓦按 24 × 40 厘米排，缝宽 2 厘米，保留二楼已有的横木和吊架。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/56d07592eb54fa88fac6d01ec7787e0e54f19757/docs/design/godot3d/courses/dairy/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/56d07592eb54fa88fac6d01ec7787e0e54f19757/docs/design/godot3d/courses/dairy/detail.jpg)

---

### 第 4 件 · 极光湾 2010 · `581e229bc8fde4b22785e2aaf8f2814f6d3d38c3` · #740 `b88a68fa`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/581e229bc8fde4b22785e2aaf8f2814f6d3d38c3/docs/design/godot3d/courses/aurora/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/581e229bc8fde4b22785e2aaf8f2814f6d3d38c3/docs/design/godot3d/courses/aurora/after.jpg) |

极光湾 53 栋与清单一致。2010 号天窗边的灰蓝瓦按 30 × 40 厘米铺，缝宽 3 厘米。天窗和屋脊保留，街上也能看见石脚分层。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/581e229bc8fde4b22785e2aaf8f2814f6d3d38c3/docs/design/godot3d/courses/aurora/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/581e229bc8fde4b22785e2aaf8f2814f6d3d38c3/docs/design/godot3d/courses/aurora/detail.jpg)

---

### 第 4 件 · 东望港 2014 · `8389347e045905832c5556f7827b1c80a6a48fdf` · #740 `b88a68fa`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/8389347e045905832c5556f7827b1c80a6a48fdf/docs/design/godot3d/courses/oyster/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/8389347e045905832c5556f7827b1c80a6a48fdf/docs/design/godot3d/courses/oyster/after.jpg) |

东望港 92 栋与清单一致。2014 号按 20 × 13 厘米排石块，窗台左右同一皮石缝连续，底部石脚独立。街景右侧售卖口后仍是平面，保留原设计，未增改柜台。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/8389347e045905832c5556f7827b1c80a6a48fdf/docs/design/godot3d/courses/oyster/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/8389347e045905832c5556f7827b1c80a6a48fdf/docs/design/godot3d/courses/oyster/detail.jpg)

---

### 第 4 件 · 枫脚村 13691 · `fbbf819d9c6a953167173167c1044259a9b18dc7` · #740 `b88a68fa`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/fbbf819d9c6a953167173167c1044259a9b18dc7/docs/design/godot3d/courses/persimmon/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/fbbf819d9c6a953167173167c1044259a9b18dc7/docs/design/godot3d/courses/persimmon/after.jpg) |

枫脚村 51 栋与清单一致。13691 号按 20 × 28 厘米排红瓦，缝宽 2 厘米。屋面交接处两坡各自顺坡铺排，门廊下能看到石墙分层，原有柿串和柱子未动。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/fbbf819d9c6a953167173167c1044259a9b18dc7/docs/design/godot3d/courses/persimmon/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/fbbf819d9c6a953167173167c1044259a9b18dc7/docs/design/godot3d/courses/persimmon/detail.jpg)

---

### 第 4 件 · 东角村 2037 · `cf80ccaf5becd608f663ef3f72cb12f907887a4c` · #740 `b88a68fa`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cf80ccaf5becd608f663ef3f72cb12f907887a4c/docs/design/godot3d/courses/plum/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cf80ccaf5becd608f663ef3f72cb12f907887a4c/docs/design/godot3d/courses/plum/after.jpg) |

东角村 58 栋的编号与材料清单吻合。2037 号保留原屋顶和灰泥山墙，按 28 × 32 厘米排紫瓦，缝宽 3 厘米。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cf80ccaf5becd608f663ef3f72cb12f907887a4c/docs/design/godot3d/courses/plum/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cf80ccaf5becd608f663ef3f72cb12f907887a4c/docs/design/godot3d/courses/plum/detail.jpg)

---

### 第 4 件 · 风渡村 2032 · `a7735f8ea2ee4cb0e42d250c79e7d886444d22e6` · #740 `b88a68fa`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a7735f8ea2ee4cb0e42d250c79e7d886444d22e6/docs/design/godot3d/courses/sail/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a7735f8ea2ee4cb0e42d250c79e7d886444d22e6/docs/design/godot3d/courses/sail/after.jpg) |

风渡村 60 栋恢复接缝，2032 号按 20 厘米排横板，压低原先盖过木纹的菱形底纹，保留窗套。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a7735f8ea2ee4cb0e42d250c79e7d886444d22e6/docs/design/godot3d/courses/sail/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a7735f8ea2ee4cb0e42d250c79e7d886444d22e6/docs/design/godot3d/courses/sail/detail.jpg)

---

### 第 4 件 · 竹里村 13765 · `9cb85173ec051dd2b0d1d4cf7729e506483abce3` · #740 `b88a68fa`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/9cb85173ec051dd2b0d1d4cf7729e506483abce3/docs/design/godot3d/courses/bamboo/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/9cb85173ec051dd2b0d1d4cf7729e506483abce3/docs/design/godot3d/courses/bamboo/after.jpg) |

竹里村 64 栋恢复接缝。13765 号顺弧顶只排 15 厘米宽的长板，保留立体竹节和窗格。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/9cb85173ec051dd2b0d1d4cf7729e506483abce3/docs/design/godot3d/courses/bamboo/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/9cb85173ec051dd2b0d1d4cf7729e506483abce3/docs/design/godot3d/courses/bamboo/detail.jpg)

---

### 第 4 件 · 麦笛村 13754 · `6619d2bf7d9cf42eb60a6fb0b32813d8324a1c3c` · #740 `b88a68fa`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/6619d2bf7d9cf42eb60a6fb0b32813d8324a1c3c/docs/design/godot3d/courses/barley/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/6619d2bf7d9cf42eb60a6fb0b32813d8324a1c3c/docs/design/godot3d/courses/barley/after.jpg) |

麦笛村 64 栋恢复材料。13754 号瓦片 20 × 36 厘米、缝宽 2 厘米，保留原拱门、窗套及檐口造型。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/6619d2bf7d9cf42eb60a6fb0b32813d8324a1c3c/docs/design/godot3d/courses/barley/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/6619d2bf7d9cf42eb60a6fb0b32813d8324a1c3c/docs/design/godot3d/courses/barley/detail.jpg)

---

### 第 4 件 · 杉下村 13731 · `2078f192c9a6eb05bc3319aa319713f1133c838d` · #740 `b88a68fa`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/2078f192c9a6eb05bc3319aa319713f1133c838d/docs/design/godot3d/courses/cedar/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/2078f192c9a6eb05bc3319aa319713f1133c838d/docs/design/godot3d/courses/cedar/after.jpg) |

杉下村核对 67 栋，66 组弧形木瓦数据均能按檐圈展开。13731 号按 20 × 50 厘米排瓦，弯角每圈取整片，实际宽度随周长微调。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/2078f192c9a6eb05bc3319aa319713f1133c838d/docs/design/godot3d/courses/cedar/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/2078f192c9a6eb05bc3319aa319713f1133c838d/docs/design/godot3d/courses/cedar/detail.jpg)

---

### 第 4 件 · 染井村 12441 · `4dc1c559de89bb449fb2a6b96179f0304b65629b` · #740 `b88a68fa`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/4dc1c559de89bb449fb2a6b96179f0304b65629b/docs/design/godot3d/courses/indigo/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/4dc1c559de89bb449fb2a6b96179f0304b65629b/docs/design/godot3d/courses/indigo/after.jpg) |

染井村 69 栋接回材料。12441 号浅色瓦 30 × 34 厘米，两侧瓦面保留中间原有排水槽。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/4dc1c559de89bb449fb2a6b96179f0304b65629b/docs/design/godot3d/courses/indigo/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/4dc1c559de89bb449fb2a6b96179f0304b65629b/docs/design/godot3d/courses/indigo/detail.jpg)

---

### 第 4 件 · 潮见村 12377 · `ebb3651afef460dc9071b1b290fe656a7c9be347` · #740 `b88a68fa`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/ebb3651afef460dc9071b1b290fe656a7c9be347/docs/design/godot3d/courses/nori/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/ebb3651afef460dc9071b1b290fe656a7c9be347/docs/design/godot3d/courses/nori/after.jpg) |

潮见村 69 栋接回材料。12377 号屋顶上的立体晒架保留，30 × 34 厘米的错缝瓦从架间可见，门前草坡仍然偏陡。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/ebb3651afef460dc9071b1b290fe656a7c9be347/docs/design/godot3d/courses/nori/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/ebb3651afef460dc9071b1b290fe656a7c9be347/docs/design/godot3d/courses/nori/detail.jpg)

---

### 第 4 件 · 半山驿 2000 · `eca5e129d1cf88d9c4cf6cc91a7a3cd86d5424c1` · #740 `535820ca`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/eca5e129d1cf88d9c4cf6cc91a7a3cd86d5424c1/docs/design/godot3d/courses/ridge/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/eca5e129d1cf88d9c4cf6cc91a7a3cd86d5424c1/docs/design/godot3d/courses/ridge/after.jpg) |

半山驿 113 栋恢复原材料，2000 号抽查 75 × 45 厘米石块和墙身接缝。按总入口暂跳南灯村、风草村、风沙驿、苔径口、椰影岛。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/eca5e129d1cf88d9c4cf6cc91a7a3cd86d5424c1/docs/design/godot3d/courses/ridge/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/eca5e129d1cf88d9c4cf6cc91a7a3cd86d5424c1/docs/design/godot3d/courses/ridge/detail.jpg)

---

### 第 4 件 · 鹭湾村 12720 · `b0d292800492f35e3e6ebe3164550c5f39e66d24` · #740 `535820ca`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b0d292800492f35e3e6ebe3164550c5f39e66d24/docs/design/godot3d/courses/heron/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b0d292800492f35e3e6ebe3164550c5f39e66d24/docs/design/godot3d/courses/heron/after.jpg) |

鹭湾村 72 栋恢复材料，12720 号竹编按 5 × 50 厘米对齐，8 毫米接缝，减弱底层斑纹，远处按投影大小淡出。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b0d292800492f35e3e6ebe3164550c5f39e66d24/docs/design/godot3d/courses/heron/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b0d292800492f35e3e6ebe3164550c5f39e66d24/docs/design/godot3d/courses/heron/detail.jpg)

---

### 第 4 件 · 盐田村 11450 · `0cc206ae5f92df7573690e8c79a16819742bbded` · #740 `535820ca`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0cc206ae5f92df7573690e8c79a16819742bbded/docs/design/godot3d/courses/pans/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0cc206ae5f92df7573690e8c79a16819742bbded/docs/design/godot3d/courses/pans/after.jpg) |

盐田村 53 处对应材料均为门阶，按 60 × 30 厘米接回。11450 号正面和踏面同角度复查，保留原屋面。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0cc206ae5f92df7573690e8c79a16819742bbded/docs/design/godot3d/courses/pans/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0cc206ae5f92df7573690e8c79a16819742bbded/docs/design/godot3d/courses/pans/detail.jpg)

---

### 第 4 件 · 长滩村 12664 · `bae490e96205594e6e2b631d8ec20b86c48cb605` · #740 `535820ca`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bae490e96205594e6e2b631d8ec20b86c48cb605/docs/design/godot3d/courses/strand/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bae490e96205594e6e2b631d8ec20b86c48cb605/docs/design/godot3d/courses/strand/after.jpg) |

长滩村 56 栋恢复接缝。12664 号为整张长屋面，按 30 厘米宽、1.6 厘米缝宽只画竖缝，墙上木板只画横缝。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bae490e96205594e6e2b631d8ec20b86c48cb605/docs/design/godot3d/courses/strand/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bae490e96205594e6e2b631d8ec20b86c48cb605/docs/design/godot3d/courses/strand/detail.jpg)

---

### 第 4 件 · 西湾村 11503 · `62d8a5cb8ccb8205d409f3d411cebd8941c2cb99` · #740 `535820ca`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/62d8a5cb8ccb8205d409f3d411cebd8941c2cb99/docs/design/godot3d/courses/westbay/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/62d8a5cb8ccb8205d409f3d411cebd8941c2cb99/docs/design/godot3d/courses/westbay/after.jpg) |

西湾村 60 栋接回材料。11503 号屋面和小檐各用原瓦，20 厘米高的长木板只留横缝，窗下石墙保留错缝。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/62d8a5cb8ccb8205d409f3d411cebd8941c2cb99/docs/design/godot3d/courses/westbay/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/62d8a5cb8ccb8205d409f3d411cebd8941c2cb99/docs/design/godot3d/courses/westbay/detail.jpg)

---

### 第 4 件 · 海门村 12551 · `a03d178b9d1049a5b42b59bb02c19c798613fa1e` · #740 `535820ca`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a03d178b9d1049a5b42b59bb02c19c798613fa1e/docs/design/godot3d/courses/seagate/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a03d178b9d1049a5b42b59bb02c19c798613fa1e/docs/design/godot3d/courses/seagate/after.jpg) |

海门村 91 栋接回墙砖、瓦和石脚。12551 号的蓝灰瓦 30 × 24 厘米，缝宽 2 厘米，街面保留晾衣架和木桶。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a03d178b9d1049a5b42b59bb02c19c798613fa1e/docs/design/godot3d/courses/seagate/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a03d178b9d1049a5b42b59bb02c19c798613fa1e/docs/design/godot3d/courses/seagate/detail.jpg)

---

### 第 4 件 · 青榄村 13825 · `295ddeb290708bbbfb40708f6810421f91e093cc` · #740 `535820ca`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/295ddeb290708bbbfb40708f6810421f91e093cc/docs/design/godot3d/courses/olive/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/295ddeb290708bbbfb40708f6810421f91e093cc/docs/design/godot3d/courses/olive/after.jpg) |

青榄村 79 栋接回材料，13825 号取 24 × 42 厘米瓦、缝宽 3 厘米，街面图可对照墙石和绿窗套。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/295ddeb290708bbbfb40708f6810421f91e093cc/docs/design/godot3d/courses/olive/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/295ddeb290708bbbfb40708f6810421f91e093cc/docs/design/godot3d/courses/olive/detail.jpg)

---

### 第 4 件 · 茶坡 11690 · `74cef8d9c70140718ccd0d08f756c31da29f2e2d` · #740 `535820ca`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/74cef8d9c70140718ccd0d08f756c31da29f2e2d/docs/design/godot3d/courses/tea/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/74cef8d9c70140718ccd0d08f756c31da29f2e2d/docs/design/godot3d/courses/tea/after.jpg) |

茶坡 53 栋找回原材料，抽拍 11690 号 26 × 30 厘米的深红瓦，保留檐下木格栅。街景近端有秋千，瓦面从上方另拍。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/74cef8d9c70140718ccd0d08f756c31da29f2e2d/docs/design/godot3d/courses/tea/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/74cef8d9c70140718ccd0d08f756c31da29f2e2d/docs/design/godot3d/courses/tea/detail.jpg)

---

### 第 4 件 · 石滩 11516 · `505c1b67667f27f67db2467f60c7a8cad04ec0d8` · #740 `535820ca`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/505c1b67667f27f67db2467f60c7a8cad04ec0d8/docs/design/godot3d/courses/shingle/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/505c1b67667f27f67db2467f60c7a8cad04ec0d8/docs/design/godot3d/courses/shingle/after.jpg) |

石滩 19 栋恢复原材料，抽拍 11516 号 28 × 22 厘米瓦、38 × 26 厘米墙石，保留原有压瓦石。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/505c1b67667f27f67db2467f60c7a8cad04ec0d8/docs/design/godot3d/courses/shingle/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/505c1b67667f27f67db2467f60c7a8cad04ec0d8/docs/design/godot3d/courses/shingle/detail.jpg)

---

### 第 4 件 · 盐湾 2331 · `e3be11c2a0f2d906730bde62e3ba3d9a6b79f4a0` · #740 `535820ca`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/e3be11c2a0f2d906730bde62e3ba3d9a6b79f4a0/docs/design/godot3d/courses/brine/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/e3be11c2a0f2d906730bde62e3ba3d9a6b79f4a0/docs/design/godot3d/courses/brine/after.jpg) |

盐湾 56 栋恢复石阶材料。2331 号按 60 × 30 厘米、3 厘米缝宽复拍，踏面随房屋转向，前沿与立面接缝对齐。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/e3be11c2a0f2d906730bde62e3ba3d9a6b79f4a0/docs/design/godot3d/courses/brine/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/e3be11c2a0f2d906730bde62e3ba3d9a6b79f4a0/docs/design/godot3d/courses/brine/detail.jpg)

---

### 第 4 件 · 桥头村 11729 · `71658816d66f6f07e79d788892457a22b36473f7` · #740 `535820ca`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/71658816d66f6f07e79d788892457a22b36473f7/docs/design/godot3d/courses/qiaotou/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/71658816d66f6f07e79d788892457a22b36473f7/docs/design/godot3d/courses/qiaotou/after.jpg) |

桥头村 70 栋屋瓦恢复 26 × 30 厘米错缝，11729 号同角度对照保留原石墙。前七村共核对 462 个编号，各抽拍一栋，未逐栋验收。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/71658816d66f6f07e79d788892457a22b36473f7/docs/design/godot3d/courses/qiaotou/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/71658816d66f6f07e79d788892457a22b36473f7/docs/design/godot3d/courses/qiaotou/detail.jpg)

---

### 第 4 件 · 落羽村 12245 · `bd75a4f0880656fadcf06a46f2b38fb45645b11e` · #740 `535820ca`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bd75a4f0880656fadcf06a46f2b38fb45645b11e/docs/design/godot3d/courses/luoyu/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bd75a4f0880656fadcf06a46f2b38fb45645b11e/docs/design/godot3d/courses/luoyu/after.jpg) |

落羽村 90 栋屋瓦恢复横缝。12245 号 26 × 30 厘米，缝宽 3 厘米，保留原烟囱和石脚。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bd75a4f0880656fadcf06a46f2b38fb45645b11e/docs/design/godot3d/courses/luoyu/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bd75a4f0880656fadcf06a46f2b38fb45645b11e/docs/design/godot3d/courses/luoyu/detail.jpg)

---

### 第 4 件 · 麦丘村 11040 · `ee7053dae233a4aff0fda69115271e8f0e1bae90` · #740 `535820ca`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/ee7053dae233a4aff0fda69115271e8f0e1bae90/docs/design/godot3d/courses/wheat/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/ee7053dae233a4aff0fda69115271e8f0e1bae90/docs/design/godot3d/courses/wheat/after.jpg) |

麦丘村只启用清单 63 栋，另 23 栋未动。11040 号 20 × 28 厘米，缝宽 9 毫米，宽高对照七村清单，缝宽取自模型，两份共用材料表均缺麦丘村。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/ee7053dae233a4aff0fda69115271e8f0e1bae90/docs/design/godot3d/courses/wheat/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/ee7053dae233a4aff0fda69115271e8f0e1bae90/docs/design/godot3d/courses/wheat/detail.jpg)

---

### 第 4 件 · 南麦村 11384 · `6585b150dde3d84d15932833e4ed6c219be7e602` · #740 `535820ca`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/6585b150dde3d84d15932833e4ed6c219be7e602/docs/design/godot3d/courses/nanmai/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/6585b150dde3d84d15932833e4ed6c219be7e602/docs/design/godot3d/courses/nanmai/after.jpg) |

南麦村 36 栋砖墙恢复 30 × 10 厘米错缝，1.4 厘米浅缝。抽看 11384 号窗边和石脚，保留原有竖缝屋顶和手工谷仓。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/6585b150dde3d84d15932833e4ed6c219be7e602/docs/design/godot3d/courses/nanmai/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/6585b150dde3d84d15932833e4ed6c219be7e602/docs/design/godot3d/courses/nanmai/detail.jpg)

---

### 第 4 件 · 渡口村 11231 · `3188f60a6a53716b5f1e9c274b55675f5de506ef` · #740 `535820ca`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/3188f60a6a53716b5f1e9c274b55675f5de506ef/docs/design/godot3d/courses/dukou/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/3188f60a6a53716b5f1e9c274b55675f5de506ef/docs/design/godot3d/courses/dukou/after.jpg) |

渡口村核对 63 栋瓦片记录，11231 号的红瓦恢复 26 × 30 厘米错缝，未替换老渡口和杂货铺的手工瓦。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/3188f60a6a53716b5f1e9c274b55675f5de506ef/docs/design/godot3d/courses/dukou/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/3188f60a6a53716b5f1e9c274b55675f5de506ef/docs/design/godot3d/courses/dukou/detail.jpg)

---

### 第 4 件 · 湖尾村 11987 · `ed12ab4632827de6a4bca60ee00aff36696c44a2` · #740 `a596c949`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/ed12ab4632827de6a4bca60ee00aff36696c44a2/docs/design/godot3d/courses/huwei/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/ed12ab4632827de6a4bca60ee00aff36696c44a2/docs/design/godot3d/courses/huwei/after.jpg) |

湖尾村核对了 32 栋的 24 × 24 厘米木瓦，抽拍 11987 号，保留 11979 和 2017 的手工屋面。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/ed12ab4632827de6a4bca60ee00aff36696c44a2/docs/design/godot3d/courses/huwei/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/ed12ab4632827de6a4bca60ee00aff36696c44a2/docs/design/godot3d/courses/huwei/detail.jpg)

---

### 第 4 件 · 东岔口 2002 · `0fd35e96302025bc6b8c93c08e66981bf51ccf3f` · #740 `a596c949`

| 5 米改前 | 5 米改后 |
|---|---|
| ![原实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0fd35e96302025bc6b8c93c08e66981bf51ccf3f/docs/design/godot3d/courses/dongcha/before.jpg) | ![新实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0fd35e96302025bc6b8c93c08e66981bf51ccf3f/docs/design/godot3d/courses/dongcha/after.jpg) |

东岔口 108 栋的 26 × 30 厘米瓦恢复错缝，缝宽 3 厘米。抽拍 2002 号，未动石脚。 [街上](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0fd35e96302025bc6b8c93c08e66981bf51ccf3f/docs/design/godot3d/courses/dongcha/street.jpg) · [近看](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/0fd35e96302025bc6b8c93c08e66981bf51ccf3f/docs/design/godot3d/courses/dongcha/detail.jpg)

---

### 第 3 件 · 9/9 渡口村杂货铺 · `88ece7ae4e7566f8390e72850c96e4fc654235f2` · #740 `2ac9865c`

| 设计 | Godot 实机 |
|---|---|
| ![设计](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/2ac9865c0da5acc3f1f86061269e19f3fb3f9ea8/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E8%A1%97%E6%99%AF%E5%85%AD%E5%BC%A0/%E5%9B%BE/%E6%B8%A1%E5%8F%A3%E6%9D%91%E6%9D%82%E8%B4%A7%E9%93%BA_%E8%AE%BE%E8%AE%A1%E5%9B%BE.jpg) | ![实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/88ece7ae4e7566f8390e72850c96e4fc654235f2/docs/design/godot3d/streets/ferry/ferry.jpg) |

渡口村 11209 改了双卖货窗、四层货架、三盏灯、短棚和窗下花箱，撤掉挡路的箱桶，2001 改了木架、瓦檐、斜撑、三张长椅和铜钟，保留了环岛黄叶树。四轮复拍和 1.7 米视高步行 58.25 米后，瓦面仍偏红，远处坡地、路灯阴影和图有差距；第 3 件九个角度都已贴图，尚未达到逐图一致。

[iShop](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/88ece7ae4e7566f8390e72850c96e4fc654235f2/docs/design/godot3d/streets/ferry/iShop.jpg) · [iGoods](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/88ece7ae4e7566f8390e72850c96e4fc654235f2/docs/design/godot3d/streets/ferry/iGoods.jpg) · [iWall](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/88ece7ae4e7566f8390e72850c96e4fc654235f2/docs/design/godot3d/streets/ferry/iWall.jpg) · [iRoom](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/88ece7ae4e7566f8390e72850c96e4fc654235f2/docs/design/godot3d/streets/ferry/iRoom.jpg) · [iHall](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/88ece7ae4e7566f8390e72850c96e4fc654235f2/docs/design/godot3d/streets/ferry/iHall.jpg) · [iBench](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/88ece7ae4e7566f8390e72850c96e4fc654235f2/docs/design/godot3d/streets/ferry/iBench.jpg) · [iTurn](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/88ece7ae4e7566f8390e72850c96e4fc654235f2/docs/design/godot3d/streets/ferry/iTurn.jpg) · [iCorner](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/88ece7ae4e7566f8390e72850c96e4fc654235f2/docs/design/godot3d/streets/ferry/iCorner.jpg) · [iLoop](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/88ece7ae4e7566f8390e72850c96e4fc654235f2/docs/design/godot3d/streets/ferry/iLoop.jpg) · [iDock](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/88ece7ae4e7566f8390e72850c96e4fc654235f2/docs/design/godot3d/streets/ferry/iDock.jpg)

---

### 第 3 件 · 8/9 湖尾村杂货铺 · `73bc97d43745ad73f929ad297e998fbef5321a68` · #740 `903c0372`

| 设计 | Godot 实机 |
|---|---|
| ![设计](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/903c0372a24eb38d63f0d7214a4e832ff606905d/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E8%A1%97%E6%99%AF%E5%85%AD%E5%BC%A0/%E5%9B%BE/%E6%B9%96%E5%B0%BE%E6%9D%91%E6%9D%82%E8%B4%A7%E9%93%BA_%E8%AE%BE%E8%AE%A1%E5%9B%BE.jpg) | ![实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/73bc97d43745ad73f929ad297e998fbef5321a68/docs/design/godot3d/streets/lake/lake.jpg) |

湖尾村 11979 改成横木板和木瓦，右窗开通，换短棚、斜架、三篮果、长椅和船具，2017 旁架回原船；1.7 米视高走过 51.90 米。四轮对照后仍有差距，木墙比图亮、草叶偏密，右侧货车和斑马线按原场景保留，停车位等新版资料。

[hFront](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/73bc97d43745ad73f929ad297e998fbef5321a68/docs/design/godot3d/streets/lake/hFront.jpg) · [hGoods](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/73bc97d43745ad73f929ad297e998fbef5321a68/docs/design/godot3d/streets/lake/hGoods.jpg) · [hBench](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/73bc97d43745ad73f929ad297e998fbef5321a68/docs/design/godot3d/streets/lake/hBench.jpg) · [hBoat](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/73bc97d43745ad73f929ad297e998fbef5321a68/docs/design/godot3d/streets/lake/hBoat.jpg) · [hWall](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/73bc97d43745ad73f929ad297e998fbef5321a68/docs/design/godot3d/streets/lake/hWall.jpg) · [hRoom](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/73bc97d43745ad73f929ad297e998fbef5321a68/docs/design/godot3d/streets/lake/hRoom.jpg) · [hWalk](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/73bc97d43745ad73f929ad297e998fbef5321a68/docs/design/godot3d/streets/lake/hWalk.jpg) · [hBow](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/73bc97d43745ad73f929ad297e998fbef5321a68/docs/design/godot3d/streets/lake/hBow.jpg)

---

### 第 3 件 · 7/9 桥头村茶亭 · `cc23ca1247749e856f5bef2f3a8181555486df9f` · #740 `a9e9360c`

| 设计 | Godot 实机 |
|---|---|
| ![设计](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a9e9360c1c5d3c228e41db9c9d124f99358c0b37/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E8%A1%97%E6%99%AF%E5%85%AD%E5%BC%A0/%E5%9B%BE/%E6%A1%A5%E5%A4%B4%E6%9D%91%E8%8C%B6%E4%BA%AD_%E8%AE%BE%E8%AE%A1%E5%9B%BE.jpg) | ![实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cc23ca1247749e856f5bef2f3a8181555486df9f/docs/design/godot3d/streets/tea/tea.jpg) |

2012 茶亭重开双窗，石墙按五种行高铺砌，保留门和楼上窗，配了茶架、铜壶、长桌和六凳，杆线移到 (7779, 5022)。沿人行道、门前和桌间走了 56.07 米，窗台、草边和远处坡面仍有差异，沿街远端白车疑似悬空，等车位更新。

[teaFront](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cc23ca1247749e856f5bef2f3a8181555486df9f/docs/design/godot3d/streets/tea/teaFront.jpg) · [teaSide](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cc23ca1247749e856f5bef2f3a8181555486df9f/docs/design/godot3d/streets/tea/teaSide.jpg) · [teaInside](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cc23ca1247749e856f5bef2f3a8181555486df9f/docs/design/godot3d/streets/tea/teaInside.jpg) · [teaTable](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cc23ca1247749e856f5bef2f3a8181555486df9f/docs/design/godot3d/streets/tea/teaTable.jpg) · [teaDoor](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cc23ca1247749e856f5bef2f3a8181555486df9f/docs/design/godot3d/streets/tea/teaDoor.jpg) · [teaCounter](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cc23ca1247749e856f5bef2f3a8181555486df9f/docs/design/godot3d/streets/tea/teaCounter.jpg) · [pole](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cc23ca1247749e856f5bef2f3a8181555486df9f/docs/design/godot3d/streets/tea/pole.jpg)

---

### 第 3 件 · 6/9 东岔口大路市集 · `01e2bb08a582afd384cc3c9ffa98e5132d922aaa` · #740 `a9e9360c`

| 设计 | Godot 实机 |
|---|---|
| ![设计](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a9e9360c1c5d3c228e41db9c9d124f99358c0b37/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E8%A1%97%E6%99%AF%E5%85%AD%E5%BC%A0/%E5%9B%BE/%E4%B8%9C%E5%B2%94%E5%8F%A3%E5%A4%A7%E8%B7%AF%E5%B8%82%E9%9B%86_%E8%AE%BE%E8%AE%A1%E5%9B%BE.jpg) | ![实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/01e2bb08a582afd384cc3c9ffa98e5132d922aaa/docs/design/godot3d/streets/market/market.jpg) |

重铺市集入口缓坡和巷口石条，补摊位、双面货架、茶棚桌凳、两处补路、车辙及沟盖，白黄线分开保留。入口、主路、茶棚原线复走 96.91 米无阻，树色分布、原有停车、茶棚窗框和影子浓度仍与设计图不同。

[marketgate](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/01e2bb08a582afd384cc3c9ffa98e5132d922aaa/docs/design/godot3d/streets/market/marketgate.jpg) · [produce](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/01e2bb08a582afd384cc3c9ffa98e5132d922aaa/docs/design/godot3d/streets/market/produce.jpg) · [rug](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/01e2bb08a582afd384cc3c9ffa98e5132d922aaa/docs/design/godot3d/streets/market/rug.jpg) · [cup](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/01e2bb08a582afd384cc3c9ffa98e5132d922aaa/docs/design/godot3d/streets/market/cup.jpg) · [teahouse](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/01e2bb08a582afd384cc3c9ffa98e5132d922aaa/docs/design/godot3d/streets/market/teahouse.jpg) · [mroad](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/01e2bb08a582afd384cc3c9ffa98e5132d922aaa/docs/design/godot3d/streets/market/mroad.jpg) · [circle](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/01e2bb08a582afd384cc3c9ffa98e5132d922aaa/docs/design/godot3d/streets/market/circle.jpg)

---

### 第 3 件 · 5/9 东岔口布摊 · `a3dfe5398f1acd4829ca8570573e90792a6c27cb` · #740 `a9e9360c`

| 设计 | Godot 实机 |
|---|---|
| ![设计](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a9e9360c1c5d3c228e41db9c9d124f99358c0b37/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E8%A1%97%E6%99%AF%E5%85%AD%E5%BC%A0/%E5%9B%BE/%E4%B8%9C%E5%B2%94%E5%8F%A3%E5%B8%83%E6%91%8A_%E8%AE%BE%E8%AE%A1%E5%9B%BE.jpg) | ![实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a3dfe5398f1acd4829ca8570573e90792a6c27cb/docs/design/godot3d/streets/cloth/cloth.jpg) |

按原位换掉三座旧摊，重做垂布、卷芯、陶器、木架和石板路，恢复木栅和坡上两户的瓦檐。1.7 米实走 23.25 米无阻，三轮后窗框仍偏暗，树冠、远处车辆和影子方向与图有差异。

[bolts](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a3dfe5398f1acd4829ca8570573e90792a6c27cb/docs/design/godot3d/streets/cloth/bolts.jpg) · [path](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a3dfe5398f1acd4829ca8570573e90792a6c27cb/docs/design/godot3d/streets/cloth/path.jpg) · [manor](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a3dfe5398f1acd4829ca8570573e90792a6c27cb/docs/design/godot3d/streets/cloth/manor.jpg) · [bobbin](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a3dfe5398f1acd4829ca8570573e90792a6c27cb/docs/design/godot3d/streets/cloth/bobbin.jpg) · [calico](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a3dfe5398f1acd4829ca8570573e90792a6c27cb/docs/design/godot3d/streets/cloth/calico.jpg) · [fence](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a3dfe5398f1acd4829ca8570573e90792a6c27cb/docs/design/godot3d/streets/cloth/fence.jpg) · [pots](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a3dfe5398f1acd4829ca8570573e90792a6c27cb/docs/design/godot3d/streets/cloth/pots.jpg)

---

### 第 3 件 · 4/9 星川夜里街道 · `cae36addfd67a483a8708aadc68cfe35dbfc7e70` · #740 `a9e9360c`

| 设计 | Godot 实机 |
|---|---|
| ![设计](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a9e9360c1c5d3c228e41db9c9d124f99358c0b37/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E8%A1%97%E6%99%AF%E5%85%AD%E5%BC%A0/%E5%9B%BE/%E6%98%9F%E5%B7%9D%E5%A4%9C%E9%87%8C%E8%A1%97%E9%81%93_%E8%AE%BE%E8%AE%A1%E5%9B%BE.jpg) | ![实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cae36addfd67a483a8708aadc68cfe35dbfc7e70/docs/design/godot3d/streets/star/star.jpg) |

八块双面灯箱按楼号、图案和尺寸核过，修了两组信号灯、路灯过曝、阳台与店内照明。两侧实走 204 米，雨停后湿度 0.587，路面保留灯影。三轮后近店货架仍偏白，左侧店开灯范围和近灯柱轮廓与图还有差异。

[breakfast](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cae36addfd67a483a8708aadc68cfe35dbfc7e70/docs/design/godot3d/streets/star/breakfast.jpg) · [brunch](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cae36addfd67a483a8708aadc68cfe35dbfc7e70/docs/design/godot3d/streets/star/brunch.jpg) · [basket](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cae36addfd67a483a8708aadc68cfe35dbfc7e70/docs/design/godot3d/streets/star/basket.jpg) · [coffee](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cae36addfd67a483a8708aadc68cfe35dbfc7e70/docs/design/godot3d/streets/star/coffee.jpg) · [blooms](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cae36addfd67a483a8708aadc68cfe35dbfc7e70/docs/design/godot3d/streets/star/blooms.jpg) · [books](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cae36addfd67a483a8708aadc68cfe35dbfc7e70/docs/design/godot3d/streets/star/books.jpg) · [farside](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cae36addfd67a483a8708aadc68cfe35dbfc7e70/docs/design/godot3d/streets/star/farside.jpg) · [shirts](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cae36addfd67a483a8708aadc68cfe35dbfc7e70/docs/design/godot3d/streets/star/shirts.jpg) · [tea_shop](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cae36addfd67a483a8708aadc68cfe35dbfc7e70/docs/design/godot3d/streets/star/tea_shop.jpg) · [noon](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cae36addfd67a483a8708aadc68cfe35dbfc7e70/docs/design/godot3d/streets/star/noon.jpg) · [wet](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/cae36addfd67a483a8708aadc68cfe35dbfc7e70/docs/design/godot3d/streets/star/wet.jpg)

---

### 第 3 件 · 3/9 灯河港白天街道 · `28cdd1cae209500705ed180dfa5508c831319689` · #740 `a9e9360c`

| 设计 | Godot 实机 |
|---|---|
| ![设计](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a9e9360c1c5d3c228e41db9c9d124f99358c0b37/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E8%A1%97%E6%99%AF%E5%85%AD%E5%BC%A0/%E5%9B%BE/%E7%81%AF%E6%B2%B3%E6%B8%AF%E7%99%BD%E5%A4%A9%E8%A1%97%E9%81%93_%E8%AE%BE%E8%AE%A1%E5%9B%BE.jpg) | ![实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/28cdd1cae209500705ed180dfa5508c831319689/docs/design/godot3d/streets/port/port.jpg) |

东坡三栋木屋的木纹随 17 厘米搭接板走，保留石脚，补窗台、窗帘、凸窗收口和 4270 的转角石，封住红砖楼侧檐的亮缝。两边实走 66.98 米，三轮后花色、玻璃反光和路面阴影仍跟设计图有差距。

[plank](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/28cdd1cae209500705ed180dfa5508c831319689/docs/design/godot3d/streets/port/plank.jpg) · [blue](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/28cdd1cae209500705ed180dfa5508c831319689/docs/design/godot3d/streets/port/blue.jpg) · [green](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/28cdd1cae209500705ed180dfa5508c831319689/docs/design/godot3d/streets/port/green.jpg) · [brickhouse](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/28cdd1cae209500705ed180dfa5508c831319689/docs/design/godot3d/streets/port/brickhouse.jpg) · [baywindow](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/28cdd1cae209500705ed180dfa5508c831319689/docs/design/godot3d/streets/port/baywindow.jpg) · [pave](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/28cdd1cae209500705ed180dfa5508c831319689/docs/design/godot3d/streets/port/pave.jpg) · [soffit](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/28cdd1cae209500705ed180dfa5508c831319689/docs/design/godot3d/streets/port/soffit.jpg)

---

### 第 3 件 · 2/9 小叶镇夜里路口 · `31c1bc45298b3936eb706df3577f5d29313b19f5` · #740 `a9e9360c`

| 设计 | Godot 实机 |
|---|---|
| ![设计](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a9e9360c1c5d3c228e41db9c9d124f99358c0b37/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E8%A1%97%E6%99%AF%E5%85%AD%E5%BC%A0/%E5%9B%BE/%E5%B0%8F%E5%8F%B6%E9%95%87%E5%A4%9C%E9%87%8C%E8%B7%AF%E5%8F%A3_%E8%AE%BE%E8%AE%A1%E5%9B%BE.jpg) | ![实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/31c1bc45298b3936eb706df3577f5d29313b19f5/docs/design/godot3d/streets/night/night.jpg) |

理发店侧墙的叶灯有了檐下阴影，重排花床、烟囱砖缝和对面窗框，清掉两组旧信号灯残影，两侧实走 65.41 米。三轮后夜空仍偏蓝，花床只留净宽够的 3.34 米，向路口延长会占人行道。

[bed](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/31c1bc45298b3936eb706df3577f5d29313b19f5/docs/design/godot3d/streets/night/bed.jpg) · [side](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/31c1bc45298b3936eb706df3577f5d29313b19f5/docs/design/godot3d/streets/night/side.jpg) · [opposite](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/31c1bc45298b3936eb706df3577f5d29313b19f5/docs/design/godot3d/streets/night/opposite.jpg) · [bedday](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/31c1bc45298b3936eb706df3577f5d29313b19f5/docs/design/godot3d/streets/night/bedday.jpg)

---

### 第 3 件 · 1/9 小叶镇白天弯道 · `5d99b8b3abdc3088f75b2c81c71a9792edca861c` · #740 `a9e9360c`

| 设计 | Godot 实机 |
|---|---|
| ![设计](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/a9e9360c1c5d3c228e41db9c9d124f99358c0b37/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E8%A1%97%E6%99%AF%E5%85%AD%E5%BC%A0/%E5%9B%BE/%E5%B0%8F%E5%8F%B6%E9%95%87%E7%99%BD%E5%A4%A9%E5%BC%AF%E9%81%93_%E8%AE%BE%E8%AE%A1%E5%9B%BE.jpg) | ![实机](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/5d99b8b3abdc3088f75b2c81c71a9792edca861c/docs/design/godot3d/streets/day/day.jpg) |

弯道三轮复拍，补齐餐厅菜箱、窗台和布帘，理发店圆牌与支撑离开棚面，修正三组旧信号灯的移除范围。14 点实走 41.97 米，527 步。比图仍有差距，路面阴影更方，车棚偏浅，公寓藤的形状和窗内明暗还不完全一样。第 1、2 件已交，南麦村的远处麦田范围仍等地图确认。

[front](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/5d99b8b3abdc3088f75b2c81c71a9792edca861c/docs/design/godot3d/streets/day/front.jpg) · [barber](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/5d99b8b3abdc3088f75b2c81c71a9792edca861c/docs/design/godot3d/streets/day/barber.jpg) · [display](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/5d99b8b3abdc3088f75b2c81c71a9792edca861c/docs/design/godot3d/streets/day/display.jpg) · [kerb](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/5d99b8b3abdc3088f75b2c81c71a9792edca861c/docs/design/godot3d/streets/day/kerb.jpg) · [timber](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/5d99b8b3abdc3088f75b2c81c71a9792edca861c/docs/design/godot3d/streets/day/timber.jpg) · [teafront](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/5d99b8b3abdc3088f75b2c81c71a9792edca861c/docs/design/godot3d/streets/day/teafront.jpg)

---

### 南麦村 11367 谷仓小铺 · 等用户看图 · `dde365ecd98458a54bdb5f9fffbb870ca711dbbd` · #740 `21128f89`

| #740 设计图 | Godot 实机 · 早上 9 点 |
|---|---|
| ![设计](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/21128f89998d34c4e0719fd343d3f56930b26a36/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E8%A1%97%E6%99%AF%E5%85%AD%E5%BC%A0/%E5%9B%BE/%E5%8D%97%E9%BA%A6%E6%9D%91%E8%B0%B7%E4%BB%93%E5%B0%8F%E9%93%BA_%E8%AE%BE%E8%AE%A1%E5%9B%BE.jpg) | ![实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/dde365ecd98458a54bdb5f9fffbb870ca711dbbd/docs/design/godot3d/nanmai-11367/barn.jpg) |

[上一次实拍](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bfc8ebed5b58ab689b7402f513b5030f61dbcfca/docs/design/godot3d/nanmai-11367/barn.jpg) · [草捆](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/dde365ecd98458a54bdb5f9fffbb870ca711dbbd/docs/design/godot3d/nanmai-11367/hay.jpg) · [菜架和谷袋](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/dde365ecd98458a54bdb5f9fffbb870ca711dbbd/docs/design/godot3d/nanmai-11367/seeds.jpg) · [屋面](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/dde365ecd98458a54bdb5f9fffbb870ca711dbbd/docs/design/godot3d/nanmai-11367/iron.jpg) · [背墙](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/dde365ecd98458a54bdb5f9fffbb870ca711dbbd/docs/design/godot3d/nanmai-11367/flank.jpg) · [门框](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/dde365ecd98458a54bdb5f9fffbb870ca711dbbd/docs/design/godot3d/nanmai-11367/entrybarn.jpg) · [人行道接口](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/dde365ecd98458a54bdb5f9fffbb870ca711dbbd/docs/design/godot3d/nanmai-11367/joinpath.jpg)

| 砖墙和墙角 | 卖货窗和布棚 |
|---|---|
| ![墙角](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/dde365ecd98458a54bdb5f9fffbb870ca711dbbd/docs/design/godot3d/nanmai-11367/closecorner.jpg) | ![卖货窗](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/dde365ecd98458a54bdb5f9fffbb870ca711dbbd/docs/design/godot3d/nanmai-11367/counter.jpg) |
| 墙脚的草 | 石板路的边 |
| ![墙脚](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/dde365ecd98458a54bdb5f9fffbb870ca711dbbd/docs/design/godot3d/nanmai-11367/grass.jpg) | ![小路](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/dde365ecd98458a54bdb5f9fffbb870ca711dbbd/docs/design/godot3d/nanmai-11367/apron.jpg) |

机位 (5729.3, 8869.6)，眼高 1.65 米，看向 (5716.8, 8862.8)，视角 62°。RTX 3090，2400 × 1500。眼高 1.7 米走过人行道和石板路 40.80 米，最大单步高差 4.2 毫米。背门另走 11.60 米，能开门进出。

| 部位 | 同角度核对 |
|---|---|
| 下半墙 | 对。24 × 8.5 厘米错缝砖、角石和 34 厘米石脚 |
| 山墙上半 | 有差。20 厘米竖板和浅窗边已对，檐下阴影方向不同 |
| 屋顶 | 对。折坡铁皮、42 厘米立缝、局部浅锈和檐沟 |
| 卖货窗 | 对。距正面 4.95 米，2.6 × 1.42 米，窗台高 0.86 米，两盏灯和四层罐子 |
| 布棚 | 有差。3.5 × 1.45 米，贴墙有支撑，阴影形状与图有差 |
| 矮墙 | 对。窗前留空，分块压顶和倒角 |
| 石板路 | 对。2 米宽，(5718.1, 8864.9) 至 (5727.1, 8860.8)，斜接人行道 |
| 门前 | 有差。三箱菜、三袋谷和三捆草数量对，草捆仍扎得比图齐 |
| 草 | 有差。短草、高草和白花已到墙脚，疏密和颜色仍有差 |
| 地面 | 有差。泥地弧边已过渡，泥路比图平整 |
| 远处 | 有差。大树保留。视线内核对到的麦田约 14 × 8 米，图中金色面积更大，待 Claude 确认边界 |

侧墙中窗按房屋数据，比画中小。保留原有远景，未改共用光照或其他地区，等用户看过后再处理全图砖瓦缝。

---

<details><summary>上轮对照 bfc8ebed5</summary>

### 南麦村 11367 谷仓小铺 · 等用户对图 · `bfc8ebed5b58ab689b7402f513b5030f61dbcfca` · #740 `1391b6a2`

| 设计 | Godot 游戏实拍 · 09:00 |
|---|---|
| ![设计](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/1391b6a2d7c3f264d4d3bc2eecc2b4053bb2967f/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E8%A1%97%E6%99%AF%E5%85%AD%E5%BC%A0/%E5%9B%BE/%E5%8D%97%E9%BA%A6%E6%9D%91%E8%B0%B7%E4%BB%93%E5%B0%8F%E9%93%BA_%E8%AE%BE%E8%AE%A1%E5%9B%BE.jpg) | ![重做](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bfc8ebed5b58ab689b7402f513b5030f61dbcfca/docs/design/godot3d/nanmai-11367/barn.jpg) |
| ![砖墙和墙角](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bfc8ebed5b58ab689b7402f513b5030f61dbcfca/docs/design/godot3d/nanmai-11367/closecorner.jpg) | ![卖货窗和布棚](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bfc8ebed5b58ab689b7402f513b5030f61dbcfca/docs/design/godot3d/nanmai-11367/counter.jpg) |
| ![墙脚的草](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bfc8ebed5b58ab689b7402f513b5030f61dbcfca/docs/design/godot3d/nanmai-11367/grass.jpg) | ![石板路的边](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bfc8ebed5b58ab689b7402f513b5030f61dbcfca/docs/design/godot3d/nanmai-11367/apron.jpg) |

[原机位旧版](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bfc8ebed5b58ab689b7402f513b5030f61dbcfca/docs/design/godot3d/nanmai-11367/before.jpg) · [铁皮屋面](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bfc8ebed5b58ab689b7402f513b5030f61dbcfca/docs/design/godot3d/nanmai-11367/iron.jpg) · [门](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bfc8ebed5b58ab689b7402f513b5030f61dbcfca/docs/design/godot3d/nanmai-11367/entrybarn.jpg) · [背面](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bfc8ebed5b58ab689b7402f513b5030f61dbcfca/docs/design/godot3d/nanmai-11367/flank.jpg) · [粮袋与菜架](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bfc8ebed5b58ab689b7402f513b5030f61dbcfca/docs/design/godot3d/nanmai-11367/seeds.jpg) · [草捆](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bfc8ebed5b58ab689b7402f513b5030f61dbcfca/docs/design/godot3d/nanmai-11367/hay.jpg) · [接人行道](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/bfc8ebed5b58ab689b7402f513b5030f61dbcfca/docs/design/godot3d/nanmai-11367/joinpath.jpg)

相机 (5729.3, 8869.6)，离地 1.65 米，朝 (5716.8, 8862.8)，视角 62°。实走眼高 1.7 米，沿街经过小路进出共 40.80 米，517 步，最大单步高差 4.1 毫米以内。RTX 3090 连续 48 帧未复现草地上的大白光，近景未见原图墙顶黑点。

| 部位 | 逐项对照 |
|---|---|
| 下半墙 | 尺寸对。24 × 8.5 厘米错缝黄砖、角石、34 厘米石脚。砖面比图平 |
| 上半墙 | 尺寸对。20 厘米竖板、压缝木、浅窗边。窗按房子数字，侧面中窗较小 |
| 屋顶 | 尺寸对。折坡铁皮、42 厘米立缝和少量锈，檐边较亮 |
| 卖货窗 | 尺寸对。W 面 4.95 米处，2.6 × 1.42 米、窗台 0.86 米、两盏灯。罐子偏齐 |
| 布棚 | 尺寸对。3.5 × 1.45 米，两色布和撑杆贴墙。遮阴和图有差 |
| 矮墙 | 已拆窗前挡墙，两侧分块压顶。石缝和阴影仍偏规则 |
| 石板路 | 宽 2 米，沿 (5718.1, 8864.9) 至 (5727.1, 8860.8)，末端顺人行道斜切，已走通 |
| 门前 | 三箱菜、三袋谷、三捆草，旧桶箱已去掉。草捆仍比图方正 |
| 草 | 近侧有短草、高草和白花，密度和色温仍有差，屋后仍能看见原有粗草 |
| 地面 | 已去掉门前鼓包和方格硬边，泥路边缘仍偏干净 |
| 远处 | 有差。古树保留，雾中偏白。同方向能核对到的麦田约 14 × 8 米，已按地块着色，不能还原图里一大片金黄。请 Claude 确认是否另有麦田边界，未改院子用途 |

三处恢复已经交在下方。仅试做 11367，等看过再开全图砖缝瓦缝。

</details>

---

### 弯道同机位复查 · 14 点 · 暂停待对图 · `8934eca64555b5376a4793a0b86144a164b276ea` · #740 `b83f0d72`

首行设计和实机，其余改前改后，白天沿两侧和五间店内外走了 101.57 米。还差门玻璃偏白、支架偏粗、车棚朝向和公寓比例，保留地图车辆，交通灯三处旧报错仍在。

| 设计 | 游戏实拍 |
|---|---|
| ![小叶镇白天弯道_设计图.jpg](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/b83f0d72feeacf115ddece6f9de5e58b36408f20/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E8%A1%97%E6%99%AF%E5%85%AD%E5%BC%A0/%E5%9B%BE/%E5%B0%8F%E5%8F%B6%E9%95%87%E7%99%BD%E5%A4%A9%E5%BC%AF%E9%81%93_%E8%AE%BE%E8%AE%A1%E5%9B%BE.jpg) | ![day](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/8934eca64555b5376a4793a0b86144a164b276ea/docs/design/godot3d/eight-leaf-afternoon/0-1.jpg) |
| ![day](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/8934eca64555b5376a4793a0b86144a164b276ea/docs/design/godot3d/eight-leaf-afternoon/1-0.jpg) | ![day](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/8934eca64555b5376a4793a0b86144a164b276ea/docs/design/godot3d/eight-leaf-afternoon/1-1.jpg) |
| ![timber](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/8934eca64555b5376a4793a0b86144a164b276ea/docs/design/godot3d/eight-leaf-afternoon/2-0.jpg) | ![timber](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/8934eca64555b5376a4793a0b86144a164b276ea/docs/design/godot3d/eight-leaf-afternoon/2-1.jpg) |
| ![shop](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/8934eca64555b5376a4793a0b86144a164b276ea/docs/design/godot3d/eight-leaf-afternoon/3-0.jpg) | ![shop](https://raw.githubusercontent.com/yiyousiow000814/little-leaf/8934eca64555b5376a4793a0b86144a164b276ea/docs/design/godot3d/eight-leaf-afternoon/3-1.jpg) |


---

[完整历史说明及旧对照图](https://github.com/yiyousiow000814/little-leaf/blob/448753e08c5d9e4bd4eaf3f5978f365297eed807/docs/design/godot3d/integration/765-history-adac70f.md)
