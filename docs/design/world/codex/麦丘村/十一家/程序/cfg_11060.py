CFG.update(石墙=True,院子海拔=70.134,两截门=False,后面地面=-.2)
E0=HS[HID]['外观'];PATCH=[(-1.5,2.2),(-1.3,2.2),(2.2,3.1)]
def _t():
    frontstair('front_steps',1.78,1.50,.95,-.02,-1.166)
    slab('back_step',-3.35,De+.20,1.5,.60,-.02);barrel('rain_barrel',-4.02,-.42)
    yarnrack('yarn_rack',7.0,-2.3);spinwheel('spinning_wheel',3.95,-.95,None,.25);stool('spin_stool',3.35,-1.35,YD,'8fa37a')
    woolbasket('wool_basket',4.95,-1.30)
CFG['东西']=_t
