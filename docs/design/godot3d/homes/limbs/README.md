# 古树两根大枝近景

按 [#740 6914b995](https://github.com/yiyousiow000814/little-leaf/tree/6914b995/docs/design/world/codex/精灵森林/古树/近看) 的 716 份原件。原模型全部逐文件比对。走法、门台和气根位置不变。

[装载](load/README.md) · [树冠](crown/README.md) · [拆旧和双向走桥](cut/README.md) · [门和路线问题](door/README.md) · [初装逐帧](perf/README.md) · [定位](cost/README.md) · [叶簇索引](cells/README.md) · [改后逐帧](measured/README.md)

## 需要设计复核

- 133 号门前机位整个被树皮遮住。139 号门槛附近有 5 个面穿过门板。160 号门前压脚，162 号门板清空但侧路挡视线。设计线 494 条中 23 条的中心与树枝可见面相交，其中 19 条经过眼高，另外三段门前接驳也有相交。请照[坐标和面号](door/README.md)处理穿越通道的大三角形，单移顶点不够。没有挪门、改路线或切原模型。
- 40 座木桥、23 条侧路实走 124/126，479 通往 1152 的梁仍卡双向。树皮断头、背面接色、远叶和苔色拉长保留原件。原树冠无单叶，按原画和叶团轮廓布置叶片。远海轮廓和仰视暗部仍硬。
- 初装时低档 5 号桥有 106,611 近景叶簇，实际满足距离的 227 簇。现在逐簇切换，总数不变。5 号桥白天 RTX 3090 高档 48.57 → 93.4 FPS，UHD 770 低档 5.60 → 10.3 FPS。两轮均有 CPU 作业重叠，且树冠贴合、夜色有调整，只作工况参考。低档仍很重，建议 B2a_8、B2c_5、B2c_4、B2a_7 的枝干与远景按更小的空间拆包。没有删减近景。进区首装时间见加载记录，镜头计时不含首装。

## 同一机位看三次

[复拍脚本](views.gd)。眼高 1.68 米。桥和支路用走法中线的零起算序号。门口按实际门轴，沿外法线退 2.85 米。

|位置|午后|黄昏|夜|
|---|---|---|---|
|bridge5|[day](views/bridge5-day.jpg)|[dusk](views/bridge5-dusk.jpg)|[night](views/bridge5-night.jpg)|
|bridge15|[day](views/bridge15-day.jpg)|[dusk](views/bridge15-dusk.jpg)|[night](views/bridge15-night.jpg)|
|bridge25|[day](views/bridge25-day.jpg)|[dusk](views/bridge25-dusk.jpg)|[night](views/bridge25-night.jpg)|
|bridge30|[day](views/bridge30-day.jpg)|[dusk](views/bridge30-dusk.jpg)|[night](views/bridge30-night.jpg)|
|way5|[day](views/way5-day.jpg)|[dusk](views/way5-dusk.jpg)|[night](views/way5-night.jpg)|
|way15|[day](views/way15-day.jpg)|[dusk](views/way15-dusk.jpg)|[night](views/way15-night.jpg)|
|133|[day](views/133-day.jpg)|[dusk](views/133-dusk.jpg)|[night](views/133-night.jpg)|
|139|[day](views/139-day.jpg)|[dusk](views/139-dusk.jpg)|[night](views/139-night.jpg)|
|160|[day](views/160-day.jpg)|[dusk](views/160-dusk.jpg)|[night](views/160-night.jpg)|
|162|[day](views/162-day.jpg)|[dusk](views/162-dusk.jpg)|[night](views/162-night.jpg)|

![木桥](views/bridge25-dusk.jpg)
![133](views/133-day.jpg)
![139](views/139-day.jpg)
