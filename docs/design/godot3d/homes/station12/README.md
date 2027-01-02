# 小叶镇 · 站前街 12 栋 · 新装修与门面现状

[本段要求](https://github.com/yiyousiow000814/little-leaf/blob/8662baf81ad325774114d36aab3b8a5ca1dc6866/docs/design/world/codex/README.md) · [实拍机位](poses.json) · [回到总览](../README.md)

[本轮门面与铺地实拍](Street.md) · [二楼细节复查](inside-review/README.md) · [全图进度](../audit/README.md)

## 二楼入户

按 [8b0eb115 的新装修](https://github.com/yiyousiow000814/little-leaf/tree/8b0eb1154b53e567aac9d661480b13ed8dfd19c2/docs/design/world/codex/共用/装修) 更新 12 栋内指定的 64 间。合计 514 件物品、1 把替换椅、22 张地毯、35 盏灯。六栋二楼外挑的起点不同，窗框和内衬按实际进深调整。17448、17450、17451、17652、17653、17656 的地图位置均未动。单面图案只贴在指定墙，另外三面沿用各户的底色做法。

![二楼从门内向窗户看](Inside.jpg)

| 门牌 | 从门口看 | 走近看 |
|---|---|---|
| 17654 | [卧室](Inside/17654.jpg) | [玩具车和工作台](Inside/17654-detail.jpg) |
| 17449 | [客厅](Inside/17449.jpg) | [门边挂衣钩和鞋架](Inside/17449-detail.jpg) |
| 17652 | [客厅和厨房](Inside/17652.jpg) | [瓷砖炉和墙角](Inside/17652-detail.jpg) |

其余九户 [17655](Inside/17655.jpg) · [17653](Inside/17653.jpg) · [17651](Inside/17651.jpg) · [17657](Inside/17657.jpg) · [17656](Inside/17656.jpg) · [17448](Inside/17448.jpg) · [17450](Inside/17450.jpg) · [17451](Inside/17451.jpg) · [17452](Inside/17452.jpg)

[63 个室内门中心检查](../decor/validation.txt)未碰到新加的 58 个碰撞盒。没有逐件实走。挂衣服的袖子和瓷砖炉边缘还偏直，工作台上小物件的材质也需要近看再修。复拍时将[室内机位](rooms.json)或[近景机位](details.json)复制为输出目录的 poses.json，使用下方命令并加上 --hour=14。

## 改前门面

这是精修前的 12 个店门。咖啡馆 17369 保持原样。每张在入口向街外约 2.85 米，按门前地面加 1.6 米布置。对照门口可见方框和竖条重复，蓝色反光盖住橱窗内部，阴影里的木头和墙脚难以辨认。接下来按各店原始材料与设计处理，保留门位、台阶和陈列位置。本段仍在制作中，尚未提交整段验收。

![按北侧、南侧顺序排列的 12 个入口](overview.jpg)

北侧 [17655](Before/17655.jpg) · [17654](Before/17654.jpg) · [17653](Before/17653.jpg) · [17652](Before/17652.jpg) · [17651](Before/17651.jpg)

南侧 [17657](Before/17657.jpg) · [17656](Before/17656.jpg) · [17448](Before/17448.jpg) · [17449](Before/17449.jpg) · [17450](Before/17450.jpg) · [17451](Before/17451.jpg) · [17452](Before/17452.jpg)

复拍时把 poses.json 放入 CAFE_OUT 目录，运行 `godot --path game --resolution 1280x720 --rendering-method forward_plus --fixed-fps 30 --disable-vsync --script ../tools/country/decor_review.gd -- --quality=high`。
