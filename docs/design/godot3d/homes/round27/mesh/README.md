# 挂墙灯与迁移后的灯罩

按 #740 `6559126a` 更新。分区复测覆盖 1,712 格。新表 2,703 处，实装 2,692 盏。旧表 3,965 处，实装 3,922 盏，其中 416 处城外灯由统一灯表绘制，见[道路旧层复核](../strip/README.md)。共 6,614 盏，其中 9 盏熄灭的旧灯保持原态。最后一轮复测已纳入 85 处移动和 21 处新增暂缓安装。

54 处暂缓安装（新 11、旧 43），包括长桥镇 2394、与隧道壁冲突的 13258 和 13357、与棚架冲突的 10016。13694 和 13933 原先在道路旧层也有灯杆，这两处会占用提示砖，已排除补装。

| 复测 | 结果 |
|---|---:|
| 立杆及足部碰撞，各 | 3,089 |
| 墙灯，含原有 8 处改挂 | 27 |
| 墙灯脚下新增的碰撞 | 0 |
| 仍由旧模型承载的发光表面 | 3,489 |
| 发光表面合计 | 6,605 |

## 墙灯检查

已按新版两张位置表逐一核对 [27 个挂点](survey.csv)。19 盏新灯换了编号，8 盏旧灯编号不变。三副定制托臂的尺寸及编号由工具按挂点实测值读取。重烘后核对模型，只有名称中的编号变化，安装尺寸和灯罩形状保留。

- 19 处新灯和 8 处旧灯改用原有灯头，去除立柱、底座和相应碰撞。常规支架保留墙面压板和固定钉，垂吊纸灯从上方挂住，金属罩由底托承重。
- 1697、1704 对应的檐下有台阶。第一版过长的托臂伸到台阶上方，挤占净高。改为固定在檐板上，两支弯臂各伸出 0.52 米。2675 采用 0.79 米回弯托臂，避免穿入屋檐。11265 调整了安装高度和横向位置。
- [27 处坐标与窗面](walls.csv) 按实际灯具和支架顶点沿墙面法线投影。灯具轮廓与所核查的窗玻璃、纸窗及玻璃门无重叠，最小间隙 18.4 毫米，位于 1685。门口一列为相邻门面基准海拔到灯具最低点的距离，空白表示该处没有正对的门锚点。
- [贴墙检查](contact.csv) 用详细场景的三角面复核，27 处固定座均与外墙或檐板接触，离安装面向外超过 52 毫米的部分没有发现边穿过场景三角面的情况。这个方法不判断平行共面接触。
- [无画面分区测试](headless.txt) 的最小高度 2.623 米按墙脚基准计算。台阶、斜路和灯外缘位置的净空以[实地复测](../clear/)为准，约 2.41 米。

## 旧灯校验

[移动后回投](glass.csv) 取自[迁移检查](../move/check.gd) 导出的实际交通网格，共 846 处。12699 原本不亮，保留原状态。其他 845 处在给发光层预留表面间隙前，顶点至原灯具几何的最大距离为 2.30 毫米。此项只覆盖交通模型包，其他灯笼迁移另查。这里没有评估有画面的闪烁、观感和帧率。

[本轮数据指纹](inputs.sha256) 对应新版 2,703 处新增点、1,152 条旧灯修订。墙面及迁移网格均重新从实际场景导出。按定稿位置表独立重烘的模型库与游戏内版本逐字节一致。

## 复查方法

在项目根目录、已配置 Python 建模依赖及 Godot 的环境运行。临时文件夹要能容纳详细网格采样。

```powershell
$report = "$PWD/docs/design/godot3d/homes/round27/mesh"
$qa = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid()))
Copy-Item -LiteralPath "$report/survey.csv" -Destination "$qa/walls.csv"
python tools/country/lamp_meshes.py
godot --headless --path game --script "$PWD/tools/country/lamp_meshes_check.gd"
python tools/country/lamp_wall_check.py
godot --headless --path game --script "$report/../clear/facades.gd" -- "$qa"
python "$report/check_contact.py" "$qa"
$env:LAMP_SAMPLE = "$qa/traffic.bin"
godot --headless --path game --script "$report/../move/check.gd"
python "$report/check_glass.py" "$env:LAMP_SAMPLE"
```
