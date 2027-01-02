CFG.update(石墙=False,院子海拔=67.46,两截门=False,正面让开=(.55,[(-1.515,.55,.50,.4),(.90,.55,.62,.4)]))
E0=HS[HID]['外观'];GZ=lambda u:-.129-.0327*u   # 人行道高度（相对一楼地板），量过
def _t():
    slab('door_step',1.71,-.20,1.86,.62,-.02,h=.20);slab('back_step',-1.35,De+.20,1.5,.60,-.02,h=.14)
    ironpot('iron_pot',0,4.02);ladle('wood_ladle',0,3.30);signboard('shop_sign',.80,3.12,icon='bowl',rim='8a6a4a')
    u=-3.00;roundtable('round_table',u,-.62,GZ(u)-.006);stool('stool_1',u-.66,-.66,GZ(u-.66)-.004,'5f8f78',.2);stool('stool_2',u+.64,-.56,GZ(u+.64)-.004,'5f8f78',1.1);soupbowl('soup_bowl_1',u-.16,-.68,GZ(u)+.714,1,.4);soupbowl('soup_bowl_2',u+.17,-.55,GZ(u)+.714,2,2.6)
    u=-.75;squaretable('square_table',u,-.62,GZ(u)-.012);stool('stool_3',u-.63,-.58,GZ(u-.63)-.004,'a8583f',.7,legs=4);stool('stool_4',u+.64,-.68,GZ(u+.64)-.004,'a8583f',.1,legs=4);soupbowl('soup_bowl_3',u+.14,-.70,GZ(u)+.728,3,1.);spoonjar('spoon_jar',u-.16,-.46,GZ(u)+.728)
CFG['东西']=_t
