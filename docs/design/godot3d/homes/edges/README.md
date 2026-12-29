# 给地图的高度反馈

另有[室内地板下的地表修整](../walk/soil.csv)，按 1 米网格独立记录，仅供核对，不要重复叠加。

游戏 #765 对齐 #740 的 35eb5e0b。地形使用 7aa07995 城外全图，高度图原文件 SHA-256 为 `58ce538a164c9114d56f9c86405faf8021ba9881c66ae57f40a2fd120ad87072`。本次只导出，没有改动 #740 或重复套用旧海岸数据。

## 建议先看

- [星川站铁 48 的轨顶线](../rails/iron48.csv)记录纵向原高和修正后高，平面线位不变。最大上调 3.646 米。[同区地表](iron48.csv)仅列地表变化，不能当轨顶。铁路直线、道岔的横向调平只涉及轨道模型，无须改地形。
- [房屋周边](doors.csv)取分区与南角登记坐标 6 米内有变化的原图采样点，排除旧城区范围，43,807 点。[绝对高差至少一米](check.csv)有 2,400 点，请先核对山坡和挡墙。例如 (11361, 2823) 从 303.46 到 284.91 米。按范围筛选可能包含邻近道路，也可能漏掉远端墙脚。
- [南角](cape.csv)在 (4050,11475) 至 (4440,11850) 内共 1,318 点。详见[92 处地板与门前原地面](../cape/levels.csv)和[铺地、物件冲突](../cape/forecourts.csv)。这里的原地面为南角修地基之前的游戏地形，与整图初始海拔有别。
- 请确认东望港 (16275,5679) 和极光湾 (9693,1101) 是否应保留海崖。当前靠海边界处，从 35.4 到 −16.17 米、49.78 到 0.03 米，是地表过渡差异最大的两处，不能自动当作海滩。

## 如何读取

[分块统计](pages.csv) · [全部差异，解压后是 CSV](offsets.csv.gz) · [分区交界](edges.csv)

地图向东为 mapX、向南为 mapY，坐标和高度单位均为米。原图列号 (mapX−3)/6、行号 (mapY−3)/6，均从 0 起。base_m 是原海拔，preview_m 是游戏地表，delta_m 为两者之差。对应 16 位值为 round((海拔 + 200) × 50)。列出的都是原图中心，未列出的点不做调整。游戏还保留 1 米细节，底图不能表现所有台阶、路肩和陡坎。

完整文件逐点核对过原图、坐标唯一性和高差算术，共 480,958 点，包含旧城区、路基、隧道出入口、局部海岸过渡和地基。**不要整表导入**。按范围复核，原图的值与 base_m 一致才考虑采用目标高程，保留新版已修改的点。各局部表是同一套数据的子集，不能重复相加。水面未改。

在仓库根目录执行以下命令重导出，完整表解压后 SHA-256 为 `01ea7c319cf13195d8468cdc2bdd5e5f139afd614a329f268ff3d8a5cca1865e`。

```powershell
python tools/country/transfer.py offsets.csv
python tools/country/transfer.py --summary pages.csv
python tools/country/transfer.py --thresholds doors.csv
python tools/country/transfer.py --thresholds --minimum 1 check.csv
python tools/country/transfer.py --bounds 4050 11475 4440 11850 cape.csv
```
