# 站前街与深夜食堂街换高低灯后的检查

依据 [#740 · b081c648 原模型和方向](https://github.com/yiyousiow000814/little-leaf/blob/b081c648/docs/design/world/codex/共用/路灯/款式/说明.md)。[80 个灯位](targets.csv)逐项比对地图的 style、face 和实装位置。站前街 54 盏高灯、1 盏低灯（10370）。星川深夜食堂街的 25 盏低灯只做预览。

- 小叶镇高灯实物最高 5.569 米，低灯 4.125 米。星川低灯最高 4.784 米。高度取近模顶点，[近远两套源文件校验值](final.txt)来自地图提交。
- [近模](summary.csv)和[远模](far_summary.csv)均未检出灯身或灯泡穿过附近建筑、交通设施或树枝。另列的 original_10362 为原坐标试算，不加入场景。
- [80 处实铺面](heights.csv)与灯脚轴心高度最大差 0.048 毫米。站前街 9 处底座与独立石板网格接触，最大深度 12 毫米，见[近处接触](contacts.csv)和[远处接触](far_contacts.csv)。轴心高度只用于核对落位，整块灯座周围还会有铺面横坡。
- **10362 保留当前位置。** 加高后，原图位置的灯叶也避开了交通设施，行人横断面净宽亦足够。但杆心距石板边缘只有 0.1197 米，灯脚半径 0.21 米，基座最外端可能越界约 9 厘米。游戏中 (8645.31, 7113.385) 的杆心离边缘 0.3133 米，预留半宽按 0.25 米计仍余 6.33 厘米。详见[断面对照](10362.csv)，采用[上次实测的路沿和净宽](../../round28/width/changes.csv)，两处坐标和铺面未动。

## 验证范围

使用游戏近景加载代码裁除对应旧杆之后，提取街道、商店、树木和周围设施。按 GLB 原尺寸、模型 +Z 朝向街面，把两档实体面与邻近三角面交叉求交。仅统计实体几何；通用树叶中由着色器展开的视角面片不参与，动态风摆、共面重叠和完全包围而不穿过边界的情况未覆盖。画面、帧数和夜景另行验证。

## 复测

从仓库根目录运行，保有地图提交 b081c648，使用 Godot 4.6.3、Python、NumPy、SciPy。临时目录容纳约 800 MB 面数据。

```powershell
$d = 'docs/design/godot3d/homes/round29/clear'
$q = Join-Path ([IO.Path]::GetTempPath()) ('lamps-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $q | Out-Null
Copy-Item -LiteralPath "$d/targets.csv" -Destination $q
godot --headless --path game --script "$d/survey.gd" -- $q --lamp-star-preview
python "$d/audit.py" $q
godot --headless --path game --script docs/design/godot3d/homes/round26/clear/lmesh.gd -- $q
python "$d/surface.py" $q
```
