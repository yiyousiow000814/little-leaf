# Little Leaf · Windows 原生 3D 原型

这是独立的 UE 5.9 C++ 工程。游戏读取自身 Content 目录的模型，不依赖 Godot、HTML、旧存档或 Blender。原工程保持独立。

## 首次运行

安装 Epic 的 Windows UE 5.9 和 Visual Studio C++ 工具链后，在本目录启动 Play.cmd。第一次启动会编译编辑器模块，并通过 Unreal Python 生成本地材质 M_Cafe、M_Daybook 和 M_LeafFX。使用 Entry 地图，进入游戏后在运行时构建场景。打开编辑器后按 Play 才会出现咖啡店。

    .\Tools\Launch.ps1 -CheckOnly
    .\Tools\Launch.ps1
    .\Tools\Launch.ps1 -Editor
    .\Tools\Launch.ps1 -Capture

可用 -EngineRoot 指定其他 UE_5.9 安装根目录。Capture 自动开店，约第 8 秒请求截图，第 12 秒结束。检查 Saved/Logs 和 Saved/Screenshots 下新生成的文件。本次在 Windows 上用 UE 5.9 的游戏模式验证，未打包。

空格切换营业，关门时先完成当前单。P 暂停模拟，Q 和 E 旋转，WASD 平移，滚轮缩放，Home 复位。靠镜头的墙在反向查看时隐藏。

## 设计依据与当前边界

- 参考本地 Godot 仓库 origin/main 提交 c1c795f94a2818ae8140ed72dca890415a4d9545 中的 cafe_footprint.gd、cafe_starter_preset.gd、cafe_model.gd 和 cafe_checkout.gd。沿用公开开局的一张方桌、椅子、炉灶、饮品机、水槽和 Daybook。每格暂定 100 cm，12×9 是室内净尺寸。西墙门洞在第六格。外墙本体厚 26 cm，装饰条略凸出。
- Cafe.h 实现单桌循环与八方向寻路，禁止斜穿障碍和借道专属工位。演示一名顾客、服务员、厨师、收银员和洗碗工。初始 1200 金币。单桌演示采用原版开局订单的 200 金币和四名员工合计每分钟 50 金币的薪资。尚未实现完整的多菜品计价和欠薪机制。收银员使用 Daybook 背后的专属工位。未接入完整多人调度、装修、街区交通、剧情、正式角色骨骼、音效或存档。
- Pose.h 根据固定步长模拟生成姿势。角色使用原 Godot 版本的动物网格、衣服、挎包、厨师帽和眨眼形态。桌椅、锅和炉灶来自原版 Blender 文件。餐罩用原网格和釉色表，金色叶纹用曲面重建。房间、植被、水槽、饮品机和餐点仍是重建版本。Daybook 用原始四向图和定位数据重建。Tools/Meshes.py 和 Tools/Cast.py 依次输出环境与完整 Cafe.llm，格式为小端字节序的分组网格，包含厘米坐标、法线、sRGB 顶点色及三角形索引。Unreal 端通过 ProceduralMeshComponent 在开局创建网格，此后更新动态部件变换及特效网格。
- Saved/Review 下的 LittleLeaf-UE5 系列来自 UE 游戏内捕获，其他早期影片和时间线为 Blender 预览。LittleLeaf-Review.blend 直接从导出的分组网格和 C++ 姿势回读，每秒 20 个采样，时间线长 147.4 秒。按 Shift+左方向键回到第一帧，再按空格播放。上述游戏键位仅适用于 UE。

## 复查与重建

在项目根目录运行。Test.cmd 依赖 VS 的 vswhere 与 MSVC。预览脚本使用 Blender 4.5 和 Python 3，重建角色需安装 numpy 和 Pillow。已有 Cafe.llm 时只做独立验证可以省略 Meshes.py 和 Cast.py。仅重建预览时不需要安装 UE。

    python Tools/Motion.py
    .\Tools\Test.cmd
    blender -b --factory-startup --python-exit-code 1 -P Tools/Meshes.py
    python Tools/Cast.py
    python Tests/Geometry.py
    blender -b --factory-startup --python-exit-code 1 -P Tools/Replay.py

    blender -b Saved/Review/LittleLeaf-Review.blend --python-exit-code 1 -P Tests/Timeline.py
    blender -b Saved/Review/LittleLeaf-Review.blend --python-exit-code 1 -P Tools/Film.py -- --sample
    blender -b Saved/Review/LittleLeaf-Review.blend --python-exit-code 1 -P Tools/Film.py

