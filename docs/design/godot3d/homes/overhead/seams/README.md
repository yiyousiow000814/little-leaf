# 高空直拍与跨区接缝

[返回全图和 57 处近景](../README.md) · [全岛原图](Islands.jpg) · [小叶镇](Leaf.jpg) · [森林小镇](Lake.jpg) · [沿河到海](Valley.jpg)

![海拔约 16 公里的游戏透视相机](Islands.jpg)

## 高空视野

在 Godot 4.6.3 的 world.tscn 使用游戏透视相机。每张各拍一帧，保留天气、日光和相机高度对应的雾。上图与下方四点钟组使用拍摄专用预加载，保留 9,151 个城镇分块、7,185 个林地分块、364 个地形细节分块与 5,263 个田地区块。建筑仍是远景模型。整岛同屏时每像素约 6 米。

| 范围 | 14 时，正常加载 | 14 时，保留远景 | 16 时，保留远景 |
|---|---|---|---|
| 群岛 16 km | [全图](Normal-Islands.jpg) | [全图](Full-Islands.jpg) | [全图](Islands.jpg) |
| 森林小镇 2.05 km | [林地缺块](Normal-Lake.jpg) | [林地与河口](Full-Lake.jpg) | [林地与河口](Lake.jpg) |
| 小叶镇 1.78 km | [城镇卸载](Normal-Leaf.jpg) | [楼群与街网](Full-Leaf.jpg) | [楼群与街网](Leaf.jpg) |

高度相对取景中心。以上三处为修改前的记录，普通飞行当时请求的城镇分块均为 0。[更新后同机位](../../station12/field/README.md)已恢复小叶镇和森林小镇的远景。没有把全图常驻加入游玩模式。这组对照不能当作实时性能测试。

[小叶镇河岸 540 米](Riverside.jpg) · [森林小镇出水口 450 米](Trees.jpg) · [傍晚常规加载，小叶镇 232 米](StationBridge.jpg) · [林中桥 238 米](ForestBridge.jpg) · [湖岸 242 米](LakeShore.jpg)

## 相同正交机位复查

| 地点和地图中心 X、Z | 旧图 | 复拍 | 确认项 |
|---|---|---|---|
| 森林小镇 3411、7773 | [之前](Forest-before.jpg) | [之后](Forest.jpg) | 草色和林冠过渡，湖面右角不再变暗 |
| 小叶镇 8757、7131 | [之前](River-before.jpg) | [之后](River.jpg) | 区域水面和全图河水不再重叠 |
| 北侧走廊 9150、6410 | [之前](Road-before.jpg) | [之后](Road.jpg) | 俯拍加载地形高差和轨道，检查地面遮挡 |
| 渡口村 10080、8650 | [上游](SouthRiver.jpg) | [近看](Ferry.jpg) | 村庄和城镇使用相同的河湖处理 |

河岸细查 · [森林北界](Bank-North.jpg) · [林道](Bank-ForestRoad.jpg) · [湖面](Bank-Lake.jpg) · [小叶镇北](Bank-Town.jpg) · [河弯](Bank-Bend.jpg) · [渡口](Bank-Ferry.jpg) · [旧城](Bank-Old.jpg)

地图维护无需移动河道、树根、道路或建筑。贝壳岛的铺装编号不再作为整图地表颜色。城外林带沿地形混入常绿树，保留原有树位和手工栽植。仍能看到部分道路材质突变、个别浅塘偏亮，未逐条验证所有道路。

## 复拍方法

使用上级目录的 Godot 命令。在新的输出目录分别加 `--flight` 和 `--flight --preload`，保留默认的游戏光照，不加 `--legacy-look`。下午四点组替换为 `--hour=16`，傍晚组使用 `--hour=17.2 --flight --low`。正交对照和河岸近景分别使用 `--legacy-look` 和 `--banks`。
