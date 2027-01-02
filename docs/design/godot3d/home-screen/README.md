# 全图逐栋初筛

基准是设计 #740 `b88a68fa5e66f60bc5d0f2899a89b23bead8483c` 和游戏 #765 `9d570fc3c708e2c3bc14c0ac7c1cb2965edcde25`。Godot 4.6.3，实拍用 RTX 3090 / Forward+。本次只增加复查工具、清单和证据。没有改房子、地形或车辆。所有行仍待最终验收。

## 先查哪里

1. [分区汇总](regions.csv)按 57 个地区及城外分别统计。[逐栋表](homes.csv)保留城外格号，按“地区、编号”排序。20,333 条设计记录去重后为 20,058 栋，含住宅、商店、棚、桥等。优先取所属地区，重叠的城外格不重复算。321 栋暂缓，其中 264 栋在待定地区，28 栋在站前街，29 栋属于待定车站。原始引擎分区可能一并载入这些对象，逐栋判读已排除。其余 19,737 栋都有地形和外壳筛查记录。
2. 先筛“复测=待查”。[连通世界复测](live.csv)的 `#0`、`#1` 是同栋的不同入口，`#land` 是城外测线号。对历史问题、批测失败、门位偏差及雪口驿，抽出 203 栋共 261 条线，在游戏世界加载后用行走逻辑向两侧各走 1.84 米。151 条未通过或待载入的测线又加载一次。最后 119 条双向直穿，142 条需检查转弯、台阶、门扇与挡物，涉及 127 栋。另有[贝壳岛](island.csv)75 个正编号房屋在岛场景用玩家身体双向走，73 个达到两侧各 1.9 米、每侧离地不超过 15 帧的筛查条件。地图 12143（游戏 12146）出门只走了 0.96 米，12159（12162）进门 1.85 米。两组合计 **129 栋需复查**。直线受阻仍可能绕行，走通也不能证明室内其他路线畅通。
3. [批测例外](routes.csv)列出失败、替代线、坐标偏移及不在地图清单的子编号。普通建筑以实际静态墙体、院落、街道、室内与家具碰撞分区测试，支持折线。纳入范围的 19,044 条门位测试中 78 条没有走通，分布在 71 栋。60 条线的中心与当前游戏门位相差超过 10 厘米，已优先用当前门位复测。原始批测和复测不能相加。17,242 栋至少有一处门位或岛上实走，另外 **2,495 栋没有实际门位测线**，含大量棚和敞开设施。1966、1972 的两组方向轴与散屋转换约定相反，未猜测方向。开放棚替代线不算门。
4. [外壳](shells.csv)按设计内点、分体中心与退进 42 厘米的轮廓向下找静态建筑三角面。样点高度相对于设计地板，不能当作实测屋脊高度。城外的资源包围盒、贝壳屋的替换记录单列。51 栋静态定位不确定，含 21 个棚盖和 16 座步桥。独立加载的模型会漏测，例如 2257 在近照中实际存在。不能据此判定缺楼。
5. 有 17,302 栋能直接对应通用室内包。逐间调用游戏布置逻辑，按家具缓存识别直接子网格，检查变换是否有效。228 栋未识别到这类家具，要排除专用手工场景、合批件、附属棚。未发现已识别件变换失效。家具摆放、可用性与穿模仍须看现场。室内包数不含独立贝壳屋布置。
6. 旧退距与台阶清单去重 4,141 栋中，本次排除 26 栋暂缓。其余 4,115 栋可按“旧清单”筛选。“旧直穿”取自[前次直穿](../folio174/crossing.csv)和[前次重试](../folio174/retry.csv)。当时 10 栋缺入口，其中旧城区 9 栋、枫林城 1 栋。本次仍未找到对应正式入口。历史直穿结果仅用于追踪，退距和台阶整改没有据此销号。

## 实拍和给 Claude 的区域问题

亲自看过雪口驿 39 栋及另 17 栋的多角度画面，共 213 帧。以下为问题取证，未作为同机位设计验收。多角取景有些被墙、树或相邻屋顶遮住。整图尚余 19,681 栋未逐栋看画面，已看的也未覆盖每间室内及背面。禁止用初筛数量替代美术验收。

- **麦丘村**。11059、11063、11066、11082 都是第一处能走、第二处双向直线测试未全过。[11082 后门](evidence/11082_1outside.jpg)门下缺落地过渡，树根悬墙。[11059](evidence/11059_1outside.jpg)与[11063](evidence/11063_1outside.jpg)后门高出院地，[11066](evidence/11066_1outside.jpg)有围墙遮挡，需沿院路走。优先检查后门标高、平台、树位。请 Claude 确认背院与后门的设计关系。
- **雪口驿**。[12025 门](evidence/12025door.jpg)与[向外看](evidence/12025back.jpg)确认 12025–12028 是下沉台阶，远拍被侧墙挡住。12020、[12044](evidence/12044door.jpg)、[2312](evidence/2312door.jpg)直穿未全过，需分别检查台阶、柱位和开门状态。2312 保留手工部分。12031 轮廓一处底地落差很大，[近照](evidence/12031ground.jpg)能看到坡和围栏，不能判作室内地板塌陷。[2162 车库](evidence/2162right.jpg)中央大片空地需结合停雪犁车用途判断。请 Claude 对照[12015 外墙](evidence/12015f.jpg)、[入户](evidence/12015i.jpg)与[院子](evidence/12015y.jpg)确认同排住宅的外梯支撑、院栏和重复玄关是否有更新设计。
- **学校与公共屋**。旧城区石板小学 2257 [外面](evidence/2257_0outside.jpg)存在，[入门](evidence/2257_0inside.jpg)可见空房，通用家具计数为零。请 Claude 核对学校功能分区和家具设计。雾泉乡 259 [室内](evidence/259_0inside.jpg)有柜架，外部机位被树挡，不与缺楼合并。枫林城 13694 有住户用途但未识别到普通家具，需查手工陈设来源。
- **沙漠绿洲**。内院会让中心点落空。[3542 俯视](evidence/3542_0above.jpg)和[室内](evidence/3542_0inside.jpg)已确认有楼，补测轮廓后剔除了这类误报。六户入门的墙裙、挂衣和拱门布局重复，请 Claude 确认是否有分户设计。另有 20 栋直穿待查。
- **湖尾村、南麦村**。湖尾村 2157–2160 等水上木屋、南麦村 13636 和 13639 有外壳线索，但未匹配通用室内包或门位。请先查独立场景和编号映射，再决定是否需补设计。