独立检查覆盖 99 个公共可走格的所有起终点组合、15 个营业阶段关店、450 秒连续营业、114 组网格和 2,745 个时刻的姿势。检查不代表逐帧无穿模或达到目标帧率。UHD 770 的性能需另行实测。

Art/Sources.json 记录原件的来源和校验值。相对路径从原 Godot 仓库根目录算起。Glaze.txt 按盘子、餐盖、握钮的顺序提取 51 个色值。cloche.png 保留作对照。UE 启动脚本还会导入原版钱包、木横栏和店牌，Blender 回放不含 UE 界面。

姿势由 C++ 计算。眨眼切换原始表情形态，肢体使用分组关节和托盘时的长度补偿，未完整导入原版骨骼动画。托盘检查计算手部顶点到盘沿圆周的最短距离，仅覆盖持盘及离开台面的样本，不能判定整只手和其他几何体是否相交。当前测试版 Cafe.llm 的 SHA-256 为 8f6f7be9420812113b24623b838f20c9c871c3d918d9ae3e5b6d35e559c18ec9。

## 营业回放 V3

- Tools/Motion.py 从 fox-walk.json 读取 24 帧步态，从 chair.json 读取侧身入座和起身各 17 个关键姿势，从 cook.json 取厨师的部分动作通道。Clips.h 是生成文件。四个角色暂时共享重定向步态。
- 服务员写单、取餐、端盘和挥手收杯的动作使用两段手臂求解。厨师等锅盖合拢才出餐，托盘落稳后退。顾客先按铃再付款。洗碗阶段有水流、海绵、泡沫和逐渐消失的污迹。V3 预览录制时仍为自动结账，饮品机只展示外观。Tools/Props.py 负责新增物品。
- Tools/Film.py 输出无声的 LittleLeaf-Service-v3.mp4，镜头切换只用于预览。Tools/Compare.py 需要 Saved/Review/V2 和 Saved/Review 下的两份 LittleLeaf-Review.blend，以相同机位分别渲染两版相应阶段。Compare-*.png 左侧是上一版迁移原型，右侧是 V3。
- Tests/Geometry.py 检查锅盖、落盘与退步顺序，按铃和付款先后，两次字迹落笔，杯子消失前的遮盖时段、撤盘和洗盘顺序。时间检查无法验证每个角度的视觉遮挡。Blender 和 Unreal 的材质光照仍需实机核对。

## Daybook 校正

Godot 的 daybook.frames 保存了四面图与定位点，未找到原始三维柜体。Tools/Daybook.py 依这份素材在 Blender 重建。Tools/Meshes.py 随环境导出，使用 book、bell、page 三组。新回放已替换柜体，旧视频 LittleLeaf-Service-v3.mp4 仍展示上一版。保存的上一版模型和时间线在 Saved/Review/V3 下。

完成复查与重建步骤后，可生成最新四向图与单独的结账视频。若有 V3 目录，可选渲染旧版作为基线。

    blender -b Saved/Review/V3/LittleLeaf-Review.blend --python-exit-code 1 -P Tools/DaybookReview.py -- --old
    blender -b Saved/Review/LittleLeaf-Review.blend --python-exit-code 1 -P Tools/DaybookReview.py
    python Tests/Daybook.py
    blender -b Saved/Review/LittleLeaf-Review.blend --python-exit-code 1 -P Tools/DaybookReview.py -- --movie

Daybook-Native.png 采用和 Godot 原图 DaybookOrig0.png 相同的四向尺寸。Daybook-After.png 是两倍采样的独立三维渲染。Daybook-V4.png 保存上轮输出。Tools/DaybookLight.py 让 Blender 与 Unreal 的材质生成程序使用相同的光照计算，柜台随镜头转向保持左侧柔光。模型没有使用原图贴片。

轮廓检查固定每格 312×288、30 度俯角和原始落点，计算透明度超过一半的区域交并比。有 V4 时另算两版与 Godot 的 RGB 平均绝对误差，将两倍渲染按 2×2 像素均值采样，取三者共同可见的相同位置，按 0 到 255 的颜色值计算。不对图像单独配准或调色。按铃检查核对四个投影锚点和下压时的手心位置。轮廓对比只针对 Blender 四向图，不能推断 UE 画面与原版完全相同。

## UE 5.9 营业与收银回放

深色制服兔子在 Daybook 后方接待顾客。按铃后顾客递钱，收银员左手接袋。顾客离开后继续播放翻页、右手执笔和两段金字落入书页的动作。以付款开始后的第 40 个模拟帧为账簿时间零点，每秒 60 帧，钱袋在第 34 至 57 帧飞行，两行字在第 386 和 400 帧分别落下。金币仍按原型每单结算一次。

    .\Tools\Launch.ps1 -Checkout
    .\Tools\EncodeReview.ps1 -Take Checkout
    .\Tools\Launch.ps1 -Service
    .\Tools\EncodeReview.ps1 -Take Service
    .\Tools\Launch.ps1 -Details
    .\Tools\EncodeReview.ps1 -Take Details

