# 桥头村 21 号巷，11735–11744 门前

[路边改前](road-edge-before.jpg) · [同机位改后](road-edge.jpg) · [街头](road-up.jpg) · [街尾](road-down.jpg) · [傍晚](road-sunset.jpg) · [转角俯看](cross.jpg)

## 施工范围

#740 `f26bba9460cd2b59f3e03df3bc123d21b6a07e30` 的桥头村说明、地图和共用材料表。沿 21 号巷的第 23–147 米，约从 (7686.52, 4960.27) 到 (7635.66, 4856.16)，共 124 米。前 6 米、后 7 米接回原路面。约在 (7684.46, 4909.82) 接 22 号巷，两条巷子原来同为砂石。只沿 21 号巷铺设，转角顺着两侧现成路缘收住，支路继续用原来的铺面。

- 桥头村本地石是灰黄色的，行人一侧用五排大小略有不同的错缝石板，平均约 80 × 39 厘米。靠边的两排看得见倒钝的石角和缝口。近看约 2 厘米圆边、1 厘米深度通过光照法线表现。
- 车道保留 4.2 米宽，选用偏灰黄的干碎石，颗粒按 3 米一铺。两道落轮处稍细，靠路缘稍粗。在同材质岔口淡出轮迹，避免横着画过出口。按村说明不添加路中草。
- 保留每处停车口原来的降缘、路面坡度及车位。没有移动项，门前台阶和院墙另行复核。

## 检查

[四台视点](poses.json) 在实际行走面上打射线复测，人眼离地 1.69995–1.70004 米。Godot 4.6.3、Forward+、1920 × 1080 高档实拍。首个视点初次加载有些远屋还未上色，预热后回到同处复拍。[含预热和转角的拍摄顺序](capture.json)。这些静帧核对路缘与铺装，不代表整屋、行车或运动闪烁验收。

首次街道包按源文件定位，漏计游戏读入时对入口的裁切。已改用 `reveals.bin` 处理后的编号。将新旧材质按原顺序合回，路面 1,487 面、石板 1,759 面、路缘和侧面 1,969 面，共 5,215 面，坐标、法线、顶点色逐字节一致。重新生成的 lane21.bin 与提交版本一致。回归麦丘 4,653 面和落羽 5,222 面均通过。沿用已有砂石纹理，无新增纹理贴图。

## 复测

仓库根目录执行。重建用 NumPy、SciPy 及上列地图提交。实拍将 capture.json 复制为独立临时目录中的 poses.json，并将 CAFE_OUT 指向该目录。

```sh
python -B -X utf8 tools/country/lane21.py
godot --headless --path game --script "$PWD/docs/design/godot3d/homes/streets/qiaotou/lane/verify.gd"
godot --path game --rendering-method forward_plus --resolution 1920x1080 --fixed-fps 60 --script "$PWD/tools/country/street_visit.gd" -- --quality=high
```
