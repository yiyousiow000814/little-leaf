CFG.update(石墙=False,院子海拔=69.255,两截门=False,开着的窗=(1.2,-1.36))   # 右前窗右边那一扇往外开 78 度，一直开着
E0=HS[HID]['外观'];PATCH=[(-1.5,2.2),(-1.32,2.2),(-1.41,2.38),(1.25,1.3),(1.45,1.3),(.55,3.4)]
def _t():
    slab('door_step',-1.16,-.24,1.86,.56,-.02,h=.20);slab('back_step',1.3,De+.20,1.5,.60,-.02,h=.20)
    barrel('rain_barrel',hw-.30,-.42);bench('bench',.42,-.46,YD,1.45)
    flowerbox('flower_box',1.2,.865);wedge('window_wedge',1.52,-.05,.952)
    nest('swallow_nest',1.2,3.50);nestboard('nest_board',1.2,3.20)
    climber('wall_vine',-2.34,-1.80,-.55,YD,3.30,(-1.90,-.42,2.72))
    mudtray('mud_tray',-3.35,-1.15);weathervane(0.,.75,4.98);flyers()
CFG['东西']=_t
exec(open('/tmp/w/putopen.py').read());CFG['开窗画法']=putopen