三种捕获均使用 UE 的游戏模式和正常营业循环。特写从第 113.33 秒开始，连续录制 312 帧。完整营业从开店开始录制 4,422 帧。镜头为复查自动跟拍，每输出一帧执行两次固定步长更新。编码需要 FFmpeg，可通过 -FFmpeg 指定路径。视频按 30 帧每秒播放，无音轨。录制使用 150% 渲染比例，不能用于评价实时性能。原始 PNG 暂存于 Saved/Screenshots/WindowsEditor，可按需重新生成。

Tools/Palette.py 使用无渲染的导入命令生成材质，游戏首次启动时才编译最终图。若调整材质生成脚本，需要移走对应的旧 uasset 再运行。Tests/Geometry.py 检查收银位置、手掌与钱袋的衔接、翻页、握笔和两次入账。角色仍用分组网格，尚未完整迁移原始骨骼和多人排队逻辑。

## Godot 营业对照

原版基准为 daf8c6547eadbce6dcf3a92dfb517d24cc9a76ae。此版本与首次录制的 c1c795f94a2818ae8140ed72dca890415a4d9545 共享 game 目录的 Git 树 9011912ee800e85dff26567e6c9bb10359fe5d0c。将该提交的 Godot 项目解到 Saved/FxReference/game，确保 project.godot 和 assets/furniture/stove_b.frames 位于其根目录。仅在独立副本中导入。使用 Godot 4.6.3 控制台程序。下列命令中的 $Godot 是该程序的完整路径。

    .\Tools\Reference.ps1 -Godot $Godot -Rebuild
    .\Tools\Reference.ps1 -Godot $Godot -Record
    python Tests/FxParity.py
    python Tools/CompareService.py
    .\Tools\Reference.ps1 -Godot $Godot -Record -Details
    python Tools/CompareService.py --fx

复查前先运行 Tools/Test.cmd 和 UE 的 Service 录制及编码。Reference.ps1 使用隔离的用户目录，禁用存档写入和音乐，固定随机种子、镜头、单名顾客和 30 Hz 更新。两边保留洗完盘子后相同的 42 帧。完整对比 Walk-Service-Compare.mp4 从开店并排播放，无定格、变速或事件偏移。Walk-Service-Events.mp4 提供同一时段、同一位置的放大裁剪。UE5-Walk-Service.mp4 为独立原始视角。

    python Tests/ServiceParity.py

此项核对 Godot 的 Saved/FxReference/one/service.csv 与 C++ 实际生成的 Saved/Review/UE-clock.csv。检查 23 个营业事件、4,117 帧长度和四个移动角色各自的逻辑位置（顾客释放后的零坐标不计入）。阈值为 0.041 格，结果写入 Walk-error.json 和 Walk-events.csv。该检查不覆盖关节角度、脚底滑动、灯光和街道。原型使用固定场景和单客调度，尚未迁移完整多顾客业务。录制时开启预设中的六件模拟家具，默认游玩仍为公开布局。

如用多进程录制，指定各段的 -LeafFirst 与 -LeafLast（闭区间）。每段从同一开局推进到首帧。编码传入 -SegmentStarts 1030,2060,3090 和 -Since 起始时间，逐段检查文件时间，并核对完整解码帧数。

FX-Compare.mp4 使用各自引擎录制的特写，原版保持固定朝向，UE 镜头绕到可看见操作的位置。部分角度会有角色遮挡。按动作对齐剪辑，保留片段内的速度。先用 Launch.ps1 -Details 与 EncodeReview.ps1 -Take Details 录制 UE 特写。

ExportLeafFX.gd 从 asset_stove.gd 的正式资源绑定中取出 43 帧蓝火、四向各 26 帧排汽与 24 帧收火。复合图中仅提取浅色蒸汽与蓝火，锅体和锅盖仍由三维模型绘制。余汽分前后两层各七帧。小托盘沿用 cast_rig.gd 三层圆盘的半径、厚度和色值。放杯时托盘留在手里，空盘随 live_cast.gd 的七颗亮光收起。饮品机使用 16 帧升杯、119 帧注水和原版空杯与满杯。杯子、收杯、账簿图集和洗碗参数在世界空间按深度绘制。上菜亮光按 live_cast.gd 的四组线段计算。已停用的测试标记只保留在 Blender 预览和测试数据内，UE 不再实例化它们。LeafFX.bin SHA-256 为 589065026159288e01c776a04356397e6a2f371baf8b1da6d04d828432e9edd8。

