# Little Leaf · 世界正俯拍

[游戏相机高空直拍、普通加载对照、林地和水面复查](seams/README.md)

[返回检查记录](../craft/README.md) · [离线图册](index.html)（把本目录下载到同一文件夹后打开，图上的点可切到街区）

[全世界](World.jpg) · [大陆](Mainland.jpg) · [东北岛](Northeast.jpg) · [东岛](East.jpg) · [东南岛](Southeast.jpg) · [南部群岛](South.jpg) · [贝壳岛全景](Shell.jpg) · [西侧小岛](West.jpg) · [小叶镇远景](Station.jpg) · [星川远景](Star.jpg)

![大陆、南部群岛及东部三岛](World.jpg)

总览中每像素约 5 米。正北朝上。Godot 4.6.3，世界场景的离线远景拍摄加载了 3,212 个建筑分块、3,381 个街面分块、2,558 个城镇树木分块、7,185 个林地分块和 5,263 个田地区块。另有南角和城外建筑。远景采用简化屋顶，细小设施不会全部出现。贝壳岛全景从独立岛屿场景拍摄，表内近景从整图拍摄。没有把独立试做的古树挂屋加进整图。

运行 Godot 时用 `--path game --rendering-method forward_plus --script ../tools/country/atlas_review.gd -- --hour=14 --quality=high`，在末尾分别加 `--legacy-look`（远景，固定日光）、`--shell`（独立岛屿）和 `--streets`（近景）。CAFE_OUT 指向已创建的输出目录。远景 PNG 在仓库按原分辨率转存 JPEG。离线取景关闭远雾，曝光按层级设置。无后补建筑或文字。

## 57 处近景

各取一幅约 260 米宽的街区，坐标为取景中心。每处选外墙记录较密的地块，小叶镇、星川和麦丘村使用固定对照点。局部画面不能证明全区已完成。

| 地区 | 东向 X | 南向 Z |
|---|---:|---:|
| [鹿鸣原](near/antler.jpg) | 26272.97 | 9495.25 |
| [极光湾](near/aurora.jpg) | 9894.12 | 926.82 |
| [竹里村](near/bamboo.jpg) | 21857.0 | 14359.91 |
| [麦笛村](near/barley.jpg) | 26975.52 | 9246.83 |
| [热带岛屿](near/breeze.jpg) | 6685.85 | 15136.33 |
| [盐湾](near/brine.jpg) | 15650.42 | 8539.46 |
| [森林小镇](near/canopy.jpg) | 3614.91 | 7841.63 |
| [杉下村](near/cedar.jpg) | 26335.64 | 12574.17 |
| [樱花小镇](near/cherry.jpg) | 21537.9 | 12701.24 |
| [云端城市](near/cloud.jpg) | 14108.25 | 2973.32 |
| [海边小镇](near/coast.jpg) | 6752.3 | 11488.96 |
| [椰影岛](near/coconut.jpg) | 8418.77 | 15772.46 |
| [白鹤城](near/crane.jpg) | 25758.02 | 12126.67 |
| [松林牧场](near/dairy.jpg) | 12000.01 | 5027.64 |
| [东岔口](near/dongcha.jpg) | 10783.19 | 6878.51 |
| [渡口村](near/dukou.jpg) | 10145.38 | 8670.56 |
| [北角渔港](near/fishnet.jpg) | 5160.94 | 1249.55 |
| [灯河港](near/fogport.jpg) | 23835.94 | 13216.21 |
| [鹭湾村](near/heron.jpg) | 16673.22 | 10779.21 |
| [湖尾村](near/huwei.jpg) | 5855.56 | 5909.98 |
| [染井村](near/indigo.jpg) | 22178.37 | 12896.11 |
| [雪笠村](near/kasa.jpg) | 22043.4 | 6488.08 |
| [红岩村](near/kiln.jpg) | 15072.25 | 6943.73 |
| [南灯村](near/lantern.jpg) | 15905.67 | 12897.36 |
| [小叶镇](near/leaf.jpg) | 8960.0 | 7120.0 |
| [落羽村](near/luoyu.jpg) | 6496.54 | 7070.73 |
| [枫林城](near/maple.jpg) | 24864.57 | 7083.25 |
| [苔径口](near/moss.jpg) | 2204.37 | 6310.48 |
| [南麦村](near/nanmai.jpg) | 5725.4 | 8926.73 |
| [潮见村](near/nori.jpg) | 20528.99 | 13409.28 |
| [沙漠绿洲](near/oasis.jpg) | 13918.62 | 7660.64 |
| [旧城区](near/oldcity.jpg) | 10274.24 | 10269.66 |
| [青榄村](near/olive.jpg) | 15013.0 | 9697.09 |
| [雾泉乡](near/onsen.jpg) | 22938.85 | 7010.52 |
| [东望港](near/oyster.jpg) | 16474.88 | 5348.86 |
| [盐田村](near/pans.jpg) | 9120.75 | 10653.39 |
| [枫脚村](near/persimmon.jpg) | 25824.21 | 6556.6 |
| [东角村](near/plum.jpg) | 24289.96 | 14237.29 |
| [桥头村](near/qiaotou.jpg) | 7708.66 | 4895.96 |
| [雾松哨](near/resin.jpg) | 1891.2 | 2731.82 |
| [半山驿](near/ridge.jpg) | 4893.79 | 7515.76 |
| [风渡村](near/sail.jpg) | 21276.27 | 8096.37 |
| [风沙驿](near/sandpost.jpg) | 12317.94 | 6751.76 |
| [海门村](near/seagate.jpg) | 18522.33 | 7329.71 |
| [千层湾](near/sheaves.jpg) | 22946.19 | 14753.16 |
| [贝壳岛](near/shell.jpg) | 5768.21 | 15972.01 |
| [石滩](near/shingle.jpg) | 2012.87 | 8604.54 |
| [雪山村庄](near/snow.jpg) | 11423.27 | 3104.05 |
| [雪口驿](near/snowgate.jpg) | 6818.92 | 1311.16 |
| [星川](near/star.jpg) | 25450.0 | 10020.0 |
| [长滩村](near/strand.jpg) | 14174.87 | 10672.12 |
| [精灵森林](near/sylvan.jpg) | 3099.9 | 3801.58 |
| [茶坡](near/tea.jpg) | 11297.64 | 8358.33 |
| [长桥镇](near/viaduct.jpg) | 21215.81 | 7779.96 |
| [西湾村](near/westbay.jpg) | 3483.24 | 10480.46 |
| [麦丘村](near/wheat.jpg) | 7397.0 | 8589.0 |
| [风草村](near/windgrass.jpg) | 16923.04 | 7916.18 |
