# 路灯落地与净空

[地图 #740 · e5067615](https://github.com/yiyousiow000814/little-leaf/blob/e5067615/docs/design/world/codex/共用/路灯/款式/说明.md) 给出了近、远两档原始 GLB。正式应用范围是小叶镇站前街 **55 盏**（50 旧、5 新）。另外 9 盏不在这条街的设计名单中，保持原款。星川深夜食堂街 25 盏（10 旧、15 新）只在预览参数开启时参加新款试装。

## 具体问题

| 位置 | 复核与处理 |
|---|---|
| 小叶镇 10362 | 旧位置 (8646.2, 7113.7)，灯叶背面与独立交通设施相交。高度 3.747–3.792 米处，铁框有 68 个边面命中，发光叶有 56 个。[复现明细](contacts_before.csv)按相交的边计数。沿路移至 (8645.31, 7113.385)，灯脚标高 57.5112 米，近远两档的命中都降到零。 |
| 星川 10 | 从车行位置退回人行道 (25401.1, 10584.0)，标高 11.0565 米。预览杆件下方与上方净空都通过。 |
| 星川 11283 | 位置 (25519.04, 10577.333)，实铺面标高 11.4533 米。两档灯体均不碰邻近物件。 |
| 星川 386、红岩村 2662 和 12963 | [三处追加修正](candidates.csv)按铺装断面复测，常规灯未触碰相邻立面。三处更新均包含在 54 处实装清单内。 |

## 测了什么

- [位置与朝向](targets.csv)对照原图和游戏选中的款式。坐标 x、z 对应地图两轴，y 为标高。沿用原尺寸，将模型 +Z 转到临街方向，不读取旧灯的缩放。灯心的光照半径不作为实心部件。
- [54 个更新位置与 80 个换款测试位](heights.csv)去重后共 130 处。用真实铺面三角形在灯轴处内插高度，与实装差值均小于 0.1 毫米。仅检查轴心，不能据此断言整圈灯脚贴平。站前街 9 个灯位在独立石板上另有底座接触，最深 12 毫米。
- 对换款街道，在游戏中完成旧灯裁除和商店实例化后，导出路灯周围实际街景网格。读取原 GLB 的灯脚、杆、灯框、发光芯和发光叶，双向检查边与三角面的交点。小叶镇和星川共 80 处，[近模](summary.csv)和[远模](far_summary.csv)的灯身、灯泡均无穿插。[近模接触](contacts.csv)和[远模接触](far_contacts.csv)只有底座和斜铺石板的相接处。[模型校验值](final.txt)供后续比对。
- 54 处变动中 10362 用上面的新款实测。其余 53 处按常规型号模板做[独立复核](changed.txt)，包括星川关掉新灯预览的状态。只在测试进程内隔离原先的活动灯具，防止把灯本身算作障碍物。[命中表](after.csv)未查到高于基座 3 厘米的常规灯模板碰擦。模板不能完整替代每一根旧灯。
- 本项不包含渲染、步行评测或帧率。几何检查不涵盖共面接缝、完全包裹且边不相交的几何体，以及动画路径。

## 复现

从仓库根目录运行。使用 Godot 4.6.3，Python 需要 NumPy、SciPy 和项目工具的依赖。本地 Git 需要保有 #740 的 e5067615。导出的临时网格不要入库。

```powershell
$d = 'docs/design/godot3d/homes/round28/clear'
$q = Join-Path ([IO.Path]::GetTempPath()) ('leaf-lights-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $q | Out-Null
Copy-Item -LiteralPath "$d/targets.csv","$d/probeids.json" -Destination $q
godot --headless --path game --script "$d/survey.gd" -- $q --lamp-star-preview
python "$d/audit.py" $q
godot --headless --path game --script "$d/changed.gd" -- $q
godot --headless --path game --script docs/design/godot3d/homes/round26/clear/lmesh.gd -- $q
python "$d/surface.py" $q
```
