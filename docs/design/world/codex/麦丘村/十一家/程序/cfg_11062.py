CFG.update(石墙=False,院子海拔=69.897,两截门=True,门痕=True)
E0=HS[HID]['外观'];PATCH=[(.8,1.4),(1.0,1.4),(.9,1.58),(-1.6,2.6),(-6.0,2.5),(-5.8,2.5)]
def _t():
    g=E0['山墙窗'][0];gablewin(0,g['底'],g['宽'],g['高'])
    slab('door_step',-2.55,-.24,1.86,.56,-.02);slab('back_step',-1.65,De+.20,1.5,.60,-.02)
    doghouse('dog_house',.38,-.78);dog('sitting_dog',-.62,-.95,.22);bowls('two_bowls',-.95,-.28);leash('dog_leash',-1.30,1.36);ball('dog_ball',1.35,-1.55)
CFG['东西']=_t
