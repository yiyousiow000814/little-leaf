# 小叶镇公园路 · 早期装修样板

[回到房屋总览](../README.md) · [原设计](https://github.com/yiyousiow000814/little-leaf/tree/8b0eb1154b53e567aac9d661480b13ed8dfd19c2/docs/design/world/codex/共用/装修) · [机位](poses.json) · [过门检查](validation.txt)

这是按 #740 的 80a18e7b 做的早期样板。后续 8662baf8 指定站前街为第一段精修，按 8b0eb115 的新装修清单更新公园路原样板，未验收。本次范围是公园路 8 户的 35 间。每张图从同一扇门、同一个高度和角度看进去。图中家具仍在原地，按清单换了四把椅子。没有额外安排人物。

![公园路九个视角](After.jpg)

[同顺序改前总览](Before.jpg)

| 门牌编号和房间 | 看哪里 | 修改前 | 修改后 |
|---|---|---|---|
| 17583 二楼 | 草束、三盏错落的吊灯，门边的落地灯是原有家具 | [原图](Before/17583.jpg) | [原图](After/17583.jpg) |
| 17585 二楼 | 留种罐子、玉米与下墙的手刷边 | [原图](Before/17585.jpg) | [原图](After/17585.jpg) |
| 17588 二楼 | 灯串、花形灯罩、镜子和流苏格地毯 | [原图](Before/17588.jpg) | [原图](After/17588.jpg) |
| 17590 二楼 | 窄条纹、木框灯、圆编地毯 | [原图](Before/17590.jpg) | [原图](After/17590.jpg) |
| 17593 二楼 | 叶子图案、双色条纹地毯和书桌 | [原图](Before/17593.jpg) | [原图](After/17593.jpg) |
| 17604 二楼 | 衣架、窗边挂旗和椅子 | [原图](Before/17604.jpg) | [原图](After/17604.jpg) |
| 17607 二楼客厅 | 灯串、圆角电视和编毯 | [原图](Before/17607.jpg) | [原图](After/17607.jpg) |
| 456 一楼客厅 | 拼纸墙、茶几和纸灯 | [原图](Before/456-hall.jpg) | [原图](After/456-hall.jpg) |
| 456 二楼 | 窗帘下摆、瓷砖腰线和地上的包裹 | [原图](Before/456.jpg) | [原图](After/456.jpg) |

## 设计和检查

- 从同一版 GLB 读取 102 个共享模型和 384 件摆设，另有 4 件替换椅。使用每家的五色方案，绘制 8 种墙面图案、11 张地毯和 20 盏主灯。灯具亮点按清单，卧室等已有灯具的房间去掉对应旧吊灯。15 个未指定新灯的楼梯口沿用原来的光。小件在进屋前才加载。
- 先逐字节核对八户原有的室内模型，再替换装饰层。保留门、台阶、房间、场景坐标和原家具布局。只在原有隔墙和外墙上着色，沿用门窗开口。原来 17604、17607 二楼内墙厚度占进房间 35 厘米，17583 占进 22 厘米，衣帽架和纸箱会陷进墙。按房间给的内边界收回窗框、玻璃和内衬，保留沿街外轮廓，不需移动地图。
- 41 件落地物、替换椅及墙格采用提案里的碰撞盒。Godot 实测 41 个室内门中心都能容下宽 0.58 米、高 1.82 米的胶囊，与新增碰撞盒没有相交。这个检查不代表从每扇门到每件家具的全程寻路。
- 在世界场景逐户检查了九张图，灯具明暗、窗帘、窗洞和正对门的家具都可见。17607 灯串和 17588 灯泡为设计中的成组装饰，保留独立主灯。屏风遮挡角落、背墙和小桌面接触点未逐一近拍。仅验证 Windows Forward+，尚未覆盖其他图形驱动和连续移动的帧时间。

## 复拍

在仓库根目录使用 8b0eb115 资料目录，设置 GODOT、PYTHONPATH 和独立测试用户目录，将 CAFE_OUT 指向空目录。新旧两版分别使用同一份机位和拍摄脚本。改前为 fdea0b56，原图均为 1440×900。

```powershell
python tools/country/decor_bake.py $env:DESIGN
& $env:GODOT --headless --path game --script ../tools/country/decor_check.gd
Copy-Item docs/design/godot3d/homes/decor/poses.json $env:CAFE_OUT
& $env:GODOT --path game --resolution 1440x900 --disable-vsync --fixed-fps 30 --rendering-method forward_plus --script ../tools/country/decor_review.gd -- --hour=14 --quality=high
```
