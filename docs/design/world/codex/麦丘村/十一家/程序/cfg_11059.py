CFG.update(石墙=False,院子海拔=71.56,两截门=True,门厅='杂货',墙脚=-2.0,石脚底=-1.95)
CFG['静']=dict(石脚='c0b08c',立面='ab9b78',踏面='cbbfa3');E0=HS[HID]['外观'];E0['墙料']='#efe2c6';GZ=lambda u:-1.307-.0274*u   # 街面高度（相对一楼地板）
E0['门灯']={'中':.12,'高':2.12,'亮':True}
GUTBREAK=(-1,1.0,1.75)
for w in E0['窗']:
    if w['面']=='S':w['窗板']=None
def _t():
    sidestair('front_steps',.28,2.05,1.62,-.02,GZ)
    slab('back_step',4.5,De+.20,1.5,.60,-.02);barrel('rain_barrel',hw+.46,1.38)
    bench('bench',3.75,-.32,GZ(3.75),1.6,tilt=-.0274);u,v=-4.34,-.80;cart('cart',u,v,GZ(u),tilt=-.0274);zb=GZ(u)+.632
    pumpkins('pumpkins',u,v,zb,[(-.82,.10,0,.185,'d9853a'),(-.46,-.14,0,.165,'e0a04a'),(-.44,.20,0,.150,'cf7434'),(-.86,-.25,0,.115,'e3b25c'),(-.12,.14,0,.20,'dd8c3c')],-.0274)
    eggbasket('egg_basket_1',u+.36,v-.08,zb-.0274*.36,tilt=-.0274);eggbasket('egg_basket_2',u+.84,v+.08,zb-.0274*.84,.40,.32,n=16,tilt=-.0274)
    lowend('side_wall_left',-6.64,-5.63,-1.55,.34);lowend('side_wall_right',5.63,7.02,-1.75,.34)
    sheaf('wheat_sheaf',0,4.30);signboard('shop_sign',3.02,3.42)
    shutter(-2.6,.95,2.9,1.25,'5f8f78',.724,2);shutter(3.55,.95,1.6,1.25,'5f8f78',.797,1)
    g=E0['山墙窗'][0];roundwin(0,g['底']+g['高']/2,g['高']/2,'5f8f78')
CFG['东西']=_t