## 地面、步道、院子和停车

[地块表](surfaces.csv)记录 18,501 个庭院类多边形、7,699 个车道类多边形、612 个停车场和 3,135 个地图车辆停放点。索引是分区内分类序号，车序号对应 `street.json`。院子与车道是门边 8 米内就近匹配，不能证明产权。车辆只在原车姿附近量地，没有修改模型。1.2 × 0.7 米是取样半长和半宽，不代表每辆车的实际轮距。

- 逐栋表中的“基地”沿设计外轮廓向外 1.5 米后等距取 16 点。院、车道每圈 12 点，单列地块每圈 16 点。底地使用游戏高度图、地基修正及相应地形页。**不含**架空平台、专用铺装和挡墙，不能据此判定浮空、陷地或草穿模。图门偏差量平面距离，图上距步道只算明示为石板人行道或红砖步道的面。所有距离和高差单位米，坡度为百分比，空白为未测。
- [铺装表](paving.csv)另取游戏静态街道和院落三角面，剔除交通批次。门至步道、邻院、邻车道和停放点取底地与附近候选表面较高者，统计命中数。门至步道只连 18 米内最近步道，可能穿过花坛或围墙。采样坡度是相邻样点高差除以平距的最大值。3%、10%、2% 分别为院、车道、停车筛查线。未能命中完整铺面的记录不能作为成品坡度。静态层仍可能命中栏杆或路缘。
- 对能放下测线的步道，向内 40 厘米，沿边平行量 3 米，每 25 厘米量一次。只认街道路面，13 点全部命中的 7,332 条中，有 66 条累计反向起伏超过 5 厘米（旧城区 29、星川 14、小叶镇 13、雪山村庄 7、云端城市 3）。另 55 条取点不全。起伏为累计升降量减首尾净高差的绝对值后除以二，单向长坡不会因此报警。5 厘米和基地高差 15 厘米是本次排查用的阈值。测线可能覆盖同一段路，需复看路缘与台阶。

## 如何复测

在仓库根目录使用 Python 3、NumPy、Shapely 2、Godot 4.6.3。用空目录，先取到上面指定的设计提交。临时目录需容纳碰撞文件和照片。以下 PowerShell 命令中的 `godot` 指向控制台版执行程序。

```powershell
$w = Join-Path $env:TEMP ("home-screen-" + [guid]::NewGuid())
$env:CAFE_OUT = $w
$env:PYTHONUTF8 = "1"
$tool = "tools/country/home_screen.py"
python $tool extract $w b88a68fa5e66f60bc5d0f2899a89b23bead8483c
godot --headless --path game --script ../tools/country/door_centres.gd -- "$w/axes.json" --axes
$slugs = Get-ChildItem game/town/interior_data/*.bin | Where-Object { $_.BaseName -notin @("cape","outland","depots","shell","lantern","windgrass","sandpost","moss","coconut") } | ForEach-Object { $_.BaseName }
python tools/country/doorway_walk.py $w @slugs
godot --headless --path game --max-fps 0 --script ../tools/country/doorway_walk.gd -- $w @slugs
godot --headless --path game --max-fps 0 --script ../tools/country/home_rooms.gd
python tools/country/doorway_walk.py $w cape --design $w
python $tool rural $w
godot --headless --path game --max-fps 0 --script ../tools/country/doorway_walk.gd -- $w cape outland
godot --headless --path game --max-fps 0 --script ../tools/country/home_rooms.gd -- cape outland
godot --headless --path game --fixed-fps 60 --script ../tools/country/home_shell.gd
godot --headless --path game --script ../tools/country/check_road_fleet.gd
python $tool prepare $w
godot --headless --path game --script ../tools/country/home_ground.gd
python tools/country/home_shells.py $w
python tools/country/home_paving.py $w
python $tool queue $w
godot --headless --path game --max-fps 0 --script ../tools/country/entry_crossing.gd -- $w
godot --headless --path game --max-fps 0 --script ../tools/country/entry_crossing.gd -- $w --retry
python $tool views $w 雪口驿 snowgate
python $tool more $w
python $tool near $w
python $tool focus $w
foreach ($s in "snowgate","snow2","snow3","focus") {
    godot --path game --audio-driver Dummy --rendering-method forward_plus --resolution 800x500 --disable-vsync --script ../tools/country/home_photo.gd -- $s
}
python $tool report $w "$w/report"
```

复测时检查游戏输出和记录数，尤其是完整地图的异步加载。首轮鹿鸣原测试缺少灯光材质容器，已隔离照明控制器后重跑该地区 189 条入口。连通世界复测结束后无画面驱动报告 1 个 DummyMesh 资源未释放。现行贝壳岛使用 Pearl 场景，旧版 `home_probe.gd` 的三套旧平面报告 52 次失败，不适合作现行全岛门位结论，需另核室内通道。旧行车检查 `check_life.py` 缺少 `film.json`，没有计作通过。没有做全地图材质、闪烁、帧率或所有房间的人工验收。
