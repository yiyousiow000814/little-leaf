# 野树、护城河与吊桥

[同角度对照](#同角度对照) · [38 区清单](survey.csv) · [复查机位](positions.json) · [白鹤城树根高度](bank.csv)

对照 #740 `9c64331f` 的地图与地图回答，复查前为 #765 `f61851d6`。仅为 Godot 3D 草稿。本次数据取代先前白鹤城和红岩村报告内的河面、吊桥暂定值。道路、房屋和其他分区的底图版本以各自报告为准。

## 913c9118 地面更新

原对照图片保留前一轮的同角度记录。当前清单已按 #740 `913c9118` 复核 38 区。重新烘焙的七村使用新资料整包校验。小叶镇、沙漠绿洲、海边小镇、旧城区、云端城市、枫林城、樱花小镇合计 2,120 棵人工栽植的树，保留原先相对地面的距离，随高程图一起升降。原位置离地超过 32 厘米的树保留原高度，避免把高台与花池内树木拉到地面。高台上的树仍需逐个核查。

复核命令为 `python tools/town/replant.py <map目录> --planted-base 404d0f0dbf34c2ac6d02aebf10559032c9c6b223 --report docs/design/godot3d/wilds/survey.csv`。重新接地时加 `--apply`。需要检出对应旧版 Git 对象以复核庭树原高。

## 野树

核对 38 区的 68,964 条记录，其中 35 区重新种植，千层湾、雪笠村、雾泉乡的树位和半径已经一致。热带岛屿 (6446.8, 15128.5) 的一条野树记录与原有人工椰子树同点，保留原树并共用。实际独立野树由 69,686 棵变为 68,963 棵。贝壳岛、红岩村、茶坡和精灵森林未参加此次换表。

- 非野树保留 30,988 行。鹿鸣原按新塔资料把两棵松从 (26333.3, 9231.6)、(26316.1, 9223.4) 移到 (26335.0, 9231.2)、(26315.0, 9221.2)。白鹤城沿岸 36 棵指定树跟随新地面调整树根高度，平面位置不动。
- 958 条记录超出一米网格。已更新的 35 区按外圈地形三角面接地，小叶镇、沙漠绿洲和麦丘一带的 143 棵使用东侧、南侧新增的一格六米可视边带。没有扩大行走范围。其余三地沿用原有边界处理。
- 树种沿用各地制作规则，例如森林小镇保持约四分之三高大针叶。旧村落的整包标识保留原值，另记 `wild_source`。清单中的校验值是 SHA-256，保留树行指独立于野树段的两组数组，野树源为各地的 `地图/野树.csv`。

## 白鹤城与红岩村

- 白鹤城依水位图和 13 道拦水石分区，外环 8 段，海拔 3.0–17.1 米，内环 5 段，海拔 15.9–20.8 米。逐段检查烘焙后的水面网格，确保各段水平。石坎阻隔高低面，未做流体模拟。南门仍保留合并桥面。两地 987 个入口检查未发现地形超出门槛 10 厘米。
- 红岩村吊桥按新桥线缩至约 67.2 米，两端 (15168.4, 6809.4) 和 (15169.4, 6742.2) 海拔 189.7 米，中点 188.5 米。保留公路桥和吊桥下方的谷地。已核对烘焙后的两端和中点。
- 需要地图配合：南侧接道从 (15166.1, 6820.0, 194.2) 到 (15168.4, 6809.4, 189.7) 的水平距离约 10.85 米，落差 4.5 米，坡度约 41.5%，道路表没有台阶记录，建议补台阶或增加引道长度。旧记录里的红岩村故障灯仍按分米匹配，位置采用新表 (15096.21, 7039.06)。

## 同角度对照

Godot 4.6.3 Forward+ 游戏场景，1152 × 720。每对照片共用相机坐标，点击单张可看大图。

| 地区 | 改前 | 改后 |
| --- | --- | --- |
| 森林小镇 · 林冠和城市边界 | [![森林小镇 before](before-canopy-grove.jpg)](before-canopy-grove.jpg) | [![森林小镇 after](after-canopy-grove.jpg)](after-canopy-grove.jpg) |
| 樱花小镇 · 田埂东侧 | [![樱花小镇 before](before-cherry-grove.jpg)](before-cherry-grove.jpg) | [![樱花小镇 after](after-cherry-grove.jpg)](after-cherry-grove.jpg) |
| 热带岛屿 · 村边椰林 | [![热带岛屿 before](before-breeze-grove.jpg)](before-breeze-grove.jpg) | [![热带岛屿 after](after-breeze-grove.jpg)](after-breeze-grove.jpg) |
| 苔径口 · 林下空地 | [![苔径口 before](before-moss-grove.jpg)](before-moss-grove.jpg) | [![苔径口 after](after-moss-grove.jpg)](after-moss-grove.jpg) |
| 雪山村庄 · 河谷坡面 | [![雪山村庄 before](before-snow-glade.jpg)](before-snow-glade.jpg) | [![雪山村庄 after](after-snow-glade.jpg)](after-snow-glade.jpg) |
| 湖尾村 · 田野入口 | [![湖尾村 before](before-huwei-glade.jpg)](before-huwei-glade.jpg) | [![湖尾村 after](after-huwei-glade.jpg)](after-huwei-glade.jpg) |
| 白鹤城 · 外环南段 | [![白鹤城 before](before-crane-outer.jpg)](before-crane-outer.jpg) | [![白鹤城 after](after-crane-outer.jpg)](after-crane-outer.jpg) |
| 白鹤城 · 两处拦水石 | [![白鹤城 before](before-crane-south.jpg)](before-crane-south.jpg) | [![白鹤城 after](after-crane-south.jpg)](after-crane-south.jpg) |
| 白鹤城 · 内环近岸 | [![白鹤城 before](before-crane-inner.jpg)](before-crane-inner.jpg) | [![白鹤城 after](after-crane-inner.jpg)](after-crane-inner.jpg) |
| 红岩村 · 吊桥侧面 | [![红岩村 before](before-kiln-side.jpg)](before-kiln-side.jpg) | [![红岩村 after](after-kiln-side.jpg)](after-kiln-side.jpg) |
| 红岩村 · 吊桥南坡 | [![红岩村 before](before-kiln-near.jpg)](before-kiln-near.jpg) | [![红岩村 after](after-kiln-near.jpg)](after-kiln-near.jpg) |

## 复核

从仓库根目录运行，`<codex>` 指向 #740 上述提交的 `docs/design/world/codex`。第一条只读检查，加 `--apply` 才写入。先完成各区地形烘焙，再重种。

```
python tools/town/replant.py <codex>
python tools/town/check_replant_water.py <codex>
```

相机数据依次是位置和朝向目标，三个分量为地图 x、海拔和地图 y。命令检查资源和几何，地面行走、碰撞和游戏性能没有在本轮验收。
