CFG.update(石墙=False,院子海拔=71.9,两截门=False)
E0=HS[HID]['外观'];PATCH=[(-.9,1.2),(-.7,1.2),(.6,1.9),(-5.2,5.0),(-5.0,5.0)]
def _t():
    slab('door_step',-1.0,-.24,1.86,.56,-.02)
    slab('back_step',-.9,De+.20,1.5,.60,-.02);B=3.47;G=-.20
    moved(B,lambda:(seedrail('seed_rail',-5.12,2.62,1.75),sieves('seed_sieves',-7.72,1.62)),['seed_rail','seed_sieves'])
    moved(B,lambda:climber('wall_vine',-2.95,-2.4,-2.08,G,3.0,(-9,-8.9,0)),['wall_vine'])
    coldframe('cold_frame',-5.12,B-.72,G);potstand('pot_stand',-7.05,B-.48,G);wheatring('wheat_ring',0,1.58,door=True)
CFG['东西']=_t
