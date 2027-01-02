# 小雪能见度试验

[flurry.gd](flurry.gd) 仅由外部检查场景加载。游戏没有启用动态降雪。测试用于观察灯光、信号灯和街景在飘雪遮挡下是否仍能看清，不代表游戏的雪天实现。

在项目根目录把文件绝对路径传给单独运行的检查进程。

```powershell
$env:FLURRY = (Resolve-Path 'docs/design/godot3d/homes/round29/flurry.gd').Path
```

待相机入树，执行以下片段。

```gdscript
var flurry = load(OS.get_environment("FLURRY")).new()
world.add_child(flurry)
flurry.setup(world.cam)
flurry.visible = true
```

设置 visible 为 false 后停止绘制与计时。重新显示从先前的粒子时刻继续。要复拍相同位置，使用相同镜头、相同可见时长和固定时间步。

- 一组 2,048 个面片，固定随机种子，着色器在世界空间模拟向下飘落与轻微侧风。镜头周围循环取样，临近边缘透明渐隐。近远处按距离改变边缘虚化，保留通常的深度测试。
- 不发光、不投影、不改变环境雾或太阳。粒子没有屋顶、地面和雨水物理，限户外镜头使用。近远虚化仅作用于雪片，没有开启相机的全屏景深。
- 无画面试加载验证了 2,048 实例初始化、开关暂停和相机移动。此项不计算帧率，也不判断雪景效果。
