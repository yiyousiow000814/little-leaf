CFG.update(石墙=True,院子海拔=68.355,后面地面=-.2,门前坡=1.0,两截门=False)
E0=HS[HID]['外观'];PATCH=[];CFG['山墙窗']=E0['山墙窗'][0]
def _t():
    g=E0['山墙窗'][0];gablepane(0,g['底'],g['宽'],g['高'],y=-.03)
    slab('door_step',-1.58,-.20,1.36,.44,-.02,h=.56);slab('step_b',-1.58,-.56,1.36,.30,-.195,h=.38);slab('step_c',-1.58,-.84,1.36,.30,-.37,h=.21);slab('back_step',2.85,De+.20,1.5,.60,-.02)
    flowerbox('flower_box',-2.98,.865,.86);railclock('rail_clock',-.22,2.42);flagholder('flag_holder',-.22,1.22)
    sleeperbench('sleeper_bench',-5.54,.58-.33,-.17);moved(.58,lambda:raillantern('rail_lantern',-4.42,1.72),['rail_lantern']);semaphore('old_signal',-8.45,1.05,-.17)
CFG['东西']=_t
