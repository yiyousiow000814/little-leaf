# 茶亭两层交给游戏：照 exp.py 的格式。墙、地、楼梯的碰撞从 WALLS/DR/WIN 来；外壳名字加 _T8 / _T9
import os,re
os.environ['GAME']='1';os.environ['OPEN']='0'
src=open('exp.py').read()
src=src.replace("build();bpy.context.view_layer.update()","build();bpy.context.view_layer.update()\nexec(open('cut9.py').read())",1)
NH="('椭圆地毯','桌巾','茶杯碟','陶罐','店窗','滑轨','挂钩板','画框','楼梯','抽油烟机','烟管','平板电视','机顶','小音箱','小钟','茶罐墙','帘杆','床垫','单人床垫','布','蜡笔','积木堆','小火车','靠枕','水龙头','木盒','稻穗瓶','编盘','落地灯','卷','小','毛线','扫','床单','书排','书叠','草编筐','藤篮','雨靴','顶')"
src=src.replace("globals().get('NOHIT',())",NH)
i=src.index("from shell import sides\nBXS=");j=src.index("E_=[.30 if any")
src=src[:i]+'''
exec(open('boxes9.py').read())
'''+src[j:]
src=src.replace("RID,.7)","RID,dict(T8=.72,T9=.72).get(RID,.7))") if 0 else src
src=src.replace("净高=H,","净高=H,斜面=VT,").replace("pl.append(dict(东西=key,","pl.append(dict(东西=key,间=RG[o.name],")
k=src.index("for f in('kit2.py'");e=src.index('\n',k);src=src[:k]+src[e+1:]
exec(compile(src,'exp9','exec'))
