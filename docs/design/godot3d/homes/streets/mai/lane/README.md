# 麦丘村东北，26 号巷 11091 至 11099 门前

[上坡](road-up.jpg) · [下坡](road-down.jpg) · [转角](turn.jpg) · [路缘近看](road-edge.jpg) · [傍晚](road-sunset.jpg) · [机位](poses.json)

依据 #740 的 `f26bba9460cd2b59f3e03df3bc123d21b6a07e30` 和游戏内现有路缘位置。范围约为地图 (7472.37, 8469.00) 到 (7566.06, 8421.90)，沿路长 108.8 米。靠起点 7 米和终点 4.8 米逐渐接回原来的表面。地图没有移动项。

- 4.2 米车道仍是浅沙色。中段有细砂、压实和轻微车辙，靠边有少量积灰。
- 两侧按路弧铺浅石板，每排宽约 38.6 厘米，板长约 68.6 厘米，错半块缝。路缘石独立分段。初拍发现弯道边缘出现一排短碎砖，改由现有路缘立面测出两边偏移，再校正铺砖。复拍查看了上列五个角度。
- 复用原来 4,653 个三角面，含车道 1,292、人行道 1,619、路缘及立面 1,742。砖缝凹凸由材质处理，没有叠第二层地面。最低地表画质保留走向和砖缝，关闭附加凹凸。中档增加石板色差和凹凸，高档再加大范围色调起伏。
- 验证脚本把新材质和原材质的面按原顺序合回。对比前三组源数据时，顶点位置、法线和顶点色逐字节相同。检查基准包含已有的院口修整。五张静帧不能证明移动全程无闪烁。

## 复查

仓库根目录执行以下命令。第一步仅在源数据或生成逻辑发生变化时需要，需要 NumPy、SciPy 和上述地图提交。截图请复制本目录的 poses.json 到独立临时目录，再让 CAFE_OUT 指向它。

```sh
python -B -X utf8 tools/country/lane26.py
godot --headless --path game --script "$PWD/docs/design/godot3d/homes/streets/mai/lane/verify.gd"
godot --path game --rendering-method forward_plus --resolution 1920x1080 --fixed-fps 60 --script "$PWD/tools/country/street_visit.gd" -- --quality=high
```
