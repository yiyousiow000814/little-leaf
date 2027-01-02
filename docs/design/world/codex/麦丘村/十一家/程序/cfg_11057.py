CFG.update(石墙=False,院子海拔=70.795,两截门=False)
E0=HS[HID]['外观'];PATCH=[(-2.0,2.1),(-1.82,2.1),(-1.91,2.28),(1.9,3.0),(2.1,3.0)]
def _t():
    slab('door_step',1.57,-.24,1.86,.56,-.02);slab('back_step',-1.65,De+.20,1.5,.60,-.02)
    toolrack('tool_rack',3.12,1.72);anvil('anvil',3.05,-.95);plough('old_plough',5.55,-.55,.35)
    grindstone('grindstone',5.0,1.35,.12);shares('plough_shares',-3.05,-.10,YD)
    bench('bench',5.55,3.49-.36,YD,1.45);nutblocks('nut_blocks',5.35,3.49-.36,YD+.45)
CFG['东西']=_t