顾客与员工分别以 1.5 和 1.8 格每秒移动，步态按行走距离采样。UE 演示已包含员工上岗、取饮品、出门和洗碗时服务员返回。当前实现开局单桌的服务顺序，含与结账并行的清扫及送洗后的擦桌。尚未迁移随机多桌清洁调度。保留现有原型的餐具和人物比例，按原版桌面投影放置杯子与收杯图集，书写笔向实际手掌对齐。UE 使用三维遮挡、灯光、透明混合和重定向动作，仍需比较脚步、亮度和遮挡差异。


执行 python Tools/WalkReview.py 可根据同一条 Godot 角色路径生成双侧同帧跟拍特写 Walk-Focus.mp4。


### 人物近景复查

    python Tests/Expressions.py
    .\Tools\Launch.ps1 -Cast
    .\Tools\EncodeReview.ps1 -Take Cast

输出 LittleLeaf-UE5-Cast.mp4，30 Hz，840 帧。五段使用营业模拟中的时刻，隐藏 HUD，切换镜头。完整营业仍用 -Service。角色模型与 Expressions.bin 必须在同一次 Tools/Cast.py 导出中生成，耳朵、眨眼和狐尾依赖原网格顶点顺序。角色的视线与小动作使用 UE 侧确定性时序，不能用营业事件对齐推断表情逐帧一致。

白色四段环随员工脚下位置移动，外半径 0.5 格、内半径 0.41 格，游戏时间每 12 秒转一圈。顾客无环，厨师帽地贴留在炉灶工位。检查时看上岗、取餐和空工位。点单气泡仅在服务员到位后的点单阶段出现。

## 取餐、饮水与洗碗复查

    .\Tools\Test.cmd
    python Tests/Geometry.py
    python Tests/FxParity.py
    python Tests/ServiceParity.py
    .\Tools\Launch.ps1 -Kitchen
    .\Tools\EncodeReview.ps1 -Take Kitchen
    python Tools/CompareKitchen.py --hands
    .\Tools\EncodeReview.ps1 -Take Kitchen -OutputName Kitchen-Wells
    python Tools/WellDetails.py

Kitchen 使用游戏的营业模拟，取第 1808–1939、2012–2349、3235–4084 帧，共 1320 帧，30 Hz。多机位特写不显示 HUD。Kitchen-Hands.mp4 为接触动作的半速裁剪。Godot 原版和 UE 的同机位对比需要先按上文生成 Godot-Service.mp4 和当前版本的 -Service 普通视角截图，再运行 python Tools/CompareKitchen.py。两侧使用相同帧号，输出 Kitchen-Compare.mp4。

动作来自 Art/Original 的 service.json，由 Tools/Motion.py 提取。手腕按 UE 角色比例和实际器具位置重新定位。Tests/Geometry.py 从 Motion.csv 检查托盘、按键、海绵与抓握位置，并按盘沿高度附近的衣服顶点和龙头下沿估算净空。采样间隔 50 毫秒，不能代替任意视角的连续碰撞检测。

Wells-Slow.mp4 单独放大圆形升杯口和水槽。水杯沿用原版已遮挡杯底的 Lift 帧，机台和升降托座使用三维网格。水槽测试通过垂直射线检查柜体未填平槽口，再检查落碟高度和手臂顶点与圆角内壁的间距。回归用同一顾客、同一厨房摆放。

### 白水机与水杯对照

在项目根目录运行。需先构建 LittleLeafEditor，并准备好 Saved/Review/Godot-FX.mp4。两次 UE 截取共用营业时钟和人物，第二次只换镜头。Water-Compare.mp4 将两边第 2012 至 2171 帧并列，UE5-Water-Kitchen.mp4 延续到送水后第 2349 帧。

    $editor="$HOME\Epic\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
    $take=@("$PWD\LittleLeaf.uproject","-game","-LeafKitchen","-LeafFirst=132","-ExecCmds=r.ScreenPercentage 150","-RenderOffscreen","-unattended","-nosound","-nop4","-nosplash","-ResX=1280","-ResY=800","-stdout")
    & $editor @take -LeafLast=469
    & $editor @take -LeafLast=291 -LeafWaterMatch
    python Tools/CompareWater.py

机身和升降托座由 Tools/Meshes.py 构建。水杯保留 Godot 烘焙的升杯和注水图帧，由 LeafEffects.cpp 按杯沿和杯底半径随镜头投影。杯壁没有独立的折射材质。
