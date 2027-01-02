# 麦丘村坡地与红瓦

依据为 #740 `b88a68fa5` 的麦丘村房子设计，实拍为 Godot 4.6.3 Forward+ 连通世界。修前为 #765 `00d0a6b64`。这次查的是两户交界和一批屋面，整户验收数不增加。

## 11084 和 11051

[四处问题的同机位对照](Terrace11084.jpg) · [水平正面和前后院](Level11084.jpg) · [上坡邻户待定处](Upper11051.jpg)

11084 的门面宽 12.4 m，一楼地板海拔 64.57 m。模型前窗下沿均高出地板 0.95 m，前檐外缘两端均高出地板 2.906 m。保留住宅、街道和人行道的原标高。六段临街院墙分别找平，墙脚埋入坡地。前院把草地遮罩延伸到围墙内侧，保留右侧硬地。后门外削低穿入压顶的地形采样点，挡墙分级后转向邻院，接住约 4.1 m 高差。

请 Claude 确认分级高度和用石。11051 后门通向原木平台，实测只到门外 0.5 m。上坡侧门外的草坡和过陡的墙仍需剖面，请标出通往街道的路径、台阶和护栏落点。当前不能算已从上户后门通到街道。11084 没有独立正面定稿图，同名参考图对应 11067。

## 屋顶

[设计参考与实机](ClayDesign.jpg) · [同角度瓦片近照](ClayDetail.jpg) · [西段](ClayWest.jpg) · [中段](ClayCentral.jpg) · [东段](ClayEast.jpg)

房子表的 72 户中，63 户使用这套材质。原有手工段 11091 至 11099 没有覆盖，其中 6 户共 47 片补瓦仍需核实。保留每栋的底色和 200 × 280 mm 瓦片、9 mm 瓦缝，调整了游戏中的红色和瓦片明暗。按两份房子表给 34 户表现 203 片补瓦，未标数量的 29 户只做旧瓦色差。补瓦的具体位置由程序按门牌固定选取。数量检查覆盖游戏载入后的屋面，图片每户取一个角度，不能代表每片屋面、房间或远景都已验收。

## 复查

在仓库根目录执行。视角文件每行依次记录相机位置、目标、视角和小时。第一项检查瓦片批次、编号和补瓦范围。第二项检查 9 户 18 个前后门往返和 3 条过街线。最后一项重拍屋面和坡地。

```powershell
godot --headless --path game --quit-after 2 --script ../tools/country/mai_roofs_check.gd
godot --headless --path game --max-fps 0 --script ../tools/country/mai_shop_walk.gd
$env:CAFE_OUT = Join-Path $env:TEMP "little-leaf-maiqiu"
New-Item -ItemType Directory -Force -Path $env:CAFE_OUT
Copy-Item docs/design/godot3d/maiqiu/terrace-clay.views $env:CAFE_OUT
godot --path game --audio-driver Dummy --rendering-method forward_plus --resolution 800x500 --disable-vsync --script ../tools/country/home_photo.gd -- terrace-clay
```
